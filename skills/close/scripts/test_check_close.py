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
BASE = [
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
CLEAR = [*BASE, "--decision", "none"]


def test_review_distinguishes_runner_assignment_from_a_promised_start():
    skill = (Path(__file__).parents[1] / "SKILL.md").read_text(encoding="utf-8")
    later, promised = skill.split("**Assigned for later.**")[1].split("**Promised start.**")
    assert "runner ownership" in later and "required saved state" in later
    assert "Do not start it or wait for it" in later
    assert "actually started" in promised and "survives this session" in promised
    assert "required state and evidence" in promised
    assert "unverified handoff in `--pending`" in skill


def test_pending_none_alone_cannot_certify_an_automatic_review(terminal):
    _, labels = terminal
    args = [*BASE, "--herdr", TICKET]
    with pytest.raises(SystemExit) as error:
        check.main(args)
    assert error.value.code == 2
    assert not labels


@pytest.mark.parametrize(
    "mode", [[], ["--request-close"], ["--request-tab-close"], ["--herdr", TICKET]]
)
def test_unanswered_choice_blocks_even_after_a_handoff(terminal, mode, capsys):
    _, labels = terminal
    args = [*BASE, "--decision", "pending: repair limit", "--retain", "successor started", *mode]
    assert check.main(args) == 1
    assert not labels
    assert "KEEP OPEN" in capsys.readouterr().out


@pytest.mark.parametrize(
    "value", ["", "answered: limit", "withdrawn: limit | ", "unknown: limit | moved"]
)
def test_incomplete_decision_evidence_blocks_a_receipt(terminal, value):
    _, labels = terminal
    assert check.main([*BASE, "--decision", value, "--herdr", TICKET]) == 1
    assert not labels


def test_each_question_needs_its_own_disposition(terminal):
    _, labels = terminal
    args = [*BASE, "--herdr", TICKET, "--decision", "answered: limit | user chose one pass"]
    for value in ("none", "pending: target", "pending: limit"):
        assert check.main([*args, "--decision", value]) == 1
        assert not labels
    assert check.main([*args, "--decision", "withdrawn: target | user cancelled deployment"]) == 0
    assert len(labels) == 1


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


def test_successful_plan_review_requests_herdr_check(terminal, capsys):
    _, labels = terminal
    assert check.main([*CLEAR, "--request-close"]) == 0
    request, = labels
    key, value = request.split("=", 1)
    expires, token = value.split(":")
    assert key == "buvis.close-request"
    assert int(expires) > 0
    assert len(token) == 32
    output = capsys.readouterr().out
    assert f"Herdr close requested: {token}\n" in output
    assert output.strip().endswith("SAFE TO CLOSE")


def test_missing_herdr_session_keeps_the_manual_verdict(terminal, capsys):
    state, labels = terminal
    state["labels"].pop("revive.session")
    assert check.main([*CLEAR, "--request-close"]) == 0
    assert not labels
    output = capsys.readouterr().out
    assert "Herdr close request unavailable:" in output
    assert output.strip().endswith("SAFE TO CLOSE")


def test_standalone_close_requests_review_of_the_current_tab(terminal, capsys):
    _, labels = terminal
    assert check.main([*CLEAR, "--request-tab-close"]) == 0
    key, label = labels[0].split("=", 1)
    expires, token, mode = label.split(":")
    assert key == "buvis.close-request"
    assert int(expires) > 0
    assert mode == "explicit"
    assert f"Herdr close requested: {token}\n" in capsys.readouterr().out


def test_kiro_request_uses_the_verified_live_conversation(terminal, monkeypatch, capsys):
    data, labels = terminal
    data["labels"].pop("revive.session")
    data["foreground"] = {"name": "kiro-cli", "pid": 42, "cwd": data["cwd"]}
    data["created_ms"] = 123
    run = check.run
    helper = Path.home() / ".config/herdr-app/bin/kiro-session.py"
    helper.parent.mkdir(parents=True)
    helper.touch()
    session = "sess_01234567-89ab-cdef-0123-456789abcdef"

    def probe(*args):
        if args[0] == "python3":
            assert args == ("python3", str(helper), "42", data["cwd"], "123")
            return json.dumps({"session": session, "transcript": "/test/messages.jsonl"})
        return run(*args)

    monkeypatch.setattr(check, "run", probe)
    assert check.main([*CLEAR, "--request-close", "--other-work", "fixture helper"]) == 0
    assert "Herdr close requested:" in capsys.readouterr().out
    assert labels[0].startswith("buvis.close-request=")

    assert check.main([*CLEAR, "--herdr", TICKET, "--other-work", "fixture helper"]) == 0
    assert labels[1].startswith(f"buvis.close-proof={TICKET}:{session}:")


def test_incomplete_plan_review_does_not_request_close(terminal, capsys):
    _, labels = terminal
    assert check.main([*CLEAR, "--request-close", "--pending", "work remains"]) == 1
    assert not labels
    assert "KEEP OPEN" in capsys.readouterr().out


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
        return json.dumps([["L1", "Review changes", "", ""], ["L5", "Check CI", "", ""]])

    monkeypatch.setattr(check, "run", parse)
    assert check.main([*args, "--follow-ups", "L5"]) == 0
    assert "Check CI" in capsys.readouterr().out
    for bad in ("L2", "L3", "L4", "L6", "L0", "none", "recorded"):
        assert check.main([*args, "--follow-ups", bad]) == 1


def git(*args):
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org", *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture
def linked(repo, tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("trees")
    git("init", "--bare", str(folder / "upstream"))
    git("remote", "add", "origin", str(folder / "upstream"))
    (repo / ".gitignore").write_text(".local-only\n")
    git("add", ".gitignore")
    git("commit", "-m", "test(close): create a base")
    git("push", "origin", "HEAD:refs/heads/master")
    git("worktree", "add", "-b", "feature/task", str(folder / "task"))
    monkeypatch.chdir(folder / "task")
    return folder / "task"


EXCLUSIVE = [*CLEAR, "--exclusive", "temporary task tree, no other users"]


def test_primary_checkout_is_never_a_purge_candidate(repo, capsys):
    assert check.main(EXCLUSIVE) == 0
    assert "Worktree: KEEP" in capsys.readouterr().out


def test_linked_tree_needs_an_owner_check_or_a_reason_to_keep_it(linked, capsys):
    assert check.main(CLEAR) == 1
    assert check.main([*CLEAR, "--exclusive", "none"]) == 1
    assert check.main([*CLEAR, "--retain", " "]) == 1
    assert check.main([*CLEAR, "--retain", "successor still uses this checkout"]) == 0
    output = capsys.readouterr().out
    assert "Worktree: KEEP" in output and "successor still uses" in output
    assert "PURGE ELIGIBLE" not in output


def test_a_pushed_topic_is_not_delivery_and_a_clean_review_never_deletes(linked, capsys):
    git("commit", "--allow-empty", "-m", "test(close): simulate work")
    git("push", "origin", "HEAD:refs/heads/feature/task")
    assert check.main(EXCLUSIVE) == 1
    assert "PURGE ELIGIBLE" not in capsys.readouterr().out
    git("push", "origin", "HEAD:refs/heads/master")
    assert check.main(EXCLUSIVE) == 0
    assert "Worktree: PURGE ELIGIBLE" in capsys.readouterr().out
    assert (linked / ".git").exists()


def test_evidence_tracks_the_live_destination_instead_of_local_refs(linked, capsys):
    args = [*EXCLUSIVE, "--target", "origin/release/stable"]
    git("update-ref", "refs/remotes/origin/release/stable", "HEAD")
    assert check.main(args) == 1
    git("push", "origin", "HEAD:refs/heads/release/stable")
    assert check.main(args) == 0
    assert "delivered to origin/release/stable" in capsys.readouterr().out


@pytest.mark.parametrize("reason", ["ignored", "untracked", "lock", "plan", "remote"])
def test_other_work_never_waives_cleanup_checks(linked, reason, capsys, monkeypatch):
    if reason == "ignored":
        (linked / ".local-only").write_text("preserve")
    if reason == "untracked":
        (linked / "unfinished").touch()
    if reason == "lock":
        git("worktree", "lock", str(linked))
    if reason == "plan":
        plan = linked / "docs/dev/project-management/plans/next-feature-task.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("1. [ ] Remaining step")
        git("add", "docs")
        git("commit", "-m", "test(close): keep an open plan")
        git("push", "origin", "HEAD:refs/heads/master")
        cli = Path.home() / ".config/herdr-app/bin/plan.mjs"
        cli.parent.mkdir(parents=True)
        cli.touch()
        run = check.run
        monkeypatch.setattr(check, "run", lambda *a: "" if a[0] == "node" else run(*a))
    if reason == "remote":
        git("remote", "set-url", "origin", str(linked / "absent"))
    assert check.main([*EXCLUSIVE, "--other-work", "another session"]) == 1
    assert "PURGE ELIGIBLE" not in capsys.readouterr().out
    assert linked.exists()


@pytest.fixture
def deferred(repo, monkeypatch):
    plan = repo / "docs/dev/project-management/plans/next-feature-demo.md"
    plan.parent.mkdir(parents=True)
    plan.write_text(
        ">>> 1. [ ] Build\n2. Run PRD 00042\n3. Merge and push the branch\n"
        "4. Verify hosted CI\n   Do: Check after the next authorized push.\n"
        "5. Deliver the branch to origin\n   Do: Include the runner's plan ticks.\n"
    )
    for tool in ("bin/plan.mjs", "lib/plan-runner/plan.mjs"):
        script = repo / ".config/herdr-app" / tool
        script.parent.mkdir(parents=True)
        script.touch()
    git("add", ".")
    git("commit", "-m", "docs(plan): schedule the follow-up and push")
    git("branch", "base")
    git("branch", "--set-upstream-to=base")
    plan.write_text(plan.read_text().replace(">>> 1. [ ] Build\n2.", "1. [x] Build\n>>> 2."))
    git("commit", "-m", "docs(plan): update worktree plan", "--", str(plan))
    run = check.run

    def parse(*cmd):
        if cmd[0] != "node":
            return run(*cmd)
        if cmd[-1] == "check":
            return ""
        assert cmd[-1] == str(plan)
        return json.dumps(
            [
                ["L2", "Run PRD 00042", "", ""],
                ["L3", "Merge and push the branch", "", ""],
                ["L4", "Verify hosted CI", "Do: Check after the next authorized push.", ""],
                ["L6", "Deliver the branch to origin", "Do: Include the runner's plan ticks.", ""],
            ]
        )

    monkeypatch.setattr(check, "run", parse)
    return plan


def test_later_push_and_prd_allow_a_receipt_before_either_starts(deferred, terminal, capsys):
    _, labels = terminal
    args = [*CLEAR[:7], "L2", *CLEAR[8:], "--herdr", TICKET]
    assert check.main(args) == 1  # A follow-up alone cannot account for local commits.
    assert not labels
    assert check.main([*args, "--planned-push", "L3"]) == 0
    output = capsys.readouterr().out
    assert "L2 Run PRD 00042" in output and "L3 Merge and push" in output
    assert len(labels) == 1


def test_ci_can_wait_but_does_not_assign_the_push(deferred):
    assert check.main([*CLEAR, "--planned-push", "L4"]) == 1
    assert check.main([*CLEAR[:7], "L4", *CLEAR[8:], "--planned-push", "L3"]) == 0


@pytest.mark.parametrize(
    ("details", "assigned"),
    [
        ("Do: Run tests. Push the branch.", True),
        ("Do: Run `git push origin master`.", True),
        ("Do: The runner will push the branch to origin.", True),
        ("Do: Push the branch, do not force.", True),
        ("Do: Do not commit and push.", False),
        ("Why: Push the branch in a separate step.", False),
    ],
)
def test_only_an_assigned_delivery_action_counts_in_step_details(details, assigned):
    assert check.assigns_delivery("Finish the build", details) is assigned


@pytest.mark.parametrize("with_work", [False, True], ids=["tick", "tick-and-work"])
def test_runner_tick_can_wait_for_verified_branch_delivery(deferred, terminal, capsys, with_work):
    _, labels = terminal
    if with_work:
        Path("result").write_text("built")
        git("add", "result")
        git("commit", "-m", "test(close): save the result for delivery")
    args = [*CLEAR, "--checks", "Build passed, runner step 5 covers all commits on feature/demo"]
    assert check.main([*args, "--planned-push", "L6", "--herdr", TICKET]) == 0
    assert "L6 Deliver the branch to origin" in capsys.readouterr().out
    assert len(labels) == 1


def test_later_delivery_still_requires_check_evidence(deferred, terminal, capsys):
    _, labels = terminal
    args = [*CLEAR, "--planned-push", "L6", "--checks", " ", "--herdr", TICKET]
    assert check.main(args) == 1
    assert "missing checks evidence" in capsys.readouterr().out
    assert not labels


def test_finished_session_can_close_while_plan_stays_open(deferred, capsys):
    git("update-ref", "refs/heads/base", "HEAD")
    assert check.main(CLEAR) == 0
    assert capsys.readouterr().out.strip().endswith("SAFE TO CLOSE")
    assert ">>> 2. Run PRD" in deferred.read_text()


def test_unrelated_edits_cannot_waive_delivery_of_ahead_commits(deferred, repo):
    (repo / "unrelated").touch()
    assert check.main([*CLEAR, "--other-work", "another writer owns unrelated"]) == 1


@pytest.mark.parametrize(
    "blocker",
    [
        "promised successor has not started",
        "missing saved next phase for the runner",
        "successor still owes this session a result",
        "this session's requested push failed",
        "this session still owes delivery",
    ],
)
def test_later_push_never_clears_a_current_blocker(deferred, terminal, blocker, capsys):
    _, labels = terminal
    args = [*CLEAR, "--planned-push", "L3", "--pending", blocker, "--herdr", TICKET]
    assert check.main(args) == 1
    assert f"KEEP OPEN - {blocker}" in capsys.readouterr().out
    assert not labels


@pytest.mark.parametrize("line", ["L1", "L2", "L99", "none"])
def test_planned_push_requires_an_open_push_step(deferred, line):
    assert check.main([*CLEAR, "--planned-push", line]) == 1


def test_planned_push_cannot_hide_work_still_owed_here(deferred, terminal, repo):
    _, labels = terminal
    args = [*CLEAR, "--planned-push", "L3", "--herdr", TICKET]
    assert check.main([*args, "--pending", "promised to push now"]) == 1
    (repo / "unfinished").touch()
    assert check.main(args) == 1
    deferred.write_text(deferred.read_text() + "6. Review\n")
    assert check.main([*args, "--other-work", "another writer"]) == 1
    assert not labels


@pytest.mark.parametrize(
    ("title", "ask"), [("Decide: repair limit", ""), ("Finish repair", "Decide: how many passes?")]
)
def test_cited_decision_blocks_receipt(deferred, terminal, monkeypatch, title, ask, capsys):
    _, labels = terminal
    run = check.run

    def parse(*cmd):
        if cmd[0] == "node" and cmd[-1] == str(deferred):
            return json.dumps([["L2", title, "", ask]])
        return run(*cmd)

    monkeypatch.setattr(check, "run", parse)
    args = [*CLEAR[:7], "L2", *CLEAR[8:], "--planned-push", "L3", "--herdr", TICKET]
    assert check.main(args) == 1
    assert "unanswered decision at L2" in capsys.readouterr().out
    assert not labels
