---
prd: docs/dev/project-management/prds/wip/00207-attach-misreads-semicolon-file-names-v1.md
review: 1
date: 2026-12-16
head_sha: a92c8381daf92a2892e352fbc067ca13b0521d90
codex_thread_id: 01a280f2-2691-7fc3-8109-3a97c4bfb6ac
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
dispatch_rows:
  bob: feb97b2f
  carl: f88f9ef9
---

# Review: 00207-attach-misreads-semicolon-file-names-v1

Diff range: `7208537a979f6928751398cdcffbb77042094e08..a92c8381daf92a2892e352fbc067ca13b0521d90`

codex_rung_guard: not fired

## Review Summary

Reviewed: 3 completed tasks
PRDs checked: 00207-attach-misreads-semicolon-file-names-v1

Cycle 1 is a full review of the PRD work range. Alice, Blake, Bob and Carl were dispatched in one message. Consensus engine: legacy. Doubt reviewer: codex (guard not fired: no task has a codex implementor). Engram pack: ok. `review-stage` reported no errors. The test gate reused `last-verification.json` at bce7162. The later commits touch only autopilot state and dispatch-metrics files.

Reviewer backends and models:

- Alice: native Claude subagent `autopilot:alice`, model `claude-sonnet-5-5` at effort high (agent definition; confirmed in the review stream).
- Blake: native Claude subagent `autopilot:blake`, model `claude-sonnet-5-5` at effort high (agent definition; confirmed in the review stream). His prompt held the PRD, the blind rubric and the test gate line only. He was told not to read the staged context, the diff, the tasks file, the pack, review history or git history.
- Bob: codex CLI, native backend (`codex exec`, no `-m`), so the model is `gpt-6.2-sol` at reasoning effort `medium` from `~/.codex/config.toml`. First attempt, exit 0. He got the inlined prompt (76071 bytes). Bob's dispatch row records the staged prompt size, so its `prompt_bytes` is too small.
- Carl: unavailable. The first dispatch used copilot with `gemini-3.8-flash`. It exited 1 because copilot says that model "is not available". The one retry used copilot with `-m gemini-4-neon` (served in a 2026-11-28 probe). It exited 1 because the Copilot monthly quota is exceeded. No native `gemini` CLI is installed, so no other Gemini route exists. Both are runtime failures, not exit 4, so Carl is not latched for the batch.

Mechanical blocks: the fail-first replay reports that 3 touched tests pass against the pre-change code (`test_upload_quotes_form_path` and both real-curl tests). That `[MECH]` line is absorbed into row R1, which names the same tests. The decision gate ran the check itself and refuted it (see Decision gate below).

Consolidation: `consolidate_findings.py` with ALICE, BLAKE and BOB. No ledger flags (cycle 1, no ledger file). No carry-forward (cycle 1).

Verification-check queue: none written. Bob's VERIFY item (F1, the baseline replay discrepancy) is not queued, because SKILL.md step 6 does not count `bob` as a queue source (same call as 00204 in this batch). The decision gate ran that check instead.

### Agent Status

- Alice: ✅ Available
- Blake: ✅ Available
- Bob: ✅ Available (codex, gpt-6.2-sol, first attempt)
- Carl: ⚠️ Unavailable: copilot model gemini-3.8-flash not available (exit 1); retry on gemini-4-neon hit the Copilot monthly quota (exit 1); no native gemini CLI

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟡 | F1. The supplied replay reports that the quoted-argument test and both new curl tests pass against the baseline. The PRD requires all three to fail there. Check which implementation the replay loaded and whether both curl tests ran. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:215 | 1 | BOB, mech-check |
| R2 | [1/3] | 🟡 | F2. The new unconditional `os.getcwd()` call can raise `FileNotFoundError` if the working directory was removed. On POSIX, the old code could still upload a file given by an absolute path in that case. Resolve the working directory only when the path needs it. | skills/publish-confluence-docs/scripts/confluence_attach.py:54 | 2 | BOB |
| R3 | [1/3] | 🟡 | F3. The loopback tests check for a filename substring anywhere in the Content-Disposition line. A changed filename such as `prefix-a.png` would pass. Parse the filename parameter and compare its full value for the comma, semicolon, and working-directory cases. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:259 | 1 | BOB |
| R4 | [1/3] | 🟡 | F4. The dash-path test checks the full quoted argument, then separately rejects `file=@-`. The full comparison already rejects it. Remove the second assertion. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:168 | 2 | BOB |
| R5 | [1/3] | ⚪ | Extra `12\n` case in the page-ID test and extra assertions beyond the spec's cases: the test also asserts the `usage:` text, the `--help` text and the check order against BASE_URL. All are consistent with the spec and harmless. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:185 | 1 | BLAKE |
| R6 | [1/3] | ⚪ | `test_real_curl_uploads_special_names_intact` checks only the bytes for `q"b\s.png`, as the spec allows. It does not assert the filename encoding. | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:267 | 2 | BLAKE |

## Decision gate

No finding is CRITICAL or HIGH, so the cycle converges. Every row is single-voice, so no row reaches the tail sweep.

- R1: discarded, refuted by evidence. The gate made a temporary worktree at 7208537, copied in HEAD's test file, and ran the six touched tests with pytest 9.2.0. The result was 16 failed and 3 passed. The 3 "passed" lines are the parent lines of `test_upload_quotes_form_path`, `test_real_curl_uploads_special_names_intact` and `test_real_curl_uploads_from_delimited_working_directory`. Each of those tests also shows `SUBFAILED` subtests at baseline: all three quoted-argument cases, `r;filename=renamed.png` and `a,b.png`, and both `with,comma` and `with;semicolon` working directories. So every PRD fail-first case fails at baseline. Alice ran the same check on her own and got the same result. Root cause: `RESULT_RE` in the plugin's `replay_tests_against_base.py` (autopilot 0.10.0) has no pattern for `SUBFAILED`, so it counts a parent `PASSED` line as a pass. That is a plugin defect, outside this PRD.
- R2: discarded, single voice. The PRD contract also prescribes `path = os.path.join(os.getcwd(), filepath)` exactly.
- R3: discarded, single voice.
- R4: discarded, single voice.
- R5: discarded, single voice (Blake notes it as harmless).
- R6: discarded, single voice (the PRD asks for a bytes check only on that case).

## Alice

[ALICE] ✅ No issues found. She ran `AttachTests` (16 passed, 16 subtests, no skips) and ran HEAD's tests against the 7208537 script. All five new tests and the edited dash-path test fail there. She calls the replay's `[MECH]` line a false positive caused by subtest counting.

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

Two low findings (R5, R6). He confirmed the quoting expression, the page ID check order and help text, the five tests, the docstring and the CHANGELOG awk check. His narrow `AttachTests` run gave 16 passed with no skips. He did not run the baseline check himself.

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

Findings R1 to R4. His consensus verdicts fail R1, R2, R4, R9 and R10, all because of F1 (the replay claim the gate refuted) and F2.

R1: fail
R2: fail
R3: pass
R4: fail
R6: pass
R7: pass
R8: pass
R9: fail
R10: fail
R11: pass
R12: pass
R13: pass

FIX: preserve absolute-path uploads when the working directory is gone (F2); compare the parsed multipart filename exactly (F3); remove the redundant dash-path assertion (F4).
VERIFY: rerun the three replay-flagged tests against a clean 7208537 worktree with HEAD's test file (F1).
KNOWN: none.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Not run. See Reviewer backends and models above.

Verdict: 6 findings
Tests: 5404 passed, 0 failed, 12 skipped (reused from last-verification.json at bce7162)
