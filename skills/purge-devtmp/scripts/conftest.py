"""Shared fixtures for the purge-devtmp test modules."""

import time

import pytest


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch):
    """One `now` per test, so a run that crosses midnight cannot change the batch name."""
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)
