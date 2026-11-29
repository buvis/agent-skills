"""Archive trees: what a failed build removes, which names the index keeps, and one remover.

Split from test_eval_tree_archive_staging.py for size; the staged-repo
builders are test_eval_tree_archive_safety_modes.py's, so there is one
spelling of each.
"""
import ast
import errno
from pathlib import Path

import pytest

from eval_harness import evidence, trees

from test_eval_tree_archive_safety_modes import (
    _expected_index, _index_modes, _members, _staged_with_inverted_modes,
)


def _names(parent: Path) -> set:
    """Every entry in `parent`: a directory left behind shows here."""
    return {path.name for path in parent.iterdir()}


# -- R3: an ancestor already gone does not stop the cleanup -----------------


@pytest.mark.parametrize("held", [False, True], ids=["ancestors-empty", "ancestor-holds-a-file"])
def test_discard_build_walks_past_a_parent_already_gone_up_to_the_ancestor_it_made(tmp_path, held):
    base = tmp_path / "base"
    made = base / "made"
    (made / "mid").mkdir(parents=True)
    (base / "made-kept").mkdir()
    if held:
        (made / "held.txt").write_bytes(b"held\n")
    # `gone` was never made: the build failed before it existed.
    staging = made / "mid" / "gone" / "template.staging-0"

    trees._discard_build(staging, made)

    # A non-empty ancestor stops the walk; nothing at or above `base` is touched.
    assert _names(base) == ({"made", "made-kept"} if held else {"made-kept"})
    if held:
        assert _names(made) == {"held.txt"}


def test_discard_build_stops_at_the_ancestor_it_made_even_when_the_one_above_is_empty(tmp_path):
    # `base` existed before the build and is empty once `made` goes: only the
    # build's own ancestors are removed, so `base` and everything above it stay.
    (tmp_path / "keep.txt").write_bytes(b"keep\n")
    base = tmp_path / "outer" / "base"
    made = base / "made"
    (made / "mid").mkdir(parents=True)

    trees._discard_build(made / "mid" / "gone" / "template.staging-0", made)

    assert base.is_dir(), "a directory that existed before the build was removed"
    assert _names(base) == set()
    assert _names(tmp_path) == {"keep.txt", "outer"}


@pytest.mark.parametrize("code", [errno.EACCES, errno.EPERM, errno.EBUSY, errno.EIO], ids=errno.errorcode.get)
def test_discard_build_surfaces_an_ancestor_removal_failure_other_than_gone_or_not_empty(
    tmp_path, monkeypatch, code
):
    made = tmp_path / "made"
    (made / "mid").mkdir(parents=True)
    real = Path.rmdir
    refused = OSError(code, "injected rmdir refusal")

    def rmdir(self):
        if self == made / "mid":
            raise refused
        return real(self)

    monkeypatch.setattr(Path, "rmdir", rmdir)

    with pytest.raises(OSError) as excinfo:
        trees._discard_build(made / "mid" / "gone" / "template.staging-0", made)

    assert excinfo.value is refused
    assert _names(tmp_path) == {"made"}


# -- R18: an ignored member has no index mode to set ------------------------


@pytest.mark.parametrize(
    "extra, refused",
    [
        # Ignored only through the directory rule: no suffix gives it away.
        pytest.param("build/run", False, id="ignored-by-a-directory-rule"),
        pytest.param("bin/build/tool", False, id="ignored-by-a-nested-directory-rule"),
        # A file named `build` is not a directory: untracked and not ignored.
        pytest.param("bin/build", True, id="untracked-not-ignored"),
    ],
)
def test_set_index_modes_leaves_an_ignored_executable_member_alone(tmp_path, extra, refused):
    files = {"bin/run": 0o755, "bin/run.txt": 0o644}
    staging = tmp_path / "staging"
    _staged_with_inverted_modes(staging, files)
    (staging / ".gitignore").write_bytes(b"build/\n")
    (staging / extra).parent.mkdir(parents=True, exist_ok=True)
    (staging / extra).write_bytes(b"#!/bin/sh\n")
    folders = sorted({Path(extra).parent.as_posix(), "bin"})
    members = _members({**files, extra: 0o755}, directories=folders)

    if refused:
        with pytest.raises(trees.TreeError) as excinfo:
            trees._set_index_modes(staging, members)
        assert str(excinfo.value) == "%s: no exact match among git's tracked names" % extra
    else:
        trees._set_index_modes(staging, members)
        # Never added, so never in the index: the tracked members still get their modes.
        assert _index_modes(staging) == _expected_index(files)


# -- R21: one tree remover --------------------------------------------------


def _calls_by_name(function: ast.FunctionDef) -> set:
    return {node.func.id for node in ast.walk(function)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}


def test_evidence_removes_trees_with_the_trees_module_s_own_remover():
    assert evidence._remove_tree is trees._remove_tree
    module = ast.parse(Path(evidence.__file__).read_text(encoding="utf-8"))
    functions = {node.name: node for node in ast.walk(module) if isinstance(node, ast.FunctionDef)}
    # The seal removes through the imported name, not a local copy under another one.
    assert "_remove_tree" in _calls_by_name(functions["_write_seal"])
    assert "_remove_tree" not in functions, "evidence.py still defines its own remover"
    # A remover of its own needs these; with none left, nothing imports them.
    imported = {alias.name for node in ast.walk(module) if isinstance(node, ast.Import) for alias in node.names}
    assert imported.isdisjoint({"os", "shutil", "stat", "sys"}), imported
    attributes = {node.attr for node in ast.walk(module) if isinstance(node, ast.Attribute)}
    assert "rmtree" not in attributes, "evidence.py removes a tree without trees._remove_tree"
