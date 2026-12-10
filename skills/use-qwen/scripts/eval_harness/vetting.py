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
import tempfile
import time
from pathlib import Path

from eval_harness import records, runner, trees
from eval_harness.spec import Spec


def _side_effects(evidence_dir: Path, task_dir: Path, task_spec: Spec, seal, bound_s: float,
                  clone_path: Path) -> dict:
    """Run the candidate (or raw) command on the canonical-patched clone; report stray writes."""
    with runner.gate_lock(evidence_dir, "side_effects"):
        clone = trees.fresh_clone(task_dir / "template", clone_path)
        trees.mise_trust(clone)
        trees.apply_patch(clone, task_dir / "canonical.patch", exclude=())
        trees.overlay_oracle(task_dir, clone, seal.oracle)
        head = trees.head_sha(clone)
        candidate = bool(task_spec.candidate_cmd)
        command = task_spec.candidate_cmd if candidate else task_spec.raw_test_cmd
        result = runner.run_segments(command, clone, bound_s).as_json()
        allowed = set(seal.writable) | set(seal.oracle)
        stray = set()
        for change in trees.snapshot(clone, head)[0]:
            for path in (change["path"], change["old_path"]):
                if path is not None and path not in allowed:
                    stray.add(path)
    return {"command": "candidate" if candidate else "raw",
            "result": result, "stray": sorted(stray)}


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
        if checks["side_effects"]["result"]["timed_out"] or checks["side_effects"]["stray"]:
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
