"""Cross-host checks in disposable Git projects. Never run a live batch."""

from __future__ import annotations

import json
import os
import runpy
import shlex
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/prepare.py"
PROJECT = Path("docs/dev/project-management")
STATE = PROJECT / "autopilot/state.json"
NAME = "00042-export.md"
BUILD = {"phase": "build", "next_phase": "build", "prd": NAME}


def find_installed_runtime() -> str | None:
    """Let the default gate exercise a tested user installation, when one exists."""
    helper = runpy.run_path(str(SCRIPT))
    try:
        root = helper["registered_root"]().resolve()
        helper["require_tested"](root)
    except (OSError, ValueError, KeyError):
        return None
    return str(root)


RUNTIME = os.getenv("_AUTOPILOT_SKILL_ROOT") or find_installed_runtime()
SPEC = "---\nlane: full\ncatchup: skip\ndesign: skip\n---\n# RAW_SPEC"


def write_file(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


@pytest.fixture
def project(tmp_path, monkeypatch, isolate_home):
    isolate_home(tmp_path)
    monkeypatch.chdir(tmp_path)
    for key in list(os.environ):
        if key.startswith(("_AUTOPILOT_", "GIT_")):
            monkeypatch.delenv(key)
    subprocess.run(["git", "init", "--quiet"], check=True)
    write_file(PROJECT / "prds/wip" / NAME, "# Export\n")
    return runpy.run_path(str(SCRIPT))


def run(*args, ok=True):
    result = subprocess.run(args, text=True, capture_output=True, timeout=30)
    assert (result.returncode == 0) == ok, (result.stdout, result.stderr)
    return result.stdout if ok else result.stderr


def prepare(*args, ok=True):
    before = STATE.read_bytes() if STATE.exists() else None
    output = run(sys.executable, "-IB", SCRIPT, *args, ok=ok)
    assert (STATE.read_bytes() if STATE.exists() else None) == before
    return output


def test_status_needs_no_runtime_and_never_bootstraps(project):
    assert json.loads(prepare("status")) == {"status": "no state"}
    assert not STATE.parent.exists()
    write_file(STATE, json.dumps({**BUILD, "phase": "paused", "next_phase": "paused"}))
    assert json.loads(prepare("status"))["phase"] == "paused"
    assert "installed_plugins" in prepare("resume", ok=False)


@pytest.mark.parametrize("contents", ["{", "[]", "{}"])
def test_corrupt_state_is_never_treated_as_fresh(project, contents):
    write_file(STATE, contents)
    assert prepare(NAME, ok=False)
    assert not Path(str(STATE) + ".bak").exists()


def test_never_attaches_to_an_ancestor_or_another_controller(project, monkeypatch):
    Path("nested").mkdir()
    with monkeypatch.context() as context:
        context.chdir("nested")
        assert "root" in prepare(NAME, ok=False)
    Path(".autopilot/controller").mkdir(parents=True)
    assert "controller" in prepare(NAME, ok=False)


def test_user_install_required_even_if_project_registered_a_plugin(project):
    entry = {"scope": "project", "installPath": str(Path.cwd())}
    write_file(project["REGISTRY"], json.dumps({"plugins": {"autopilot@example": [entry]}}))
    assert "trusted" in prepare(NAME, ok=False)


@pytest.fixture
def routes(project, monkeypatch):
    api = SimpleNamespace(
        selection=SimpleNamespace(selectable=lambda names: names),
        loop_decision=SimpleNamespace(pause_detail=lambda data: data.get("pause_reason")),
        resume=SimpleNamespace(resume_target=lambda data: "stall recovery"),
    )
    monkeypatch.setitem(sys.modules, "cli", api)
    return project


def test_resume_cannot_replace_the_active_prd_or_escape_its_directory(routes):
    resolve = routes["resolve_prd"]
    assert resolve(BUILD, "resume", "build") == PROJECT / "prds/wip" / NAME
    with pytest.raises(ValueError, match="refusing to switch"):
        resolve(BUILD, "00043-import.md", "build")
    with pytest.raises(ValueError, match="basename"):
        resolve({}, "../hold/00042-export.md", "build")
    write_file(PROJECT / "prds/backlog" / NAME, "duplicate")
    with pytest.raises(ValueError, match="exactly one"):
        resolve(BUILD, "resume", "build")


def test_completed_name_survives_more_prds_but_cannot_be_resumed(routes):
    previous = "00041-preview.md"
    write_file(PROJECT / "prds/done" / previous, "completed")
    data = {**BUILD, "prd": previous, "batch": {"completed_prds": [{"filename": previous}]}}
    resolve = routes["resolve_prd"]
    assert resolve(data, NAME, "build").name == NAME
    with pytest.raises(ValueError, match="basename"):
        resolve(data, "resume", "build")


@pytest.mark.parametrize("folder", ["done", "hold"])
def test_finished_or_stalled_prd_never_blocks_the_next_one(routes, folder):
    previous = "00041-preview.md"
    write_file(PROJECT / "prds" / folder / previous, "left the build")
    data = {**BUILD, "prd": previous, "batch": {"completed_prds": []}}
    resolve = routes["resolve_prd"]
    assert resolve(data, NAME, "build").name == NAME
    with pytest.raises(ValueError, match="refusing to switch"):
        resolve({**data, "tasks": [{"id": "1", "status": "pending"}]}, NAME, "build")
    write_file(PROJECT / "prds/wip" / previous, "still active")
    with pytest.raises(ValueError, match="refusing to switch"):
        resolve(data, NAME, "build")


@pytest.mark.parametrize("legacy", ["blind", "doubt"])
def test_legacy_lenses_resume_in_review(routes, legacy):
    assert routes["resolve_phase"]({"phase": legacy}, "resume") == "review"


@pytest.mark.parametrize("marker", ["pause-requested", "state-write-failed", "park-requested"])
def test_never_consumes_operator_or_recovery_markers(routes, marker):
    write_file(STATE.parent / marker, "stop")
    with pytest.raises(ValueError, match=marker):
        routes["resolve_phase"](BUILD, "resume")
    assert (STATE.parent / marker).read_text() == "stop"


@pytest.mark.parametrize(
    "fields",
    [
        {"phase": "done", "next_phase": ""},
        {"phase": "review", "next_phase": "done"},
        {"pause_reason": "operator stop"},
        {"stall_op": {"prd": NAME}},
    ],
)
def test_unfinished_recovery_or_drained_state_cannot_enter_build(routes, fields):
    with pytest.raises(ValueError):
        routes["resolve_phase"]({**BUILD, **fields}, "resume")


def test_closed_batch_admits_only_a_named_next_prd(routes):
    closed = {**BUILD, "phase": "done", "next_phase": ""}
    assert routes["resolve_phase"](closed, "00043-import.md") == "build"
    with pytest.raises(ValueError, match="name the next PRD"):
        routes["resolve_phase"](closed, "resume")


def test_untested_runtime_release_is_refused_by_version(project, monkeypatch):
    root = Path.cwd() / "pack/skills/run-autopilot"
    root.mkdir(parents=True)
    write_file(Path("pack/.claude-plugin/plugin.json"), '{"version": "0.11.0"}')
    monkeypatch.setenv("_AUTOPILOT_SKILL_ROOT", str(root))
    assert "untested Autopilot runtime 0.11.0" in prepare(NAME, ok=False)


@pytest.fixture
def runtime(project, monkeypatch):
    if not RUNTIME:
        pytest.skip("no tested Autopilot runtime installed, set _AUTOPILOT_SKILL_ROOT")
    monkeypatch.setenv("_AUTOPILOT_SKILL_ROOT", RUNTIME)
    write_file(PROJECT / "prds/wip" / NAME, SPEC)
    return json.loads(prepare(NAME))


def start_build(runtime):
    enter = shlex.split(runtime["enter"])
    ctl = shlex.split(runtime["statectl"])
    assert json.loads(run(*enter))["stop"] == "batch_init"
    run(*ctl, "set", "batch", '{"id":"202601010000","completed_prds":[]}')
    assert json.loads(run(*enter))["stop"] is None
    write_file(Path("task.json"), '{"name":"Implement export"}')
    run(*ctl, "task-add", "task.json")
    assert "task 1" in json.loads(prepare("resume"))["resume_target"]
    assert "completed" in prepare(NAME, "--check", "tasks_done", ok=False)
    run(*ctl, "task-start", "1")
    write_file(Path("attempt.json"), '{"attempt":1,"outcome":"completed","implementor":"claude"}')
    run(*ctl, "task-done", "1", "attempt.json")
    run(*ctl, "set", "cycle", "1")
    assert json.loads(prepare(NAME, "--check", "tasks_done"))["next_phase"] == "review"
    run(*shlex.split(runtime["autopilot"]), "phase-done", "--outcome", "tasks_done")


@pytest.mark.parametrize("cycle", ["1", "01"])
def test_real_cli_round_trip_and_blind_input_isolation(runtime, cycle):
    assert not (Path.home() / ".config").exists()
    assert "outside review" in prepare(NAME, "--blind", ok=False)
    start_build(runtime)
    review = json.loads(prepare("resume"))
    assert review["phase"] == "review" and "enter" not in review
    run(*shlex.split(runtime["statectl"]), "set", "contract_card", '"PRIVATE_PLAN"')
    for key in ("design", "diff", "tests", "prior-findings"):
        write_file(Path(f"docs/dev/tmp/{key}.md"), f"PRIVATE_{key}")
    blind = prepare("resume", "--blind")
    assert "RAW_SPEC" in blind and "B1:" in blind and "Blake" in blind
    assert "PRIVATE_" not in blind and str(Path.cwd()) not in blind
    assert "review-1.md" in prepare(NAME, "--check", "converged", ok=False)
    path = PROJECT / "reviews" / f"00042-export-review-{cycle}.md"
    write_file(path, "reviewers: alice,bob\n")
    assert "blind" in prepare(NAME, "--check", "converged", ok=False)
    write_file(path, REVIEW)
    assert "review-close" in prepare(NAME, "--check", "converged", ok=False)
    write_file(Path("findings.json"), "[]")
    cli = shlex.split(review["autopilot"])
    run(
        *cli,
        "review-close",
        "--state",
        review["state"],
        "--require-codex-guard",
        "--review-file",
        path,
        "--batch-id",
        "decision-gate",
        "--findings",
        "findings.json",
    )
    assert json.loads(prepare(NAME, "--check", "converged"))["next_phase"] == "done"
    run(*cli, "phase-done", "--outcome", "converged")
    assert json.loads(prepare("resume"))["phase"] == "done"
    done = PROJECT / "prds/done" / NAME
    (PROJECT / "prds/wip" / NAME).rename(done)
    assert json.loads(prepare("resume"))["resume_target"] == "complete-prd"
    ctl = shlex.split(runtime["statectl"])
    run(*ctl, "complete-prd", NAME)
    assert json.loads(prepare("resume"))["resume_target"] == "tasks-clear"
    run(*ctl, "tasks-clear")
    assert json.loads(prepare("resume"))["resume_target"] == "defer and report"
    run(*cli, "phase-done", "--outcome", "drained")
    assert "name the next PRD" in prepare("resume", ok=False)
    upcoming = "00043-import.md"
    write_file(PROJECT / "prds/backlog" / upcoming, SPEC)
    entry = json.loads(prepare(upcoming))
    assert entry["phase"] == "build" and "resume_target" not in entry
    enter = shlex.split(entry["enter"])
    stopped = json.loads(run(*enter))
    assert (stopped["stop"], stopped["batch"]) == ("batch_init", "closed")
    run(*ctl, "set", "batch", '{"id":"202601020000","completed_prds":[]}')
    # A session may end at any point of the rollover.
    assert "enter" in json.loads(prepare(upcoming))
    # 0.10 reads the minted batch as closed until the phase leaves done.
    assert json.loads(run(*enter))["stop"] == "batch_init"
    run(*cli, "phase-done", "--outcome", "more_prds")
    assert "enter" in json.loads(prepare(upcoming))
    assert json.loads(run(*enter))["stop"] is None
    resumed = json.loads(prepare("resume"))
    assert resumed["phase"] == "build" and resumed["prd"].endswith(upcoming)


def test_real_stall_to_hold_admits_the_next_prd(runtime):
    start_build(runtime)
    cli = shlex.split(runtime["autopilot"])
    run(*cli, "stall", "--prd", NAME, "--site", "escalation_exhausted", "--detail", "stuck")
    assert (PROJECT / "prds/hold" / NAME).is_file()
    upcoming = "00043-import.md"
    write_file(PROJECT / "prds/backlog" / upcoming, SPEC)
    entry = json.loads(prepare(upcoming))
    assert json.loads(run(*shlex.split(entry["enter"])))["stop"] is None


def test_real_cap_pause_leads_to_the_recovery_handler(runtime):
    start_build(runtime)
    ctl = shlex.split(runtime["statectl"])
    run(*ctl, "set", "cap_pause_reason", '{"cycle":2,"cap":2,"unresolved_findings":[]}')
    run(*ctl, "set", "phase", '"paused"')
    run(*ctl, "set", "next_phase", '"paused"')
    paused = json.loads(prepare("resume"))
    assert paused["phase"] == "paused" and "enter" not in paused
    assert "## Cap-Pause Resume Handler" in Path(paused["gate"]).read_text(encoding="utf-8")
    assert "cap-pause" in paused["resume_target"]
    assert "refusing to switch" in prepare("00043-import.md", ok=False)
    assert prepare(NAME, "--check", "converged", ok=False)
    run(*ctl, "set", "pause_reason", '{"site":"reviewer_fail","detail":"no reviewer"}')
    assert "no reviewer" in prepare("resume", ok=False)
    run(*ctl, "del", "pause_reason")
    run(*ctl, "del", "cap_pause_reason")
    run(*ctl, "set", "phase", '"review"')
    run(*ctl, "set", "next_phase", '"review"')
    assert json.loads(prepare("resume"))["phase"] == "review"


def test_real_stall_abandons_a_capped_prd_and_admits_the_next_one(runtime):
    start_build(runtime)
    ctl = shlex.split(runtime["statectl"])
    run(*ctl, "set", "cap_pause_reason", '{"cycle":2,"cap":2,"unresolved_findings":[]}')
    run(*ctl, "set", "phase", '"paused"')
    run(*ctl, "set", "next_phase", '"paused"')
    cli = shlex.split(json.loads(prepare("resume"))["autopilot"])
    site = "escalation_exhausted"
    run(*cli, "stall", "--prd", NAME, "--site", site, "--detail", "abandoned at the review cap")
    assert (PROJECT / "prds/hold" / NAME).is_file()
    upcoming = "00043-import.md"
    write_file(PROJECT / "prds/backlog" / upcoming, SPEC)
    entry = json.loads(prepare(upcoming))
    assert json.loads(run(*shlex.split(entry["enter"])))["stop"] is None


def test_real_pending_custody_is_reported_and_unreadable_custody_stops(runtime):
    assert runtime["custody_pending"] == 0
    marker = STATE.parent / "critical-on-master"
    write_file(marker, '{"entries": [{"op_id": "x"}]}')
    assert json.loads(prepare(NAME))["custody_pending"] == 1
    write_file(marker, "{")
    assert "custody marker unreadable" in prepare(NAME, ok=False)


REVIEW = """---
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
---
codex_rung_guard: not fired
## Alice
No issues.
## Blake
No issues.
## Bob
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass
Verdict: converged
Tests: 1 passed, 0 failed, 0 skipped
"""


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("schema_version", 1000000, "future"),
        ("repo_root", "/other/worktree", "another worktree"),
        ("tasks_completed", 1, "counts"),
        ("phase", "paused", "recovery"),
    ],
)
def test_real_preflight_refuses_incompatible_state(runtime, field, value, reason):
    write_file(STATE, json.dumps({**BUILD, field: value}))
    assert reason in prepare(NAME, ok=False)


@pytest.mark.parametrize("legacy", ["blind", "doubt"])
def test_legacy_phase_needs_a_runtime_that_can_finish_it(runtime, legacy):
    write_file(STATE, json.dumps({"phase": legacy, "prd": NAME}))
    assert "cannot transition" in prepare("resume", ok=False)


def test_no_takeover_when_inside_a_loop(runtime, monkeypatch):
    monkeypatch.setenv("_AUTOPILOT_LOOP", "281")
    assert "active Autopilot loop 281" in prepare(NAME, ok=False)


def test_installed_user_runtime_resolves_without_an_override(project, runtime, monkeypatch):
    entry = {"scope": "user", "installPath": runtime["plugin_root"]}
    write_file(project["REGISTRY"], json.dumps({"plugins": {"autopilot@example": [entry]}}))
    monkeypatch.delenv("_AUTOPILOT_SKILL_ROOT")
    assert json.loads(prepare(NAME))["core"] == runtime["core"]


def test_real_early_close_needs_completed_tasks_and_the_selected_lane(runtime):
    task = {"id": "1", "status": "pending"}
    state = {**BUILD, "lane_effective": "solo", "tasks": [task]}
    write_file(STATE, json.dumps(state))
    path = PROJECT / "reviews" / "00042-export-review-1.md"
    write_file(path, REVIEW.replace("alice,blake,bob", "alice"))
    assert "completed" in prepare(NAME, "--check", "lane_reviewed", ok=False)
    complete = {**state, "tasks": [{**task, "status": "completed"}]}
    write_file(STATE, json.dumps(complete))
    assert json.loads(prepare(NAME, "--check", "lane_reviewed"))["next_phase"] == "done"
    write_file(STATE, json.dumps({**complete, "lane_effective": "full"}))
    assert "fresh review" in prepare(NAME, "--check", "lane_reviewed", ok=False)
    write_file(STATE, json.dumps({**complete, "lane_effective": "fast-track"}))
    write_file(path, REVIEW)
    assert "eve" in prepare(NAME, "--check", "lane_reviewed", ok=False)
    assert "outside review" in prepare(NAME, "--blind", ok=False)


def test_real_rework_checks_current_cycle_guard_and_cap(runtime):
    start_build(runtime)
    path = PROJECT / "reviews" / "00042-export-review-1.md"
    write_file(path, REVIEW)
    write_file(Path("findings.json"), "[]")
    cli = shlex.split(runtime["autopilot"])
    run(
        *cli,
        "review-close",
        "--state",
        STATE,
        "--review-file",
        path,
        "--batch-id",
        "decision-gate",
        "--findings",
        "findings.json",
    )
    ctl = shlex.split(runtime["statectl"])
    run(*ctl, "set", "rework_cap", "1")
    assert "cap reached" in prepare(NAME, "--check", "rework", ok=False)
    run(*ctl, "set", "rework_cap", "2")
    run(*ctl, "set", "tasks[0].attempts[0].implementor", '"codex"')
    assert "Codex" in prepare(NAME, "--check", "rework", ok=False)
    write_file(
        path, REVIEW.replace("not fired", "fired (1 codex-implemented task(s)); constraint UNMET")
    )
    assert "constraint unmet" in prepare(NAME, "--check", "converged", ok=False)
    assert json.loads(prepare(NAME, "--check", "rework"))["next_phase"] == "review"
    write_file(
        path,
        REVIEW.replace(
            "not fired",
            "fired (1 codex-implemented task(s)); eve unavailable, doubt lens fell back to claude",
        ),
    )
    assert json.loads(prepare(NAME, "--check", "rework"))["next_phase"] == "review"
    run(*cli, "phase-done", "--outcome", "rework")
    assert "cycle 2" in json.loads(prepare("resume"))["resume_target"]
    assert "review-2.md" in prepare(NAME, "--check", "converged", ok=False)
