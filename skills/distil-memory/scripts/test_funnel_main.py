"""Tests for funnel.main()'s end-to-end CLI wiring: transcript selection,
triage, the yield report it prints and writes to disk, and the flags it
declares."""

import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import ModuleType

import corpus
import funnel
import pytest

from funnel_test_helpers import (
    _SLICE_ONE,
    _SLICE_TWO,
    FakeSessionData,
    make_corpus,
    make_transcript_parser_module,
    write_transcript,
)


def test_main_passes_days_all_project_flags_through_to_select_transcripts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = []

    def fake_select_transcripts(**kwargs):
        calls.append(kwargs)
        return []

    monkeypatch.setattr(corpus, "select_transcripts", fake_select_transcripts)
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (ModuleType("stub"), "0.2.2"))

    exit_code = funnel.main(["--days", "7", "--all", "--project", "myproj"])

    assert exit_code == 0
    assert len(calls) == 1
    assert calls[0]["days"] == 7
    assert calls[0]["all"] is True
    assert calls[0]["project"] == "myproj"


def test_main_with_argv_none_falls_back_to_sys_argv_and_default_flags(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["funnel.py", "--dry-run"])
    calls = []

    def fake_select_transcripts(**kwargs):
        calls.append(kwargs)
        return []

    monkeypatch.setattr(corpus, "select_transcripts", fake_select_transcripts)
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (ModuleType("stub"), "0.2.2"))

    exit_code = funnel.main()

    assert exit_code == 0
    assert len(calls) == 1
    assert calls[0]["days"] == 30
    assert calls[0]["all"] is False
    assert calls[0]["project"] is None


def test_main_returns_nonzero_and_prints_message_when_select_transcripts_raises_stale_parser_error(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", tmp_path / "projects")

    def raise_stale(*args, **kwargs):
        raise corpus.StaleParserError("no claude-checkup versions found")

    monkeypatch.setattr(corpus, "resolve_parser", raise_stale)

    exit_code = funnel.main([])

    assert exit_code != 0
    captured = capsys.readouterr()
    assert "no claude-checkup versions found" in (captured.out + captured.err)


def test_main_normal_run_prints_and_writes_report_matching_render_yield_and_reflects_triage_discards(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    projects_root = tmp_path / "claude_projects"
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", projects_root)
    project_dir = projects_root / "aaaa-myproj"

    def write_jsonl(filename, texts):
        write_transcript(project_dir, filename, "".join(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}}) + "\n" for t in texts))
    now = datetime.now(timezone.utc)
    write_jsonl("t1.jsonl", ["we measured this", "and confirmed that"])
    write_jsonl("t2.jsonl", ["nothing notable here"])

    module, version = make_transcript_parser_module(
        {
            "t1.jsonl": FakeSessionData(latest=now - timedelta(days=1)),
            "t2.jsonl": FakeSessionData(latest=now - timedelta(days=1)),
        }
    )
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (module, version))

    def fake_run(cmd, **kwargs):
        snippet = json.loads(kwargs["input"].rsplit("\n", 1)[-1])
        if snippet == "and confirmed that":
            return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="transient", stderr="")
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="durable", stderr="")

    monkeypatch.setattr(funnel.subprocess, "run", fake_run)

    exit_code = funnel.main([])

    assert exit_code == 0
    expected_counts = {
        "transcripts_read": 2,
        "slices_matched": 2,
        "slices_kept": 2,
        "survivors": 1,
        "unclassified": 0,
        "claude_checkup_version": version,
    }
    expected_report = funnel.render_yield(expected_counts)

    captured = capsys.readouterr()
    assert expected_report in captured.out

    report_files = sorted((tmp_path / "docs" / "dev" / "project-management" / "audit-results").glob("distil-memory-*.md"))
    assert len(report_files) == 1
    assert report_files[0].read_text() == expected_report


def test_main_dry_run_makes_no_model_call_and_prints_and_writes_report_matching_render_yield(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    projects_root = tmp_path / "claude_projects"
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", projects_root)
    project_dir = projects_root / "aaaa-myproj"

    now = datetime.now(timezone.utc)
    write_transcript(
        project_dir,
        "t1.jsonl",
        json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "we measured this"}]}})
        + "\n",
    )

    module, version = make_transcript_parser_module(
        {"t1.jsonl": FakeSessionData(latest=now - timedelta(days=1))}
    )
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (module, version))

    def fail_if_called(*args, **kwargs):
        raise AssertionError("dry run must not invoke subprocess (no model calls of any tier)")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    exit_code = funnel.main(["--dry-run"])

    assert exit_code == 0
    expected_counts = {
        "transcripts_read": 1,
        "slices_matched": 1,
        "slices_kept": 1,
        "survivors": None,
        "claude_checkup_version": version,
    }
    expected_report = funnel.render_yield(expected_counts)

    captured = capsys.readouterr()
    assert expected_report in captured.out
    assert "survivors: n/a" in captured.out

    report_files = sorted((tmp_path / "docs" / "dev" / "project-management" / "audit-results").glob("distil-memory-*.md"))
    assert len(report_files) == 1
    assert report_files[0].read_text() == expected_report


def _expected_known_counts(version, survivors=None):
    return {
        "transcripts_read": 1,
        "slices_matched": 1,
        "slices_kept": 1,
        "survivors": survivors,
        "claude_checkup_version": version,
    }


@pytest.fixture
def known_counts_transcript(tmp_path, monkeypatch):
    """A single-transcript corpus with one known assistant text block
    ("we measured this"): transcripts_read=1, slices_matched=1,
    slices_kept=1, regardless of how the judge call fails."""
    monkeypatch.chdir(tmp_path)
    projects_root = tmp_path / "claude_projects"
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", projects_root)
    project_dir = projects_root / "aaaa-myproj"
    now = datetime.now(timezone.utc)
    write_transcript(
        project_dir,
        "t1.jsonl",
        json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "we measured this"}]}})
        + "\n",
    )
    module, version = make_transcript_parser_module(
        {"t1.jsonl": FakeSessionData(latest=now - timedelta(days=1))}
    )
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (module, version))
    return version


@pytest.fixture
def timed_out_judge(monkeypatch):
    """Monkeypatches funnel.subprocess.run so the claude CLI invocation
    times out, embedding a sentinel value in the command so a leak of
    transcript slice text into stderr would be caught. Returns the
    sentinel string."""
    sentinel = "SENTINEL-TRANSCRIPT-SLICE-9f3c1a-do-not-leak"

    def fake_run(cmd, **kwargs):
        raise subprocess.TimeoutExpired(cmd=[*cmd, sentinel], timeout=120)

    monkeypatch.setattr(funnel.subprocess, "run", fake_run)
    return sentinel


def _fail_with_runtime_error(cmd, **kwargs):
    return subprocess.CompletedProcess(args=cmd, returncode=1, stdout="", stderr="claude cli exploded")


def _fail_with_missing_binary(cmd, **kwargs):
    raise FileNotFoundError("[Errno 2] No such file or directory: 'claude'")


def _fail_with_timeout(cmd, **kwargs):
    raise subprocess.TimeoutExpired(cmd=cmd, timeout=120)


@pytest.mark.parametrize(
    "fake_run, expected_stderr_substring, expected_triage_error",
    [
        (_fail_with_runtime_error, "claude cli exploded", "claude cli exploded"),
        (
            _fail_with_missing_binary,
            "No such file or directory",
            "[Errno 2] No such file or directory: 'claude'",
        ),
        (_fail_with_timeout, "claude timed out after 120s", "claude timed out after 120s"),
    ],
    ids=["runtime_error", "missing_binary", "timeout"],
)
def test_main_prints_known_counts_and_survivors_n_a_and_writes_stderr_and_returns_nonzero_when_judge_fails(
    known_counts_transcript, monkeypatch, capsys, fake_run, expected_stderr_substring, expected_triage_error
):
    monkeypatch.setattr(funnel.subprocess, "run", fake_run)

    exit_code = funnel.main([])

    assert exit_code != 0
    expected_report = funnel.render_yield(
        _expected_known_counts(known_counts_transcript), triage_error=expected_triage_error
    )

    captured = capsys.readouterr()
    assert expected_report in captured.out
    assert "survivors: n/a" in captured.out
    assert expected_stderr_substring in captured.err
    assert "triage_error:" in captured.out
    assert "How to proceed:" not in captured.out


def test_main_saved_report_names_the_triage_error_when_the_judge_call_fails(
    known_counts_transcript, monkeypatch, tmp_path
):
    """Pins the requirement against the file on disk, not just stdout: the
    saved report is the artifact a later reader keeps, and must carry the
    same `triage_error:` line and failure note as the printed one."""
    monkeypatch.setattr(funnel.subprocess, "run", _fail_with_runtime_error)

    exit_code = funnel.main([])

    assert exit_code == 1
    report_files = sorted((tmp_path / "docs" / "dev" / "project-management" / "audit-results").glob("distil-memory-*.md"))
    assert len(report_files) == 1
    report_text = report_files[0].read_text()
    assert "triage_error: claude cli exploded" in report_text
    assert report_text.rstrip("\n").splitlines()[-1] == funnel._TRIAGE_FAILURE_NOTE
    assert "How to proceed:" not in report_text


def test_run_triage_returns_the_surviving_slices_with_a_matching_count_and_no_error(monkeypatch):
    """Two of three slices survive, so the reported count can only be right
    by counting them: a capped `min(len(survivors), 1)` or a hardcoded 1 both
    fail here, and the count-equals-length relation is asserted directly so no
    run can report a survivor total that disagrees with the list it hands
    back."""
    transient_slice = funnel.Slice(
        text="the test suite passed again", transcript=Path("t.jsonl"), line_no=1, marker="confirmed"
    )
    durable_slice = funnel.Slice(
        text="the config lives at /etc/foo", transcript=Path("t.jsonl"), line_no=2, marker="verified"
    )
    other_durable_slice = funnel.Slice(
        text="the cheap tier is haiku", transcript=Path("t.jsonl"), line_no=3, marker="measured"
    )

    judge_calls = []

    def fake_run(cmd, **kwargs):
        judge_calls.append(cmd)
        snippet = json.loads(kwargs["input"].rsplit("\n", 1)[-1])
        verdict = "transient" if snippet == transient_slice.text else "durable"
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout=verdict, stderr="")

    monkeypatch.setattr(funnel.subprocess, "run", fake_run)

    survivors, survivors_count, unclassified_count, error = funnel._run_triage(
        [transient_slice, durable_slice, other_durable_slice]
    )

    assert survivors == [durable_slice, other_durable_slice]
    assert survivors_count == 2
    assert survivors_count == len(survivors)
    assert unclassified_count == 0
    assert error is None
    # Each slice is judged once. Deriving the count from a second triage pass
    # would double the cheap-tier bill and let a judge that changed its mind
    # report a count that does not match the survivors returned.
    assert len(judge_calls) == 3


def test_run_triage_returns_no_slices_and_a_zero_count_for_an_empty_kept_list(monkeypatch):
    def fail_if_called(*args, **kwargs):
        raise AssertionError("an empty kept list must reach no judge")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    survivors, survivors_count, unclassified_count, error = funnel._run_triage([])

    # an empty candidate set is not an all-unclassified failure
    assert survivors == []
    assert survivors_count == 0
    assert unclassified_count == 0
    assert error is None


@pytest.mark.parametrize(
    "fake_run, expected_error_substring",
    [
        (_fail_with_runtime_error, "claude cli exploded"),
        (_fail_with_missing_binary, "No such file or directory"),
        (_fail_with_timeout, "claude timed out after 120s"),
    ],
    ids=["runtime_error", "missing_binary", "timeout"],
)
def test_run_triage_returns_no_slices_and_a_none_count_when_the_judge_call_fails(
    monkeypatch, fake_run, expected_error_substring
):
    monkeypatch.setattr(funnel.subprocess, "run", fake_run)
    slice_ = funnel.Slice(text="we measured this", transcript=Path("t.jsonl"), line_no=1, marker="measured")

    survivors, survivors_count, unclassified_count, error = funnel._run_triage([slice_])

    assert survivors == []
    assert survivors_count is None
    assert unclassified_count is None
    assert expected_error_substring in error


def test_main_reports_persistence_failure_to_stderr_and_returns_nonzero_when_writing_report_raises_oserror(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    projects_root = tmp_path / "claude_projects"
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", projects_root)
    project_dir = projects_root / "aaaa-myproj"
    now = datetime.now(timezone.utc)
    write_transcript(
        project_dir,
        "t1.jsonl",
        json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "we measured this"}]}})
        + "\n",
    )
    module, version = make_transcript_parser_module(
        {"t1.jsonl": FakeSessionData(latest=now - timedelta(days=1))}
    )
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (module, version))

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="durable", stderr="")

    monkeypatch.setattr(funnel.subprocess, "run", fake_run)

    def raise_oserror(*args, **kwargs):
        raise OSError("no space left on device")

    monkeypatch.setattr(Path, "mkdir", raise_oserror)
    monkeypatch.setattr(Path, "write_text", raise_oserror)

    exit_code = funnel.main([])

    assert exit_code != 0
    expected_counts = {
        "transcripts_read": 1,
        "slices_matched": 1,
        "slices_kept": 1,
        "survivors": 1,
        "unclassified": 0,
        "claude_checkup_version": version,
    }
    expected_report = funnel.render_yield(expected_counts)

    captured = capsys.readouterr()
    assert expected_report in captured.out
    assert str(Path("docs/dev/project-management/audit-results")) in captured.err


def test_main_writes_report_under_the_repository_root_and_prints_its_absolute_path_when_run_from_a_deeply_nested_cwd(
    tmp_path, monkeypatch, capsys
):
    repo_root = tmp_path / "myrepo"
    (repo_root / ".git").mkdir(parents=True)
    nested_cwd = repo_root / "a" / "b" / "c"
    nested_cwd.mkdir(parents=True)
    monkeypatch.chdir(nested_cwd)

    monkeypatch.setattr(corpus, "select_transcripts", lambda **kwargs: [])
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (ModuleType("stub"), "0.2.2"))

    def fail_if_called(*args, **kwargs):
        raise AssertionError("must not invoke the claude CLI")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    exit_code = funnel.main([])

    assert exit_code == 0

    nested_audit_dir = nested_cwd / "docs" / "dev" / "project-management" / "audit-results"
    assert not nested_audit_dir.exists()

    report_dir = repo_root / "docs" / "dev" / "project-management" / "audit-results"
    report_files = sorted(report_dir.glob("distil-memory-*.md"))
    assert len(report_files) == 1

    # The printed path must be the *absolute* path to the file that was
    # actually written. A relative print (e.g. bare "docs/dev/project-management/audit-results/...")
    # would not equal this string, which already carries the tmp_path prefix.
    captured = capsys.readouterr()
    assert str(report_files[0]) in captured.out


def test_main_falls_back_to_cwd_dev_local_audit_results_when_no_ancestor_directory_contains_a_git_entry(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(corpus, "select_transcripts", lambda **kwargs: [])
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (ModuleType("stub"), "0.2.2"))

    def fail_if_called(*args, **kwargs):
        raise AssertionError("must not invoke the claude CLI")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    exit_code = funnel.main([])

    assert exit_code == 0
    report_files = sorted((tmp_path / "docs" / "dev" / "project-management" / "audit-results").glob("distil-memory-*.md"))
    assert len(report_files) == 1


def test_main_help_declares_exactly_the_days_all_project_dry_run_and_distil_flags(capsys):
    with pytest.raises(SystemExit):
        funnel.main(["--help"])

    captured = capsys.readouterr()
    help_text = captured.out + captured.err
    long_flags = set(re.findall(r"--[a-z][a-z-]*", help_text))

    assert long_flags == {
        "--days",
        "--all",
        "--project",
        "--dry-run",
        "--distil",
        "--distil-limit",
        "--help",
    }


def test_parse_args_defaults_distil_off_and_the_distil_limit_to_25():
    args = funnel._parse_args([])

    assert args.distil is False
    assert args.distil_limit == 25


def test_parse_args_accepts_distil_with_a_zero_limit_meaning_no_cap():
    args = funnel._parse_args(["--distil", "--distil-limit", "0"])

    assert args.distil is True
    assert args.distil_limit == 0


def test_parse_args_accepts_a_distil_limit_far_above_the_default():
    """Only a negative limit is refused. Rejecting anything above the default
    25 would make every larger cap unusable, and the refusal must not come
    from enumerating the allowed values."""
    args = funnel._parse_args(["--distil-limit", "500"])

    assert args.distil_limit == 500


@pytest.mark.parametrize("limit", ["-1", "-5", "-100"], ids=["minus_one", "minus_five", "minus_hundred"])
def test_main_rejects_a_negative_distil_limit_with_a_usage_error_before_reading_any_transcript(
    monkeypatch, capsys, limit
):
    """Every negative limit is refused, not just the literal -1. Enumerating
    the rejected values (`if number == -1`) lets `--distil-limit -5` through,
    and `survivors[:-5]` silently drops five survivors while reporting a
    nonsense skipped_by_limit."""

    def fail_if_called(*args, **kwargs):
        raise AssertionError("a negative --distil-limit must be refused at parse time")

    monkeypatch.setattr(corpus, "resolve_parser", fail_if_called)

    with pytest.raises(SystemExit) as exc_info:
        funnel.main(["--distil-limit", limit])

    assert exc_info.value.code == 2
    captured = capsys.readouterr()
    error_text = (captured.out + captured.err).lower()
    assert "--distil-limit" in error_text
    # A module that never declared the flag also exits 2, naming it in an
    # "unrecognized arguments" message. The refusal has to be about the
    # value, otherwise this test cannot tell the two apart.
    assert "unrecognized" not in error_text
    assert any(stem in error_text for stem in ("negativ", "invalid", "must", "cannot", "at least"))


def test_main_notes_to_stderr_that_distil_is_ignored_only_when_it_is_combined_with_dry_run(
    tmp_path, monkeypatch, capsys
):
    """All three legs, because "only when" is the claim: no note without
    --distil, no note for --distil on its own (that run is not ignoring
    anything), and a note only for the combination."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(corpus, "select_transcripts", lambda **kwargs: [])
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (ModuleType("stub"), "0.2.2"))

    assert funnel.main(["--dry-run"]) == 0
    assert "--distil" not in capsys.readouterr().err

    assert funnel.main(["--distil"]) == 0
    assert "--distil" not in capsys.readouterr().err

    assert funnel.main(["--dry-run", "--distil"]) == 0
    assert "--distil" in capsys.readouterr().err


def test_main_with_distil_still_selects_transcripts_over_the_requested_days_and_still_judges_them(
    known_counts_transcript, monkeypatch, capsys
):
    """Passing --distil must not rewrite the other flags. A main() that
    quietly sets dry_run=True and days=distil_limit turns a real 90-day run
    into a 25-day dry run that never calls the judge and reports
    `survivors: n/a` - and every existing flag test still passes, because none
    of them passes --distil. Only the cheap tier is counted: triage judges the
    one slice once, whatever the distil stage then asks the strong tier."""
    calls = []
    real_select_transcripts = corpus.select_transcripts

    def recording_select_transcripts(**kwargs):
        calls.append(kwargs)
        return real_select_transcripts(**kwargs)

    monkeypatch.setattr(corpus, "select_transcripts", recording_select_transcripts)

    judge_calls = []

    def fake_run(cmd, **kwargs):
        judge_calls.append(cmd)
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="durable", stderr="")

    monkeypatch.setattr(funnel.subprocess, "run", fake_run)

    exit_code = funnel.main(["--distil", "--days", "90"])

    assert exit_code == 0
    assert len(calls) == 1
    assert calls[0]["days"] == 90
    assert len([cmd for cmd in judge_calls if cmd[cmd.index("--model") + 1] == "haiku"]) == 1
    captured = capsys.readouterr()
    assert "survivors: 1" in captured.out
    assert "survivors: n/a" not in captured.out


def test_main_never_leaks_transcript_slice_text_to_stderr_when_claude_cli_times_out(
    known_counts_transcript, timed_out_judge, capsys
):
    sentinel = timed_out_judge

    exit_code = funnel.main([])

    assert exit_code != 0
    expected_report = funnel.render_yield(
        _expected_known_counts(known_counts_transcript), triage_error="claude timed out after 120s"
    )

    captured = capsys.readouterr()
    assert expected_report in captured.out
    assert "survivors: n/a" in captured.out
    assert sentinel not in captured.err
    assert "triage_error:" in captured.out
    assert "How to proceed:" not in captured.out


def test_main_stderr_still_states_the_timeout_duration_when_claude_cli_times_out(
    known_counts_transcript, timed_out_judge, capsys
):
    sentinel = timed_out_judge

    exit_code = funnel.main([])

    assert exit_code != 0
    captured = capsys.readouterr()
    assert sentinel not in captured.err
    assert "120" in captured.err


def _triage_replies(replies: dict[str, str]):
    """A `subprocess.run` stand-in answering each cheap-tier triage call with
    the reply mapped to its snippet. Any other call fails the test: a run whose
    triage produced nothing usable must not go on to distil."""

    def fake_run(cmd, **kwargs):
        if cmd[cmd.index("--model") + 1] != "haiku":
            raise AssertionError("only the cheap-tier triage may be called")
        snippet = json.loads(kwargs["input"].rsplit("\n", 1)[-1])
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout=replies[snippet], stderr="")

    return fake_run


@pytest.mark.parametrize("reply", ["", "Invalid API key"], ids=["empty", "auth_error"])
def test_main_saved_report_names_the_triage_error_when_every_reply_is_unclassified(
    make_corpus, monkeypatch, capsys, reply
):
    """The observed failure: a judge printing nothing, or an auth error, with
    exit 0 reported `survivors: 2` and returned 0, as if both candidates had
    been judged durable."""
    built = make_corpus()
    monkeypatch.setattr(funnel.subprocess, "run", _triage_replies({_SLICE_ONE: reply, _SLICE_TWO: reply}))

    exit_code = funnel.main(["--distil"])

    assert exit_code == 1
    captured = capsys.readouterr()
    assert "unclassified: 2" in captured.out
    assert "proposals: n/a" in captured.out
    assert "triage failed: none of the 2 judge replies was 'transient' or 'durable'" in captured.err
    assert (
        "triage_error: triage failed: none of the 2 judge replies was 'transient' or 'durable'"
        in captured.out
    )
    assert "How to proceed:" not in captured.out
    reports = sorted(built.audit_dir.glob("distil-memory-*.md"))
    assert len(reports) == 1
    report_text = reports[0].read_text()
    assert "unclassified: 2" in report_text
    assert (
        "triage_error: triage failed: none of the 2 judge replies was 'transient' or 'durable'"
        in report_text
    )
    assert "How to proceed:" not in report_text
    assert sorted(built.audit_dir.glob("distil-memory-*-proposals")) == []
    if reply:
        assert reply not in captured.err


def test_main_keeps_an_unclassified_candidate_in_a_mixed_run_and_warns_by_count_only(
    make_corpus, monkeypatch, capsys
):
    make_corpus()
    monkeypatch.setattr(
        funnel.subprocess, "run", _triage_replies({_SLICE_ONE: "durable", _SLICE_TWO: "Invalid API key"})
    )

    exit_code = funnel.main([])

    assert exit_code == 0
    captured = capsys.readouterr()
    assert "survivors: 2" in captured.out
    assert "unclassified: 1" in captured.out
    assert "1 of 2 judge replies were not 'transient' or 'durable'" in captured.err
    assert "Invalid API key" not in captured.err
    assert _SLICE_TWO not in captured.err


def test_main_dry_run_reports_unclassified_as_n_a_and_succeeds(make_corpus, monkeypatch, capsys):
    make_corpus()

    def fail_if_called(*args, **kwargs):
        raise AssertionError("a dry run makes no model call")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    exit_code = funnel.main(["--dry-run"])

    assert exit_code == 0
    assert "unclassified: n/a" in capsys.readouterr().out


_DAMAGED_GOOD_LINE = json.dumps(
    {"type": "assistant", "message": {"content": [{"type": "text", "text": "we measured this"}]}}
)
_DAMAGED_SECRET_TEXT = "we confirmed the production database password is s3cr3t-token"
_DAMAGED_SECRET_LINE = json.dumps(
    {"type": "assistant", "message": {"content": [{"type": "text", "text": _DAMAGED_SECRET_TEXT}]}}
)


def test_main_isolates_non_object_json_and_non_utf8_damage_per_file_and_still_reports_the_valid_transcripts(
    tmp_path, monkeypatch, capsys
):
    """One corpus, four transcripts in this order: a valid transcript first, a
    transcript whose JSON lines parse but are not objects (a bare int and a
    list), a transcript that is not valid UTF-8 at all (its one JSON line
    carries a secret string that must never reach stderr), and a second valid
    transcript last. A scan that still raises on either kind of damage never
    reaches the third or fourth file, so slices_kept would undercount and no
    report would be written; a scan that stops isolating per file at the first
    damaged transcript never reaches the valid transcript placed after it."""
    monkeypatch.chdir(tmp_path)
    projects_root = tmp_path / "claude_projects"
    monkeypatch.setattr(corpus, "_PROJECTS_ROOT", projects_root)
    project_dir = projects_root / "aaaa-myproj"
    project_dir.mkdir(parents=True)

    write_transcript(project_dir, "a_before.jsonl", _DAMAGED_GOOD_LINE + "\n")
    (project_dir / "m_non_object.jsonl").write_bytes(
        b"123\n" b'["a", "list"]\n' b'"a string"\n' + _DAMAGED_SECRET_LINE.encode() + b"\n"
    )
    (project_dir / "n_non_utf8.jsonl").write_bytes(b"\xff\xfe" + _DAMAGED_SECRET_LINE.encode() + b"\n")
    write_transcript(project_dir, "z_after.jsonl", _DAMAGED_GOOD_LINE + "\n")

    recent = FakeSessionData(latest=datetime.now(timezone.utc) - timedelta(days=1))
    module, version = make_transcript_parser_module(
        {
            "a_before.jsonl": recent,
            "m_non_object.jsonl": recent,
            "n_non_utf8.jsonl": recent,
            "z_after.jsonl": recent,
        }
    )
    monkeypatch.setattr(corpus, "resolve_parser", lambda *a, **kw: (module, version))

    def fail_if_called(*args, **kwargs):
        raise AssertionError("a dry run must not invoke subprocess (no model calls of any tier)")

    monkeypatch.setattr(funnel.subprocess, "run", fail_if_called)

    exit_code = funnel.main(["--dry-run"])

    assert exit_code == 0
    captured = capsys.readouterr()

    # The two valid transcripts' slices count, plus the valid secret-bearing
    # line that follows the non-object lines in the third transcript (each
    # bad line there is skipped per-entry, not treated as file-wide damage).
    # The unreadable non-UTF-8 transcript still contributes nothing.
    expected_counts = {
        "transcripts_read": 4,
        "slices_matched": 3,
        "slices_kept": 3,
        "survivors": None,
        "claude_checkup_version": version,
    }
    expected_report = funnel.render_yield(expected_counts)
    assert expected_report in captured.out

    report_files = sorted(
        (tmp_path / "docs" / "dev" / "project-management" / "audit-results").glob("distil-memory-*.md")
    )
    assert len(report_files) == 1
    assert report_files[0].read_text() == expected_report

    # The damaged files are named in the warning, and the secret text that
    # only reached them must never leak into stderr.
    assert "n_non_utf8.jsonl" in captured.err
    assert "m_non_object.jsonl" in captured.err
    assert "line 1" in captured.err
    assert _DAMAGED_SECRET_TEXT not in captured.err
    assert _DAMAGED_SECRET_TEXT not in captured.out
