"""A helper must stop before it calls a launcher on hold."""

import os
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("skill", "agent", "model"),
    [
        ("sonnet", "claude", "opus"),
        ("codex", "codex", "gpt-5.4"),
        ("gemini", "copilot", "gemini-3.1-pro-preview"),
    ],
)
def test_held_agent_is_not_started(tmp_path: Path, skill: str, agent: str, model: str) -> None:
    check = tmp_path / ".config/herdr-app/bin/agent-off.mjs"
    check.parent.mkdir(parents=True)
    check.write_text('#!/bin/sh\necho "$@" > "$HOME/check"\nexit 75\n')
    check.chmod(0o700)
    for name in (agent, "mise"):
        binary = tmp_path / name
        binary.write_text(
            "#!/bin/sh\n" + ('touch "$HOME/started"\n' if name == agent else "exit 0\n")
        )
        binary.chmod(0o700)
    script = Path(__file__).parents[1] / f"skills/use-{skill}/scripts/{skill}-run.sh"
    result = subprocess.run(
        ["bash", str(script), "-m", model, "review"],
        capture_output=True,
        timeout=10,
        env={
            "HOME": str(tmp_path),
            "PATH": f"{tmp_path}:/bin:/usr/bin",
            "USER": os.environ.get("USER", ""),
        },
    )
    assert not (tmp_path / "started").exists()
    assert result.returncode == 75, result.stderr
    assert (tmp_path / "check").read_text().strip() == f"check {agent} {model}"
