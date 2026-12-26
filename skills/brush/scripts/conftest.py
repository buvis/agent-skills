"""Shared fixtures for the brush test modules."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from brush_test_helpers import _git


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "r"
    r.mkdir()
    _git(r, "init", "-q", "-b", "master")
    _git(r, "config", "user.email", "t@t")
    _git(r, "config", "user.name", "t")
    # Background maintenance drops lock files under .git while a test snapshots the tree.
    _git(r, "config", "maintenance.auto", "false")
    (r / "tracked.log").write_text("x")
    _git(r, "add", "tracked.log")
    _git(r, "commit", "-qm", "init")
    return r


@pytest.fixture()
def origin_repo(repo: Path, tmp_path: Path) -> Path:
    """`repo` with master pushed to a bare `origin`."""
    bare = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True,
                   capture_output=True)
    _git(repo, "remote", "add", "origin", str(bare))
    _git(repo, "push", "-q", "origin", "master")
    return repo
