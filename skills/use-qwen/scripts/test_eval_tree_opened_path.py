"""The path that is handed back is the path the disk opens.

A `..` after a link spelled in another case makes the walk that follows link
names as written and the walk that merges them part ways. The landing handed
back can then name, in yet another case, a link into a git directory or out of
the tree: a name-merging disk opens that link, so the path is refused.
"""
import os

import pytest

from eval_harness import trees
from test_eval_tree_archive_git_dir import _hooked_clone, _marker_evidence
from test_eval_tree_links import NEEDS_SYMLINKS

HOOK_PATH = "entry/hooks/post-commit"


def _parting_links(last):
    """`entry` climbs out of `X`, which only a merging walk follows, to `LINK`."""
    return {"x": "d/e", "entry": "X/../LINK", "link": last}


@pytest.mark.parametrize(
    "links, relpath",
    [
        pytest.param(_parting_links(".git"), HOOK_PATH, id="other-case"),
        pytest.param(
            {"y": "p/q", "door": "Y/../alia\u017f", "alias": ".git"},
            "door/config",
            id="long-s",
        ),
    ],
)
def test_place_refuses_a_landing_that_opens_a_git_directory(tmp_path, links, relpath):
    with pytest.raises(trees.TreeError) as refused:
        trees._place(tmp_path, relpath, links)

    assert str(refused.value) == relpath + " lands in a git directory"


@pytest.mark.parametrize(
    "links, relpath",
    [
        pytest.param(_parting_links(".."), HOOK_PATH, id="other-case"),
        pytest.param(
            {"y": "p/q", "door": "Y/../HATCH", "hatch": "../elsewhere"},
            "door/notes.txt",
            id="to-a-sibling-of-the-tree",
        ),
    ],
)
def test_place_refuses_a_landing_that_opens_outside_the_tree(tmp_path, links, relpath):
    with pytest.raises(trees.TreeError, match="leaves the tree"):
        trees._place(tmp_path, relpath, links)


@pytest.mark.parametrize(
    "links, landing",
    [
        # Same shape as the refused paths; only where the last link points differs.
        pytest.param(_parting_links("docs"), "LINK/hooks/post-commit", id="directory"),
        pytest.param(_parting_links(".github"), "LINK/hooks/post-commit", id="like-git"),
        pytest.param(_parting_links("repo.git"), "LINK/hooks/post-commit", id="ends-in-git"),
        pytest.param({}, HOOK_PATH, id="no-links"),
    ],
)
def test_place_keeps_a_path_that_opens_an_ordinary_directory(tmp_path, links, landing):
    # A control: it passes before and after the refusal.
    assert trees._place(tmp_path, HOOK_PATH, links) == tmp_path / landing


def _parting_clone(tmp_path, last):
    """A real clone that holds the parting links as symlinks."""
    clone = _hooked_clone(tmp_path)
    (clone / "d" / "e").mkdir(parents=True)
    (clone / "d" / "e" / "keep").write_text("keep\n", encoding="utf-8")
    for name, target in _parting_links(last).items():
        os.symlink(target, clone / name)
    return clone


def _refusal_of(evidence, clone, oracle):
    try:
        trees.overlay_oracle(evidence, clone, oracle)
    except trees.TreeError as error:
        return error
    return None


@NEEDS_SYMLINKS
def test_contained_refuses_a_path_whose_links_on_disk_open_a_git_directory(tmp_path):
    clone = _parting_clone(tmp_path, ".git")

    with pytest.raises(trees.TreeError) as refused:
        trees.contained(clone, HOOK_PATH)

    assert str(refused.value) == HOOK_PATH + " lands in a git directory"


@NEEDS_SYMLINKS
def test_overlay_oracle_plants_no_hook_through_a_landing_that_opens_git(tmp_path):
    clone = _parting_clone(tmp_path, ".git")
    # An ordinary path comes first, so judging only the first one is not enough.
    oracle = ["d/e/other", HOOK_PATH]
    evidence, marker = _marker_evidence(tmp_path, *oracle)

    refusal = _refusal_of(evidence, clone, oracle)
    trees.commit_all(clone, "overlay the oracle")

    # One comparison, so a failure reports all three outcomes, raised or not.
    outcome = {
        "refused": str(refusal) == HOOK_PATH + " lands in a git directory",
        "hook planted": (clone / ".git" / "hooks" / "post-commit").exists(),
        "hook ran": marker.exists(),
    }
    assert outcome == {"refused": True, "hook planted": False, "hook ran": False}, refusal


@NEEDS_SYMLINKS
def test_overlay_oracle_leaves_a_file_outside_the_clone_unchanged(tmp_path):
    clone = _parting_clone(tmp_path, "..")
    sentinel = tmp_path / "sentinel.txt"
    sentinel.write_text("untouched\n", encoding="utf-8")
    relpath = "entry/sentinel.txt"
    evidence, _ = _marker_evidence(tmp_path, relpath)

    refusal = _refusal_of(evidence, clone, [relpath])

    outcome = {
        "refused": "leaves the tree" in str(refusal),
        "sentinel": sentinel.read_text(encoding="utf-8"),
    }
    assert outcome == {"refused": True, "sentinel": "untouched\n"}, refusal
