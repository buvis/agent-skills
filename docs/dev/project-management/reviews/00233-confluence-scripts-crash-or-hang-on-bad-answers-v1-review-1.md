---
prd: docs/dev/project-management/prds/wip/00233-confluence-scripts-crash-or-hang-on-bad-answers-v1.md
review: 1
date: 2026-12-27
head_sha: 3e38bb2a5670406cdad5173472cbe103a9fbb9ba
codex_thread_id: 01a2b7cf-21f5-7520-b8a3-3319db135158
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
  eve: disabled
dispatch_rows:
  bob: 26844bb0
  carl: 47c776b4
---

# Review: 00233-confluence-scripts-crash-or-hang-on-bad-answers-v1

Diff range: `329a82ab9b9c9d8b39c02e1246f2e8798473aa25..3e38bb2a5670406cdad5173472cbe103a9fbb9ba`

codex_rung_guard: not fired

## Review Summary

Reviewed: 3 completed tasks
PRDs checked: 00233-confluence-scripts-crash-or-hang-on-bad-answers-v1.md
Scope: full review (cycle 1), `work_start_sha..HEAD`.
Pack: ok. Consolidation: `consolidate_findings.py`, plus one merge by hand (see the consolidation note).

### Agent Status

- Alice: ✅ Available (native Claude subagent `autopilot:alice`, legacy consensus engine)
- Blake: ✅ Available (native Claude subagent `autopilot:blake`, PRD-only blind lens)
- Bob: ✅ Available (codex, inlined prompt, doubt lens D1-D5 plus de-slop plus R rubric, exit 0 on the first run)
- Carl: ⚠️ Unavailable. First run: `gemini-run.sh` exit 1, backend copilot, "Model gemini-3.8-flash is not available". Retry with `-m gemini-4-neon`: exit 1, backend copilot, "You have exceeded your monthly quota". Neither is exit 4, so Carl is not latched for the batch. The Gemini-family voice did not run this cycle.

Mechanical test checks: 0 tautological shapes in 66 test functions. The fail-first replay reported 30 of 33 touched tests as passing on the old code. That number is wrong: `replay_tests_against_base.py` counts only `PASSED` and `FAILED` lines, and pytest reports a failed `subTest` as `SUBFAILED` while its parent test stays `PASSED`. Measured this cycle with the new test files on the scripts of 329a82ab, subtests counted: 24 of 33 new tests fail there. The other 9 pin behavior that the design keeps (accepted listings, string and integer ids, the last page that repeats a title, the empty page, `{"results": null}`, the token flag before the environment, a good run without a warning, the page text that stays in an update). Alice got the same 24 of 33 with `unittest`.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/3] | 🟡 | The CHANGELOG `Fixed` entry says "a request that gets no answer ends after 30 seconds instead of waiting forever" for these scripts. This is false for the attachment upload requests sent through curl, which have no time limit. Limit the claim to attachment listings and page reads and updates. | CHANGELOG.md:92 | 2 | BLAKE, BOB |
| R2 | [1/3] | 🟡 | Attachment uploads can still wait forever. The curl POST has no `--max-time` or `--connect-timeout` and `subprocess.run` has no `timeout`; against a silent local server `upload()` was still blocked after 45 s. The PRD limits `timeout=30` to `urlopen`, but its problem statement names "wait forever" | skills/publish-confluence-docs/scripts/confluence_attach.py:102 | general | BLAKE |
| R3 | [1/3] | 🟡 | Whitespace-only base URLs now produce an argument error, but no test pins this change. Add a case for both scripts asserting exit 2, the missing-base message and zero requests. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:679 | 1 | BOB |
| R4 | [1/3] | 🟡 | The test server catches every OSError from accept, request reading and response writing. Catch the expected socket timeout separately and propagate unexpected server errors to the test thread. | skills/publish-confluence-docs/tests/test_confluence_transport.py:321 | 2 | BOB |
| R5 | [1/3] | 🟡 | The negative JSON-message assertion duplicates the exact stderr comparison in assert_refused. Remove the negative assertion. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:654 | 1 | BOB |
| R6 | [1/3] | 🟡 | Two tests manually calculate the warning suffix length and slice stderr. Replace both comparisons with `self.assertTrue(err.endswith(PUT_END + "\n"), err)` using the applicable error string. | skills/publish-confluence-docs/tests/test_confluence_transport.py:178 | 2 | BOB |
| R7 | [1/3] | 🟡 | Mechanical replay reports 11 touched tests passing against the base, including both named acceptance tests. On the base overlay, run `uv run python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_exit_codes.py -k InputCheckTests -k EmbedMessageTests -v` and compare individual subtest failures with the replay classifications. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:638 | general | BOB, mech-check |
| R8 | [1/3] | 🟡 | Mechanical replay reports 19 touched tests passing against the base, including the timeout assertion. On the base overlay, run `uv run python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_transport.py -v` and distinguish preservation tests from missed subtest failures. | skills/publish-confluence-docs/tests/test_confluence_transport.py:96 | 2 | BOB, mech-check |
| R9 | [1/3] | ⚪ | Stale design note: it says `main` in the embed script has 53 lines and "Splitting it is not part of this fix", but 5c3dbfd1 extracted `place_image` and `main` is now 42 lines. Update or drop the bullet. | docs/dev/project-management/designs/00233-confluence-scripts-crash-or-hang-on-bad-answers-v1-design.md:170 | 1 | ALICE |
| R10 | [1/3] | ⚪ | No code change needed: both [MECH] fail-first lines ("11" and "19 touched tests pass against the pre-change code") are false positives. The replay counted parent tests as passed while their subTests failed. I reran the new test classes with `unittest` against a scratch copy of 329a82ab: 24 of 33 fail there. The 9 that pass are accept-path or preservation tests. | N/A | general | ALICE |
| R11 | [1/3] | ⚪ | With `curl` missing from PATH, `confluence_attach.py` ends in a `FileNotFoundError` traceback (reproduced) instead of one `ERROR:` line. This is outside the cases the PRD lists | skills/publish-confluence-docs/scripts/confluence_attach.py:102 | general | BLAKE |
| R12 | [1/3] | ⚪ | A base URL with `user:password@` passes the new check, and the transport error then prints the password: `InvalidURL("nonnumeric port: 'made-up-pass@example.invalid'")` (reproduced with the attach script; the embed script uses the same code path) | skills/publish-confluence-docs/scripts/confluence_attach.py:116 | general | BLAKE |

Consolidation note: the script left Blake's and Bob's rows on `CHANGELOG.md:92` apart. Both name the same false sentence at the same line, so R1 merges them by hand. R1 keeps Blake's wording and Bob's fix sentence. The two `[MECH]` replay lines name the same files and tests as R7 and R8, so `mech-check` is one of their finders.

Verification-check queue: Bob's two VERIFY items (R7, R8) were not queued: command shape. Each command makes sense only on an overlay of the new tests on the old scripts, not in the work tree where the work phase runs its checks. The comparison they ask for ran this cycle; the result is in the summary above.

## Alice

Two low findings (R9, R10). All R verdicts pass.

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

Two medium and two low findings (R2, R1, R11, R12). He found the code from the PRD alone and reproduced R2, R11 and R12. All B verdicts pass.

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

Five FIX items (R3, R4, R1, R5, R6), two VERIFY items (R7, R8), no KNOWN item. He could not run code. R1 fails on the untested whitespace-only base URL, R2 on the replay numbers (refuted by measurement, see the summary), R10 on the broad `except OSError` in the test server.

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: fail
R11: pass
R12: pass
R13: pass

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Not run: `gemini-run.sh` exit 1 twice (model not available, then monthly quota). See Agent Status.

Verdict: 12 findings
Tests: 6297 passed, 0 failed, 19 skipped (reused from last-verification.json at 5589ea4)
