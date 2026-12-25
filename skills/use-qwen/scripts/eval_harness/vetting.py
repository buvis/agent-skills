"""The checks a vet runs on a sealed task: warmup, baseline, canonical, side_effects,
coverage, necessity.

Every check runs on a fresh clone of the task's template that is gone when the
vet returns, and holds the bundle's one gate marker under its own label while it
runs, so no check overlaps another caller's gate. The warmup list shares one
budget: each segment gets what the earlier ones left of the gate bound. `attempt.vet`
is the entry point; this module never imports it.
"""
import hashlib
import itertools
import os
import re
import shlex
import tempfile
import time
from pathlib import Path

from eval_harness import records, runner, trees
from eval_harness.spec import Spec

PROJECT_SETUP = "uv sync"
UV_BYPASS_FLAGS = ("--no-project", "--isolated", "--no-sync", "--no-install-project",
                   "--active", "--no-config", "--script", "--gui-script", "--project",
                   "--directory", "--only-dev", "--only-group", "--no-workspace")
UV_BYPASS_ENV = ("UV_NO_PROJECT", "UV_ISOLATED", "UV_NO_SYNC", "UV_NO_CONFIG", "UV_PROJECT",
                 "UV_WORKING_DIR")
_PROJECT_TABLE = re.compile(r"\s*\[\s*project\s*\]\s*(#.*)?")


def is_uv_project(clone: Path) -> bool:
    """True when the clone root has uv.lock, or a pyproject.toml with a [project] table."""
    if (clone / "uv.lock").is_file():
        return True
    try:
        text = (clone / "pyproject.toml").read_text(encoding="utf-8")
    except FileNotFoundError:
        return False
    except OSError:
        return True  # an unreadable pyproject.toml counts as a project: fail closed
    return any(_PROJECT_TABLE.fullmatch(line) for line in text.splitlines())


def _basename(token: str) -> str:
    return re.split(r"[/\\]", token)[-1]


def _uv_verb(tokens: list[str]) -> str | None:
    """Recognize a direct project command, skipping assignments and known uv options."""
    index = 1 if tokens and _basename(tokens[0]) == "env" else 0
    while index < len(tokens) and re.match(r"[A-Za-z_][A-Za-z_0-9]*=", tokens[index]):
        index += 1
    if index == len(tokens) or _basename(tokens[index]) not in ("uv", "uv.exe"):
        return None
    index += 1
    verb = None
    while index < len(tokens):
        token = tokens[index]
        index += 1
        if token == "-s":
            return token
        if token == "--" and verb == "run":
            return verb if index < len(tokens) and tokens[index] else None
        if token in ("--no-dev", "--offline", "--frozen", "--locked", "--quiet", "-q", "--verbose", "-v"):
            continue
        if token.partition("=")[0] in ("--with", "--group", "--extra", "--python"):
            if "=" not in token:
                index += 1
            continue
        if not token or token.startswith("-"):
            return None
        if verb == "run":
            return verb
        if token != "run":
            return token
        verb = token
    return None


def candidate_refusal(candidate_cmd: tuple[str, ...]) -> str | None:
    """Why a candidate command cannot stand for an engine's test run in a uv project, else None."""
    segments = []
    for segment in candidate_cmd:
        try:
            segments.append(shlex.split(segment))
        except ValueError:
            return "candidate_cmd segment %r does not parse" % segment
    tokens = [token for segment in segments for token in segment]
    bypass = "candidate_cmd bypasses the uv project with %s"
    for flag in UV_BYPASS_FLAGS:
        if any(token == flag or token.startswith(flag + "=") for token in tokens):
            return bypass % flag
    for name in UV_BYPASS_ENV:
        if any(token.startswith(name + "=") for token in tokens):
            return bypass % name
    verbs = [_uv_verb(segment) for segment in segments]
    if "-s" in verbs:
        return bypass % "-s"
    if "tool" in verbs or any(_basename(token) == "uvx" for token in tokens):
        return "candidate_cmd runs an isolated uv tool environment"
    if "run" not in verbs:
        return "candidate_cmd does not run the tests through uv run"
    return None


def _project_run(candidate_cmd, clone: Path, bound_s: float) -> dict:
    """The `uv sync` setup, then the candidate, on one clone within one bound."""
    report = {"setup": None, "result": None, "refusal": None}
    if not candidate_cmd:
        return dict(report, refusal="uv project: spec.json needs a candidate_cmd that runs the "
                                    "tests through uv run")
    refusal = candidate_refusal(tuple(candidate_cmd))
    if refusal is not None:
        return dict(report, refusal=refusal)
    env = {name: value for name, value in os.environ.items() if name not in UV_BYPASS_ENV}
    started = time.monotonic()
    setup = runner.run_segments([PROJECT_SETUP], clone, bound_s, env=env)
    report = dict(report, setup=setup.as_json())
    if setup.timed_out:
        return dict(report, refusal="project setup `uv sync` timed out")
    if setup.rc != 0:
        return dict(report, refusal="project setup `uv sync` failed with rc %s" % setup.rc)
    remaining = bound_s - (time.monotonic() - started)
    if remaining <= 0:
        return dict(report, refusal="project setup used the whole gate bound")
    result = runner.run_segments(candidate_cmd, clone, remaining, env=env)
    if result.rc != 0 and not result.timed_out:
        report = dict(report, refusal="candidate_cmd exited %d in the uv project" % result.rc)
    return dict(report, result=result.as_json())


def _side_effects(evidence_dir: Path, task_dir: Path, task_spec: Spec, seal, bound_s: float,
                  clone_path: Path) -> dict:
    """Run the candidate (or raw) command on the canonical-patched clone; report stray writes.
    In a uv project the candidate must run through `uv run`, after the `uv sync` setup."""
    with runner.gate_lock(evidence_dir, "side_effects"):
        clone = trees.fresh_clone(task_dir / "template", clone_path)
        trees.mise_trust(clone)
        trees.apply_patch(clone, task_dir / "canonical.patch", exclude=())
        trees.overlay_oracle(task_dir, clone, seal.oracle)
        head = trees.head_sha(clone)
        candidate = bool(task_spec.candidate_cmd)
        if is_uv_project(clone):
            report = _project_run(task_spec.candidate_cmd, clone, bound_s)
        else:
            command = task_spec.candidate_cmd if candidate else task_spec.raw_test_cmd
            report = {"setup": None, "refusal": None,
                      "result": runner.run_segments(command, clone, bound_s).as_json()}
        allowed = set(seal.writable) | set(seal.oracle)
        stray = set()
        for change in trees.snapshot(clone, head)[0]:
            for path in (change["path"], change["old_path"]):
                if path is not None and path not in allowed:
                    stray.add(path)
    return dict(report, command="candidate" if candidate else "raw", stray=sorted(stray))


def _coverage(evidence_dir: Path, task_dir: Path, task_spec: Spec, seal, bound_s: float,
              scratch: str, clones) -> dict:
    """Run the raw tests on the canonical-patched clone with each behavior's mutant applied."""
    report = {}
    for behavior in task_spec.behaviors:
        mutant = task_dir / behavior.mutant
        with runner.gate_lock(evidence_dir, "coverage"):
            clone = trees.fresh_clone(task_dir / "template", Path(scratch) / str(next(clones)))
            trees.mise_trust(clone)
            result = trees.apply_patch(clone, task_dir / "canonical.patch", exclude=())
            if result.rc == 0:
                result = trees.apply_patch(clone, mutant, exclude=())
            applied = result.rc == 0
            if applied:
                trees.overlay_oracle(task_dir, clone, seal.oracle)
                result = runner.run_segments(task_spec.raw_test_cmd, clone, bound_s)
        recorded = result.as_json()
        # a missing mutant file fails its apply above, and hashes as no bytes
        data = mutant.read_bytes() if mutant.is_file() else b""
        report[behavior.id] = {"mutant_sha256": hashlib.sha256(data).hexdigest(),
                               "result": recorded,
                               "killed": applied and records.is_valid_baseline(recorded)}
    return report


def _side_effects_failed(effects: dict) -> bool:
    """True when the side_effects check refused, timed out, or wrote outside the seal."""
    timed_out = effects["result"] is not None and effects["result"]["timed_out"]
    return bool(effects["refusal"] or timed_out or effects["stray"])


def run_checks(evidence_dir: Path, task_dir: Path, task_spec: Spec, seal,
               bound_s: float) -> tuple[dict, str | None]:
    """Warmup, baseline, canonical, side_effects, coverage, then necessity per path; the
    check that failed, or None."""
    checks = {"warmup": [], "baseline": None, "canonical": None, "side_effects": None,
              "coverage": None, "necessity": {}}
    with tempfile.TemporaryDirectory() as scratch:
        clones = itertools.count()

        def measure(label, segments, *, overlay=True, exclude=None, deadline_s=bound_s) -> dict:
            """The segments on a fresh clone, under the gate lock: canonical minus `exclude`,
            then the oracle, on top."""
            with runner.gate_lock(evidence_dir, label):
                clone = trees.fresh_clone(task_dir / "template",
                                          Path(scratch) / str(next(clones)))
                trees.mise_trust(clone)
                if exclude is not None:
                    applied = trees.apply_patch(clone, task_dir / "canonical.patch",
                                                exclude=exclude)
                    if applied.rc != 0:
                        return applied.as_json()
                if overlay:
                    trees.overlay_oracle(task_dir, clone, seal.oracle)
                return runner.run_segments(segments, clone, deadline_s).as_json()
        started = time.monotonic()
        for segment in task_spec.warmup:
            left = bound_s - (time.monotonic() - started)
            checks["warmup"].append(measure("warmup", [segment], overlay=False, deadline_s=left))
            if checks["warmup"][-1]["rc"] != 0:
                return checks, "warmup"
        checks["baseline"] = measure("baseline", task_spec.raw_test_cmd)
        if not records.is_valid_baseline(checks["baseline"]):
            return checks, "baseline"
        checks["canonical"] = measure("canonical", task_spec.raw_test_cmd, exclude=())
        if checks["canonical"]["rc"] != 0:
            return checks, "canonical"
        checks["side_effects"] = _side_effects(evidence_dir, task_dir, task_spec, seal, bound_s,
                                               Path(scratch) / str(next(clones)))
        if _side_effects_failed(checks["side_effects"]):
            return checks, "side_effects"
        checks["coverage"] = _coverage(evidence_dir, task_dir, task_spec, seal, bound_s,
                                       scratch, clones)
        if not (checks["coverage"] and all(c["killed"] for c in checks["coverage"].values())):
            return checks, "coverage"
        for path in seal.writable:
            if path not in seal.oracle:
                result = measure("necessity", task_spec.raw_test_cmd, exclude=(path,))
                checks["necessity"][path] = {"result": result,
                                             "holds": records.is_valid_baseline(result)}
    return checks, None
