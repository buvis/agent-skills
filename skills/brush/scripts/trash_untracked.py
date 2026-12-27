#!/usr/bin/env python3
"""Move untracked repo debris into docs/dev/tmp/.trash/<date>/ with a manifest.

Same trash and manifest convention as purge-devtmp (date, rule, original,
trash path in .trash/manifest.tsv), so its 30-day empty-trash pass collects
brush moves too. The manifest's fourth field is store-relative (relative to
docs/dev/tmp, e.g. ".trash/<date>/<rel>"), matching purge-devtmp's writer.
Refuses tracked files, project-management records, docs, secrets, paths
outside the repo, and anything fresher than --min-age-days.
Stdout is JSON: "applied" is false for a preview (nothing moved; "moved" then
lists what would move) and true for an --apply run; "moved" and "refused" list
the per-path results.
Restore, from the repo root: mv docs/dev/tmp/<fourth field> <third field>.
New rows use a repo-relative third field. See the purge-devtmp skill for
legacy restore paths and for restoring when the original parent is missing.
"""

from __future__ import annotations

import argparse
import datetime
import fnmatch
import json
import os
import posixpath
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath

PROTECT_SUFFIXES = (".md", ".rst", ".txt", ".adoc")
PROTECT_PREFIXES = ("docs/", "doc/", "docs/dev/project-management/", ".git/")
PROTECT_GLOBS = (".env*", "*.pem", "*.key", "id_rsa*", "id_ed25519*",
                 "readme*", "license*", "changelog*")
OUTWARD_STORES_ENV = "DEVTMP_OUTWARD_STORES"
OUTWARD_REASON = ("refused-outward-store (docs/dev/tmp resolves outside the "
                  "repo; allow it in DEVTMP_OUTWARD_STORES)")
REPO_ROOT_REASON = ("refused-repo-root-store (docs/dev/tmp resolves to a "
                    "directory that holds the repo, or into its .git)")
OUTWARD_TRASH_REASON = ("refused-outward-trash (a docs/dev/tmp/.trash path "
                        "resolves outside docs/dev/tmp)")
UNUSABLE_TRASH_REASON = ("refused-unusable-trash (a docs/dev/tmp/.trash path is "
                         "a link or has the wrong type)")
# Git paths and manifest rows keep file names that are not UTF-8 (possible on
# Linux) byte for byte.
ANY_BYTES = "surrogateescape"


def allowed_outward_roots() -> list[Path]:
    """Real paths of the absolute entries in DEVTMP_OUTWARD_STORES."""
    entries = (os.path.expanduser(e) for e in
               os.environ.get(OUTWARD_STORES_ENV, "").split(os.pathsep) if e)
    return [Path(os.path.realpath(e)) for e in entries if os.path.isabs(e)]


def _store_refusal(root: Path, date: str) -> str | None:
    """Why no path may be trashed into root/docs/dev/tmp, else None.

    The reason ends with the path that caused it.
    """
    store = Path(os.path.realpath(root / "docs/dev/tmp"))
    root = Path(os.path.realpath(root))
    git = root / ".git"
    # samefile, not path text: a link can spell .git as .GIT on a
    # case-insensitive disk. os.path.exists, not Path.exists: before Python
    # 3.14 that raises on an over-long or unreadable link target.
    exists = os.path.exists
    holds_repo = exists(store) and any(
        p.samefile(store) for p in (root, *root.parents))
    in_git = exists(git) and any(
        exists(p) and p.samefile(git) for p in (store, *store.parents))
    if holds_repo or in_git:
        return f"{REPO_ROOT_REASON}: {store}"
    if not any(store.is_relative_to(r)
               for r in (root, *allowed_outward_roots())):
        return f"{OUTWARD_REASON}: {store}"
    trash = store / ".trash"
    entries = ((trash, os.path.isdir), (trash / date, os.path.isdir),
               (trash / "manifest.tsv", os.path.isfile),
               (trash / "manifest.tsv.tmp", os.path.isfile))
    for entry, _usable in entries:
        real = os.path.realpath(entry)
        if not Path(real).is_relative_to(store):
            return f"{OUTWARD_TRASH_REASON}: {real}"
    # A link inside the store is unsafe too: purge-devtmp deletes a batch that
    # leads to an expired one, and a manifest row would land in a live file.
    for entry, usable in entries:
        moved = Path(os.path.realpath(entry)) != entry
        if moved or (os.path.lexists(entry) and not usable(entry)):
            return f"{UNUSABLE_TRASH_REASON}: {entry}"
    return None


def repo_root(start: Path) -> Path:
    p = subprocess.run(["git", "-C", str(start), "rev-parse",
                        "--show-toplevel"],
                       capture_output=True, text=True, timeout=15)
    if p.returncode != 0:
        raise SystemExit(f"not a git work-tree: {p.stderr.strip()}")
    return Path(p.stdout.strip())


def load_tracked(root: Path) -> set[str]:
    p = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                       capture_output=True, encoding="utf-8",
                       errors=ANY_BYTES, timeout=30)
    if p.returncode != 0:
        raise SystemExit(f"git ls-files failed: {p.stderr.strip()}")
    return set(filter(None, p.stdout.split("\0")))


def newest_mtime(p: Path) -> float:
    if p.is_symlink():
        return p.lstat().st_mtime
    if p.is_file():
        return p.stat().st_mtime
    times = [f.stat().st_mtime for f in p.rglob("*") if f.is_file()]
    return max(times, default=p.stat().st_mtime)


def as_git_rel(root: Path, path: Path) -> str:
    """`path` relative to `root` in Git's slash-form representation.

    On Windows a native separator becomes "/", matching `git ls-files` and the
    "docs/", "docs/dev/project-management/", ".git/" prefixes. On POSIX the components are
    returned untouched, so a backslash that is an ordinary filename character
    stays one.
    """
    return path.relative_to(root).as_posix()


def normalise_rel(rel: str) -> str:
    """`rel` collapsed to slash form with "." and ".." segments resolved."""
    text = rel.replace("\\", "/") if os.name == "nt" else rel
    return posixpath.normpath(text)


def tracked_veto_paths(tracked: set[str]) -> set[str]:
    """Index tracked paths and the directories that contain them."""
    paths = set()
    for entry in tracked:
        path = PurePosixPath(entry.casefold())
        paths.add(path.as_posix())
        paths.update(parent.as_posix() for parent in path.parents)
    return paths


def _static_veto(rel: str, tracked_paths: set[str]) -> str | None:
    folded = rel.casefold()
    if folded in tracked_paths:
        return "tracked (use git rm via a reviewed commit instead)"
    if (folded + "/").startswith(PROTECT_PREFIXES):
        return "protected path (docs/dev/project-management, docs, .git)"
    if PurePosixPath(folded).suffix in PROTECT_SUFFIXES:
        return "documentation suffix - never auto-trashed"
    if any(fnmatch.fnmatchcase(PurePosixPath(folded).name, g)
           for g in PROTECT_GLOBS):
        return "protected name"
    return None


def veto_reason(rel: str, p: Path, tracked_paths: set[str],
                min_age_days: int) -> str | None:
    rel = normalise_rel(rel)
    if rel == ".":
        return "repository root"
    if "\t" in rel or rel.splitlines() != [rel]:
        return "refused-unsafe-path (tab or line break in manifest path)"
    if not os.path.lexists(p):
        return "missing"
    reason = _static_veto(rel, tracked_paths)
    if reason:
        return reason
    if p.is_dir() and not p.is_symlink():
        for f in p.rglob("*"):
            if f.is_file():
                child_rel = f"{rel}/{f.relative_to(p).as_posix()}"
                reason = _static_veto(child_rel, tracked_paths)
                if reason:
                    return reason
    age = (datetime.datetime.now().timestamp() - newest_mtime(p)) / 86400
    if age < min_age_days:
        return f"too fresh ({age:.1f}d < {min_age_days}d)"
    return None


def trashed_paths(store: Path) -> set[Path]:
    """Every path the manifest records as moved into the trash."""
    manifest = store / ".trash/manifest.tsv"
    if not manifest.is_file():
        return set()
    with manifest.open(encoding="utf-8", errors=ANY_BYTES, newline="") as fh:
        rows = (line.split("\t") for line in fh.read().split("\n"))
        return {store / row[3] for row in rows if len(row) >= 4}


def trash_dest(root: Path, rel: str, date: str) -> Path:
    """Where `rel` would land under root/docs/dev/tmp/.trash/<date>/.

    Reuse ordinary parent directories; skip links, occupied leaf names and
    directories that an earlier move trashed whole.
    Preview and apply each check the trash names that exist at the time.
    """
    parts = Path(rel).parts
    if not parts:
        raise ValueError("the repository root has no trash destination")
    ts = int(datetime.datetime.now().timestamp())
    store = root / "docs/dev/tmp"
    units = trashed_paths(store)
    dest = store / ".trash" / date
    for depth, part in enumerate(parts):
        base = candidate = dest / part
        leaf = depth == len(parts) - 1
        attempt = 1
        while os.path.lexists(candidate) and (
            leaf or candidate.is_symlink() or not candidate.is_dir()
            or candidate in units
        ):
            suffix = f".dup{ts}" if attempt == 1 else f".dup{ts}-{attempt}"
            candidate = base.with_name(f"{part}{suffix}")
            attempt += 1
        dest = candidate
    return dest


def relocate(root: Path, rel: str, date: str) -> str:
    dest = trash_dest(root, rel, date)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(root / rel), str(dest))
    return dest.relative_to(root).as_posix()


def note_manifest(root: Path, date: str, rule: str, rel: str,
                  trash_rel: str) -> None:
    manifest = root / "docs/dev/tmp/.trash/manifest.tsv"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    store_rel = trash_rel.removeprefix("docs/dev/tmp/")
    with manifest.open("a", encoding="utf-8", errors=ANY_BYTES,
                       newline="") as fh:
        fh.write(f"{date}\t{rule}\t{rel}\t{store_rel}\n")


def manifest_rule(value: str) -> str:
    if "\t" in value or value.splitlines() != [value]:
        raise argparse.ArgumentTypeError("tab or line break in --rule")
    return value


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--rule", default="brush-junk", type=manifest_rule)
    ap.add_argument("--min-age-days", type=int, default=3)
    ap.add_argument("--apply", action="store_true",
                    help="move files to .trash (default: dry-run)")
    ap.add_argument("paths", nargs="+", help="paths to trash: absolute paths inside the repo, or "
                    "paths relative to the repo root")
    args = ap.parse_args()

    # Untested: root's .resolve() matches p's, for Windows 8.3 short names.
    root = repo_root(Path(args.repo).resolve()).resolve()
    tracked_paths = tracked_veto_paths(load_tracked(root))
    date = datetime.date.today().isoformat()
    moved, refused = [], []
    refusal = _store_refusal(root, date)
    for raw in args.paths:
        if refusal:
            refused.append({"path": raw, "reason": refusal})
            continue
        cand = Path(raw)
        joined = cand if cand.is_absolute() else root / cand
        if joined.name in ("", ".."):
            p = joined.resolve()
        else:
            p = joined.parent.resolve() / joined.name
        if not p.is_relative_to(root):
            refused.append({"path": raw, "reason": "outside repo"})
            continue
        rel = as_git_rel(root, p)
        reason = veto_reason(rel, p, tracked_paths, args.min_age_days)
        if reason:
            refused.append({"path": rel, "reason": reason})
            continue
        if args.apply:
            trash_rel = relocate(root, rel, date)
            note_manifest(root, date, args.rule, rel, trash_rel)
        else:
            trash_rel = trash_dest(root, rel, date).relative_to(root).as_posix()
        moved.append({"path": rel, "trash": trash_rel})
    if not args.apply:
        print("DRY-RUN (use --apply)", file=sys.stderr)
    print(json.dumps({"applied": args.apply, "moved": moved,
                      "refused": refused}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
