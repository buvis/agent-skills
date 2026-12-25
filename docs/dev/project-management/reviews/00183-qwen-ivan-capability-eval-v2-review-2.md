---
prd: docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md
review: 2
date: 2026-12-16
head_sha: 4af24bfcfdda36ab1da9da359b48deb878963528
codex_thread_id: 01a27169-f3d3-77d0-98e5-2c8c6b1bca5d
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: failed
dispatch_rows:
  bob: 62895050
  carl: 4d2ff309
---

# Review: 00183-qwen-ivan-capability-eval-v2

Diff range: `ed448a8f172b69faec21c26aeba967d33b8ef54e..4af24bfcfdda36ab1da9da359b48deb878963528`

codex_rung_guard: not fired

## Review Summary

Reviewed: 9 completed tasks (incremental review of the cycle 1 rework, tasks 6-9)
PRDs checked: 00183-qwen-ivan-capability-eval-v2

Cycle 2 is incremental. Bob resumed his cycle 1 codex thread. Alice and Blake ran as native subagents. Blake stayed blind. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors. The staged diff was 58 KB and needed no path scoping.

Carl failed: `gemini-run.sh` exited 1 (backend=copilot model=gemini-3.8-flash, "Model is not available"). This is a one-off runtime failure, not exit 4, so Carl is not latched for the batch. The same model worked in cycle 1. A retry with the same configuration would fail the same way, so none ran. The cycle continues with three reviewers. Carl's dispatch row is closed as an error.

Test gate: `review-stage` reused the recorded verdict from `71fcaf4`. That verdict predates the cycle 1 review file (commit `cc3c29d`). Alice and Blake each ran `scripts/test_public_doc_paths.py` at HEAD and got 1 failed, 24 passed. The offender is the cycle 1 review file itself (R1 below). The reused counts therefore do not describe HEAD.

Consolidation: `consolidate_findings.py` with `--ledger` and `--ledger-dismiss BLAKE`. It merged citations that matched only after suffix stripping in rows R2, R3 and R4. Five Blake rows were auto-dismissed against the settled ledger (listed below). One row of the cycle 1 consolidation (the 1/3 Bob row on the dispatch telemetry mirrors, R9) is Bob's alone and was not dismissed by the filter.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt, 205,329 bytes; resumed thread `01a27169-f3d3-77d0-98e5-2c8c6b1bca5d`)
- Carl: ❌ Failed (exit 1, backend=copilot model=gemini-3.8-flash not available; one-off, not latched)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/3] | 🟠 | Rework regression: the cycle 1 review record quotes the fixture home path with a personal-name placeholder at lines 50 and 82. `uv run pytest scripts/test_public_doc_paths.py` now fails with 2 new offenders (review-1.md:50 and :82), 1 failed and 24 passed. The oracle copy fix from cycle 1 is correct, but the PRD acceptance "`test_public_doc_paths.py` passes" and the exit criterion "`gate.py` ends with FAIL 0" are unmet again. The 5392 PASS figure was taken at 71fcaf4, before that file existed. Fix: rewrite the two occurrences to the generic `you` form or drop the literal, then rerun the gate at the new HEAD. | docs/dev/project-management/reviews/00183-qwen-ivan-capability-eval-v2-review-1.md:50 | 9 | ALICE, BLAKE, BOB |
| R2 | [3/3] | 🟠 | The new § Deviations bullet says task 3's dropped `worktree_removed` requirement "departs from the 'replaced, never patched past the check' rule". The next bullet (protocol.md:617-620) says it was dropped before the first vet, which the design permits. Reword so the departure is stated only for task 4 and the task 11 invariant. Alice rated this ⚪ and Bob 🟡; Blake's 🟠 targets the recorded deviations themselves, which the protocol already discloses. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:612 | 7 | ALICE, BLAKE, BOB |
| R3 | [2/3] | 🟠 | The late `/props` probe corroborates server identity. The continuity record still says "Continuity holds" and gives no ruling on the design rule that a missing or ambiguous post-run sample "leaves continuity unverified, which is treated as a mismatch". Add an explicit user or coordinator ruling that waives it, or record the unverified status. Alice rated this 🟡. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/server-continuity.txt:48 | 8 | ALICE, BOB |
| R4 | [2/3] | 🟠 | The task 6 oracle's no-extra-file check looks only under `prds/`. Qwen left `.prd-claim.lock` in the parent directory and passed the gate. The oracle is also race-based. Both points are recorded in comparison.md:184-185; the sealed oracle cannot change. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:185 | 6 | BLAKE, BOB |
| R5 | [1/3] | 🟠 | Two of the 24 attempts (12-qwen-a1, 12-sonnet-a1) have no blind review. Their audit.jsonl rows are `unverifiable` with no call. The PRD says every attempt is reviewed blind; the metric holds for 22. comparison.md:183 admits this. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/audit.jsonl:23 | Phase 1 | BLAKE |
| R6 | [1/3] | 🟠 | The comparison now explains both missing blind calls. The PRD still requires blind review of every diff. Record that requirement as unmet in the closure status. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:183 | 6 | BOB |
| R7 | [1/3] | 🟡 | The continuity record lacks a post-run `/props` sample and the provider URL as run.json records it. The verdict rests on equal PID, lstart, command line, model id and Pi config hashes. Blake judges that sufficient and the gap honestly recorded. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/server-continuity.txt:49 | 1 | BLAKE |
| R8 | [1/3] | 🟡 | The task 11 export check now reports `oracle` where it previously reported `spec`, though the rework changed only the oracle. The unchanged mismatch total does not show the earlier spec drift cleared. Compare both digests independently and record both. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/verify-copy.txt:8 | 9 | BOB |
| R9 | [1/3] | 🟡 | Both telemetry mirrors add two `ok` end rows each for Bob and Carl, although the cycle 1 review report records one dispatch with no retries. The last-row convention changes Bob's recorded duration from 162 s to 598 s and Carl's from 477 s to 599 s. | docs/dev/project-management/autopilot/ledger/dispatch-metrics.jsonl:3468 | general | BOB |

### Auto-dismissed (ledger)

- [BLAKE] 🟠 `candidate_cmd` is not the plain test command an engine would type; both engines on task 12 typed `uv run pytest` and `uv sync`, both ended FAIL:stray-edit while vetting.json shows `stray: []`. | File: docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/12-show-host-link-problems-in-tui/spec.json:15 — task 12 stray-edit recurrence is an experiment result, documented in comparison.md:47 and :169; harness follow-up belongs to a new PRD
- [BLAKE] 🟡 The approved-models.txt diff is 6 added lines, not one. | File: skills/use-qwen/scripts/approved-models.txt:35 — PRD 00183 line 171 allows the one added Qwen4 line; the comment lines belong to it, default-model.txt unchanged
- [BLAKE] 🟡 The PRD overview still says the evaluation requires the qualified Q6 model on port 8002. | File: docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md:39 — single-voice, stale overview wording only
- [BLAKE] ⚪ protocol.md is 892 lines and refers to archive-only files as sitting beside it. | File: docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:636 — single-voice, wording
- [BLAKE] ⚪ Verified-as-in-spec list (vetting.json, numbering, repos, run.json, server PID, reviewer model, comparison tables, no promotion threshold). | File: N/A — duplicate of R1; the R1 fix task closes it

## Verification-check queue

No queue file written this cycle. Bob's VERIFY items describe procedures, not exact runnable commands, except the public-path test. Alice and Blake already ran it and reported 1 failed, so the item is covered by R1. No prior-cycle queue file exists to carry forward.

## Alice

Consensus lens, implementation-aware. Three findings: the new review record repeats the failing fixture string (R1), the R7 rework discloses the continuity gap but gives no ruling (R3), and the Deviations wording on task 3 (R2). She verified cycle 1 R1 (oracle copy, `home/you` the only hit under the bundle), R2/R9/R10 (disclosed in comparison.md:183-185), R3 (stale narrative gone), R11 (final departure recorded) and R7 (partly resolved).

R1: pass
R2: pass
R3: pass
R4: fail
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Blind lens, PRD-only. Nine findings; five were auto-dismissed against the ledger. He reproduced the failing public-path test at HEAD (R1), restated the 22-of-24 blind-review shortfall (R5), the task 6 oracle gap (R4), the continuity gap (R7) and the deviations (R2). He verified in the bundle: 12 vetting.json files with clean side_effects and killed mutants, the single/multi order, four repos, run.json against the spec, equal server PID and lstart, one non-Anthropic non-Qwen reviewer model for 22 rows, and no promotion threshold.

B1: fail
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
B16: fail
B17: pass
B18: pass
B19: pass

## Bob

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox, resumed thread. First dispatch, exit 0. Nine findings: the cycle 1 review file repeats the failing fixture (R1), the continuity gap (R3), the 22-of-24 blind shortfall (R5, R6), the task 4 and task 6 coverage gaps (R4), the task 11 invariant (KNOWN), the protocol wording (R2), the task 11 digest inventory (R8) and duplicate telemetry end rows (R9).

FIX:
- Continuity disposition — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/server-continuity.txt:65 — Preserve the samples and raw outcomes, mark the Qwen attempts invalid under the design, and record the PRD as unfinished.
- Blind-review completion — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:183 — State that the every-diff requirement remains unmet and retain both no-call verdicts.
- Vetting chronology — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:613 — Remove the duplicate summary and describe task 3 as a pre-vet omission and task 4 as a coverage gap.

VERIFY:
- Public-path gate — At `4af24bf`, run `uv run pytest scripts/test_public_doc_paths.py::test_tracked_project_management_documents_carry_no_personal_home_prefix` and check whether it reports the newly tracked review document.
- Task 11 digest inventory — Compare the exported `spec.json` byte-for-byte with the archived original via `diff -u`, compare the exported oracle tree with `diff -ru`, and reconcile both results with `verify-copy.txt:8` and `verify-copy.txt:29`.
- Duplicate dispatch end rows — Run `rg -n '04cc9592|f60b4f7a' docs/dev/project-management/autopilot/dispatch-metrics.jsonl docs/dev/project-management/autopilot/ledger/dispatch-metrics.jsonl` and match each end timestamp to the corresponding archived completion or retry event.

KNOWN:
- Task 4 patch-success coverage — Changing the sealed oracle would alter the historical experiment input. The coverage requirement remains unmet.
- Task 6 lock-file coverage — Changing the sealed oracle would alter the historical experiment input. The coverage requirement remains unmet.
- Task 11 fresh-record admission invariant — Restoring the invariant requires qualification of a task with that invariant intact. The existing run cannot supply that evidence.

R1: fail
R2: pass
R3: pass
R4: fail
R6: pass
R7: pass
R8: pass
R9: fail
R10: fail
R11: pass
R12: pass
R13: fail

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Failed. `gemini-run.sh` exited 1 with "Model gemini-3.8-flash is not available" (backend=copilot). No output was produced and no retry ran, because the same configuration would fail again. Not latched: exit 1 is a runtime failure, not exit 4.

Verdict: 9 findings
Tests: 5392 passed, 0 failed, 12 skipped (reused from last-verification.json at 71fcaf4)
