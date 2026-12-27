"""Rules parse.py must hold: run with `python3 -m pytest scripts/test_parse.py -q`."""

from __future__ import annotations

import random
import string
import subprocess
import sys
import tracemalloc
import zipfile
from pathlib import Path

import parse
import pytest

SCRIPT_DIR = Path(__file__).resolve().parent

VTT = """WEBVTT

00:00:01.000 --> 00:00:04.000
<v Rivera, Alex>Right, let us start with the migration.</v>

00:00:04.500 --> 00:00:09.000
<v Sam Okafor>I think we should pick Postgres.</v>

00:00:08.000 --> 00:00:12.000
<v Rivera, Alex>Agreed, Postgres it is.</v>
"""


def test_reads_voice_tag_speaker_and_timecodes() -> None:
    parsed = parse.parse_cues(VTT, "vtt")
    assert len(parsed) == 3
    assert parsed[0]["speaker"] == "Rivera, Alex"
    assert parsed[0]["t"] == 1.0
    assert parsed[0]["end"] == 4.0
    assert parsed[0]["text"] == "Right, let us start with the migration."


def test_reads_colon_speaker_when_no_voice_tag() -> None:
    parsed = parse.parse_cues(
        "WEBVTT\n\n00:01:00.000 --> 00:01:02.000\nSam Okafor: Sounds good.\n",
        "vtt",
    )
    assert parsed[0]["speaker"] == "Sam Okafor"
    assert parsed[0]["text"] == "Sounds good."


def test_keeps_sentence_with_colon_as_speech_not_speaker() -> None:
    parsed = parse.parse_cues(
        "WEBVTT\n\n00:01:00.000 --> 00:01:02.000\nSo my point is this: we ship.\n",
        "vtt",
    )
    assert parsed[0]["speaker"] is None
    assert parsed[0]["text"] == "So my point is this: we ship."


def test_parses_hour_and_millisecond_stamps() -> None:
    assert parse.to_seconds("01:02:03.500") == 3723.5
    assert parse.to_seconds("2:05") == 125.0
    assert parse.to_seconds("00:00:04,250") == 4.25


def test_merges_comma_swapped_and_abbreviated_names() -> None:
    mapping, merges = parse.canonicalize(
        ["Rivera, Alex", "Alex Rivera", "Alex Rivera", "A. Rivera", "Sam Okafor"],
    )
    assert mapping["Rivera, Alex"] == mapping["Alex Rivera"] == mapping["A. Rivera"]
    assert mapping["Sam Okafor"] == "Sam Okafor"
    assert len(merges) == 1  # only the initial form needs a fuzzy merge


def test_prefers_full_name_over_initial_form_when_variants_tie() -> None:
    mapping, merges = parse.canonicalize(["Rivera, Alex", "A. Rivera"])
    assert mapping == {"Rivera, Alex": "Alex Rivera", "A. Rivera": "Alex Rivera"}
    assert merges == [{"kind": "speaker-merge", "from": "A. Rivera", "to": "Alex Rivera"}]


def test_merge_record_names_the_replaced_label_when_plain_full_name_wins() -> None:
    mapping, merges = parse.canonicalize(["A. Rivera", "Alex Rivera"])
    assert mapping == {"A. Rivera": "Alex Rivera", "Alex Rivera": "Alex Rivera"}
    assert merges == [{"kind": "speaker-merge", "from": "A. Rivera", "to": "Alex Rivera"}]


def test_keeps_more_frequent_initial_form_over_rare_full_name() -> None:
    mapping, merges = parse.canonicalize(
        ["A. Rivera", "A. Rivera", "A. Rivera", "Alex Rivera"],
    )
    assert mapping == {"A. Rivera": "A. Rivera", "Alex Rivera": "A. Rivera"}
    assert merges == [{"kind": "speaker-merge", "from": "Alex Rivera", "to": "A. Rivera"}]


@pytest.mark.parametrize("cues", [1, 3])
def test_role_suffix_does_not_help_an_initial_beat_the_full_name(cues) -> None:
    mapping, _ = parse.canonicalize(["A. Rivera (Guest)", *["Alex Rivera"] * cues])
    assert set(mapping.values()) == {"Alex Rivera"}


@pytest.mark.parametrize(
    ("short", "full"),
    [("B. Baker", "Bob Baker"), ("Z. Adams", "Zoe Adams"), ("Rivera A.", "Alex Rivera")],
)
def test_initial_joins_its_full_name_whatever_the_alphabet_order(short, full) -> None:
    mapping, merges = parse.canonicalize([short, full])
    assert mapping == {short: full, full: full}
    assert merges == [{"kind": "speaker-merge", "from": short, "to": full}]


def test_keeps_two_people_with_crossed_initials_apart() -> None:
    mapping, merges = parse.canonicalize(["J. Smith", "S. Jones"])
    assert mapping == {"J. Smith": "J. Smith", "S. Jones": "S. Jones"}
    assert merges == []


@pytest.mark.parametrize("initial_cues", [1, 5])
def test_shared_initial_never_joins_two_full_names(initial_cues) -> None:
    names = ["A. Rivera"] * initial_cues + ["Alex Rivera", "Anna Rivera", "Anna Rivera"]
    mapping, _ = parse.canonicalize(names)
    assert mapping["Alex Rivera"] == "Alex Rivera"
    assert mapping["A. Rivera"] == mapping["Anna Rivera"]


def test_shared_initial_joins_the_person_with_more_cues_over_all_spellings() -> None:
    names = ["Alex Rivera"] * 3 + ["Rivera, Alex"] * 3 + ["Anna Rivera"] * 4 + ["A. Rivera"]
    mapping, _ = parse.canonicalize(names)
    assert mapping["A. Rivera"] == "Alex Rivera"


def test_merge_record_names_every_replaced_name_once() -> None:
    _, merges = parse.canonicalize(["Rivera, Alex", "A. Rivera", "Rivera, A.", "Sam Okafor (Guest)"])
    assert [(m["from"], m["to"]) for m in merges] == [
        ("A. Rivera", "Alex Rivera"),
        ("Rivera, A.", "Alex Rivera"),
    ]


def test_keeps_first_variant_when_display_ranks_tie_completely() -> None:
    mapping, _ = parse.canonicalize(["alex rivera", "Alex Rivera"])
    assert mapping == {"alex rivera": "Alex Rivera", "Alex Rivera": "Alex Rivera"}


@pytest.mark.parametrize(
    ("variant", "count", "rank"),
    [
        ("Rivera, Alex", 2, (2, 2, 0)),
        ("A. Rivera", 3, (2, 3, -1)),
        ("Speaker 1", 4, (2, 4, 0)),  # a digit token is never an initial
        ("Sam Okafor (Guest)", 1, (2, 1, 0)),  # the role suffix is not shown
        ("_ Rivera", 1, (2, 1, 0)),  # a non-letter is never an initial
        ("ß. Rivera", 1, (2, 1, -1)),  # case folding would make "ß" two letters
    ],
)
def test_display_rank_orders_words_then_count_then_fewest_initials(variant, count, rank) -> None:
    assert parse._display_rank(variant, count) == rank


def test_debrief_speaker_list_shows_full_name_when_variants_tie() -> None:
    text = (
        "WEBVTT\n\n"
        "00:00:01.000 --> 00:00:04.000\n<v Rivera, Alex>Let us start.</v>\n\n"
        "00:00:05.000 --> 00:00:08.000\n<v A. Rivera>Then we vote.</v>\n"
    )
    data = parse.normalize_text(text, "vtt")
    assert [s["name"] for s in data["speakers"]] == ["Alex Rivera"]


def test_keeps_distinct_people_apart() -> None:
    mapping, _ = parse.canonicalize(["Sam Okafor", "Adam Okafor"])
    assert mapping["Sam Okafor"] != mapping["Adam Okafor"]


def test_strips_role_suffix_from_speaker_name() -> None:
    mapping, _ = parse.canonicalize(["Sam Okafor (Guest)", "Sam Okafor"])
    assert len(set(mapping.values())) == 1


def test_collapses_growing_live_caption_lines() -> None:
    raw = [
        {"t": 0.0, "end": 1.0, "speaker": "A", "text": "we should"},
        {"t": 0.0, "end": 2.0, "speaker": "A", "text": "we should ship it"},
        {"t": 0.0, "end": 3.0, "speaker": "A", "text": "we should ship it today"},
        {"t": 3.0, "end": 4.0, "speaker": "B", "text": "agreed"},
    ]
    out, dropped = parse.dedup_growth(raw)
    assert dropped == 2
    assert [c["text"] for c in out] == ["we should ship it today", "agreed"]
    assert out[0]["end"] == 3.0


def test_keeps_repeated_but_different_lines() -> None:
    raw = [
        {"t": 0.0, "end": 1.0, "speaker": "A", "text": "yes"},
        {"t": 1.0, "end": 2.0, "speaker": "A", "text": "no"},
    ]
    out, dropped = parse.dedup_growth(raw)
    assert dropped == 0
    assert len(out) == 2


def test_speaking_share_sums_to_one_hundred() -> None:
    data = parse.normalize_text(VTT, "vtt")
    assert sum(s["share_words"] for s in data["speakers"]) == 100.0
    assert data["meta"]["has_timecodes"] is True


def test_counts_overlapping_start_as_interruption() -> None:
    data = parse.normalize_text(VTT, "vtt")
    alex = next(s for s in data["speakers"] if s["name"].startswith("Alex"))
    assert alex["interruptions"] == 1  # starts at 8.0 while Sam runs to 9.0


def test_reads_teams_copied_header_layout() -> None:
    text = "Sam Okafor   0:12\nWe need a decision today.\nAlex Rivera   1:40\nLet us vote.\n"
    parsed = parse.parse_cues(text, "text")
    assert [c["speaker"] for c in parsed] == ["Sam Okafor", "Alex Rivera"]
    assert parsed[0]["t"] == 12.0
    assert parsed[1]["t"] == 100.0


def test_reads_bracketed_timestamp_layout() -> None:
    parsed = parse.parse_cues("[00:03:10] Sam Okafor: Ship it.\n", "text")
    assert parsed[0]["t"] == 190.0
    assert parsed[0]["speaker"] == "Sam Okafor"


def test_warns_when_transcript_has_no_timecodes() -> None:
    data = parse.normalize_text("Sam Okafor: hello there\nAlex Rivera: hi\n", "text")
    assert data["meta"]["has_timecodes"] is False
    assert any("no timecodes" in w for w in data["warnings"])


def test_returns_none_for_empty_input() -> None:
    assert parse.normalize_text("", "text") is None


def test_reads_teams_header_with_role_suffix_as_its_own_turn() -> None:
    text = (
        "Okafor, Sam   0:02\nAgenda today.\n"
        "Alex Rivera   0:12\nWorks for me, I have a hard stop.\n"
        "Sam Okafor (Guest)   1:05\nThen Postgres.\n"
    )
    parsed = parse.parse_cues(text, "text")
    assert len(parsed) == 3
    assert parsed[1]["speaker"] == "Alex Rivera"
    assert parsed[1]["text"] == "Works for me, I have a hard stop."
    assert parsed[2]["speaker"] == "Sam Okafor (Guest)"
    assert parsed[2]["text"] == "Then Postgres."


def test_reads_bracketed_timestamp_header_with_role_suffix() -> None:
    parsed = parse.parse_cues("[00:00:12] Sam Okafor (Guest): Then Postgres.\n", "text")
    assert len(parsed) == 1
    assert parsed[0]["speaker"] == "Sam Okafor (Guest)"
    assert parsed[0]["text"] == "Then Postgres."


def test_reads_role_suffixed_header_from_docx(tmp_path) -> None:
    xml = (
        "<w:p><w:r><w:t>Dana Whitfield</w:t></w:r><w:tab/>"
        "<w:r><w:t>0:05</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>First point.</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Dana Whitfield (Contractor)</w:t></w:r><w:tab/>"
        "<w:r><w:t>0:20</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Second point.</w:t></w:r></w:p>"
    )
    docx_path = tmp_path / "t.docx"
    with zipfile.ZipFile(docx_path, "w") as archive:
        archive.writestr("word/document.xml", xml)
    text, fmt = parse.read_source(docx_path)
    parsed = parse.parse_cues(text, fmt)
    assert len(parsed) == 2
    assert parsed[0]["speaker"] == "Dana Whitfield"
    assert parsed[1]["speaker"] == "Dana Whitfield (Contractor)"
    assert parsed[1]["text"] == "Second point."


def test_normalizes_guest_header_without_false_single_speaker_warning() -> None:
    text = (
        "Alex Rivera   0:12\nWorks for me, I have a hard stop.\n"
        "Sam Okafor (Guest)   1:05\nThen Postgres.\n"
    )
    data = parse.normalize_text(text, "text")
    names = {s["name"] for s in data["speakers"]}
    assert names == {"Alex Rivera", "Sam Okafor"}
    assert not any("only one speaker" in w for w in data["warnings"])
    turn_texts = {t["text"] for t in data["turns"]}
    assert "Works for me, I have a hard stop." in turn_texts
    assert "Then Postgres." in turn_texts
    for turn in data["turns"]:
        assert "(Guest)" not in turn["text"]


def test_keeps_parenthetical_remark_in_speech_as_text_not_header() -> None:
    parsed = parse.parse_cues(
        "Sam Okafor: I think (honestly) Postgres is the right call.\n",
        "text",
    )
    assert len(parsed) == 1
    assert parsed[0]["speaker"] == "Sam Okafor"
    assert parsed[0]["text"] == "I think (honestly) Postgres is the right call."


def test_keeps_lowercase_prose_with_parenthetical_as_speech_not_header() -> None:
    parsed = parse.parse_cues("So my point (honestly): we ship.\n", "text")
    assert parsed[0]["speaker"] is None
    assert parsed[0]["text"] == "So my point (honestly): we ship."


def test_keeps_numbered_speakers_with_different_numbers_apart() -> None:
    mapping, _ = parse.canonicalize(["Speaker 1", "Speaker 10"])
    assert mapping["Speaker 1"] != mapping["Speaker 10"]


def test_keeps_similar_last_names_apart() -> None:
    mapping, _ = parse.canonicalize(["Dana Whitfield", "Dane Whitfield"])
    assert mapping["Dana Whitfield"] != mapping["Dane Whitfield"]


def test_keeps_similar_first_names_apart() -> None:
    mapping, _ = parse.canonicalize(["Alexander Smith", "Alexandra Smith"])
    assert mapping["Alexander Smith"] != mapping["Alexandra Smith"]


def _distinct_full_names(count: int) -> list[str]:
    rng = random.Random(137)
    seen: set[tuple[str, str]] = set()
    while len(seen) < count:
        seen.add(tuple("".join(rng.choices(string.ascii_lowercase, k=5)) for _ in range(2)))
    return [f"{first.title()} {last.title()}" for first, last in sorted(seen)]


def _canonicalize_counting(monkeypatch, names: list[str]):
    calls = [0]
    real = parse._prefix_match

    def counting(a, b):
        calls[0] += 1
        return real(a, b)

    monkeypatch.setattr(parse, "_prefix_match", counting)
    mapping, merges = parse.canonicalize(names)
    return calls[0], mapping, merges


@pytest.mark.parametrize("count", [100, 1000, 2000])
def test_distinct_full_names_avoid_all_pairs_compatibility_checks(monkeypatch, count) -> None:
    calls, mapping, merges = _canonicalize_counting(monkeypatch, _distinct_full_names(count))
    assert merges == []
    assert len(set(mapping.values())) == count
    assert calls <= 10 * count  # all pairs would be count * (count - 1) / 2


@pytest.mark.parametrize("count", [1000, 2000])
def test_numbered_speakers_need_no_compatibility_checks(monkeypatch, count) -> None:
    names = [f"Speaker {i}" for i in range(1, count + 1)]
    calls, mapping, merges = _canonicalize_counting(monkeypatch, names)
    assert merges == []
    assert len(set(mapping.values())) == count
    assert calls == 0


def test_indexed_matching_picks_the_same_group_as_a_full_scan() -> None:
    names = _distinct_full_names(300)
    # initial forms of known names, repeated cues, and an ambiguous initial
    names += ["A. Rivera", "Alex Rivera", "Anna Rivera", "Anna Rivera", "Rivera, A."]
    names += [f"{n.split()[0][0]}. {n.split()[1]}" for n in names[:50]]
    names += ["Speaker 1", "Speaker 10", "Speaker 1"]
    counts: dict[str, int] = {}
    for n in names:
        counts[n] = counts.get(n, 0) + 1
    groups: dict[tuple[str, ...], list[str]] = {}
    spoken: dict[tuple[str, ...], int] = {}
    for n, count in counts.items():
        spoken[parse.name_key(n)] = spoken.get(parse.name_key(n), 0) + count
    for raw in sorted(counts, key=lambda n: (parse._initials(n), -spoken[parse.name_key(n)], n)):
        key = parse.name_key(raw)
        hit = key if key in groups else next(
            (k for k in groups if parse._prefix_match(k, key)), None
        )
        if hit is None:
            groups[key] = [raw]
            continue
        groups[hit].append(raw)
    expected = {}
    for variants in groups.values():
        display = parse.display_form(
            max(variants, key=lambda v: parse._display_rank(v, counts[v]))
        )
        expected.update(dict.fromkeys(variants, display))
    mapping, _ = parse.canonicalize(names)
    assert mapping == expected
    # the most frequent compatible group wins, as in the full scan
    assert mapping["A. Rivera"] == mapping["Rivera, A."] == mapping["Anna Rivera"]
    assert mapping["Alex Rivera"] != mapping["Anna Rivera"]


def test_keeps_numbered_speakers_as_separate_turns_in_transcript() -> None:
    text = (
        "Speaker 1   0:00\nLet us open with the budget.\n"
        "Speaker 10   0:10\nI disagree with that number.\n"
    )
    data = parse.normalize_text(text, "text")
    names = {s["name"] for s in data["speakers"]}
    assert names == {"Speaker 1", "Speaker 10"}
    assert len(data["turns"]) == 2
    speaker_ids = {t["s"] for t in data["turns"]}
    assert len(speaker_ids) == 2


def test_keeps_similar_names_as_separate_turns_in_transcript() -> None:
    text = (
        "Dana Whitfield   0:00\nI will take the first item.\n"
        "Dane Whitfield   0:10\nI will take the second item.\n"
    )
    data = parse.normalize_text(text, "text")
    names = {s["name"] for s in data["speakers"]}
    assert names == {"Dana Whitfield", "Dane Whitfield"}
    assert len(data["turns"]) == 2
    speaker_ids = {t["s"] for t in data["turns"]}
    assert len(speaker_ids) == 2


def test_exits_one_line_no_traceback_for_text_file_named_docx(tmp_path) -> None:
    docx_path = tmp_path / "notes.docx"
    docx_path.write_text("this is plain text, not a zip archive", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "parse.py"), str(docx_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 1
    assert "Traceback" not in result.stderr
    stderr_lines = [line for line in result.stderr.splitlines() if line.strip()]
    assert len(stderr_lines) == 1
    assert str(docx_path) in stderr_lines[0]
    assert not list(tmp_path.glob("*-debrief"))


def test_exits_one_line_no_traceback_for_docx_zip_missing_document_xml(
    tmp_path,
) -> None:
    docx_path = tmp_path / "corrupt.docx"
    with zipfile.ZipFile(docx_path, "w") as archive:
        archive.writestr("word/other.xml", "<w:p><w:t>irrelevant</w:t></w:p>")

    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "parse.py"), str(docx_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 1
    assert "Traceback" not in result.stderr
    stderr_lines = [line for line in result.stderr.splitlines() if line.strip()]
    assert len(stderr_lines) == 1
    assert str(docx_path) in stderr_lines[0]
    assert not list(tmp_path.glob("*-debrief"))


PARAGRAPH = "<w:p><w:r><w:t>{}</w:t></w:r></w:p>"


def _write_docx_of_member_size(path: Path, size: int) -> str:
    """Write a deflated DOCX whose document.xml unpacks to `size` bytes; return its speech."""
    speech = "a" * (size - len(PARAGRAPH.format("")))
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", PARAGRAPH.format(speech))
    return speech


def _over_cap_message(path: Path, size: int) -> str:
    return f"{path}: word/document.xml unpacks to {size} bytes, over the 1000 byte limit"


@pytest.mark.parametrize("size", [1001, 2000])
def test_exits_one_line_for_docx_member_over_size_cap(
    tmp_path, monkeypatch, size
) -> None:
    monkeypatch.setattr(parse, "MAX_DOCX_XML_BYTES", 1000)
    docx_path = tmp_path / "bomb.docx"
    _write_docx_of_member_size(docx_path, size)

    with pytest.raises(SystemExit) as exit_info:
        parse.read_source(docx_path)

    assert exit_info.value.code == _over_cap_message(docx_path, size)


def test_checks_docx_member_size_before_inflating_it(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(parse, "MAX_DOCX_XML_BYTES", 1000)
    docx_path = tmp_path / "bomb.docx"
    _write_docx_of_member_size(docx_path, 2000)

    def inflate(*args, **kwargs):
        raise AssertionError("member inflated before the size check")

    monkeypatch.setattr(zipfile.ZipFile, "read", inflate)
    monkeypatch.setattr(zipfile.ZipFile, "open", inflate)

    with pytest.raises(SystemExit) as exit_info:
        parse.read_source(docx_path)

    assert exit_info.value.code == _over_cap_message(docx_path, 2000)


def test_bounds_memory_for_docx_member_with_understated_size(tmp_path) -> None:
    docx_path = tmp_path / "liar.docx"
    _write_docx_of_member_size(docx_path, 5_000_000)
    raw = bytearray(docx_path.read_bytes())
    size_at = raw.rindex(b"PK\x01\x02") + 24
    raw[size_at : size_at + 4] = (1000).to_bytes(4, "little")
    docx_path.write_bytes(raw)

    tracemalloc.start()
    try:
        with pytest.raises(SystemExit) as exit_info:
            parse.read_source(docx_path)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert "is not a readable .docx file" in exit_info.value.code
    assert peak < 1_000_000


@pytest.mark.parametrize("size", [500, 1000])
def test_reads_docx_member_exactly_at_size_cap(tmp_path, monkeypatch, size) -> None:
    monkeypatch.setattr(parse, "MAX_DOCX_XML_BYTES", 1000)
    docx_path = tmp_path / "fits.docx"
    speech = _write_docx_of_member_size(docx_path, size)

    assert parse.read_source(docx_path) == (f"{speech}\n", "docx")


def test_docx_size_cap_allows_very_long_meetings() -> None:
    assert parse.MAX_DOCX_XML_BYTES == 200_000_000


def test_still_parses_valid_docx_zip_with_document_xml_present(tmp_path) -> None:
    xml = (
        "<w:p><w:r><w:t>Sam Okafor</w:t></w:r><w:tab/>"
        "<w:r><w:t>0:05</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Decision made.</w:t></w:r></w:p>"
    )
    docx_path = tmp_path / "valid.docx"
    with zipfile.ZipFile(docx_path, "w") as archive:
        archive.writestr("word/document.xml", xml)

    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "parse.py"), str(docx_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0
    assert (tmp_path / "valid-debrief" / "transcript.json").is_file()
