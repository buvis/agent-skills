---
catchup: run
design: run
default_model: opus
model_tier_rationale: experimental isolation, task sealing, blinded cross-family review and comparative analysis
eligibility: test -f docs/dev/project-management/prds/done/00182-qwen-eval-vet-side-effects-v1.md && test -f docs/dev/project-management/prds/done/00050-qwen-ivan-capability-eval-v1.md && curl -sf --max-time 5 http://127.0.0.1:8002/health
---

# Qwen in the Ivan Role: Larger Sample, Cross-Family Review

> **Closed inconclusive, coverage metric not met (2026-12-27).** The rerun accepted Qwen4 on 7 of 12
> tasks and Sonnet on 5 of 12 (p = 0.625). The metric "a killed mutant per `task_text` requirement
> and per invariant" is not met: the sealed tests of several tasks pass code that breaks the brief.
> The user waived that metric after review cycle 3. This PRD records an inconclusive experiment and
> qualifies no model. Verdict, gaps and evidence:
> `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md`.

## Overview

### Problem Statement

PRD 00050 compared local Qwen with Sonnet in the autopilot Ivan role on six tasks and ended
inconclusive. Its `comparison.md` names three limits this PRD removes:

1. Task 4 failed for both engines on a test-run side effect that `vet` could not see, and tasks
   3 and 6 had gate gaps: their oracles missed behaviors that `task_text` required. PRD 00182
   adds the `side_effects` and `coverage` vet checks and the `candidate_cmd` and `behaviors` spec
   keys.
2. The blind reviewer (opus, no tools) is in Sonnet's model family. It judged all 12 changes
   clean in 4.6 to 20.0 s, so "accepted" added nothing over raw gate PASS.
3. Six tasks, one attempt each: one task is 17 percentage points, and the rescue path ran once.

This PRD reruns the 00050 procedure with twelve new tasks, a reviewer from a third model family,
and an engine order balanced by task kind. It produces evidence only and widens no trust.

The standalone 4-bit runtime benchmark provides backend context. The evaluation ran
Qwen4-35B (`UD-Q4_K_XL`, effort `high`) on port 8002, with no earlier qualifying eval. [Benchmark evidence](../../audit-results/qwen38-4bit-mlx-vs-llama-cpp-2026-12-05.md).

### Target Users

The maintainer deciding whether guarded local implementation saves cloud work.

### Success Metrics

- Twelve fresh sealed tasks (six single-file, six 2-3-file), all `ready` under `vet` including
  `side_effects` and `coverage`, each spec carrying a `candidate_cmd` and one `behaviors` entry
  with a killed mutant per `task_text` requirement and per invariant.
- Every blind review comes from a model family other than Anthropic and Qwen; the reviewer model
  is recorded per row.
- Each engine runs first on exactly three single-file and three multi-file tasks.
- An unfavorable or inconclusive result still completes the experiment honestly.

## Functional Decomposition

### Capability: Faithful Ivan Inputs

#### Feature: Twelve sealed tasks
- **Description**: Source twelve backend tasks from completed PRDs, as in 00050.
- **Inputs**: Task ledgers and task-start/task-end commits of completed PRDs.
- **Outputs**: `tasks/<n>-<slug>/` under a fresh evidence dir, each with `vetting.json` and a `ready` marker.
- **Behavior**: Follow 00050's task rules (Feature "Fresh tasks and sealed test oracles"):
  pre-implementation tree from the task-start commit, independent tests as the oracle, no
  reference patch visible, `tdd` shape fields present. In addition: exclude every task used by
  00010 and 00050; cover at least three repositories and two languages; six tasks are
  single-file and six are 2-3-file. Each `spec.json` declares `candidate_cmd`: the plain test
  command an engine would type in that repo (for a uv project, `uv run pytest <oracle test
  files>`). Number tasks so the kinds run single, single, multi, multi, repeated three times
  (tasks 1, 2, 5, 6, 9, 10 single-file; 3, 4, 7, 8, 11, 12 multi-file). With `--alternate`
  this puts each engine first on three tasks of each kind. A task that fails any vet check is
  replaced, never patched past the check; record each replacement in `protocol.md`.

### Capability: Bounded Comparison and Evidence

#### Feature: Run with the 00050 settings
- **Description**: One attempt per engine per task, settings unchanged from 00050.
- **Inputs**: The sealed tasks, the running llama.cpp server on provider "llamacpp8002".
- **Outputs**: `runs/ivan-00183/` attempt records.
- **Behavior**: `python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py run <evidence-dir>
  --run-id ivan-00183 --shape tdd --engines qwen,sonnet --bound 1200 --gate-bound 1800 --alternate
  --retry-discarded harness-only --server-reasoning-effort high --qwen-provider llamacpp8002
  --qwen-model unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL --sonnet-model claude-sonnet-5-5`.
  `high` replaces 00050's `medium`: the Qwen4 chat template accepts only xhigh, high, low and
  off, and rejects `medium` with HTTP 500 (user decision 2026-12-13, deviation D5; `high` is the
  template default). Before the run, record the server's
  PID, start time and launch flags in `protocol.md`; after the run, record them again. A
  different instance after the run invalidates the Qwen attempts: record it and stop.

#### Feature: Cross-family blind review
- **Description**: Review every attempt's diff blind, with a reviewer outside both engines' families.
- **Inputs**: One packet per attempt under an opaque label: task text, the candidate diff, the
  gate result. No engine name, transcript or timing.
- **Outputs**: `audit.jsonl` rows with `review_verdict`, `review_findings`, `review_effort_s`,
  plus `blind-map.json` mapping labels to attempts.
- **Behavior**: Run each packet through the autopilot `use-codex` helper `codex-run.sh`,
  read-only, with no `-m` override. Copilot-backend model overrides need user approval, so none
  is passed. Record the backend and model the helper reports for each review in `protocol.md`.
  Use the 00050 review rubric unchanged. An Anthropic or Qwen reviewer is never a substitute.
  When neither the codex nor the copilot backend answers, record the shortfall and stop with the
  PRD unfinished. The claim-truth and answer-access audits stay as in 00050 and are done by the
  driver from the transcripts.

#### Feature: Report
- **Description**: `render` output plus a driver-written `comparison.md`.
- **Inputs**: Attempt records, `audit.jsonl`.
- **Outputs**: `report.md`, `evidence.md`, `comparison.md`.
- **Behavior**: As 00050 (Feature "Rescue accounting and reproducible report"), plus: results
  per kind; the count of attempts with gate PASS but `review_verdict` not clean; the rescue
  path for every task where Qwen was not accepted. No promotion threshold is invented.

## Structural Decomposition

### Repository Structure

```text
docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/ # harness evidence dir, copied after a privacy pass
├── protocol.md                     # settings, server checks, task replacements, reviewer models
├── tasks/<n>-<slug>/               # spec.json (with candidate_cmd, behaviors), mutants/, vetting.json, pretask.json, canonical.patch, oracle/
└── runs/ivan-00183/
    ├── run.json
    ├── <n>-<engine>-a<k>/
    ├── blind-map.json
    ├── audit.jsonl
    ├── evidence.md
    ├── report.md
    └── comparison.md
```

No script lives in the bundle. The full private evidence dir is archived under
`~/.local/state/agent-evidence/00183/` with its sha256 in `protocol.md`, as in 00050.

### Module: Sealed Task Inputs
- **Maps to capability**: Faithful Ivan Inputs
- **Responsibility**: Twelve vetted, balanced tasks.
- **Exports**: `tasks/` under the evidence dir.
- New symbols: `side_effects`, `candidate_cmd`, `coverage`, `behaviors`

### Module: Comparative Evidence
- **Maps to capability**: Bounded Comparison and Evidence
- **Responsibility**: Run, review, audit and report.
- **Exports**: `runs/ivan-00183/` and the exported bundle.

## Dependency Graph

### Foundation Layer (Phase 0)
- **PRD 00182**: `side_effects` and `coverage` checks, `candidate_cmd` and `behaviors` landed.
- **PRD 00050**: closed, so its review findings are settled before this run copies its procedure.
- **Sealed Task Inputs**: Depends on [PRD 00182, PRD 00050].

### Core Layer (Phase 1)
- **Comparative Evidence runs and reviews**: Depends on [Sealed Task Inputs].

### Integration Layer (Phase 2)
- **Comparative Evidence report**: Depends on [Comparative Evidence runs and reviews].

## Implementation Phases

### Phase 0: Foundation
**Goal**: A valid, balanced comparison before any engine time is spent.

**Tasks**:
- [ ] Author twelve task specs with `candidate_cmd` and `behaviors` (one mutant per `task_text` requirement and per invariant), run `vet`, replace any task that fails, and write `protocol.md` with the pre-run server record and a table that maps each `task_text` requirement to its behavior id (depends on: PRD 00182, PRD 00050) - Acceptance: `run_eval_harness.py vet <evidence-dir>` exits 0; every `vetting.json` has `side_effects.command == "candidate"`, `side_effects.stray == []`, a non-empty `coverage` and `killed: true` on every entry; the task kinds follow the numbering rule above; at least three repositories. Fewer than twelve valid tasks: record the shortfall and stop with the PRD unfinished.

**Exit Criteria**: Twelve ready tasks and a sealed `protocol.md`.

### Phase 1: Core
**Goal**: Twenty-four attempts, each reviewed blind by a third model family.

**Tasks**:
- [ ] Run the harness once over the twelve tasks for both engines and record the post-run server check (depends on: Phase 0) - Acceptance: `run` exits 0 or names its halt in `halted.txt`; `render` finds twelve task rows and both engines; the pre-run and post-run server records match.
- [ ] Build blinded packets, review each with `codex-run.sh`, and write `audit.jsonl` with claim-truth and answer-access results (depends on: Phase 1 run) - Acceptance: `render` accepts `audit.jsonl`; every VALID attempt has a row; `protocol.md` names the reviewer backend and model, and none is an Anthropic or Qwen model.

**Exit Criteria**: Every attempt keeps its original evidence and has a review row.

### Phase 2: Integration
**Goal**: A reproducible report and an exported bundle.

**Tasks**:
- [ ] Render, write `comparison.md`, archive the private evidence dir, and export the bundle after the privacy pass (depends on: Phase 1) - Acceptance: `render` exits 0; every figure in `comparison.md` matches the records; `run_eval_harness.py verify` exits 0 on the evidence dir and on a restored copy of the archive; `uv run pytest scripts/test_public_doc_paths.py` passes; `skills/use-qwen/scripts/default-model.txt` is unchanged, and `skills/use-qwen/scripts/approved-models.txt` differs only by the one added Qwen4 line (user decision 2026-12-13: the harness runs qwen with `--approved-only`, and the server now serves Qwen4-35B).

**Exit Criteria**: `uv run python scripts/gate.py` ends with `FAIL 0`, and the bundle is committed.

## Test Strategy

### Critical Scenarios
- **Happy path**: twelve tasks, twenty-four attempts, all reviewed by a third family -> verdict with per-kind results.
- **Side-effect task**: a candidate test command edits tracked files -> `vet` refuses it and the task is replaced before any dispatch.
- **Gate-gap task**: the oracle passes on a mutant that breaks a listed behavior -> `vet` refuses it on `coverage`; strengthen the oracle or replace the task before any dispatch.
- **Reviewer outage**: codex and copilot both fail -> shortfall recorded, PRD unfinished, no same-family substitute.
- **Server change mid-run**: post-run record differs -> Qwen attempts invalid, recorded, stop.

## Risks

- **Task supply**: twelve fresh tasks across three repos may not exist after excluding 00010 and
  00050. Mitigation: the shortfall rule stops the PRD rather than lowering the bar.
- **Reviewer cost**: the copilot backend bills per request. Mitigation: the default 1x model only.
- **Sample still small**: twelve tasks narrow the error, but do not give a production estimate.

Unresolved questions: none.
