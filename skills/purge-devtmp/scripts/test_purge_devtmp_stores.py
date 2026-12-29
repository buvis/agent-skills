"""purge_devtmp.py: which stores it finds, follows and refuses."""

import os
import time
from pathlib import Path

import pytest

import purge_devtmp as gc
from purge_devtmp_test_helpers import age, repo_store


def today() -> str:
    """Name of the batch that a run started now writes to."""
    return time.strftime("%Y-%m-%d", time.localtime(time.time()))


def linked_repo_store(tmp_path: Path, name: str = "repo") -> tuple[Path, Path]:
    """A repo whose docs/dev/tmp symlinks to a scratch store outside it."""
    repo = tmp_path / name
    real_store = tmp_path / "linked-store" / name / "docs" / "dev" / "tmp"
    real_store.mkdir(parents=True)
    (repo / "docs" / "dev").mkdir(parents=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(real_store, target_is_directory=True)
    return repo, real_store


def add_prd(repo: Path, bucket: str, number: str) -> None:
    prds = repo / "docs" / "dev" / "project-management" / "prds" / bucket
    prds.mkdir(parents=True)
    (prds / f"{number}-feature.md").write_text("# Feature")


@pytest.fixture
def allow_linked_stores(tmp_path, monkeypatch):
    """Allowlist the outside directories the linked-store tests link to."""
    entries = [str(tmp_path / "linked-store"), str(tmp_path / "outside")]
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", os.pathsep.join(entries))


@pytest.mark.parametrize("bucket,number", [("backlog", "00111"), ("wip", "00112"), ("hold", "00113")])
def test_linked_store_dry_run_reports_live_linked_per_bucket(tmp_path, capsys, allow_linked_stores, bucket, number):
    repo, store = linked_repo_store(tmp_path, name=f"repo-{bucket}")
    add_prd(repo, bucket, number)
    note = store / f"{number}-review-prompt.md"
    note.write_text("x")
    age(note, 60)
    assert gc.main(["--repo", str(repo)]) == 0
    out = capsys.readouterr().out
    assert "live-linked=1" in out
    assert "stale-temp=0" in out
    assert note.is_file()


def test_linked_store_distinguishes_live_numbers_from_near_miss_and_fresh(tmp_path, capsys, allow_linked_stores):
    repo, store = linked_repo_store(tmp_path)
    add_prd(repo, "backlog", "00123")
    add_prd(repo, "wip", "00456")
    live_a = store / "00123-prompt.md"
    live_a.write_text("x")
    age(live_a, 60)
    live_b = store / "00456-notes.md"
    live_b.write_text("x")
    age(live_b, 60)
    near_miss = store / "000123-unrelated.md"
    near_miss.write_text("x")
    age(near_miss, 60)
    fresh = store / "scratch.md"
    fresh.write_text("x")
    assert gc.main(["--repo", str(repo)]) == 0
    out = capsys.readouterr().out
    assert "live-linked=2" in out
    assert "stale-temp=1" in out
    assert "fresh=1" in out


def test_linked_store_with_no_prds_treats_everything_by_age_only(tmp_path, capsys, allow_linked_stores):
    repo, store = linked_repo_store(tmp_path)
    old = store / "old.md"
    old.write_text("x")
    age(old, 60)
    assert gc.main(["--repo", str(repo)]) == 0
    out = capsys.readouterr().out
    assert "live-linked=0" in out
    assert "stale-temp=1" in out


def test_linked_store_dry_run_works_via_explicit_store_path_input(tmp_path, capsys, allow_linked_stores):
    repo, store = linked_repo_store(tmp_path)
    add_prd(repo, "hold", "00789")
    note = store / "00789-prompt.md"
    note.write_text("x")
    age(note, 60)
    assert gc.main(["--repo", str(repo / "docs" / "dev" / "tmp")]) == 0
    out = capsys.readouterr().out
    assert "live-linked=1" in out
    assert "stale-temp=0" in out


def test_all_discovery_reports_live_linked_for_symlinked_store(tmp_path, monkeypatch, capsys, allow_linked_stores):
    home = tmp_path / "scratch-home"
    repo = home / "git" / "src" / "github.com" / "an-org" / "a-repo"
    real_store = tmp_path / "outside" / "a-repo" / "docs" / "dev" / "tmp"
    real_store.mkdir(parents=True)
    (repo / "docs" / "dev").mkdir(parents=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(real_store, target_is_directory=True)
    add_prd(repo, "backlog", "00321")
    note = real_store / "00321-prompt.md"
    note.write_text("x")
    age(note, 60)
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: home))
    assert gc.main(["--all"]) == 0
    out = capsys.readouterr().out
    assert "an-org/a-repo" in out
    assert "live-linked=1" in out
    assert "stale-temp=0" in out


def test_relative_repo_argument_from_inside_docs_dev_does_not_crash(tmp_path, monkeypatch, capsys):
    repo, store = repo_store(tmp_path)
    note = store / "old.md"
    note.write_text("x")
    age(note, 60)
    monkeypatch.chdir(repo / "docs" / "dev")
    assert gc.main(["--repo", "tmp"]) == 0
    out = capsys.readouterr().out
    assert "live-linked=0" in out
    assert "stale-temp=1" in out


def test_apply_keeps_live_linked_note_but_trashes_ordinary_stale_file(tmp_path, capsys, allow_linked_stores):
    repo, store = linked_repo_store(tmp_path)
    add_prd(repo, "wip", "00999")
    note = store / "00999-prompt.md"
    note.write_text("linked")
    age(note, 60)
    stale = store / "unrelated-old.txt"
    stale.write_text("stale")
    age(stale, 60)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    out = capsys.readouterr().out
    assert "live-linked=1" in out
    assert "stale-temp=1" in out
    assert note.is_file()
    assert note.read_text() == "linked"
    assert not stale.exists()
    batch = today()
    assert (store / gc.TRASH_DIR / batch / "unrelated-old.txt").is_file()


def seed_outward(store: Path) -> tuple[list[Path], Path]:
    """Three old files and an expired trash batch in an outside store."""
    files = []
    for name in ("one.txt", "two.bin", "nested/three.log"):
        path = store / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
        age(path, 60)
        files.append(path)
    expired = store / gc.TRASH_DIR / "2000-01-01" / "old.txt"
    expired.parent.mkdir(parents=True)
    expired.write_text("old")
    return files, expired


def assert_untouched(store: Path, files: list[Path], expired: Path) -> None:
    for path in files:
        assert path.read_text() == path.relative_to(store).as_posix()
    assert expired.read_text() == "old"
    assert sorted(p.name for p in (store / gc.TRASH_DIR).iterdir()) == ["2000-01-01"]


def test_all_refuses_an_outward_store_that_is_not_allowlisted(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    home = tmp_path / "scratch-home"
    repo = home / "git" / "src" / "github.com" / "an-org" / "a-repo"
    real_store = tmp_path / "outside" / "a-repo" / "docs" / "dev" / "tmp"
    real_store.mkdir(parents=True)
    (repo / "docs" / "dev").mkdir(parents=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(real_store, target_is_directory=True)
    files, expired = seed_outward(real_store)
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: home))
    assert gc.main(["--all", "--apply"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert any(line.startswith("an-org/a-repo: refused-outward-store") for line in lines)
    assert not any(line.startswith("an-org/a-repo: trash=") for line in lines)
    assert_untouched(real_store, files, expired)


@pytest.mark.parametrize("apply", [[], ["--apply"]], ids=["dry-run", "apply"])
def test_repo_refuses_an_outward_store_that_is_not_allowlisted(tmp_path, monkeypatch, capsys, apply):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    repo, store = linked_repo_store(tmp_path)
    files, expired = seed_outward(store)
    assert gc.main(["--repo", str(repo), *apply]) == 0
    lines = capsys.readouterr().out.splitlines()
    expected = f"{repo}: refused-outward-store {os.path.realpath(store)}"
    assert expected in lines
    assert not any(line.startswith(f"{repo}: trash=") for line in lines)
    assert lines[-1].startswith("APPLIED:" if apply else "DRY-RUN")
    assert_untouched(store, files, expired)


def test_repo_refuses_a_dangling_outward_link_without_creating_its_target(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    repo = tmp_path / "repo"
    missing = tmp_path / "missing-store"
    (repo / "docs" / "dev").mkdir(parents=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(missing, target_is_directory=True)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert f"{repo}: refused-outward-store" in capsys.readouterr().out
    assert not missing.exists()


@pytest.mark.parametrize("evil,victim", [("aaa-evil", "zzz-victim"), ("zzz-evil", "aaa-victim")])
def test_all_refused_link_does_not_hide_the_store_it_points_at(tmp_path, monkeypatch, capsys, evil, victim):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    org = tmp_path / "scratch-home" / "git" / "src" / "github.com" / "an-org"
    victim_store = org / victim / "docs" / "dev" / "tmp"
    victim_store.mkdir(parents=True)
    (org / evil / "docs" / "dev").mkdir(parents=True)
    (org / evil / "docs" / "dev" / "tmp").symlink_to(victim_store, target_is_directory=True)
    stale = victim_store / "unrelated-old.txt"
    stale.write_text("stale")
    age(stale, 60)
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: tmp_path / "scratch-home"))
    assert gc.main(["--all", "--apply"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert any(line.startswith(f"an-org/{evil}: refused-outward-store") for line in lines)
    assert any(line.startswith(f"an-org/{victim}: trash=1") for line in lines)
    assert not stale.exists()


def test_outward_allowlist_compares_path_components_not_string_prefixes(tmp_path, monkeypatch, capsys):
    repo, store = linked_repo_store(tmp_path)
    (tmp_path / "linked").mkdir()
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path / "linked"))
    stale = store / "unrelated-old.txt"
    stale.write_text("stale")
    age(stale, 60)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert "refused-outward-store" in capsys.readouterr().out
    assert stale.read_text() == "stale"
    assert not (store / gc.TRASH_DIR).exists()


def test_allowed_outward_roots_ignores_empty_and_relative_entries(tmp_path, monkeypatch):
    real_root = tmp_path / "real-root"
    real_root.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(real_root, target_is_directory=True)
    (tmp_path / "relative" / "dir").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", os.pathsep.join(["", "relative/dir", str(alias)]))
    assert gc.allowed_outward_roots() == [Path(os.path.realpath(real_root))]
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", "")
    assert gc.allowed_outward_roots() == []
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES")
    assert gc.allowed_outward_roots() == []


def test_allowed_outward_roots_expands_a_leading_tilde(tmp_path, monkeypatch, isolate_home):
    home = tmp_path / "home"
    (home / "stores").mkdir(parents=True)
    isolate_home(home)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", "~/stores")
    assert gc.allowed_outward_roots() == [Path(os.path.realpath(home / "stores"))]


def test_allowlisted_outward_store_is_purged(tmp_path, monkeypatch, capsys):
    repo, store = linked_repo_store(tmp_path)
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path / "linked-store"))
    stale = store / "unrelated-old.txt"
    stale.write_text("stale")
    age(stale, 60)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    out = capsys.readouterr().out
    assert "refused-outward-store" not in out
    assert "stale-temp=1" in out
    assert not stale.exists()
    batch = today()
    assert (store / gc.TRASH_DIR / batch / "unrelated-old.txt").read_text() == "stale"


def test_store_linked_inside_the_repo_needs_no_allowlist(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    repo = tmp_path / "repo"
    scratch = repo / ".scratch"
    scratch.mkdir(parents=True)
    (repo / "docs" / "dev").mkdir(parents=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(scratch, target_is_directory=True)
    stale = scratch / "unrelated-old.txt"
    stale.write_text("stale")
    age(stale, 60)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    out = capsys.readouterr().out
    assert "refused-outward-store" not in out
    assert not stale.exists()
    batch = today()
    assert (scratch / gc.TRASH_DIR / batch / "unrelated-old.txt").read_text() == "stale"


TODAY = "<today>"
TRASH_ENTRIES = [".trash", f".trash/{TODAY}", ".trash/manifest.tsv", ".trash/manifest.tsv.tmp"]
EXPIRED_ROW = "2000-01-01\tstale-temp\tdocs/dev/tmp/old.txt\t.trash/2000-01-01/old.txt\n"
MODES = pytest.mark.parametrize("apply", [[], ["--apply"]], ids=["dry-run", "apply"])


def fail_walk(error: OSError) -> None:
    raise error


def snapshot(root: Path) -> dict[str, object]:
    """Every entry below root: link target, file bytes, or None for a directory."""
    entries: dict[str, object] = {}
    for base, dirs, files in os.walk(root, onerror=fail_walk, followlinks=False):
        for name in dirs + files:
            path = Path(base) / name
            if path.is_symlink():
                content: object = os.readlink(path)
            else:
                content = path.read_bytes() if path.is_file() else None
            entries[path.relative_to(root).as_posix()] = content
    return entries


def old_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    age(path, 60)
    return path


@pytest.mark.parametrize("root", ["docs/dev/project-management/specs", ".kiro/specs"])
def test_apply_keeps_open_spec_evidence_and_trashes_completed_spec_evidence(tmp_path, root):
    repo, store = repo_store(tmp_path)
    active = repo / root / "00009-active"
    complete = repo / root / "00010-complete"
    active.mkdir(parents=True)
    complete.mkdir()
    (active / "tasks.md").write_text("- [x] Build\n  - [ ] Verify\n")
    (complete / "tasks.md").write_text("- [x] Build\n- [X] Verify\n")
    kept = old_file(store / "specflow/00009-run/proof.txt", "open")
    stale = old_file(store / "specflow/00010-run/proof.txt", "complete")
    shared = old_file(store / "specflow/full3-proofs/report.txt", "shared")

    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert kept.is_file()
    assert shared.is_file()
    assert not stale.exists()
    assert (store / ".trash" / today() / stale.relative_to(store)).read_text() == "complete"
    assert len((store / ".trash/manifest.tsv").read_text().splitlines()) == 1


@pytest.mark.parametrize(
    "state,tasks,keep",
    [
        (None, None, True),
        (None, "# Tasks", True),
        (None, "- [~] In progress", True),
        ('{"hold":{"status":"on_hold"}}', "- [x] Done", True),
        ('{"hold":{"status":"abandoned"}}', "- [ ] Pending", False),
        ('{"artifacts":{"tasks":{"status":"stale"}}}', "- [x] Done", True),
        ('{"artifacts":{"tasks":{"status":"approved"}}}', "- [x] Done", False),
        ("{", "- [x] Done", True),
    ],
    ids=["no-plan", "empty-plan", "in-progress", "held", "abandoned", "stale", "complete", "broken-state"],
)
def test_spec_status_controls_numbered_and_shared_evidence(tmp_path, state, tasks, keep):
    repo, store = repo_store(tmp_path)
    spec = repo / ".kiro/specs/00009-feature"
    spec.mkdir(parents=True)
    if state is not None:
        (spec / ".specflow.json").write_text(state)
    if tasks is not None:
        (spec / "tasks.md").write_text(tasks)
    add_prd(repo, "hold", "00001")
    numbered = old_file(store / "review-00009.txt", "numbered")
    shared = old_file(store / "specflow/proofs/report.txt", "shared")
    unrelated = old_file(store / "other/report.txt", "unrelated")

    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert numbered.exists() is keep
    assert shared.exists() is keep
    assert not unrelated.exists()


def link_trash_entry(store: Path, entry: str, target: Path) -> Path:
    """Replace one trash path with a link to target; the trash holds an expired batch."""
    link = store / entry.replace(TODAY, today())
    trash = target if entry == ".trash" else store / ".trash"
    old_file(trash / "2000-01-01" / "old.txt", "old")
    (trash / "manifest.tsv").write_text(EXPIRED_ROW)
    if "manifest" in entry:
        target.write_text("precious\n" + EXPIRED_ROW)
        link.unlink(missing_ok=True)
    elif entry != ".trash":
        old_file(target / "sentinel.txt", "precious")
    link.symlink_to(target, target_is_directory=target.is_dir())
    return link


def link_store(repo: Path, target: Path) -> None:
    (repo / "docs" / "dev").mkdir(parents=True, exist_ok=True)
    (repo / "docs" / "dev" / "tmp").symlink_to(target, target_is_directory=True)


@MODES
@pytest.mark.parametrize("place", ["outside", "repo/docs/dev/tmp-evil"])
@pytest.mark.parametrize("entry", TRASH_ENTRIES)
def test_refuses_a_trash_path_linked_out_of_the_store(tmp_path, monkeypatch, capsys, entry, place, apply):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    repo, store = repo_store(tmp_path)
    old_file(store / "one.txt", "one")
    old_file(store / "nested" / "two.log", "two")
    link = link_trash_entry(store, entry, tmp_path / place)
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), *apply]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f"{repo}: refused-outward-trash {os.path.realpath(link)}" in lines
    assert not any(line.startswith(f"{repo}: trash=") for line in lines)
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("entry", TRASH_ENTRIES)
def test_refuses_a_dangling_trash_link_without_creating_its_target(tmp_path, capsys, entry):
    repo, store = repo_store(tmp_path)
    old_file(store / "one.txt", "one")
    link = store / entry.replace(TODAY, today())
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(tmp_path / "missing")
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    expected = f"{repo}: refused-outward-trash {os.path.realpath(tmp_path / 'missing')}"
    assert expected in capsys.readouterr().out.splitlines()
    assert snapshot(tmp_path) == before


def test_allowlist_does_not_lift_the_outward_trash_refusal(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path))
    repo, store = linked_repo_store(tmp_path)
    old_file(store / "one.txt", "one")
    link = link_trash_entry(store, ".trash", tmp_path / "outside")
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert f"{repo}: refused-outward-trash {os.path.realpath(link)}" in capsys.readouterr().out.splitlines()
    assert snapshot(tmp_path) == before


def test_batch_linked_to_an_expired_batch_does_not_delete_the_files_of_this_run(tmp_path, capsys):
    repo, store = repo_store(tmp_path)
    stale = old_file(store / "one.txt", "one")
    old_file(store / ".trash" / "2000-01-01" / "old.txt", "old")
    (store / ".trash" / today()).symlink_to("2000-01-01", target_is_directory=True)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert f"{repo}: refused-unusable-trash " in capsys.readouterr().out
    assert stale.read_text() == "one"
    assert (store / ".trash" / "2000-01-01" / "old.txt").read_text() == "old"


def test_all_reports_a_failed_store_and_purges_the_later_ones(tmp_path, monkeypatch, capsys):
    org = tmp_path / "home" / "git" / "src" / "github.com" / "an-org"
    old_file(org / "a-bad" / "docs" / "dev" / "tmp" / "stuck.txt", "stuck")
    stale = old_file(org / "b-plain" / "docs" / "dev" / "tmp" / "stale.txt", "stale")
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: tmp_path / "home"))
    move = gc.shutil.move

    def refuse_stuck(source, destination):
        if source.endswith("stuck.txt"):
            raise PermissionError("not permitted")
        return move(source, destination)

    monkeypatch.setattr(gc.shutil, "move", refuse_stuck)
    assert gc.main(["--all", "--apply"]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert "an-org/a-bad: failed not permitted" in lines
    assert any(line.startswith("an-org/b-plain: trash=1 ") for line in lines)
    assert lines[-1].endswith("failed=1")
    assert not stale.exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows refuses to create such a link")
def test_all_survives_a_store_link_with_an_over_long_target(tmp_path, monkeypatch, capsys):
    org = tmp_path / "home" / "git" / "src" / "github.com" / "an-org"
    hostile = org / "a-long"
    (hostile / "docs" / "dev").mkdir(parents=True)
    (hostile / "docs" / "dev" / "tmp").symlink_to("x" * 300)
    stale = old_file(org / "b-plain" / "docs" / "dev" / "tmp" / "stale.txt", "stale")
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: tmp_path / "home"))
    assert gc.main(["--all", "--apply"]) == 0
    assert "an-org/b-plain: trash=1 " in capsys.readouterr().out
    assert not stale.exists()


def test_manifest_bytes_that_are_not_utf8_survive_a_purge(tmp_path):
    repo, store = repo_store(tmp_path)
    stale = old_file(store / "one.txt", "one")
    old_file(store / ".trash" / "2000-01-01" / "old.txt", "old")
    manifest = store / ".trash" / "manifest.tsv"
    manifest.write_bytes(b"\xff\xfe\n" + EXPIRED_ROW.encode())
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    rows = manifest.read_bytes().split(b"\n")
    assert rows[0] == b"\xff\xfe"
    assert rows[1].endswith(b"/one.txt") and rows[2:] == [b""]
    assert not stale.exists()


def test_a_file_name_that_is_not_utf8_gets_a_manifest_row(tmp_path, monkeypatch):
    _repo, store = repo_store(tmp_path)
    # macOS refuses such a name on disk, so only the move is replaced.
    monkeypatch.setattr(gc.shutil, "move", lambda source, destination: None)
    gc.trash_file(store, Path("bad\udcff.txt"), "2000-01-01")
    row = (store / ".trash" / "manifest.tsv").read_bytes()
    assert b"docs/dev/tmp/bad\xff.txt\t" in row


@MODES
@pytest.mark.parametrize("allowlisted", [True, False])
@pytest.mark.parametrize("target", ["repo", ".", "repo/.git", "repo/.git/hooks"])
def test_refuses_a_store_that_holds_the_repo_or_sits_in_git(tmp_path, monkeypatch, capsys, target, allowlisted, apply):
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path) if allowlisted else "")
    repo = tmp_path / "repo"
    old_file(repo / ".git" / "hooks" / "pre-commit", "hook")
    old_file(repo / "src.py", "source")
    link_store(repo, tmp_path / target)
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), *apply]) == 0
    out = capsys.readouterr().out
    assert f"{repo}: refused-repo-root-store {os.path.realpath(tmp_path / target)}" in out.splitlines()
    assert "refused-outward-store" not in out
    assert f"{repo}: trash=" not in out
    assert snapshot(tmp_path) == before


@MODES
@pytest.mark.parametrize("alias", ["REPO", "repo/.GIT/hooks"])
def test_refuses_a_store_that_spells_the_repo_or_git_in_another_case(tmp_path, monkeypatch, capsys, alias, apply):
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path))
    repo = tmp_path / "repo"
    old_file(repo / ".git" / "hooks" / "pre-commit", "hook")
    old_file(repo / "src.py", "source")
    if not (tmp_path / alias).exists():
        pytest.skip("case-sensitive disk: the alias names nothing")
    link_store(repo, tmp_path / alias)
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), *apply]) == 0
    out = capsys.readouterr().out
    assert f"{repo}: refused-repo-root-store " in out
    assert f"{repo}: trash=" not in out
    assert snapshot(tmp_path) == before


def test_refuses_a_store_in_the_real_directory_behind_a_linked_git(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DEVTMP_OUTWARD_STORES", str(tmp_path))
    repo = tmp_path / "repo"
    gitdir = tmp_path / "gitdir"
    old_file(gitdir / "objects" / "pack.bin", "pack")
    link_store(repo, gitdir / "objects")
    (repo / ".git").symlink_to(gitdir, target_is_directory=True)
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    expected = f"{repo}: refused-repo-root-store {os.path.realpath(gitdir / 'objects')}"
    assert expected in capsys.readouterr().out.splitlines()
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("target", [None, "scratch", ".git-scratch"])
def test_contained_store_is_purged_on_the_first_and_later_runs(tmp_path, monkeypatch, capsys, target):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    repo = tmp_path / "repo"
    store = repo / (target or "docs/dev/tmp")
    store.mkdir(parents=True)
    (repo / ".git").mkdir()
    if target:
        link_store(repo, store)
    for name in ("first.txt", "second.txt"):
        stale = old_file(store / name, name)
        assert gc.main(["--repo", str(repo)]) == 0
        assert stale.read_text() == name
        assert gc.main(["--repo", str(repo), "--apply"]) == 0
        lines = capsys.readouterr().out.splitlines()
        assert sum(line.startswith(f"{repo}: trash=1 ") for line in lines) == 2
        assert not stale.exists()
        assert (store / ".trash" / today() / name).read_text() == name


def test_all_skips_only_the_uncontained_stores(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    org = tmp_path / "scratch-home" / "git" / "src" / "github.com" / "an-org"
    source = old_file(org / "a-root" / "src.py", "source")
    link_store(org / "a-root", org / "a-root")
    kept = old_file(org / "b-trash" / "docs" / "dev" / "tmp" / "kept.txt", "kept")
    link = link_trash_entry(kept.parent, ".trash", tmp_path / "outside")
    stale = old_file(org / "c-plain" / "docs" / "dev" / "tmp" / "stale.txt", "stale")
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: tmp_path / "scratch-home"))
    assert gc.main(["--all", "--apply"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f"an-org/a-root: refused-repo-root-store {os.path.realpath(org / 'a-root')}" in lines
    assert f"an-org/b-trash: refused-outward-trash {os.path.realpath(link)}" in lines
    assert any(line.startswith("an-org/c-plain: trash=1 ") for line in lines)
    assert source.read_text() == "source"
    assert kept.read_text() == "kept"
    assert not stale.exists()


BROKEN_TRASH = {
    "dangling-trash": (".trash", "missing"),
    "self-loop-trash": (".trash", ".trash"),
    "trash-is-the-store": (".trash", "."),
    "trash-is-a-live-directory": (".trash", "nested"),
    "dangling-batch": (f".trash/{TODAY}", "missing"),
    "batch-is-a-file": (f".trash/{TODAY}", "../one.txt"),
    "self-loop-manifest": (".trash/manifest.tsv", "manifest.tsv"),
    "manifest-is-a-directory": (".trash/manifest.tsv", "../nested"),
    "dangling-manifest-rewrite": (".trash/manifest.tsv.tmp", "missing"),
    "batch-is-the-trash": (f".trash/{TODAY}", "."),
    "batch-is-a-live-directory": (f".trash/{TODAY}", "../nested"),
    "manifest-is-a-live-file": (".trash/manifest.tsv", "../one.txt"),
    "manifest-rewrite-is-a-live-file": (".trash/manifest.tsv.tmp", "../one.txt"),
}


@MODES
@pytest.mark.parametrize("entry,target", BROKEN_TRASH.values(), ids=BROKEN_TRASH.keys())
def test_refuses_an_unusable_trash_path_inside_the_store(tmp_path, capsys, entry, target, apply):
    repo, store = repo_store(tmp_path)
    old_file(store / "one.txt", "one")
    old_file(store / "2000-01-01" / "live.txt", "live")
    old_file(store / "nested" / "2000-01-01" / "live.txt", "live")
    link = store / entry.replace(TODAY, today())
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(target)
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), *apply]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f"{repo}: refused-unusable-trash {Path(os.path.realpath(store)) / link.relative_to(store)}" in lines
    assert not any(line.startswith(f"{repo}: trash=") for line in lines)
    assert snapshot(tmp_path) == before


def test_refuses_a_plain_file_named_trash(tmp_path, capsys):
    repo, store = repo_store(tmp_path)
    old_file(store / "one.txt", "one")
    old_file(store / ".trash", "not a directory")
    before = snapshot(tmp_path)
    assert gc.main(["--repo", str(repo), "--apply"]) == 0
    assert f"{repo}: refused-unusable-trash " in capsys.readouterr().out
    assert snapshot(tmp_path) == before


def test_all_purges_the_stores_after_one_with_a_broken_trash_link(tmp_path, monkeypatch, capsys):
    org = tmp_path / "home" / "git" / "src" / "github.com" / "an-org"
    kept = old_file(org / "a-broken" / "docs" / "dev" / "tmp" / "kept.txt", "kept")
    (kept.parent / ".trash").symlink_to("missing")
    stale = old_file(org / "b-plain" / "docs" / "dev" / "tmp" / "stale.txt", "stale")
    monkeypatch.setattr(gc.Path, "home", classmethod(lambda cls: tmp_path / "home"))
    assert gc.main(["--all", "--apply"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert any(line.startswith("an-org/a-broken: refused-unusable-trash ") for line in lines)
    assert any(line.startswith("an-org/b-plain: trash=1 ") for line in lines)
    assert kept.read_text() == "kept"
    assert not stale.exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows control characters in names")
def test_refusal_lines_escape_control_characters_in_a_link_target(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)
    evil = "evil\n\x1b[2Jforged: trash=0"
    escaped = "evil\\n\\x1b[2Jforged: trash=0"
    repo, store = repo_store(tmp_path)
    (store / ".trash").symlink_to(tmp_path / evil)
    linked = tmp_path / "linked"
    link_store(linked, tmp_path / evil)
    assert gc.main(["--repo", str(repo), "--repo", str(linked)]) == 0
    base = os.path.realpath(tmp_path)
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == f"{repo}: refused-outward-trash {base}/{escaped}"
    assert lines[1] == f"{linked}: refused-outward-store {base}/{escaped}"


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows control characters in names")
def test_verbose_lines_escape_control_characters_in_names(tmp_path, capsys):
    repo, store = repo_store(tmp_path)
    old_file(store / "a\x1b[2J.txt", "x")
    old_file(store / "b\nforged.txt", "x")
    assert gc.main(["--repo", str(repo), "-v"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "  stale-temp: a\\x1b[2J.txt" in lines
    assert any(line.startswith("  refused-unsafe-path: b\\nforged.txt (") for line in lines)
