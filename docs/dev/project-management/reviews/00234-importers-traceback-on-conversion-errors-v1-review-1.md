---
prd: docs/dev/project-management/prds/wip/00234-importers-traceback-on-conversion-errors-v1.md
review: 1
date: 2026-12-27
head_sha: d589d707c8048438e5c7a6fc84d1c7d04d8ce876
codex_thread_id: 01a2b878-a56f-76a2-933d-e59e9e9811e5
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: disabled
  eve: disabled
dispatch_rows:
  bob: 9ba5b137
---

# Review: 00234-importers-traceback-on-conversion-errors-v1

Diff range: `f925f8975737f13dcbeecda3ba5dfa1728e3ddd0..d589d707c8048438e5c7a6fc84d1c7d04d8ce876`

codex_rung_guard: not fired

## Review Summary

Reviewed: 1 completed task
PRDs checked: 00234-importers-traceback-on-conversion-errors-v1.md
Scope: full review (cycle 1), `work_start_sha..HEAD`.
Pack: ok. Consolidation: `consolidate_findings.py`, plus one merge by hand (see the consolidation note).

### Agent Status

- Alice: ✅ Available (native Claude subagent `autopilot:alice`, legacy consensus engine)
- Blake: ✅ Available (native Claude subagent `autopilot:blake`, PRD-only blind lens)
- Bob: ✅ Available (codex, inlined prompt, doubt lens D1-D5 plus de-slop plus R rubric, exit 0 on the first run)
- Carl: ⏸️ Disabled, not dispatched. The Copilot route hit its monthly quota in this batch on the same day (00233 cycle 1), and an exhausted route is not retried before its reset. The Gemini-family voice did not run this cycle.

Word and PDF tests: the full gate skips them, because the root environment has no python-docx and no pymupdf. Run at HEAD with both packages: 31 passed, 0 skipped, 0 failed (`test_confluence_portability.py`, Python 3.12).

Mechanical test checks: 0 tautological shapes in 31 test functions. The fail-first replay reported 1 of 9 touched tests as passing on the old code. That is wrong: `replay_tests_against_base.py` does not count `SUBFAILED`. Measured this cycle with the new test file on the scripts of f925f897: all 9 new tests fail there. The reported test fails in both of its subtests (`docx_to_md.py` and `pdf_to_md.py`). Alice measured the same.

The two design fixes that no design reviewer saw (the output path on the `OSError`, and the join of lines) hold in the code. Probed: an output that is a folder names both paths, and an input name with a line break stays on one line.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/3] | 🟡 | A write-time `UnicodeEncodeError` is not an `OSError`, so its `ERROR:` line does not name the output path, and an existing output file is left empty (reproduced with a non-UTF-8 byte in `--title`; the old `write_text` call truncated the same way, so this is not a regression) | skills/publish-confluence-docs/scripts/confluence_to_md.py:223 | 1 | ALICE, BLAKE, BOB |
| R2 | [1/3] | 🟡 | The tests cover line breaks in exception text but leave line breaks in input names untested. Add an in-process case with a newline in the source name and assert the normalized prefix. | skills/publish-confluence-docs/tests/test_confluence_portability.py:260 | 1 | BOB |
| R3 | [1/3] | 🟡 | The mechanical replay reports that the combined Word and PDF test passes against the old code. With HEAD tests overlaid on `f925f8975737` and both dependencies installed, run `python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_portability.py -k test_word_and_pdf_importers_report_denied_access_and_full_disk -v` and check both subtest outcomes. | skills/publish-confluence-docs/tests/test_confluence_portability.py:356 | 1 | BOB, mech-check |
| R4 | [1/3] | ⚪ | The fail-first [MECH] line for `test_word_and_pdf_importers_report_denied_access_and_full_disk` is a false positive: run against the f925f897 scripts, both of its subtests report SUBFAILED (`docx_to_md.py` and `pdf_to_md.py`), so the test does pin the change and needs no rework | skills/publish-confluence-docs/tests/test_confluence_portability.py:356 | 1 | ALICE |
| R5 | [1/3] | ⚪ | On Python 3.14+ `Path.is_file()` swallows all OSError, so an input inside a non-searchable folder prints argparse "input file not found" with exit 2, not the `ERROR: cannot convert` line with exit 1 (probed on 3.15; same guard in docx_to_md.py:141 and pdf_to_md.py:174); the test at skills/publish-confluence-docs/tests/test_confluence_portability.py:341 forces `is_file` to raise, which real 3.14+ does not do | skills/publish-confluence-docs/scripts/confluence_to_md.py:243 | 1 | BLAKE |
| R6 | [1/3] | ⚪ | Outside the PRD's exception cases: a PDF truncated to half its size exits 0, prints "MuPDF error:" on stdout, reports "Converted 3 pages" and writes only the first page's text, so the loss of the other pages raises no `ERROR:` | skills/publish-confluence-docs/scripts/pdf_to_md.py:175 | general | BLAKE |
| R7 | [1/3] | ⚪ | The PRD's acceptance command, run as written in the root environment, passes with 14 skips, including the Word and PDF cases (4 of the 6 new ones); they ran and passed only with the skill dependencies added (31 passed), which the CI `skill-integrations` job also installs | skills/publish-confluence-docs/tests/test_confluence_portability.py:298 | 1 | BLAKE |

Consolidation note: the script left Bob's row on `confluence_to_md.py:223` apart from the row of Alice and Blake. All three name the same encode failure at the same line, so R1 merges them by hand. R1 keeps Alice's wording and Bob's severity, the highest of the three. Bob's fix sentence was: "Preserve the exception type, include the target in its reason, and test this write failure." The `[MECH]` replay line names the same file and test as R3, so `mech-check` is one of its finders.

Verification-check queue: Bob's VERIFY item (R3) was not queued: command shape. The command makes sense only on an overlay of the new tests on the old scripts, not in the work tree where the work phase runs its checks. The comparison ran this cycle; the result is in the summary above.

## Alice

Two low findings (R1, R4). All R verdicts pass.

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

Four low findings (R1, R5, R6, R7). He found the code from the PRD alone and reproduced R1, R5 and R6. All B verdicts pass.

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

Two FIX items (R1, R2), one VERIFY item (R3), no KNOWN item. He could not run code. R1 fails on the untested line break in an input name and on the untested encode failure, R2 on the replay number (refuted by measurement, see the summary), R9 on the encode failure that omits the output path.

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

Not run: Copilot monthly quota used up. See Agent Status.

Verdict: 7 findings
Tests: 6301 passed, 0 failed, 24 skipped (reused from last-verification.json at 3cbb0ce)
