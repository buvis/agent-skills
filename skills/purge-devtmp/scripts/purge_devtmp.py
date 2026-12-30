#!/usr/bin/env python3
"""Trash-first cleanup for globally ignored docs/dev/tmp assets."""

import argparse
import json
import os
import re
import shutil
import sys
import time
import unicodedata
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from stat import S_ISREG

DAY = 86400
# Left boundary: no Unicode letter or digit (`_` and `-` are separators). Right: no digit,
# and not the start of a 20+ character hex run (a git object or other hash).
PRD_NUM = re.compile(r"(?<![^\W_])(\d{5})(?!\d)(?![0-9a-fA-F]{15})")
TASK_BOX = re.compile(r"^[ \t]*(?:[-*+]|\d+\.)[ \t]+\[([ xX~-])\]", re.MULTILINE)
TRASH_DIR = ".trash"
# Manifest rows keep file names that are not UTF-8 (possible on Linux) byte for byte.
ANY_BYTES = "surrogateescape"
OUTWARD_STORES_ENV = "DEVTMP_OUTWARD_STORES"


def allowed_outward_roots() -> list[Path]:
    """Real paths of the absolute entries in DEVTMP_OUTWARD_STORES."""
    entries = (os.path.expanduser(e) for e in os.environ.get(OUTWARD_STORES_ENV, "").split(os.pathsep) if e)
    return [Path(os.path.realpath(e)) for e in entries if os.path.isabs(e)]


def store_refusal(store: Path, repo_root: Path) -> str | None:
    """Refusal token for a store that is not safe to purge, else None."""
    real = Path(os.path.realpath(store))
    root = Path(os.path.realpath(repo_root))
    git = root / ".git"
    # samefile, not path text: a link can spell .git as .GIT on a case-insensitive disk.
    # os.path.exists, not Path.exists: before Python 3.14 that raises on an over-long or
    # unreadable link target, and one such store would stop an --all run.
    exists = os.path.exists
    holds_repo = exists(real) and any(p.samefile(real) for p in (root, *root.parents))
    in_git = exists(git) and any(exists(p) and p.samefile(git) for p in (real, *real.parents))
    if holds_repo or in_git:
        return "refused-repo-root-store"
    if real.is_relative_to(root) or any(real.is_relative_to(r) for r in allowed_outward_roots()):
        return None
    return "refused-outward-store"


def trash_refusal(store: Path, batch: str) -> tuple[str, str] | None:
    """Refusal token and path of the first trash entry that is not safe to use, else None."""
    real_store = Path(os.path.realpath(store))
    trash = store / TRASH_DIR
    entries = (
        (trash, os.path.isdir),
        (trash / batch, os.path.isdir),
        (trash / "manifest.tsv", os.path.isfile),
        (trash / "manifest.tsv.tmp", os.path.isfile),
    )
    for entry, _usable in entries:
        real = os.path.realpath(entry)
        if not Path(real).is_relative_to(real_store):
            return "refused-outward-trash", real
    # A link inside the store is unsafe too: a batch that leads to an expired one is deleted in
    # the run that fills it, and a manifest that leads to a live file overwrites that file.
    for entry, usable in entries:
        moved = Path(os.path.realpath(entry)) != real_store / entry.relative_to(store)
        if moved or (os.path.lexists(entry) and not usable(entry)):
            return "refused-unusable-trash", str(entry)
    return None


def printable(text: str) -> str:
    """Escape what a cloned repo could use to forge output lines or drive the terminal."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in text)


def find_stores(home: Path) -> dict[str, tuple[Path, Path]]:
    """Return every existing docs/dev/tmp store in Go-style checkouts."""
    stores: dict[str, tuple[Path, Path]] = {}
    seen: set[str] = set()

    def add(label: str, repo_root: Path, store: Path) -> None:
        real = Path(os.path.realpath(store))
        if not os.path.isdir(real):
            return
        # A refused link is always reported and never claims its owner's real path.
        if store_refusal(real, repo_root):
            stores[label] = (real, repo_root)
        elif str(real) not in seen:
            seen.add(str(real))
            stores[label] = (real, repo_root)

    src = home / "git" / "src"
    if src.is_dir():
        for host in sorted(src.iterdir()):
            if not host.is_dir():
                continue
            for org in sorted(host.iterdir()):
                if not org.is_dir():
                    continue
                for repo in sorted(org.iterdir()):
                    store = repo / "docs" / "dev" / "tmp"
                    label = (
                        f"{org.name}/{repo.name}"
                        if host.name == "github.com"
                        else f"{host.name}/{org.name}/{repo.name}"
                    )
                    add(label, repo, store)
    add("~/.claude", home / ".claude", home / ".claude" / "docs" / "dev" / "tmp")
    return stores


def resolve_store(path: Path) -> Path:
    """Accept a repo root or its docs/dev/tmp directory, nothing broader."""
    candidate = path / "docs" / "dev" / "tmp"
    if os.path.isdir(candidate) or os.path.islink(candidate):
        return Path(os.path.realpath(candidate))
    store = Path(os.path.realpath(path))
    if store.name == "tmp" and store.parent.name == "dev" and store.parent.parent.name == "docs":
        return store
    raise ValueError(f"{path}: not a repo with docs/dev/tmp or a docs/dev/tmp path")


def resolve_repo_root(path: Path) -> Path:
    """Repo root for a --repo argument, without collapsing a symlinked store."""
    candidate = path / "docs" / "dev" / "tmp"
    if os.path.isdir(candidate) or os.path.islink(candidate):
        return path
    return Path(os.path.abspath(path)).parents[2]


def _live_prd_numbers_from_root(repo_root: Path) -> set[str]:
    prds = repo_root / "docs" / "dev" / "project-management" / "prds"
    live: set[str] = set()
    for bucket in ("backlog", "wip", "hold"):
        directory = prds / bucket
        if not directory.is_dir():
            continue
        for entry in directory.iterdir():
            match = PRD_NUM.search(entry.name)
            if match:
                live.add(match.group(1))
    return live


def live_prd_numbers(store: Path) -> set[str]:
    """Numbers of backlog, wip, and hold PRDs beside this tmp store."""
    return _live_prd_numbers_from_root(store.parents[2])


def is_open_spec(spec: Path) -> bool:
    """Keep evidence until abandonment or a nonempty, fully checked task list."""
    state = spec / ".specflow.json"
    tasks = spec / "tasks.md"
    try:
        if state.is_symlink():
            return True
        if state.exists():
            if not state.is_file():
                return True
            data = json.loads(state.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return True
            if "hold" in data:
                hold = data["hold"]
                return not isinstance(hold, dict) or hold.get("status") != "abandoned"
            artifacts = data.get("artifacts", {})
            if not isinstance(artifacts, dict) or any(
                not isinstance(item, dict) or item.get("status") != "approved"
                for item in artifacts.values()
            ):
                return True
        if not tasks.is_file() or tasks.is_symlink():
            return True
        boxes = TASK_BOX.findall(tasks.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return True  # Unreadable state cannot prove completion.
    return not boxes or any(box not in "xX" for box in boxes)


def open_spec_numbers(repo_root: Path) -> set[str]:
    live = set()
    for root in ("docs/dev/project-management/specs", ".kiro/specs"):
        directory = repo_root / root
        if not directory.is_dir():
            continue
        for spec in directory.iterdir():
            match = re.match(r"^([0-9]{5})-.+", spec.name)
            if match and spec.is_dir() and is_open_spec(spec):
                live.add(match.group(1))
    return live


def is_repo_unit(dirs: list[str], files: list[str]) -> bool:
    """Return whether a directory contains a repository marker."""
    return ".git" in dirs or ".git" in files


def newest_file_mtime(directory: Path) -> float:
    """Return the newest regular-file mtime, or the directory mtime if empty."""
    mtimes = []
    for base, _dirs, files in os.walk(directory, followlinks=False):
        for name in files:
            try:
                entry_stat = (Path(base) / name).lstat()
            except OSError:
                continue
            if S_ISREG(entry_stat.st_mode):
                mtimes.append(entry_stat.st_mtime)
    return max(mtimes, default=directory.stat().st_mtime)


def walk_store(store: Path) -> Iterator[tuple[Path, float]]:
    """Yield relative path and mtime for files, directory symlinks (lstat, never
    followed) and repository units outside .trash."""
    for base, dirs, files in os.walk(store, followlinks=False):
        if Path(base) == store:
            dirs[:] = [name for name in dirs if name != TRASH_DIR]
        elif is_repo_unit(dirs, files):
            yield Path(base).relative_to(store), newest_file_mtime(Path(base))
            dirs[:] = []
            continue
        # os.walk lists directory symlinks in dirs but never descends them.
        links = [name for name in dirs if (Path(base) / name).is_symlink()]
        for name in files + links:
            path = Path(base) / name
            try:
                stat = path.lstat()
            except OSError:
                continue
            yield path.relative_to(store), stat.st_mtime


def classify(rel: Path, mtime: float, live: set[str], now: float, args, *, has_open_specs: bool = False) -> str:
    """Return live-linked, fresh, or stale-temp."""
    # NFC folds a decomposed accent into its letter so the left boundary sees it.
    # ponytail: a combining mark with no precomposed form still slips; add a mark class if one appears.
    tokens = set(PRD_NUM.findall(unicodedata.normalize("NFC", rel.as_posix())))
    # Specflow stores shared proof runs without a spec number.
    if tokens & live or (has_open_specs and not tokens and rel.parts[0] == "specflow"):
        return "live-linked"
    age = (now - mtime) / DAY
    if age < args.min_age_days or age <= args.age_days:
        return "fresh"
    return "stale-temp"


def path_has_unsafe_characters(path: Path) -> str | None:
    """Return a reason if any path component has a tab or any line-break
    character (any `str.splitlines` separator), else None."""
    for part in path.parts:
        if "\t" in part:
            return f"{part!r}: contains a tab"
        if "\n" in part:
            return f"{part!r}: contains a newline"
        if part.splitlines() != [part]:
            return f"{part!r}: contains a line break"
    return None


def trashed_paths(store: Path) -> set[Path]:
    """Every path the manifest records as moved into the trash."""
    manifest = store / TRASH_DIR / "manifest.tsv"
    if not manifest.is_file():
        return set()
    with manifest.open(encoding="utf-8", errors=ANY_BYTES, newline="") as handle:
        rows = (line.split("\t") for line in handle.read().split("\n"))
        return {store / row[3] for row in rows if len(row) >= 4}


def _dedup_dest(batch_root: Path, rel: Path, units: set[Path]) -> Path:
    parts = list(rel.parts)
    for depth, base in enumerate(rel.parts):
        leaf = depth == len(parts) - 1
        number = 1
        while True:
            candidate = batch_root.joinpath(*parts[: depth + 1])
            collision = os.path.lexists(candidate) and (
                leaf or candidate.is_symlink() or not candidate.is_dir()
                or candidate in units
            )
            if not collision:
                break
            number += 1
            parts[depth] = f"{base}-{number}"
    return batch_root.joinpath(*parts)


def trash_file(store: Path, rel: Path, batch: str, units: set[Path] | None = None) -> None:
    units = trashed_paths(store) if units is None else units
    destination = _dedup_dest(store / TRASH_DIR / batch, rel, units)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(store / rel), str(destination))
    manifest = store / TRASH_DIR / "manifest.tsv"
    with manifest.open("a", encoding="utf-8", errors=ANY_BYTES, newline="") as handle:
        handle.write(
            f"{batch}\tstale-temp\tdocs/dev/tmp/{rel.as_posix()}\t"
            f"{destination.relative_to(store).as_posix()}\n"
        )


def prune_empty_dirs(store: Path) -> None:
    directories = []
    for base, dirs, files in os.walk(store, followlinks=False):
        directory = Path(base)
        if directory == store:
            dirs[:] = [name for name in dirs if name != TRASH_DIR]
            continue
        if is_repo_unit(dirs, files):
            dirs[:] = []
            continue
        directories.append(directory)
    for directory in reversed(directories):
        try:
            directory.rmdir()
        except OSError:
            pass


def empty_old_trash(store: Path, now: float, days: float, keep: str | None = None) -> int:
    """Remove batches older than days, never the batch named keep.

    Manifest rows for successfully removed batches are dropped; rows for
    retained batches, malformed historical rows, and rows whose batch
    failed to delete are left untouched.
    """
    trash = store / TRASH_DIR
    if not trash.is_dir():
        return 0
    removed = 0
    removed_batches: set[str] = set()
    for batch in trash.iterdir():
        if not os.path.isdir(batch) or batch.name == keep:
            continue
        try:
            batch_time = time.mktime(time.strptime(batch.name, "%Y-%m-%d"))
        except (ValueError, OverflowError):  # mktime cannot represent year 1
            continue
        if (now - batch_time) / DAY > days:
            try:
                shutil.rmtree(batch)
            except OSError:
                continue
            removed += 1
            removed_batches.add(batch.name)

    if removed_batches:
        manifest = trash / "manifest.tsv"
        if manifest.is_file():
            with manifest.open("r", encoding="utf-8", errors=ANY_BYTES, newline="") as handle:
                text = handle.read()
            lines = text.split("\n")
            if lines and lines[-1] == "":
                lines.pop()
            kept_lines = []
            for line in lines:
                fields = line.split("\t")
                if len(fields) >= 4 and fields[0] in removed_batches:
                    continue
                kept_lines.append(line)
            if len(kept_lines) != len(lines):
                try:
                    text = "".join(f"{line}\n" for line in kept_lines)
                    tmp = manifest.with_name(manifest.name + ".tmp")
                    tmp.write_text(text, encoding="utf-8", errors=ANY_BYTES, newline="")
                    os.replace(tmp, manifest)
                except OSError:
                    pass
    return removed


def process_store(label: str, store: Path, args, now: float, repo_root: Path | None = None) -> Counter:
    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    prds = live_prd_numbers(store) if repo_root is None else _live_prd_numbers_from_root(repo_root)
    specs = open_spec_numbers(store.parents[2] if repo_root is None else repo_root)
    live = prds | specs
    counts: Counter = Counter()
    candidates: list[Path] = []
    refused: list[tuple[Path, str]] = []
    units = trashed_paths(store)
    for rel, mtime in sorted(walk_store(store)):
        rule = classify(rel, mtime, live, now, args, has_open_specs=bool(specs))
        if rule == "stale-temp":
            reason = path_has_unsafe_characters(rel)
            if reason is not None:
                counts["refused-unsafe-path"] += 1
                refused.append((rel, reason))
                continue
        counts[rule] += 1
        if rule == "stale-temp":
            candidates.append(rel)
            if args.apply:
                trash_file(store, rel, batch, units)

    emptied = 0
    if args.apply:
        prune_empty_dirs(store)
        emptied = empty_old_trash(store, now, args.empty_trash_days, keep=batch)
        (store / TRASH_DIR / batch).mkdir(parents=True, exist_ok=True)

    print(
        f"{label}: trash={len(candidates)} live-linked={counts['live-linked']} "
        f"fresh={counts['fresh']} trash-batches-emptied={emptied} "
        f"stale-temp={counts['stale-temp']} refused-unsafe-path={counts['refused-unsafe-path']}"
    )
    if args.verbose:
        for rel in candidates:
            print(f"  stale-temp: {printable(rel.as_posix())}")
        for rel, reason in refused:
            print(f"  refused-unsafe-path: {printable(rel.as_posix())} ({reason})")
    return counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Trash-first cleanup for docs/dev/tmp")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--all", action="store_true")
    scope.add_argument("--repo", action="append", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--min-age-days", type=float, default=3)
    parser.add_argument("--age-days", type=float, default=7)
    parser.add_argument("--empty-trash-days", type=float, default=30)
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    now = time.time()
    if args.all:
        stores = find_stores(Path.home())
    else:
        stores = {}
        for path in args.repo:
            if not path.exists():
                print(f"error: no such path: {path}", file=sys.stderr)
                return 2
            try:
                stores[str(path)] = (resolve_store(path), resolve_repo_root(path))
            except ValueError as error:
                print(f"error: {error}", file=sys.stderr)
                return 2

    batch = time.strftime("%Y-%m-%d", time.localtime(now))
    total = Counter()
    failed = 0
    for label, (store, repo_root) in stores.items():
        refusal = store_refusal(store, repo_root)
        if refusal:
            print(f"{label}: {refusal} {printable(os.path.realpath(store))}")
            continue
        bad_trash = trash_refusal(store, batch)
        if bad_trash:
            token, path = bad_trash
            print(f"{label}: {token} {printable(path)}")
            continue
        try:
            total.update(process_store(label, store, args, now, repo_root=repo_root))
        except OSError as error:
            # One store that cannot be read or written must not stop the others.
            failed += 1
            print(f"{label}: failed {printable(str(error))}")
    mode = "APPLIED" if args.apply else "DRY-RUN (use --apply)"
    print(f"{mode}: trash={total['stale-temp']} across {len(stores)} store(s), failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
