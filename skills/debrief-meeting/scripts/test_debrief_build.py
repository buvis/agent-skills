"""Rules build.py must hold: run with `python3 -m pytest scripts/test_build.py -q`."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import build
import pytest


def _make_template(tmp_path: Path) -> Path:
    template = tmp_path / "template.html"
    template.write_text("__MEETING_PAYLOAD__", encoding="utf-8")
    return template


def _load_payload(out_path: Path) -> dict:
    return json.loads(out_path.read_text(encoding="utf-8"))


def _run_main(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workdir: Path, out_path: Path
) -> None:
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir), "--out", str(out_path)])
    build.main()


def test_applies_windows_path_replacement_without_regex_error() -> None:
    turns = [{"text": "config lives at old-path"}]
    corrections = [{"from": "old-path", "to": "C:\\Temp"}]

    log = build.apply_corrections(turns, corrections)

    assert turns[0]["text"] == "config lives at C:\\Temp"
    assert log[0]["applied"] == 1


def test_returns_zero_applied_count_when_from_text_matches_nothing() -> None:
    turns = [{"text": "hello world"}]
    corrections = [{"from": "zzz_no_match_zzz", "to": "replacement"}]

    log = build.apply_corrections(turns, corrections)

    assert log == [
        {
            "kind": "text",
            "from": "zzz_no_match_zzz",
            "to": "replacement",
            "reason": None,
            "applied": 0,
        },
    ]
    assert turns[0]["text"] == "hello world"


def test_reports_extract_ran_false_and_warns_when_extract_json_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    out_path = tmp_path / "out" / "debrief.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    payload = _load_payload(out_path)
    assert payload["extract_ran"] is False
    warnings = payload["transcript"]["warnings"]
    assert isinstance(warnings, list)
    assert all(isinstance(w, str) for w in warnings)
    assert (
        "the extraction step (extract.json) hasn't run — building the transcript view only"
        in warnings
    )


def test_truncated_extract_json_exits_with_single_line_message_naming_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    extract_file = workdir / "extract.json"
    invalid_json = '{"decisions": ['
    extract_file.write_text(invalid_json, encoding="utf-8")
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    with pytest.raises(json.JSONDecodeError) as decode_err:
        json.loads(invalid_json)

    assert excinfo.value.args == (
        f"{extract_file} is not valid JSON: {decode_err.value}",
    )


def test_creates_missing_parent_directories_for_out_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    out_path = tmp_path / "nested" / "sub" / "debrief.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    assert out_path.is_file()


def test_warns_about_unknown_extract_json_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    (workdir / "extract.json").write_text(
        json.dumps({"bogus_key": []}), encoding="utf-8"
    )
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    payload = _load_payload(out_path)
    assert payload["extract_ran"] is True
    warnings = payload["transcript"]["warnings"]
    assert any("bogus_key" in w for w in warnings)


def test_warns_about_correction_matching_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "hello world"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps(
            {"corrections": [{"from": "zzz_no_match_zzz", "to": "replacement"}]}
        ),
        encoding="utf-8",
    )
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    warnings = _load_payload(out_path)["transcript"]["warnings"]
    assert any("zzz_no_match_zzz" in w for w in warnings)


def test_no_transcript_text_can_reach_the_html_tokenizer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "benign <!--<script> tail"}]}),
        encoding="utf-8",
    )
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    assert "<" not in out_path.read_text(encoding="utf-8")


def test_backslash_correction_produces_page_without_regex_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "find it in old-path now"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": [{"from": "old-path", "to": "C:\\Temp"}]}),
        encoding="utf-8",
    )
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    assert out_path.is_file()


def test_truncated_transcript_json_exits_with_single_line_message_naming_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text('{"turns": [', encoding="utf-8")
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert str(workdir / "transcript.json") in message
    assert not (workdir / "debrief.html").exists()


def test_transcript_json_missing_turns_key_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(json.dumps({}), encoding="utf-8")
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def _refusal_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workdir: Path
) -> str:
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()
    return message


@pytest.mark.parametrize("turns", ["abc", {"i": 0, "text": "ok"}])
@pytest.mark.parametrize(
    "extract",
    [None, {"corrections": [{"from": "a", "to": "b"}]}],
    ids=["no_extract", "with_correction"],
)
def test_turns_value_that_is_not_a_list_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    turns: object,
    extract: dict | None,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    source = workdir / "transcript.json"
    source.write_text(json.dumps({"turns": turns}), encoding="utf-8")
    if extract is not None:
        (workdir / "extract.json").write_text(json.dumps(extract), encoding="utf-8")

    message = _refusal_message(tmp_path, monkeypatch, workdir)

    assert message == (
        f"{source} has a malformed 'turns' value: expected a list of turn objects"
    )
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("position", [1, 2])
@pytest.mark.parametrize(
    "bad_turn",
    [
        {"text": "hi"},
        {"i": "1", "text": "hi"},
        {"i": True, "text": "hi"},
        {"i": 1},
        {"i": 1, "text": None},
        {"i": 1, "text": 5},
        {"i": 1.5, "text": "hi"},
        "hi",
    ],
)
def test_malformed_turn_exits_with_single_line_message_naming_its_position(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bad_turn: object,
    position: int,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    source = workdir / "transcript.json"
    valid = [{"i": n, "text": "ok"} for n in range(position)]
    source.write_text(json.dumps({"turns": [*valid, bad_turn]}), encoding="utf-8")
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": [{"from": "ok", "to": "fine", "turn": 0}]}),
        encoding="utf-8",
    )

    message = _refusal_message(tmp_path, monkeypatch, workdir)

    assert message == (
        f"{source} has a malformed turn at position {position}: "
        "each turn needs an integer 'i' and a string 'text'"
    )


def _assert_refused_as_not_utf8(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_file: Path
) -> None:
    with pytest.raises(UnicodeDecodeError) as decode_err:
        bad_file.read_bytes().decode("utf-8")

    message = _refusal_message(tmp_path, monkeypatch, bad_file.parent)

    assert message == f"{bad_file} is not UTF-8 text: {decode_err.value}"


def test_non_utf8_transcript_json_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    source = workdir / "transcript.json"
    source.write_text(json.dumps({"turns": []}), encoding="utf-16")

    _assert_refused_as_not_utf8(tmp_path, monkeypatch, source)


def test_non_utf8_extract_json_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    extract_file = workdir / "extract.json"
    extract_file.write_text(json.dumps({}), encoding="utf-16")

    _assert_refused_as_not_utf8(tmp_path, monkeypatch, extract_file)


def test_extract_json_as_list_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    (workdir / "extract.json").write_text(json.dumps([1, 2]), encoding="utf-8")
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_extract_json_as_null_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": []}), encoding="utf-8"
    )
    (workdir / "extract.json").write_text(json.dumps(None), encoding="utf-8")
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_extract_json_corrections_as_string_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "hello world"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": "oops"}), encoding="utf-8"
    )
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_corrections_list_with_non_dict_entry_exits_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "old-path lives here"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps(
            {
                "corrections": [
                    {"from": "old-path", "to": "new-path"},
                    "not-a-correction-object",
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_confirmed_correction_entry_with_non_string_from_rejected_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "old-path lives here"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": [{"from": 5, "to": "x"}]}),
        encoding="utf-8",
    )
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_confirmed_correction_entry_with_non_string_to_rejected_with_single_line_message(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "old-path lives here"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": [{"from": "old", "to": 5}]}),
        encoding="utf-8",
    )
    monkeypatch.setattr(build, "TEMPLATE", _make_template(tmp_path))
    monkeypatch.setattr(sys, "argv", ["build.py", str(workdir)])

    with pytest.raises(SystemExit) as excinfo:
        build.main()

    assert excinfo.value.code
    assert len(excinfo.value.args) == 1
    message = str(excinfo.value.args[0])
    assert "\n" not in message
    assert "Traceback" not in message
    assert not (workdir / "debrief.html").exists()


def test_valid_correction_entry_still_applies_when_extract_json_is_well_formed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "old-path lives here"}]}),
        encoding="utf-8",
    )
    (workdir / "extract.json").write_text(
        json.dumps({"corrections": [{"from": "old-path", "to": "new-path"}]}),
        encoding="utf-8",
    )
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, workdir, out_path)

    payload = _load_payload(out_path)
    assert payload["transcript"]["turns"][0]["text"] == "new-path lives here"


def _make_workdir(tmp_path: Path, extract: object) -> Path:
    workdir = tmp_path / "meeting"
    workdir.mkdir()
    (workdir / "transcript.json").write_text(
        json.dumps({"turns": [{"i": 0, "text": "hello"}]}), encoding="utf-8"
    )
    (workdir / "extract.json").write_text(json.dumps(extract), encoding="utf-8")
    return workdir


@pytest.mark.parametrize(
    ("extract", "where", "expected"),
    [
        ({"actions": "call reporting"}, "actions", "a list"),
        ({"actions": {"action": "call"}}, "actions", "a list"),
        ({"actions": ["call reporting"]}, "actions[0]", "an object"),
        ({"actions": [{"action": "call"}, None]}, "actions[1]", "an object"),
        ({"actions": [{"action": ["call"]}]}, "actions[0].action", "text"),
        ({"actions": [{"t": "12:30"}]}, "actions[0].t", "a number"),
        ({"actions": [{"t": True}]}, "actions[0].t", "a number"),
        ({"questions": [{"answered": "no"}]}, "questions[0].answered", "true or false"),
        ({"tldr": "one line"}, "tldr", "a list"),
        ({"tldr": [None]}, "tldr[0]", "text"),
        ({"summary": ["one", "two"]}, "summary", "a string"),
        ({"meta": "Budget sync"}, "meta", "an object"),
        ({"meta": {"title": {"en": "Sync"}}}, "meta.title", "text"),
        ({"topics": [{"notes": "one note"}]}, "topics[0].notes", "a list"),
        ({"entities": {"systems": "SQL Server"}}, "entities.systems", "a list"),
        ({"entities": {"metrics": ["42k"]}}, "entities.metrics[0]", "an object"),
        ({"quality": {"on_topic_ratio": "80%"}}, "quality.on_topic_ratio", "a number"),
        (
            {"decisions": [{"alternatives": ["SQL Server"]}]},
            "decisions[0].alternatives[0]",
            "an object",
        ),
        ({"corrections": [{"from": "a", "to": "b", "turn": "0"}]}, "corrections[0].turn", "a turn number"),
    ],
)
def test_refuses_a_value_the_page_cannot_show_and_names_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    extract: dict,
    where: str,
    expected: str,
) -> None:
    workdir = _make_workdir(tmp_path, extract)

    message = _refusal_message(tmp_path, monkeypatch, workdir)

    assert message == (
        f"{workdir / 'extract.json'} has a malformed '{where}' value: expected {expected}"
    )


def test_accepts_null_for_a_field_without_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    extract = {
        "agenda": None,
        "actions": [{"action": "call", "assignee": None, "due": None, "t": None}],
        "quality": {"on_topic_ratio": None},
        "corrections": None,
    }
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, _make_workdir(tmp_path, extract), out_path)

    payload = _load_payload(out_path)
    assert payload["extract"] == extract
    assert payload["transcript"].get("warnings") is None


def test_accepts_any_named_group_of_entities_as_text_or_objects(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    extract = {"entities": {"projects": ["Atlas"], "tickets": [4711], "vendors": [{"name": "Acme"}]}}
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, _make_workdir(tmp_path, extract), out_path)

    assert _load_payload(out_path)["transcript"].get("warnings") is None


def test_warns_once_about_a_misspelled_field_of_many_items(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    extract = {"actions": [{"task": "call"}, {"task": "write"}], "meta": {"titel": "Sync"}}
    out_path = tmp_path / "out.html"

    _run_main(tmp_path, monkeypatch, _make_workdir(tmp_path, extract), out_path)

    assert _load_payload(out_path)["transcript"]["warnings"] == [
        "extract.json has unknown key 'actions[].task' — the page will ignore it",
        "extract.json has unknown key 'meta.titel' — the page will ignore it",
    ]


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
@pytest.mark.parametrize("key", ["t", "unknown"])
def test_refuses_a_number_the_browser_cannot_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, constant: str, key: str
) -> None:
    workdir = _make_workdir(tmp_path, {})
    extract_file = workdir / "extract.json"
    extract_file.write_text(f'{{"actions": [{{"{key}": {constant}}}]}}', encoding="utf-8")

    message = _refusal_message(tmp_path, monkeypatch, workdir)

    assert message == f"{extract_file} is not valid JSON: {constant} is not a JSON number"


def test_failed_build_keeps_the_page_that_exists(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workdir = _make_workdir(tmp_path, {"email": "half an emoji \ud83d"})
    out_path = tmp_path / "out.html"
    out_path.write_text("the page of yesterday", encoding="utf-8")

    with pytest.raises(SystemExit) as excinfo:
        _run_main(tmp_path, monkeypatch, workdir, out_path)

    assert str(excinfo.value.code).startswith(f"{workdir} holds text that is not valid Unicode: ")
    assert "\n" not in str(excinfo.value.code)
    assert out_path.read_text(encoding="utf-8") == "the page of yesterday"


def test_build_accepts_exactly_the_fields_the_skill_documents() -> None:
    skill = (Path(build.__file__).parent.parent / "SKILL.md").read_text(encoding="utf-8")
    documented = json.loads(skill.split("```json\n")[1].split("```")[0])

    assert build.check_shape(documented, build.SCHEMA, "", Path("extract.json")) == []
    assert documented.keys() == build.SCHEMA.keys()
