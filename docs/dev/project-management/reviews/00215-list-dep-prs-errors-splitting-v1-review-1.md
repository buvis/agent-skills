---
prd: docs/dev/project-management/prds/wip/00215-list-dep-prs-errors-splitting-v1.md
review: 1
date: 2026-12-22
head_sha: 8758c77688553679f349a50a55833ba49c0a60d8
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
  eve: available
---

Agent states: `available` (ran successfully), `unavailable` (failed after retries).

# Review: 00215-list-dep-prs-errors-splitting-v1

Diff range: `197b3975e737f35e75ac2465dd1632637e2e7ec0..8758c77688553679f349a50a55833ba49c0a60d8`

codex_rung_guard: not fired

## Consensus (Alice, review-fanout workflow)

[alice] ✅ No issues found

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

## Blake (blind lens)

[BLAKE] ⚪ Two explicit spec clauses have no dedicated test (gh writes nothing on success; captured stderr ignored on success); code handles both correctly by reading | File: skills/review-deps-prs/scripts/test_list_dep_prs.sh:54 | Task: 00215-list-dep-prs-errors-splitting-v1-c1
[BLAKE] ⚪ No test checks the temp file is removed on exit (spec step 1); trap present and correct by reading | File: skills/review-deps-prs/scripts/test_list_dep_prs.sh:235 | Task: 00215-list-dep-prs-errors-splitting-v1-c1

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass

## Bob (codex, substituted via general-purpose/Read tool after sandbox denial)

[BOB] ✅ No issues found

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

## Carl (gemini)

Unavailable: `gemini-run.sh` (copilot backend, `gemini-3.8-flash`) failed with "Model gemini-3.8-flash is not available" on dispatch and on the one retry.

## Eve (doubt lens)

FIX:
- Changelog `<repo>` placeholder not backticked, renders as a stripped HTML tag — CHANGELOG.md:30 — wrap in backticks
- Redundant `[ -s "$GH_ERR" ]` guard before `cat`; PRD step 4 specifies only `cat "$GH_ERR" >&2` — skills/review-deps-prs/scripts/list-dep-prs.sh:35-37 — replace with plain `cat "$GH_ERR" >&2`

VERIFY:
- (none)

KNOWN:
- SKILL.md documents the script path in double quotes, blocking tilde expansion (pre-existing, out of scope, spans two skills)
- SKILL.md's exit-2 row doesn't mention gh's own reason now also appears on stderr (pre-existing, out of scope)
- The git-ferry plugin's twin script is unaffected by this fix (PRD's Risk section says this is intentional)

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Verdict: converged
Tests: 21 passed, 0 failed (bash suite at 8758c77); batch suite 5430 passed, 0 failed, 12 skipped, exit 0
