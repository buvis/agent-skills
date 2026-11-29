"""Row A9 of the archive security matrix: a template appears whole or not at all.

`build_template` refuses anything already sitting at `dest` - a file, a
directory (empty or not), or a symlink, dangling or not - before extraction
starts, and leaves it as it was. A failure during extraction or during the seal
commit leaves `dest` as it was before the call (absent, here), every
pre-existing sibling of `dest` untouched, and nothing new beside them. The tree
is staged beside `dest`, never in it, so a `dest` that appears mid-build is
refused too, and a later build inherits nothing from a failed one.

Split from test_eval_tree_archive_safety.py for size; the seams, the sentinel
snapshot and the archive builders are that module's, so there is one spelling
of each.
"""
import errno
import io
import os
import stat
import subprocess
import tarfile
from pathlib import Path

import pytest

from eval_harness import evidence, trees

# `bare_ci` and `built_repo` are fixtures: pytest resolves them from this
# module's own namespace, so they have to be imported even though nothing here
# calls them. `built_repo` itself depends on `bare_ci` by name.
from test_eval_tree_links import (
    DIRECTORY,
    NEEDS_SYMLINKS,
    PAYLOAD,
    _crafted_tar,
    _outside_sentinel,
    _serve_archive,
    _task_start_commit,
    bare_ci,
    built_repo,
)
from test_eval_tree_archive_safety import (
    OTHER, SEAMS, _appended, _file, _seal_control, _sealed_modes, _select_seam, _snapshot,
)
from test_eval_tree_archive_safety_modes import (
    TOOL, _directory, _expected_index, _git_run, _ignore_filesystem_mode, _index_modes,
    _members, _staged_with_inverted_modes,
)

MEMBERS = [("pkg", DIRECTORY), ("pkg/a.txt", PAYLOAD), ("b.txt", OTHER)]
# Longer than any one path component a host filesystem takes, so the OS itself
# refuses the write: extraction fails partway, after the members before it.
TOO_LONG = "x" * 300


def _state(path: Path):
    """What sits at `path`, without following it: a symlink is its own text."""
    if path.is_symlink():
        return ("symlink", os.readlink(path))
    if path.is_dir():
        return ("dir", _snapshot(path))
    if path.exists():
        return ("file", path.read_bytes(), stat.S_IMODE(path.lstat().st_mode))
    return ("absent",)


def _lay_siblings(parent: Path) -> list:
    """Neighbours of `parent / "template"`, two of them sharing its name's prefix."""
    outside = _outside_sentinel(parent)
    previous = parent / "template.prev"
    previous.write_bytes(b"previous template\n")
    older = parent / "template-old"
    (older / "pkg").mkdir(parents=True)
    (older / "pkg" / "a.txt").write_bytes(b"older tree\n")
    return [outside, previous, older]


def _states(paths: list) -> dict:
    return {path.name: _state(path) for path in paths}


def _names(parent: Path) -> set:
    """Every entry in `parent`: a staging directory left behind shows here."""
    return {path.name for path in parent.iterdir()}


def _lay_file(dest: Path) -> None:
    dest.write_bytes(b"not a template\n")


def _lay_empty_directory(dest: Path) -> None:
    dest.mkdir()


def _lay_full_directory(dest: Path) -> None:
    # `pkg/a.txt` is an archive member too: a merge would overwrite it.
    (dest / "pkg").mkdir(parents=True)
    (dest / "pkg" / "a.txt").write_bytes(b"stale\n")
    (dest / "keep.txt").write_bytes(b"keep\n")


def _lay_dangling_symlink(dest: Path) -> None:
    os.symlink("missing-target", dest)


def _lay_symlink_to_a_directory(dest: Path) -> None:
    linked = dest.parent / "linked"
    linked.mkdir()
    (linked / "held.txt").write_bytes(b"held\n")
    os.symlink("linked", dest)


def _watch_extraction(monkeypatch, dest: Path, on_first=None) -> list:
    """Every extraction asked of tarfile, on whichever seam is in place.

    Each one notes whether anything sat at `dest` at that moment, and which
    directories had appeared beside `dest` since the watch began: a staging
    directory on the same filesystem as `dest` is one of those. `on_first`
    runs at the first extraction, before it does any work.
    """
    present = _names(dest.parent)
    seen = []
    for name in ("extractall", "extract", "extractfile"):
        real = getattr(tarfile.TarFile, name)

        def spy(self, *args, _real=real, **kwargs):
            new = [p for p in dest.parent.iterdir() if p.name not in present and p != dest]
            seen.append(
                {
                    "dest_existed": os.path.lexists(dest),
                    "staged_beside": sorted(p.name for p in new if p.is_dir()),
                }
            )
            if on_first is not None and len(seen) == 1:
                on_first()
            return _real(self, *args, **kwargs)

        monkeypatch.setattr(tarfile.TarFile, name, spy)
    return seen


def _run_out_of_space_at(monkeypatch, member_name: str) -> list:
    """Fail the write of `member_name` with ENOSPC, on either seam.

    `makefile` is where `extractall` writes a file's bytes, `extractfile` is
    where a member-by-member extraction reads them; every other member is
    extracted for real. Returns each time the failure fired.
    """
    reached = []
    for method in ("makefile", "extractfile"):
        real = getattr(tarfile.TarFile, method)

        def failing(self, member, *args, _real=real, **kwargs):
            if getattr(member, "name", member) == member_name:
                reached.append(member_name)
                raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC), member_name)
            return _real(self, member, *args, **kwargs)

        monkeypatch.setattr(tarfile.TarFile, method, failing)
    return reached


@SEAMS
@pytest.mark.parametrize(
    "lay",
    [
        pytest.param(_lay_file, id="file"),
        pytest.param(_lay_empty_directory, id="empty-directory"),
        pytest.param(_lay_full_directory, id="non-empty-directory"),
        pytest.param(_lay_dangling_symlink, id="dangling-symlink", marks=NEEDS_SYMLINKS),
        pytest.param(_lay_symlink_to_a_directory, id="symlink-to-a-directory", marks=NEEDS_SYMLINKS),
    ],
)
def test_control_build_template_refuses_existing_dest_and_leaves_it_untouched(
    tmp_path, built_repo, monkeypatch, filter_support, lay
):
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    lay(dest)
    neighbours = _lay_siblings(tmp_path) + [dest] + sorted(tmp_path.glob("linked"))
    before = _states(neighbours)
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    asked = _watch_extraction(monkeypatch, dest)

    with pytest.raises(trees.TreeError):
        trees.build_template(repo, first, dest)

    assert asked == [], "extraction started before the existing dest was refused"
    assert _states(neighbours) == before


@SEAMS
@pytest.mark.parametrize(
    "lay",
    [
        pytest.param(_lay_file, id="file"),
        pytest.param(_lay_full_directory, id="non-empty-directory"),
    ],
)
def test_build_template_refuses_a_dest_that_appears_while_it_extracts(
    tmp_path, built_repo, monkeypatch, filter_support, lay
):
    # Something else creates dest after the up-front check: the build must not
    # publish over it, nest itself inside it, or merge into it.
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    raced = []

    def race():
        if not os.path.lexists(dest):
            lay(dest)
            raced.append(_state(dest))

    watched = _watch_extraction(monkeypatch, dest, on_first=race)

    with pytest.raises(trees.TreeError):
        trees.build_template(repo, first, dest)

    assert raced, "dest already existed when extraction started"
    assert watched[0]["staged_beside"], "the tree was not staged beside dest"
    assert _state(dest) == raced[0], "the build reached a dest that appeared mid-build"
    assert _states(siblings) == before
    assert _names(tmp_path) == present | {dest.name}, "staging was left behind"


def _no_space_at_the_third_member(monkeypatch) -> tuple:
    # No name gives this one away ahead of time: only a real write fails.
    return MEMBERS, _run_out_of_space_at(monkeypatch, MEMBERS[2][0])


@SEAMS
def test_build_template_injected_extraction_failure_leaves_no_dest_and_siblings_untouched(
    tmp_path, built_repo, monkeypatch, filter_support
):
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    # The members ahead of the failing one are real work already done.
    members, reached = _no_space_at_the_third_member(monkeypatch)
    _serve_archive(monkeypatch, _crafted_tar(members))
    watched = _watch_extraction(monkeypatch, dest)

    with pytest.raises(trees.TreeError):
        trees.build_template(repo, first, dest)

    assert reached == [MEMBERS[2][0]], "the injected write failure was never reached"
    assert watched, "extraction never started"
    for seen in watched:
        assert not seen["dest_existed"], "extraction ran with dest already in place"
        assert seen["staged_beside"], "the tree was not staged beside dest"
    assert _state(dest) == ("absent",), "a half-built template was left at dest"
    assert _states(siblings) == before
    assert _names(tmp_path) == present, "something was left beside dest"


@SEAMS
@pytest.mark.parametrize(
    "build_members, failing_member",
    [
        pytest.param(
            MEMBERS + [("pkg/" + TOO_LONG, PAYLOAD)], "pkg/" + TOO_LONG, id="file-name-too-long"
        ),
        pytest.param(MEMBERS + [(TOO_LONG, DIRECTORY)], TOO_LONG, id="directory-name-too-long"),
    ],
)
def test_build_template_refuses_a_member_whose_name_the_filesystem_cannot_hold(
    tmp_path, built_repo, monkeypatch, filter_support, build_members, failing_member
):
    # Nothing is injected: the OS itself refuses a path component this long.
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    _serve_archive(monkeypatch, _crafted_tar(build_members))
    watched = _watch_extraction(monkeypatch, dest)

    with pytest.raises(trees.TreeError) as excinfo:
        trees.build_template(repo, first, dest)

    # The exact member reached, not merely that some failure occurred: a fix
    # that blamed the wrong member, or a build that failed for an unrelated
    # reason, must not pass this. Matched on the member's last component: the
    # data-filter seam reports the host path, which on Windows uses `\`.
    blamed = failing_member.rpartition("/")[2]
    assert blamed in str(excinfo.value), "the wrong member was blamed for the failure"
    assert watched, "extraction never started"
    for seen in watched:
        assert not seen["dest_existed"], "extraction ran with dest already in place"
        assert seen["staged_beside"], "the tree was not staged beside dest"
    assert _state(dest) == ("absent",), "a half-built template was left at dest"
    assert _states(siblings) == before
    assert _names(tmp_path) == present, "something was left beside dest"


def _subcommand(args: tuple):
    """The git subcommand in `args`, past any leading `-c key=value` pairs."""
    rest = list(args)
    while rest[:1] == ["-c"]:
        rest = rest[2:]
    return rest[0] if rest else None


def _fail_seal_step(monkeypatch, step: str, error: BaseException) -> list:
    """Make the seal's git `step` raise `error`; every other git call runs for real."""
    real = trees._git
    reached = []

    def fake(root, *args, **kwargs):
        if _subcommand(args) == step:
            reached.append(step)
            raise error
        return real(root, *args, **kwargs)

    monkeypatch.setattr(trees, "_git", fake)
    return reached


@SEAMS
@pytest.mark.parametrize("mode", [0o000, 0o200, 0o500])
@pytest.mark.parametrize("step", ["init", "add", "commit", "rev-parse"])
@pytest.mark.parametrize(
    "make_error",
    [
        pytest.param(
            lambda: subprocess.CalledProcessError(128, ["git"], stderr="injected failure"),
            id="git-fails",
        ),
        pytest.param(lambda: subprocess.TimeoutExpired(["git"], 120), id="git-times-out"),
        pytest.param(lambda: OSError(errno.EIO, "injected I/O error"), id="os-error"),
    ],
)
def test_build_template_injected_seal_failure_leaves_no_dest_and_siblings_untouched(
    tmp_path, built_repo, monkeypatch, step, make_error, filter_support, mode
):
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    bundle = _appended(
        [], [(_directory("restricted", mode), None), _file("restricted/child.txt", b"nested\n")]
    )
    _serve_archive(monkeypatch, bundle)
    error = make_error()
    reached = _fail_seal_step(monkeypatch, step, error)

    with pytest.raises(trees.TreeError) as caught:
        trees.build_template(repo, first, dest)

    assert caught.value.__cause__ is error
    assert reached == [step], "the seal never reached the step the failure was injected at"
    assert _state(dest) == ("absent",), "a half-sealed template was left at dest"
    assert _states(siblings) == before
    assert _names(tmp_path) == present, "something was left beside dest"


def _fail_commit_with_a_readonly_file(monkeypatch, error: BaseException) -> list:
    """Mark staging's `pkg/a.txt` read-only, then fail the seal's commit with `error`."""
    reached = _fail_seal_step(monkeypatch, "commit", error)
    failing_git = trees._git

    def mark_readonly_then_fail(root, *args, **kwargs):
        if _subcommand(args) == "commit":
            os.chmod(Path(root) / "pkg" / "a.txt", stat.S_IREAD)
        return failing_git(root, *args, **kwargs)

    monkeypatch.setattr(trees, "_git", mark_readonly_then_fail)
    return reached


def _refuse_readonly_deletion(monkeypatch, never_lifts: bool = False) -> list:
    """Refuse to delete a read-only file, the way Windows does, on every host.

    Both `os.unlink` and `os.remove` refuse (`Path.unlink` goes through
    `os.unlink`). With `never_lifts`, a name once refused stays refused even
    after its read-only bit is cleared. Returns each refused name.
    """
    refused = []
    real_unlink = os.unlink

    def unlink(path, *args, dir_fd=None, **kwargs):
        name = os.path.basename(os.fsdecode(path))
        readonly = not os.lstat(path, dir_fd=dir_fd).st_mode & stat.S_IWUSR
        if readonly or (never_lifts and name in refused):
            refused.append(name)
            raise PermissionError(errno.EACCES, "read-only file refused deletion", path)
        return real_unlink(path, *args, dir_fd=dir_fd, **kwargs)

    monkeypatch.setattr(os, "unlink", unlink)
    monkeypatch.setattr(os, "remove", unlink)
    return refused


def _make_deletable(root: Path) -> None:
    """Give back every staging entry a failed cleanup left unreadable or read-only."""
    for staging in root.glob("template.staging-*"):
        os.chmod(staging, stat.S_IRWXU)
        for parent, directories, files in os.walk(staging):
            for name in directories:
                os.chmod(os.path.join(parent, name), stat.S_IRWXU)
            for name in files:
                os.chmod(os.path.join(parent, name), stat.S_IRUSR | stat.S_IWUSR)


def test_build_template_cleanup_leaves_no_readonly_staging_survives(tmp_path, built_repo, monkeypatch):
    # Windows refuses to delete a read-only file (Git's own objects are written
    # read-only); refusing it here the same way makes the check host-independent.
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    error = subprocess.CalledProcessError(128, ["git"], stderr="injected failure")
    reached = _fail_commit_with_a_readonly_file(monkeypatch, error)
    refused = _refuse_readonly_deletion(monkeypatch)

    # A seal's git failure reaches the caller as a TreeError raised from it.
    with pytest.raises(trees.TreeError) as excinfo:
        trees.build_template(repo, first, dest)

    assert excinfo.value.__cause__ is error, "the injected failure was replaced"
    assert not isinstance(excinfo.value.__context__, PermissionError), "a cleanup that succeeded was reported"
    assert reached == ["commit"], "the seal never reached the injected commit failure"
    assert refused, "no read-only file inside staging was ever refused deletion"
    assert _names(tmp_path) == present, "staging was left behind when read-only files refused deletion"
    assert _state(dest) == ("absent",), "a half-sealed template was left at dest"
    assert _states(siblings) == before


def test_build_template_cleanup_failure_that_never_lifts_readonly_staging_survives_surfaces(
    tmp_path, built_repo, monkeypatch, request
):
    # The refusal outlasts clearing the read-only bit: the cleanup cannot
    # succeed. The injected failure is still what the caller gets, and the
    # cleanup's own failure rides along as its `__context__` rather than vanish.
    request.addfinalizer(lambda: _make_deletable(tmp_path))
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    error = subprocess.CalledProcessError(128, ["git"], stderr="injected failure")
    reached = _fail_commit_with_a_readonly_file(monkeypatch, error)
    refused = _refuse_readonly_deletion(monkeypatch, never_lifts=True)

    # A seal's git failure reaches the caller as a TreeError raised from it.
    with pytest.raises(trees.TreeError) as excinfo:
        trees.build_template(repo, first, dest)

    assert excinfo.value.__cause__ is error, "the injected failure was replaced"
    assert reached == ["commit"], "the seal never reached the injected commit failure"
    # Git's own objects are read-only too, so the first refusal may be one of them.
    retried = {name for name in refused if refused.count(name) >= 2}
    assert retried, f"no refused read-only file was ever retried: {refused}"
    # Which path the cleanup error names is shutil's business: it rewrites it.
    cleanup = excinfo.value.__context__
    assert isinstance(cleanup, PermissionError), f"the cleanup's own failure vanished: {cleanup!r}"
    assert _state(dest) == ("absent",), "a half-sealed template was left at dest"
    assert _states(siblings) == before


def test_build_template_cleanup_failure_keeps_the_original_errors_own_cause(
    tmp_path, built_repo, monkeypatch, request
):
    # The injected failure was itself raised from an OSError: a cleanup that
    # never lifts attaches its failure as `__context__` and leaves that cause be.
    request.addfinalizer(lambda: _make_deletable(tmp_path))
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    cause = OSError(errno.EIO, "injected I/O error")
    error = trees.TreeError("injected seal failure")
    error.__cause__ = cause
    reached = _fail_commit_with_a_readonly_file(monkeypatch, error)
    _refuse_readonly_deletion(monkeypatch, never_lifts=True)

    with pytest.raises(trees.TreeError) as excinfo:
        trees.build_template(repo, first, dest)

    assert excinfo.value is error, "the injected failure was replaced"
    assert excinfo.value.__cause__ is cause, "the injected failure lost its own cause"
    cleanup = excinfo.value.__context__
    assert isinstance(cleanup, PermissionError), f"the cleanup's own failure vanished: {cleanup!r}"
    assert reached == ["commit"], "the seal never reached the injected commit failure"
    assert _state(dest) == ("absent",), "a half-sealed template was left at dest"
    assert _states(siblings) == before


# Written by a build that then runs out of space: none of it may reach the next.
DOOMED = [
    ("left", DIRECTORY),
    ("left/over.txt", PAYLOAD),
    ("leftover.txt", OTHER),
    ("doomed.txt", PAYLOAD),
]


def _fail_a_first_attempt(monkeypatch, repo: Path, first: str, dest: Path) -> None:
    """One build at `dest` that dies writing its last member, after the others."""
    reached = _run_out_of_space_at(monkeypatch, DOOMED[-1][0])
    _serve_archive(monkeypatch, _crafted_tar(DOOMED))

    with pytest.raises(trees.TreeError):
        trees.build_template(repo, first, dest)

    assert reached, "the first attempt never reached its injected failure"
    assert _state(dest) == ("absent",), "the failed first attempt left dest behind"


@SEAMS
@pytest.mark.parametrize(
    "members",
    [
        pytest.param(MEMBERS, id="nested"),
        pytest.param([("c.txt", OTHER), ("d.txt", PAYLOAD)], id="flat"),
    ],
)
@pytest.mark.parametrize("after_a_failure", [False, True], ids=["first-try", "after-a-failure"])
def test_build_template_still_seals_an_absent_dest_beside_siblings_sharing_its_prefix(
    tmp_path, built_repo, monkeypatch, filter_support, members, after_a_failure
):
    # The accept twin of the refusals above: an absent dest is built whole, and
    # neighbours whose names start like it are not mistaken for it. After a
    # failed build, the next one holds its own members and nothing else.
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    if after_a_failure:
        _fail_a_first_attempt(monkeypatch, repo, first, dest)
    _serve_archive(monkeypatch, _crafted_tar(members))

    sha = trees.build_template(repo, first, dest)

    assert _names(tmp_path) == present | {dest.name}, "staging was left beside dest"

    assert sha == trees.head_sha(dest)
    assert trees._git(dest, "status", "--porcelain") == ""
    files = sorted(name for name, (kind, _) in members if kind == "file")
    assert sorted(trees._git(dest, "ls-files").splitlines()) == files
    for name, (kind, data) in members:
        if kind == "file":
            assert (dest / name).read_bytes() == data, name
    assert _states(siblings) == before


# -- R3: an ancestor already gone does not stop the cleanup -----------------


def _fail_mkdir_of(monkeypatch, target: Path, error: OSError) -> list:
    """Fail `target.mkdir()` once its ancestors exist; every other mkdir runs for real."""
    real = Path.mkdir
    reached = []

    def mkdir(self, *args, parents=False, **kwargs):
        if self == target and not parents:
            reached.append(self)
            raise error
        return real(self, *args, parents=parents, **kwargs)

    monkeypatch.setattr(Path, "mkdir", mkdir)
    return reached


@pytest.mark.parametrize("missing", [("a", "b"), ("a", "b", "c")], ids=["two-levels", "three-levels"])
def test_build_template_that_cannot_make_dest_s_parent_removes_every_ancestor_it_made(
    tmp_path, built_repo, monkeypatch, missing
):
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    siblings = _lay_siblings(tmp_path)
    before = _states(siblings)
    present = _names(tmp_path)
    dest = tmp_path.joinpath(*missing, "template")
    _serve_archive(monkeypatch, _crafted_tar(MEMBERS))
    injected = OSError(errno.EACCES, "injected mkdir failure", str(dest.parent))
    reached = _fail_mkdir_of(monkeypatch, dest.parent, injected)

    with pytest.raises((OSError, trees.TreeError)) as excinfo:
        trees.build_template(repo, first, dest)

    assert reached == [dest.parent], "the deepest missing level was never made"
    assert "injected mkdir failure" in str(excinfo.value), "the injected failure was replaced"
    # The old cleanup tripped over the never-made level: ENOENT rode along here.
    assert not isinstance(excinfo.value.__context__, FileNotFoundError), excinfo.value.__context__
    assert _names(tmp_path) == present, "a directory the build made was left behind"
    assert _states(siblings) == before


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


def test_discard_build_surfaces_an_ancestor_removal_failure_other_than_gone_or_not_empty(
    tmp_path, monkeypatch
):
    made = tmp_path / "made"
    (made / "mid").mkdir(parents=True)
    real = Path.rmdir
    refused = OSError(errno.EACCES, "injected rmdir refusal")

    def rmdir(self):
        if self == made / "mid":
            raise refused
        return real(self)

    monkeypatch.setattr(Path, "rmdir", rmdir)

    with pytest.raises(OSError) as excinfo:
        trees._discard_build(made / "mid" / "gone" / "template.staging-0", made)

    assert excinfo.value is refused
    assert _names(tmp_path) == {"made"}


# -- R18: index modes keyed by the name git tracks --------------------------


def _omit_from_tracked_listing(monkeypatch, omitted: str) -> list:
    """Drop `omitted` from `ls-files -z` alone; every other git call runs for real.

    Returns the args of each `ls-files --others` listing asked for.
    """
    real = trees._git_bytes
    others = []

    def fake(root, *args, **kwargs):
        out = real(root, *args, **kwargs)
        if "ls-files" in args and "--others" in args:
            others.append(args)
        elif "ls-files" in args and "-z" in args:
            out = b"".join(name + b"\0" for name in out.split(b"\0") if name and name != omitted.encode())
        return out

    monkeypatch.setattr(trees, "_git_bytes", fake)
    return others


@pytest.mark.parametrize(
    "filemode, omitted, refused",
    [
        pytest.param("false", "bin/run", True, id="executable-untracked"),
        # Shares a prefix with the executable; a plain member needs no mode change.
        pytest.param("false", "bin/run.txt", False, id="plain-untracked"),
        # `git add -A` already recorded the exec bit: there is no mode to change.
        pytest.param("true", "bin/run", False, id="executable-untracked-filemode-true"),
    ],
)
def test_set_index_modes_refuses_an_executable_member_git_does_not_track_only_when_its_mode_must_change(
    tmp_path, monkeypatch, filemode, omitted, refused
):
    files = {"bin/run": 0o755, "bin/run.txt": 0o644}
    staging = tmp_path / "staging"
    _staged_with_inverted_modes(staging, files)
    _git_run(staging, "config", "core.filemode", filemode)
    others = _omit_from_tracked_listing(monkeypatch, omitted)
    members = _members(files, directories=["bin"])

    if refused:
        with pytest.raises(trees.TreeError) as excinfo:
            trees._set_index_modes(staging, members)
        assert str(excinfo.value) == "bin/run: no exact match among git's tracked names"
    else:
        trees._set_index_modes(staging, members)
    # The ignored listing runs only when an untracked member needs a mode.
    assert len(others) == (1 if refused else 0), others


@pytest.mark.parametrize(
    "extra, refused",
    [
        pytest.param("bin/run.log", False, id="ignored"),
        # Same stem, not matched by `*.log`: untracked and not ignored.
        pytest.param("bin/run.log.sh", True, id="untracked-not-ignored"),
    ],
)
def test_set_index_modes_leaves_an_ignored_executable_member_alone(tmp_path, extra, refused):
    files = {"bin/run": 0o755, "bin/run.txt": 0o644}
    staging = tmp_path / "staging"
    _staged_with_inverted_modes(staging, files)
    (staging / ".gitignore").write_bytes(b"*.log\n")
    (staging / extra).write_bytes(b"#!/bin/sh\n")
    members = _members({**files, extra: 0o755}, directories=["bin"])

    if refused:
        with pytest.raises(trees.TreeError) as excinfo:
            trees._set_index_modes(staging, members)
        assert str(excinfo.value) == "%s: no exact match among git's tracked names" % extra
    else:
        trees._set_index_modes(staging, members)
        # Never added, so never in the index: the tracked members still get their modes.
        assert _index_modes(staging) == _expected_index(files)


@SEAMS
def test_build_template_seals_the_exec_bit_of_members_named_with_dot_or_double_slash(
    tmp_path, built_repo, monkeypatch, filter_support
):
    # Git ignores the disk's mode, so each exec bit must reach the index under
    # the name git tracks, not the spelling the archive used.
    _ignore_filesystem_mode(monkeypatch)
    bundle = _appended([("bin", DIRECTORY), ("pkg", DIRECTORY)], [
        _file("./bin/run", TOOL, 0o755),
        _file("bin//run.txt", TOOL, 0o644),
        _file("pkg//build", TOOL, 0o700),
        _file("./pkg/notes", TOOL, 0o644),
    ])

    dest = _seal_control(tmp_path, built_repo, monkeypatch, filter_support, bundle)

    assert _sealed_modes(dest) == {
        "bin/run": "100755", "bin/run.txt": "100644", "pkg/build": "100755", "pkg/notes": "100644",
    }


# -- R20: a truncated archive is a TreeError --------------------------------

LONG = [("pkg", DIRECTORY), ("pkg/a.txt", ("file", bytes(range(256)) * 8)), ("b.txt", ("file", b"b" * 2048))]


def _cut_inside(bundle: bytes, name: str) -> bytes:
    """`bundle` cut 700 bytes into `name`'s data: mid-member, off any 512-byte header boundary."""
    with tarfile.open(fileobj=io.BytesIO(bundle)) as archive:
        start = archive.getmember(name).offset_data
    return bundle[: start + 700]


@SEAMS
@pytest.mark.parametrize("cut", ["pkg/a.txt", "b.txt", None], ids=["inside-first", "inside-last", "whole"])
def test_build_template_reports_an_archive_cut_short_inside_a_member_as_unreadable(
    tmp_path, built_repo, monkeypatch, filter_support, cut
):
    _select_seam(monkeypatch, filter_support)
    repo = Path(built_repo["repo"])
    first = _task_start_commit(repo)
    dest = tmp_path / "template"
    present = _names(tmp_path)
    whole = _crafted_tar(LONG)
    _serve_archive(monkeypatch, whole if cut is None else _cut_inside(whole, cut))

    if cut is None:
        trees.build_template(repo, first, dest)
        assert (dest / "b.txt").read_bytes() == LONG[2][1][1]
        assert _names(tmp_path) == present | {dest.name}
        return
    with pytest.raises(trees.TreeError) as excinfo:
        trees.build_template(repo, first, dest)

    assert str(excinfo.value).startswith("archive unreadable: "), str(excinfo.value)
    assert isinstance(excinfo.value.__cause__, tarfile.TarError), excinfo.value.__cause__
    assert list(tmp_path.glob("template.staging-*")) == [], "staging was left behind"
    assert _names(tmp_path) == present


# -- R21: one tree remover --------------------------------------------------


def test_evidence_removes_trees_with_the_trees_module_s_own_remover():
    assert evidence._remove_tree is trees._remove_tree
