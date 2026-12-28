"""The git calls of the evaluation trees: git's stdout as text or as bytes, and
the change records read out of it.
"""
import subprocess
from collections.abc import Iterator
from pathlib import Path

_GIT_TIMEOUT_S = 120


def _git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    """Git's stdout in `root`, trailing newlines only: porcelain's leading space stays."""
    done = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=True,
        timeout=_GIT_TIMEOUT_S,
        env=env,
    )
    return done.stdout.rstrip("\n")


def _git_bytes(root: Path, *args: str, input: bytes | None = None) -> bytes:
    """Git's stdout in `root`, byte for byte: a patch is not a re-encoded string.

    `input`, when given, is written to git's stdin.
    """
    done = subprocess.run(
        ["git", "-C", str(root), *args],
        input=input,
        capture_output=True,
        check=True,
        timeout=_GIT_TIMEOUT_S,
    )
    return done.stdout


def _changes(tokens: Iterator[str]) -> Iterator[dict]:
    """The records in a `git diff --name-status -z` stream, each status as git wrote it.

    An edit, addition or deletion is `<status> <path>`; a rename or copy is
    `<status> <old> <new>`, filed under the name the tree holds now.
    """
    for status in tokens:
        if status[0] in "RC":
            old_path = next(tokens)
            yield {"status": status, "path": next(tokens), "old_path": old_path}
        else:
            yield {"status": status, "path": next(tokens), "old_path": None}
