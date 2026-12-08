---
design: skip
default_model: sonnet
model_tier_rationale: record shapes, check names and refusal text are pinned here; every behavior has a named failing test
---

# Eval Harness: Refuse Tasks Whose Test Run Edits the Tree or Misses a Behavior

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

PRD 00050 also had gate gaps on tasks 3 and 6. The task-3 `task_text` requires a non-zero exit for
any `corrections` value that is not a list of objects, but the oracle tests only a string and a
non-dict entry; both engines accepted `null` and passed the gate. The task-6 oracle tests neither a
takeover at exactly `max_age` through `claim()` nor a concurrent stale reclaim; Qwen took over a
live claim and passed the gate, and the sealed canonical patch itself breaks the atomic-claim
invariant. The 00050 PRD says a gate gap excludes the task before dispatch, but `vet` has no check
for it. `necessity` is per file (drop one file's canonical change, the oracle must fail), not per
behavior.

Source: PRD 00050 evidence bundle, `comparison.md` § Next steps item 1 and § Limits of this sample;
`adjudication.md` § Task 6 qualification.

### Target Users

The maintainer who seals eval tasks and needs a task that cannot be passed cleanly to be refused
before any engine time is spent.

### Success Metrics

- A task whose test run changes a tracked or untracked non-ignored path outside writable plus
  oracle ends `vet` with `ready: false` and the failed check `side_effects`.
- A spec can declare the command an engine is likely to run (`candidate_cmd`); `vet` probes that
  command, else the task's own `raw_test_cmd`.
- Every behavior a spec lists has a mutant patch that breaks it, and `vet` ends `ready: false`
  with the failed check `coverage` when the oracle still passes on any mutant, or when the spec
  lists no behaviors.
- A fixture shaped like 00050 task 3 (oracle without a `null` case, mutant that accepts `null`)
  fails `vet` on `coverage`.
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

### Capability: Behavior Coverage Vetting

Prove that the oracle fails when any one required behavior is broken.

#### Feature: Behavior list in the task spec
- **Description**: An optional `behaviors` key in `spec.json`.
- **Inputs**: `spec.json` and the task's `mutants/` directory.
- **Outputs**: `Spec.behaviors`, a tuple of `Behavior(id, text, mutant)`; `()` when the key is absent.
- **Behavior**: `behaviors` is a non-empty list of objects with exactly the keys `id`, `text`,
  `mutant`. `id` is kebab-case and unique within the spec. `text` is the `task_text` clause the
  behavior comes from, quoted for the human audit. `mutant` is a task-relative path under
  `mutants/`, ending in `.patch`. Any other shape raises `SpecError` naming `behaviors`. The task
  author lists one behavior per requirement in `task_text` and per spec invariant, and writes each
  mutant as a diff against the canonical tree that breaks that behavior and nothing else. The
  runbook gives the 00050 examples: task 3 `accept-null-corrections`, task 6
  `takeover-at-exact-max-age` and `split-reclaim-into-three-statements`. The dataclass field is
  `behaviors: tuple[Behavior, ...] = ()`, placed after `candidate_cmd`.

#### Feature: The coverage check
- **Description**: A sixth vet check, after `side_effects` and before `necessity`.
- **Inputs**: The sealed template, `canonical.patch`, each mutant patch, the oracle overlay.
- **Outputs**: `checks["coverage"]`, a dict keyed by behavior id; each value has exactly the keys
  `mutant_sha256`, `result`, `killed`.
- **Behavior**: When `spec.behaviors` is empty, the check fails at once with `coverage` set to
  `{}`. Otherwise, for each behavior in spec order, under the gate lock with label `coverage`:
  make a fresh clone of `template/`, run `trees.mise_trust`, apply `canonical.patch` with
  `exclude=()`, apply the mutant patch with `exclude=()`, overlay the oracle, then run
  `spec.raw_test_cmd` through `runner.run_segments` with the gate bound. `result` is the command
  result's `as_json()`, or the failed `apply_patch` result when a patch does not apply.
  `killed` is `records.is_valid_baseline(result)` for a test run, and false when a patch did not
  apply. `mutant_sha256` is the SHA-256 of the mutant file's bytes, so a later edit shows. The check
  fails when any behavior has `killed: false`; all behaviors run, so the record names every
  surviving mutant. On failure `run_checks` returns `(checks, "coverage")`.
- **Limit**: the check proves only the behaviors the author listed. A behavior missing from the
  list is still a gap; the runbook's sealing step requires one behavior per `task_text`
  requirement and per invariant, and the 00050 lesson is quoted there.

#### Feature: Record contract and legacy bundles
- **Description**: `vetting.json` gains the keys `side_effects` and `coverage`; old records stay readable.
- **Inputs**: `vetting.json` files with or without the two keys.
- **Outputs**: Validation, admission and report behavior.
- **Behavior**: `VETTING_KEYS` in `skills/use-qwen/scripts/eval_harness/records.py` gains
  `"side_effects"` and then `"coverage"` as its last entries. `validate_record("vetting", ...)`
  accepts a record whose key set is `VETTING_KEYS` or `VETTING_KEYS` minus both new keys (the
  legacy shape); any other key set still fails. When present and not null, `side_effects` must
  have exactly the keys `command`, `result`, `stray`; `command` in `("candidate", "raw")`;
  `result` a valid command result; `stray` a list of repo-relative paths. When present and not
  null, `coverage` must be a dict whose values have exactly the keys `mutant_sha256` (64 lowercase
  hex characters), `result` (a valid command result) and `killed` (bool). Each new key is null
  when an earlier check failed. `_admit` in `attempt.py` refuses a task whose `vetting.json` lacks
  either key, with the message `<task>: vetting.json predates the side_effects and coverage
  checks; re-run vet`. `report.py` `_vetting_lines` adds one line
  `side_effects (<command>): stray <comma-separated paths or none>` and one line
  `coverage: <killed>/<total> mutants killed; survived <comma-separated ids or none>` when the
  key is present and not null, and nothing otherwise.

## Structural Decomposition

### Repository Structure

```text
skills/use-qwen/
├── references/eval-runbook.md                       # § 7: candidate_cmd, behaviors, mutants, both checks, eleven vetting keys
└── scripts/
    ├── eval_harness/spec.py                         # Spec.candidate_cmd, Spec.behaviors, Behavior
    ├── eval_harness/vetting.py                      # the side_effects and coverage checks
    ├── eval_harness/records.py                      # VETTING_KEYS, legacy key set, field checks
    ├── eval_harness/attempt.py                      # _admit refuses pre-check records
    ├── eval_harness/report.py                       # side_effects and coverage lines
    ├── test_run_eval_vet_side_effects.py            # side_effects tests
    └── test_run_eval_vet_coverage.py                # coverage tests
```

### Module: Spec
- **Maps to capability**: Side-Effect Vetting
- **Responsibility**: Parse `candidate_cmd` and `behaviors`.
- **Location**: `skills/use-qwen/scripts/eval_harness/spec.py`
- **Exports**:
  - `Spec.candidate_cmd` - the probe command, or `()`
  - `Spec.behaviors` - the listed behaviors, or `()`
  - `Behavior` - frozen dataclass with `id`, `text`, `mutant`
- New symbols: `candidate_cmd`, `Spec.candidate_cmd`, `spec.candidate_cmd`, `Behavior`, `Spec.behaviors`, `spec.behaviors`

### Module: Vetting
- **Maps to capability**: Side-Effect Vetting, Behavior Coverage Vetting
- **Responsibility**: Run the `side_effects` and `coverage` checks.
- **Location**: `skills/use-qwen/scripts/eval_harness/vetting.py`
- **Exports**:
  - `run_checks()` - now also fills `checks["side_effects"]` and `checks["coverage"]`
- New symbols: `side_effects`, `coverage`

### Module: Records, admission, report
- **Maps to capability**: Side-Effect Vetting, Behavior Coverage Vetting
- **Responsibility**: Validate the new keys, refuse stale vettings, show the results.
- **Location**: `skills/use-qwen/scripts/eval_harness/records.py`, `skills/use-qwen/scripts/eval_harness/attempt.py`, `skills/use-qwen/scripts/eval_harness/report.py`, `skills/use-qwen/references/eval-runbook.md`
- **Exports**:
  - `VETTING_KEYS` - eleven keys

### Module: Tests
- **Maps to capability**: Side-Effect Vetting, Behavior Coverage Vetting
- **Location**: `skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`, `skills/use-qwen/scripts/test_run_eval_vet_coverage.py`
- New symbols: `test_vet_refuses_task_whose_test_run_edits_a_tracked_file`, `test_vet_probes_candidate_cmd_over_raw_test_cmd`, `test_vet_ignores_gitignored_build_output`, `test_legacy_vetting_record_still_validates`, `test_run_refuses_vetting_without_side_effects`, `test_spec_rejects_malformed_candidate_cmd`, `test_vet_refuses_task_whose_oracle_survives_a_mutant`, `test_vet_refuses_task_without_behaviors`, `test_vet_records_every_surviving_mutant`, `test_unappliable_mutant_counts_as_survived`, `test_spec_rejects_malformed_behaviors`, `test_run_refuses_vetting_without_coverage`

## Dependency Graph

### Foundation Layer (Phase 0)
No dependencies - built first.

- **Spec**: `candidate_cmd`, `behaviors`.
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
- [ ] Add `Behavior` and `Spec.behaviors` in `skills/use-qwen/scripts/eval_harness/spec.py` (no deps) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_coverage.py -k spec_rejects_malformed_behaviors` passes for a duplicate id, a mutant outside `mutants/`, and an extra key; a spec without the key loads with `behaviors == ()`.
- [ ] Add `side_effects` and `coverage` to `VETTING_KEYS` and their legacy-tolerant checks in `skills/use-qwen/scripts/eval_harness/records.py` (no deps) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k legacy_vetting_record_still_validates` passes, and a record with an unknown extra key, or with only one of the two new keys, still raises `RecordError`.

**Exit Criteria**: The new contract validates; legacy records validate.

### Phase 1: Core
**Goal**: `vet` catches a test run that edits the tree.

**Tasks**:
- [ ] Add the `side_effects` check to `run_checks` in `skills/use-qwen/scripts/eval_harness/vetting.py` (depends on: Phase 0) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k "edits_a_tracked_file or probes_candidate_cmd or ignores_gitignored"` passes. The first test uses a fixture repo whose test command rewrites a tracked file outside writable and asserts `ready: false`, the stderr line naming `side_effects`, and that file in `stray`.

- [ ] Add the `coverage` check to `run_checks` in `skills/use-qwen/scripts/eval_harness/vetting.py`, after `side_effects` (depends on: Phase 0) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_coverage.py -k "survives_a_mutant or without_behaviors or every_surviving or unappliable"` passes. The first test uses a fixture shaped like 00050 task 3: the oracle rejects a string but has no `null` case, the mutant makes the code accept `null`, and `vet` ends `ready: false` with `coverage["accept-null-corrections"]["killed"] == false`. A second mutant in the same fixture that the oracle does kill stays `killed: true`.

**Exit Criteria**: A fixture shaped like task 4 fails `vet` on `side_effects`, and one shaped like task 3 fails it on `coverage`.

### Phase 2: Integration
**Goal**: Stale vettings cannot reach a run, and the record is visible.

**Tasks**:
- [ ] Refuse pre-check vettings in `_admit` (`skills/use-qwen/scripts/eval_harness/attempt.py`), add the `side_effects` and `coverage` lines in `skills/use-qwen/scripts/eval_harness/report.py`, and document `candidate_cmd`, `behaviors`, how to write a mutant (with the 00050 task 3 and task 6 examples), both checks and the eleven keys in `skills/use-qwen/references/eval-runbook.md` § 7 (depends on: Phase 1) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_side_effects.py -k run_refuses_vetting_without_side_effects`, `uv run pytest skills/use-qwen/scripts/test_run_eval_vet_coverage.py -k run_refuses_vetting_without_coverage` and `uv run pytest skills/use-qwen/scripts/test_runbook_matches_harness.py` pass.

**Exit Criteria**: `uv run python scripts/gate.py` ends with `FAIL 0`.

## Test Strategy

### Critical Scenarios
- **Happy path**: the test command touches nothing outside writable plus oracle -> `side_effects.stray == []`, task ready.
- **Task-4 shape**: the test command rewrites a tracked file under a `build/` directory -> `ready: false`, failed check `side_effects`, the path in `stray`.
- **Candidate probe**: `candidate_cmd` edits the tree but `raw_test_cmd` does not -> the check fails with `command: "candidate"`.
- **Ignored output**: the command writes only gitignored files -> the check passes.
- **Gate gap (task-3 shape)**: the oracle misses `null`, the mutant accepts `null` -> `ready: false`, failed check `coverage`, that behavior `killed: false`.
- **Covered behavior**: the oracle fails on the mutant -> `killed: true`; when every mutant is killed, the check passes.
- **No behaviors**: the spec has no `behaviors` key -> `ready: false`, failed check `coverage`, `coverage == {}`.
- **Bad mutant**: a mutant patch does not apply on the canonical tree -> `killed: false` with the apply result recorded.
- **Legacy bundle**: a nine-key `vetting.json` validates; `run` refuses it with the re-vet message.

## Risks

- **False refusals**: a test command that writes a tracked cache file is refused. That is the
  intended outcome: an engine would trip the same stray rule.
- **Probe choice**: `candidate_cmd` is the task author's guess at what an engine runs. Engines may
  run something else; the attempt-side stray rule still catches that, as in 00050.
- **Runtime**: one more test run per task for `side_effects`, plus one per listed behavior for
  `coverage`, each bounded by the gate bound.
- **Unlisted behaviors**: `coverage` proves only the behaviors the author listed. The runbook
  rule (one behavior per `task_text` requirement and per invariant) and the human audit of
  `behaviors[].text` against `task_text` remain the guard for a forgotten one.
- **Concurrency gaps**: a race such as 00050 task 6's split reclaim needs a mutant and a racing
  oracle test. A mutant that the existing oracle cannot kill is the intended refusal: the task
  waits for a stronger oracle.

Unresolved questions: none.
