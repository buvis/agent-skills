effort: medium

# Qwen Ivan-role calibration record (PRD 00050)

Operator precondition for PRD 00050. The `eligibility:` guard reads the `effort:` line above.

## Calibration task

Non-scored task `1-docket-single-queue-read`: test commits `736428e` and `8c83e98`, implementation commit `92575e5` (distil-memory `docket.py`). Spec: `spec.json`. Vetting: `vetting.json` (baseline fails, canonical passes, `docket.py` necessary). This task is not one of the six scored tasks.

## Calibration attempts

Both used `run_eval_harness.py run --engines qwen --shape tdd --bound 1200 --gate-bound 1800`, provider `llamacpp8002`, model `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL`, one attempt each, same task, same sealed inputs.

| Level | Attempt directory | Outcome | Wall time |
|---|---|---|---|
| medium | `calib-medium/1-qwen-a1` | PASS, VALID | 1117 s (first edit at 1029 s) |
| xhigh | `calib-xhigh/1-qwen-a1` | TIMEOUT, DISCARDED:timeout | 1200 s |

`low` was not calibrated: the highest level that finished inside 1,200 s is `medium`, which is the rule.

## Decision

Every scored Qwen attempt runs at `medium`. The margin is thin (1117 s of 1200 s), so expect some timeouts on harder tasks. They stay in the denominator.

## Server instance attestation

- Server restart time: 2026-11-29 16:16:12 (+0100)
- Launch command effort value: `--reasoning-effort medium`
- PID: 23805
- Launch command: `llama-server -hf unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.00 --ctx-size 131072 --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 --jinja --port 8002 --no-log-timestamps --reasoning-effort medium`
- Attestation: the server serving port 8002 is this `medium` instance. Its flags were read with `ps` after the restart, and `/v1/models` returned `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL`. The harness `/props` check does not verify the effective level, so this record does. Do not restart the server before the PRD runs.
