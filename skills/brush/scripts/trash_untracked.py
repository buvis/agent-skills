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
The third field is repo-relative in rows from both brush and purge-devtmp.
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


def allowed_outward_roots() -> list[Path]:
    """Real paths of the absolute entries in DEVTMP_OUTWARD_STORES."""
    entries = (os.path.expanduser(e) for e in
               os.environ.get(OUTWARD_STORES_ENV, "").split(os.pathsep) if e)
    return [Path(os.path.realpath(e)) for e in entries if os.path.isabs(e)]


def is_refused_outward_store(store: Path, repo_root: Path) -> bool:
    """True when the store resolves outside the repo and no allowed root holds it."""
    real = Path(os.path.realpath(store))
    if real.is_relative_to(os.path.realpath(repo_root)):
        return False
    return not any(real.is_relative_to(r) for r in allowed_outward_roots())


def repo_root(start: Path) -> Path:
    p = subprocess.run(["git", "-C", str(start), "rev-parse",
                        "--show-toplevel"],
                       capture_output=True, text=True, timeout=15)
    if p.returncode != 0:
        raise SystemExit(f"not a git work-tree: {p.stderr.strip()}")
    return Path(p.stdout.strip())


def load_tracked(root: Path) -> set[str]:
    p = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                       capture_output=True, text=True, timeout=30)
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


def _static_veto(rel: str, tracked: set[str]) -> str | None:
    folded = rel.lower()
    if any(t.lower() == folded or t.lower().startswith(folded + "/")
           for t in tracked):
        return "tracked (use git rm via a reviewed commit instead)"
    if (folded + "/").startswith(PROTECT_PREFIXES):
        return "protected path (docs/dev/project-management, docs, .git)"
    if PurePosixPath(folded).suffix in PROTECT_SUFFIXES:
        return "documentation suffix - never auto-trashed"
    if any(fnmatch.fnmatch(PurePosixPath(rel).name.lower(), g)
           for g in PROTECT_GLOBS):
        return "protected name"
    return None


def veto_reason(rel: str, p: Path, tracked: set[str],
                min_age_days: int) -> str | None:
    rel = normalise_rel(rel)
    if not os.path.lexists(p):
        return "missing"
    reason = _static_veto(rel, tracked)
    if reason:
        return reason
    if p.is_dir() and not p.is_symlink():
        for f in p.rglob("*"):
            if f.is_file():
                child_rel = f"{rel}/{f.relative_to(p).as_posix()}"
                reason = _static_veto(child_rel, tracked)
                if reason:
                    return reason
    age = (datetime.datetime.now().timestamp() - newest_mtime(p)) / 86400
    if age < min_age_days:
        return f"too fresh ({age:.1f}d < {min_age_days}d)"
    return None


def trash_dest(root: Path, rel: str, date: str) -> Path:
    """Where `rel` would land under root/docs/dev/tmp/.trash/<date>/.

    Reads only `os.path.lexists` for the `.dup<ts>` suffix. A file created at
    the destination between a preview and the apply run changes the answer.
    """
    ts = int(datetime.datetime.now().timestamp())
    dest = root / "docs/dev/tmp/.trash" / date
    *parents, leaf = Path(rel).parts
    for part in parents:
        dest = dest / part
        if os.path.lexists(dest) and (dest.is_symlink() or not dest.is_dir()):
            dest = dest.with_name(f"{dest.name}.dup{ts}")
    dest = dest / leaf
    if os.path.lexists(dest):
        dest = dest.with_name(f"{dest.name}.dup{ts}")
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
    with manifest.open("a", encoding="utf-8") as fh:
        fh.write(f"{date}\t{rule}\t{rel}\t{store_rel}\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--rule", default="brush-junk")
    ap.add_argument("--min-age-days", type=int, default=3)
    ap.add_argument("--apply", action="store_true",
                    help="move files to .trash (default: dry-run)")
    ap.add_argument("paths", nargs="+", help="paths to trash: absolute paths inside the repo, or "
                    "paths relative to the repo root")
    args = ap.parse_args()

    # Untested: root's .resolve() matches p's, for Windows 8.3 short names.
    root = repo_root(Path(args.repo).resolve()).resolve()
    tracked = load_tracked(root)
    date = datetime.date.today().isoformat()
    moved, refused = [], []
    outward = is_refused_outward_store(root / "docs/dev/tmp", root)
    for raw in args.paths:
        if outward:
            refused.append({"path": raw, "reason": OUTWARD_REASON})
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
        reason = veto_reason(rel, p, tracked, args.min_age_days)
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
