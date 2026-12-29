"""Check the worktree and record a positive review only for Herdr's current question."""

import argparse
import json
import os
import re
import secrets
import subprocess
from pathlib import Path


def run(*args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True, timeout=30
    ).stdout.strip()


def check_follow_ups(plan, references):
    if references == ["none"]:
        return
    # Ask the same parser as the Plan panel. It understands nested steps and code fences.
    parser = Path.home() / ".config/herdr-app/lib/plan-runner/plan.mjs"
    if not plan.is_file() or not parser.is_file():
        raise ValueError("cannot verify follow-ups in the worktree plan")
    script = """
        import {readFileSync} from "node:fs";
        const {stepsOf} = await import(process.argv[1]);
        const steps = stepsOf(readFileSync(process.argv[2], "utf8"));
        const open = steps.filter(s => !s.done).map(s => ["L" + (s.line + 1), s.title]);
        console.log(JSON.stringify(open));
    """
    rows = json.loads(run("node", "--input-type=module", "-e", script, parser.as_uri(), str(plan)))
    opened = dict(rows)
    for ref in references:
        if ref not in opened:
            raise ValueError(f"{ref} is not an open step in {plan}")
        print(f"{ref} {opened[ref]}")


def check_workspace(other_work, references):
    cwd = Path.cwd()
    pm = Path("docs/dev/project-management")
    parents = (cwd, *cwd.parents)
    root = next((p for p in parents if (p / pm).is_dir()), cwd)
    name = "next.md"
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
        if other_work.strip().lower() in ("", "none") and re.search(
            r"^(?:[^#]|# branch\.ab \+[1-9?])", status, re.M
        ):
            raise ValueError("review uncommitted changes or commits ahead of upstream")
    plan = root / pm / "plans" / name
    if plan.exists() or plan.is_symlink():
        cli = Path.home() / ".config/herdr-app/bin/plan.mjs"
        if cli.is_file():
            run("node", str(cli), "check")
        else:
            raise ValueError("cannot validate the worktree plan")
        print(f"Plan: {plan}")
    check_follow_ups(plan, references)


def record_review(ticket):
    terminal = os.environ.get("HC_TERMINAL_ID")
    if not terminal or not re.fullmatch("[0-9a-f]{32}", ticket):
        raise ValueError("missing terminal or invalid question")
    state = json.loads(run("hc", "get", terminal, "--json"))
    labels = state["labels"]
    session = labels["revive.session"]
    if not (
        state["state"] == "live"
        and state["address"] == terminal
        and session
        and Path(state["cwd"]).resolve(strict=True) == Path.cwd()
        and re.fullmatch(r"[0-9]+:[0-9]+:" + ticket, labels["buvis.close-asked"])
    ):
        raise ValueError("session, checkout or question changed")
    token = secrets.token_hex(16)
    run("hc", "label", terminal, f"buvis.close-proof={ticket}:{session}:{token}")
    return f"HERDR-CLOSE: yes {token}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("result", "checks", "missed", "quality", "pending"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--follow-ups", action="append", required=True, metavar="L<number>|none")
    parser.add_argument("--other-work", default="", help="Explain unrelated Git changes")
    parser.add_argument("--herdr", help="Ticket from the automatic question only")
    args = parser.parse_args(argv)
    try:
        print(f"What did we forget? {args.missed.strip()}")
        print(f"What could we optimize? {args.quality.strip()}")
        if args.pending.strip().lower() != "none":
            raise ValueError(args.pending or "pending work unknown")
        for field in ("result", "checks", "missed", "quality"):
            if not getattr(args, field).strip():
                raise ValueError(f"missing {field} evidence")
        check_workspace(args.other_work, args.follow_ups)
        print(record_review(args.herdr) if args.herdr is not None else "SAFE TO CLOSE")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"KEEP OPEN - {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
