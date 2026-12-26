"""trash_untracked.py: destinations, moves, preview and apply output."""

from __future__ import annotations

import datetime
import json
import os
import subprocess
import time
from pathlib import Path

import pytest

import trash_untracked as tu
from brush_test_helpers import (
    FROZEN_DATE,
    OLD,
    _collect,
    _expected_trash,
    _fake_gh_run,
    _git,
    _old_file,
    _run_main,
)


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


DRY_RUN_MARKER = "DRY-RUN (use --apply)"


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


def test_trash_dest_appends_a_dup_suffix_when_a_dangling_link_holds_the_dest(
        tmp_path: Path) -> None:
    taken = tmp_path / "docs/dev/tmp/.trash/2026-07-13/old_junk.log"
    taken.parent.mkdir(parents=True)
    taken.symlink_to("missing-target")

    dest = tu.trash_dest(tmp_path, "old_junk.log", "2026-07-13")

    assert dest.name.startswith("old_junk.log.dup")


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


def test_apply_prints_no_dry_run_marker(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    _old_file(repo, "old_junk.log")

    _, err = _run_main(repo, monkeypatch, capsys, "--apply", "old_junk.log")

    assert DRY_RUN_MARKER not in err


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


def test_apply_moves_nothing_when_git_cannot_list_tracked_files(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    junk = _old_file(repo, "junk.bin")
    (repo / ".git/index").write_bytes(b"not an index")

    with pytest.raises(SystemExit, match="git ls-files failed"):
        _run_main(repo, monkeypatch, capsys, "--apply", "junk.bin")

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
