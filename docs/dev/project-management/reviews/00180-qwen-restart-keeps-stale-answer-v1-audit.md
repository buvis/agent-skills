# Decision Audit Log: 00180-qwen-restart-keeps-stale-answer-v1

PRD: `00180-qwen-restart-keeps-stale-answer-v1.md`
Started: 2026-11-28T23:59:36Z
Completed: 2026-11-28T23:59:36Z
Autonomous: 5  |  Deferred: 1  |  Doubts: 0

### [autonomous] 2026-11-28T23:59:36Z

**Decision**: R2: reviewers could not see the Phase 0 fail-first record

**Choice**: discard

**Rationale**: contradicts verified fact: commit c05f588 body records T51c FAIL, rc=0, 114 passed 1 failed; confirmed by git log inspection at this gate

### [autonomous] 2026-11-28T23:59:36Z

**Decision**: R4, R5: Blake spec-compliance and fail-first confirmations

**Choice**: discard

**Rationale**: single-voice, and each states a confirmation rather than a defect

### [autonomous] 2026-11-28T23:59:36Z

**Decision**: R6: dispatch-metrics.jsonl ledgers exceed 800 lines

**Choice**: discard

**Rationale**: single-voice; append-only autopilot telemetry ledgers the 800-line source-file limit does not govern, and rotating them is outside this fix

### [autonomous] 2026-11-28T23:59:36Z

**Decision**: Unrequested reorder in qwen-run.sh: the "event stream ended before agent_end (truncated)" check now runs before the "no assistant message" check. The PRD said "Replace only line 510 ... No other change to qwen-run.sh". Clearing .last on agent_start makes T51b (answer, agent_start, no agent_end) report "no assistant message" under the old order, so the reorder is needed and T51b passes (grep "agent_end"). Side effect: a stream with no assistant message and no agent_end (for example empty stdout) now reports "truncated" instead of "no assistant message". The exit status is the same (nonzero), and no test pins the old wording. Record the deviation in the PRD or commit body. No code change needed.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-28T23:59:36Z

**Decision**: R1: qwen-run.sh reason-order deviation from the PRD's one-line scope

**Choice**: swept to tail-sweep task 3

**Rationale**: converged cycle, 3/4 consensus actionable medium; the reorder is required for T51b so the fix is to record the deviation, not to revert it

### [deferred] 2026-11-28T23:59:36Z

**Decision**: The existing shell test file exceeds the 800-line limit.

**Choice**: deferred

**Rationale**: deferred by review-close
