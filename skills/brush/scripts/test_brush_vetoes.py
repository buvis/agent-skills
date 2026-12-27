"""trash_untracked.py: the paths it must refuse, and how it spells them."""

from __future__ import annotations

import json
import os
import posixpath
import subprocess
from pathlib import Path

import pytest

import trash_untracked as tu
from brush_test_helpers import OLD, _git, _old_file, _run_main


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


def test_main_refuses_a_path_that_ends_in_dotdot(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    out, _ = _run_main(repo, monkeypatch, capsys, "--apply",
                       "--min-age-days", "0", "..")

    assert out["moved"] == []
    assert out["refused"] == [{"path": "..", "reason": "outside repo"}]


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


@pytest.mark.parametrize("opts", [(), ("--apply",)])
def test_repo_root_is_refused(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], opts: tuple[str, ...]) -> None:
    out, _ = _run_main(repo, monkeypatch, capsys, "--min-age-days", "0", *opts, ".")

    assert out["moved"] == []
    assert out["refused"] == [{"path": ".", "reason": "repository root"}]
