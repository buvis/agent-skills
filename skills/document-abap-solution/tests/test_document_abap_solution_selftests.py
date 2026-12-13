"""Run the skill's shipped --selftest scripts under pytest (fixtures are authored)."""

from pathlib import Path
import subprocess
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@pytest.mark.parametrize("name", ['check_run.py'])
def test_selftest_passes(name):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / name), "--selftest"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_check_run_help_prints_usage_and_exits_zero(flag):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_run.py"), flag],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("usage: check_run.py")
    assert "--research-only" in result.stdout
    assert "--selftest" in result.stdout
    assert "not a directory" not in result.stdout + result.stderr


def test_check_run_without_a_directory_is_a_usage_error():
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_run.py")],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert "usage: check_run.py" in result.stderr


@pytest.mark.parametrize("order", ["flag_first", "directory_first"])
def test_check_run_accepts_research_only_before_or_after_the_directory(tmp_path, order):
    args = ["--research-only", str(tmp_path)]
    if order == "directory_first":
        args.reverse()
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_run.py"), *args],
        capture_output=True, text=True, check=False,
    )
    assert "SELF-CHECK (research-only)" in result.stdout, result.stdout + result.stderr


def test_check_run_extracts_identifiers_with_the_shared_helper(monkeypatch):
    # PRD 00175: one home for the identifier regexes. A local redefinition in
    # check_run.py would shadow the import and drift from check_trust.py.
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import abap_idents
    import check_run

    assert check_run.custom_idents is abap_idents.custom_idents
    assert not hasattr(check_run, "_ident_pattern")
