---
prd: docs/dev/project-management/prds/wip/00183-qwen-ivan-capability-eval-v2.md
review: 3
date: 2026-12-26
head_sha: 309ad15082ebcea03f5c94fce240e1323cc3de7f
codex_thread_id: 01a27169-f3d3-77d0-98e5-2c8c6b1bca5d
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: failed
dispatch_rows:
  bob: b1a4457e
  carl: 3dd0d3e1
---

# Review: 00183-qwen-ivan-capability-eval-v2

Diff range: `4af24bfcfdda36ab1da9da359b48deb878963528..309ad15082ebcea03f5c94fce240e1323cc3de7f`

codex_rung_guard: not fired

## Review Summary

Reviewed: the cycle 2 fixes (`133ca99b`, `31563d9d`) and the full rerun bundle (`d2e1208e`), which no earlier cycle saw.
PRDs checked: 00183-qwen-ivan-capability-eval-v2

Cycle 3 is incremental. A `review-paths` list scoped the staged diff to the PRD 00183 paths, because the range also holds unrelated PRDs. The list left out the rerun `manifest.json` files, the attempt prompts and `baseline.txt`. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors.

Bob ran as three complementary dispatches, because the staged diff (1.77 MB) does not fit the codex context window. All three exited 0. Rows: `b1a4457e` (part 1, resumed cycle 2 thread), `85fbd992` (part 2), `5d65b227` (part 3). No part held these files, and each prompt said so: `prompts/tdd.txt`, `behavior/`, `evidence.md`, `wrapper.txt`, `dispatch-references.json`, `sealed.json`, attempt `progress.log`, `*.rc`, `status.txt`, `ready`, `audit-queue.md`, and the computed function line counts. In the merged verdicts a rule passes only when it passes in all three parts.

Carl failed: `gemini-run.sh` exited 1 (backend=copilot model=gemini-3.8-flash, "not available"). It is a runtime failure, not exit 4, so Carl is not latched. No retry ran, because the same configuration fails the same way. The cycle has three voices.

The fail-first replay did not run (no `--replay-cmd`): the only tests in scope are sealed oracle copies.

Consolidation: `consolidate_findings.py` with `--ledger` and `--ledger-dismiss BLAKE`. Rows R1, R3, R4, R5 and R23 merged citations that matched only after suffix stripping. Two merges hide a separate point. R1 also holds Blake's finding that the comparison redefines "Accepted" (comparison.md:13). R23 also holds Bob's finding that `test_cancel_dismisses_none` passes when the dismissal callback never runs (test_edit_note.py:155). The one `[MECH]` line of the context is in R23. R7 and R14 are one defect, and so are R8 and R24.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; three inlined prompts of 357,541, 493,605 and 543,535 characters)
- Carl: ❌ Failed (exit 1, backend=copilot model=gemini-3.8-flash not available; one-off, not latched)

### Coordinator check of the critical and high rows

Read against the files after consolidation. No row was refuted.

- R2, R3, R7, R8 (critical) hold. `spec.json` states the requirement, and the attempt diffs that break it passed the gate. Task 10: both engines print `root`. Task 5: Sonnet excludes only `sweep-*.md`. Task 11: Sonnet catches `UnicodeDecodeError` only. Task 9: Sonnet drops `.strip('_')`, as the brief says; protocol.md:565 records that the strip is not claimed.
- The blind reviewer blocked these attempts, so the accepted counts already carry these defects, except that task 9 blocks Sonnet for obeying its brief. Without that block Sonnet has 6 of 12. The verdict stays inconclusive.
- R10 holds: protocol.md:123 leaves two reference behaviors out of the task 1 brief, because "a mutant would survive".
- R13 holds: the two mutants change `except ValueError` to `except KeyError`.
- R15 holds, with one limit: the general sentence of the brief asks for output toasts, but its numbered items for delete and format ask only for warnings.
- R11 is partly disclosed at comparison.md section 3.
- Task inputs, oracles, mutants and attempts are sealed. A record can disclose these gaps. Only new tasks and a new run can remove them.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/3] | 🟠 | Section 7 of the rerun comparison quotes the first 00183 run (Qwen4 4 accepted, 4 review-clean, wall ratio 1.22) without saying that the design invalidates all 12 of its Qwen4 attempts (unverified continuity, recorded by this rework in the first bundle). The "This run has no such loss" bullet names only task 12. The 00050 row also gives the original 5 accepted without the adjudicated 4 of 5 and 5 of 5. Add both caveats. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md:148 | 5 | ALICE, BLAKE, BOB |
| R2 | [2/3] | 🔴 | Task 10 has a gate gap that the attempts themselves prove. task_text requires `<dir>` exactly as given on the command line. Both engines print the normalized `root`, and both pass the gate. The oracle only passes an absolute tmp_path, and the mutant changes the message wording, not the path. This breaks "a killed mutant per task_text requirement" | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/10-refuse-trust-check-without-docs/spec.json:10 | 10 | BLAKE, BOB |
| R3 | [2/3] | 🔴 | Task 5 has a proven gate gap. The requirement is to skip everything under audit-results/. The Sonnet diff excludes only `sweep-*.md`, in any audit-results directory, and still passes the gate. The mutant does not cover "everything" | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/5-exclude-audit-results-from-sweeps/spec.json:24 | 5 | BLAKE, BOB |
| R4 | [2/3] | 🟠 | "Deviations from 00050" says "Use D3, D4 and D5 as documented above", but D3 and D4 are defined nowhere in this bundle (only in the first run's protocol.md). It also omits the two readings that task 2 required there: whether the 00050 adjudication layer is reused or dropped, and the replace-only reading of the gate-gap scenario. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:795 | 2 | ALICE, BLAKE |
| R5 | [2/3] | 🟠 | A task 6 pagination mutant survived, and the invariant was narrowed to what the oracle checks. Design Q2 allows only replacing the task or adding named pre-existing tests to `raw_test_cmd`. The change is disclosed in the task notes but is not listed under "Deviations from 00050". Record it there as a departure. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:380 | 1 | ALICE, BOB |
| R6 | [2/3] | 🟡 | The first bundle sits at the path the PRD names. It still says "PRD 00183 remains unfinished" and has no pointer to the `-rerun` bundle that completes the run. Add one line at PRD finalize. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/runs/ivan-00183/comparison.md:11 | 5 | ALICE, BLAKE |
| R7 | [1/3] | 🔴 | Task 11 has a proven gate gap. task_text requires handling `UnicodeError`, but the oracle only raises `UnicodeDecodeError`. The Sonnet diff catches only `UnicodeDecodeError` and still passes the gate | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/11-report-unreadable-note-in-edit-tuis/spec.json:9 | 11 | BLAKE |
| R8 | [1/3] | 🔴 | The task 9 brief is wrong. The invariant says a heading becomes a name by replacing characters only. The reference also applies `.strip('_')`. Sonnet followed the brief, dropped the strip, passed the gate and was then ruled blocking. No check covers the strip. This task is one of the 4 discordant pairs behind the headline result | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/9-number-duplicate-mermaid-names/spec.json:14 | 9 | BLAKE |
| R9 | [1/3] | 🟠 | comparison.md never discloses the gate gaps in tasks 5, 9, 10 and 11. Its sample limits omit the very defect this PRD was written to remove, and the accepted counts rest on those tasks | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md:161 | general | BLAKE |
| R10 | [1/3] | 🟠 | Requirements were cut to fit the oracles. In task 6 a mutant survived, so the invariant was narrowed. In task 1, two behaviors the reference implements were left out of task_text because a mutant would survive. The PRD says to strengthen the oracle or replace the task, never to patch past the check | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:380 | 6 | BLAKE |
| R11 | [1/3] | 🟠 | Rerun task 1 qualified even though the sealed reference and both gate-passing attempts interpret listed filenames as Git patterns. Both blind reviews confirmed that the diff can include unlisted files. The killed mutant proves that the path filter is present, while the oracle misses the required scope boundary. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/audit.jsonl:1 | 1 | BOB |
| R12 | [1/3] | 🟠 | Task 2 requires both ancestor caching and at most one stat per file. Its sole performance mutant removes ancestor caching while preserving the single file stat. The second requirement has no independent behavior or mutant. Record the Phase 0 coverage shortfall. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/2-memoize-symlink-ancestor-checks/spec.json:23 | 1 | BOB |
| R13 | [1/3] | 🟠 | Task 3's archive and show range-error mutants replace `except ValueError` with `except KeyError`. Both also violate the separate invariant that other errors propagate. The killed mutants therefore fail the design's single-behavior isolation rule. Record both deviations in the coverage assessment. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/3-report-out-of-range-dates-in-show-archive/mutants/archive-range-error-becomes-warning.patch:10 | 1 | BOB |
| R14 | [1/3] | 🟠 | Task 11 requires handling every `UnicodeError`. The oracle exercises only `UnicodeDecodeError`, and all 29 tests pass for Sonnet's narrower handlers. Record this demonstrated coverage gap across all five read sites. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/11-report-unreadable-note-in-edit-tuis/oracle/tests/tools/bim/tui/test_unreadable_note_edit.py:16 | 2 | BOB |
| R15 | [1/3] | 🟠 | Task 12 requires information toasts for successful results with output. The delete and format behaviors cover only warnings. Sonnet ignores output in all four handlers and passes all 32 tests. Record the uncovered requirement in the qualification assessment. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/12-report-command-results-by-severity/spec.json:9 | 2 | BOB |
| R16 | [1/3] | 🟡 | The task 12 requirement map is unfinished. One row stands for six kanban behaviors and the committed note says "The protocol table must expand it to six rows." The brace form also yields wrong ids for the three failure behaviors (`...-error-toasts`, while spec.json has `...-error-toast`). Expand to six rows with the spec ids and delete the note. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:731 | 2 | ALICE |
| R17 | [1/3] | 🟡 | test_cancel_exits has no assertion: it only proves the code does not raise. It is sealed oracle text and must not be edited; protocol.md:774 already notes that no mutant can kill it alone. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/12-report-command-results-by-severity/oracle/tests/tools/bim/tui/test_edit_note.py:125 | 2 | ALICE |
| R18 | [1/3] | 🟡 | comparison.md omits two items of 00050's "Rescue accounting and reproducible report" feature: separating common preparation and evaluation overhead (vet time, review effort), and recommending next steps | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md:161 | general | BLAKE |
| R19 | [1/3] | 🟡 | Rerun task 12 credits `test_cancel_exits` with checking that Escape closes the app. The mechanical check found no assertion, and the protocol says the mapped mutant changes tag rendering. The 27/27 tally supplies no mutation evidence for Escape closing the app. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/12-report-command-results-by-severity/oracle/tests/tools/bim/tui/test_edit_note.py:125 | general | BOB |
| R20 | [1/3] | 🟡 | The new protocol is 924 lines, above the 800-line limit. Several task sections repeat the prescreen, baseline and canonical counts. Keep the counts in one place per task and move scratch-generation details into a linked appendix. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:924 | general | BOB |
| R21 | [1/3] | 🟡 | Task 1's oracle specifies scoping both diff calls but checks only the scope label and diff file. An unrestricted `--stat` listing passes every assertion. Record this limitation in the task coverage table. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/1-scope-review-diff-to-paths/oracle/skills/review-work-completion/scripts/test_gather_context_paths.sh:53 | 1 | BOB |
| R22 | [1/3] | 🟡 | Sonnet attributes task 2's single skip to running as root. The gate shows test 22 skipped, which is the non-UTF-8 path test. Root would skip three permission tests. Compare the archived Sonnet pytest output with the claim-truth audit for `2-sonnet-a1` and correct the recorded disposition if necessary. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/2-sonnet-a1/out.txt:1 | 4 | BOB |
| R23 | [1/3] | 🟡 | [MECH] `test_cancel_exits` has no assertion and proves only that execution completes without raising. The historical oracle must remain byte-identical to its source. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/12-report-command-results-by-severity/oracle/tests/tools/bim/tui/test_edit_note.py:125 | general | BOB, mech-check |
| R24 | [1/3] | 🟡 | Task 9's sanitization invariant omits the canonical `.strip('_')`. Sonnet explicitly removed it to follow the invariant. Both implementations pass despite producing different filenames for `Flow!`. Record the conflicting instructions and their effect on comparison. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/9-number-duplicate-mermaid-names/spec.json:14 | 2 | BOB |
| R25 | [1/3] | ⚪ | The privacy record lists a full read of out.txt, wrapper.txt, gate.txt, comparison.md and report.md, but not of evidence.md, which the design and task 5 require. Read it, or record the departure. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:915 | 5 | ALICE |
| R26 | [1/3] | ⚪ | `audit.jsonl` rows carry no reviewer backend or model, although the success metric says it is recorded per row. It appears only in a hand-written table in protocol.md | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/audit.jsonl:1 | general | BLAKE |
| R27 | [1/3] | ⚪ | Review packets hold the implementer instructions and the full test files. The PRD lists only task text, candidate diff and gate result | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:858 | general | BLAKE |
| R28 | [1/3] | ⚪ | `candidate_cmd` uses `uv run --with pytest python -m pytest` or `uv run --group ... python -m pytest`, not the plain `uv run pytest <oracle files>` in the PRD example. The `side_effects` check therefore may not exercise the command an engine would type | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/5-exclude-audit-results-from-sweeps/spec.json:9 | general | BLAKE |
| R29 | [1/3] | ⚪ | The archive is not the full private evidence directory. `.venv` is excluded, 36 `src/rust/target` directories were deleted from clones before archiving, and the restore test skipped clone contents. All three are recorded | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/protocol.md:890 | general | BLAKE |
| R30 | [1/3] | ⚪ | The task 5 oracle contains 880 lines, exceeding the 800-line limit. Splitting the sealed historical test would invalidate its provenance. | docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/tasks/5-exclude-audit-results-from-sweeps/oracle/skills/sweep-fix/scripts/test_sweep_main.py:880 | 1 | BOB |

### Auto-dismissed (ledger)

- [BLAKE] ⚪ `approved-models.txt` gained a comment block as well as the model line. The acceptance text says it differs only by the one added Qwen4 line | File: skills/use-qwen/scripts/approved-models.txt:36 — PRD 00183 line 171 allows the one added Qwen4 line; the comment lines belong to it, default-model.txt unchanged

### Dispositions (2026-12-27)

The user chose to waive the PRD metric "a killed mutant per `task_text` requirement and per invariant" and to disclose the gaps. No fourth review cycle runs, and no reviewer lens read the disclosures below.

- R2, R3, R7, R8 (critical): waived by the user. The gaps stay in the sealed tests. They are disclosed in the rerun `comparison.md` sections 1, 3 and 8.
- R12: waived with the metric. The missing mutant is disclosed. The task 2 test counts the stats of all files (at most 218 for 200 files), so a second stat per file fails it.
- R1: fixed. Section 7 marks the first run as invalid for Qwen4, gives the adjudicated 00050 headline and says that "Accepted" is not one measure.
- R4, R5, R10, R13: fixed. The rerun `protocol.md`, "Deviations from 00050", lists them.
- R9, R11, R14, R15: fixed. `comparison.md` section 8 lists the gaps per task.
- R6: fixed. The first bundle points to the rerun.
- R24 is the same defect as R8, and R21 is covered by the task 1 line in `comparison.md`.
- R16 to R20, R22, R23 and R25 to R30: discarded as single-voice medium or low findings (ledger).

## Verification-check queue

No queue file written this cycle. Bob's one check request (R22) names no exact runnable command. No prior-cycle queue file exists to carry forward.

## Alice

Consensus lens, implementation-aware. Her findings are R1, R4, R5, R6, R16, R17 and R25.

R1: pass
R2: fail
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: fail
R12: pass
R13: pass

## Blake

Blind lens, PRD-only. His findings are in R1 to R4, R6 to R10, R18 and R26 to R29. One more was auto-dismissed against the ledger.

B1: fail
B2: fail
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

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox, three dispatches. His findings are in R1 to R3, R5, R11 to R15, R19 to R24 and R30.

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
R13: fail

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Failed. `gemini-run.sh` exited 1 with "Model gemini-3.8-flash is not available" (backend=copilot). No output was produced and no retry ran.

Verdict: 30 findings
Tests: 5909 passed, 0 failed, 19 skipped (suite run this cycle)
