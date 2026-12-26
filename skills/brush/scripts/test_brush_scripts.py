#!/usr/bin/env python3
"""Regression net for brush helper scripts: classification, vetoes, moves."""

from __future__ import annotations

import datetime
import json
import os
import posixpath
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

import collect_facts as cf
import trash_untracked as tu

OLD = time.time() - 10 * 86400


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True, text=True)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "r"
    r.mkdir()
    _git(r, "init", "-q", "-b", "master")
    _git(r, "config", "user.email", "t@t")
    _git(r, "config", "user.name", "t")
    # Background maintenance drops lock files under .git while a test snapshots the tree.
    _git(r, "config", "maintenance.auto", "false")
    (r / "tracked.log").write_text("x")
    _git(r, "add", "tracked.log")
    _git(r, "commit", "-qm", "init")
    return r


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


def _veto(repo: Path, rel: str) -> str | None:
    return tu.veto_reason(rel, repo / rel, tu.tracked_veto_paths(tu.load_tracked(repo)), 3)


def test_veto_tracked_file(repo: Path) -> None:
    assert "tracked" in _veto(repo, "tracked.log")


def test_veto_doc_suffix(repo: Path) -> None:
    p = repo / "notes.md"
    p.write_text("d")
    os.utime(p, (OLD, OLD))
    assert "documentation" in _veto(repo, "notes.md")


def test_veto_development_paths_protected(repo: Path) -> None:
    p = repo / "docs/dev/project-management/keep.bin"
    p.parent.mkdir(parents=True)
    p.write_text("k")
    os.utime(p, (OLD, OLD))
    assert "protected" in _veto(repo, "docs/dev/project-management/keep.bin")


def test_veto_fresh_file(repo: Path) -> None:
    (repo / "fresh.tmp").write_text("f")
    assert "fresh" in _veto(repo, "fresh.tmp")


def test_old_junk_passes_veto(repo: Path) -> None:
    p = repo / "old_junk.log"
    p.write_text("j")
    os.utime(p, (OLD, OLD))
    assert _veto(repo, "old_junk.log") is None


def test_relocate_writes_manifest_row(repo: Path) -> None:
    (repo / "old_junk.log").write_text("j")
    date = "2026-07-13"
    trash_rel = tu.relocate(repo, "old_junk.log", date)
    tu.note_manifest(repo, date, "brush-junk", "old_junk.log", trash_rel)
    assert (repo / trash_rel).is_file()
    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row == [date, "brush-junk", "old_junk.log",
                   trash_rel.removeprefix("docs/dev/tmp/")]


def _tree(root: Path) -> list[tuple[str, str]]:
    return sorted((p.relative_to(root).as_posix(),
                   p.read_text() if p.is_file() else "<dir>")
                  for p in root.rglob("*"))


def test_trash_dest_joins_rel_under_the_dated_trash_dir(tmp_path: Path) -> None:
    (tmp_path / "old_junk.log").write_text("j")

    dest = tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    assert dest == tmp_path / "docs/dev/tmp/.trash/2026-07-13/old_junk.log"


def test_trash_dest_keeps_a_nested_rel_nested(tmp_path: Path) -> None:
    dest = tu.trash_dest(tmp_path, "charts/sub/old_junk.log", "2026-07-13")

    assert dest == (tmp_path
                    / "docs/dev/tmp/.trash/2026-07-13/charts/sub/old_junk.log")


def test_trash_dest_leaves_the_filesystem_untouched(tmp_path: Path) -> None:
    (tmp_path / "old_junk.log").write_text("j")
    before = _tree(tmp_path)

    tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    assert _tree(tmp_path) == before
    assert not (tmp_path / "docs").exists()


def test_trash_dest_appends_a_dup_timestamp_when_the_dest_is_taken(
        tmp_path: Path) -> None:
    (tmp_path / "old_junk.log").write_text("new")
    taken = tmp_path / "docs/dev/tmp/.trash/2026-07-13/old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.write_text("earlier")
    before = _tree(tmp_path)
    t0 = int(time.time())

    dest = tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    t1 = int(time.time())
    assert dest.parent == taken.parent
    assert dest.name.startswith("old_junk.log.dup")
    ts = dest.name[len("old_junk.log.dup"):]
    assert ts.isdigit() and t0 <= int(ts) <= t1
    assert _tree(tmp_path) == before


def test_trash_dest_no_suffix_when_dated_dir_exists_but_name_is_free(
        tmp_path: Path) -> None:
    dated = tmp_path / "docs/dev/tmp/.trash/2026-07-13"
    dated.mkdir(parents=True)
    (dated / "other.log").write_text("unrelated")

    dest = tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    assert dest == dated / "old_junk.log"


def test_relocate_moves_the_file_to_the_trash_dest_path(tmp_path: Path) -> None:
    src = tmp_path / "charts/sub/old_junk.log"
    src.parent.mkdir(parents=True)
    src.write_text("j")
    expected = tu.trash_dest(tmp_path, "charts/sub/old_junk.log", "2026-07-13")

    trash_rel = tu.relocate(tmp_path, "charts/sub/old_junk.log", "2026-07-13")

    assert trash_rel == expected.relative_to(tmp_path).as_posix()
    assert trash_rel == "docs/dev/tmp/.trash/2026-07-13/charts/sub/old_junk.log"
    assert (tmp_path / trash_rel).read_text() == "j"
    assert not src.exists()


def test_relocate_keeps_the_earlier_file_on_a_dest_collision(
        tmp_path: Path) -> None:
    (tmp_path / "old_junk.log").write_text("new")
    taken = tmp_path / "docs/dev/tmp/.trash/2026-07-13/old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.write_text("earlier")

    trash_rel = tu.relocate(tmp_path, "old_junk.log", "2026-07-13")

    assert trash_rel.startswith("docs/dev/tmp/.trash/2026-07-13/old_junk.log.dup")
    assert (tmp_path / trash_rel).read_text() == "new"
    assert taken.read_text() == "earlier"
    assert not (tmp_path / "old_junk.log").exists()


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


def test_veto_development_paths_through_a_dotdot_segment(repo: Path) -> None:
    p = repo / "docs/dev/project-management/keep.bin"
    p.parent.mkdir(parents=True)
    p.write_text("k")
    os.utime(p, (OLD, OLD))
    (repo / "sub").mkdir()

    assert "protected" in _veto(repo, "sub/../docs/dev/project-management/keep.bin")


def test_main_refuses_a_protected_path_spelled_through_dotdot(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = repo / "docs/dev/project-management/keep.bin"
    p.parent.mkdir(parents=True)
    p.write_text("k")
    os.utime(p, (OLD, OLD))
    (repo / "sub").mkdir()

    monkeypatch.setattr(
        "sys.argv",
        ["trash_untracked.py", "--repo", str(repo),
         "sub/../docs/dev/project-management/keep.bin"])
    tu.main()
    out = json.loads(capsys.readouterr().out)

    assert out["moved"] == []
    assert out["refused"] == [{
        "path": "docs/dev/project-management/keep.bin",
        "reason": "protected path (docs/dev/project-management, docs, .git)",
    }]
    assert p.exists()


def test_manifest_row_names_the_file_that_was_moved(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (repo / "old_junk.log").write_text("j")
    os.utime(repo / "old_junk.log", (OLD, OLD))
    (repo / "sub").mkdir()

    monkeypatch.setattr(
        "sys.argv",
        ["trash_untracked.py", "--repo", str(repo), "--apply",
         "sub/../old_junk.log"])
    tu.main()

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row[2] == "old_junk.log"
    assert (repo / "docs/dev/tmp" / row[3]).is_file()


def test_a_tracked_nested_file_is_refused_by_its_slash_form_name(
        repo: Path) -> None:
    """`git ls-files` spells a nested entry with slashes on every host."""
    p = repo / "charts" / "sub" / "kept.log"
    p.parent.mkdir(parents=True)
    p.write_text("x")
    _git(repo, "add", "charts/sub/kept.log")
    _git(repo, "commit", "-qm", "nested")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "charts/sub/kept.log"
    assert "tracked" in _veto(repo, rel)


def test_an_untracked_nested_file_of_the_same_shape_is_permitted(
        repo: Path) -> None:
    p = repo / "charts" / "sub" / "old_junk.log"
    p.parent.mkdir(parents=True)
    p.write_text("j")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "charts/sub/old_junk.log"
    assert _veto(repo, rel) is None


@pytest.mark.parametrize("parts", [
    ("docs", "dev", "project-management", "keep.bin"),
    ("docs", "keep.bin"),
    (".git", "keep.bin"),
    ("docs", "dev", "tmp", "old_junk.log"),
    ("docs", "old_junk.log"),
])
def test_veto_refuses_each_protected_prefix_by_slash_form_identity(
        repo: Path, parts: tuple[str, ...]) -> None:
    p = repo.joinpath(*parts)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("k")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "/".join(parts)
    assert "protected path" in _veto(repo, rel)


@pytest.mark.parametrize("parts", [
    ("dev", "tools", "old_junk.log"),
    ("guides", "old_junk.log"),
    ("dev", "tools", "keep.bin"),
    ("guides", "keep.bin"),
])
def test_veto_permits_a_sibling_directory_of_a_protected_prefix(
        repo: Path, parts: tuple[str, ...]) -> None:
    p = repo.joinpath(*parts)
    p.parent.mkdir(parents=True)
    p.write_text("j")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "/".join(parts)
    assert _veto(repo, rel) is None


def test_normalise_rel_reads_a_backslash_as_a_separator_only_on_nt(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """Windows spells a separator there; POSIX spells a name character."""
    monkeypatch.setattr(tu.os, "name", "nt")

    assert tu.normalise_rel(
        r"docs\dev\project-management\keep.bin"
    ) == "docs/dev/project-management/keep.bin"
    assert tu.normalise_rel(r"sub\..\old_junk.log") == "old_junk.log"

    monkeypatch.setattr(tu.os, "name", "posix")

    assert tu.normalise_rel(r"dev\local\keep.bin") == r"dev\local\keep.bin"
    assert tu.normalise_rel(r"sub/../a\b.log") == r"a\b.log"


def test_normalise_rel_resolves_dot_and_dotdot_to_the_plain_name() -> None:
    assert tu.normalise_rel(
        "sub/../docs/dev/project-management/keep.bin") == "docs/dev/project-management/keep.bin"
    assert tu.normalise_rel("./sub/./../old_junk.log") == "old_junk.log"


def test_main_refuses_a_protected_path_that_contains_spaces(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = repo / "docs" / "dev" / "project-management" / "keep me" / "notes copy.bin"
    p.parent.mkdir(parents=True)
    p.write_text("k")
    os.utime(p, (OLD, OLD))
    spelled = str(
        Path("docs") / "dev" / "project-management" / "keep me" / "notes copy.bin"
    )

    monkeypatch.setattr(
        "sys.argv",
        ["trash_untracked.py", "--repo", str(repo), spelled])
    tu.main()
    out = json.loads(capsys.readouterr().out)

    assert out["moved"] == []
    assert out["refused"] == [{
        "path": "docs/dev/project-management/keep me/notes copy.bin",
        "reason": "protected path (docs/dev/project-management, docs, .git)",
    }]
    assert p.exists()


def test_main_reports_one_identity_for_a_moved_path_with_spaces(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """The report and the manifest name that file with one string."""
    p = repo / "old logs" / "run one.log"
    p.parent.mkdir(parents=True)
    p.write_text("j")
    os.utime(p, (OLD, OLD))
    (repo / "sub").mkdir()
    spelled = str(Path("sub") / ".." / "old logs" / "run one.log")

    monkeypatch.setattr(
        "sys.argv",
        ["trash_untracked.py", "--repo", str(repo), "--apply", spelled])
    tu.main()
    out = json.loads(capsys.readouterr().out)

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert out["refused"] == []
    assert out["moved"] == [{"path": "old logs/run one.log",
                             "trash": f"docs/dev/tmp/{row[3]}"}]
    assert row[2] == "old logs/run one.log"
    assert row[3].startswith(".trash/")
    assert (repo / "docs/dev/tmp" / row[3]).is_file()
    assert not p.exists()


def test_load_tracked_reads_the_index_in_slash_form(repo: Path) -> None:
    """The tracked set is git's spelling, nested entries included."""
    assert tu.load_tracked(repo) == {"tracked.log"}

    p = repo / "charts" / "sub" / "kept.log"
    p.parent.mkdir(parents=True)
    p.write_text("x")
    _git(repo, "add", "charts/sub/kept.log")
    _git(repo, "commit", "-qm", "nested")

    assert tu.load_tracked(repo) == {"tracked.log", "charts/sub/kept.log"}


def test_a_junk_named_file_that_git_tracks_is_still_refused(
        repo: Path) -> None:
    """The index decides, not the filename."""
    p = repo / "charts" / "sub" / "old_junk.log"
    p.parent.mkdir(parents=True)
    p.write_text("j")
    _git(repo, "add", "charts/sub/old_junk.log")
    _git(repo, "commit", "-qm", "junk-shaped")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "charts/sub/old_junk.log"
    assert "tracked" in _veto(repo, rel)


def test_an_untracked_file_named_like_a_tracked_one_is_permitted(
        repo: Path) -> None:
    p = repo / "charts" / "sub" / "kept.log"
    p.parent.mkdir(parents=True)
    p.write_text("j")
    os.utime(p, (OLD, OLD))

    rel = tu.as_git_rel(repo, p)

    assert rel == "charts/sub/kept.log"
    assert _veto(repo, rel) is None


def test_as_git_rel_spells_a_deep_path_under_a_root_of_any_name(
        tmp_path: Path) -> None:
    root = tmp_path / "workspace"
    p = root / "charts" / "deep" / "nested" / "old logs" / "run one.log"
    p.parent.mkdir(parents=True)
    p.write_text("j")

    assert tu.as_git_rel(root, p) == (
        "charts/deep/nested/old logs/run one.log")


def test_as_git_rel_spells_a_path_the_way_git_ls_files_prints_it(
        tmp_path: Path) -> None:
    """Git's representation is pinned to git, not to a literal."""
    root = tmp_path / "workspace"
    root.mkdir()
    _git(root, "init", "-q", "-b", "master")
    _git(root, "config", "user.email", "t@t")
    _git(root, "config", "user.name", "t")
    p = root / "charts" / "deep" / "nested" / "kept.log"
    p.parent.mkdir(parents=True)
    p.write_text("x")
    _git(root, "add", "charts/deep/nested/kept.log")

    printed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True, text=True, check=True).stdout.split("\0")

    assert tu.as_git_rel(root, p) == printed[0]
    assert printed[0] == "charts/deep/nested/kept.log"


@pytest.mark.parametrize("os_name", ["nt", "posix"])
@pytest.mark.parametrize("rel", [
    "docs/dev/project-management/",
    ".",
    "../old_junk.log",
    "sub/../../old_junk.log",
    "a//b/c",
    "a/b/../../c",
    "./sub/./../old_junk.log",
])
def test_normalise_rel_resolves_slash_input_like_posix_normpath(
        rel: str, os_name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Same segment arithmetic on every host, slash form out."""
    monkeypatch.setattr(tu.os, "name", os_name)

    assert tu.normalise_rel(rel) == posixpath.normpath(rel)


@pytest.mark.parametrize("rel", [
    r"dev\local\keep.bin",
    r"sub\..\old_junk.log",
    r"a\\b\c",
    r"a\b\..\..\c",
    r"..\old_junk.log",
    r"charts\sub\.",
])
def test_normalise_rel_reads_a_backslash_as_a_separator_on_nt(
        rel: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tu.os, "name", "nt")

    assert tu.normalise_rel(rel) == posixpath.normpath(rel.replace("\\", "/"))


@pytest.mark.parametrize("rel", [
    r"dev\local\keep.bin",
    r"sub/../a\b.log",
    r"a\b\..\..\c",
    r"charts/sub/a\b/",
])
def test_normalise_rel_reads_a_backslash_as_a_name_character_on_posix(
        rel: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tu.os, "name", "posix")

    assert tu.normalise_rel(rel) == posixpath.normpath(rel)


def test_main_refuses_a_path_that_climbs_out_of_the_repository(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """A `..` that escapes the root is refused, and the file survives."""
    outside = repo.parent / "old_junk.log"
    outside.write_text("j")
    os.utime(outside, (OLD, OLD))

    monkeypatch.setattr(
        "sys.argv",
        ["trash_untracked.py", "--repo", str(repo), "../old_junk.log"])
    tu.main()
    out = json.loads(capsys.readouterr().out)

    assert out["moved"] == []
    assert len(out["refused"]) == 1
    assert "outside repo" in out["refused"][0]["reason"]
    assert outside.is_file()


DRY_RUN_MARKER = "DRY-RUN (use --apply)"
FROZEN_DATE = "2026-01-02"


class _FrozenDate(datetime.date):
    """`date.today()` pinned, so a run crossing midnight cannot flake."""

    @classmethod
    def today(cls) -> datetime.date:
        return cls.fromisoformat(FROZEN_DATE)


def _old_file(repo: Path, rel: str, text: str = "j") -> Path:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    os.utime(p, (OLD, OLD))
    return p


def _run_main(repo: Path, monkeypatch: pytest.MonkeyPatch,
              capsys: pytest.CaptureFixture[str],
              *argv: str) -> tuple[dict, str]:
    monkeypatch.setattr(
        "sys.argv", ["trash_untracked.py", "--repo", str(repo), *argv])
    monkeypatch.setattr(tu.datetime, "date", _FrozenDate)
    assert tu.main() == 0
    cap = capsys.readouterr()
    return json.loads(cap.out), cap.err


def _expected_trash(repo: Path, rel: str) -> str:
    root = repo.resolve()
    return tu.trash_dest(root, rel, FROZEN_DATE).relative_to(root).as_posix()


@pytest.mark.parametrize("apply", [False, True])
def test_main_accepts_an_absolute_path_inside_the_repository(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], apply: bool) -> None:
    p = _old_file(repo, "old logs/run one.log")
    argv = ["--apply"] if apply else []

    out, _ = _run_main(repo, monkeypatch, capsys, *argv, str(p))

    assert out["refused"] == []
    assert [e["path"] for e in out["moved"]] == ["old logs/run one.log"]
    assert p.exists() is not apply
    if apply:
        row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text(
        ).strip().split("\t")
        assert row[2] == "old logs/run one.log"


def test_main_refuses_an_absolute_path_outside_the_repository(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    outside = _old_file(repo.parent, "elsewhere/old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", str(outside))

    assert out["moved"] == []
    assert [r["reason"] for r in out["refused"]] == ["outside repo"]
    assert outside.is_file()


def test_main_does_not_reroot_an_absolute_path_onto_a_repository_decoy(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """A missing outside path must not select the repo file spelled alike."""
    outside = repo.parent / "elsewhere" / "old_junk.log"
    decoy = _old_file(repo, str(outside.relative_to(outside.anchor)))

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", str(outside))

    assert out["moved"] == []
    assert [r["reason"] for r in out["refused"]] == ["outside repo"]
    assert decoy.is_file()


def test_main_refuses_an_absolute_path_that_escapes_through_a_symlink(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    target = _old_file(repo.parent, "linked/old_junk.log")
    (repo / "link").symlink_to(target.parent, target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       str(repo / "link" / "old_junk.log"))

    assert out["moved"] == []
    assert [r["reason"] for r in out["refused"]] == ["outside repo"]
    assert target.is_file()


def test_main_still_refuses_a_protected_absolute_path(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "docs/dev/project-management/keep.bin", "k")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", str(p))

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == [
        "docs/dev/project-management/keep.bin"]
    assert p.read_text() == "k"


def test_main_resolves_dotdot_in_an_absolute_path_before_the_veto(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "old_junk.log")
    (repo / "sub").mkdir()

    out, _ = _run_main(repo, monkeypatch, capsys,
                       str(repo / "sub" / ".." / "old_junk.log"))

    assert [e["path"] for e in out["moved"]] == ["old_junk.log"]
    assert p.exists()


def test_apply_moves_a_directory_symlink_and_leaves_its_target(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "scratch.log")
    _old_file(repo, "build/out.o")
    (repo / "buildlink").symlink_to("build", target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "scratch.log", "buildlink")

    assert [e["path"] for e in out["moved"]] == ["scratch.log", "buildlink"]
    assert (repo / "build/out.o").exists()
    assert not os.path.lexists(repo / "buildlink")
    assert (repo / "docs/dev/tmp/.trash" / FROZEN_DATE / "buildlink").is_symlink()
    rows = [r.split("\t") for r in (repo / "docs/dev/tmp/.trash/manifest.tsv"
                                    ).read_text().strip().splitlines()]
    assert [r[2] for r in rows] == ["scratch.log", "buildlink"]


def test_apply_moves_a_dangling_symlink(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "stale").symlink_to("missing-target")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "stale")

    assert [e["path"] for e in out["moved"]] == ["stale"]
    trash = repo / "docs/dev/tmp/.trash" / FROZEN_DATE / "stale"
    assert trash.is_symlink()
    assert os.readlink(trash) == "missing-target"


def test_symlink_age_comes_from_the_link_not_its_target(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "build/out.o")
    os.utime(repo / "build", (OLD, OLD))
    (repo / "buildlink").symlink_to("build", target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "buildlink")

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == ["buildlink"]
    assert out["refused"][0]["reason"].startswith("too fresh")
    assert (repo / "buildlink").is_symlink()
    assert (repo / "build").is_dir()


def test_apply_moves_a_link_to_a_directory_of_protected_files_and_leaves_them(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "sdir/.env", "TOKEN=x")
    (repo / "envlink").symlink_to("sdir", target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "envlink")

    assert [e["path"] for e in out["moved"]] == ["envlink"]
    assert (repo / "sdir/.env").read_text() == "TOKEN=x"


def test_apply_moves_a_link_that_points_outside_the_repo(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    sentinel = _old_file(repo.parent, "beside/sentinel.txt", "keep")
    (repo / "outlink").symlink_to(sentinel.parent, target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "outlink")

    assert [e["path"] for e in out["moved"]] == ["outlink"]
    assert sentinel.read_text() == "keep"


def test_main_refuses_a_tracked_symlink(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "trackedlink").symlink_to("tracked.log")
    _git(repo, "add", "trackedlink")
    _git(repo, "commit", "-qm", "link")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "trackedlink")

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == ["trackedlink"]
    assert out["refused"][0]["reason"].startswith("tracked")
    assert (repo / "trackedlink").is_symlink()


def test_trash_dest_appends_a_dup_suffix_when_a_dangling_link_holds_the_dest(
        tmp_path: Path) -> None:
    taken = tmp_path / "docs/dev/tmp/.trash/2026-07-13/old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.symlink_to("missing-target")

    dest = tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    assert dest.name.startswith("old_junk.log.dup")


def test_veto_refuses_a_symlink_named_dot_git(tmp_path: Path) -> None:
    (tmp_path / "old").mkdir()
    link = tmp_path / ".git"
    link.symlink_to("old", target_is_directory=True)

    reason = tu.veto_reason(".git", link, set(), 0)

    assert reason is not None and reason.startswith("protected path")


def test_main_refuses_a_symlink_named_docs(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "shared/x.bin")
    (repo / "docs").symlink_to("shared", target_is_directory=True)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "docs")

    assert out["moved"] == []
    assert out["refused"][0]["reason"].startswith("protected path")
    assert (repo / "docs").is_symlink()


def test_trash_dest_does_not_route_through_a_trashed_link_parent(
        tmp_path: Path) -> None:
    root = tmp_path / "root"
    outside = tmp_path / "outside"
    outside.mkdir()
    link = root / "docs/dev/tmp/.trash/2026-07-13/a"
    link.parent.mkdir(parents=True)
    link.symlink_to(outside, target_is_directory=True)

    dest = tu.trash_dest(root, "a/junk.log", "2026-07-13")

    assert dest.resolve().is_relative_to(root.resolve())
    assert not dest.resolve().is_relative_to(outside.resolve())


def test_main_refuses_a_path_that_ends_in_dotdot(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "..")

    assert out["moved"] == []
    assert out["refused"] == [{"path": "..", "reason": "outside repo"}]


def test_dry_run_without_apply_reports_the_trash_dest_path(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "charts/sub/old_junk.log")
    expected = _expected_trash(repo, "charts/sub/old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "charts/sub/old_junk.log")

    assert expected == (
        f"docs/dev/tmp/.trash/{FROZEN_DATE}/charts/sub/old_junk.log")
    assert out["moved"] == [{"path": "charts/sub/old_junk.log",
                             "trash": expected}]
    assert out["refused"] == []


def test_dry_run_without_apply_reports_a_dup_suffix_on_a_taken_dest(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "old_junk.log", "new")
    taken = repo / "docs/dev/tmp/.trash" / FROZEN_DATE / "old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.write_text("earlier")

    out, _ = _run_main(repo, monkeypatch, capsys, "old_junk.log")

    assert len(out["moved"]) == 1
    assert out["moved"][0]["path"] == "old_junk.log"
    trash = out["moved"][0]["trash"]
    prefix = f"docs/dev/tmp/.trash/{FROZEN_DATE}/old_junk.log.dup"
    assert trash.startswith(prefix) and trash[len(prefix):].isdigit()
    assert not (repo / trash).exists()
    assert taken.read_text() == "earlier"
    assert p.read_text() == "new"
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


def test_dry_run_without_apply_prints_the_dry_run_marker(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "old_junk.log")

    out, err = _run_main(repo, monkeypatch, capsys, "old_junk.log")

    assert DRY_RUN_MARKER in err.splitlines()
    assert DRY_RUN_MARKER not in json.dumps(out)


def test_apply_moves_the_file_and_writes_a_manifest_row(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "charts/sub/old_junk.log")
    expected = _expected_trash(repo, "charts/sub/old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys,
                       "--apply", "charts/sub/old_junk.log")

    assert out["moved"] == [{"path": "charts/sub/old_junk.log",
                             "trash": expected}]
    assert not p.exists()
    assert (repo / expected).read_text() == "j"
    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row == [FROZEN_DATE, "brush-junk", "charts/sub/old_junk.log",
                   expected.removeprefix("docs/dev/tmp/")]


def test_dry_run_without_apply_prints_the_marker_exactly_once_regardless_of_path_count(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "old_junk.log")
    _old_file(repo, "charts/sub/old_junk.log")

    two, two_err = _run_main(repo, monkeypatch, capsys,
                             "old_junk.log", "charts/sub/old_junk.log")
    none, none_err = _run_main(repo, monkeypatch, capsys, "tracked.log")

    assert len(two["moved"]) == 2
    assert two_err.splitlines().count(DRY_RUN_MARKER) == 1
    assert none["moved"] == []
    assert len(none["refused"]) == 1
    assert none_err.splitlines().count(DRY_RUN_MARKER) == 1


def test_apply_honors_the_rule_flag_in_the_manifest(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "old_junk.log")
    expected = _expected_trash(repo, "old_junk.log")

    _run_main(repo, monkeypatch, capsys,
              "--apply", "--rule", "custom-rule", "old_junk.log")

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row[1] == "custom-rule"
    assert row == [FROZEN_DATE, "custom-rule", "old_junk.log",
                   expected.removeprefix("docs/dev/tmp/")]


def test_apply_prints_no_dry_run_marker(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "old_junk.log")

    _, err = _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    assert DRY_RUN_MARKER not in err


def test_preview_json_states_applied_false_and_writes_no_manifest(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "old_junk.log")

    assert out["applied"] is False
    assert [e["path"] for e in out["moved"]] == ["old_junk.log"]
    assert p.is_file()
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


def test_apply_json_states_applied_true_and_keeps_the_list_shapes(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys,
                       "--apply", "old_junk.log", "tracked.log")

    assert out["applied"] is True
    assert [e["path"] for e in out["moved"]] == ["old_junk.log"]
    assert [r["path"] for r in out["refused"]] == ["tracked.log"]
    assert not p.exists()


@pytest.mark.parametrize("apply", [False, True])
def test_applied_reports_the_mode_not_whether_anything_moved(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], apply: bool) -> None:
    argv = ["--apply"] if apply else []

    out, _ = _run_main(repo, monkeypatch, capsys, *argv, "tracked.log")

    assert out["moved"] == []
    assert len(out["refused"]) == 1
    assert out["applied"] is apply


def test_preview_moves_nothing(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "charts/sub/old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "charts/sub/old_junk.log")

    assert p.read_text() == "j"
    assert not (repo / "docs").exists()
    assert [e["path"] for e in out["moved"]] == ["charts/sub/old_junk.log"]


def test_preview_json_matches_the_apply_run(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "charts/sub/old_junk.log")
    _old_file(repo, "old logs/run one.log")
    _old_file(repo, "docs/dev/project-management/keep.bin", "k")
    corpus = ["charts/sub/old_junk.log", "old logs/run one.log",
              "tracked.log", "docs/dev/project-management/keep.bin"]
    manifest = repo / "docs/dev/tmp/.trash/manifest.tsv"

    # Preview writes nothing, so the files' mtimes still clear --min-age-days.
    preview, _ = _run_main(repo, monkeypatch, capsys, *corpus)
    assert not manifest.exists()
    applied, _ = _run_main(repo, monkeypatch, capsys, "--apply", *corpus)

    assert len(preview["moved"]) == 2
    assert len(preview["refused"]) == 2
    assert preview == {**applied, "applied": False}
    assert manifest.exists()
    for entry in applied["moved"]:
        assert (repo / entry["trash"]).read_text() == "j"
        assert not (repo / entry["path"]).exists()


def test_main_refuses_a_dotenv_file_passed_directly(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, ".env", "TOKEN=x")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", ".env")

    assert out["moved"] == []
    assert [r["reason"] for r in out["refused"]] == ["protected name"]
    assert p.read_text() == "TOKEN=x"


def test_main_refuses_a_directory_holding_protected_files(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """A directory's own name clears every veto; its contents must not."""
    _old_file(repo, "sdir/.env", "TOKEN=x")
    _old_file(repo, "sdir/NOTES.md", "notes")
    _old_file(repo, "sdir/a.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "sdir")

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == ["sdir"]
    assert (repo / "sdir/.env").read_text() == "TOKEN=x"
    assert (repo / "sdir/NOTES.md").read_text() == "notes"
    assert (repo / "sdir/a.log").exists()
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


def test_preview_refuses_a_directory_holding_protected_files(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """The same refusal happens in dry-run, before --apply is ever passed."""
    _old_file(repo, "sdir/.env", "TOKEN=x")
    _old_file(repo, "sdir/NOTES.md", "notes")
    _old_file(repo, "sdir/a.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "sdir")

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == ["sdir"]
    assert (repo / "sdir/.env").is_file()
    assert (repo / "sdir/NOTES.md").is_file()
    assert (repo / "sdir/a.log").is_file()


def test_main_refuses_a_directory_holding_a_protected_file_nested_below_another_directory(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """The protected file sits two levels down; the whole candidate is refused."""
    _old_file(repo, "sdir/inner/.env", "TOKEN=x")
    _old_file(repo, "sdir/inner/a.log")
    _old_file(repo, "sdir/b.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "sdir")

    assert out["moved"] == []
    assert [r["path"] for r in out["refused"]] == ["sdir"]
    assert (repo / "sdir/inner/.env").read_text() == "TOKEN=x"
    assert (repo / "sdir/inner/a.log").exists()
    assert (repo / "sdir/b.log").exists()
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


def _fake_gh_run(monkeypatch: pytest.MonkeyPatch, *, rc: int = 0,
                 stdout: str = "[]",
                 side_effect: Exception | None = None) -> None:
    """Replace cf.subprocess.run with a fake `gh pr list` seam.

    Non-`gh` commands (git, pgrep, ...) fall through to the real
    subprocess.run so the rest of collect_facts keeps working normally.
    """
    real = cf.subprocess.run

    def fake(cmd, *a, **kw):
        if cmd[0] == "gh":
            if side_effect is not None:
                raise side_effect
            return subprocess.CompletedProcess(cmd, rc, stdout=stdout,
                                               stderr="")
        return real(cmd, *a, **kw)

    monkeypatch.setattr(cf.subprocess, "run", fake)
    monkeypatch.setattr(cf.shutil, "which", lambda name: "/usr/bin/gh"
                        if name == "gh" else None)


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


def _collect(repo: Path, monkeypatch: pytest.MonkeyPatch,
            capsys: pytest.CaptureFixture[str]) -> dict:
    """Run collect_facts.main() in-process so the gh seam monkeypatch applies."""
    monkeypatch.setattr(
        "sys.argv", ["collect_facts.py", "--repo", str(repo), "--fast"])
    cf.main()
    return json.loads(capsys.readouterr().out)


def test_collector_reports_prs_normally_on_success(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    prs = [{"number": 1, "headRefName": "feat", "state": "OPEN"}]
    _fake_gh_run(monkeypatch, rc=0, stdout=json.dumps(prs))

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] == prs
    assert not any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_reports_no_open_prs_as_a_known_empty_list(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] == []
    assert not any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_surfaces_a_warning_and_null_prs_on_a_failed_gh_call(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=1, stdout="")

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])
    # the probe failing must not wipe out unrelated fact sections
    assert facts["branches"] is not None
    assert facts["stashes"] is not None


def test_collector_never_reports_an_error_object_as_the_pr_list(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0,
                stdout=json.dumps({"message": "rate limited"}))

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert facts["open_prs"] != {"message": "rate limited"}
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_never_reports_a_bare_scalar_reply_as_the_pr_list(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="null")

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_surfaces_a_warning_on_malformed_json(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="not json at all")

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_surfaces_a_warning_on_a_timed_out_gh_call(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch,
                side_effect=subprocess.TimeoutExpired(cmd=["gh"], timeout=15))

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_collector_surfaces_a_warning_when_gh_is_missing_distinct_from_zero_prs(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Missing `gh` must read as unknown, never as the known-empty case."""
    monkeypatch.setattr(cf.shutil, "which", lambda name: None)

    facts = _collect(repo, monkeypatch, capsys)

    assert facts["open_prs"] is None
    assert any(w.startswith("open_prs") for w in facts["warnings"])


def test_open_prs_unknown_state_is_distinguishable_from_a_known_empty_list(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """A guard deciding branch-deletion eligibility must be able to tell
    'no open PRs confirmed' (`[]`) apart from 'could not find out' (`None`
    plus a warning) - collapsing them is exactly the regression (00096)."""
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")
    known_empty = _collect(repo, monkeypatch, capsys)

    _fake_gh_run(monkeypatch, rc=1, stdout="")
    unknown = _collect(repo, monkeypatch, capsys)

    assert known_empty["open_prs"] == []
    assert unknown["open_prs"] is None
    assert not any(w.startswith("open_prs") for w in known_empty["warnings"])
    assert any(w.startswith("open_prs") for w in unknown["warnings"])


def test_main_moves_a_directory_containing_only_old_junk(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Control: an eligible junk-only directory still moves whole."""
    _old_file(repo, "sdir/a.log")
    _old_file(repo, "sdir/inner/b.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "sdir")

    assert out["refused"] == []
    assert [e["path"] for e in out["moved"]] == ["sdir"]
    assert not (repo / "sdir").exists()
    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row[2] == "sdir"


# -- shared-destination-base regression (00106): brush's manifest fourth
# field must be store-relative (relative to docs/dev/tmp, no leading
# "docs/dev/tmp/"), matching purge-devtmp's writer, while the move-location
# and the moved/preview JSON "trash" path stay repository-relative as today.

def test_manifest_fourth_field_is_store_relative_for_a_nested_path(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "charts/sub/old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys,
                       "--apply", "charts/sub/old_junk.log")

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row[3] == f".trash/{FROZEN_DATE}/charts/sub/old_junk.log"
    assert not row[3].startswith("docs/")
    assert "docs/dev/tmp" not in row[3]
    # the move itself, and the moved/preview JSON, stay repository-relative
    repo_relative = f"docs/dev/tmp/.trash/{FROZEN_DATE}/charts/sub/old_junk.log"
    assert out["moved"] == [{"path": "charts/sub/old_junk.log",
                             "trash": repo_relative}]
    assert (repo / repo_relative).is_file()


def test_manifest_fourth_field_is_store_relative_for_a_top_level_file(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Second, distinct fixture value: an un-nested path at the top level."""
    _old_file(repo, "old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row[3] == f".trash/{FROZEN_DATE}/old_junk.log"
    assert not row[3].startswith("docs/")
    repo_relative = f"docs/dev/tmp/.trash/{FROZEN_DATE}/old_junk.log"
    assert out["moved"] == [{"path": "old_junk.log", "trash": repo_relative}]
    assert (repo / repo_relative).is_file()


def test_manifest_fourth_field_is_store_relative_on_a_collision_suffix(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """A dup-suffixed destination is still spelled from the store, not the repo root."""
    _old_file(repo, "old_junk.log", "new")
    taken = repo / "docs/dev/tmp/.trash" / FROZEN_DATE / "old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.write_text("earlier")

    _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    prefix = f".trash/{FROZEN_DATE}/old_junk.log.dup"
    assert row[3].startswith(prefix) and row[3][len(prefix):].isdigit()
    assert not row[3].startswith("docs/")
    assert (repo / f"docs/dev/tmp/{row[3]}").is_file()


def test_manifest_appends_a_store_relative_row_after_an_old_repository_relative_row_unchanged(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """An old-format row already on disk must survive byte-identical."""
    manifest = repo / "docs/dev/tmp/.trash/manifest.tsv"
    manifest.parent.mkdir(parents=True)
    old_row = (f"2026-07-13\tbrush-junk\tprior.log\t"
              f"docs/dev/tmp/.trash/2026-07-13/prior.log\n")
    manifest.write_text(old_row)
    _old_file(repo, "old_junk.log")

    _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    lines = manifest.read_text().splitlines(keepends=True)
    assert lines[0] == old_row
    new_row = lines[1].rstrip("\n").split("\t")
    assert new_row == [FROZEN_DATE, "brush-junk", "old_junk.log",
                       f".trash/{FROZEN_DATE}/old_junk.log"]


def test_brush_and_purge_devtmp_manifest_rows_share_one_store_base(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Both writers' fourth field must resolve under the same docs/dev/tmp
    store, proving the shared convention, not just brush's own literal."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                           / "purge-devtmp" / "scripts"))
    import purge_devtmp as pd

    store = repo / "docs" / "dev" / "tmp"
    store.mkdir(parents=True)
    (store / "stale.log").write_text("s")
    pd.trash_file(store, Path("stale.log"), "2026-07-13")

    _old_file(repo, "old_junk.log")
    _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    rows = [line.split("\t") for line in
            (store / ".trash" / "manifest.tsv").read_text().strip().splitlines()]
    assert len(rows) == 2
    for row in rows:
        assert (repo / "docs/dev/tmp" / row[3]).is_file()


def test_restore_recipe_puts_rows_from_both_tools_back_in_place(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """One recipe, `mv docs/dev/tmp/<fourth> <third>` from the repo root,
    must restore a purge-devtmp row and a brush row with the same name."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                           / "purge-devtmp" / "scripts"))
    import purge_devtmp as pd

    store = repo / "docs" / "dev" / "tmp"
    (store / "sub").mkdir(parents=True)
    (store / "sub" / "x.log").write_text("purge")
    pd.trash_file(store, Path("sub/x.log"), "2026-07-13")

    _old_file(repo, "sub/x.log", "brush")
    _run_main(repo, monkeypatch, capsys, "--apply", "sub/x.log")
    assert not (repo / "sub/x.log").exists()
    assert not (store / "sub" / "x.log").exists()

    rows = [line.split("\t") for line in
            (store / ".trash" / "manifest.tsv").read_text().splitlines()]
    assert len(rows) == 2
    for row in rows:
        original = repo / row[2]
        original.parent.mkdir(parents=True, exist_ok=True)
        (store / row[3]).rename(original)

    assert (repo / "sub/x.log").read_text() == "brush"
    assert (store / "sub" / "x.log").read_text() == "purge"


@pytest.mark.parametrize("rel,tracked,prefix", [
    ("DOCS/dev/project-management/record.json", set(), "protected path"),
    (".GIT/description", set(), "protected path"),
    ("Docs/keep.bin", set(), "protected path"),
    ("SRC/keep.py", {"src/keep.py"}, "tracked"),
    ("SRC", {"src/keep.py"}, "tracked"),
    ("src/keep.py", {"Src/Keep.py"}, "tracked"),
    ("src/sub", {"sRC/sUB/keep.py"}, "tracked"),
    ("src", {"Src/Sub/Keep.py"}, "tracked"),
    ("ﬁle.bin", {"File.bin"}, "tracked"),
    ("archive.ﬆ", {"archive.st"}, "tracked"),
    ("docſ/report.bin", set(), "protected path"),
    ("report.rﬆ", set(), "documentation suffix"),
    ("licenſe.bin", set(), "protected name"),
    ("notes.MD", set(), "documentation suffix"),
    ("guide.Rst", set(), "documentation suffix"),
])
def test_static_veto_folds_case_before_every_check(
        rel: str, tracked: set[str], prefix: str) -> None:
    reason = tu._static_veto(rel, tu.tracked_veto_paths(tracked))

    assert reason is not None and reason.startswith(prefix)


def test_main_refuses_protected_and_tracked_paths_typed_in_another_case(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """On a case-insensitive disk the typed spelling names the real file."""
    keep = _old_file(repo, "src/keep.py")
    _git(repo, "add", "src/keep.py")
    _git(repo, "commit", "-qm", "keep")
    record = _old_file(repo, "docs/dev/project-management/record.json")
    notes = _old_file(repo, "notes.MD")
    desc = repo / ".git/description"
    os.utime(desc, (OLD, OLD))
    spellings = ["DOCS/dev/project-management/record.json", ".GIT/description",
                 "SRC/keep.py", "notes.MD"]
    for typed in spellings:
        if not (repo / typed).exists():
            _old_file(repo, typed)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", *spellings)

    protected = "protected path (docs/dev/project-management, docs, .git)"
    assert out["moved"] == []
    assert [r["reason"] for r in out["refused"]] == [
        protected, protected,
        "tracked (use git rm via a reviewed commit instead)",
        "documentation suffix - never auto-trashed"]
    assert record.exists() and desc.exists() and keep.exists()
    assert notes.exists()
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


def test_veto_permits_a_mixed_case_junk_name(repo: Path) -> None:
    """Control: folding case must not widen the vetoes to ordinary junk."""
    _old_file(repo, "Build.LOG")

    assert _veto(repo, "Build.LOG") is None


OUTWARD_REASON = ("refused-outward-store (docs/dev/tmp resolves outside the "
                  "repo; allow it in DEVTMP_OUTWARD_STORES)")


def _link_store(repo: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    (repo / "docs/dev").mkdir(parents=True, exist_ok=True)
    (repo / "docs/dev/tmp").symlink_to(target, target_is_directory=True)


@pytest.mark.parametrize("apply", [False, True])
def test_main_refuses_every_path_when_the_store_leaves_the_repo(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], apply: bool) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    outside = repo.parent / "outside-store"
    _link_store(repo, outside)
    junk = _old_file(repo, "junk.bin")
    other = _old_file(repo, "other.bin")
    argv = ["--apply"] if apply else []

    out, _ = _run_main(repo, monkeypatch, capsys, *argv, "junk.bin",
                       "./other.bin")

    assert out["moved"] == []
    reason = f"{OUTWARD_REASON}: {outside.resolve()}"
    assert out["refused"] == [{"path": "junk.bin", "reason": reason},
                              {"path": "./other.bin", "reason": reason}]
    assert junk.read_text() == "j"
    assert other.read_text() == "j"
    assert not (outside / ".trash").exists()


def test_main_refuses_a_dangling_outward_link_without_creating_its_target(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    missing = repo.parent / "missing-store"
    (repo / "docs/dev").mkdir(parents=True, exist_ok=True)
    (repo / "docs/dev/tmp").symlink_to(missing, target_is_directory=True)
    junk = _old_file(repo, "junk.bin")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

    assert out["refused"] == [{
        "path": "junk.bin", "reason": f"{OUTWARD_REASON}: {missing.resolve()}"}]
    assert junk.read_text() == "j"
    assert not missing.exists()


def test_main_outward_allowlist_compares_path_components_not_string_prefixes(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    outside = repo.parent / "outside-store"
    _link_store(repo, outside)
    (repo.parent / "outside").mkdir()
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(repo.parent / "outside"))
    junk = _old_file(repo, "junk.bin")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

    assert out["refused"] == [{
        "path": "junk.bin", "reason": f"{OUTWARD_REASON}: {outside.resolve()}"}]
    assert junk.read_text() == "j"
    assert not (outside / ".trash").exists()


def test_allowed_outward_roots_ignores_empty_and_relative_entries(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real_root = tmp_path / "real-root"
    real_root.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(real_root, target_is_directory=True)
    (tmp_path / "relative" / "dir").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES",
                       os.pathsep.join(["", "relative/dir", str(alias)]))
    assert tu.allowed_outward_roots() == [Path(os.path.realpath(real_root))]
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", "")
    assert tu.allowed_outward_roots() == []
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES")
    assert tu.allowed_outward_roots() == []


def test_allowed_outward_roots_expands_a_leading_tilde(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch, isolate_home) -> None:
    home = tmp_path / "home"
    (home / "stores").mkdir(parents=True)
    isolate_home(home)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", "~/stores")
    assert tu.allowed_outward_roots() == [Path(os.path.realpath(home / "stores"))]


def test_main_trashes_into_an_allowlisted_outward_store(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    outside = repo.parent / "outside-store"
    _link_store(repo, outside)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(outside))
    junk = _old_file(repo, "junk.bin")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

    assert out["refused"] == []
    assert [e["path"] for e in out["moved"]] == ["junk.bin"]
    assert not os.path.lexists(junk)
    assert (outside / ".trash" / FROZEN_DATE / "junk.bin").read_text() == "j"
    row = (outside / ".trash/manifest.tsv").read_text().strip().split("\t")
    assert row[2] == "junk.bin"


def test_main_trashes_through_a_store_linked_inside_the_repo(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    scratch = repo / ".scratch"
    _link_store(repo, scratch)
    junk = _old_file(repo, "junk.bin")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

    assert out["refused"] == []
    assert [e["path"] for e in out["moved"]] == ["junk.bin"]
    assert not os.path.lexists(junk)
    assert (scratch / ".trash" / FROZEN_DATE / "junk.bin").read_text() == "j"


TRASH_ENTRIES = [".trash", f".trash/{FROZEN_DATE}", ".trash/manifest.tsv",
                 ".trash/manifest.tsv.tmp"]


def _fail_walk(error: OSError) -> None:
    raise error


def _snapshot(root: Path) -> dict[str, object]:
    """Every entry below root: link target, file bytes, or None for a dir."""
    entries: dict[str, object] = {}
    for base, dirs, files in os.walk(root, onerror=_fail_walk,
                                    followlinks=False):
        for name in dirs + files:
            path = Path(base) / name
            if path.is_symlink():
                content: object = os.readlink(path)
            else:
                content = path.read_bytes() if path.is_file() else None
            entries[path.relative_to(root).as_posix()] = content
    return entries


def _assert_all_refused(repo: Path, monkeypatch: pytest.MonkeyPatch,
                        capsys: pytest.CaptureFixture[str], apply: bool,
                        token: str, culprit: Path) -> None:
    """Two old junk files are both refused, naming the token and the path at
    fault, and nothing changes."""
    names = ["junk.bin", "old logs/other.bin"]
    for name in names:
        _old_file(repo, name, name)
    before = _snapshot(repo.parent)
    argv = ["--apply"] if apply else []

    out, _ = _run_main(repo, monkeypatch, capsys, *argv, *names)

    assert out["applied"] is apply
    assert out["moved"] == []
    assert [e["path"] for e in out["refused"]] == names
    assert all(e["reason"].startswith(token)
               and e["reason"].endswith(f": {culprit}")
               for e in out["refused"]), out["refused"]
    assert _snapshot(repo.parent) == before


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize("place", ["outside", "r/docs/dev/tmp-evil"])
@pytest.mark.parametrize("entry", TRASH_ENTRIES)
def test_main_refuses_a_trash_path_linked_out_of_the_store(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], entry: str, place: str,
        apply: bool) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    link = repo / "docs/dev/tmp" / entry
    link.parent.mkdir(parents=True)
    target = repo.parent / place
    if "manifest" in entry:
        target.write_text("precious\n")
    else:
        target.mkdir()
        (target / "manifest.tsv").write_text("precious\n")
    link.symlink_to(target, target_is_directory=target.is_dir())

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-outward-trash", target.resolve())


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize("entry", TRASH_ENTRIES)
def test_main_refuses_a_dangling_trash_link_without_creating_its_target(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], entry: str, apply: bool) -> None:
    link = repo / "docs/dev/tmp" / entry
    link.parent.mkdir(parents=True)
    link.symlink_to(repo.parent / "missing")

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-outward-trash",
                        (repo.parent / "missing").resolve())


def test_main_allowlist_does_not_lift_the_outward_trash_refusal(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(repo.parent))
    store = repo.parent / "outside-store"
    _link_store(repo, store)
    (repo.parent / "outside").mkdir()
    (store / ".trash").symlink_to(repo.parent / "outside",
                                  target_is_directory=True)

    _assert_all_refused(repo, monkeypatch, capsys, True,
                        "refused-outward-trash",
                        (repo.parent / "outside").resolve())


BROKEN_TRASH = {
    "dangling-trash": (".trash", "missing"),
    "self-loop-trash": (".trash", ".trash"),
    "trash-is-the-store": (".trash", "."),
    "trash-is-a-live-directory": (".trash", "nested"),
    "dangling-batch": (f".trash/{FROZEN_DATE}", "missing"),
    "batch-is-a-file": (f".trash/{FROZEN_DATE}", "../one.txt"),
    "self-loop-manifest": (".trash/manifest.tsv", "manifest.tsv"),
    "manifest-is-a-directory": (".trash/manifest.tsv", "../nested"),
    "dangling-manifest-rewrite": (".trash/manifest.tsv.tmp", "missing"),
    "batch-is-the-trash": (f".trash/{FROZEN_DATE}", "."),
    "batch-is-a-live-directory": (f".trash/{FROZEN_DATE}", "../nested"),
    "manifest-is-a-live-file": (".trash/manifest.tsv", "../one.txt"),
    "manifest-rewrite-is-a-live-file": (".trash/manifest.tsv.tmp",
                                        "../one.txt"),
}


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize("entry,target", BROKEN_TRASH.values(),
                         ids=BROKEN_TRASH.keys())
def test_main_refuses_an_unusable_trash_path_inside_the_store(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], entry: str, target: str,
        apply: bool) -> None:
    store = repo / "docs/dev/tmp"
    _old_file(repo, "docs/dev/tmp/one.txt")
    _old_file(repo, "docs/dev/tmp/nested/live.txt")
    link = store / entry
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(target)

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-unusable-trash", store.resolve() / entry)


def test_main_refuses_a_plain_file_named_trash(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    trash = _old_file(repo, "docs/dev/tmp/.trash", "not a directory")

    _assert_all_refused(repo, monkeypatch, capsys, True,
                        "refused-unusable-trash", trash.resolve())


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize("allowlisted", [True, False])
@pytest.mark.parametrize("target", ["r", ".", "r/.git", "r/.git/hooks"])
def test_main_refuses_a_store_that_holds_the_repo_or_sits_in_git(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], target: str, allowlisted: bool,
        apply: bool) -> None:
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES",
                       str(repo.parent) if allowlisted else "")
    _link_store(repo, repo.parent / target)

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-repo-root-store",
                        (repo.parent / target).resolve())


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize("alias", ["R", "r/.GIT/hooks"])
def test_main_refuses_a_store_that_spells_the_repo_or_git_in_another_case(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], alias: str, apply: bool) -> None:
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(repo.parent))
    if not (repo.parent / alias).exists():
        pytest.skip("case-sensitive disk: the alias names nothing")
    _link_store(repo, repo.parent / alias)

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-repo-root-store",
                        Path(os.path.realpath(repo.parent / alias)))


@pytest.mark.parametrize("apply", [False, True])
def test_main_refuses_a_store_in_the_real_directory_behind_a_linked_git(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], apply: bool) -> None:
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(repo.parent))
    gitdir = repo.parent / "gitdir"
    (repo / ".git").rename(gitdir)
    (repo / ".git").symlink_to(gitdir, target_is_directory=True)
    _link_store(repo, gitdir / "objects")

    _assert_all_refused(repo, monkeypatch, capsys, apply,
                        "refused-repo-root-store",
                        (gitdir / "objects").resolve())


@pytest.mark.parametrize("target", [None, "scratch", ".git-scratch"])
def test_main_trashes_into_a_contained_store_on_first_and_later_runs(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], target: str | None) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    store = repo / (target or "docs/dev/tmp")
    if target:
        _link_store(repo, store)
    for name in ("first.bin", "second.bin"):
        junk = _old_file(repo, name, name)
        for argv in ([], ["--apply"]):
            assert junk.read_text() == name
            out, _ = _run_main(repo, monkeypatch, capsys, *argv, name)
            assert out["refused"] == []
            assert [e["path"] for e in out["moved"]] == [name]
        assert not junk.exists()
        assert (store / ".trash" / FROZEN_DATE / name).read_text() == name


def test_main_refuses_a_batch_linked_to_an_expired_batch(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    """The next purge would delete that batch with the files just moved."""
    trash = repo / "docs/dev/tmp/.trash"
    _old_file(repo, "docs/dev/tmp/.trash/2000-01-01/old.txt")
    (trash / FROZEN_DATE).symlink_to("2000-01-01", target_is_directory=True)

    _assert_all_refused(repo, monkeypatch, capsys, True,
                        "refused-unusable-trash",
                        trash.resolve() / FROZEN_DATE)


@pytest.mark.skipif(os.name == "nt", reason="Windows refuses to create such a link")
def test_main_refuses_a_store_link_with_an_over_long_target(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    (repo / "docs/dev").mkdir(parents=True)
    target = repo.parent / ("x" * 300)
    (repo / "docs/dev/tmp").symlink_to(target)

    _assert_all_refused(repo, monkeypatch, capsys, True,
                        "refused-outward-store",
                        Path(os.path.realpath(repo.parent)) / target.name)


def test_apply_keeps_manifest_bytes_that_are_not_utf8(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    manifest = _old_file(repo, "docs/dev/tmp/.trash/manifest.tsv")
    manifest.write_bytes(b"\xff\xfe\n")
    _old_file(repo, "junk.bin")

    _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")
    tu.note_manifest(repo, FROZEN_DATE, "brush-junk", "bad\udcff.bin", "x")

    rows = manifest.read_bytes().split(b"\n")
    assert rows[0] == b"\xff\xfe"
    assert rows[1].endswith(b"/junk.bin")
    assert b"\tbad\xff.bin\t" in rows[2]


def test_load_tracked_decodes_git_output_as_utf8_on_every_host(
        repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The locale codec would misspell the name and lose its protection."""
    real = subprocess.run

    def git_prints_raw_names(cmd, **kwargs):
        script = r"import sys; sys.stdout.buffer.write(b'caf\xc3\xa9\0b\xff\0')"
        return real([sys.executable, "-c", script], **kwargs)

    monkeypatch.setattr(tu.subprocess, "run", git_prints_raw_names)

    assert tu.load_tracked(repo) == {"caf\u00e9", "b\udcff"}


# -- remote and integrity facts (00200)

def _git_out(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def _commit(repo: Path, name: str) -> None:
    (repo / name).write_text(name)
    _git(repo, "add", name)
    _git(repo, "commit", "-qm", name)


@pytest.fixture()
def origin_repo(repo: Path, tmp_path: Path) -> Path:
    """`repo` with master pushed to a bare `origin`."""
    bare = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True,
                   capture_output=True)
    _git(repo, "remote", "add", "origin", str(bare))
    _git(repo, "push", "-q", "origin", "master")
    return repo


def _push_branch(repo: Path, branch: str, commit: bool) -> None:
    _git(repo, "checkout", "-q", "-b", branch)
    if commit:
        _commit(repo, f"{branch}.txt")
    _git(repo, "push", "-q", "origin", branch)
    _git(repo, "checkout", "-q", "master")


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


def test_fast_mode_skips_integrity_and_history_secrets(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _fake_gh_run(monkeypatch, rc=0, stdout="[]")

    facts = _collect(repo, monkeypatch, capsys)

    assert "integrity" not in facts
    assert "history_secrets" not in facts
    assert facts["remote_branches"] == []
    assert facts["tags"] == {"remote": None, "local_only": [], "differs": []}


def test_apply_preserves_a_linked_worktree_git_file(
        repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    linked = tmp_path / "linked"
    _git(repo, "worktree", "add", "--detach", str(linked))
    git_file = linked / ".git"
    before = git_file.read_bytes()
    os.utime(git_file, (OLD, OLD))

    out, _ = _run_main(linked, monkeypatch, capsys, "--apply", ".git")

    assert out["moved"] == []
    assert out["refused"][0]["reason"].startswith("protected path")
    assert git_file.read_bytes() == before


@pytest.mark.parametrize("opts", [(), ("--apply",)])
def test_repo_root_is_refused(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], opts: tuple[str, ...]) -> None:
    out, _ = _run_main(repo, monkeypatch, capsys, "--min-age-days", "0", *opts, ".")

    assert out["moved"] == []
    assert out["refused"] == [{"path": ".", "reason": "repository root"}]


@pytest.mark.parametrize("parent_blocked", [False, True])
def test_apply_collision_records_the_path_that_actually_moved(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], parent_blocked: bool) -> None:
    timestamp = 1234567890

    class FrozenTime(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromtimestamp(timestamp, tz)

    monkeypatch.setattr(tu.datetime, "datetime", FrozenTime)
    batch = f"docs/dev/tmp/.trash/{FROZEN_DATE}"
    rel = "nested/junk.bin" if parent_blocked else "junk.bin"
    leaf = f"{batch}/{rel}"
    if parent_blocked:
        leaf = f"{batch}/nested"
    blocker = _old_file(repo, leaf, "existing file")
    first_suffix = blocker.with_name(f"{blocker.name}.dup{timestamp}")
    if parent_blocked:
        first_suffix.write_text("second existing file")
    else:
        first_suffix.mkdir()
    new = _old_file(repo, rel, "move me")
    os.utime(new, (timestamp - 7 * 86400, timestamp - 7 * 86400))

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", rel)

    store = repo / "docs/dev/tmp"
    row = (store / ".trash/manifest.tsv").read_text().strip().split("\t")
    assert row[2] == rel
    assert (store / row[3]).read_text() == "move me"
    assert out["moved"] == [{"path": rel, "trash": f"docs/dev/tmp/{row[3]}"}]
    assert blocker.read_text() == "existing file"
    if parent_blocked:
        assert first_suffix.read_text() == "second existing file"
    else:
        assert list(first_suffix.iterdir()) == []
    assert not new.exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows control characters in names")
@pytest.mark.parametrize("rel", ["build\tjob.log", "build\njob.log", "build\rjob.log"])
def test_apply_refuses_paths_that_cannot_round_trip_in_manifest(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], rel: str) -> None:
    junk = _old_file(repo, rel)

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", rel)

    assert out["moved"] == []
    assert out["refused"][0]["reason"].startswith("refused-unsafe-path")
    assert junk.is_file()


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


@pytest.mark.parametrize("doc,command", [
    ("hygiene-rules.md", "git push origin --delete refs/heads/<branch>"),
    ("hygiene-rules.md", "git push origin refs/tags/<tag>"),
    ("report-template.md", "git push origin --delete refs/heads/old-feature"),
    ("report-template.md", "git push origin refs/tags/v1.2.0"),
])
def test_report_push_commands_name_the_full_ref(doc: str, command: str) -> None:
    references = Path(__file__).resolve().parents[1] / "references"

    assert command in (references / doc).read_text(encoding="utf-8")


def test_apply_moves_nothing_when_git_cannot_list_tracked_files(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    junk = _old_file(repo, "junk.bin")
    (repo / ".git/index").write_bytes(b"not an index")

    with pytest.raises(SystemExit, match="git ls-files failed"):
        _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

    assert junk.is_file()


@pytest.mark.parametrize("rule", ["a\tb", "a\nb", "a\rb", "a\u2028b"])
def test_apply_refuses_a_rule_that_would_break_the_manifest_row(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], rule: str) -> None:
    junk = _old_file(repo, "junk.bin")

    with pytest.raises(SystemExit) as exc:
        _run_main(repo, monkeypatch, capsys, "--rule", rule, "--apply", "junk.bin")

    assert exc.value.code == 2
    assert junk.is_file()


def test_apply_does_not_move_a_new_file_into_an_earlier_trashed_directory(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "cache/a.bin", "first")
    _run_main(repo, monkeypatch, capsys, "--apply", "cache")
    _old_file(repo, "cache/b.bin", "second")

    out, _ = _run_main(repo, monkeypatch, capsys, "--apply", "cache/b.bin")

    batch = repo / "docs/dev/tmp/.trash" / FROZEN_DATE
    assert [p.name for p in (batch / "cache").iterdir()] == ["a.bin"]
    assert (repo / out["moved"][0]["trash"]).read_text() == "second"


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
