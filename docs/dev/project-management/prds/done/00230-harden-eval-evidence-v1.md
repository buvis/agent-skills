---
default_model: opus
model_tier_rationale: changes run evidence across producers and validators with strict sample ordering
---
# Harden evaluation evidence before rerunning 00183

## Overview

### Problem Statement
Run 00183 lacked the resolved provider URL and immediate final server sample. Both task 12 attempts changed generated files during project setup. The isolated candidate command hid those writes. Keep the old run intact.

### Target Users
Operators comparing local and hosted implementations on sealed tasks.

### Success Metrics
Capture both endpoint samples around dispatch. Reject project tasks that hide tracked writes. Preserve verification of archived runs.

## Functional Decomposition

### Capability: Server evidence
Collect evidence at the provider that serves the run.

#### Feature: Record both samples
- **Description**: Record a credential-free resolved provider URL in run.json. Probe /props and /v1/models before dispatch and immediately after the final attempt, including a halt.
- **Inputs**: Qwen provider configuration and engine roster.
- **Outputs**: Timestamped samples with model ID, build, context, model alias and explicit failure details.
- **Behavior**: Resolve again after dispatch. Expose changed endpoints, failed probes and mismatches as unverified. Never disclose credentials or infer continuity from missing fields. Preserve existing server metadata and non-Qwen behavior. Leave PID and config checks to the operator.

### Capability: Candidate vetting
Exercise the project environment before release of a task.

#### Feature: Detect project writes
- **Description**: Prevent isolated uv commands from masking project setup writes in a uv project.
- **Inputs**: Sealed task, project metadata, candidate command and oracle.
- **Outputs**: Side-effect refusal with a reason or measured result.
- **Behavior**: Require a project-aware candidate test in uv projects. Reject bypasses such as --no-project and failed setup. Exercise normal sync and test writes on a disposable clone within the existing bound. Preserve isolated raw gates, non-project tasks and legacy evidence.

## Structural Decomposition

### Repository Structure
```
skills/use-qwen/scripts/eval_harness/admission.py
skills/use-qwen/scripts/eval_harness/attempt.py
skills/use-qwen/scripts/eval_harness/engines.py
skills/use-qwen/scripts/eval_harness/records.py
skills/use-qwen/scripts/eval_harness/records_domains.py
skills/use-qwen/scripts/eval_harness/vetting.py
skills/use-qwen/scripts/test_run_eval_admission.py
skills/use-qwen/scripts/test_eval_engine_probes.py
skills/use-qwen/scripts/test_run_eval_vet_side_effects.py
skills/use-qwen/references/eval-runbook.md
CHANGELOG.md
```

### Module: Run records
- **Maps to capability**: Server evidence
- **Responsibility**: Capture and validate provider evidence.
- **Exports**: run.json and server status.

### Module: Vetting
- **Maps to capability**: Candidate vetting
- **Responsibility**: Measure project side effects before dispatch.
- **Exports**: vetting.json and readiness.

## Dependency Graph

### Foundation Layer (Phase 0)
- **Run records**: Existing engine probes and record validators.

### Core Layer (Phase 1)
- **Vetting**: Existing clone, gate lock and command runner.

### Integration Layer (Phase 2)
- **Runbook**: Depends on Run records and Vetting.

## Implementation Phases

### Phase 0: Foundation
**Goal**: Preserve both endpoint samples.

**Tasks**:
- [ ] Add failing admission and probe tests first. Implement sampling and validation (no deps) - Acceptance: test_run_eval_admission.py and test_eval_engine_probes.py pass for complete, halted, changed, unavailable, secret-bearing and non-Qwen providers. Old records validate.

**Exit Criteria**: Tests establish sample order around dispatch and absence of credentials.

### Phase 1: Core
**Goal**: Detect the missed build writes.

**Tasks**:
- [ ] Reproduce hidden writes with an offline fixture before fixing vetting (depends on: Phase 0) - Acceptance: test_run_eval_vet_side_effects.py rejects isolated project candidates, tracked project writes and setup failure. Clean projects and non-project controls pass.

**Exit Criteria**: No unsafe fixture receives a ready marker.

### Phase 2: Integration
**Goal**: Document the rerun procedure.

**Tasks**:
- [ ] Update runbook and changelog (depends on: Phase 1) - Acceptance: test_runbook_matches_harness.py passes and the runbook identifies the remaining operator checks.

**Exit Criteria**: Run uv run python scripts/gate.py, the use-qwen skill validator and braid --check successfully.

## Test Strategy

### Critical Scenarios
- **Happy path**: Both samples match and a project leaves the clone clean.
- **Edge case**: An old record remains readable without implying verified continuity.
- **Error case**: A missing final sample or a project build write blocks qualification.

## Risks

- **Protocol drift**: Keep this prerequisite separate. Use a new evidence directory and fresh tasks after review.
