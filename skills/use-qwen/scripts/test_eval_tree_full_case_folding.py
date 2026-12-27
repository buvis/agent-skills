"""Names that a disk merges under full case folding.

Two names equal under Unicode full case folding, taken together with canonical
equivalence (composed and decomposed spellings), are one name on an APFS disk.
The harness judges for the host that merges the most names, so a link reached
under such a spelling is followed on every host, and two archive members under
one such name are one member.

Every non-ASCII character is written as an escape, so an editor or a git filter
cannot change which pair a case holds.
"""
import os
import tarfile

import pytest

from eval_harness import trees

# `bare_ci` and `built_repo` are fixtures: pytest resolves them from this
# module's own namespace, so they have to be imported even though nothing here
# calls them. `built_repo` itself depends on `bare_ci` by name.
from test_eval_tree_links import (
    DIRECTORY,
    NEEDS_SYMLINKS,
    _crafted_tar,
    bare_ci,
    built_repo,
)
from test_eval_tree_archive_git_dir import _hooked_clone, _marker_evidence
from test_eval_tree_archive_safety import SEAMS, _assert_refused_on_seam

ONE_NAME = [
    pytest.param("alias", "alia\u017f", id="long-s"),
    pytest.param("strasse", "stra\u00dfe", id="sharp-s"),
    pytest.param("\u03c3", "\u03c2", id="final-sigma"),
    pytest.param("fi", "\ufb01", id="ligature"),
    pytest.param("\u03bc", "\u00b5", id="micro-sign"),
    pytest.param("\u00c9ss", "e\u0301\u00df", id="case-form-and-folding"),
    # A control: canonically equivalent, combining marks in another order. It
    # fails for a rule that folds before it normalizes.
    pytest.param("\u1fb4", "\u03b1\u0345\u0301", id="control-mark-order"),
]

# Controls: full folding keeps each of these apart.
TWO_NAMES = [
    pytest.param("strase", "stra\u00dfe", id="one-s-is-not-sharp-s"),
    pytest.param("alia", "alia\u017f", id="long-s-is-not-nothing"),
    pytest.param("i", "\u0131", id="dotless-i"),
    pytest.param("e", "\u00e9", id="accent"),
    pytest.param("f", "\ufb01", id="half-a-ligature"),
]

BOTH_WAYS = pytest.mark.parametrize("swapped", [False, True], ids=["as-listed", "inverse"])


def _assert_place_refuses(root, relpath, links):
    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees._place(root, relpath, links)
    assert str(refused.value).startswith(relpath + " ")


@BOTH_WAYS
@pytest.mark.parametrize("first, second", ONE_NAME)
def test_place_refuses_a_link_to_git_reached_under_a_merged_spelling(
    tmp_path, first, second, swapped
):
    if swapped:
        first, second = second, first

    _assert_place_refuses(tmp_path, second + "/hooks/post-commit", {first: ".git"})


@pytest.mark.parametrize(
    "links, relpath",
    [
        # Only the middle link is reached under the merged spelling.
        pytest.param(
            {"head": "alia\u017f", "alias": "tail", "tail": ".git"},
            "head/hooks/post-commit",
            id="middle-of-a-chain",
        ),
        pytest.param(
            {"head": "strasse", "stra\u00dfe": "tail", "tail": ".git"},
            "head/config",
            id="middle-of-a-chain-sharp-s",
        ),
        # The merged name is a directory above the link, not the link itself.
        pytest.param(
            {"stra\u00dfe/alias": "../.git"},
            "strasse/alias/hooks/post-commit",
            id="directory-above-the-link",
        ),
    ],
)
def test_place_refuses_a_merged_spelling_inside_a_chain_or_a_parent(tmp_path, links, relpath):
    _assert_place_refuses(tmp_path, relpath, links)


@BOTH_WAYS
@pytest.mark.parametrize("first, second", TWO_NAMES)
def test_place_keeps_names_that_full_folding_holds_apart(tmp_path, first, second, swapped):
    # A control.
    if swapped:
        first, second = second, first

    placed = trees._place(tmp_path, second + "/hooks/post-commit", {first: ".git"})

    assert placed == tmp_path / second / "hooks" / "post-commit"


def _clone_with_a_link_to_git(tmp_path, link):
    clone = _hooked_clone(tmp_path)
    os.symlink(".git", clone / link)
    return clone


MERGED_ON_DISK = pytest.mark.parametrize(
    "link, spelled",
    [
        pytest.param("alias", "alia\u017f", id="long-s"),
        pytest.param("stra\u00dfe", "strasse", id="sharp-s"),
    ],
)


@NEEDS_SYMLINKS
@MERGED_ON_DISK
def test_overlay_oracle_refuses_an_oracle_path_through_a_merged_spelling(tmp_path, link, spelled):
    relpath = spelled + "/hooks/post-commit"
    clone = _clone_with_a_link_to_git(tmp_path, link)
    evidence, marker = _marker_evidence(tmp_path, relpath)

    refusal = None
    try:
        trees.overlay_oracle(evidence, clone, [relpath])
    except trees.TreeError as error:
        refusal = error
    trees.commit_all(clone, "overlay the oracle")

    # One comparison, so a failure reports all three outcomes, raised or not.
    outcome = {
        "refused": str(refusal).startswith(relpath + " ")
        and "lands in a git directory" in str(refusal),
        "hook planted": (clone / ".git" / "hooks" / "post-commit").exists(),
        "hook ran": marker.exists(),
    }
    assert outcome == {"refused": True, "hook planted": False, "hook ran": False}, refusal


@NEEDS_SYMLINKS
@MERGED_ON_DISK
def test_contained_refuses_a_path_through_a_merged_spelling(tmp_path, link, spelled):
    relpath = spelled + "/hooks/post-commit"
    clone = _clone_with_a_link_to_git(tmp_path, link)

    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees.contained(clone, relpath)
    assert str(refused.value).startswith(relpath + " ")


BELOW = pytest.mark.parametrize("parent", ["", "pkg/"], ids=["at-the-root", "below-a-directory"])


def _members(parent, first, second):
    # Unrelated members around the pair: it is neither first nor last.
    names = ["README.md", parent + first, "other.txt", parent + second, "zz.txt"]
    return [tarfile.TarInfo(name) for name in names]


@BELOW
@pytest.mark.parametrize("first, second", ONE_NAME)
def test_archive_vetting_refuses_two_members_under_one_merged_name(parent, first, second):
    with pytest.raises(trees.TreeError, match="differs from another member only in case$"):
        trees._refuse_duplicate_or_crossing_members(_members(parent, first, second))


@BELOW
@pytest.mark.parametrize("first, second", TWO_NAMES)
def test_archive_vetting_accepts_two_members_that_full_folding_holds_apart(
    parent, first, second
):
    # A control.
    assert trees._refuse_duplicate_or_crossing_members(_members(parent, first, second)) is None


def test_archive_vetting_accepts_an_archive_with_no_members():
    # A control.
    assert trees._refuse_duplicate_or_crossing_members([]) is None


# The climbing member is a link, never a file: extracted as written, a file
# under the merged spelling makes a directory that collides with the link on a
# disk that merges the two names, and that accident refuses the archive.
@SEAMS
@pytest.mark.parametrize(
    "members",
    [
        pytest.param(
            [("alias", ("sym", ".")), ("alia\u017f/../escape", ("sym", "x"))],
            id="long-s-in-a-member-name",
        ),
        pytest.param(
            [("pkg", DIRECTORY), ("stra\u00dfe", ("sym", ".")),
             ("out", ("sym", "strasse/../outside"))],
            id="sharp-s-in-a-link-target",
        ),
    ],
)
def test_build_template_refuses_a_climb_through_a_link_under_a_merged_spelling(
    tmp_path, built_repo, monkeypatch, filter_support, members
):
    _assert_refused_on_seam(
        tmp_path, built_repo, monkeypatch, filter_support, _crafted_tar(members)
    )
