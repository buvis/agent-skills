"""Rules of the gallery ledger: which mods come back for a verdict, which never
do, and what the script refuses to read or write. All offline."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest
import scout_gallery as sg

FUTURE = (dt.date.today() + dt.timedelta(days=30)).isoformat()
PAST = (dt.date.today() - dt.timedelta(days=1)).isoformat()


def mod(repo: str, path: str = "", stars: object = 0, **extra: object) -> dict:
    return {
        "fullName": repo,
        "path": path,
        "headCommit": "a" * 40,
        "stars": stars,
        "name": repo.split("/")[-1],
        "blurb": "does a thing",
        "pushedAt": "2026-01-02T03:04:05Z",
        **extra,
    }


class Gallery:
    """The CLI pointed at one temporary ledger, index and batch."""

    def __init__(self, root: Path, capsys: pytest.CaptureFixture) -> None:
        self.root, self.capsys = root, capsys
        self.ledger, self.batch = root / "ledger.jsonl", root / "batch.jsonl"

    def run(self, *argv: str) -> dict:
        sg.main(["--ledger", str(self.ledger), *argv])
        return json.loads(self.capsys.readouterr().out)

    def new(self, mods: list, version: int = 1, limit: int = 300) -> dict:
        index = self.root / "index.json"
        index.write_text(json.dumps({"schemaVersion": version, "mods": mods}), encoding="utf-8")
        return self.run(
            "new", "--index", str(index), "--out", str(self.batch), "--limit", str(limit)
        )

    def batch_keys(self) -> list[str]:
        return [json.loads(line)["key"] for line in self.batch.read_text("utf-8").splitlines()]

    def record(self, *verdicts: dict, batch: bool = True) -> dict:
        path = self.root / "verdicts.jsonl"
        path.write_text("\n".join(json.dumps(v) for v in verdicts), encoding="utf-8")
        return self.run("record", str(path), *(["--batch", str(self.batch)] if batch else []))


@pytest.fixture
def gallery(tmp_path: Path, capsys: pytest.CaptureFixture) -> Gallery:
    return Gallery(tmp_path, capsys)


def test_decided_mod_never_returns_and_unseen_mod_does(gallery: Gallery) -> None:
    mods = [mod("a/one"), mod("a/two"), mod("a/pack", "mods/three")]
    assert gallery.new(mods)["to_triage"] == 3
    gallery.record(
        {"key": "a/one", "verdict": "declined", "reason": "not wanted"},
        {"key": "a/pack/mods/three", "verdict": "installed", "reason": "in use"},
    )
    assert gallery.new(mods)["to_triage"] == 1
    assert gallery.batch_keys() == ["a/two"]


def test_candidate_stays_open_without_being_triaged_again(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    gallery.record({"key": "a/one", "verdict": "candidate", "reason": "fills a gap"})
    summary = gallery.new([mod("a/one")])
    assert (summary["to_triage"], summary["open_candidates"]) == (0, 1)
    assert gallery.run("status")["open_candidates"][0]["key"] == "a/one"


def test_deferred_mod_returns_only_when_its_date_is_due(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    gallery.record({"key": "a/one", "verdict": "defer", "reason": "too young", "revisit": FUTURE})
    assert gallery.new([mod("a/one")])["to_triage"] == 0
    due = {"key": "a/one", "verdict": "defer", "reason": "too young", "revisit": PAST}
    gallery.ledger.write_text(json.dumps(due) + "\n", encoding="utf-8")
    assert gallery.new([mod("a/one")])["to_triage"] == 1
    assert "too young" in json.loads(gallery.batch.read_text("utf-8"))["why"]


def test_skipped_mod_returns_after_star_growth_and_declined_never(gallery: Gallery) -> None:
    gallery.new([mod("a/skipped", stars=2), mod("a/declined", stars=2), mod("a/steady", stars=10)])
    gallery.record(
        {"keys": ["a/skipped", "a/steady"], "verdict": "skip", "reason": "no fit"},
        {"key": "a/declined", "verdict": "declined", "reason": "user said no"},
    )
    grown = [mod("a/skipped", stars=30), mod("a/declined", stars=900), mod("a/steady", stars=39)]
    assert gallery.new(grown)["to_triage"] == 1
    assert gallery.batch_keys() == ["a/skipped"]
    # A second skip sets a new baseline: 30 stars now needs 120 to return.
    gallery.record({"key": "a/skipped", "verdict": "skip", "reason": "no fit"})
    assert gallery.new([mod("a/skipped", stars=119)])["to_triage"] == 0


def test_batch_holds_the_most_starred_mods_first(gallery: Gallery) -> None:
    summary = gallery.new([mod("a/low", stars=1), mod("a/top", stars=9), mod("a/mid", stars=5)], limit=2)
    assert gallery.batch_keys() == ["a/top", "a/mid"]
    assert (summary["batch"], summary["remaining"]) == (2, 1)


def test_record_reports_batch_mods_that_still_have_no_verdict(gallery: Gallery) -> None:
    gallery.new([mod("a/one"), mod("a/two"), mod("a/three")])
    result = gallery.record({"keys": ["a/one", "a/two"], "verdict": "skip", "reason": "no fit"})
    assert (result["recorded"], result["missing"], result["missing_keys"]) == (2, 1, ["a/three"])


def test_one_bad_verdict_means_nothing_is_recorded(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    with pytest.raises(SystemExit) as stop:
        gallery.record(
            {"key": "a/one", "verdict": "skip", "reason": "no fit"},
            {"key": "a/not-in-gallery", "verdict": "skip", "reason": "no fit"},
        )
    assert "unknown key 'a/not-in-gallery'" in str(stop.value)
    assert not gallery.ledger.exists()


@pytest.mark.parametrize(
    ("verdict", "message"),
    [
        ({"verdict": "maybe", "reason": "x"}, "verdict must be one of"),
        ({"verdict": "skip", "reason": " \n "}, "reason is missing"),
        ({"verdict": "defer", "reason": "x"}, "defer needs revisit"),
        ({"verdict": "defer", "reason": "x", "revisit": PAST}, "defer needs revisit"),
        ({"verdict": "defer", "reason": "x", "revisit": "9999-13-40"}, "not a real date"),
        ({"verdict": "skip", "reason": "x", "revisit": FUTURE}, "only defer takes revisit"),
    ],
    ids=["unknown-verdict", "blank-reason", "no-revisit", "past-revisit", "bad-date", "stray-revisit"],
)
def test_malformed_verdict_is_refused(gallery: Gallery, verdict: dict, message: str) -> None:
    gallery.new([mod("a/one")])
    with pytest.raises(SystemExit) as stop:
        gallery.record({"key": "a/one", **verdict})
    assert message in str(stop.value)


def test_key_given_twice_in_one_file_is_refused(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    with pytest.raises(SystemExit) as stop:
        gallery.record(
            {"key": "a/one", "verdict": "skip", "reason": "no fit"},
            {"keys": ["a/one"], "verdict": "candidate", "reason": "fits"},
        )
    assert "a/one: given 2 times" in str(stop.value)


def test_same_verdict_recorded_twice_adds_no_row(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    verdict = {"key": "a/one", "verdict": "skip", "reason": "no fit"}
    assert gallery.record(verdict)["recorded"] == 1
    again = gallery.record(verdict)
    assert (again["recorded"], again["unchanged"]) == (0, 1)
    assert len(gallery.ledger.read_text("utf-8").splitlines()) == 1


def test_later_verdict_wins_and_keeps_the_commit_it_was_judged_at(gallery: Gallery) -> None:
    gallery.new([mod("a/one", stars=7)])
    gallery.record({"key": "a/one", "verdict": "candidate", "reason": "fits"})
    gallery.record({"key": "a/one", "verdict": "installed", "reason": "user said yes"}, batch=False)
    status = gallery.run("status")
    assert status["counts"] == {"installed": 1}
    assert status["open_candidates"] == []
    last = json.loads(gallery.ledger.read_text("utf-8").splitlines()[-1])
    assert (last["commit"], last["stars"]) == ("a" * 12, 7)


def test_status_counts_the_reasons_used_so_far(gallery: Gallery) -> None:
    gallery.new([mod("a/one"), mod("a/two"), mod("a/three")])
    gallery.record(
        {"keys": ["a/one", "a/two"], "verdict": "skip", "reason": "tab bar replacement"},
        {"key": "a/three", "verdict": "candidate", "reason": "fits"},
    )
    assert gallery.run("status")["reasons"] == [
        {"verdict": "skip", "reason": "tab bar replacement", "mods": 2}
    ]


def test_row_added_after_a_ledger_without_final_newline_stays_separate(gallery: Gallery) -> None:
    first = {"key": "a/one", "verdict": "declined", "reason": "hand edit"}
    gallery.ledger.write_text(json.dumps(first), encoding="utf-8")
    gallery.new([mod("a/two")])
    gallery.record({"key": "a/two", "verdict": "skip", "reason": "no fit"})
    assert gallery.run("status")["counts"] == {"declined": 1, "skip": 1}


@pytest.mark.parametrize(
    "bad",
    [
        '{"key": "a/two"}',
        "not json",
        '{"key": "a/two", "verdict": "skip", "reason": ["x"]}',
        '{"key": "a/two; rm -rf ~", "verdict": "skip"}',
    ],
    ids=["no-verdict", "not-json", "reason-not-text", "unsafe-key"],
)
def test_ledger_line_that_is_not_a_verdict_stops_the_run(gallery: Gallery, bad: str) -> None:
    rows = '{"key": "a/one", "verdict": "skip"}\n' + bad + "\n"
    gallery.ledger.write_text(rows, encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        gallery.run("status")
    assert f"{gallery.ledger}:2" in str(stop.value)


def test_missing_herdr_home_is_not_taken_for_a_first_run(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as stop:
        sg.main(["--ledger", str(tmp_path / "no-such-home" / "ledger.jsonl"), "status"])
    assert "is not a directory" in str(stop.value)


def test_changed_index_format_stops_the_run(gallery: Gallery) -> None:
    with pytest.raises(SystemExit) as stop:
        gallery.new([mod("a/one")], version=2)
    assert "schemaVersion 1" in str(stop.value)
    assert not gallery.batch.exists()


@pytest.mark.parametrize(
    "unsafe",
    [
        mod("a/one; rm -rf ~"),
        mod("a/one", "mods/$(curl evil)"),
        mod("a/one", "../../etc"),
        mod("a/one", "mods//x"),
        mod("a/.."),
        mod("a/-rf"),
        mod("-x/one"),
        mod("a/one/extra"),
        mod("a/one", headCommit="main"),
        "not an object",
    ],
    ids=[
        "repo-shell",
        "path-shell",
        "path-dotdot",
        "path-empty-part",
        "repo-dotdot",
        "repo-dash",
        "owner-dash",
        "repo-three-parts",
        "commit-ref",
        "not-object",
    ],
)
def test_entry_with_unsafe_repo_path_or_commit_is_left_out(gallery: Gallery, unsafe: object) -> None:
    summary = gallery.new([unsafe, mod("b/safe", "mods/x.y-z_1")])
    assert gallery.batch_keys() == ["b/safe/mods/x.y-z_1"]
    assert summary["warnings"] == ["1 malformed or duplicate entries left out"]


# Bidi override, zero-width space, Unicode tag, variation selector, lone
# surrogate, soft hyphen, Arabic letter mark, Hangul filler. Built with chr()
# so that this file itself holds no invisible character.
HIDDEN_CODES = (0x202E, 0x200B, 0xE0069, 0xFE0F, 0xD83D, 0x00AD, 0x061C, 0x3164)


def test_hidden_and_multiline_text_is_flattened_in_the_batch(gallery: Gallery) -> None:
    hidden = "".join(chr(code) for code in HIDDEN_CODES)
    gallery.new([mod("a/one", blurb=f"line one\nline{hidden}two " + "x" * 900, stars="many")])
    entry = json.loads(gallery.batch.read_text("utf-8"))
    assert entry["blurb"].startswith("line one line two x")
    assert len(entry["blurb"]) == 600
    assert (entry["stars"], entry["commit"], entry["pushed"]) == (0, "a" * 12, "2026-01-02")


def test_reason_with_non_ascii_text_survives_an_ascii_ledger(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    reason = "not wanted: " + chr(0x10D) + chr(0x1F600)
    gallery.record({"key": "a/one", "verdict": "declined", "reason": reason + chr(0xD83D)})
    assert gallery.ledger.read_bytes().isascii()
    assert gallery.run("status")["reasons"][0]["reason"] == reason


@pytest.mark.parametrize(
    ("was", "now", "returns"),
    [(0, 24, 0), (0, 25, 1), (10, 39, 0), (10, 40, 1)],
    ids=["below-floor", "at-floor", "below-four-times", "at-four-times"],
)
def test_skipped_mod_returns_at_25_stars_and_four_times_its_count(
    gallery: Gallery, was: int, now: int, returns: int
) -> None:
    gallery.new([mod("a/one", stars=was)])
    gallery.record({"key": "a/one", "verdict": "skip", "reason": "no fit"})
    assert gallery.new([mod("a/one", stars=now)])["to_triage"] == returns


def test_deferred_mod_returns_on_its_revisit_date(gallery: Gallery) -> None:
    today = dt.date.today().isoformat()
    row = {"key": "a/one", "verdict": "defer", "reason": "too young", "revisit": today}
    gallery.ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
    assert gallery.new([mod("a/one")])["to_triage"] == 1


def test_batch_holds_300_mods_unless_told_otherwise(gallery: Gallery) -> None:
    index = gallery.root / "index.json"
    mods = [mod(f"a/m{number}") for number in range(301)]
    index.write_text(json.dumps({"schemaVersion": 1, "mods": mods}), encoding="utf-8")
    summary = gallery.run("new", "--index", str(index), "--out", str(gallery.batch))
    assert (summary["batch"], summary["remaining"]) == (300, 1)


def test_verdict_file_saved_with_a_bom_is_read(gallery: Gallery) -> None:
    gallery.new([mod("a/one")])
    path = gallery.root / "bom.jsonl"
    verdict = {"key": "a/one", "verdict": "skip", "reason": "no fit"}
    path.write_text(json.dumps(verdict), encoding="utf-8-sig")
    assert gallery.run("record", str(path), "--batch", str(gallery.batch))["recorded"] == 1


def test_index_url_that_is_not_https_is_refused() -> None:
    with pytest.raises(SystemExit) as stop:
        sg.load_index("http://assets.herdr.dev/mods/index.json")
    assert "must be https" in str(stop.value)
