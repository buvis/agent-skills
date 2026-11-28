---
catchup: skip
design: skip
default_model: sonnet
model_tier_rationale: transcription only - the exact jq expression and fixture lines are given; one additive shell test that must fail first
---

# Qwen dispatch accepts a stale answer after a restarted run

Source: finding R1 in `docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md` (confirmed logic gap, deferred to its own build and review cycle).

## Problem

`skills/use-qwen/scripts/qwen-run.sh` decides whether a pi run completed with the `COMPLETION_JQ` fold. On `agent_start` the fold clears `.ended` but keeps `.last`, the previous assistant answer (`skills/use-qwen/scripts/qwen-run.sh:510`). When pi restarts a run and that run reaches `agent_end` with no assistant `message_end` of its own, the fold sees `.ended = true` and the old `.last`, so the dispatch passes with an answer from the earlier run. The caller gets a stale answer and exit 0.

## Solution

On `agent_start`, clear both `.ended` and `.last`. A restarted run then must produce its own assistant message before `agent_end`, or the existing `"no assistant message in the event stream"` reason fails the dispatch. Add one fail-first regression test, T51c, beside T51b.

## Requirements

### Must have

- On `agent_start`, `skills/use-qwen/scripts/qwen-run.sh` clears `.last` and `.ended`. Exact replacement for line 510: `elif $event.type == "agent_start" then .ended = false | .last = null`.
- Regression test T51c in `skills/use-qwen/scripts/test_qwen_run.sh`. Its event stream sends an answer, then `agent_start`, then `agent_end` with no new answer. The run must fail: nonzero exit, and stderr contains `no assistant message`.
- T51c must fail against the current code (before the `qwen-run.sh` change). Run it once against the unchanged `qwen-run.sh` and record the failure in the task commit message.
- T51b, the `recovered-compaction.jsonl` case and every other existing case in `test_qwen_run.sh` still pass.

### Nice to have

- None.

## Implementation

### Module: qwen-run completion fold

- **Location**: `skills/use-qwen/scripts/qwen-run.sh`
- **Responsibility**: judge whether the pi event stream ended with a complete answer from the final run.
- **Exports**: the `COMPLETION_JQ` program (line 502).

### Module: qwen-run shell tests

- **Location**: `skills/use-qwen/scripts/test_qwen_run.sh`
- **Responsibility**: fixture event streams and pass/fail cases for `qwen-run.sh`.
- **Exports**: fixture `$EV/restarted-answerless.jsonl`, case T51c.
- New symbols: `restarted-answerless.jsonl`, `T51c`

### Dependencies

- qwen-run shell tests: no dependencies (foundation, written first so it fails first).
- qwen-run completion fold: depends on [qwen-run shell tests].

## Tasks

### Phase 0: Foundation

- [ ] Add the fixture after line 1397 of `skills/use-qwen/scripts/test_qwen_run.sh`: `printf '%s\n%s\n%s\n%s\n' "$EV_HEAD" "$EV_ANSWER" '{"type":"agent_start"}' '{"type":"agent_end","messages":[]}' > "$EV/restarted-answerless.jsonl"`. Add case T51c after T51b: `run_stream t51c "$EV/restarted-answerless.jsonl" 0 -j -f "$PROMPT_FILE_T"`; PASS when `[ "$RC" -ne 0 ] && grep -q "no assistant message" <<< "$ERR"`, name "a restarted run that ends with no answer of its own is a failed dispatch". - `bash skills/use-qwen/scripts/test_qwen_run.sh` reports T51c as FAIL against the unchanged `qwen-run.sh`.

### Phase 1: Core

- [ ] Replace line 510 of `skills/use-qwen/scripts/qwen-run.sh` with `elif $event.type == "agent_start" then .ended = false | .last = null` (depends on: Phase 0). - `bash skills/use-qwen/scripts/test_qwen_run.sh` ends with `0 failed`, and T51c, T51b and the recovered-compaction case pass.

## Success Criteria

- `bash skills/use-qwen/scripts/test_qwen_run.sh` exits 0 with T51c passing.
- The T51c failure against the old code is recorded in the Phase 0 commit message.
- `uv run python scripts/gate.py` passes after the last task.
