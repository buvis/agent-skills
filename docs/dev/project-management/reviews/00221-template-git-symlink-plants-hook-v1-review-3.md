---
prd: docs/dev/project-management/prds/wip/00221-template-git-symlink-plants-hook-v1.md
review: 3
date: 2026-12-28
head_sha: 32a2df491e65cb0131ac873c2c336b43c16b2d7d
codex_thread_id: 01a2b80f-e5a6-7840-ba8b-cad114bef2c5
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: disabled
dispatch_rows:
  bob: 49bc6935
---

# Review: 00221-template-git-symlink-plants-hook-v1

Diff range: `1d6cef9f7dd9112a617ce1cbd89b9c5d0bd098ed..32a2df491e65cb0131ac873c2c336b43c16b2d7d`

codex_rung_guard: not fired

## Review Summary

Reviewed: 4 completed tasks (parts A and B, and the reworks of cycles 1 and 2).
PRDs checked: 00221-template-git-symlink-plants-hook-v1

Incremental review, cycle 3. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors.

The high finding of cycle 2 is resolved. No reviewer raised a critical or high finding. The cycle converges. Two medium or low rows that two reviewers raised go to the tail sweep.

Carl was not dispatched. His only working backend, Copilot, has used up its monthly quota until 2027-01-01.

Consolidation: `consolidate_findings.py` with the ledger, with two manual changes:

- The script left the changelog finding of Blake and Bob in two rows. They are one defect, so R4 holds both.
- R6 is the `[MECH]` line of the context.

The VERIFY item of Bob (row R5) names no exact command, so it is not queued (command shape).

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt, resumed thread)
- Carl: ⏸️ Disabled (Copilot quota used up until 2027-01-01)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/3] | 🟡 | The new test file copies `_refusal_of` line for line from `test_eval_tree_archive_git_dir.py:343`, although line 13 already imports `_hooked_clone` and `_marker_evidence` from that module. Add `_refusal_of` to that import and delete the local definition. | skills/use-qwen/scripts/test_eval_tree_opened_path.py:83 | 4 | ALICE, BOB |
| R2 | [1/3] | 🟡 | A candidate engine's own clone or patch can abort the whole eval run. An oracle path turned into a link into `.git` raises `TreeError` from `hash_paths` in `observe`; an oracle path turned into a directory (description shape) raises it from `overlay_oracle` in `run_gate`. `run_attempt` catches only `RunHalted` (skills/use-qwen/scripts/eval_harness/attempt.py:307), so no attempt.json is written and later attempts do not run. Both reproduced with the product functions on scratch trees. The PRD accepts the raise but assumes "only crafted input reaches that", and candidate output is such input. Fix: record the refusal as a failed or unmeasured attempt. | skills/use-qwen/scripts/eval_harness/gates.py:64 | general | BLAKE |
| R3 | [1/3] | ⚪ | `_fold` uses full case folding with NFD, which changes the archive duplicate and collision rules for all names, although the PRD says "No new name rule". A task tree holding both `straße` and `strasse` is now refused on every host, including Linux and NTFS. The change is noted in CHANGELOG.md:14 but not in the PRD. | skills/use-qwen/scripts/eval_harness/trees_names.py:25 | general | BLAKE |
| R4 | [2/3] | ⚪ | The appended clause changes the exact changelog line required by the PRD. Restore that line and move the new explanation into the existing rework bullet below it. | CHANGELOG.md:13 | 4 | BLAKE, BOB |
| R5 | [1/3] | ⚪ | Both dispatch logs record two successful completions for `4b76e43d` with different timestamps. Replay the records through the metrics reader and check that it counts one completed dispatch and preserves the recorded duration of 73,257 seconds. | docs/dev/project-management/autopilot/dispatch-metrics.jsonl:3992 | general | BOB |
| R6 | [1/3] | 🟡 | [MECH] 4 touched test(s) pass against the pre-change code: test_place_keeps_a_path_that_opens_an_ordinary_directory | skills/use-qwen/scripts/test_eval_tree_opened_path.py | general | mech-check |

### Auto-dismissed (ledger)

- [BLAKE] ⚪ `overlay_oracle` has a second refusal, "is a directory in the clone", which the PRD does not specify (it says each function gains one refusal). File: skills/use-qwen/scripts/eval_harness/trees.py:704. Settled in cycle 2: the directory refusal closes a real hole and the CHANGELOG states it, so the code stays.

## Alice

One finding (R1). The high finding of cycle 2 is resolved, with no regression in `_place`. The three containment test files gave 193 passed. A random-link fuzz of `contained()` on 10444 trees gave no write into `.git` or outside the tree. Not run: the full gate, Windows, a case-sensitive volume.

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

Four findings: R2, R3, R4, and the one that the ledger dismissed.

B1: pass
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
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Three findings: R1, R4 and R5. FIX holds R1 and R4, VERIFY holds R5, KNOWN is empty.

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
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Verdict: 6 findings
Tests: 6435 passed, 0 failed, 19 skipped (reused from last-verification.json at 078bf5c)
