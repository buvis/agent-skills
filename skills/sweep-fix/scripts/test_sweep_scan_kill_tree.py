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
_REAL_KILL = os.kill


def _spawn(argv):
    return subprocess.Popen(argv, start_new_session=True)


def _reap(proc):
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=5)


def _spawn_dead_sleeper():
    """A sleeper killed with the real os.kill but not yet reaped."""
    proc = _spawn(_SLEEPER)
    _REAL_KILL(proc.pid, signal.SIGKILL)
    return proc


def _poll_failing_once(proc):
    real_poll = proc.poll
    failures = iter([OSError("poll failed")])

    def _poll():
        error = next(failures, None)
        if error is not None:
            raise error
        return real_poll()

    return _poll


@pytest.fixture
def killpg_calls(monkeypatch):
    calls = []
    monkeypatch.setattr(sweep.os, "killpg", lambda pgid, sig: calls.append((pgid, sig)))
    return calls


@pytest.fixture
def kill_calls(monkeypatch):
    """Record os.kill; forward only single-process signals (pid > 0)."""
    calls = []

    def _record(pid, sig):
        calls.append((pid, sig))
        if pid > 0:
            _REAL_KILL(pid, sig)

    monkeypatch.setattr(sweep.os, "kill", _record)
    return calls


@_POSIX_ONLY
def test_kill_tree_never_signals_the_group_of_a_reaped_process(killpg_calls, kill_calls):
    procs = [_spawn_dead_sleeper(), _spawn_dead_sleeper()]
    for proc in procs:
        proc.wait(timeout=5)

    for proc in procs:
        sweep._kill_tree(proc)

    assert killpg_calls == []
    assert kill_calls == []


@_POSIX_ONLY
@pytest.mark.skipif(not hasattr(os, "waitid"), reason="os.waitid unavailable")
def test_kill_tree_does_not_signal_an_exited_but_unreaped_process(killpg_calls, kill_calls):
    proc = _spawn_dead_sleeper()
    try:
        # Wait for the exit without reaping, so only poll() can see it.
        os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOWAIT)

        sweep._kill_tree(proc)

        assert killpg_calls == []
        assert kill_calls == []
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
def test_kill_tree_stops_signalling_the_group_once_the_process_is_reaped(killpg_calls):
    proc = _spawn(_SLEEPER)
    try:
        sweep._kill_tree(proc)
        proc.wait(timeout=5)

        sweep._kill_tree(proc)

        assert killpg_calls == [(proc.pid, signal.SIGKILL)]
    finally:
        _reap(proc)


@_POSIX_ONLY
@pytest.mark.parametrize("error", [ProcessLookupError, PermissionError, OSError])
def test_kill_tree_swallows_a_killpg_failure_and_still_kills_the_process(monkeypatch, error):
    def _fail(pgid, sig):
        raise error(pgid)

    monkeypatch.setattr(sweep.os, "killpg", _fail)
    proc = _spawn(_SLEEPER)
    try:
        sweep._kill_tree(proc)

        assert proc.wait(timeout=5) == -signal.SIGKILL
    finally:
        _reap(proc)


@_POSIX_ONLY
def test_kill_tree_does_not_raise_or_signal_when_poll_fails(monkeypatch, killpg_calls, kill_calls):
    proc = _spawn(_SLEEPER)
    # Fail once: the R22 gate sees the error, the proc.kill() fallback still works.
    monkeypatch.setattr(proc, "poll", _poll_failing_once(proc))
    try:
        sweep._kill_tree(proc)

        assert killpg_calls == []
        assert proc.wait(timeout=5) == -signal.SIGKILL
        assert [pid for pid, _ in kill_calls if pid <= 0] == []
    finally:
        monkeypatch.undo()
        _reap(proc)
