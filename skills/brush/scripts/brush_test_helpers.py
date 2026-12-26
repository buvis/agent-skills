"""Shared helpers for the brush test modules."""

from __future__ import annotations

import datetime
import json
import os
import subprocess
import time
from pathlib import Path

import pytest

import collect_facts as cf
import trash_untracked as tu


OLD = time.time() - 10 * 86400


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True, text=True)


FROZEN_DATE = "2026-01-02"


class _FrozenDate(datetime.date):
    """`date.today()` pinned, so a run crossing midnight cannot flake."""

    @classmethod
    def today(cls) -> datetime.date:
        return cls.fromisoformat(FROZEN_DATE)


def _old_file(repo: Path, rel: str, text: str = "j") -> Path:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    os.utime(p, (OLD, OLD))
    return p


def _run_main(repo: Path, monkeypatch: pytest.MonkeyPatch,
              capsys: pytest.CaptureFixture[str],
              *argv: str) -> tuple[dict, str]:
    monkeypatch.setattr(
        "sys.argv", ["trash_untracked.py", "--repo", str(repo), *argv])
    monkeypatch.setattr(tu.datetime, "date", _FrozenDate)
    assert tu.main() == 0
    cap = capsys.readouterr()
    return json.loads(cap.out), cap.err


def _expected_trash(repo: Path, rel: str) -> str:
    root = repo.resolve()
    return tu.trash_dest(root, rel, FROZEN_DATE).relative_to(root).as_posix()


def _fake_gh_run(monkeypatch: pytest.MonkeyPatch, *, rc: int = 0,
                 stdout: str = "[]",
                 side_effect: Exception | None = None) -> None:
    """Replace cf.subprocess.run with a fake `gh pr list` seam.

    Non-`gh` commands (git, pgrep, ...) fall through to the real
    subprocess.run so the rest of collect_facts keeps working normally.
    """
    real = cf.subprocess.run

    def fake(cmd, *a, **kw):
        if cmd[0] == "gh":
            if side_effect is not None:
                raise side_effect
            return subprocess.CompletedProcess(cmd, rc, stdout=stdout,
                                               stderr="")
        return real(cmd, *a, **kw)

    monkeypatch.setattr(cf.subprocess, "run", fake)
    monkeypatch.setattr(cf.shutil, "which", lambda name: "/usr/bin/gh"
                        if name == "gh" else None)


def _collect(repo: Path, monkeypatch: pytest.MonkeyPatch,
            capsys: pytest.CaptureFixture[str]) -> dict:
    """Run collect_facts.main() in-process so the gh seam monkeypatch applies."""
    monkeypatch.setattr(
        "sys.argv", ["collect_facts.py", "--repo", str(repo), "--fast"])
    cf.main()
    return json.loads(capsys.readouterr().out)


def _commit(repo: Path, name: str) -> None:
    (repo / name).write_text(name)
    _git(repo, "add", name)
    _git(repo, "commit", "-qm", name)


def _push_branch(repo: Path, branch: str, commit: bool) -> None:
    _git(repo, "checkout", "-q", "-b", branch)
    if commit:
        _commit(repo, f"{branch}.txt")
    _git(repo, "push", "-q", "origin", branch)
    _git(repo, "checkout", "-q", "master")
