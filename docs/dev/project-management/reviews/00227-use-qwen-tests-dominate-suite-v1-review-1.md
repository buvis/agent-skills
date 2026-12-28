---
prd: docs/dev/project-management/prds/wip/00227-use-qwen-tests-dominate-suite-v1.md
review: 1
date: 2026-12-28
head_sha: 4e85c3a92ace2bd3118a47abaf2a764849f50449
codex_thread_id: 01a2bdc1-fc21-7931-a0cd-00e0af03c074
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
dispatch_rows:
  bob: b720da4f
  carl: 9172e5fb
---

# Review: 00227-use-qwen-tests-dominate-suite-v1

Diff range: `faa10080415e96c268a094f8bb2828f50aed3581..4e85c3a92ace2bd3118a47abaf2a764849f50449`

codex_rung_guard: not fired

## Agent Status

- Alice: available
- Blake: available
- Bob: available (codex, inlined prompt)
- Carl: unavailable (exit 1 twice, copilot backend, "Model gemini-3.8-flash is not available")

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟡 | The same marked list `[pytest.param("hang", marks=pytest.mark.slow), "retry", "tdd", "r1"]` is written three times (also at skills/use-qwen/scripts/test_report.py:252 and skills/use-qwen/scripts/test_report_audit.py:484). Define it once in test_report.py, for example `REPORT_ROUND_IDS`, and use it in all three decorators; test_report_audit.py already imports from test_report and now sits at exactly 800 lines. Test ids and behavior stay the same. | skills/use-qwen/scripts/test_report.py:138 | 2 | ALICE |
| R2 | [1/3] | 🟡 | The collection subprocess inherits `PYTEST_ADDOPTS`. Setting `PYTEST_ADDOPTS=--run-slow` makes the default-selection test fail. Remove that variable from the child environment so both tests control their own selection flags. | tests/test_conftest_fixtures.py:363 | 1 | BOB |
| R3 | [1/3] | 🟡 | The collection hook checks every marker twice when slow cases exist. Partition items into selected and deselected lists in one loop, then update `items[:]` and notify pytest. | conftest.py:34 | 1 | BOB |
| R4 | [1/3] | ⚪ | The unrelated `run_eval_harness.main` call was reformatted despite the explicit restriction against test body changes. Restore its original formatting and keep the file within 800 lines. | skills/use-qwen/scripts/test_report_audit.py:797 | 2 | BOB |

## Alice

[ALICE] 🟡 One finding, row R1 above.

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

[BLAKE] ✅ No issues found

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

Three findings, rows R2 to R4 above. VERIFY: none. KNOWN: none.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Notes

- Mechanical test checks: no tautological shapes; fail-first replay ran 3 touched tests, all failed against base; 10 test files could not be collected at base.
- The gate run deselects slow cases (no `--run-slow`).

Verdict: 4 findings
Tests: 6553 passed, 0 failed, 25 skipped (reused from last-verification.json at 73632f0)
