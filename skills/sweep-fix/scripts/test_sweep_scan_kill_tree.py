"""Tests for sweep.py: _kill_tree never signals a reaped process group (R22)."""
import os
import signal
import subprocess
import sys

import pytest

import sweep

_POSIX_ONLY = pytest.mark.skipif(
    os.name == "nt", reason="os.killpg and process groups are POSIX only"
)

_SLEEPER = [sys.executable, "-c", "import time; time.sleep(30)"]
_QUICK = [sys.executable, "-c", "pass"]


def _spawn(argv):
    return subprocess.Popen(argv, start_new_session=True)


def _reap(proc):
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=5)


@pytest.fixture
def killpg_calls(monkeypatch):
    calls = []
    monkeypatch.setattr(sweep.os, "killpg", lambda pgid, sig: calls.append((pgid, sig)))
    return calls


@_POSIX_ONLY
def test_kill_tree_never_signals_the_group_of_a_reaped_process(killpg_calls):
    procs = [_spawn(_QUICK), _spawn(_QUICK)]
    for proc in procs:
        proc.wait(timeout=5)

    for proc in procs:
        sweep._kill_tree(proc)

    assert killpg_calls == []


@_POSIX_ONLY
def test_kill_tree_does_not_signal_an_exited_but_unreaped_process(killpg_calls):
    proc = _spawn(_QUICK)
    try:
        # Wait for the exit without reaping, so only poll() can see it.
        os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOWAIT)

        sweep._kill_tree(proc)

        assert killpg_calls == []
    finally:
        _reap(proc)


@_POSIX_ONLY
def test_kill_tree_signals_the_group_of_each_live_process_with_sigkill(killpg_calls):
    procs = [_spawn(_SLEEPER), _spawn(_SLEEPER)]
    try:
        for proc in procs:
            sweep._kill_tree(proc)

        assert killpg_calls == [(procs[0].pid, signal.SIGKILL), (procs[1].pid, signal.SIGKILL)]
        assert procs[0].pid != procs[1].pid
    finally:
        for proc in procs:
            _reap(proc)


@_POSIX_ONLY
def test_kill_tree_swallows_a_killpg_failure_and_still_kills_the_process(monkeypatch):
    def _fail(pgid, sig):
        raise ProcessLookupError(pgid)

    monkeypatch.setattr(sweep.os, "killpg", _fail)
    proc = _spawn(_SLEEPER)
    try:
        sweep._kill_tree(proc)

        assert proc.wait(timeout=5) == -signal.SIGKILL
    finally:
        _reap(proc)


@_POSIX_ONLY
def test_kill_tree_does_not_raise_or_signal_when_poll_fails(monkeypatch, killpg_calls):
    proc = _spawn(_SLEEPER)

    def _broken_poll():
        raise OSError("poll failed")

    monkeypatch.setattr(proc, "poll", _broken_poll)
    try:
        sweep._kill_tree(proc)

        assert killpg_calls == []
    finally:
        monkeypatch.undo()
        _reap(proc)
