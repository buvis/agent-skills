"""collect_facts.py: path classes, repo context, local branches, pull requests."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

import collect_facts as cf
from brush_test_helpers import (
    _collect,
    _commit,
    _fake_gh_run,
    _git,
    _push_branch,
)


@pytest.mark.parametrize("rel,expected", [
    ("docs/dev/tmp/x.bin", "development"),
    (".env.local", "secret"),
    ("a/__pycache__/m.pyc", "junk-dir"),
    (".DS_Store", "os-junk"),
    ("docs/guide.pdf", "doc"),
    ("README", "doc"),
    ("node_modules/x.js", "heavy"),
    ("foo.log", "junk"),
    ("scratch_bench.py", "scratch"),
    ("src/module.py", "other"),
])
def test_classify_path_rules(rel: str, expected: str) -> None:
    assert cf.classify_path(rel) == expected


def test_default_branch_prefers_master(repo: Path) -> None:
    assert cf.detect_default_branch(repo) == "master"


def test_ctx_flags_in_progress_merge(repo: Path) -> None:
    (repo / ".git/MERGE_HEAD").write_text("x")
    assert cf.gather_repo_ctx(repo)["in_progress_op"] == ["MERGE_HEAD"]


def test_ctx_refuses_non_repo(tmp_path: Path) -> None:
    d = tmp_path / "nogit"
    d.mkdir()
    assert cf.gather_repo_ctx(d)["refusals"]


def test_ctx_refuses_home_work_tree(repo: Path,
                                    monkeypatch: pytest.MonkeyPatch) -> None:
    """A dotfiles bare repo checks out $HOME; brush never runs there."""
    top = Path(cf.git_out(repo, "rev-parse", "--show-toplevel").strip())
    monkeypatch.setattr(cf.Path, "home", classmethod(lambda cls: top))
    assert "home work-tree" in cf.gather_repo_ctx(repo)["refusals"][0]


def test_missing_pgrep_reports_no_live_batch(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A host without pgrep loses the batch probe, not the whole preflight."""
    real = cf.subprocess.run

    def no_pgrep(cmd, *a, **kw):
        if cmd[0] == "pgrep":
            raise FileNotFoundError(cmd[0])
        return real(cmd, *a, **kw)

    monkeypatch.setattr(cf.subprocess, "run", no_pgrep)
    assert cf.gather_repo_ctx(repo)["autopilot_live"] is False


def test_branch_drift_counts(repo: Path) -> None:
    _git(repo, "branch", "feat")
    (repo / "f2").write_text("y")
    _git(repo, "add", "f2")
    _git(repo, "commit", "-qm", "second")
    feat = [b for b in cf.gather_branches(repo, "master", fast=True)
            if b["name"] == "feat"][0]
    assert (feat["behind"], feat["ahead"]) == (1, 0)
    assert feat["merged"] is True


def test_tracked_junk_pathspec_finds_nested(repo: Path) -> None:
    p = repo / "charts/sub/.DS_Store"
    p.parent.mkdir(parents=True)
    p.write_text("x")
    _git(repo, "add", "-f", "charts/sub/.DS_Store")
    _git(repo, "commit", "-qm", "junk")
    out = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "-z", "--",
         ".DS_Store", "**/.DS_Store", "Thumbs.db", "**/Thumbs.db", "*.pyc"],
        capture_output=True, text=True, check=True).stdout
    assert "charts/sub/.DS_Store" in out.split("\0")


def test_gather_prs_returns_the_parsed_list_on_success(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    prs = [{"number": 1, "headRefName": "feat", "state": "OPEN"}]
    _fake_gh_run(monkeypatch, rc=0, stdout=json.dumps(prs))

    assert cf.gather_prs(repo) == prs


def test_gather_prs_returns_an_empty_list_when_there_are_no_open_prs(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")

    assert cf.gather_prs(repo) == []


def test_gather_prs_raises_on_a_nonzero_exit_instead_of_hiding_it(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A failed `gh` call must never be silently read as 'no open PRs'."""
    _fake_gh_run(monkeypatch, rc=1, stdout="")

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_gather_prs_raises_on_an_error_object_never_treating_it_as_a_list(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`gh` can exit 0 with `{"message": "..."}` on some failures; that is
    not a list of PRs and must not be returned as if it were."""
    _fake_gh_run(monkeypatch, rc=0,
                stdout=json.dumps({"message": "rate limited"}))

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_gather_prs_raises_on_a_bare_scalar_reply(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`gh` can exit 0 with valid JSON that is neither a dict nor a list
    (e.g. `null`); that must not be returned as if it were a PR list."""
    _fake_gh_run(monkeypatch, rc=0, stdout="null")

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_gather_prs_raises_on_malformed_json(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="not json at all")

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_gather_prs_raises_on_a_timeout(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_gh_run(monkeypatch,
                side_effect=subprocess.TimeoutExpired(cmd=["gh"], timeout=15))

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_gather_prs_raises_when_gh_is_not_installed(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Missing tooling is an unknown state, not '0 open PRs'."""
    monkeypatch.setattr(cf.shutil, "which", lambda name: None)

    with pytest.raises(Exception):
        cf.gather_prs(repo)


def test_collector_surfaces_a_warning_when_gh_is_missing_distinct_from_zero_prs(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Missing `gh` must read as unknown, never as the known-empty case."""
    monkeypatch.setattr(cf.shutil, "which", lambda name: None)

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_local_branch_facts_resolve_heads_even_when_tags_share_the_names(repo: Path) -> None:
    _git(repo, "checkout", "-qb", "topic")
    _commit(repo, "topic.log")
    _git(repo, "tag", "master")
    _git(repo, "checkout", "-q", "master")
    _git(repo, "tag", "topic")

    branches = cf.gather_branches(repo, "master", fast=True)

    assert [b["name"] for b in branches] == ["topic"]
    assert branches[0]["merged"] is False
    assert branches[0]["ahead"] == 1


def test_worktree_merge_facts_use_the_full_nested_branch_ref(
        repo: Path, tmp_path: Path) -> None:
    linked = tmp_path / "linked"
    _git(repo, "worktree", "add", "-b", "team/topic", str(linked))
    _commit(linked, "topic.log")
    _git(linked, "tag", "master")

    (worktree,) = cf.gather_worktrees(repo.resolve(), "master", fast=False)

    assert worktree["branch"] == "team/topic"
    assert worktree["merged"] is False


def test_default_branch_ignores_origin_head_without_a_configured_origin(
        repo: Path) -> None:
    _git(repo, "branch", "-m", "main")
    _git(repo, "update-ref", "refs/remotes/origin/stale", "HEAD")
    _git(repo, "symbolic-ref", "refs/remotes/origin/HEAD",
         "refs/remotes/origin/stale")

    assert cf.detect_default_branch(repo) == "main"


@pytest.mark.parametrize("branch", ["team\u2028two", "team\u0085"])
def test_worktree_branch_with_a_unicode_line_separator_is_not_truncated(
        repo: Path, tmp_path: Path, branch: str) -> None:
    _git(repo, "branch", "team")
    _git(repo, "worktree", "add", "-q", "-b", branch, str(tmp_path / "linked"))

    (worktree,) = cf.gather_worktrees(repo.resolve(), "master", fast=True)

    assert worktree["branch"] == branch


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows pipes in loose ref paths")
def test_local_branch_names_can_contain_pipes(repo: Path) -> None:
    _git(repo, "branch", "team/a|b")

    (branch,) = cf.gather_branches(repo, "master", fast=True)

    assert (branch["name"], branch["merged"]) == ("team/a|b", True)


def test_squash_probe_gets_full_refs(
        origin_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _push_branch(origin_repo, "gone", commit=True)
    _git(origin_repo, "branch", "--set-upstream-to=origin/gone", "gone")
    _git(origin_repo, "push", "-q", "origin", "--delete", "gone")
    probed = []
    monkeypatch.setattr(cf, "probe_squash",
                        lambda root, base, ref: probed.append((base, ref)))

    cf.gather_branches(origin_repo, "master", fast=False)

    assert probed == [("refs/heads/master", "refs/heads/gone")]
