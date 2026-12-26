"""trash_untracked.py: refusal of a store or trash path that is not contained."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import trash_untracked as tu
from brush_test_helpers import FROZEN_DATE, _old_file, _run_main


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
