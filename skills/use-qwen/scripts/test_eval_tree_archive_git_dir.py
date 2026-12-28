"""Archive members that would write into the sealed template's own `.git`.

`git archive` never emits such a path, since git refuses to track one, so a
member under any `.git` component is crafted. Extracted before `git init`
reinitializes the directory, it would survive into the sealed template: an
executable `.git/hooks/post-checkout` then runs on the next checkout in any
clone, and a planted `.git/config` steers every later git call. A symlink whose
target lands in a git directory is refused too: sealed, `alias -> .git` hands
every clone a second way to write there. The harness's own writes into a clone
meet the same refusal: a path that a task names may not land in a git directory
either, by its name or through links on disk.

Split from test_eval_tree_archive_safety.py, which stands near the size this
project caps a test file at; the seams and refusal helper are that module's.
"""
import io
import os
import shlex
import tarfile

import pytest

from eval_harness import trees

# `bare_ci` and `built_repo` are fixtures: pytest resolves them from this
# module's own namespace, so they have to be imported even though nothing here
# calls them. `built_repo` itself depends on `bare_ci` by name.
from test_eval_tree_links import (
    DIRECTORY,
    NEEDS_SYMLINKS,
    PAYLOAD,
    _crafted_tar,
    bare_ci,
    built_repo,
)
from test_eval_tree_archive_safety import (
    SEAMS,
    _appended,
    _assert_refused_on_seam,
    _file,
    _seal_control,
)

HOOK = b"#!/bin/sh\necho pwned > \"$HOME/pwned\"\n"

GIT_DIRECTORY_MEMBERS = [
    pytest.param([], [_file(".git/hooks/post-checkout", HOOK, 0o755)], id="hook"),
    pytest.param([], [_file(".git/config", b"[core]\n\tfsmonitor = touch pwned\n")], id="config"),
    pytest.param([(".git", DIRECTORY)], [], id="directory"),
    pytest.param([], [_file(".GIT/hooks/post-checkout", HOOK, 0o755)], id="case-alias"),
    pytest.param([("pkg", DIRECTORY), ("pkg/.git/config", PAYLOAD)], [], id="nested"),
    pytest.param([(".git", ("sym", "pkg")), ("pkg", DIRECTORY)], [], id="symlink"),
    # Spellings NTFS resolves to `.git`: a trailing dot, and the 8.3 short name.
    pytest.param([(".git.", DIRECTORY), (".git./config", PAYLOAD)], [], id="ntfs-trailing-dot"),
    pytest.param([("GIT~1", DIRECTORY), ("GIT~1/config", PAYLOAD)], [], id="ntfs-short-name"),
]


@SEAMS
@pytest.mark.parametrize("members, extra", GIT_DIRECTORY_MEMBERS)
def test_build_template_refuses_a_member_inside_a_git_directory(
    tmp_path, built_repo, monkeypatch, filter_support, members, extra
):
    _assert_refused_on_seam(
        tmp_path, built_repo, monkeypatch, filter_support, _appended(members, extra)
    )


@pytest.mark.parametrize(
    "name",
    [".git", ".git/config", ".GIT/hooks/post-checkout", "pkg/.git/config",
     ".git./config", ".git /config", "GIT~1/config", "git~1/config",
     ".git../config", ".git. ./config", "git~1./config"],
)
def test_archive_vetting_refuses_a_member_under_any_spelling_of_git(name):
    # On the vetting step itself: git's own path checks refuse some of these
    # later, at `git add`, but only after the archive has written into staging.
    with pytest.raises(trees.TreeError, match="git directory"):
        trees._refuse_duplicate_or_crossing_members([tarfile.TarInfo(name)])


LINKS_INTO_GIT = [
    pytest.param([("alias", ("sym", ".git"))], id="direct"),
    pytest.param([("alias", ("sym", ".GIT/hooks"))], id="case-alias-below"),
    pytest.param([("alias", ("sym", "git~1"))], id="ntfs-short-name"),
    pytest.param([("alias", ("sym", ".git."))], id="ntfs-trailing-dot"),
    pytest.param([("pkg", DIRECTORY), ("pkg/alias", ("sym", "../.git"))], id="relative-climb"),
    pytest.param([("outer", ("sym", "inner")), ("inner", ("sym", ".git"))], id="chain"),
    pytest.param([("alias", ("sym", ".git "))], id="ntfs-trailing-space"),
    pytest.param([("pkg", DIRECTORY), ("alias", ("sym", "pkg/.git"))], id="nested"),
    # `.git` neither first nor last: every component counts.
    pytest.param([("pkg", DIRECTORY), ("alias", ("sym", "pkg/.git/hooks"))], id="mid-path"),
    # Trailing dots and spaces belong to a component, not to the whole target.
    pytest.param([("alias", ("sym", ".git./hooks"))], id="ntfs-trailing-dot-below"),
    pytest.param([("alias", ("sym", ".git /hooks"))], id="ntfs-trailing-space-below"),
    pytest.param([("alias", ("sym", ".git.."))], id="ntfs-repeated-dots"),
    pytest.param([("alias", ("sym", ".git. ."))], id="ntfs-mixed-dots-and-space"),
    pytest.param([("alias", ("sym", "git~1."))], id="ntfs-short-name-trailing-dot"),
    pytest.param([("alias", ("sym", "GIT~1"))], id="ntfs-short-name-uppercase"),
    # Legal members before the offending link: every link counts, not the first.
    pytest.param(
        [("docs", DIRECTORY), ("shortcut", ("sym", "docs")), ("alias", ("sym", ".git"))],
        id="legal-link-precedes",
    ),
    # Legal members after the offending link: every link counts, not the last.
    pytest.param(
        [("alias", ("sym", ".git")), ("docs", DIRECTORY), ("docs/readme", PAYLOAD),
         ("shortcut", ("sym", "docs"))],
        id="legal-members-follow",
    ),
]


@pytest.mark.parametrize("members", LINKS_INTO_GIT)
def test_archive_vetting_refuses_a_link_that_lands_in_a_git_directory(members):
    with tarfile.open(fileobj=io.BytesIO(_crafted_tar(members))) as archive:
        read_back = archive.getmembers()

    with pytest.raises(trees.TreeError, match="points into a git directory") as refused:
        trees._refuse_duplicate_or_crossing_members(read_back)

    # Either link of the chain may be the one named: both end in `.git`. A link
    # to a directory the archive itself holds is legal, so naming it is wrong.
    directories = [name for name, content in members if content == DIRECTORY]
    offending = [
        name for name, (kind, target) in members
        if kind == "sym" and target not in directories
    ]
    assert any(str(refused.value).startswith(name + " ") for name in offending)
    assert "shortcut" not in str(refused.value)


@SEAMS
@pytest.mark.parametrize("members", LINKS_INTO_GIT)
def test_build_template_refuses_a_link_that_lands_in_a_git_directory(
    tmp_path, built_repo, monkeypatch, filter_support, members
):
    _assert_refused_on_seam(
        tmp_path, built_repo, monkeypatch, filter_support, _crafted_tar(members)
    )


@NEEDS_SYMLINKS
@SEAMS
def test_build_template_seals_a_link_to_a_name_that_only_resembles_git(
    tmp_path, built_repo, monkeypatch, filter_support
):
    # A control: it passes before and after links into `.git` are refused, and
    # fails if that refusal matches on a prefix or a suffix instead of the whole
    # name, or refuses a link only because its target is not in the archive.
    workflow = b"on: push\n"
    ignored = b"*.log\n"
    config = b"[core]\n\tbare = true\n"
    short = b"not a short name\n"
    members = [
        (".github", DIRECTORY),
        (".github/ci.yml", ("file", workflow)),
        (".gitignore", ("file", ignored)),
        ("repo.git", DIRECTORY),
        ("repo.git/config", ("file", config)),
        ("legit~1", ("file", short)),
        ("ci", ("sym", ".github")),
        ("ignore", ("sym", ".gitignore")),
        ("mirror", ("sym", "repo.git")),
        ("tilde", ("sym", "legit~1")),
        ("dangling", ("sym", "not-there")),
    ]

    dest = _seal_control(
        tmp_path, built_repo, monkeypatch, filter_support, _crafted_tar(members)
    )

    sealed = trees._git(dest, "ls-tree", "-r", "--name-only", "HEAD").splitlines()
    assert sorted(sealed) == [
        ".github/ci.yml", ".gitignore", "ci", "dangling", "ignore", "legit~1",
        "mirror", "repo.git/config", "tilde",
    ]
    assert os.readlink(dest / "ci") == ".github"
    assert os.readlink(dest / "ignore") == ".gitignore"
    assert os.readlink(dest / "mirror") == "repo.git"
    assert os.readlink(dest / "tilde") == "legit~1"
    assert os.readlink(dest / "dangling") == "not-there"
    assert (dest / "ci" / "ci.yml").read_bytes() == workflow
    assert (dest / "ignore").read_bytes() == ignored
    assert (dest / "mirror" / "config").read_bytes() == config
    assert (dest / "tilde").read_bytes() == short


@pytest.mark.parametrize(
    "relpath",
    [".git/hooks/post-commit", ".GIT/config", "git~1/config", ".git./config",
     ".git /config", "GIT~1/config", "pkg/.git/hooks/post-commit", ".git"],
)
def test_contained_refuses_a_path_that_names_the_git_directory(tmp_path, relpath):
    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees.contained(tmp_path, relpath)
    assert str(refused.value).startswith(relpath + " ")

    with pytest.raises(trees.TreeError) as unhashed:
        trees.hash_paths(tmp_path, [relpath])
    assert str(unhashed.value) == str(refused.value)


@NEEDS_SYMLINKS
@pytest.mark.parametrize(
    "relpath",
    ["alias/hooks/post-commit", "ALIAS/hooks/post-commit", "here/.git/hooks/post-commit"],
)
def test_contained_refuses_a_path_through_a_link_that_lands_in_the_git_directory(
    tmp_path, relpath
):
    (tmp_path / ".git" / "hooks").mkdir(parents=True)
    os.symlink(".git", tmp_path / "alias")
    os.symlink(".", tmp_path / "here")

    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees.contained(tmp_path, relpath)
    assert str(refused.value).startswith(relpath + " ")

    with pytest.raises(trees.TreeError) as unhashed:
        trees.hash_paths(tmp_path, [relpath])
    assert str(unhashed.value) == str(refused.value)


# With a ready link map, so that every host runs these, symlinks or not.
@pytest.mark.parametrize(
    "links, relpath",
    [
        pytest.param({"alias": ".GIT"}, "alias/hooks/post-commit", id="case-alias"),
        pytest.param({"alias": "git~1"}, "alias/hooks/post-commit", id="ntfs-short-name"),
        pytest.param({"alias": ".git."}, "alias/hooks/post-commit", id="ntfs-trailing-dot"),
        pytest.param({"alias": ".git "}, "alias/hooks/post-commit", id="ntfs-trailing-space"),
        # The link is the last component: a write to it follows it all the same.
        pytest.param({"cfg": ".git/config"}, "cfg", id="last-component-to-a-file"),
        pytest.param({"alias": ".git"}, "alias", id="last-component-to-the-directory"),
        pytest.param(
            {"outer": "alias", "alias": ".git"}, "outer/hooks/post-commit", id="chain"
        ),
        # `.git` is not the first component of the landing: a nested repository.
        pytest.param({"dep": "vendor/.git"}, "dep/config", id="nested"),
    ],
)
def test_place_refuses_a_path_whose_links_land_in_a_git_directory(tmp_path, links, relpath):
    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees._place(tmp_path, relpath, links)
    assert str(refused.value).startswith(relpath + " ")


def test_place_refuses_a_path_that_only_the_raw_walk_lands_in_the_git_directory(tmp_path):
    # Below `contained`, with a ready link map: a case-merging disk cannot hold
    # both links, so no such host could lay this tree for `contained` to read.
    links = {"A": ".git", "a": "pkg"}

    with pytest.raises(trees.TreeError, match="lands in a git directory") as refused:
        trees._place(tmp_path, "A/hooks/post-commit", links)
    assert str(refused.value).startswith("A/hooks/post-commit ")


@pytest.mark.parametrize(
    "relpath",
    [".github/workflows/ci.yml", ".gitignore", "pkg/.gitkeep", "repo.git/config", "legit~1"],
)
def test_contained_still_places_a_name_that_only_resembles_git(tmp_path, relpath):
    # A control: it passes before and after paths into `.git` are refused, and
    # fails if that refusal matches part of a name or a path not on disk yet.
    assert trees.contained(tmp_path, relpath) == tmp_path / relpath


@pytest.mark.parametrize(
    "base, links, relpath, landing",
    [
        # A link into `.git` spoils the paths through it, not the whole tree.
        pytest.param(".", {"alias": ".git"}, "README.md", "README.md",
                     id="beside-a-link-to-git", marks=NEEDS_SYMLINKS),
        pytest.param(".", {"ci": ".github"}, "ci/ci.yml", ".github/ci.yml",
                     id="through-a-link-to-a-lookalike", marks=NEEDS_SYMLINKS),
        # Only the path inside the tree is judged, not where the tree stands.
        pytest.param(".git/clone", {}, "calc.py", "calc.py", id="root-below-a-git-directory"),
    ],
)
def test_contained_still_places_a_path_that_lands_outside_every_git_directory(
    tmp_path, base, links, relpath, landing
):
    # A control as well: it passes before and after paths into `.git` are refused.
    root = tmp_path / base
    root.mkdir(parents=True, exist_ok=True)
    for name, target in links.items():
        os.symlink(target, root / name)

    assert trees.contained(root, relpath) == root / landing


def _hooked_clone(tmp_path):
    clone = tmp_path / "clone"
    clone.mkdir()
    trees._git(clone, *trees.IDENTITY, "init")
    # A global `core.hooksPath` on the host would hide a planted hook.
    trees._git(clone, "config", "core.hooksPath", str(clone / ".git" / "hooks"))
    return clone


def _marker_evidence(tmp_path, *relpaths):
    """An evidence tree of executable scripts; each writes the marker when run."""
    marker = tmp_path / "hook-ran"
    evidence = tmp_path / "evidence"
    for relpath in relpaths:
        script = evidence / "oracle" / relpath
        script.parent.mkdir(parents=True, exist_ok=True)
        script.write_text(f"#!/bin/sh\n: > {shlex.quote(str(marker))}\n", encoding="utf-8")
        script.chmod(0o755)
    return evidence, marker


@NEEDS_SYMLINKS
def test_overlay_oracle_refuses_an_oracle_path_through_a_link_to_git(tmp_path):
    relpath = "alias/hooks/post-commit"
    clone = _hooked_clone(tmp_path)
    os.symlink(".git", clone / "alias")
    evidence, marker = _marker_evidence(tmp_path, relpath)

    refusal = None
    try:
        trees.overlay_oracle(evidence, clone, [relpath])
    except trees.TreeError as error:
        refusal = error
    trees.commit_all(clone, "overlay the oracle")

    # One comparison, so a failure reports all three outcomes, raised or not.
    outcome = {
        "refused": "lands in a git directory" in str(refusal),
        "hook planted": (clone / ".git" / "hooks" / "post-commit").exists(),
        "hook ran": marker.exists(),
    }
    assert outcome == {"refused": True, "hook planted": False, "hook ran": False}, refusal


# -- an oracle path that is a directory in the clone --------------------------

# A copy onto a directory goes into it under the file's own name, and follows
# whatever link waits there.


def _refusal_of(evidence, clone, oracle):
    try:
        trees.overlay_oracle(evidence, clone, oracle)
    except trees.TreeError as error:
        return error
    return None


def _names_a_directory(refusal, relpath):
    return str(refusal).startswith(relpath + " ") and "is a directory" in str(refusal)


def _held(directory):
    return {path.name: path.read_bytes() for path in directory.iterdir()}


def _assert_no_hook(refusal, relpath, clone, marker):
    trees.commit_all(clone, "overlay the oracle")
    # One comparison, so a failure reports all three outcomes, raised or not.
    outcome = {
        "refused": _names_a_directory(refusal, relpath),
        "hook planted": (clone / ".git" / "hooks" / "post-commit").exists(),
        "hook ran": marker.exists(),
    }
    assert outcome == {"refused": True, "hook planted": False, "hook ran": False}, refusal


@NEEDS_SYMLINKS
@pytest.mark.parametrize(
    "relpath, target",
    [
        pytest.param("x", "../.git/hooks/post-commit", id="at-the-root"),
        pytest.param("pkg/calc.py", "../../.git/hooks/post-commit", id="nested"),
    ],
)
def test_overlay_oracle_refuses_a_directory_that_holds_a_link_to_a_hook(tmp_path, relpath, target):
    clone = _hooked_clone(tmp_path)
    directory = clone / relpath
    directory.mkdir(parents=True)
    os.symlink(target, directory / directory.name)
    evidence, marker = _marker_evidence(tmp_path, relpath)

    refusal = _refusal_of(evidence, clone, [relpath])

    _assert_no_hook(refusal, relpath, clone, marker)


@NEEDS_SYMLINKS
def test_overlay_oracle_refuses_a_directory_that_holds_a_link_out_of_the_tree(tmp_path):
    clone = _hooked_clone(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"keep me\n")
    (clone / "x").mkdir()
    os.symlink("../../outside.txt", clone / "x" / "x")
    evidence, _ = _marker_evidence(tmp_path, "x")

    refusal = _refusal_of(evidence, clone, ["x"])

    outcome = {"refused": _names_a_directory(refusal, "x"), "outside": outside.read_bytes()}
    assert outcome == {"refused": True, "outside": b"keep me\n"}, refusal


@pytest.mark.parametrize(
    "content",
    [
        pytest.param({}, id="empty"),
        pytest.param({"other.txt": b"other\n"}, id="another-file"),
        pytest.param({"x": b"same name\n"}, id="file-of-the-same-name"),
    ],
)
def test_overlay_oracle_refuses_a_directory_and_writes_nothing_into_it(tmp_path, content):
    clone = _hooked_clone(tmp_path)
    (clone / "x").mkdir()
    for name, data in content.items():
        (clone / "x" / name).write_bytes(data)
    evidence, _ = _marker_evidence(tmp_path, "x")

    refusal = _refusal_of(evidence, clone, ["x"])

    outcome = {"refused": _names_a_directory(refusal, "x"), "held": _held(clone / "x")}
    assert outcome == {"refused": True, "held": content}, refusal


@NEEDS_SYMLINKS
def test_overlay_oracle_refuses_a_link_to_a_directory_inside_the_clone(tmp_path):
    clone = _hooked_clone(tmp_path)
    (clone / "pkg").mkdir()
    (clone / "pkg" / "calc.py").write_bytes(b"VALUE = 1\n")
    os.symlink("pkg", clone / "x")
    evidence, _ = _marker_evidence(tmp_path, "x")

    refusal = _refusal_of(evidence, clone, ["x"])

    outcome = {"refused": _names_a_directory(refusal, "x"), "held": _held(clone / "pkg")}
    assert outcome == {"refused": True, "held": {"calc.py": b"VALUE = 1\n"}}, refusal


@NEEDS_SYMLINKS
def test_overlay_oracle_refuses_the_directory_a_candidate_patch_leaves(tmp_path):
    clone = _hooked_clone(tmp_path)
    (clone / "README.md").write_bytes(b"seed\n")
    trees.commit_all(clone, "seal")
    scratch = tmp_path / "scratch"
    trees._git(tmp_path, "clone", str(clone), str(scratch))
    (scratch / "x").mkdir()
    os.symlink("../.git/hooks/post-commit", scratch / "x" / "x")
    trees._git(scratch, "add", "-A")
    patch = tmp_path / "candidate.patch"
    trees._git(scratch, "diff", "--binary", "--cached", f"--output={patch}")
    evidence, marker = _marker_evidence(tmp_path, "x")

    applied = trees.apply_patch(clone, patch, exclude=("x",))

    assert applied.rc == 0
    # Windows reports the link target with backslashes.
    target = os.readlink(clone / "x" / "x").replace("\\", "/")
    assert target == "../.git/hooks/post-commit"
    refusal = _refusal_of(evidence, clone, ["x"])
    _assert_no_hook(refusal, "x", clone, marker)


@pytest.mark.parametrize(
    "oracle",
    [["ok.txt", "x"], ["x", "ok.txt"]],
    ids=["directory-last", "directory-first"],
)
def test_overlay_oracle_names_the_directory_among_several_oracle_paths(tmp_path, oracle):
    clone = _hooked_clone(tmp_path)
    (clone / "x").mkdir()
    evidence, _ = _marker_evidence(tmp_path, *oracle)

    refusal = _refusal_of(evidence, clone, oracle)

    outcome = {"refused": _names_a_directory(refusal, "x"), "held": _held(clone / "x")}
    assert outcome == {"refused": True, "held": {}}, refusal
    assert "ok.txt" not in str(refusal)


@pytest.mark.parametrize(
    "before, payload",
    [
        pytest.param(None, b"first oracle\n", id="absent"),
        pytest.param(b"candidate\n", b"second oracle\n", id="regular-file"),
    ],
)
def test_overlay_oracle_still_writes_beside_directories_with_similar_names(
    tmp_path, before, payload
):
    # A control: it passes before and after a directory is refused.
    clone = _hooked_clone(tmp_path)
    for name in ("x.d", "xx"):
        (clone / name).mkdir()
    if before is not None:
        (clone / "x").write_bytes(before)
    evidence = tmp_path / "evidence"
    (evidence / "oracle").mkdir(parents=True)
    (evidence / "oracle" / "x").write_bytes(payload)

    trees.overlay_oracle(evidence, clone, ["x"])

    assert (clone / "x").read_bytes() == payload
    assert _held(clone / "x.d") == {}
    assert _held(clone / "xx") == {}


def test_overlay_oracle_with_no_oracle_paths_leaves_the_clone_alone(tmp_path):
    # A control.
    clone = _hooked_clone(tmp_path)
    (clone / "x").mkdir()

    trees.overlay_oracle(tmp_path / "evidence", clone, [])

    assert sorted(path.name for path in clone.iterdir()) == [".git", "x"]
    assert _held(clone / "x") == {}
