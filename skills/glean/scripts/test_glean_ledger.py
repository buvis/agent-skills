"""Ledger validation of glean: a malformed local or public ledger stops the
run with a message naming the file, never a traceback.

Split from test_glean.py for size; the `home` fixture and CLI helpers come
from there.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest
from test_glean import TODAY, glean, home, run_cli, write_ledger_with_public


def write_raw(path: Path, data) -> Path:
    path.write_text(json.dumps(data))
    return path


def test_load_ledgers_rejects_list_root_instead_of_crashing(home):
    ledger = write_raw(home / "ledger.json", [])
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr


def test_load_ledgers_rejects_other_list_root_shape_instead_of_crashing(home):
    # a different shape of the same mistake (a hand-edited list, not an empty one)
    ledger = write_raw(home / "other.json", [{"config": {}}])
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr


def test_load_ledgers_rejects_non_object_entry_among_valid_ones(home):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [
            {"path": ".ok", "verdict": "never", "decided": TODAY},
            "x",
            {"path": ".also-ok", "verdict": "noise", "decided": TODAY},
        ],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".ok" not in r.stderr  # the valid entries are not what's being blamed
    assert str(ledger) in r.stderr


@pytest.mark.parametrize("verdict", [["skip"], {"skip": 1}], ids=["list", "object"])
def test_load_ledgers_rejects_a_non_string_verdict_instead_of_crashing(home, verdict):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".odd-verdict", "verdict": verdict, "decided": TODAY}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".odd-verdict" in r.stderr
    assert str(ledger) in r.stderr


@pytest.mark.parametrize("verdict", [["skip"], {"skip": 1}], ids=["list", "object"])
def test_load_ledgers_rejects_a_non_string_verdict_in_public_ledger(home, verdict):
    public = write_raw(home / "public.json", {
        "entries": [{"path": ".pub-odd-verdict", "verdict": verdict, "decided": TODAY}],
    })
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".pub-odd-verdict" in r.stderr
    assert str(public) in r.stderr


@pytest.mark.parametrize(
    ("name", "verdict", "bad"),
    [
        ("ledger.json", "skip", 123),
        ("alt-ledger.json", "machine", ["abc123"]),
        ("ledger.json", "skip", {"a": 1}),
        ("alt-ledger.json", "machine", 1.5),
    ],
    ids=["int-skip", "list-machine", "object-skip", "float-machine"],
)
def test_load_ledgers_rejects_a_non_string_sha256_naming_the_ledger(home, name, verdict, bad):
    ledger = write_raw(home / name, {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [
            {"path": ".fine-sha", "verdict": verdict, "decided": TODAY, "sha256": "abc123"},
            {"path": ".odd-sha", "verdict": verdict, "decided": TODAY, "sha256": bad},
        ],
    })
    expected = f"glean: volatile entry .odd-sha in {ledger} has a non-string or empty sha256: {bad!r}"
    with pytest.raises(SystemExit) as exc:
        glean.load_ledgers(ledger)
    assert str(exc.value.code) == expected
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert expected in r.stderr
    assert ".fine-sha" not in r.stderr  # the valid entry is not what's being blamed


def test_load_ledgers_rejects_a_non_string_sha256_on_a_lone_entry(home):
    # the bad entry is the first and only one, with no count_mtime beside it
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".odd-sha", "verdict": "skip", "decided": TODAY, "sha256": 123}],
    })
    expected = f"glean: volatile entry .odd-sha in {ledger} has a non-string or empty sha256: 123"
    with pytest.raises(SystemExit) as exc:
        glean.load_ledgers(ledger)
    assert str(exc.value.code) == expected
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert expected in r.stderr


def test_load_ledgers_rejects_a_non_string_sha256_in_public_ledger(home):
    public = write_raw(home / "public.json", {
        "entries": [{"path": ".pub-odd-sha", "verdict": "skip", "decided": TODAY, "sha256": 123}],
    })
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert (
        f"glean: volatile entry .pub-odd-sha in {public} has a non-string or empty sha256: 123"
        in r.stderr
    )


@pytest.mark.parametrize("bad", [None, "", 0, {"a": 1}, 1.5], ids=["null", "empty-string", "zero", "object", "float"])
def test_load_ledgers_rejects_a_falsy_or_non_string_sha256_beside_a_count_mtime(home, bad):
    # count_mtime satisfies the presence check, so the sha256 value itself is judged
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".empty-sha", "verdict": "skip", "decided": TODAY,
                     "sha256": bad, "count_mtime": "5:1700000050"}],
    })
    with pytest.raises(SystemExit) as exc:
        glean.load_ledgers(ledger)
    assert str(exc.value.code) == (
        f"glean: volatile entry .empty-sha in {ledger} has a non-string or empty sha256: {bad!r}"
    )


def test_load_ledgers_accepts_count_mtime_without_sha256(home):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [
            {"path": ".count-only", "verdict": "skip", "decided": TODAY,
             "count_mtime": "5:1700000050"},
            {"path": ".string-sha", "verdict": "machine", "decided": TODAY, "sha256": "abc123"},
        ],
    })
    _, entries = glean.load_ledgers(ledger)
    assert {".count-only", ".string-sha"} <= {e["path"] for e in entries}
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr


def test_load_ledgers_rejects_volatile_entry_missing_decided(home):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".missing-decided", "verdict": "skip", "sha256": "abc123"}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".missing-decided" in r.stderr


def test_load_ledgers_rejects_volatile_entry_with_invalid_decided_date(home):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".bad-date", "verdict": "skip", "decided": "yesterday", "sha256": "abc123"}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".bad-date" in r.stderr


def test_load_ledgers_rejects_volatile_entry_with_malformed_iso_date(home):
    # near-miss: looks like an ISO date but has an out-of-range month/day
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".bad-iso", "verdict": "machine", "decided": "2026-13-45", "sha256": "abc123"}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".bad-iso" in r.stderr


def test_load_ledgers_rejects_git_dir_outside_supported_home_layout(home):
    outside = home.parent / "outside-dots"
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(outside)},
        "entries": [],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(outside) in r.stderr


def test_load_ledgers_rejects_git_dir_climbing_out_of_home_with_dotdot(home):
    outside = home.parent / f"{home.name}-outside.git"
    subprocess.run(["git", "init", "-q", "--bare", str(outside)], check=True)
    rel = os.path.relpath(outside, home)
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": rel},
        "entries": [],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert r.stdout == ""
    assert "outside the supported home layout" in r.stderr
    assert "Traceback" not in r.stderr


def test_load_ledgers_rejects_git_dir_symlink_resolving_outside_home(home):
    outside = home.parent / f"{home.name}-outside.git"
    subprocess.run(["git", "init", "-q", "--bare", str(outside)], check=True)
    link = home / "linked-outside.git"
    link.symlink_to(outside)
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": "linked-outside.git"},
        "entries": [],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert r.stdout == ""
    assert "outside the supported home layout" in r.stderr
    assert "Traceback" not in r.stderr


def test_scan_accepts_git_dir_whose_dotdot_stays_inside_home(home):
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": ".config/../.dots"},
        "entries": [],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
    body = json.loads(r.stdout)
    assert not [c["path"] for c in body["candidates"] if c["path"].startswith(".dots")]


def test_load_ledgers_rejects_list_root_in_public_ledger(home):
    public = write_raw(home / "public.json", [])
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(public) in r.stderr


def test_load_ledgers_rejects_non_object_entry_in_public_ledger(home):
    public = write_raw(home / "public.json", {
        "entries": [
            {"path": ".pub-ok", "verdict": "never", "decided": TODAY},
            "x",
            {"path": ".pub-also-ok", "verdict": "noise", "decided": TODAY},
        ],
    })
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".pub-ok" not in r.stderr
    assert str(public) in r.stderr
    assert str(ledger) not in r.stderr  # the public ledger is blamed, not the local one


def test_load_ledgers_rejects_public_ledger_volatile_entry_missing_decided(home):
    public = write_raw(home / "public.json", {
        "entries": [{"path": ".pub-missing-decided", "verdict": "skip", "sha256": "abc123"}],
    })
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".pub-missing-decided" in r.stderr


def test_load_ledgers_rejects_public_ledger_volatile_entry_with_invalid_date(home):
    public = write_raw(home / "public.json", {
        "entries": [{"path": ".pub-bad-date", "verdict": "machine", "decided": "not-a-date", "sha256": "abc123"}],
    })
    ledger = write_ledger_with_public(home, public)
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert ".pub-bad-date" in r.stderr


def test_load_ledgers_still_accepts_valid_entries_alongside_validation(home):
    # control: the new validation must not reject a well-formed ledger
    (home / ".config" / "tool.toml").write_text("theme = 'dark'\n")
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"path": ".netrc", "verdict": "never", "decided": TODAY}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
    body = json.loads(r.stdout)
    assert ".config/tool.toml" in [c["path"] for c in body["candidates"]]


def test_load_ledgers_rejects_non_dict_config_instead_of_crashing(home):
    ledger = write_raw(home / "ledger.json", {"config": ["git_dir"], "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr


def test_load_ledgers_rejects_non_string_git_dir_instead_of_crashing(home):
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": 5}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr


@pytest.mark.parametrize("bad", [5, None, ["~/x"], {"a": 1}])
def test_load_ledgers_rejects_non_string_link_roots_element_instead_of_crashing(home, bad):
    ledger = write_raw(
        home / "ledger.json",
        {"config": {"git_dir": str(home / ".dots"), "link_roots": ["~/ok", bad]}, "entries": []},
    )
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr
    assert "link_roots" in r.stderr


def test_scan_accepts_relative_git_dir_under_home(home):
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": ".dots"}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert "Traceback" not in r.stderr, r.stderr
    assert r.returncode == 0, r.stderr


def test_load_ledgers_rejects_entry_missing_path_instead_of_crashing(home):
    (home / ".untracked-file").write_text("x\n")
    ledger = write_raw(home / "ledger.json", {
        "config": {"git_dir": str(home / ".dots")},
        "entries": [{"verdict": "never", "sha256": "abc123", "decided": TODAY}],
    })
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr


def test_scan_accepts_git_dir_inside_home_via_symlinked_home(home, isolate_home):
    link = home.parent / f"{home.name}-link"
    link.symlink_to(home)
    isolate_home(link)
    git_dir = home / ".dots"
    ledger = write_raw(link / "ledger.json", {"config": {"git_dir": str(git_dir)}, "entries": []})
    r = run_cli(link, ledger, "scan")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
    body = json.loads(r.stdout)
    assert not [c["path"] for c in body["candidates"] if c["path"].startswith(".dots")]


def test_load_ledgers_rejects_git_dir_symlink_loop(home):
    loop = home / "loop"
    loop.symlink_to(loop)
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": str(loop)}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "outside the supported home layout" in r.stderr
    assert str(loop) in r.stderr
    assert "Traceback" not in r.stderr


def test_load_ledgers_rejects_over_long_git_dir_without_a_traceback(home):
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": "a" * 300}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr


def test_load_ledgers_refuses_a_git_dir_that_the_system_cannot_resolve(home, monkeypatch):
    # Windows raises WinError 206 for an over-long path where POSIX resolves it
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": "too-long"}, "entries": []})
    real_resolve = Path.resolve

    def resolve(self, *args, **kwargs):
        if self.name == "too-long":
            raise OSError("The filename or extension is too long")
        return real_resolve(self, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", resolve)
    with pytest.raises(SystemExit, match="outside the supported home layout"):
        glean.load_ledgers(ledger)


def test_load_ledgers_rejects_git_dir_of_an_unknown_user_naming_the_ledger(home):
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": "~nosuchuser-glean/x"}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 1, r.stdout
    assert "Traceback" not in r.stderr
    assert str(ledger) in r.stderr
    assert "~nosuchuser-glean/x" in r.stderr


def test_scan_accepts_git_dir_symlink_resolving_inside_home(home):
    (home / ".linked.git").symlink_to(home / ".dots")
    ledger = write_raw(home / "ledger.json", {"config": {"git_dir": ".linked.git"}, "entries": []})
    r = run_cli(home, ledger, "scan")
    assert r.returncode == 0, r.stderr
    body = json.loads(r.stdout)
    assert not [c["path"] for c in body["candidates"] if c["path"].startswith(".dots")]
