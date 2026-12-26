"""Run the skill's shipped --selftest scripts under pytest (fixtures are authored)."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
# Python 3.14+ colours argparse output when FORCE_COLOR is set; pin it off.
PLAIN = {**os.environ, "PYTHON_COLORS": "0"}
USAGE_ERROR = "give exactly one of <output_dir> or --selftest"


@pytest.mark.parametrize("name", ['check_review.py', 'check_trust.py'])
def test_selftest_passes(name):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / name), "--selftest"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("layout", ["empty", "research_notes_only"])
def test_check_trust_rejects_a_directory_without_documentation_files(tmp_path, layout):
    if layout == "research_notes_only":
        (tmp_path / "research").mkdir()
        (tmp_path / "research" / "notes.md").write_text("Status: COMPLETE\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), str(tmp_path)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr == f"no documentation files found in {tmp_path}\n"


def test_check_trust_rejection_echoes_the_directory_argument_verbatim(tmp_path):
    arg = f"{tmp_path}/"
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), arg],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert result.stderr == f"no documentation files found in {arg}\n"


def test_check_trust_still_audits_a_directory_with_one_documentation_file(tmp_path):
    (tmp_path / "README.md").write_text("# Solution\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), str(tmp_path)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "Checked 1 doc files" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_check_trust_help_prints_usage_and_exits_zero(flag):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), flag],
        capture_output=True, text=True, check=False, env=PLAIN,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("usage: check_trust.py")
    assert "--selftest" in result.stdout
    # An indented docstring line: pins description=__doc__ and the raw formatter.
    assert "    python3 check_trust.py --selftest\n" in result.stdout
    assert "not a directory" not in result.stdout + result.stderr


@pytest.mark.parametrize("with_directory", [False, True], ids=["neither", "both"])
def test_check_trust_needs_exactly_one_of_directory_or_selftest(tmp_path, with_directory):
    args = ["--selftest", str(tmp_path)] if with_directory else []
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), *args],
        capture_output=True, text=True, check=False, env=PLAIN,
    )
    assert result.returncode == 2
    assert "usage: check_trust.py" in result.stderr
    assert USAGE_ERROR in result.stderr


def test_check_trust_rejects_an_abbreviated_option():
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py"), "--s"],
        capture_output=True, text=True, check=False, env=PLAIN,
    )
    assert result.returncode == 2
    assert "unrecognized arguments: --s" in result.stderr


def test_check_trust_fails_loudly_without_document_skill(tmp_path):
    scripts = tmp_path / "skills" / "review-abap-solution-documentation" / "scripts"
    scripts.mkdir(parents=True)
    copy = scripts / "check_trust.py"
    copy.write_text((SCRIPTS / "check_trust.py").read_text(encoding="utf-8"), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", str(copy), "--selftest"],
        capture_output=True, text=True, check=False,
        # USERPROFILE is what Path.home() reads on Windows.
        env={"HOME": str(tmp_path), "USERPROFILE": str(tmp_path), "PATH": ""},
    )
    assert result.returncode != 0
    assert "document-abap-solution" in result.stderr


def run_check_review(*args, cwd=None):
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_review.py"), *args],
        capture_output=True, text=True, check=False, env=PLAIN, cwd=cwd,
    )


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_check_review_help_prints_usage_and_exits_zero(flag):
    result = run_check_review(flag)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("usage: check_review.py")
    assert "--selftest" in result.stdout
    # An indented docstring line: pins description=__doc__ and the raw formatter.
    assert "    python3 check_review.py --selftest\n" in result.stdout
    assert "not a directory" not in result.stdout + result.stderr
    assert result.stderr == ""


@pytest.mark.parametrize("other", ["--selftest", "missing-dir", "."])
def test_check_review_help_skips_directory_check_and_validation(tmp_path, other):
    result = run_check_review(other, "--help", cwd=tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("usage: check_review.py")
    for ran in ("not a directory", "REVIEW-CHECK", "selftest OK"):
        assert ran not in result.stdout + result.stderr


@pytest.mark.parametrize("with_directory", [False, True], ids=["neither", "both"])
def test_check_review_needs_exactly_one_of_directory_or_selftest(tmp_path, with_directory):
    args = ["--selftest", str(tmp_path)] if with_directory else []
    result = run_check_review(*args)
    assert result.returncode == 2
    assert result.stdout == ""
    assert "usage: check_review.py" in result.stderr
    assert USAGE_ERROR in result.stderr


@pytest.mark.parametrize("option", ["--self", "--selftests", "--verbose"])
def test_check_review_rejects_unknown_and_abbreviated_options(option):
    result = run_check_review(option)
    assert result.returncode == 2
    assert result.stdout == ""
    assert "usage: check_review.py" in result.stderr
    assert f"unrecognized arguments: {option}" in result.stderr


def test_check_review_selftest_still_runs_and_exits_zero():
    result = run_check_review("--selftest")
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == "selftest OK\n"


@pytest.mark.parametrize("name", ["missing-dir", "help"])
def test_check_review_reports_a_missing_directory_on_stdout(tmp_path, name):
    result = run_check_review(name, cwd=tmp_path)
    assert result.returncode == 2
    assert result.stdout == f"not a directory: {name}\n"
    assert result.stderr == ""


def test_check_review_real_run_keeps_report_and_exit_codes(tmp_path):
    # "selftest" without dashes is a directory, not the flag.
    package = tmp_path / "selftest"
    package.mkdir()
    failing = run_check_review("selftest", cwd=tmp_path)
    assert failing.returncode == 1
    assert failing.stdout.startswith("REVIEW-CHECK selftest\n")
    assert "  FAIL  review-report.md exists -- missing from disk\n" in failing.stdout
    assert "1 checks, 1 FAIL -> REPORT INCOMPLETE\n" in failing.stdout

    report = runpy.run_path(str(SCRIPTS / "check_review.py"))["PASSING_REPORT"]
    (package / "review-report.md").write_text(report, encoding="utf-8")
    passing = run_check_review("selftest", cwd=tmp_path)
    assert passing.returncode == 0, passing.stdout + passing.stderr
    assert "  PASS  review-report.md exists\n" in passing.stdout
    assert "0 FAIL -> OK\n" in passing.stdout
