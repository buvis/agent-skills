"""Check the worktree and record a request or proof for Herdr."""

import argparse
import json
import os
import re
import secrets
import subprocess
import time
from pathlib import Path


def run(*args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True, timeout=30
    ).stdout.strip()


def check_decisions(entries):
    if entries == ["none"]:
        return
    for entry in entries:
        status, _, details = entry.partition(":")
        if status == "pending":
            raise ValueError(f"unanswered decision: {details.strip()}")
        subject, _, evidence = details.partition("|")
        if status not in {"answered", "withdrawn"} or not subject.strip() or not evidence.strip():
            raise ValueError("each decision needs a subject and user evidence or withdrawal reason")


def assigns_delivery(title, details):
    # Screen for an action, not a condition like "check CI after the next push".
    # The reviewer verifies the owner, branch and commits covered by that action.
    actions = [title, *re.findall(r"^\s*Do:\s*(.+)", details, re.I | re.M)]
    for sentence in re.split(r"\n|[.;]\s+", "\n".join(actions).lower()):
        positive = re.split(r"\b(?:do not|don't|never)\b", sentence, maxsplit=1)[0]
        if re.search(
            r"(?:^|,\s+|\b(?:and|then|will|must)\s+)(?:run )?`?(?:git )?(?:push|deliver)\b",
            positive,
        ):
            return True
    return False


def check_follow_ups(plan, references, planned_push):
    refs = [] if references == ["none"] else references
    if planned_push is not None:
        refs = [*refs, planned_push]
    if not refs:
        return
    # Ask the same parser as the Plan panel. It understands nested steps and code fences.
    parser = Path.home() / ".config/herdr-app/lib/plan-runner/plan.mjs"
    if not plan.is_file() or not parser.is_file():
        raise ValueError("cannot verify follow-ups in the worktree plan")
    script = """
        import {readFileSync} from "node:fs";
        const {stepsOf} = await import(process.argv[1]);
        const steps = stepsOf(readFileSync(process.argv[2], "utf8"));
        const open = steps.filter(s => !s.done).map(s => [
            "L" + (s.line + 1), s.title, s.details, s.wait?.ask ?? ""
        ]);
        console.log(JSON.stringify(open));
    """
    rows = json.loads(run("node", "--input-type=module", "-e", script, parser.as_uri(), str(plan)))
    opened = {ref: (title, details, ask) for ref, title, details, ask in rows}
    for ref in refs:
        if ref not in opened:
            raise ValueError(f"{ref} is not an open step in {plan}")
        title, details, ask = opened[ref]
        print(f"{ref} {title}")
        if any(text.lower().startswith("decide:") for text in (title, ask)):
            raise ValueError(f"unanswered decision at {ref}")
        if ref == planned_push and not assigns_delivery(title, details):
            raise ValueError(f"{ref} does not assign a push or delivery")


def check_worktree(args, git_dir, plan):
    if git_dir is None:
        return "N/A - outside Git"
    common = Path(run("git", "rev-parse", "--path-format=absolute", "--git-common-dir"))
    if common.samefile(git_dir):
        return "KEEP - primary checkout"
    if args.retain.strip().lower() not in ("", "none"):
        return f"KEEP - {args.retain.strip()}"
    if args.exclusive.strip().lower() in ("", "none"):
        raise ValueError("linked worktree needs --retain or verified --exclusive ownership")
    if (git_dir / "locked").exists() or plan.exists() or plan.is_symlink():
        raise ValueError("worktree is locked or still has a branch plan")
    # Git can remove ignored files even when ordinary status is clean.
    if run(
        "git",
        "--no-optional-locks",
        "status",
        "--porcelain=v2",
        "--ignored=matching",
        "--untracked-files=normal",
        "--ignore-submodules=none",
    ):
        raise ValueError("worktree has changes, untracked or ignored files")
    remote, _, branch = args.target.partition("/")
    if remote not in run("git", "remote").splitlines() or not branch:
        raise ValueError("expected a configured delivery target like origin/master")
    ref = "refs/heads/" + branch
    run("git", "check-ref-format", ref)
    tip, name = run("git", "ls-remote", "--exit-code", "--", remote, ref).split("\t")
    if name != ref or not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", tip):
        raise ValueError("cannot identify the remote delivery commit")
    try:
        run("git", "merge-base", "--is-ancestor", "HEAD", tip)
    except subprocess.CalledProcessError as error:
        raise ValueError(f"cannot prove delivery to {args.target} at {tip}") from error
    return f"PURGE ELIGIBLE - delivered to {args.target} at {tip}"


def check_workspace(args):
    cwd = Path.cwd()
    pm = Path("docs/dev/project-management")
    parents = (cwd, *cwd.parents)
    root = next((p for p in parents if (p / pm).is_dir()), cwd)
    name = "next.md"
    git_dir = None
    if any((p / ".git").exists() for p in parents) or os.getenv("GIT_DIR"):
        root = Path(run("git", "rev-parse", "--show-toplevel"))
        branch = run("git", "branch", "--show-current")
        if branch:
            name = f"next-{branch.replace('/', '-')}.md"
        git_dir = Path(run("git", "rev-parse", "--absolute-git-dir"))
        for state in (
            "MERGE_HEAD",
            "CHERRY_PICK_HEAD",
            "REVERT_HEAD",
            "rebase-merge",
            "rebase-apply",
            "sequencer",
            "BISECT_LOG",
        ):
            if (git_dir / state).exists():
                raise ValueError(f"Git operation in progress ({state})")
        status = run("git", "--no-optional-locks", "status", "--porcelain=v2", "--branch", "-uall")
        if re.search(r"^u ", status, re.M):
            raise ValueError("unresolved conflicts")
        if args.other_work.strip().lower() in ("", "none"):
            if re.search(r"^[^#]", status, re.M):
                raise ValueError("review uncommitted changes")
        if not args.planned_push and re.search(r"^# branch\.ab \+[1-9?]", status, re.M):
            raise ValueError("review commits ahead of upstream or cite --planned-push")
    plan = root / pm / "plans" / name
    if args.planned_push is not None:
        if git_dir is None or plan.is_symlink():
            raise ValueError("a planned push needs a committed branch plan")
        run("git", "ls-files", "--error-unmatch", "--", str(plan))
        run("git", "diff", "--quiet", "HEAD", "--", str(plan))
    if plan.exists() or plan.is_symlink():
        cli = Path.home() / ".config/herdr-app/bin/plan.mjs"
        if cli.is_file():
            run("node", str(cli), "check")
        else:
            raise ValueError("cannot validate the worktree plan")
        print(f"Plan: {plan}")
    check_follow_ups(plan, args.follow_ups, args.planned_push)
    return check_worktree(args, git_dir, plan)


def current_terminal():
    terminal = os.environ.get("HC_TERMINAL_ID")
    if not terminal:
        raise ValueError("missing Herdr terminal")
    state = json.loads(run("hc", "get", terminal, "--json"))
    labels = state["labels"]
    if not (
        state["state"] == "live"
        and state["address"] == terminal
        and Path(state["cwd"]).resolve(strict=True) == Path.cwd()
    ):
        raise ValueError("cannot verify the current Herdr session and checkout")
    foreground = state.get("foreground") or {}
    if foreground.get("name") == "kiro-cli":
        helper = Path.home() / ".config/herdr-app/bin/kiro-session.py"
        if not helper.is_file():
            raise ValueError("Kiro session verifier is unavailable")
        identity = json.loads(run(
            "python3", str(helper), str(foreground["pid"]), state["cwd"], str(state["created_ms"])
        ))
        session = (identity or {}).get("session", "")
        if not re.fullmatch(r"sess_[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", session):
            raise ValueError("cannot verify the current Kiro conversation")
        labels = {**labels, "revive.session": session}
    if not labels.get("revive.session"):
        raise ValueError("cannot verify the current Herdr session")
    return terminal, labels


def record_review(ticket):
    if not re.fullmatch("[0-9a-f]{32}", ticket):
        raise ValueError("invalid Herdr question")
    terminal, labels = current_terminal()
    if not re.fullmatch(r"[0-9]+:[0-9]+:" + ticket, labels.get("buvis.close-asked", "")):
        raise ValueError("Herdr question changed")
    token = secrets.token_hex(16)
    run("hc", "label", terminal, f"buvis.close-proof={ticket}:{labels['revive.session']}:{token}")
    return f"HERDR-CLOSE: yes {token}"


def request_close(explicit):
    terminal, _ = current_terminal()
    token = secrets.token_hex(16)
    expires = int(time.time() * 1000) + 15 * 60_000
    mode = ":explicit" if explicit else ""
    run("hc", "label", terminal, f"buvis.close-request={expires}:{token}{mode}")
    print(f"Herdr close requested: {token}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("result", "checks", "missed", "quality", "pending"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument(
        "--decision", action="append", required=True, metavar="OUTCOME",
        help="none, pending: subject, answered: subject | source, or withdrawn: subject | why",
    )
    parser.add_argument("--follow-ups", action="append", required=True, metavar="L<number>|none")
    parser.add_argument(
        "--planned-push", metavar="L<number>", help="Verified later delivery step for local commits"
    )
    parser.add_argument("--other-work", default="", help="Explain unrelated uncommitted changes")
    ownership = parser.add_mutually_exclusive_group()
    ownership.add_argument("--exclusive", default="", help="Evidence this task alone owns the tree")
    ownership.add_argument("--retain", default="", help="Who still needs this linked checkout")
    parser.add_argument("--target", default="origin/master", help="Delivery remote/branch")
    herdr = parser.add_mutually_exclusive_group()
    herdr.add_argument("--herdr", help="Ticket from the automatic question only")
    herdr.add_argument("--request-close", action="store_true", help="Request a review for this plan tab")
    herdr.add_argument("--request-tab-close", action="store_true", help="Request a review after the user's exact close command")
    args = parser.parse_args(argv)
    try:
        print(f"What did we forget? {args.missed.strip()}")
        print(f"What could we optimize? {args.quality.strip()}")
        check_decisions(args.decision)
        if args.pending.strip().lower() != "none":
            raise ValueError(args.pending or "pending work unknown")
        for field in ("result", "checks", "missed", "quality"):
            if not getattr(args, field).strip():
                raise ValueError(f"missing {field} evidence")
        worktree = check_workspace(args)
        verdict = record_review(args.herdr) if args.herdr is not None else "SAFE TO CLOSE"
        if args.request_close or args.request_tab_close:
            try:
                request_close(args.request_tab_close)
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                print(f"Herdr close request unavailable: {error}")
        print(f"Worktree: {worktree}")
        print(verdict)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print("Worktree: KEEP - review incomplete")
        print(f"KEEP OPEN - {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
