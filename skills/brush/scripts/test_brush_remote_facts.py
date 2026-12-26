"""collect_facts.py: origin branches, tags, integrity, history secrets."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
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


def _git_out(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def _remote_by_name(repo: Path) -> dict[str, dict]:
    return {b["name"]: b for b in cf.gather_remote_branches(repo, "master")}


def test_integrity_is_ok_on_a_healthy_repo(repo: Path) -> None:
    assert cf.gather_integrity(repo) == {"ok": True, "errors": []}


def test_integrity_reports_errors_for_a_missing_object(repo: Path) -> None:
    sha = _git_out(repo, "rev-parse", "HEAD:tracked.log")
    obj = repo / ".git/objects" / sha[:2] / sha[2:]
    os.chmod(obj, stat.S_IWRITE)
    obj.unlink()

    out = cf.gather_integrity(repo)

    assert out["ok"] is False
    assert out["errors"]
    assert len(out["errors"]) <= 20
    assert all(isinstance(e, str) and e for e in out["errors"])


def test_remote_branches_marks_a_merged_branch_merged(
        origin_repo: Path) -> None:
    _push_branch(origin_repo, "done-a", commit=False)
    _push_branch(origin_repo, "done-b", commit=False)

    got = _remote_by_name(origin_repo)

    for name in ("done-a", "done-b"):
        b = got[f"origin/{name}"]
        assert b["merged"] is True
        assert b["branch"] == name
        assert isinstance(b["age_days"], int)
        assert b["sha"] == _git_out(origin_repo, "rev-parse", "--short",
                                    f"origin/{name}")


def test_remote_branches_marks_an_unmerged_branch_unmerged(
        origin_repo: Path) -> None:
    _push_branch(origin_repo, "done", commit=False)
    _push_branch(origin_repo, "work", commit=True)
    _push_branch(origin_repo, "work-two", commit=True)

    got = _remote_by_name(origin_repo)

    assert got["origin/work"]["merged"] is False
    assert got["origin/work-two"]["merged"] is False
    assert got["origin/done"]["merged"] is True


def test_remote_branches_skips_head_and_the_default_branch(
        origin_repo: Path) -> None:
    _git(origin_repo, "remote", "set-head", "origin", "master")
    _push_branch(origin_repo, "master-fix", commit=False)

    got = cf.gather_remote_branches(origin_repo, "master")

    assert [b["name"] for b in got] == ["origin/master-fix"]


def test_remote_branches_is_empty_without_origin(repo: Path) -> None:
    assert cf.gather_remote_branches(repo, "master") == []


def test_tags_reports_a_local_only_tag(origin_repo: Path) -> None:
    _git(origin_repo, "tag", "v1")
    _git(origin_repo, "push", "-q", "origin", "v1")
    _git(origin_repo, "tag", "zeta")
    _git(origin_repo, "tag", "alpha")

    assert cf.gather_tags(origin_repo) == {
        "remote": "origin", "local_only": ["alpha", "zeta"], "differs": []}


def test_tags_reports_a_tag_that_differs_on_origin(origin_repo: Path) -> None:
    _git(origin_repo, "tag", "v1")
    _git(origin_repo, "tag", "v10")
    _git(origin_repo, "push", "-q", "origin", "v1", "v10")
    _commit(origin_repo, "second.txt")
    _git(origin_repo, "tag", "-f", "v1")

    assert cf.gather_tags(origin_repo) == {
        "remote": "origin", "local_only": [], "differs": ["v1"]}


def test_tags_compares_the_tag_object_not_the_commit_it_peels_to(
        origin_repo: Path) -> None:
    """`ls-remote` also lists each annotated tag as `<tag>^{}` with its commit."""
    for tag in ("same", "retagged"):
        _git(origin_repo, "tag", "-a", tag, "-m", tag)
    _git(origin_repo, "push", "-q", "origin", "same", "retagged")
    _git(origin_repo, "tag", "-f", "retagged", "HEAD")

    assert cf.gather_tags(origin_repo) == {
        "remote": "origin", "local_only": [], "differs": ["retagged"]}


def test_a_failed_remote_tag_lookup_is_a_warning_not_local_only_tags(
        origin_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")
    _git(origin_repo, "tag", "v1")
    _git(origin_repo, "remote", "set-url", "origin", str(tmp_path / "gone.git"))

    facts = _collect(origin_repo, monkeypatch, capsys)

    assert facts["tags"] is None
    assert any(w.startswith("tags:") for w in facts["warnings"])
    assert facts["branches"] == []


def test_tags_reports_no_remote_without_origin(repo: Path) -> None:
    _git(repo, "tag", "v1")

    assert cf.gather_tags(repo) == {
        "remote": None, "local_only": [], "differs": []}


def test_history_secrets_reports_no_tool_when_gitleaks_is_missing(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cf.shutil, "which", lambda name: None)

    assert cf.gather_history_secrets(repo) == {
        "tool": None, "count": None, "findings": []}


def _fake_gitleaks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                   body: str) -> None:
    bindir = tmp_path / "fakebin"
    bindir.mkdir()
    script = bindir / "gitleaks"
    script.write_text(f"#!{sys.executable}\nimport json, sys\n"
                      f"argv = sys.argv[1:]\n{body}\n")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")


POSIX_ONLY = pytest.mark.skipif(
    os.name == "nt", reason="fake gitleaks is a POSIX shebang script")


@POSIX_ONLY
def test_history_secrets_maps_findings_and_drops_secret_values(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    commit = "abcdef0123456789" * 3
    entries = [
        {"RuleID": "generic-api-key", "File": "config/old.yml",
         "Commit": commit, "StartLine": 7, "Secret": "SECRET-VALUE-1",
         "Match": "MATCH-TEXT-1", "Author": "someone"},
        {"RuleID": "aws-token", "File": "src/x.py",
         "Commit": "1234567890abcdef1234", "StartLine": 42,
         "Secret": "SECRET-VALUE-2", "Match": "MATCH-TEXT-2"},
    ]
    argv_log = tmp_path / "argv.json"
    _fake_gitleaks(tmp_path, monkeypatch, (
        f"json.dump(argv, open({str(argv_log)!r}, 'w'))\n"
        "path = argv[argv.index('--report-path') + 1]\n"
        f"json.dump({entries!r}, open(path, 'w'))"))

    out = cf.gather_history_secrets(repo)

    assert out["tool"] == "gitleaks"
    assert out["count"] == 2
    assert out["findings"] == [
        {"rule": "generic-api-key", "file": "config/old.yml",
         "commit": commit[:12], "line": 7},
        {"rule": "aws-token", "file": "src/x.py",
         "commit": "1234567890ab", "line": 42},
    ]
    dumped = json.dumps(out)
    for leaked in ("SECRET-VALUE-1", "SECRET-VALUE-2", "MATCH-TEXT-1",
                   "MATCH-TEXT-2", "someone"):
        assert leaked not in dumped
    argv = json.loads(argv_log.read_text())
    assert argv[0] == "git"
    assert "--redact" in argv
    assert argv[argv.index("--exit-code") + 1] == "0"
    assert not Path(argv[argv.index("--report-path") + 1]).exists()
    assert str(repo) in argv


@POSIX_ONLY
def test_history_secrets_raises_when_gitleaks_fails(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_gitleaks(tmp_path, monkeypatch, (
        "sys.stderr.write('unknown command git ' + 'x' * 500)\n"
        "sys.exit(2)"))

    with pytest.raises(RuntimeError) as exc:
        cf.gather_history_secrets(repo)

    assert "unknown command git" in str(exc.value)
    assert len(str(exc.value)) < 400


@POSIX_ONLY
@pytest.mark.parametrize("report", [
    {"message": "oops"},
    [{"RuleID": "r", "File": "f", "Commit": "c" * 20}],
    ["not-a-dict"],
])
def test_history_secrets_raises_value_error_on_a_malformed_report(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        report: object) -> None:
    _fake_gitleaks(tmp_path, monkeypatch, (
        "path = argv[argv.index('--report-path') + 1]\n"
        f"json.dump({report!r}, open(path, 'w'))"))

    with pytest.raises(ValueError, match="gitleaks report"):
        cf.gather_history_secrets(repo)


@POSIX_ONLY
def test_history_secrets_lists_50_findings_and_counts_them_all(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_gitleaks(tmp_path, monkeypatch, (
        "path = argv[argv.index('--report-path') + 1]\n"
        "json.dump([{'RuleID': 'r', 'File': 'f', 'Commit': 'c' * 40,\n"
        "            'StartLine': n} for n in range(51)], open(path, 'w'))"))

    out = cf.gather_history_secrets(repo)

    assert out["count"] == 51
    assert [f["line"] for f in out["findings"]] == list(range(50))


@POSIX_ONLY
@pytest.mark.parametrize("body,error", [
    ("sys.exit(2)", RuntimeError),
    ("open(argv[argv.index('--report-path') + 1], 'w').write('not json')",
     ValueError),
], ids=["scanner-fails", "report-is-not-json"])
def test_history_secrets_removes_the_report_when_the_scan_fails(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        body: str, error: type[Exception]) -> None:
    """The report can hold secret locations; it must not stay in the temp dir."""
    reports = tmp_path / "reports"
    reports.mkdir()
    monkeypatch.setattr(cf.tempfile, "tempdir", str(reports))
    _fake_gitleaks(tmp_path, monkeypatch, body)

    with pytest.raises(error):
        cf.gather_history_secrets(repo)

    assert list(reports.iterdir()) == []


def _collect_full(repo: Path, monkeypatch: pytest.MonkeyPatch,
                  capsys: pytest.CaptureFixture[str]) -> dict:
    monkeypatch.setattr(
        "sys.argv", ["collect_facts.py", "--repo", str(repo)])
    cf.main()
    return json.loads(capsys.readouterr().out)


def test_full_mode_reports_integrity_and_history_secrets(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")

    facts = _collect_full(repo, monkeypatch, capsys)

    assert facts["integrity"] == {"ok": True, "errors": []}
    assert facts["history_secrets"] == {
        "tool": None, "count": None, "findings": []}


@POSIX_ONLY
def test_full_mode_warns_and_nulls_history_secrets_when_gitleaks_fails(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")
    monkeypatch.setattr(cf.shutil, "which", lambda name: name)
    _fake_gitleaks(tmp_path, monkeypatch, "sys.exit(2)")

    facts = _collect_full(repo, monkeypatch, capsys)

    assert facts["history_secrets"] is None
    assert any(w.startswith("history_secrets:") for w in facts["warnings"])


def test_remote_branches_ignores_a_tag_shadowing_the_default_branch(
        origin_repo: Path) -> None:
    _push_branch(origin_repo, "work", commit=True)
    _git(origin_repo, "tag", "origin/master", "origin/work")

    got = _remote_by_name(origin_repo)

    assert set(got) == {"origin/work"}
    assert got["origin/work"]["merged"] is False


def test_remote_branches_ignores_tracking_refs_without_configured_origin(repo: Path) -> None:
    _git(repo, "update-ref", "refs/remotes/origin/stale", "HEAD")

    assert cf.gather_remote_branches(repo, "master") == []


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows pipes in loose ref paths")
def test_remote_and_tag_names_can_contain_pipes(origin_repo: Path) -> None:
    _git(origin_repo, "update-ref", "refs/remotes/origin/team/a|b", "HEAD")
    _git(origin_repo, "tag", "v|1")

    assert _remote_by_name(origin_repo)["origin/team/a|b"]["branch"] == "team/a|b"
    assert cf.gather_tags(origin_repo)["local_only"] == ["v|1"]


def test_remote_branch_limit_bounds_ancestry_checks(origin_repo: Path, monkeypatch) -> None:
    real_rc = cf.git_rc
    sha = _git_out(origin_repo, "rev-parse", "HEAD")
    updates = "".join(f"create refs/remotes/origin/branch-{i:03d} {sha}\n"
                      for i in range(201))
    subprocess.run(["git", "-C", str(origin_repo), "update-ref", "--stdin"],
                   input=updates, text=True, capture_output=True, check=True)
    probes = []

    def git_rc(root, *args):
        if args[0] == "merge-base":
            probes.append(args)
            return 0
        return real_rc(root, *args)

    monkeypatch.setattr(cf, "git_rc", git_rc)

    assert len(cf.gather_remote_branches(origin_repo, "master")) == 200
    assert probes == [("merge-base", "--is-ancestor", sha, "refs/remotes/origin/master")] * 200


def test_full_mode_warns_and_nulls_integrity_when_fsck_times_out(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")
    run = subprocess.run

    def time_out_fsck(cmd, **kwargs):
        if cmd[:4] == ["git", "-C", str(repo), "fsck"]:
            raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])
        return run(cmd, **kwargs)

    monkeypatch.setattr(cf.subprocess, "run", time_out_fsck)

    facts = _collect_full(repo, monkeypatch, capsys)

    assert facts["integrity"] is None
    assert any(w.startswith("integrity:") for w in facts["warnings"])


def test_remote_branches_never_suggests_the_origin_head_target(origin_repo: Path) -> None:
    _git(origin_repo, "checkout", "-qb", "release/stable")
    _commit(origin_repo, "stable.txt")
    _git(origin_repo, "push", "-q", "origin", "release/stable")
    _git(origin_repo, "remote", "set-head", "origin", "release/stable")
    _git(origin_repo, "checkout", "-q", "master")
    _commit(origin_repo, "master.txt")
    _git(origin_repo, "push", "-q", "origin", "master")
    _push_branch(origin_repo, "old-work", commit=False)

    got = _remote_by_name(origin_repo)

    assert set(got) == {"origin/old-work"}
    assert got["origin/old-work"]["merged"] is True
    _git(origin_repo, "branch", "-m", "retired-master")
    assert cf.detect_default_branch(origin_repo) == "release/stable"


def test_remote_branch_merged_only_into_the_origin_head_target_is_not_merged(
        origin_repo: Path) -> None:
    _git(origin_repo, "checkout", "-qb", "release/stable")
    _commit(origin_repo, "stable.txt")
    _git(origin_repo, "push", "-q", "origin", "release/stable",
         "release/stable:refs/heads/only-in-stable")
    _git(origin_repo, "remote", "set-head", "origin", "release/stable")
    _git(origin_repo, "checkout", "-q", "master")

    got = _remote_by_name(origin_repo)

    assert got["origin/only-in-stable"]["merged"] is False


@pytest.mark.parametrize("doc,command", [
    ("hygiene-rules.md", "git push origin --delete refs/heads/<branch>"),
    ("hygiene-rules.md", "git push origin refs/tags/<tag>"),
    ("report-template.md", "git push origin --delete refs/heads/old-feature"),
    ("report-template.md", "git push origin refs/tags/v1.2.0"),
])
def test_report_push_commands_name_the_full_ref(doc: str, command: str) -> None:
    references = Path(__file__).resolve().parents[1] / "references"

    assert command in (references / doc).read_text(encoding="utf-8")
