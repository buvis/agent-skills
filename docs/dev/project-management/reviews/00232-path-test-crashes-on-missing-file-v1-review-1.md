---
prd: docs/dev/project-management/prds/wip/00232-path-test-crashes-on-missing-file-v1.md
review: 1
date: 2026-12-28
head_sha: 8a49f0d2b1e8310378693a422910142e196520e3
codex_thread_id: 01a2bdf0-e786-7d61-9e49-09ddbd6630e7
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
dispatch_rows:
  bob: 750ecb6a
  carl: 6556035a
---

# Review: 00232-path-test-crashes-on-missing-file-v1

Diff range: `bb444f21f0d4b92dd6c917c67657362049ceddfa..8a49f0d2b1e8310378693a422910142e196520e3`

codex_rung_guard: not fired

Carl: unavailable for this cycle. First run (copilot, gemini-3.8-flash): exit 1, model not available. Retry (copilot, gemini-4-neon): exit 1, monthly quota exceeded. A one-off failure, not latched for the batch.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟡 | The assumptions update removes PRD 00227's recorded decisions. Preserve those entries and append PRD 00232 under its own heading. | docs/dev/project-management/meta/assumptions.md:1 | general | BOB |
| R2 | [1/3] | 🟡 | The fail-first replay reports a pass, but overlaying the entire test module also replaces `_tracked_documents()`. Restore only that function from `bb444f21` and run `uv run pytest scripts/test_public_doc_paths.py::test_listing_keeps_only_documents_present_in_the_working_tree`. Confirm the assertion reports `deleted.md` instead of `untracked.md`. | scripts/test_public_doc_paths.py:78 | 1 | BOB, mech-check |
| R3 | [1/3] | ⚪ | The new test keeps no tracked document that stays present, so dropping `-c` from the listing would still pass it. Only the live test's `assert documents` guard would catch that, on a clean tree. The [MECH] fail-first line is a replay artefact, because the function under test sits in the overlaid test file: with the old function body the new test fails (verified in a scratchpad copy). | scripts/test_public_doc_paths.py:78 | 1 | ALICE |
| R4 | [1/3] | ⚪ | A document moved after `is_file()` succeeds can still raise `FileNotFoundError` during `read_bytes()`. The approved design explicitly accepts this race and limits the change to listing. | scripts/test_public_doc_paths.py:72 | 1 | BOB |

## Alice

One Low finding (R3). All consensus rules pass.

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

No issues found.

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

Findings R1, R2 and R4.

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
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Verdict: 4 findings
Tests: 6554 passed, 0 failed, 25 skipped (reused from last-verification.json at 295cbfa)
