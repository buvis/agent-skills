"""The last check must fail closed, even after a successful earlier turn."""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "check_close", Path(__file__).with_name("check_close.py")
)
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)
TICKET = "a" * 32
CLEAR = [
    "--result",
    "reproduced and fixed",
    "--checks",
    "4 tests passed",
    "--quality",
    "reused parser",
    "--follow-ups",
    "none",
    "--pending",
    "none",
    "--missed",
    "added the missing edge case",
]


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    subprocess.run(["git", "init", "-q", "-b", "feature/demo"], check=True)
    return tmp_path


def test_manual_review_needs_no_terminal_or_new_plan(repo, capsys):
    assert check.main(CLEAR) == 0
    output = capsys.readouterr().out
    assert "What did we forget? added the missing edge case" in output
    assert "What could we optimize? reused parser" in output
    assert output.strip().endswith("SAFE TO CLOSE")
    assert not (repo / "docs").exists()


def test_no_receipt_without_both_review_answers(terminal):
    _, labels = terminal
    for field in ("--missed", "--quality"):
        args = [*CLEAR, "--herdr", TICKET]
        i = args.index(field)
        del args[i : i + 2]
        with pytest.raises(SystemExit) as error:
            check.main(args)
        assert error.value.code == 2
        assert not labels


def test_unaccounted_changes_and_conflicts_keep_the_session_open(repo, capsys):
    (repo / "work").write_text("unfinished")
    assert check.main(CLEAR) == 1
    assert "KEEP OPEN" in capsys.readouterr().out
    assert check.main([*CLEAR, "--other-work", "work belongs to a different session"]) == 0
    (repo / ".git/MERGE_HEAD").write_text("0" * 40)
    assert check.main([*CLEAR, "--other-work", "another session"]) == 1


def test_checks_the_plan_for_the_actual_branch_and_blocks_on_faults(repo, monkeypatch):
    plan = repo / "docs/dev/project-management/plans/next-feature-demo.md"
    plan.parent.mkdir(parents=True)
    plan.write_text(">>> 1. [x] Invalid pointer")
    cli = repo / ".config/herdr-app/bin/plan.mjs"
    cli.parent.mkdir(parents=True)
    cli.touch()
    run = check.run
    calls = []

    def probe(*args):
        if args[0] == "node":
            calls.append(args)
            raise subprocess.CalledProcessError(1, args)
        return run(*args)

    monkeypatch.setattr(check, "run", probe)
    assert check.main([*CLEAR, "--other-work", "shared plan"]) == 1
    assert calls == [("node", str(cli), "check")]


@pytest.fixture
def terminal(repo, monkeypatch):
    data = {
        "address": "t7",
        "cwd": str(repo),
        "state": "live",
        "labels": {"revive.session": "s1", "buvis.close-asked": "4:123:" + TICKET},
    }
    labels = []
    run = check.run

    def hc(*args):
        if args[0] != "hc":
            return run(*args)
        if args[1] == "get":
            assert args[2:] == ("t7", "--json")
            return json.dumps(data)
        assert args[1:3] == ("label", "t7")
        labels.append(args[3])
        return ""

    monkeypatch.setenv("HC_TERMINAL_ID", "t7")
    monkeypatch.setattr(check, "run", hc)
    return data, labels


def test_automatic_yes_matches_one_terminal_session_and_question(terminal, capsys):
    _, labels = terminal
    assert check.main([*CLEAR, "--herdr", TICKET]) == 0
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last.startswith("HERDR-CLOSE: yes ")
    token = last.split()[-1]
    assert len(token) == 32
    assert labels == [f"buvis.close-proof={TICKET}:s1:{token}"]


@pytest.mark.parametrize("reason", ["pending", "missing", "old", "cwd", "blank", "dirty"])
def test_no_proof_for_uncertain_or_stale_reviews(terminal, reason, repo, capsys):
    data, labels = terminal
    args = [*CLEAR, "--herdr", TICKET]
    if reason == "pending":
        args[9] = "approval pending"
    if reason == "missing":
        del data["labels"]["revive.session"]
    if reason == "old":
        args[-1] = "b" * 32
    if reason == "cwd":
        data["cwd"] = str(repo.parent)
    if reason == "blank":
        args[5] = " "
    if reason == "dirty":
        (repo / "new").touch()
    assert check.main(args) == 1
    assert not labels
    assert "HERDR-CLOSE: yes" not in capsys.readouterr().out


def test_missing_plan_tool_cannot_certify_existing_plan(repo):
    plan = repo / "docs/dev/project-management/plans/next-feature-demo.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("1. [ ] Work")
    assert check.main([*CLEAR, "--other-work", "plan in use"]) == 1


def test_ahead_of_upstream_needs_review_even_when_clean(repo, monkeypatch):
    run = check.run

    def ahead(*args):
        if "status" in args:
            return "# branch.head feature/demo\n# branch.ab +2 -0"
        return run(*args)

    monkeypatch.setattr(check, "run", ahead)
    assert check.main(CLEAR) == 1


def test_follow_ups_must_point_to_open_steps_in_this_plan(repo, monkeypatch, capsys):
    args = [*CLEAR[:7], "L1", *CLEAR[8:], "--other-work", "plan in use"]
    assert check.main(args) == 1
    plan = repo / "docs/dev/project-management/plans/next-feature-demo.md"
    plan.parent.mkdir(parents=True)
    plan.write_text(
        ">>> 1. [ ] Review changes\n2. [x] Tested\n3. Released DONE 2025-01-01\n"
        "   Why: details\n- [ ] Check CI\n"
    )
    cli = repo / ".config/herdr-app/bin/plan.mjs"
    cli.parent.mkdir(parents=True)
    cli.touch()
    run = check.run
    parser = repo / ".config/herdr-app/lib/plan-runner/plan.mjs"
    parser.parent.mkdir(parents=True)
    parser.touch()

    def parse(*cmd):
        if cmd[0] != "node":
            return run(*cmd)
        if cmd[-1] == "check":
            return ""
        assert cmd[-2:] == (parser.as_uri(), str(plan))
        return json.dumps([["L1", "Review changes"], ["L5", "Check CI"]])

    monkeypatch.setattr(check, "run", parse)
    assert check.main([*args, "--follow-ups", "L5"]) == 0
    assert "Check CI" in capsys.readouterr().out
    for bad in ("L2", "L3", "L4", "L6", "L0", "none", "recorded"):
        assert check.main([*args, "--follow-ups", bad]) == 1
