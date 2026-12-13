"""Run the skill's shipped --selftest scripts under pytest (fixtures are authored)."""

from pathlib import Path
import subprocess
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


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
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("usage: check_trust.py")
    assert "--selftest" in result.stdout
    assert "not a directory" not in result.stdout + result.stderr


def test_check_trust_without_a_directory_is_a_usage_error():
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "check_trust.py")],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2
    assert "usage: check_trust.py" in result.stderr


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
