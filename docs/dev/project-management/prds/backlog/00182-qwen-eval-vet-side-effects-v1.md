---
design: skip
default_model: sonnet
model_tier_rationale: record shapes, check name and refusal text are pinned here; every behavior has a named failing test
---

# Eval Harness: Refuse Tasks Whose Test Run Edits the Tree

## Overview

### Problem Statement

PRD 00050 scored task 4 (`opt-in-sudo-prime-banner`, gems) as `FAIL:stray-edit` for both
engines. Both engines changed the three intended files and passed the gate. They ran the tests
with plain `uv run`, which installs the gems project, and its `hatch_build.py` hook then runs
`npm ci` and `npm run build` and rewrites tracked frontend build output. The task's vetted test
command used `uv run --no-project`, so `vet` never saw the side effect, and the run measured the
task environment instead of the engines.

`vet` (`skills/use-qwen/scripts/eval_harness/attempt.py`, `vet`) runs warmup, baseline,
canonical and necessity checks (`skills/use-qwen/scripts/eval_harness/vetting.py`, `run_checks`), but
never looks at the tree after a test run. The attempt side already computes strays
(`skills/use-qwen/scripts/eval_harness/gates.py`, `observe`): changed paths outside writable plus oracle.

Source: PRD 00050 evidence bundle, `comparison.md` § Next steps item 1.

### Target Users

The maintainer who seals eval tasks and needs a task that cannot be passed cleanly to be refused
before any engine time is spent.

### Success Metrics

- A task whose test run changes a tracked or untracked non-ignored path outside writable plus
  oracle ends `vet` with `ready: false` and the failed check `side_effects`.
- A spec can declare the command an engine is likely to run (`candidate_cmd`); `vet` probes that
  command, else the task's own `raw_test_cmd`.
- Evidence bundles vetted before this PRD still pass `verify` and `render`; `run` refuses them
  with a re-vet message.

## Functional Decomposition

### Capability: Side-Effect Vetting

Prove that running a task's tests leaves no change outside the paths an engine may touch.

#### Feature: Candidate command in the task spec
- **Description**: An optional `candidate_cmd` key in `spec.json`.
- **Inputs**: `spec.json`.
- **Outputs**: `Spec.candidate_cmd`, a tuple of shell segments; `()` when the key is absent.
- **Behavior**: Parsed with the same rules as `raw_test_cmd` (`_command` in
  `skills/use-qwen/scripts/eval_harness/spec.py`): a non-empty list of non-empty strings, else
  `SpecError` naming `candidate_cmd`. The dataclass field is `candidate_cmd: tuple[str, ...] = ()`,
  placed after `declared_kind`.

#### Feature: The side_effects check
- **Description**: A fifth vet check, after `canonical` and before `necessity`.
- **Inputs**: The sealed template, `canonical.patch`, the oracle overlay, `seal.writable`, `seal.oracle`.
- **Outputs**: `checks["side_effects"]`, a dict with exactly the keys `command`, `result`, `stray`.
- **Behavior**: Under the gate lock with label `side_effects`, make a fresh clone of
  `template/`, run `trees.mise_trust`, apply `canonical.patch` with `exclude=()`, overlay the
  oracle, read `trees.head_sha(clone)`, then run `spec.candidate_cmd` when non-empty, else
  `spec.raw_test_cmd`, through `runner.run_segments` with the gate bound. Then call
  `trees.snapshot(clone, head)`. `stray` is the sorted list of every `path` and non-null
  `old_path` in the change list that is not in `seal.writable` or `seal.oracle` (the same set
  rule as `gates.observe`). `command` is `"candidate"` or `"raw"`. `result` is the command result's
  `as_json()`. The check fails when `result["timed_out"]` is true or `stray` is non-empty; the
  command's exit code does not decide it. On failure `run_checks` returns `(checks, "side_effects")`
  and `vet` prints its usual `<task>: the side_effects check failed; see vetting.json`.
  Gitignored output (`.venv/`, `node_modules/`) is not a change, because `snapshot` honors
  `.gitignore`.

#### Feature: Record contract and legacy bundles
- **Description**: `vetting.json` gains the key `side_effects`; old records stay readable.
- **Inputs**: `vetting.json` files with or without `side_effects`.
- **Outputs**: Validation, admission and report behavior.
- **Behavior**: `VETTING_KEYS` in `skills/use-qwen/scripts/eval_harness/records.py` gains
  `"side_effects"` as its last entry. `validate_record("vetting", ...)` accepts a record whose
  key set is `VETTING_KEYS` or `VETTING_KEYS` minus `side_effects` (the legacy shape); any other
  key set still fails. When present and not null, `side_effects` must have exactly the keys
  `command`, `result`, `stray`; `command` in `("candidate", "raw")`; `result` a valid command
  result; `stray` a list of repo-relative paths. `side_effects` is null when an earlier check
  failed. `_admit` in `attempt.py` refuses a task whose `vetting.json` lacks the key, with the
  message `<task>: vetting.json predates the side_effects check; re-run vet`. `report.py`
  `_vetting_lines` adds one line `side_effects (<command>): stray <comma-separated paths or none>`
  when the key is present and not null, and nothing otherwise.

## Structural Decomposition

### Repository Structure

```text
skills/use-qwen/
├── references/eval-runbook.md                       # § 7: candidate_cmd, side_effects, ten vetting keys
└── scripts/
    ├── eval_harness/spec.py                         # Spec.candidate_cmd
    ├── eval_harness/vetting.py                      # the side_effects check
    ├── eval_harness/records.py                      # VETTING_KEYS, legacy key set, field checks
    ├── eval_harness/attempt.py                      # _admit refuses pre-check records
    ├── eval_harness/report.py                       # one side_effects line
    └── test_run_eval_vet_side_effects.py            # new tests for this PRD
```

### Module: Spec
- **Maps to capability**: Side-Effect Vetting
- **Responsibility**: Parse `candidate_cmd`.
- **Location**: `skills/use-qwen/scripts/eval_harness/spec.py`
- **Exports**:
  - `Spec.candidate_cmd` - the probe command, or `()`
- New symbols: `candidate_cmd`, `Spec.candidate_cmd`, `spec.candidate_cmd`

### Module: Vetting
- **Maps to capability**: Side-Effect Vetting
- **Responsibility**: Run the `side_effects` check.
- **Location**: `skills/use-qwen/scripts/eval_harness/vetting.py`
- **Exports**:
  - `run_checks()` - now also fills `checks["side_effects"]`
- New symbols: `side_effects`

### Module: Records, admission, report
- **Maps to capability**: Side-Effect Vetting
- **Responsibility**: Validate the new key, refuse stale vettings, show the result.
- **Location**: `skills/use-qwen/scripts/eval_harness/records.py`, `skills/use-qwen/scripts/eval_harness/attempt.py`, `skills/use-qwen/scripts/eval_harness/report.py`, `skills/use-qwen/references/eval-runbook.md`
- **Exports**:
  - `VETTING_KEYS` - ten keys

### Module: Tests
- **Maps to capability**: Side-Effect Vetting
- **Location**: `skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`
- New symbols: `test_vet_refuses_task_whose_test_run_edits_a_tracked_file`, `test_vet_probes_candidate_cmd_over_raw_test_cmd`, `test_vet_ignores_gitignored_build_output`, `test_legacy_vetting_record_still_validates`, `test_run_refuses_vetting_without_side_effects`, `test_spec_rejects_malformed_candidate_cmd`

## Dependency Graph

### Foundation Layer (Phase 0)
No dependencies - built first.

- **Spec**: `candidate_cmd`.
- **Records**: the key set and field checks.

### Core Layer (Phase 1)
- **Vetting**: Depends on [Spec, Records].

### Integration Layer (Phase 2)
- **Admission, report, runbook**: Depends on [Vetting, Records].

## Implementation Phases

### Phase 0: Foundation
**Goal**: The contract exists and old records still validate.

**Tasks**:
- [ ] Add `Spec.candidate_cmd` in `skills/use-qwen/scripts/eval_harness/spec.py` (no deps) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k spec_rejects_malformed_candidate_cmd` passes; a spec without the key loads with `candidate_cmd == ()`.
- [ ] Add `side_effects` to `VETTING_KEYS` and its legacy-tolerant checks in `skills/use-qwen/scripts/eval_harness/records.py` (no deps) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k legacy_vetting_record_still_validates` passes, and a record with an unknown extra key still raises `RecordError`.

**Exit Criteria**: The new contract validates; legacy records validate.

### Phase 1: Core
**Goal**: `vet` catches a test run that edits the tree.

**Tasks**:
- [ ] Add the `side_effects` check to `run_checks` in `skills/use-qwen/scripts/eval_harness/vetting.py` (depends on: Phase 0) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k "edits_a_tracked_file or probes_candidate_cmd or ignores_gitignored"` passes. The first test uses a fixture repo whose test command rewrites a tracked file outside writable and asserts `ready: false`, the stderr line naming `side_effects`, and that file in `stray`.

**Exit Criteria**: A fixture shaped like task 4 fails `vet`.

### Phase 2: Integration
**Goal**: Stale vettings cannot reach a run, and the record is visible.

**Tasks**:
- [ ] Refuse pre-check vettings in `_admit` (`skills/use-qwen/scripts/eval_harness/attempt.py`), add the `side_effects` line in `skills/use-qwen/scripts/eval_harness/report.py`, and document `candidate_cmd`, the check and the ten keys in `skills/use-qwen/references/eval-runbook.md` § 7 (depends on: Phase 1) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k run_refuses_vetting_without_side_effects` and `uv run pytest skills/use-qwen/scripts/test_runbook_matches_harness.py` pass.

**Exit Criteria**: `uv run python scripts/gate.py` ends with `FAIL 0`.

## Test Strategy

### Critical Scenarios
- **Happy path**: the test command touches nothing outside writable plus oracle -> `side_effects.stray == []`, task ready.
- **Task-4 shape**: the test command rewrites a tracked file under a `build/` directory -> `ready: false`, failed check `side_effects`, the path in `stray`.
- **Candidate probe**: `candidate_cmd` edits the tree but `raw_test_cmd` does not -> the check fails with `command: "candidate"`.
- **Ignored output**: the command writes only gitignored files -> the check passes.
- **Legacy bundle**: a nine-key `vetting.json` validates; `run` refuses it with the re-vet message.

## Risks

- **False refusals**: a test command that writes a tracked cache file is refused. That is the
  intended outcome: an engine would trip the same stray rule.
- **Probe choice**: `candidate_cmd` is the task author's guess at what an engine runs. Engines may
  run something else; the attempt-side stray rule still catches that, as in 00050.
- **Runtime**: one more test run per task during `vet`, bounded by the gate bound.

Unresolved questions: none.
