---
prd: docs/dev/project-management/prds/wip/00180-qwen-restart-keeps-stale-answer-v1.md
review: 1
date: 2026-11-29
head_sha: f8c67e38489239626005f9b5a16cdc2a6d5d2d70
codex_thread_id: 01a22478-209d-7e80-b847-b9e7a8387b75
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 979b5eec
  carl: d6397fdc
---

# Review: 00180-qwen-restart-keeps-stale-answer-v1

Diff range: `0a0b2ef5d4b4c088b0eedd5099885790e305a366..f8c67e38489239626005f9b5a16cdc2a6d5d2d70`

codex_rung_guard: not fired

## Review Summary

Reviewed: 2 completed tasks (task 1 `c05f588`, task 2 `4bdfe49`)
PRDs checked: 00180-qwen-restart-keeps-stale-answer-v1

Cycle 1 ran the full roster. This cycle followed a blocked cycle-1 attempt in a
session that inherited `CODEX_SESSION_ID`, where Bob and Carl were refused by
the nested-dispatch guard (exit 3) and no review file was written. This session
carried no such variable, so both CLI lanes ran.

Mechanical blocks: no `[MECH]` lines. Tautological-shape check covered 0 test
functions (no Python test functions in the diff); fail-first replay skipped
(the diff touches no Python test function). The pack built OK.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; thread `01a22478-209d-7e80-b847-b9e7a8387b75`)
- Carl: ✅ Available (backend=copilot model=gemini-3.8-flash)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/4] | 🟡 | Unrequested reorder in qwen-run.sh: the "event stream ended before agent_end (truncated)" check now runs before the "no assistant message" check. The PRD said "Replace only line 510 ... No other change to qwen-run.sh". Clearing .last on agent_start makes T51b (answer, agent_start, no agent_end) report "no assistant message" under the old order, so the reorder is needed and T51b passes (grep "agent_end"). Side effect: a stream with no assistant message and no agent_end (for example empty stdout) now reports "truncated" instead of "no assistant message". The exit status is the same (nonzero), and no test pins the old wording. Record the deviation in the PRD or commit body. No code change needed. | skills/use-qwen/scripts/qwen-run.sh:522 | 2 | ALICE, BLAKE, BOB |
| R2 | [2/4] | ⚪ | The Phase 0 fail-first claim (T51c fails on the old code) is not in the supplied diff or context, and the fail-first replay was skipped because the diff touches no Python test function. By inspection T51c fails on the old code: .last survives agent_start, so the verdict is a pass with exit 0, and the test expects a nonzero exit. I checked the commit message only by reading the diff, not git log. Confirm the measured failure is in the Phase 0 commit body. | skills/use-qwen/scripts/test_qwen_run.sh:1522 | 1 | ALICE, BOB |
| R3 | [2/4] | ⚪ | The existing shell test file exceeds the 800-line limit. | skills/use-qwen/scripts/test_qwen_run.sh:1523 | 1 | BOB, CARL |
| R4 | [1/4] | ⚪ | T51c and its fixture match the spec. The fixture `$EV/restarted-answerless.jsonl` is at skills/use-qwen/scripts/test_qwen_run.sh:1398, with the four-line stream exactly as given. Case T51c is at skills/use-qwen/scripts/test_qwen_run.sh:1523, placed after T51b. It runs `run_stream t51c ... 0 -j -f "$PROMPT_FILE_T"`, passes when the exit code is nonzero and stderr contains "no assistant message", and uses the specified name. | skills/use-qwen/scripts/test_qwen_run.sh:1523 | 1 | BLAKE |
| R5 | [1/4] | ⚪ | The fail-first requirement is met. Commit c05f588 (the test commit) records the measured failure against the unchanged code: T51c FAIL with rc=0, and 114 passed, 1 failed. I did not rerun the pre-change code. The 114/1 figure rests on that commit message. | N/A | 1 | BLAKE |
| R6 | [1/4] | ⚪ | Both copies of the existing append-only dispatch metrics exceed the 800-line limit. | docs/dev/project-management/autopilot/dispatch-metrics.jsonl:3198 | general | BOB |

Consolidation merged three rows across citations that matched only after
suffix stripping (`qwen-run.sh:522 ~ :510`, `test_qwen_run.sh:1522 ~ :1523`,
`test_qwen_run.sh:1523 ~ :1`).

## Verification-check queue

No queue file written this cycle. Bob's single VERIFY item named
`git log --format='%h%n%B' 0a0b2ef..f8c67e3 -- skills/use-qwen/scripts/test_qwen_run.sh`
— **not queued: command shape** (a git-history inspection, not a test, lint,
build, type-check or project-defined check), and `source: "bob"` is reserved
by `references/output-formats.md`. It stays an ordinary finding (R2) and was
settled at the decision gate by direct inspection instead.

## Alice

Consensus lens, implementation-aware. Two findings, both advisory:

- Medium: Unrequested reorder in qwen-run.sh (R1) — the reorder is needed for T51b; no code change required, record the deviation.
- Low: The Phase 0 fail-first claim is not in the supplied diff or context (R2) — confirm it in the commit body.

Checked and fine:
- Line 510 matches the PRD's exact replacement.
- The T51c fixture and case match the PRD contract.
- `bash skills/use-qwen/scripts/test_qwen_run.sh` ran: "Results: 115 passed, 0 failed". T51b, T51c and the compaction cases pass.
- The `agent_start` stub in skills/use-qwen/scripts/test_eval_automation.sh:52 comes before the answer, so the change does not affect it.
- The CHANGELOG entry is under [Unreleased] Fixed with the `**use-qwen**:` prefix.
- The dispatch-metrics.jsonl changes are autopilot bookkeeping with no code impact.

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

Blind lens, PRD-only. Found the code himself; one advisory finding plus three confirmations.

- Low: The core change is correct: qwen-run.sh:510 matches the spec line exactly (`elif $event.type == "agent_start" then .ended = false | .last = null`). Ran `bash skills/use-qwen/scripts/test_qwen_run.sh`: 115 passed, 0 failed.
- Medium: The change goes beyond the spec's one-line replacement (R1): the `reason` chain now checks `.ended` before `.last == null`. The reorder is needed, and commit 4bdfe49's message says so. Recommends recording the PRD gap.
- Low: T51c and its fixture match the spec (R4).
- Low: The fail-first requirement is met; commit c05f588 records the measured failure (R5).
- Clear: No security, data-safety or error-path issues. The change fails closed: a restarted run with no answer of its own now fails the dispatch. No new dependencies, flags or features.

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

Doubt lens (D1-D5) plus de-slop, codex, static-only sandbox. Dispatched with the
inlined prompt (51,708 bytes); thread `01a22478-209d-7e80-b847-b9e7a8387b75`.

- Medium: The reordered checks change the error for streams that never emit an assistant message or `agent_end` (R1).
- Low: The supplied evidence omits the Phase 0 commit message recording the measured T51c failure (R2).
- Low: The existing shell test file exceeds the 800-line limit (R3).
- Low: Both copies of the existing append-only dispatch metrics exceed the 800-line limit (R6).

Bob's own consensus-rubric verdicts (R1, R9, R13 fail) rest on the inlined
evidence only; Alice, Blake and Carl each pass R1 and R9 after running the
suite, and R13's two failures are the pre-existing file sizes recorded as R3
and R6.

R1: fail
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
R13: fail

FIX:
- Preserve the original diagnostic for streams with no assistant message and no `agent_end` — skills/use-qwen/scripts/qwen-run.sh:522 — track whether any assistant message was seen separately from `.last`. Use that flag to retain the prior error precedence while requiring the final run to produce its own answer. Add a case for a stream that ends before either event.

VERIFY:
- Phase 0 fail-first record — inspect `git log --format='%h%n%B' 0a0b2ef..f8c67e3 -- skills/use-qwen/scripts/test_qwen_run.sh` and confirm the test-only commit body records the measured T51c return code and stderr.

KNOWN:
- Shell test file size — splitting the existing suite falls outside the requested regression case.
- Dispatch metrics file sizes — rotating the existing logs and their mirror falls outside the dispatch fix.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Frontend & design specialist, generalist here (backend=copilot model=gemini-3.8-flash).
Ran the shell suite and checked line counts.

- Low: test_qwen_run.sh is 1615 lines, exceeding the 800-line limit (pre-existing test suite, grew by 9 lines) (R3).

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
R13: fail

## Follow-up Tasks Created

None. No 🔴 or 🟠 finding was raised, so the cycle converges. R1 is the only
actionable Medium and it carries two or more voices, so it goes to the tail
sweep; the ⚪ rows are settled or discarded at the decision gate.

## Tail sweep verification

Task 3 resolved R1 and restored the diagnostic for a stream with no assistant
message and no `agent_end`. Commit `93ca33b` keeps the PRD's exact restart
reset and records whether an earlier assistant message was seen. T51d failed
against the pre-sweep wrapper. All 116 shell cases passed on the final change.
The full gate passed with 4,895 passed, zero failed, and 12 skipped.
Pat's separate, tool-free Claude Sonnet review at high effort found no issues.

Verdict: 6 findings
Tests: 4895 passed, 0 failed, 12 skipped (reused from last-verification.json at 4bdfe49)
