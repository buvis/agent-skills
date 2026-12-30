"""A helper must stop before it calls a launcher on hold."""

import os
import subprocess
from pathlib import Path

import pytest


def write_stub(path: Path, body: str) -> None:
    path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8", newline="\n")
    path.chmod(0o700)


def run_launcher(home: Path, skill: str, *args: str) -> subprocess.CompletedProcess:
    # Windows' system bash starts WSL. Use Git Bash and let it spell its own POSIX paths.
    env = {"USER": "tester"}
    bash = "bash"
    if os.name == "nt":
        bash = str(Path(os.environ["PROGRAMFILES"]) / "Git/bin/bash.exe")
        env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    script = Path(__file__).parents[1] / f"skills/use-{skill}/scripts/{skill}-run.sh"
    setup = 'export HOME="$PWD" PATH="$PWD:/bin:/usr/bin"; exec /bin/bash "$@"'
    return subprocess.run(
        [bash, "-c", setup, "bash", script.as_posix(), *args],
        cwd=home,
        env=env,
        capture_output=True,
        timeout=10,
    )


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
    write_stub(check, 'echo "$@" > "$HOME/check"\nexit 75')
    write_stub(tmp_path / agent, 'touch "$HOME/started"')
    write_stub(tmp_path / "mise", "exit 0")
    result = run_launcher(tmp_path, skill, "-m", model, "review")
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
        write_stub(path, body)
    run_launcher(tmp_path, skill, "review").check_returncode()
    assert (tmp_path / "check").read_text().strip() == f"check {agent} {pair.split()[0]}"
    assert flags in (tmp_path / "launch").read_text()
    if skill == "codex":
        run_launcher(
            tmp_path, skill, "-m", "chosen", "--effort", "high", "review"
        ).check_returncode()
        launched = (tmp_path / "launch").read_text()
        assert "chosen" in launched and "high" in launched and pair.split()[0] not in launched
        assert (tmp_path / "check").read_text().strip() == f"check {agent} chosen"
