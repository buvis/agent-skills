"""Read-only preflight for one interactive gate of the installed Autopilot."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path("docs/dev/project-management")
STATE = PROJECT / "autopilot/state.json"
REGISTRY = Path(
    os.getenv("_AUTOPILOT_PLUGINS_JSON") or Path.home() / ".claude/plugins/installed_plugins.json"
)
TESTED = "0.10."
STATUS_KEYS = [
    "prd",
    "phase",
    "next_phase",
    "cycle",
    "rework_cap",
    "lane_effective",
    "tasks_completed",
    "tasks_total",
    "pause_reason",
    "cap_pause_reason",
    "stall_reason",
    "stall_op",
]


def require_project() -> None:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=10
    )
    if result.returncode or Path(result.stdout.rstrip("\n")).resolve() != Path.cwd():
        raise ValueError("run from the target Git worktree root")
    if STATE.resolve() != Path.cwd() / STATE:
        raise ValueError("refusing redirected Autopilot state")
    if Path(".autopilot/controller").exists():
        raise ValueError("use the controller that owns .autopilot/controller")


def registered_root() -> Path:
    if not REGISTRY.is_file():
        raise ValueError(f"missing {REGISTRY}, set _AUTOPILOT_SKILL_ROOT")
    entries = json.loads(REGISTRY.read_text(encoding="utf-8"))["plugins"]
    roots = {
        Path(item["installPath"]) / "skills/run-autopilot"
        for name, installs in entries.items()
        if name.split("@")[0] == "autopilot"
        for item in installs
        if item.get("scope") == "user"
    }
    if len(roots) != 1:
        raise ValueError("set _AUTOPILOT_SKILL_ROOT to one trusted Autopilot runtime")
    return roots.pop()


def require_tested(root: Path) -> None:
    """This helper reads private runtime symbols, so an unknown release stops here."""
    manifest = root.parents[1] / ".claude-plugin/plugin.json"
    version = str(json.loads(manifest.read_text(encoding="utf-8"))["version"])
    if not version.startswith(TESTED):
        raise ValueError(f"untested Autopilot runtime {version}, this skill supports {TESTED}x")


def locate_runtime() -> Path:
    override = os.getenv("_AUTOPILOT_SKILL_ROOT")
    root = Path(override).expanduser() if override else registered_root()
    if not root.is_absolute():
        raise ValueError("Autopilot runtime path must be absolute")
    root = root.resolve()
    require_tested(root)
    for file in (
        root / "SKILL.md",
        root / "cli/__init__.py",
        root / "cli/__main__.py",
        root / "scripts/statectl.py",
        root.parent / "work/scripts/render_prompt.py",
        root.parent / "review-blindly/references/rubric.md",
        *(root / f"references/phase-{gate}.md" for gate in ("build", "review", "done")),
        root / "references/recovery.md",
        *(
            root.parent / skill / "SKILL.md"
            for skill in (
                "design-solution",
                "plan-tasks",
                "work",
                "review-work-completion",
                "review-blindly",
                "fast-track",
            )
        ),
    ):
        if not file.is_file():
            raise ValueError(f"incomplete Autopilot runtime: missing {file}")
    sys.path.insert(0, str(root))
    from cli import review_stage

    for name in ("alice", "blake", "bob", "eve"):
        if not review_stage.preflight_persona(name):
            raise ValueError(f"missing or invalid Autopilot persona: {name}")
    return root


def read_state() -> dict:
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict) or not data.get("phase"):
        raise ValueError(f"missing phase in {STATE}")
    return data


def check_state(data: dict) -> None:
    from cli import loop_gates, schema, transitions

    try:
        schema.validate(data)
    except schema.SchemaError as error:
        raise ValueError(str(error)) from error
    version = schema.version_status(data)
    if version in ("future", "invalid"):
        raise ValueError(f"{version} schema_version in {STATE}")
    # Some releases route legacy phases to review but cannot commit its exit.
    if data.get("phase") in ("blind", "doubt"):
        try:
            for outcome in ("rework", "converged"):
                transitions.next_phase(data["phase"], outcome)
        except transitions.UnknownTransition as error:
            raise ValueError(
                f"installed runtime cannot transition legacy state: {error}"
            ) from error
    if data.get("repo_root") and Path(data["repo_root"]).resolve() != Path.cwd():
        raise ValueError("state belongs to another worktree")
    registry = Path(os.getenv("_AUTOPILOT_LOOPS_DIR") or loop_gates.DEFAULT_LOOPS_DIR)
    owner = os.getenv("_AUTOPILOT_LOOP") or loop_gates.live_wrapper_pid(Path.cwd(), registry)
    if owner:
        raise ValueError(f"active Autopilot loop {owner}")
    # The aegis and warden pin guards a loop; those hooks do not run on this host.
    tasks = data.get("tasks", [])
    completed = sum(task["status"] == "completed" for task in tasks)
    if data.get("tasks_total", len(tasks)) != len(tasks) or (
        data.get("tasks_completed", completed) != completed
    ):
        raise ValueError("task counts disagree with the task list")


def completed_prds(data: dict) -> list[str]:
    return [
        row if isinstance(row, str) else row["filename"]
        for row in data.get("batch", {}).get("completed_prds", [])
    ]


def resolve_prd(data: dict, target: str, phase: str) -> Path:
    from cli import selection

    prds = PROJECT / "prds"
    active = data.get("prd")
    if active and (Path(active).name != active or not selection.selectable([active])):
        raise ValueError("invalid active PRD basename")
    # more_prds and stall reset the tasks but deliberately retain the last filename.
    # A new batch has no completed_prds yet, so the PRD's folder decides.
    if (
        phase == "build"
        and active
        and not data.get("tasks")
        and any((prds / folder / active).is_file() for folder in ("done", "hold"))
        and not any((prds / folder / active).is_file() for folder in ("wip", "backlog"))
    ):
        active = None
    if not active and (phase != "build" or data.get("tasks")):
        raise ValueError("state lacks its PRD")
    name = active if target == "resume" else target
    if not name or Path(name).name != name or not selection.selectable([name]):
        raise ValueError("specify one numbered PRD basename, e.g. 00042-export.md")
    if active and active != name:
        raise ValueError(f"active PRD is {active}, refusing to switch to {name}")
    folders = {
        "build": ("wip", "backlog"),
        "review": ("wip",),
        "paused": ("wip",),
        "done": ("wip", "done"),
    }[phase]
    matches = [prds / folder / name for folder in folders if (prds / folder / name).is_file()]
    if len(matches) != 1 or matches[0].resolve() != Path.cwd() / matches[0]:
        raise ValueError(f"expected exactly one local {name} in {' or '.join(folders)}")
    if data.get("tasks") and matches[0].parent.name == "backlog":
        raise ValueError("the PRD with active tasks is missing from wip")
    return matches[0]


def finalize_target(data: dict, prd: Path) -> str:
    """Avoid replaying complete-prd, which appends a record on each call."""
    closed = completed_prds(data).count(prd.name)
    moved = prd.parent.name == "done"
    if closed > 1 or (closed and not moved):
        raise ValueError("inconsistent completed PRD record")
    if not closed:
        if not data.get("tasks") or any(t["status"] != "completed" for t in data["tasks"]):
            raise ValueError("missing completed tasks before complete-prd")
        return "complete-prd" if moved else "verified move"
    return "tasks-clear" if data.get("tasks") else "defer and report"


def render_blind(prd: Path) -> str:
    """Give Blake only the specification, persona, rubric and output format."""
    from cli import review_stage

    with tempfile.TemporaryDirectory() as work:
        output = Path(work) / "blind.md"
        result = subprocess.run(
            [
                sys.executable,
                "-IB",
                str(review_stage.RENDER_SCRIPT),
                str(review_stage.AGENTS_DIR / "blake.md"),
                "--out",
                str(output),
                "--set-file",
                f"PRD={prd}",
                "--set-file",
                f"RUBRIC={review_stage.BLIND_RUBRIC}",
                "--set",
                f"OUTPUT_FORMAT={review_stage._output_format('blake')}",
            ],
            stdout=subprocess.DEVNULL,
            timeout=30,
        )
        if result.returncode:
            raise ValueError("blind prompt rendering failed")
        return output.read_text(encoding="utf-8")


def check_review(data: dict, prd: Path, *, rework: bool = False) -> None:
    from cli import gate

    cycle = data.get("cycle", 1)
    review = PROJECT / "reviews" / f"{prd.stem}-review-{cycle}.md"
    padded = review.with_name(f"{prd.stem}-review-{cycle:02d}.md")
    if not review.exists() and padded.exists():
        review = padded  # The runtime reads both names, in this order.
    text = review.read_text(encoding="utf-8")
    match = gate.FRONTMATTER_REVIEWERS_RE.search(text)
    roster = {name.strip() for name in match[1].split(",")} if match else set()
    if not roster.intersection({"alice", "fanout"}):
        raise ValueError("missing consensus reviewer")
    lane = data.get("lane_effective", "full")
    if lane != "solo" and not {"blake", "bob"} <= roster:
        raise ValueError("missing blind or doubt reviewer")
    if lane == "fast-track" and "eve" not in roster:
        raise ValueError("missing fast-track reviewer: eve")
    gap = gate.check(text, sorted(roster), require_codex_guard=True)
    if gap or (not rework and gate.CONSTRAINT_UNMET_RE.search(text)):
        raise ValueError(gap or "doubt-roster constraint unmet")
    if lane == "full":
        # A rework attempt in this cycle happened after this cycle's review.
        count = sum(
            any(
                a.get("implementor") == "codex" and a.get("review_cycle") != cycle
                for a in task.get("attempts", [])
            )
            for task in data.get("tasks", [])
        )
        fired = gate.FIRED_GUARD_RE.search(text)
        # After complete-prd and tasks-clear only the recorded guard remains.
        if data.get("tasks") and (int(fired[1]) if fired else 0) != count:
            raise ValueError("Codex guard disagrees with the reviewed task attempts")
        if f"{review.resolve()}::decision-gate" not in data.get("applied_review_batches", []):
            raise ValueError("review-close missing for this cycle")
        for lens in ("consensus", "blind", "doubt"):
            if data.get("review_lenses", {}).get(lens) != "done":
                raise ValueError(f"incomplete review lens: {lens}")
        rules = {
            row["rule_id"]
            for row in data.get("doubts_rubric_verdicts", [])
            if row.get("verdict") in ("pass", "fail")
        }
        if not {f"D{i}" for i in range(1, 6)} <= rules:
            raise ValueError("incomplete doubt rubric")


def check_handoff(data: dict, prd: Path, outcome: str) -> dict:
    from cli import transitions

    try:
        candidate = transitions.apply(data, outcome)
    except transitions.UnknownTransition as error:
        raise ValueError(str(error)) from error
    if outcome == "lane_reviewed" and data.get("lane_effective") not in ("solo", "fast-track"):
        raise ValueError("full lane needs a fresh review session")
    if not data.get("tasks") or any(t["status"] != "completed" for t in data["tasks"]):
        raise ValueError("handoff requires a completed task list")
    if outcome == "rework" and data.get("cycle", 1) >= data["rework_cap"]:
        raise ValueError("rework cap reached")
    if outcome != "tasks_done":
        check_review(data, prd, rework=outcome == "rework")
    return {"checked": outcome, "next_phase": candidate["next_phase"]}


def resolve_phase(data: dict, target: str) -> str:
    from cli import loop_decision, resume

    for marker in ("state-write-failed", "pause-requested", "park-requested"):
        if (STATE.parent / marker).exists():
            raise ValueError(f"resolve {marker} before taking over")
    if (
        data.get("phase") == "paused"
        and data.get("cap_pause_reason")
        and not any(data.get(key) for key in ("stall_op", "stall_reason", "pause_reason"))
    ):
        return "paused"
    pause = loop_decision.pause_detail(data)
    if data.get("stall_op") or data.get("stall_reason") or data.get("cap_pause_reason") or pause:
        raise ValueError(f"interactive recovery required: {pause or resume.resume_target(data)}")
    phase = data.get("phase", "build")
    if phase == "done" and data.get("next_phase") == "":
        # An interactive batch end keeps this state. The driver rolls the batch
        # over after `enter` stops with batch_init.
        if target == "resume":
            raise ValueError("batch drained, name the next PRD")
        return "build"
    if phase in ("blind", "doubt"):
        phase = "review"
    if data.get("next_phase", phase) != phase:
        raise ValueError("phase and next_phase disagree")
    return phase


def prepare(target: str, outcome: str | None, blind: bool) -> dict | str:
    require_project()
    data = read_state()
    if target == "status":
        if outcome or blind:
            raise ValueError("status takes no options")
        return {k: data[k] for k in STATUS_KEYS if k in data} or {"status": "no state"}
    root = locate_runtime()
    check_state(data)
    from cli import custody, resume

    phase = resolve_phase(data, target)
    prd = resolve_prd(data, target, phase)
    if blind:
        if phase != "review":
            raise ValueError("blind prompt requested outside review")
        return render_blind(prd)
    if outcome:
        return check_handoff(data, prd, outcome)
    if phase == "done":
        if "review" not in data.get("phases_completed", []):
            raise ValueError("missing review convergence marker")
        check_review(data, prd)
    try:
        pending = len(custody.pending(STATE.parent))
    except custody.CustodyError as error:
        raise ValueError(str(error)) from error
    cli = [sys.executable, "-IB", str(root / "cli/__main__.py")]
    gate = "recovery.md" if phase == "paused" else f"phase-{phase}.md"
    result = {
        "phase": phase,
        # No host hook stops a push of a range that holds an open CRITICAL.
        "custody_pending": pending,
        "prd": str(prd),
        "state": str(STATE),
        "core": str(root / "SKILL.md"),
        "gate": str(root / "references" / gate),
        "autopilot": shlex.join(cli),
        "statectl": shlex.join(
            [sys.executable, "-IB", str(root / "scripts/statectl.py"), str(STATE)]
        ),
        "plugin_root": str(root.parents[1]),
    }
    if phase == "done":
        result["resume_target"] = finalize_target(data, prd)
    elif data and data["phase"] != "done":
        result["resume_target"] = resume.resume_target(data)
    if phase == "build":
        result["enter"] = shlex.join([*cli, "enter", "--state", str(STATE), "--prd", prd.name])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="status, resume or one PRD basename")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--blind", action="store_true", help="print only Blake's prompt")
    mode.add_argument("--check", choices=("tasks_done", "rework", "converged", "lane_reviewed"))
    args = parser.parse_args()
    try:
        result = prepare(args.target, args.check, args.blind)
        print(result if isinstance(result, str) else json.dumps(result, indent=2))
    except (
        ImportError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        IndexError,
        subprocess.SubprocessError,
    ) as error:
        sys.exit(f"drive-autopilot: {error}")
