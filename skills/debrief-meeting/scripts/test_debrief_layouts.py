"""The export layouts, encodings and turn lengths parse.py must read.

The Teams and Webex shapes follow real exports that are public (Apache-2.0
endjin/TeamsTranscript, bakaburg1/minutemaker). Names and speech are made up.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import parse
import pytest

SCRIPT_DIR = Path(__file__).resolve().parent
BREAK = "<w:r><w:br/></w:r>"


def _run(text: str) -> str:
    return f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'


def _paragraph(*parts: str) -> str:
    return f'<w:p w:rsidR="001073B2">{"".join(parts)}</w:p>'


def _write_docx(path: Path, *paragraphs: str) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", f"<w:body>{''.join(paragraphs)}</w:body>")
    return path


def _spoken(data: dict) -> list[tuple[float | None, str, str]]:
    names = {s["id"]: s["name"] for s in data["speakers"]}
    return [(t["t"], names[t["s"]], t["text"]) for t in data["turns"]]


def test_reads_teams_docx_with_time_range_name_and_speech_on_separate_lines(tmp_path) -> None:
    docx = _write_docx(
        tmp_path / "teams.docx",
        _paragraph(_run("0:0:0.0 --&gt; 0:0:1.250"), BREAK, _run("Alex Rivera"), BREAK, _run("Hi, I am Alex.")),
        _paragraph(_run("0:0:2.90 --&gt; 0:0:4.480"), BREAK, _run("Sam Okafor"), BREAK, _run("Morning.")),
    )
    data = parse.normalize(docx)
    assert _spoken(data) == [
        (0.0, "Alex Rivera", "Hi, I am Alex."),
        (2.9, "Sam Okafor", "Morning."),
    ]
    assert data["warnings"] == []


def test_reads_teams_docx_with_name_and_time_above_the_speech(tmp_path) -> None:
    picture = (
        "<w:r><w:drawing><wp:anchor><wp:positionH><wp:posOffset>576072</wp:posOffset></wp:positionH>"
        "<wp:positionV><wp:posOffset>292608</wp:posOffset></wp:positionV></wp:anchor></w:drawing></w:r>"
    )
    docx = _write_docx(
        tmp_path / "teams.docx",
        _paragraph(picture, _run("Alex Rivera"), _run("   0:10"), BREAK, _run("We moved the budget.")),
        _paragraph(picture, _run("Dr. Sam Okafor"), _run("   1:02:03"), BREAK, _run("Pricing is next.")),
    )
    assert _spoken(parse.normalize(docx)) == [
        (10.0, "Alex Rivera", "We moved the budget."),
        (3723.0, "Dr. Sam Okafor", "Pricing is next."),
    ]


def test_reads_teams_header_of_a_guest_with_a_company_name() -> None:
    text = (
        "Alex Rivera   0:39\nWe moved the budget.\n"
        "Dr. Sam Okafor - Example Research Group   0:46\nPricing is next.\n"
    )
    assert _spoken(parse.normalize_text(text, "docx")) == [
        (39.0, "Alex Rivera", "We moved the budget."),
        (46.0, "Dr. Sam Okafor - Example Research Group", "Pricing is next."),
    ]


def test_keeps_first_line_as_speech_when_a_timed_docx_line_is_no_name(tmp_path) -> None:
    docx = _write_docx(
        tmp_path / "captions.docx",
        _paragraph(_run("0:00:01.0 --&gt; 0:00:04.0"), BREAK, _run("we moved the budget"), BREAK, _run("to next year.")),
    )
    assert _spoken(parse.normalize(docx)) == [(1.0, "Unknown", "we moved the budget to next year.")]


def test_reads_captions_pasted_into_word_with_the_name_before_the_speech(tmp_path) -> None:
    docx = _write_docx(
        tmp_path / "captions.docx",
        _paragraph(_run("1")),
        _paragraph(_run("00:00:01,000 --&gt; 00:00:04,000")),
        _paragraph(_run("Sam Okafor: Hello")),
        _paragraph(_run("there everyone")),
        '<w:p w:rsidR="001073B2"/>',
        _paragraph(_run("2")),
        _paragraph(_run("00:00:05,000 --&gt; 00:00:06,000")),
        _paragraph(_run("Alex Rivera: Yes")),
    )
    assert _spoken(parse.normalize(docx)) == [
        (1.0, "Sam Okafor", "Hello there everyone"),
        (5.0, "Alex Rivera", "Yes"),
    ]


def test_docx_shows_escaped_characters_as_they_were_typed(tmp_path) -> None:
    docx = _write_docx(
        tmp_path / "t.docx",
        _paragraph(_run("Alex Rivera: the R&amp;D budget is &lt; 5k, not &amp;amp;")),
    )
    assert _spoken(parse.normalize(docx))[0][2] == "the R&D budget is < 5k, not &amp;"


def test_vtt_shows_escaped_characters_in_speech_and_names() -> None:
    text = (
        "WEBVTT\n\n00:00:01.000 --> 00:00:04.000\n"
        "<v R&amp;D Lead>Costs &lt;b&gt; are &#60;5k, see ?a=1&copy=2 and AT&T.</v>\n"
    )
    assert _spoken(parse.normalize_text(text, "vtt")) == [
        (1.0, "R&D Lead", "Costs <b> are <5k, see ?a=1&copy=2 and AT&T."),
    ]


def test_reads_webex_speaker_from_the_line_above_the_time() -> None:
    text = (
        'WEBVTT\n\n1 "Alex Rivera" (9017000001)\n00:00:00.649 --> 00:00:03.210\nCan everyone hear me?\n\n'
        '2 "Sam "Sammy" Okafor" (9003000002)\n00:00:03.210 --> 00:00:10.600\n'
        "Yes: loud and clear.\nThe display is still loading.\n\n"
        '3 "Alex Rivera" (9017000001)\n00:00:10.600 --> 00:00:10.950\n\n'
        '4 "Alex Rivera" (9017000001)\n00:00:10.950 --> 00:00:12.000\nGood.\n'
    )
    assert _spoken(parse.normalize_text(text, "vtt")) == [
        (0.649, "Alex Rivera", "Can everyone hear me?"),
        (3.21, 'Sam "Sammy" Okafor', "Yes: loud and clear. The display is still loading."),
        (10.95, "Alex Rivera", "Good."),
    ]


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16"])
@pytest.mark.parametrize("name", ["notes.txt", "notes.vtt"])
def test_first_speaker_survives_every_marked_unicode_encoding(tmp_path, encoding, name) -> None:
    body = {
        "notes.txt": "Zoë Müller: Hello there.\n",
        "notes.vtt": "WEBVTT\n\n00:01.000 --> 00:02.000\nZoë Müller: Hello there.\n",
    }[name]
    path = tmp_path / name
    path.write_bytes(body.encode(encoding))
    assert [s["name"] for s in parse.normalize(path)["speakers"]] == ["Zoë Müller"]


def test_refuses_text_in_a_legacy_encoding_instead_of_garbling_names(tmp_path) -> None:
    path = tmp_path / "old.txt"
    path.write_bytes("Zoë Müller: Hello there.\n".encode("cp1252"))
    with pytest.raises(SystemExit) as exit_info:
        parse.read_source(path)
    assert exit_info.value.code.startswith(f"{path} is not UTF-8 or UTF-16 text: ")
    assert "\n" not in exit_info.value.code


def _damaged_docx(path: Path, damage: str) -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", _paragraph(_run("Alex Rivera: hello " * 200)))
    raw = bytearray(path.read_bytes())
    central = raw.rindex(b"PK\x01\x02")
    if damage == "data":
        start = 30 + len("word/document.xml")
        raw[start : start + 40] = b"\xff" * 40
    elif damage == "encrypted":
        raw[6] |= 1
        raw[central + 8] |= 1
    else:
        raw[8] = raw[central + 10] = 99
    path.write_bytes(raw)
    return path


@pytest.mark.parametrize("damage", ["data", "encrypted", "unknown-method"])
def test_refuses_an_unreadable_docx_member_in_one_line(tmp_path, damage) -> None:
    path = _damaged_docx(tmp_path / "damaged.docx", damage)
    with pytest.raises(SystemExit) as exit_info:
        parse.read_source(path)
    assert exit_info.value.code.startswith(f"{path} is not a readable .docx file: ")
    assert "\n" not in exit_info.value.code


def test_transcript_json_is_utf8_whatever_the_locale(tmp_path) -> None:
    source = tmp_path / "t.txt"
    source.write_text("Zoë Müller: Hello there.\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "parse.py"), str(source)],
        capture_output=True,
        env={**os.environ, "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0", "LC_ALL": "C"},
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    written = (tmp_path / "t-debrief" / "transcript.json").read_bytes()
    assert json.loads(written.decode("utf-8"))["speakers"][0]["name"] == "Zoë Müller"


def _monologue(minutes: int) -> str:
    cues = [
        f"{m:02d}:{s:02d}.000 --> {m:02d}:{s + 9:02d}.000\nAlex Rivera: point {m} {s}"
        for m in range(minutes)
        for s in range(0, 60, 10)
    ]
    end = f"{minutes:02d}:00.000 --> {minutes:02d}:05.000\nSam Okafor: Thanks."
    return "WEBVTT\n\n" + "\n\n".join([*cues, end]) + "\n"


def test_long_speech_is_cut_into_turns_a_timecode_can_find() -> None:
    data = parse.normalize_text(_monologue(10), "vtt")
    alex = [t for t in data["turns"] if t["s"] == data["speakers"][0]["id"]]
    assert [t["t"] for t in alex] == [60.0 * m for m in range(10)]
    assert [t["i"] for t in data["turns"]] == list(range(11))


def test_cutting_long_speech_leaves_the_speaking_statistics_alone() -> None:
    data = parse.normalize_text(_monologue(10), "vtt")
    alex = data["speakers"][0]
    assert (alex["turns"], alex["longest_turn"], alex["seconds"]) == (1, 599.0, 599.0)
    assert data["matrix"] == {alex["id"]: {data["speakers"][1]["id"]: 1}}


def test_long_speech_leaves_no_silent_gap_in_the_participation_strip() -> None:
    data = parse.normalize_text(_monologue(10), "vtt")
    slots = [slot["by"] for slot in data["buckets"]["series"]]
    assert all(slots)
    assert sum(sum(by.values()) for by in slots) == data["meta"]["words"]
