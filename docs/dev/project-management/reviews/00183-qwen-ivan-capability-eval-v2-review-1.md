---
prd: docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md
review: 1
date: 2026-12-13
head_sha: ed448a8f172b69faec21c26aeba967d33b8ef54e
codex_thread_id: 01a27169-f3d3-77d0-98e5-2c8c6b1bca5d
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 04cc9592
  carl: f60b4f7a
---

# Review: 00183-qwen-ivan-capability-eval-v2

Diff range: `a172a2339936cdb7280153b7aca615e2f373957a..ed448a8f172b69faec21c26aeba967d33b8ef54e`

codex_rung_guard: not fired

## Review Summary

Reviewed: 5 completed tasks
PRDs checked: 00183-qwen-ivan-capability-eval-v2

Cycle 1 ran the full roster in one dispatch. Every reviewer reported on the first attempt, with no retry and no fallback. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors.

Diff scope: the staged diff for `work_start_sha..HEAD` was 7.5 MB, mostly the sealed task trees and per-attempt transcripts of the evidence bundle, and it also held unrelated commits from other sessions (backup-cricut-projects, follow-up, backlog PRDs 00201-00228, debrief-meeting deps). The gate narrowed it to PRD 00183's own files: bundle top-level files, per-attempt `attempt.json`, design doc, PRD, `approved-models.txt` and `CHANGELOG.md` (413 KB). The full diff is kept at `docs/dev/tmp/review-diff-c1-full.diff`. Alice, Blake and Carl could read the excluded bundle trees in the repo; Bob saw only the inlined scoped diff (680 KB prompt).

Mechanical blocks: the fail-first replay named two Cricut tests that pass at base (`skills/backup-cricut-projects`); that change is outside PRD 00183 and the finding is absorbed as R20/R25. The tautological-shape block raised no other `[MECH]` line.

Test gate: the suite run this cycle ended `5391 passed, 1 failed, 12 skipped`. The one failure is `scripts/test_public_doc_paths.py::test_tracked_project_management_documents_carry_no_personal_home_prefix`, offender `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/11-refuse-pre-check-vettings/oracle/skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:223` (R1, R6). The build session recorded `gate.py PASS 5392 FAIL 0` and `test_public_doc_paths 25 passed`, so the offender entered the tracked tree after that run or the gate ran before the final export.

Consolidation: `consolidate_findings.py`, no ledger flags (cycle 1, no ledger file). It merged citations that matched only after suffix stripping in rows R2, R3 and R4.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt, 680,391 bytes; thread `01a27169-f3d3-77d0-98e5-2c8c6b1bca5d`)
- Carl: ✅ Available (backend=copilot model=gemini-3.8-flash)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/4] | 🟠 | Gate fails and the PRD acceptance "`uv run pytest scripts/test_public_doc_paths.py` passes" is unmet. `uv run pytest scripts/test_public_doc_paths.py` fails with one offender, in the task 11 oracle copy. The fixture uses `me` as its home directory name. The scanner at scripts/test_public_doc_paths.py:29 allows only `you`, `...`, `runneradmin` and `RUNNER~1` as generic names, so `me` counts as personal. The line is a placeholder, not a leak: the same string sits in the source test outside the scanned tree. The privacy pass (protocol.md:841-868) only rewrote `/Users/<name>` and the bare user name, and never ran or recorded this test. This is the only failure in the suite (5391 passed, 1 failed), so the PRD exit criterion "`gate.py` ends with FAIL 0" is also unmet. Suggested fix: rewrite the placeholder to `/home/you/proj` in the exported oracle copy only, regenerate `verify-copy.txt`, and record the oracle digest drift in protocol.md § Privacy and § Evidence archive. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/11-refuse-pre-check-vettings/oracle/skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:223 | 5 | ALICE, BLAKE, CARL |
| R2 | [2/4] | 🟠 | 2 of 24 attempts (12-qwen-a1 and 12-sonnet-a1) have no blind review, because the generated frontend build files carry screen words (protocol.md:691-699, audit.jsonl:23-24). Allowed by the design and recorded honestly; both attempts are FAIL, so no accepted count changes. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/audit.jsonl:23 | 4 | ALICE, BLAKE |
| R3 | [2/4] | 🟡 | The committed protocol.md keeps stale operator narrative that contradicts the final state. protocol.md:153-155 says "Multi-file slot 12 is open: shortfall", and :163-164 says "copy these into protocol.md § Deviations from 00050". protocol.md:194-195 says slots 3 and 4 are open. protocol.md:564-571 (§ Replacements) says "slot 3 open" and "slot 4 open", although tasks 3 and 4 were later filled (protocol.md:305-319). The replacement lines for slots 3 and 4 therefore do not record what replaced the task, which the design requires. protocol.md:520-522 still reads "the coordinator should confirm or replace the task", while § Deviations (protocol.md:597-602) records the departure as final. Trim or update these lines. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:153 | 2 | ALICE, BLAKE |
| R4 | [2/4] | 🟡 | The nonzero-exit oracle accepts any exception via `raises(Exception)`, so an unrelated failure can satisfy the direct assertion. (Five tests in task 10, lines 871-908; sealed historical oracle text.) | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/10-raise-on-failed-pr-probe/oracle/skills/brush/scripts/test_brush_scripts.py:871 | general | BOB, CARL |
| R5 | [1/4] | 🟠 | `side_effects` did not do its job on the same failure mode PRD 00182 targeted. The spec defines `candidate_cmd` as "the plain test command an engine would type in that repo", for example `uv run pytest <oracle>` for a uv project. The three gems tasks (4, 8, 12) use `uv run --offline --no-project --with ... python -m pytest`. Both engines on task 12 typed `uv run pytest` and `uv sync`, which rewrote 46 tracked build files each. Both attempts ended `FAIL:stray-edit`, and `vetting.json` still says stray `[]`. This is the 00050 task 4 failure again, so the gate-gap fix did not hold. The recurrence is documented in comparison.md:47 and comparison.md:169. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/12-show-host-link-problems-in-tui/spec.json | 12 | BLAKE |
| R6 | [1/4] | 🟠 | The reviewed revision fails the PRD exit gate. The supplied suite reports 5391 passed, 1 failed, and 12 skipped, so T5 cannot close. | N/A | 5 | BOB |
| R7 | [1/4] | 🟠 | The continuity record lacks the required post-run `/props` sample and the provider URL resolved by the harness. Matching config hashes support continuity, but the design treats a missing sample as unverified. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/server-continuity.txt:39 | 3 | BOB |
| R8 | [1/4] | 🟠 | Task 12 passed vet with a `--no-project` command. Both engines used the project setup, regenerated tracked frontend files, and failed for stray edits. The candidate command missed the same environment failure that motivated PRD 00182. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:47 | 2 | BOB |
| R9 | [1/4] | 🟠 | Task 4 combines patch and open handler behavior in one mutant that breaks only open. Qwen left the patch handler returning the legacy dict and still passed the gate, demonstrating a gap in the required behavior coverage. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/audit.jsonl:7 | 1 | BOB |
| R10 | [1/4] | 🟠 | Task 6's no-extra-file oracle checks only `prds/`. Qwen left `.prd-claim.lock` in the parent directory and passed the gate, so the killed mutant does not establish coverage of the stated requirement. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/audit.jsonl:11 | 1 | BOB |
| R11 | [1/4] | 🟠 | Task 11 replaced the fresh-record admission invariant after its scratch mutant interfered with shared fixtures. The protocol acknowledges that design Q2 requires retaining the invariant and adding a named pre-existing check or replacing the task. The reported 7/7 excludes that invariant. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:1 | 2 | BOB |
| R12 | [1/4] | 🟡 | protocol.md is 868 lines of hand-written text, over the 800-line limit. The chunk-by-chunk build narrative (protocol.md:157-554) is the part to cut. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:868 | 2 | ALICE |
| R13 | [1/4] | 🟡 | Q6 (design Review log) asked for one definition of "raw gate PASS", recorded in protocol.md and used everywhere. protocol.md § Scoring rules (protocol.md:615-628) never defines it. comparison.md:43-44 defines it as `gates.gate.rc == 0` and not timed out. The headline figure "Raw gate PASS: 12 of 12" (comparison.md:15) is therefore not the T2 definition (harness outcome == PASS), under which it would be 11 of 12, because task 12 is `FAIL:stray-edit` for both engines. The choice should be written into protocol.md § Scoring rules. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:15 | 5 | ALICE |
| R14 | [1/4] | 🟡 | `run_eval_harness.py verify` on the committed bundle exits 1, with 12 missing templates and 24 digest mismatches. The criterion names the evidence dir and a restored archive, so this is arguably in spec. The private archive sha256 matches protocol.md:803 and the committed bundle fails as recorded in verify-copy.txt. The committed bundle therefore cannot be checked by its own verifier. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/verify-copy.txt | Phase 2 | BLAKE |
| R15 | [1/4] | 🟡 | The spec says `approved-models.txt` differs only by "the one added Qwen4 line". The commit added 6 lines, which are 5 comment lines plus the model line (commit 367d33f). `default-model.txt` is unchanged. | skills/use-qwen/scripts/approved-models.txt:35 | Phase 2 | BLAKE |
| R16 | [1/4] | 🟡 | The answer-access audit cleared `2-qwen-a1` after it listed a toolchain directory outside its clone. The written rule flags outside-clone reads and listings. Applying that rule changes the exclusion count, while this attempt's blocking review already keeps it out of the accepted count. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/answer-access.jsonl:3 | 4 | BOB |
| R17 | [1/4] | 🟡 | The PRD requires blind review of every diff. The design permits `unverifiable` rows without a call, and the run used that exception for both task 12 diffs. The bundle records 22 reviews and 2 skipped calls, so the closure record needs to resolve the conflict explicitly. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:30 | 4 | BOB |
| R18 | [1/4] | 🟡 | The PRD overview still requires the qualified Q6 model, while its run command and the executed record use the authorized Qwen4 Q4 model at `high`. The stale requirement makes the PRD contradict its own acceptance contract. | docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md:28 | general | BOB |
| R19 | [1/4] | 🟡 | The 868-line protocol mixes final task status with interim reports of empty slots and a pending coordinator ruling. Move dated checkpoints to an appendix and give the final status and disposition once. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:1 | general | BOB |
| R20 | [1/4] | 🟡 | Touched tests pass against pre-change code: test_backup_does_not_overwrite_a_list_that_it_did_not_write, test_backup_stops_when_there_is_nothing_to_copy | skills/backup-cricut-projects/scripts/test_cricut_projects.py:166 | general | CARL, mech-check |
| R21 | [1/4] | ⚪ | protocol.md points to files that are not in the committed bundle as if they sat "beside this file": `reviews/calls/`, `reviews/dryrun/`, `reviews/final/`, `candidates.md` and `rejected/`. protocol.md:826-829 says these were not exported. Reword the references as "archive only". | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:636 | 4 | ALICE |
| R22 | [1/4] | ⚪ | The task 10 oracle has five tests that use `pytest.raises(Exception)`. This is verbatim sealed oracle text and cannot be edited. protocol.md § Task 10 notes should say a candidate that raises the wrong exception type can pass the gate. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/tasks/10-raise-on-failed-pr-probe/oracle/skills/brush/scripts/test_brush_scripts.py:871 | 10 | ALICE |
| R23 | [1/4] | ⚪ | Task 6's oracle is race-based, with 16 forked writers, and the protocol admits "a flaky pass stays possible in principle" (protocol.md:263-265). | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:263 | 6 | BLAKE |
| R24 | [1/4] | ⚪ | The generated evidence report is 1,338 lines, above the 800-line rubric limit. It is an output of the existing harness and preserves the per-attempt evidence. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/evidence.md:1 | 5 | BOB |
| R25 | [1/4] | ⚪ | The fail-first replay reports three tests passing at base in the Cricut change and names two of them. The Cricut change is outside the PRD-scoped diff. | skills/backup-cricut-projects/scripts/test_cricut_projects.py:166 | general | BOB |

## Verification-check queue

No queue file written this cycle. Bob's VERIFY items name no exact runnable command (they describe procedures), so none qualifies under `references/output-formats.md` § Verification-check queue; they stay ordinary findings. No prior-cycle queue exists to carry forward.

## Alice

Consensus lens, implementation-aware. Seven findings (1 High-orange, 3 Medium, 3 Low): the test-gate failure from the task 11 home path fixture (R1), stale operator narrative and length of protocol.md (R3, R12), the undefined "raw gate PASS" (R13), references to files not in the bundle (R21), the `raises(Exception)` oracle (R22) and the two unreviewed task 12 attempts (R2). She recomputed the comparison.md figures (accepted 4 vs 2, discordant pairs 2, blocking counts 7 and 9, wall totals, medians, engine-order table) and found no mismatch. She also confirmed `run.json` effort `high`, equal pre-run and post-run server records, one added Qwen4 line in `approved-models.txt`, an unchanged `default-model.txt` and a clean privacy scan for the user name, personal name and token shapes.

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
R13: fail

## Blake

Blind lens, PRD-only. He found the code himself. Findings: the test-gate failure (R1), the recurrence of the 00050 task 4 stray-edit failure on task 12 (R5), the two unreviewed task 12 attempts (R2), tasks 3, 4 and 11 patched past the vet rule (R3 area, protocol.md:371), `verify` exiting 1 on the committed copy (R14), six lines added to `approved-models.txt` where the spec says one (R15), no reviewer model field per `audit.jsonl` row, and the race-based task 6 oracle (R23).

Checked and fine, by his report: all 12 `vetting.json` files have `ready` true, `side_effects.command == "candidate"`, stray `[]`, and a non-empty `coverage` with every entry killed; 4 repos, Python and Bash, a 6/6 single/multi split in the required order; `run.json` matches the spec flags and Qwen runs first on tasks 1, 3, 5, 7, 9, 11; pre-run and post-run server records equal; all 22 reviews used codex with one model and no Anthropic or Qwen reviewer; `default-model.txt` unchanged; `audit.jsonl` has 24 rows and `blind-map.json` has 22 labels.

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

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox. First dispatch, inlined scoped prompt, exit 0. Fourteen findings: the failed gate (R6), the missing post-run `/props` sample and provider URL (R7), task 12 vetting (R8), task 4 and task 6 oracle coverage gaps (R9, R10), the replaced task 11 invariant (R11), the answer-access ruling for `2-qwen-a1` (R16), the blind-review conflict (R17), the stale PRD overview (R18), five `raises(Exception)` oracle tests (R4), protocol.md structure (R19), the 1,338-line generated evidence report (R24) and the Cricut replay (R25).

R1: fail
R2: fail
R3: pass
R4: fail
R6: pass
R7: pass
R8: pass
R9: fail
R10: fail
R11: fail
R12: pass
R13: fail

FIX:
- Apply the written answer-access rule to the confirmed outside-clone listing and regenerate the exclusion counts — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/answer-access.jsonl:3 — Preserve the original audit as evidence of the adjudication.
- Reconcile the blind-review requirement with the two no-call rows — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:30 — Record the review shortfall in the closure status unless the governing requirement explicitly accepts those rows.
- Align the overview with the authorized model and effort — docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md:28 — Name Qwen4 Q4 at `high` throughout.
- Simplify the protocol — docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/protocol.md:1 — Keep the final selection and rulings in the main sections and preserve interim checkpoints in an appendix.

VERIFY:
- Failed suite gate — Identify the failed test from the supplied run, compare that exact test at `a172a2339936` and the reviewed revision, and require `uv run python scripts/gate.py` to end with `FAIL 0` before closure.
- Server continuity — Check the archived post-run probe output for the loopback `/props` response and the run-time provider-resolution record. Apply the design's unfinished rule if either required record is absent.
- Task 12 qualification — Run the recorded project setup and narrow tests on a fresh canonical clone and compare `git status --porcelain --untracked-files=all` before and after. Keep the original attempt outcomes.
- Task 4 coverage — Apply a scratch mutant that changes only successful `handle_patch` back to the legacy dict and run the sealed oracle. Record the qualification shortfall if it survives.
- Task 6 coverage — Apply a scratch mutant that leaves the lock in the parent of `prds/` and run the sealed oracle. Record the qualification shortfall if it survives.
- Task 11 invariant — Run the fresh-record admission mutant with the scratch fixture setup isolated from the admission check and verify that the named admission test fails as a test failure. Record the qualification shortfall if no eligible check kills it.

KNOWN:
- Task 10 nonzero-exit assertion — The test is a sealed historical oracle. Changing it would alter the experiment input.
- Task 10 error-object assertion — The test is a sealed historical oracle. Changing it would alter the experiment input.
- Task 10 malformed-JSON assertion — The test is a sealed historical oracle. Changing it would alter the experiment input.
- Task 10 timeout assertion — The test is a sealed historical oracle. Changing it would alter the experiment input.
- Task 10 missing-`gh` assertion — The test is a sealed historical oracle. Changing it would alter the experiment input.
- Generated evidence length — Splitting the generated report requires a harness change outside this evidence-only PRD.
- Cricut replay — The tests belong to a separate change outside PRD 00183.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Frontend and design specialist, generalist here (backend=copilot model=gemini-3.8-flash). He ran the test gate and `test_public_doc_paths.py` himself, confirmed the failing offender and reported six findings: the gate failure (R1), five `raises(Exception)` oracle tests (R4) and the Cricut replay (R20). His output file also holds his tool transcript before the findings; only the `[CARL]` lines were consolidated.

R1: pass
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

Verdict: 25 findings
Tests: 5391 passed, 1 failed, 12 skipped (suite run this cycle, exit 1, treated as failed)
