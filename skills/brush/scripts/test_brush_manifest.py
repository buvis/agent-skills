"""trash_untracked.py: manifest rows and the restore recipe."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

import trash_untracked as tu
from brush_test_helpers import (
    FROZEN_DATE,
    OLD,
    _expected_trash,
    _old_file,
    _run_main,
)


def test_relocate_writes_manifest_row(repo: Path) -> None:
    (repo / "old_junk.log").write_text("j")
    date = "2026-07-13"
    trash_rel = tu.relocate(repo, "old_junk.log", date)
    tu.note_manifest(repo, date, "brush-junk", "old_junk.log", trash_rel)
    assert (repo / trash_rel).is_file()
    row = (repo / "docs/dev/tmp/.trash/manifest.tsv").read_text().strip().split("\t")
    assert row == [date, "brush-junk", "old_junk.log",
                   trash_rel.removeprefix("docs/dev/tmp/")]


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


def test_preview_json_states_applied_false_and_writes_no_manifest(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    p = _old_file(repo, "old_junk.log")

    out, _ = _run_main(repo, monkeypatch, capsys, "old_junk.log")

    assert out["applied"] is False
    assert [e["path"] for e in out["moved"]] == ["old_junk.log"]
    assert p.is_file()
    assert not (repo / "docs/dev/tmp/.trash/manifest.tsv").exists()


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


@pytest.mark.parametrize("rule", ["a\tb", "a\nb", "a\rb", "a\u2028b"])
def test_apply_refuses_a_rule_that_would_break_the_manifest_row(
        repo: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str], rule: str) -> None:
    junk = _old_file(repo, "junk.bin")

    with pytest.raises(SystemExit) as exc:
        _run_main(repo, monkeypatch, capsys, "--rule", rule, "--apply", "junk.bin")

    assert exc.value.code == 2
    assert junk.is_file()
