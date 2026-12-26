"""Tests for purge_devtmp.py."""

import os
import time
from pathlib import Path

import purge_devtmp as gc
import pytest


def args(**overrides):
    values = {
        "apply": False,
        "min_age_days": 3,
        "age_days": 7,
        "empty_trash_days": 30,
        "verbose": False,
    }
    values.update(overrides)
    return type("Args", (), values)()


def repo_store(tmp_path: Path) -> tuple[Path, Path]:
    repo = tmp_path / "repo"
    store = repo / "docs" / "dev" / "tmp"
    store.mkdir(parents=True)
    return repo, store


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch):
    """One `now` per test, so a run that crosses midnight cannot change the batch name."""
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)


def today() -> str:
    """Name of the batch that a run started now writes to."""
    return time.strftime("%Y-%m-%d", time.localtime(time.time()))


def age(path: Path, days: int) -> None:
    when = time.time() - days * gc.DAY
    os.utime(path, (when, when))


def test_resolve_store_accepts_repo_and_store(tmp_path):
    repo, store = repo_store(tmp_path)
    assert gc.resolve_store(repo) == store
    assert gc.resolve_store(store) == store


def test_resolve_store_refuses_other_tmp_directory(tmp_path):
    other = tmp_path / "tmp"
    other.mkdir()
    try:
        gc.resolve_store(other)
    except ValueError as error:
        assert "docs/dev/tmp" in str(error)
    else:
        raise AssertionError("broad tmp directory accepted")


def test_old_unlinked_file_is_candidate(tmp_path):
    _repo, store = repo_store(tmp_path)
    target = store / "notes.txt"
    target.write_text("x")
    age(target, 8)
    assert gc.classify(target.relative_to(store), target.stat().st_mtime, set(), time.time(), args()) == "stale-temp"


def test_fresh_file_is_kept(tmp_path):
    _repo, store = repo_store(tmp_path)
    target = store / "notes.txt"
    target.write_text("x")
    assert gc.classify(target.relative_to(store), target.stat().st_mtime, set(), time.time(), args()) == "fresh"


def test_live_prd_link_is_kept_even_when_old(tmp_path):
    repo, store = repo_store(tmp_path)
    prds = repo / "docs" / "dev" / "project-management" / "prds" / "wip"
    prds.mkdir(parents=True)
    (prds / "00123-feature.md").write_text("# Feature")
    target = store / "00123-review-prompt.md"
    target.write_text("x")
    age(target, 60)
    live = gc.live_prd_numbers(store)
    assert live == {"00123"}
    assert gc.classify(target.relative_to(store), target.stat().st_mtime, live, time.time(), args()) == "live-linked"


NOW = 1_000_000_000.0
OLD = NOW - 60 * gc.DAY


# Compatibility: live-PRD name forms that were already kept before the boundary fix.
@pytest.mark.parametrize("name", ["00123-review-prompt.md", "alice-output-00123c1.txt", "prd/00123/notes.md", "café_00123.md"])
def test_live_prd_number_keeps_old_file(name):
    assert gc.classify(Path(name), OLD, {"00123"}, NOW, args()) == "live-linked"


# Compatibility: a number inside an ASCII word or mid-hash was already rejected before the fix.
@pytest.mark.parametrize("name", ["perf/file00123.conf", "objects/a0/de7df00123f628e9c450080c37d8ca667dfbb7"])
def test_number_inside_ascii_word_does_not_keep_old_file(name):
    assert gc.classify(Path(name), OLD, {"00123"}, NOW, args()) == "stale-temp"


# Regression: a PRD number after a non-ASCII letter (composed or decomposed) or starting a hash
# must not keep a file.
@pytest.mark.parametrize(
    "name",
    [
        "perf/café00123.conf",
        "perf/café00123.conf",
        "objects/a0/00123a8f628e9c450080c37d8ca667dfbb7e1",
        "pack/pack-00123ab9f628e9c450080c37d8ca667dfbb7e1f.pack",
    ],
)
def test_embedded_prd_number_does_not_keep_old_file(name):
    assert gc.classify(Path(name), OLD, {"00123"}, NOW, args()) == "stale-temp"


def test_apply_moves_to_trash_and_records_manifest(tmp_path):
    _repo, store = repo_store(tmp_path)
    target = store / "nested" / "old.txt"
    target.parent.mkdir()
    target.write_text("x")
    age(target, 8)
    now = time.time()
    gc.process_store("repo", store, args(apply=True), now)
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    assert not target.exists()
    assert (store / gc.TRASH_DIR / batch / "nested" / "old.txt").is_file()
    assert "stale-temp\tdocs/dev/tmp/nested/old.txt" in (store / gc.TRASH_DIR / "manifest.tsv").read_text()


def test_manifest_original_path_is_repo_relative(tmp_path):
    repo, store = repo_store(tmp_path)
    target = store / "nested" / "old.txt"
    target.parent.mkdir()
    target.write_text("x")
    age(target, 8)
    now = time.time()
    gc.process_store("repo", store, args(apply=True), now)
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    rows = (store / gc.TRASH_DIR / "manifest.tsv").read_text().splitlines()
    assert len(rows) == 1
    fields = rows[0].split("\t")
    assert fields[2] == "docs/dev/tmp/nested/old.txt"
    assert fields[3] == f".trash/{batch}/nested/old.txt"
    # Follow the SKILL.md recipe from the repo root: mkdir -p parent; mv docs/dev/tmp/<trash> <original>.
    assert not target.exists()
    original = repo / fields[2]
    original.parent.mkdir(parents=True, exist_ok=True)
    (repo / "docs" / "dev" / "tmp" / fields[3]).rename(original)
    assert target.read_text() == "x"


def test_nested_repo_fixture_moves_as_one_unit(tmp_path, monkeypatch):
    _repo, store = repo_store(tmp_path)
    fixture = store / "fixture"
    hook = fixture / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(parents=True)
    hook.write_text("#!/bin/sh\nexit 0\n")
    source = fixture / "src.py"
    source.write_text("answer = 42\n")
    age(hook, 8)
    age(source, 8)
    original_mkdir = Path.mkdir

    def sandbox_mkdir(path, *positional, **keywords):
        if any(pair == (".git", "hooks") for pair in zip(path.parts, path.parts[1:])):
            raise PermissionError("sandbox refuses .git/hooks creation")
        return original_mkdir(path, *positional, **keywords)

    monkeypatch.setattr(Path, "mkdir", sandbox_mkdir)
    now = time.time()
    counts = gc.process_store("repo", store, args(apply=True), now)
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    trashed = store / gc.TRASH_DIR / batch / "fixture"
    assert counts["stale-temp"] == 1
    assert not fixture.exists()
    assert (trashed / ".git" / "hooks" / "pre-commit").read_text() == "#!/bin/sh\nexit 0\n"
    assert (trashed / "src.py").read_text() == "answer = 42\n"
    assert (store / gc.TRASH_DIR / "manifest.tsv").read_text().splitlines() == [
        f"{batch}\tstale-temp\tdocs/dev/tmp/fixture\t{gc.TRASH_DIR}/{batch}/fixture"
    ]


def test_fresh_file_inside_a_nested_repo_keeps_the_fixture(tmp_path):
    _repo, store = repo_store(tmp_path)
    fixture = store / "fixture"
    head = fixture / ".git" / "HEAD"
    head.parent.mkdir(parents=True)
    head.write_text("ref: refs/heads/main\n")
    age(head, 8)
    source = fixture / "src.py"
    source.write_text("answer = 42\n")
    counts = gc.process_store("repo", store, args(), time.time())
    assert counts["fresh"] == 1
    assert counts["stale-temp"] == 0
    assert head.read_text() == "ref: refs/heads/main\n"
    assert source.read_text() == "answer = 42\n"
    assert not (store / gc.TRASH_DIR).exists()


@pytest.mark.parametrize("name,days,payload", [("fixture", 1, "alpha"), ("fixture-copy", 2, "beta")])
def test_apply_keeps_fresh_repository_and_empty_git_directories(tmp_path, name, days, payload):
    _repo, store = repo_store(tmp_path)
    fixture = store / name
    heads = fixture / ".git" / "refs" / "heads"
    pack = fixture / ".git" / "objects" / "pack"
    heads.mkdir(parents=True)
    pack.mkdir(parents=True)
    source = fixture / "src.py"
    source.write_text(payload)
    age(source, days)
    age(fixture, 30)
    counts = gc.process_store("repo", store, args(apply=True), time.time())
    assert counts["fresh"] == 1
    assert counts["stale-temp"] == 0
    assert source.read_text() == payload
    assert heads.is_dir()
    assert list(heads.iterdir()) == []
    assert pack.is_dir()
    assert list(pack.iterdir()) == []
    manifest = store / gc.TRASH_DIR / "manifest.tsv"
    assert not manifest.exists()


def test_walk_empty_repository_units_uses_each_unit_directory_timestamp(tmp_path):
    _repo, store = repo_store(tmp_path)
    assert list(gc.walk_store(store)) == []
    first = store / "fixture"
    second = store / "fixture-copy"
    (first / ".git" / "refs" / "heads").mkdir(parents=True)
    (second / ".git" / "objects" / "pack").mkdir(parents=True)
    age(first, 2)
    age(second, 11)
    assert dict(gc.walk_store(store)) == {
        Path("fixture"): first.stat().st_mtime,
        Path("fixture-copy"): second.stat().st_mtime,
    }


def test_apply_classifies_empty_repository_units_by_their_own_age(tmp_path):
    _repo, store = repo_store(tmp_path)
    now = time.time() + 20 * gc.DAY
    units = {"fixture": 1, "fixture-copy": 2, "old-fixture": 8, "old-fixture-copy": 12}
    for name, days in units.items():
        fixture = store / name
        (fixture / ".git" / "refs" / "heads").mkdir(parents=True)
        (fixture / ".git" / "objects" / "pack").mkdir(parents=True)
        os.utime(fixture, (now - days * gc.DAY, now - days * gc.DAY))
    counts = gc.process_store("repo", store, args(apply=True), now)
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    assert counts["fresh"] == 2
    assert counts["stale-temp"] == 2
    for name in ("fixture", "fixture-copy"):
        assert (store / name / ".git" / "refs" / "heads").is_dir()
        assert (store / name / ".git" / "objects" / "pack").is_dir()
        assert not (store / gc.TRASH_DIR / batch / name).exists()
    for name in ("old-fixture", "old-fixture-copy"):
        assert not (store / name).exists()
        trashed = store / gc.TRASH_DIR / batch / name
        assert (trashed / ".git" / "refs" / "heads").is_dir()
        assert (trashed / ".git" / "objects" / "pack").is_dir()
    assert set((store / gc.TRASH_DIR / "manifest.tsv").read_text().splitlines()) == {
        f"{batch}\tstale-temp\tdocs/dev/tmp/old-fixture\t{gc.TRASH_DIR}/{batch}/old-fixture",
        f"{batch}\tstale-temp\tdocs/dev/tmp/old-fixture-copy\t{gc.TRASH_DIR}/{batch}/old-fixture-copy",
    }


def test_live_prd_number_in_the_fixture_path_keeps_it(tmp_path):
    repo, store = repo_store(tmp_path)
    prds = repo / "docs" / "dev" / "project-management" / "prds" / "wip"
    prds.mkdir(parents=True)
    (prds / "00123-feature.md").write_text("# Feature")
    fixture = store / "00123-eval" / "template"
    head = fixture / ".git" / "HEAD"
    head.parent.mkdir(parents=True)
    head.write_text("ref: refs/heads/main\n")
    age(head, 60)
    source = fixture / "src.py"
    source.write_text("answer = 42\n")
    age(source, 60)
    counts = gc.process_store("repo", store, args(), time.time())
    assert counts["live-linked"] == 1
    assert counts["stale-temp"] == 0
    assert counts["fresh"] == 0
    assert head.read_text() == "ref: refs/heads/main\n"
    assert source.read_text() == "answer = 42\n"
    assert not (store / gc.TRASH_DIR).exists()


def test_zero_day_retention_never_deletes_what_this_run_just_trashed(tmp_path, capsys):
    _repo, store = repo_store(tmp_path)
    target = store / "old.txt"
    target.write_text("x")
    age(target, 8)
    now = time.time()
    gc.process_store("repo", store, args(apply=True, empty_trash_days=0), now)
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    out = capsys.readouterr().out
    assert not target.exists()
    assert (store / gc.TRASH_DIR / batch / "old.txt").is_file()
    assert "trash=1" in out
    assert "trash-batches-emptied=0" in out

    # Same zero-day run with an expired batch already in the trash: it must go
    # in the run that trashes old.txt, and the summary must count it.
    _repo, store = repo_store(tmp_path / "with-old-batch")
    target = store / "old.txt"
    target.write_text("x")
    age(target, 8)
    expired = store / gc.TRASH_DIR / time.strftime("%Y-%m-%d", time.localtime(now - 40 * gc.DAY))
    expired.mkdir(parents=True)
    (expired / "older.txt").write_text("x")
    gc.process_store("repo", store, args(apply=True, empty_trash_days=0), now)
    tokens = capsys.readouterr().out.split()
    assert not expired.exists()
    assert not target.exists()
    assert (store / gc.TRASH_DIR / batch / "old.txt").is_file()
    assert "trash=1" in tokens
    assert "trash-batches-emptied=1" in tokens


def noon_today() -> float:
    """Local noon keeps every batch half a day clear of the day boundary."""
    return time.mktime(time.localtime(time.time())[:3] + (12, 0, 0, 0, 0, -1))


def seed_trash(store, now: float, *ages: int) -> dict[int, str]:
    """Create one trash batch per age in days. Returns {days: batch name}."""
    names: dict[int, str] = {}
    for days in ages:
        names[days] = time.strftime("%Y-%m-%d", time.localtime(now - days * gc.DAY))
        batch_dir = store / gc.TRASH_DIR / names[days]
        batch_dir.mkdir(parents=True)
        (batch_dir / "old.txt").write_text("x")
    return names


def present(store, names: dict[int, str]) -> set[int]:
    """The ages, in days, whose seeded batch is still on disk."""
    return {
        days
        for days, name in names.items()
        if (store / gc.TRASH_DIR / name / "old.txt").is_file()
    }


def test_empty_trash_ages_out_old_batches_only(tmp_path):
    _repo, store = repo_store(tmp_path)
    now = noon_today()
    names = seed_trash(store, now, 40, 2, 0)
    assert gc.empty_old_trash(store, now, 30, keep=names[0]) == 1
    assert not (store / gc.TRASH_DIR / names[40]).exists()
    assert (store / gc.TRASH_DIR / names[2] / "old.txt").is_file()
    assert (store / gc.TRASH_DIR / names[0] / "old.txt").is_file()


def test_keep_spares_an_expired_batch(tmp_path):
    """`keep` is matched by name, so it survives however far past the window."""
    _repo, store = repo_store(tmp_path)
    now = noon_today()
    names = seed_trash(store, now, 3, 2)
    # A one-day window expires both batches; only the kept one survives.
    assert gc.empty_old_trash(store, now, 1, keep=names[2]) == 1
    assert present(store, names) == {2}
    # Zero-day retention: the kept batch survives with no window at all.
    assert gc.empty_old_trash(store, now, 0, keep=names[2]) == 0
    assert present(store, names) == {2}


def test_a_batch_name_outside_the_clock_range_does_not_stop_the_expiry(tmp_path, monkeypatch):
    _repo, store = repo_store(tmp_path)
    now = noon_today()
    names = seed_trash(store, now, 40)
    impossible = store / gc.TRASH_DIR / "0001-01-01"
    impossible.mkdir()
    real_mktime = time.mktime

    def mktime(value):
        # Not every platform overflows here, so the test does it.
        if value[0] == 1:
            raise OverflowError("mktime argument out of range")
        return real_mktime(value)

    monkeypatch.setattr(time, "mktime", mktime)
    assert gc.empty_old_trash(store, now, 30) == 1
    assert present(store, names) == set()
    assert impossible.is_dir()


def test_empty_trash_window_boundaries(tmp_path):
    _repo, store = repo_store(tmp_path)
    now = noon_today()
    names = seed_trash(store, now, 45, 35, 31, 29, 3, 2, 0)
    assert gc.empty_old_trash(store, now, 50, keep=names[0]) == 0
    assert present(store, names) == {45, 35, 31, 29, 3, 2, 0}
    assert gc.empty_old_trash(store, now, 30, keep=names[0]) == 3
    assert present(store, names) == {29, 3, 2, 0}
    # keep spares a batch past the window while a non-kept neighbour goes.
    assert gc.empty_old_trash(store, now, 1, keep=names[2]) == 2
    assert present(store, names) == {2, 0}
    assert gc.empty_old_trash(store, now, 1, keep=names[0]) == 1
    assert present(store, names) == {0}
    assert gc.empty_old_trash(store, now, 0, keep=names[0]) == 0
    assert present(store, names) == {0}


def test_dry_run_does_not_move(tmp_path):
    _repo, store = repo_store(tmp_path)
    target = store / "old.txt"
    target.write_text("x")
    age(target, 8)
    gc.process_store("repo", store, args(), time.time())
    assert target.is_file()
    assert not (store / gc.TRASH_DIR).exists()


def test_main_refuses_unscoped_directory(tmp_path, capsys):
    assert gc.main(["--repo", str(tmp_path)]) == 2
    assert "not a repo with docs/dev/tmp" in capsys.readouterr().err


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


def later() -> float:
    """A `now` 40 days ahead, so links created just now count as old."""
    return time.time() + 40 * gc.DAY


def dir_link(tmp_path: Path, store: Path, name: str = "homelink") -> tuple[Path, Path]:
    """A link in the store to an outside directory holding one sentinel."""
    target = tmp_path / "outside"
    target.mkdir()
    sentinel = target / "sentinel.txt"
    sentinel.write_text("keep")
    link = store / name
    link.symlink_to(target, target_is_directory=True)
    return link, sentinel


def test_walk_yields_a_directory_symlink_once_without_entering_the_target(tmp_path):
    _repo, store = repo_store(tmp_path)
    link, _sentinel = dir_link(tmp_path, store)
    entries =list(gc.walk_store(store))
    assert [rel.as_posix() for rel, _ in entries] == ["homelink"]


def test_preview_counts_an_old_directory_symlink_as_stale_temp(tmp_path, capsys):
    _repo, store = repo_store(tmp_path)
    link, sentinel = dir_link(tmp_path, store)
    age(sentinel, 1)
    gc.process_store("repo", store, args(verbose=True), later())
    out = capsys.readouterr().out
    assert "trash=1" in out and "stale-temp=1" in out
    assert "stale-temp: homelink" in out
    assert os.path.islink(link)


def test_directory_symlink_age_comes_from_the_link_not_its_old_target(tmp_path, capsys):
    _repo, store = repo_store(tmp_path)
    _link, sentinel = dir_link(tmp_path, store)
    age(sentinel, 60)
    age(sentinel.parent, 60)
    gc.process_store("repo", store, args(), time.time())
    out = capsys.readouterr().out
    assert "fresh=1" in out
    assert "stale-temp=0" in out


def test_live_prd_linked_directory_symlink_is_kept(tmp_path, capsys):
    repo, store = repo_store(tmp_path)
    prds = repo / "docs" / "dev" / "project-management" / "prds" / "wip"
    prds.mkdir(parents=True)
    (prds / "00123-feature.md").write_text("# Feature")
    link, _sentinel = dir_link(tmp_path, store, "00123-home")
    gc.process_store("repo", store, args(apply=True), later())
    out = capsys.readouterr().out
    assert "live-linked=1" in out and "stale-temp=0" in out
    assert os.path.islink(link)


def test_apply_trashes_the_directory_symlink_and_leaves_the_target_untouched(tmp_path):
    _repo, store = repo_store(tmp_path)
    link, sentinel = dir_link(tmp_path, store)
    now = later()
    batch =time.strftime("%Y-%m-%d", time.localtime(now))
    gc.process_store("repo", store, args(apply=True), now)
    trashed = store / gc.TRASH_DIR / batch / "homelink"
    assert not os.path.lexists(link)
    assert os.path.islink(trashed)
    assert os.path.samefile(trashed, sentinel.parent)
    assert sentinel.read_text() == "keep"
    assert f"stale-temp\tdocs/dev/tmp/homelink\t.trash/{batch}/homelink" in (store / gc.TRASH_DIR / "manifest.tsv").read_text()


def test_expiring_a_trash_batch_never_touches_a_trashed_symlinks_target(tmp_path):
    _repo, store = repo_store(tmp_path)
    _link, sentinel = dir_link(tmp_path, store)
    now = later()
    gc.process_store("repo", store, args(apply=True), now)
    removed = gc.empty_old_trash(store, now + 90 * gc.DAY, 30)
    assert removed == 1
    assert sentinel.read_text() == "keep"
    assert sentinel.parent.is_dir()


def test_directory_symlink_preview_is_read_only(tmp_path):
    _repo, store = repo_store(tmp_path)
    link, _sentinel = dir_link(tmp_path, store)
    gc.process_store("repo", store, args(), later())
    assert os.path.islink(link)
    assert not (store / gc.TRASH_DIR).exists()


def test_dangling_and_ordinary_entries_are_each_counted_once_beside_a_directory_symlink(tmp_path, capsys):
    _repo, store = repo_store(tmp_path)
    dir_link(tmp_path, store)
    dangling = store / "dangling"
    dangling.symlink_to(tmp_path / "missing")
    plain = store / "old.txt"
    plain.write_text("x")
    gc.process_store("repo", store, args(), later())
    assert "stale-temp=3" in capsys.readouterr().out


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


@pytest.mark.parametrize("parent_link", [False, True])
def test_trash_collision_keeps_existing_link_and_records_the_move(tmp_path, parent_link):
    _repo, store = repo_store(tmp_path)
    batch = "2026-07-13"
    dest = store / ".trash" / batch
    dest.mkdir(parents=True)
    target = tmp_path / "outside"
    rel = Path("nested/junk.log") if parent_link else Path("junk.log")
    if parent_link:
        target.mkdir()
    link = dest / rel.parts[0]
    link.symlink_to(target, target_is_directory=parent_link)
    source = store / rel
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text("junk")

    gc.trash_file(store, rel, batch)

    fields = (store / ".trash/manifest.tsv").read_text().strip().split("\t")
    assert fields[2] == f"docs/dev/tmp/{rel.as_posix()}"
    assert (store / fields[3]).read_text() == "junk"
    assert link.is_symlink()
    assert link.readlink() == target
    if parent_link:
        assert list(target.iterdir()) == []
    else:
        assert not target.exists()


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
