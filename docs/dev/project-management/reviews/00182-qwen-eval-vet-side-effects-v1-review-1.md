---
prd: docs/dev/project-management/prds/wip/00182-qwen-eval-vet-side-effects-v1.md
review: 1
date: 2026-12-10
head_sha: 4fa3ac27f5b290bf89277b84da1a4d9d31d04640
codex_thread_id: 01a25fe9-15f1-7e81-82ec-1bda467b46dd
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 5d6f204e
  carl: e306d63d
---

# Review: 00182-qwen-eval-vet-side-effects-v1

Diff range: `c715fa1ad4e3169aca659288755cf99799fd4dac..4fa3ac27f5b290bf89277b84da1a4d9d31d04640`

codex_rung_guard: not fired

## Review Summary

Reviewed: 6 completed tasks
PRDs checked: 00182-qwen-eval-vet-side-effects-v1

Cycle 1 ran the full roster in one dispatch. Every reviewer reported on the
first attempt, with no retry and no fallback. Consensus engine: legacy. Engram
pack: ok. `review-stage` reported no errors.

Mechanical blocks: the tautological-shape check covered 88 test functions in 5
test files and raised no `[MECH]` line. The fail-first replay ran 13 touched
tests against base `c715fa1ad4e3` with the command `uv run pytest`: 11 failed
there, 2 passed, and 2 new test files could not be collected at base (their
tests fail there). The 2 passing tests are the two parameters of
`test_vetting_lines_render_neither_new_line_without_the_keys`; that `[MECH]`
line is absorbed into row R11.

Consolidation: `consolidate_findings.py`, no ledger flags (cycle 1, no ledger
file). The script did not merge two pairs of rows that describe one defect at
one location. R3 (Alice) is the same defect as R1 (Blake, Bob), so three of
the four reviewers raised it. R11 (Alice) is the same defect as the first half
of R8 (Bob), and the mechanical replay also raised it. The table keeps the
script's rows and refs unchanged; the only edit is `mech-check` added to the
finders of R11.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt, 234,373 bytes; thread `01a25fe9-15f1-7e81-82ec-1bda467b46dd`)
- Carl: ✅ Available (backend=copilot model=gemini-3.8-flash)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/4] | 🟡 | A mutant file missing from `mutants/` crashes `vet` with an uncaught FileNotFoundError at `mutant.read_bytes()`. The spec says the check must record a mutant that cannot be applied as `killed: false` with the failed apply result. `git apply` of a missing file would give exactly that, but the hash read runs before the record is built, so no `vetting.json` is written. The run loses the per-behavior record and the stderr `coverage check failed` line. | skills/use-qwen/scripts/eval_harness/vetting.py:59 | Phase 1 (coverage) | BLAKE, BOB |
| R2 | [1/4] | 🟠 | The `accept-null-corrections` mutant still rejects `None` because it falls through to `list(None)` and raises `TypeError`. The test passes without exercising the oracle gap from PRD 00050. | skills/use-qwen/scripts/test_run_eval_vet_coverage.py:378 | 5 | BOB |
| R3 | [1/4] | 🟡 | A mutant file listed in `behaviors` but absent on disk crashes `vet` with an uncaught FileNotFoundError. `trees.apply_patch` records a failed apply, then `mutant.read_bytes()` for `mutant_sha256` raises. Neither `Spec` loading nor `_coverage` checks that the file exists, so the run dies with a traceback after earlier tasks in the same `vet` pass have already been written. No test covers it. Fix: hash inside a guard, or reject a missing mutant file with a clear message naming the behavior id. | skills/use-qwen/scripts/eval_harness/vetting.py:59 | 5 | ALICE |
| R4 | [1/4] | 🟡 | Coverage hashes the mutable patch file after applying it and running the oracle. An edit during that interval can pair the test result with the digest of a different patch. | skills/use-qwen/scripts/eval_harness/vetting.py:59 | 5 | BOB |
| R5 | [1/4] | 🟡 | The side-effects check discards the canonical patch result. If application fails in this clone, a clean probe can pass on a tree that lacks the canonical change. | skills/use-qwen/scripts/eval_harness/vetting.py:26 | 4 | BOB |
| R6 | [1/4] | 🟡 | The parser checks the `mutants/` prefix lexically. Coverage follows symlinks when applying and hashing the patch, so a task-relative path can resolve outside the task's mutant directory. | skills/use-qwen/scripts/eval_harness/vetting.py:47 | 5 | BOB |
| R7 | [1/4] | 🟡 | The stray-path test claims to cover oracle exclusions but edits only a writable file and two stray files. It also leaves the rename-source rule untested. | skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:542 | 4 | BOB |
| R8 | [1/4] | 🟡 | Both cases of the report test for absent or null keys pass against the pre-change code. The tests also leave legacy compatibility untested through the public `verify` and `render` entry points. | skills/use-qwen/scripts/test_report_content.py:380 | 6 | BOB |
| R9 | [1/4] | 🟡 | The two new test modules duplicate the minimal spec payload and TDD anchor setup from `test_eval_spec.py`. A shared fixture builder would keep the valid spec defaults in one place. | skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:44 | general | BOB |
| R10 | [1/4] | 🟡 | The PRD 00182 assumptions replace the accumulated ledger and remove decisions from earlier PRDs from the current file. This change is outside the vetting work. | docs/dev/project-management/meta/assumptions.md:1 | general | BOB |
| R11 | [1/4] | ⚪ | The mechanical replay shows `test_vetting_lines_render_neither_new_line_without_the_keys` (both params) passes against the pre-change code. Its legacy-keys-absent and both-keys-null cases can only fail if the new code mishandles an absent or null key. Keep it as a deliberate legacy guard, or add an assert that fails at base, for example by pairing it with a record that does carry the keys. | skills/use-qwen/scripts/test_report_content.py:380 | 6 | ALICE, mech-check |
| R12 | [1/4] | ⚪ | Unspecified strictness: `records.py` also rejects any coverage entry whose `killed` differs from `is_valid_baseline(result)`. This is consistent with the check as built, and the unappliable-mutant test passes. It would reject a hand-written record that is otherwise valid under the spec's stated field rules. | skills/use-qwen/scripts/eval_harness/records.py:270 | Phase 0 (records) | BLAKE |

## Verification-check queue

No queue file written this cycle. Bob's VERIFY bucket is empty, and
`source: "bob"` is reserved by `references/output-formats.md`. No prior-cycle
queue exists to carry forward.

## Alice

Consensus lens, implementation-aware. Two findings:

- Medium: a mutant file listed in `behaviors` but absent on disk crashes `vet` with an uncaught FileNotFoundError (R3, same defect as R1).
- Low: `test_vetting_lines_render_neither_new_line_without_the_keys` passes against the pre-change code (R11).

R1: pass
R2: fail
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

Blind lens, PRD-only. He found the code himself. Two findings:

- Medium: a mutant file missing from `mutants/` crashes `vet` at `mutant.read_bytes()`, so no `vetting.json` is written (R1).
- Low: `records.py` rejects a coverage entry whose `killed` differs from `is_valid_baseline(result)`, which the spec does not state (R12).

Checked and fine, by his report:

- `candidate_cmd` and `behaviors` parse as specified; field order and defaults are right.
- `side_effects` has the right clone, patch, overlay, head, command, snapshot and stray logic, and the right fail rule. `coverage` runs every behavior in order, fails on an empty list with `{}`, and hashes each mutant.
- `VETTING_KEYS` has eleven keys. The legacy nine-key shape is accepted. One-new-key and extra-key shapes are refused.
- `_admit` refuses a pre-check `vetting.json` with the exact message. The `report.py` lines match the spec. The runbook covers all the required items.
- Narrow run: the coverage, side_effects and runbook-match test files gave 252 passed.

B1: pass
B2: pass
B3: pass
B4: pass
B5: fail
B6: pass
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: fail
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox. First dispatch,
inlined prompt, exit 0. Nine findings:

- High: the `accept-null-corrections` fixture mutant still rejects `None` (R2).
- Medium: a missing or unreadable mutant raises `OSError` when coverage hashes it (R1).
- Medium: coverage hashes the patch file after it applies it and runs the oracle (R4).
- Medium: the side-effects check discards the canonical patch result (R5).
- Medium: the `mutants/` prefix check is lexical, and coverage follows symlinks (R6).
- Medium: the stray-path test does not edit an oracle file and leaves the rename-source rule untested (R7).
- Medium: both cases of the absent-or-null report test pass against the pre-change code, and legacy compatibility is untested through `verify` and `render` (R8).
- Medium: the two new test modules duplicate the spec payload setup from `test_eval_spec.py` (R9).
- Medium: the PRD 00182 assumptions replace the accumulated ledger (R10).

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: fail
R8: pass
R9: fail
R10: fail
R11: pass
R12: pass
R13: pass

FIX:
- Null mutant still rejects `None` — skills/use-qwen/scripts/test_run_eval_vet_coverage.py:378 — Make the mutant return normally for `None`. Confirm that adding the missing oracle assertion kills it.
- Unreadable mutant aborts coverage — skills/use-qwen/scripts/eval_harness/vetting.py:59 — Validate mutant files before vetting and give a controlled refusal that names the behavior and path.
- Digest can describe different bytes — skills/use-qwen/scripts/eval_harness/vetting.py:59 — Read each patch once and apply a scratch copy of the exact bytes recorded in the digest.
- Side-effects probe can run without the canonical change — skills/use-qwen/scripts/eval_harness/vetting.py:26 — Record a failed patch application and stop the check before running the probe.
- Mutant path can resolve outside its directory — skills/use-qwen/scripts/eval_harness/vetting.py:47 — Check resolved containment under the task's `mutants/` directory before opening the patch.
- Stray-path test misses two contract cases — skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:542 — Edit an oracle file and cover a rename from a stray source to an allowed destination.
- Legacy report test passes on base — skills/use-qwen/scripts/test_report_content.py:380 — Test a completed bundle through `verify` and `render` with both record shapes. Assert that only the populated eleven-key record renders the new lines.
- Spec fixtures repeat valid defaults — skills/use-qwen/scripts/test_run_eval_vet_side_effects.py:44 — Share the minimal description and TDD payload builder. Keep each module's case-specific values local.
- Earlier assumptions removed — docs/dev/project-management/meta/assumptions.md:1 — Restore the earlier sections and add the PRD 00182 notes alongside them.

VERIFY:
- (none)

KNOWN:
- (none)

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Frontend and design specialist, generalist here (backend=copilot
model=gemini-3.8-flash). He read the context, the diff and the changed
modules, ran the targeted eval-harness test files and
`test_runbook_matches_harness.py`, and ran the skill validator with
`braid --check`. He started a full `uv run pytest` and stopped it in favor of
the targeted run. No issues found.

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

The cycle does not converge: R2 is an unresolved High. The gate checked each
claim before it placed the row.

Fix (rework tasks 7 and 8, created by `review-close`, tier sonnet):

- R2: confirmed by reading the fixture. The mutant removes only the `corrections is None or` clause, so `apply(None)` reaches `list(None)` and still raises `TypeError`. The PRD acceptance text says the mutant makes the code accept `null`. The assertions hold, but the fixture does not model the 00050 task-3 gap.
- R1: confirmed by reading `_coverage`. The record is built with `mutant.read_bytes()` after the apply, with no guard, and `vet` does not catch `OSError`. Three reviewers raised it (R1 and R3).

Duplicate (closed by the R1 task, not in the ledger):

- R3: the same defect as R1 at the same line. `review-close` refuses a task from a row whose consensus cell shows one voice, so R3 is entered as a discard and the R1 task fixes it. It is kept out of the ledger on purpose: a ledger entry would auto-dismiss a re-raise by the blind lens if the fix fails.

Discard (recorded in the settled-decisions ledger):

- R4, R5, R6, R7, R9, R12: single-voice Medium or Low.
- R8 and R11: the test pins the PRD clause "and nothing otherwise". It passes at base by design, because base renders neither line. The positive cases are pinned by sibling tests that fail at base (11 of the 13 replayed tests). The `verify` and `render` entry-point half of R8 is single-voice, and the PRD test strategy asks for the record-level legacy test and the `run` refusal test, which both exist.
- R10: by design. The work skill replaces `meta/assumptions.md` on the first completed task of a full-plan pass; the ledger is per-plan.

Verdict: 12 findings
Tests: 5340 passed, 0 failed, 12 skipped (reused from last-verification.json at 0039fa7)
