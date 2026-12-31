#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mutagen>=1.47,<2"]
# ///
"""Check filenames or apply a complete plan and verify file identities."""

import argparse
import os
import sys
import tempfile
import unicodedata
from pathlib import Path

from music_names import plan_music


def identity(path):
    info = path.lstat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def restore(backups, installed):
    for target, backup in installed.items():
        if target.samefile(backup):
            target.unlink()
    for source, backup in backups.items():
        if not os.path.lexists(source):
            os.link(backup, source)
        elif not source.samefile(backup):
            raise OSError(f"cannot restore over {source}")


def snapshot(paths):
    return {unicodedata.normalize("NFC", str(p)): identity(p) for p in paths}


def apply(plan, rescan):
    expected = {unicodedata.normalize("NFC", str(t)): identity(s) for s, t in plan.items()}
    changes = {s: t for s, t in plan.items() if s != t}
    backups = {}
    installed = {}
    staging = {}
    keep = False
    try:
        for source in changes:
            if source.parent not in staging:
                staging[source.parent] = Path(
                    tempfile.mkdtemp(prefix=".rename-", dir=source.parent)
                )
            backup = staging[source.parent] / source.name
            os.link(source, backup)
            backups[source] = backup
        for source, target in changes.items():
            key = unicodedata.normalize("NFC", str(target))
            if identity(source) != expected[key] or not source.samefile(backups[source]):
                raise OSError(f"source changed {source}")
            source.unlink()
        for source, target in changes.items():
            os.link(backups[source], target)
            installed[target] = backups[source]
        actual = rescan(staging)
        if any(s != t for s, t in actual.items()) or snapshot(actual) != expected:
            raise OSError("verification failed")
    except BaseException:
        keep = True
        try:
            restore(backups, installed)
            keep = False
        except OSError as error:
            raise OSError(f"restore failed, keep backups in {list(staging.values())}") from error
        raise
    finally:
        if not keep:
            for backup in backups.values():
                backup.unlink()
            for directory in staging.values():
                directory.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--level", choices=["album", "artist", "library"], default="album")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    folder = args.folder.expanduser().absolute()

    def scan(staging=None):
        return plan_music(folder, args.level, staging)

    try:
        plan = scan()
        changes = [(s, t) for s, t in plan.items() if s != t]
        for source, target in changes:
            print(f"{str(source)!r} -> {target.name!r}")
        if changes and not args.apply:
            print(f"DRIFT files={len(plan)} changes={len(changes)}")
            return 1
        if changes:
            apply(plan, scan)
        print(f"VERIFIED files={len(plan)} renamed={len(changes)}")
        return 0
    except (ValueError, OSError) as error:
        print(f"INCOMPLETE {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
