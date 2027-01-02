"""Check the plan handoff and run the documented merge wait against real Git refs."""

import os
import re
import subprocess
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
PLANNER = SKILLS / "follow-up"
GUIDE = PLANNER / "references/worktree-planning.md"


def test_planning_runs_without_a_report_and_respects_close_modes():
    skill = (PLANNER / "SKILL.md").read_text(encoding="utf-8")
    assert "worktree plan" in skill.split("---", 2)[1]
    planning = skill.split("## Worktree planning", 1)[1].split("## From close", 1)[0]
    assert "without a report" in planning and "read-only" in planning
    assert "references/worktree-planning.md" in planning
    assert "references/worktree-planning.md" in skill.split("### The order", 1)[1]
    assert "worktree planning" in skill.split("### 9. Close", 1)[1]
    close = skill.split("## From close", 1)[1].split("## The plan", 1)[0]
    assert "Never create a plan" in close and "never split" in close
    herdr = (SKILLS / "use-herdr/SKILL.md").read_text(encoding="utf-8")
    assert "`follow-up` in worktree planning mode" in herdr


def test_branch_owns_the_work_before_the_parent_waits():
    guide = GUIDE.read_text(encoding="utf-8")
    assert "Prefer separate worktrees" in guide and "in parallel" in guide
    assert "state.batch" in guide and "parallel:" in guide
    assert guide.index("Commit the child plan") < guide.index("one merge wait per branch")
    child, parent = re.findall(r"```text\n(.*?)```", guide, re.S)
    assert "Scope:" in child and "run: prd" in child and "Merge" in child
    assert "next-feature-filter.md" in parent and "feature/filter" in parent
    assert len(re.findall(r"^(?:>>> )?\d+\. ", parent, re.M)) == 1
    assert parent.count("(waiting for ") == parent.count("Wait check:") == 1
    assert not re.search(r"^\s*(run|parallel|Do):", parent, re.M)
    pr_check = re.search(r"```sh\n(.*)\n```", guide)[1]
    assert len(pr_check) <= 300 and pr_check.isascii()
    assert '.state=="MERGED"' in pr_check and '.headRefName=="feature/filter"' in pr_check
    assert '.baseRefName=="master"' in pr_check and ".mergeCommit.oid" in pr_check
    assert 'git merge-base --is-ancestor "$oid" refs/heads/master' in pr_check


def test_merge_wait_holds_until_the_target_contains_the_work(tmp_path, isolate_home):
    isolate_home(tmp_path)
    guide = GUIDE.read_text(encoding="utf-8")
    child, parent = re.findall(r"```text\n(.*?)```", guide, re.S)
    command = re.search(r"Wait check: `([^`]+)`", parent)[1]
    assert len(command) <= 300 and command.isascii()
    shell = Path(os.environ["PROGRAMFILES"]) / "Git/bin/sh.exe" if os.name == "nt" else "sh"
    repo = tmp_path / "example"
    repo.mkdir()
    tree = tmp_path / "worktrees/example/filter"

    def git(*args, cwd=repo):
        subprocess.run(["git", *args], cwd=cwd, check=True)

    def ready():
        return subprocess.run([shell, "-c", command], cwd=repo).returncode == 0

    git("init", "-b", "master")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.org")
    git("commit", "--allow-empty", "-m", "base")
    git("worktree", "add", "-b", "feature/filter", tree, "master")
    assert not ready()  # A new branch already shares the parent's tip.
    plan = tree / "docs/dev/project-management/plans/next-feature-filter.md"
    assert plan.relative_to(tmp_path).as_posix() in parent
    plan.parent.mkdir(parents=True)
    plan.write_text(child, encoding="utf-8")
    git("add", plan, cwd=tree)
    git("commit", "-m", "plan", cwd=tree)
    assert not ready()
    (tree / "filter.py").touch()
    git("add", "filter.py", cwd=tree)
    git("commit", "-m", "filter", cwd=tree)
    git("switch", "-c", "feature/other")
    git("merge", "--ff-only", "feature/filter")
    assert not ready()
    git("switch", "master")
    (repo / "filter.py").touch()
    git("add", "filter.py")
    git("commit", "-m", "independent addition")
    assert not ready()  # A matching file alone does not prove a merge.
    git("merge", "--no-edit", "feature/filter")
    assert ready()
