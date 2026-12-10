---
prd: docs/dev/project-management/prds/wip/00182-qwen-eval-vet-side-effects-v1.md
review: 2
date: 2026-12-10
head_sha: 61e690eef31d9f603ea2f5e096f3fa716664be0a
codex_thread_id: 01a25fe9-15f1-7e81-82ec-1bda467b46dd
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 53780172
  carl: 286b24e0
---

# Review: 00182-qwen-eval-vet-side-effects-v1

Diff range: `4fa3ac27f5b290bf89277b84da1a4d9d31d04640..61e690eef31d9f603ea2f5e096f3fa716664be0a`

codex_rung_guard: not fired

## Review Summary

Reviewed: 8 completed tasks (incremental: rework tasks 7 and 8 since cycle 1)
PRDs checked: 00182-qwen-eval-vet-side-effects-v1

Cycle 2 ran the full roster in one dispatch, as an incremental review. Every
reviewer reported on the first attempt, with no retry and no fallback.
Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors.
Bob resumed his cycle-1 codex thread on the inlined prompt (111,407 bytes).

Prior findings: Alice and Bob both confirm R1, R2 and R3 of cycle 1 are fixed.
The settled cycle-1 discards were not re-raised, except Blake's R6 (below).

Mechanical blocks: the tautological-shape check covered 18 test functions in
1 file and raised no `[MECH]` line. The fail-first replay ran 4 touched tests
against base `4fa3ac27f5b2`: 3 failed there, 1 passed. The passing test is
`test_the_null_mutant_accepts_null_where_the_canonical_code_rejects_it`; its
`[MECH]` line is absorbed into R3 (same test file and test), and `mech-check`
is added to R3's finders.

Consolidation: `consolidate_findings.py` with `--ledger` and
`--ledger-dismiss BLAKE`. No row was auto-dismissed. Blake's R6 restates the
cycle-1 settled R12 (`killed` must equal `is_valid_baseline`) in new words, so
the matcher missed it; the decision gate treats it as a settled re-raise.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt, 111,407 bytes; resumed thread `01a25fe9-15f1-7e81-82ec-1bda467b46dd`)
- Carl: ✅ Available (backend=copilot model=gemini-3.8-flash)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/4] | 🟡 | The revised null mutant also accepts `0` and `False`, which the canonical code rejects. The fixture changes behavior beyond null handling. | skills/use-qwen/scripts/test_run_eval_vet_coverage.py:382 | 7 | BOB |
| R2 | [1/4] | 🟡 | The missing-file guard handles absent patches. An existing regular patch with denied read permission still raises `PermissionError` while hashing, discards the failed apply result, and stops coverage before later behaviors run. | skills/use-qwen/scripts/eval_harness/vetting.py:60 | 8 | BOB |
| R3 | [1/4] | 🟡 | The null-mutant fixture test passes in the supplied base replay because the replay overlays the corrected fixture and its assertion together. | skills/use-qwen/scripts/test_run_eval_vet_coverage.py:448 | 7 | BOB, mech-check |
| R4 | [1/4] | ⚪ | The tests the PRD names (`test_vet_refuses_task_whose_test_run_edits_a_tracked_file`, `test_vet_probes_candidate_cmd_over_raw_test_cmd`, `test_vet_ignores_gitignored_build_output`, `test_vet_refuses_task_whose_oracle_survives_a_mutant`, `test_vet_refuses_task_without_behaviors`, `test_vet_records_every_surviving_mutant`, `test_unappliable_mutant_counts_as_survived`) exist under longer names. Every `-k` filter in the Phase 1 and 2 acceptance lines still selects its test, so the criteria are met, but the PRD's literal symbol names are absent | skills/use-qwen/scripts/test_run_eval_vet_coverage.py:459 | general | BLAKE |
| R5 | [1/4] | ⚪ | A missing mutant file is recorded with the SHA-256 of empty bytes. The spec defines `mutant_sha256` only as the hash of the file's bytes, so this case is unspecified. A reader of vetting.json sees the same digest as an empty patch and only `killed: false` and the apply result tell them apart | skills/use-qwen/scripts/eval_harness/vetting.py:60 | general | BLAKE |
| R6 | [1/4] | ⚪ | `validate_record` requires `coverage[].killed` to equal `is_valid_baseline(result)`. This is stricter than the spec's "bool". It is consistent with how `_coverage` computes `killed`, and it holds for an unappliable patch only because the apply result carries a non-"test" failure_kind. A future change to the apply result's `failure_kind` would make `vet` raise `RecordError` at validation instead of recording the survivor | skills/use-qwen/scripts/eval_harness/records.py:270 | general | BLAKE |
| R7 | [1/4] | ⚪ | Both dispatch logs record two completions with different elapsed times for each cycle-1 review job. The review records one dispatch per reviewer. | docs/dev/project-management/autopilot/ledger/dispatch-metrics.jsonl:3427 | general | BOB |

## Verification-check queue

No queue file written this cycle. Bob's VERIFY bucket is empty, and Eve did
not run. No prior-cycle queue (`checks-1.json`) exists to carry forward.

## Alice

Consensus lens, implementation-aware, incremental. No issues found. She
verified the cycle-1 fixes: R1 and R3 (missing mutant file) are resolved at
`vetting.py:60`, with a parametrized test that fails at base; R2 (null mutant)
is resolved, and its fixture test passes at base by design because it checks
the fixture, not harness code. R4 to R12 stay settled. No regression in the
scoped diff.

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Blind lens, PRD-only. He found the code himself and relied on the supplied
test gate result. Three Low findings (R4, R5, R6). He checked the `Spec`
fields, both vet checks, check order and nulls, the record contract, `_admit`,
the report lines and the runbook against the spec, and found them correct.

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox. First dispatch,
inlined prompt, resumed thread, exit 0. Four findings: three Medium (R1, R2,
R3) and one Low (R7).

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: fail
R11: pass
R12: pass
R13: pass

FIX:
- Null mutant changes other inputs — skills/use-qwen/scripts/test_run_eval_vet_coverage.py:382 — Add a `None`-only return branch and preserve the original behavior for other inputs.
- Unreadable patch stops coverage — skills/use-qwen/scripts/eval_harness/vetting.py:60 — Handle the read error, preserve the failed apply result, and test that later behaviors still run.

VERIFY:
- (none)

KNOWN:
- Base replay overlays the fixture fix — Task 7 changes test data only. Replaying against old production code leaves the corrected fixture in place.
- Duplicate dispatch completions — Dispatch logging is outside the eval harness rework.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Frontend and design specialist, generalist here (backend=copilot
model=gemini-3.8-flash). He read the context, the diff and the changed
modules, ran the coverage, side_effects, vet and runbook-match test files,
and ran the skill validator with `braid --check`. No issues found.

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

## Decision gate

The cycle converges: no Critical or High finding remains, and
`autopilot gate --require-codex-guard --assert-constraint-met` exited 0.

Discard (recorded in the settled-decisions ledger; `review-close
--batch-id decision-gate` applied with every row as `discard`, no task):

- R1: confirmed by reading the fixture (`list(corrections or ())` maps `0`
  and `False` to `[]`). It is a test-fixture fidelity nit: the oracle tests
  neither input, so the vet-level assertions do not change. Single-voice Medium.
- R2: single-voice Medium. A mutant patch is the maintainer's own sealed
  input, and an unreadable file fails loud instead of recording a false pass.
- R3: by design. The test checks a test fixture, not harness code, so it
  passes at base; Bob's own KNOWN bucket and Alice say the same.
- R4, R5, R7: single-voice Low. R5 is the deliberate cycle-1 rework choice;
  R7 is autopilot telemetry, outside this PRD.
- R6: settled re-raise of the cycle-1 discard R12 at the same line.

Tail sweep: skipped. Every Medium/Low row is single-voice, so none is selected.

Verdict: 7 findings
Tests: 5344 passed, 0 failed, 12 skipped (reused from last-verification.json at 116ddb6)
