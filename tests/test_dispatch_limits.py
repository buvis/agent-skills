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


@pytest.mark.parametrize(
    ("skill", "agent", "role", "pair", "flags"),
    [
        ("codex", "codex", "helper.codex", "gpt-current medium", "-m gpt-current --effort medium"),
        (
            "codex",
            "copilot",
            "helper.copilot",
            "gpt-safe low",
            "--model gpt-safe --reasoning-effort low",
        ),
        ("gemini", "copilot", "helper.gemini", "gemini-next medium", "--model gemini-next"),
        (
            "sonnet",
            "claude",
            "helper.sonnet",
            "sonnet-next high",
            "--model sonnet-next --effort high",
        ),
    ],
)
def test_shared_pair_is_checked_and_launched(
    tmp_path: Path, skill: str, agent: str, role: str, pair: str, flags: str
) -> None:
    tools = tmp_path / ".config/herdr-app/bin"
    tools.mkdir(parents=True)
    for path, body in [
        (tools / "agent-model.mjs", f'test "$1" = "{role}" || exit 3\necho "{pair}"'),
        (tools / "agent-off.mjs", 'echo "$@" > "$HOME/check"'),
        (tmp_path / agent, 'echo "$@" > "$HOME/launch"'),
    ]:
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o700)
    script = Path(__file__).parents[1] / f"skills/use-{skill}/scripts/{skill}-run.sh"
    env = {"HOME": str(tmp_path), "PATH": f"{tmp_path}:/bin:/usr/bin", "USER": "tester"}
    subprocess.run(["bash", str(script), "review"], check=True, env=env, timeout=10)
    assert (tmp_path / "check").read_text().strip() == f"check {agent} {pair.split()[0]}"
    assert flags in (tmp_path / "launch").read_text()
    if skill == "codex":
        subprocess.run(
            ["bash", str(script), "-m", "chosen", "--effort", "high", "review"],
            check=True,
            env=env,
            timeout=10,
        )
        launched = (tmp_path / "launch").read_text()
        assert "chosen" in launched and "high" in launched and pair.split()[0] not in launched
        assert (tmp_path / "check").read_text().strip() == f"check {agent} chosen"
