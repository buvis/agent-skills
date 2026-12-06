---
prd: docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md
review: 4
date: 2026-12-06
head_sha: b10fe12258010981e4f53428bdc747a84be05ceb
codex_thread_id: 01a245e4-72c9-75c3-8c3e-09445f56a245
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 9d7af313
  carl: d59b9bab
---

# Review: 00050-qwen-ivan-capability-eval-v1 (cycle 4, incremental)

Diff range: `8b9ee521c34d58597d6a12f83d64953bed6f44a5..b10fe12258010981e4f53428bdc747a84be05ceb`

codex_rung_guard: not fired

## Review Summary

Reviewed: 13 completed tasks (incremental: cycle-3 rework tasks 11-13 since cycle 3)
PRDs checked: 00050-qwen-ivan-capability-eval-v1

### Agent Status

- Alice: ✅ Available (consensus lens, legacy engine)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, resumed cycle-3 thread, doubt lens D1-D5 + de-slop)
- Carl: ✅ Available (copilot backend, model `gemini-3.8-flash`)
- Eve: ⏸️ Disabled: `doubt_reviewer: codex` and no codex-implemented task, so the codex doubt-roster guard did not fire.

### Staging and scope notes

- `autopilot review-stage` staged cleanly: `errors: []`, `pack: ok`. Gate verdict `stale`, so the suite ran this cycle.
- The incremental range touches code (`skills/purge-devtmp/`), so the Tests line carries counts, not the docs-only form.
- Bob's prompt was rebuilt in the inlined shape (270 KB). His dispatch row's `prompt_bytes` measures the staged render, so it understates what codex received. The row was not reopened.
- **Consolidation (fail loud).** `consolidate_findings.py` ran and reported one suffix-stripped merge on row 1: `adjudication.md:168` (Alice 🟠), `adjudication.md:160` (Alice 🟡) and `adjudication.md:173` (Bob 🟠). These three citations are one defect — the false "affects both attempts equally" premise and the R4 disposition it drives — so the merge was kept rather than split, and R1 carries the 🟠 severity and the `[2/4]` consensus. All other rows are the script's output unchanged.
- **Mechanical checks.** One `[MECH]` replay line (3 of 5 touched purge-devtmp cases pass against the pre-change code). Bob raised the same fact at the same file and test, so it was absorbed onto R9 and `mech-check` is appended to its finders. No tautological-shape lines.
- **Carry-forward.** Cycle 3 wrote no `-checks-3.json` queue file, so nothing was carried forward.
- **Bob's VERIFY bucket is `(none)`**, so no `-checks-4.json` queue file was written for cycle 4.
- The ledger auto-dismissed five Blake rows (listed below), including his re-raise of the cycle-2 settled "whole copy" deferral and his single-voice re-raise of the adjudicated-headline framing.
- Carl ran `uv run pytest skills/purge-devtmp/scripts/`, `validate_skill.py`, `braid --check` and the full suite inside his lane; none changed tracked files.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/4] | 🟠 | The new "Precision note" in adjudication.md says the julianday() millisecond rounding "affects both task-6 attempts equally - neither stores or compares at a coarser precision than the other". That is false against the bundled patches. Only Sonnet uses julianday(): 6-sonnet-a1/diff.patch:71 (`julianday(claimed_at) >= julianday(?)`), with microsecond isoformat values bound at :75. Qwen compares the isoformat strings directly (6-qwen-a1/diff.patch:55 `claimed_at > ?` and :58 `claimed_at <= ?`), which keeps full precision. So the sub-millisecond rounding gap is Sonnet-only, and the "one standard" justification for leaving Sonnet "accepted" rests on a wrong premise. Either correct the claim and record what each attempt actually does, or re-judge Sonnet's task-6 disposition. This feeds the Qwen 4 of 5 vs Sonnet 5 of 5 headline and the rescue path. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:168 | 9 | ALICE, BOB |
| R2 | [1/4] | 🟠 | Task 3 was sealed `ready` with an oracle that does not test its own stated behavior. The spec's task_text requires a non-zero exit for any non-list `corrections`. The oracle tests only a string and a non-dict entry. Both engines passed the gate while accepting malformed values (Qwen: `false`, `0`, `""`, `{}` and `null`; Sonnet: `null`). The PRD says a gate gap must exclude the task before dispatch. Success metric: "every intended implementation behavior has an independent acceptance check". The run disclosed the gap and then treated it as an oracle gap, so the headline keeps task 3 accepted for both engines. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/3-reject-malformed-meeting-inputs/spec.json:13 | 1 | BLAKE |
| R3 | [1/4] | 🟠 | Task 4 was dispatched although its environment was broken. Running the tests under `uv run` rewrites tracked frontend build output. Both engines ended `FAIL:stray-edit`, and the task was disqualified only after the run. The PRD requires broken environments to be disqualified before dispatch. The scored sample is therefore five pairs, not the six the success metric requires. The run discloses this, but the metric is missed. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:22 | 1 | BLAKE |
| R4 | [1/4] | 🟠 | Task 6 passed vet with two oracle gaps. The oracle never tests the exact `max_age` boundary through `claim(max_age=...)`. It also never races a concurrent stale reclaim. The sealed canonical patch breaks the spec's atomic-claim invariant on that path (separate SELECT, then DELETE, then INSERT). I confirmed the Qwen diff takes over a claim at exactly `max_age`. The oracle calls that claim live. The gate could not catch this. The comparison itself calls the task 6 qualification "inconclusive on atomicity". | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/6-qwen-a1/diff.patch:55 | 1 | BLAKE |
| R5 | [1/4] | 🟡 | Scope: this range also commits an unrelated purge-devtmp fix (regex change in skills/purge-devtmp/scripts/purge_devtmp.py:16, SKILL.md prose, a parametrized test, and a CHANGELOG line). It is not PRD 00050 work, so it adds review surface to an evidence-only PRD. The change itself is sound. The SKILL.md sentence "hex hashes do not keep a file" overclaims slightly, because a hash path part that starts with five digits followed by a non-digit still matches. | skills/purge-devtmp/SKILL.md:36 | general | ALICE |
| R6 | [1/4] | 🟡 | A loose Git object whose filename starts with `00123a` still matches PRD 00123 because the path separator satisfies the left boundary and `a` satisfies the right boundary. Exclude Git object IDs from PRD-number matching and add a prefix case alongside the existing middle-of-hash case. | skills/purge-devtmp/scripts/purge_devtmp.py:16 | general | BOB |
| R7 | [1/4] | 🟡 | The ASCII-only lookbehind treats `é` as a separator, so `café00123.conf` stays live despite the documented alphanumeric rule. Use a Unicode-aware alphanumeric boundary that still permits `_` as a separator, and cover both cases. | skills/purge-devtmp/scripts/purge_devtmp.py:16 | general | BOB |
| R8 | [1/4] | 🟡 | The path-classification test creates and ages five files solely to supply a relative path and timestamp. Pass `Path(name)`, a fixed `now`, and an old timestamp directly to `classify`. This preserves all five assertions. | skills/purge-devtmp/scripts/test_purge_devtmp.py:90 | general | BOB |
| R9 | [1/4] | 🟡 | The fail-first replay found that three of five purge cases pass against the base. Those three protect existing live-PRD filename forms. The two stale-file cases fail against the base and pin the fix. Retain the compatibility cases and distinguish them from regression evidence. This purge behavior is separate from PRD 00050. | skills/purge-devtmp/scripts/test_purge_devtmp.py:90 | general | BOB, mech-check |
| R10 | [1/4] | ⚪ | Carried-over cycle-3 items that the rework did not address, and that the ledger discarded as single-voice or append-only: the adjudication.md intro still says "cycle-1 review findings", and the stale "flagged" entry in assumptions.md:237 has no "superseded" note. They are not re-raised as blockers. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:3 | 9 | ALICE |
| R11 | [1/4] | ⚪ | The operator setup is sound. The calibration record gives `effort: medium`. The bundle's `protocol.md` repeats it with both calibration directories and the server attestation. `run.json` has `declared_effort: medium` and `bound: 1200`. `server-continuity.txt` shows the same PID, flags and model before and after the run. The twelve attempts are all VALID, attempt 1, with the oracle intact. No defect. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:1 | 1 | BLAKE |

### Auto-dismissed (ledger)

- [BLAKE] 🟠 The headline accepted count is not the PRD's definition (driver-authored adjudicated headline vs the attempt records; uneven treatment of the two engines' boundary issues). (adjudication.md:23) - single-voice
- [BLAKE] 🟡 Phase 1 acceptance is not met by `audit.jsonl`: the 6-qwen-a1 claim keeps `verdict: "clean"` although its 72+6 split is unbacked. (audit.jsonl:11) - single-voice; audit.jsonl is a harness record this PRD must not edit (cycle-2 decision), and the cycle-3 R8 fix discloses the same gap in prose
- [BLAKE] 🟡 The committed bundle is not a whole copy of the harness evidence dir; `verify` on the repo copy exits 1. (verify-copy.txt:1) - design decision: design doc 'Module placement' (allowlist export + private archive carries the whole bundle; verify exit 1 on the export is expected) and cycle-1 settled deferral of the same evidence-export point
- [BLAKE] 🟡 `report.md` prints `metadata_error: unavailable` while `run.json` has `null`. (report.md:35) - single-voice
- [BLAKE] ⚪ The latency figures are consistent with the attempt records; no defect. (comparison.md:127) - single-voice

## Alice

Prior-cycle verification: cycle-3 R1 fixed (comparison.md:9 now labels 5 of 6 each as the original unadjudicated tie and leads with the adjudicated 4 of 5 vs 5 of 5); R7 disclosed at comparison.md:22-26; R8 disclosed at adjudication.md:37-42; R5 explained at adjudication.md:32-39. Cycle-3 R4 was NOT resolved correctly - see R1 above. The ledger parses with 39 entries, 11 new for cycle 3; the deferred JSON parses; telemetry JSONL additions are append-only and consistent.

- R1 (🟠) adjudication.md:168 false "affects both attempts equally" premise, and the R4 disposition it drives
- R5 (🟡) unrelated purge-devtmp fix inside an evidence-only PRD's range
- R10 (⚪) carried-over cycle-3 cosmetics the rework did not address

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Verified sound: calibration record, `run.json` against the spec command, identical per-task prompt hashes, all 12 attempts VALID, the 8cbc527 control commit diff empty, recomputed wall-time sums (Qwen 1926.0 s, Sonnet 759.5 s, rescue 1996.2 s).

- R2 (🟠) task 3 sealed `ready` with an oracle that does not test its own stated behavior
- R3 (🟠) task 4 dispatched with a broken environment; scored sample is five pairs, not six
- R4 (🟠) task 6 passed vet with two oracle gaps
- R11 (⚪) operator setup sound
- 5 rows auto-dismissed by the ledger (above)

B1: fail
B2: pass
B3: pass
B4: pass
B5: pass
B6: fail
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: fail
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

FIX: R1 (🟠 the precision note's premise is false; re-judge or correct), R6, R7, R8. VERIFY: (none). KNOWN: R9 (replay compatibility cases, separate from PRD 00050).

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Backend copilot, model `gemini-3.8-flash`. Verified all cycle-3 rework: prior findings R1, R4, R5, R7 and R8 are resolved through explicit disclosures in `comparison.md` and `adjudication.md` without altering sealed harness records; plugin defects are tracked in the batch deferred JSON. The purge-devtmp boundary regex fix is tested, `braid --check` is clean, and the full 5073-test suite passes.

[CARL] ✅ No issues found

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

Verdict: 11 findings
Tests: 5073 passed, 0 failed, 12 skipped (suite run this cycle)
