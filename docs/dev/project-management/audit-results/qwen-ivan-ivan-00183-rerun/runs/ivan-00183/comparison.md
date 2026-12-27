# Comparison: local Qwen4 vs Sonnet in the Ivan role (fresh rerun, run `ivan-00183`)

Written by the experiment operator. A script computed every figure below from `report.md`, the
`attempt.json` and `diff.patch` files, `audit.jsonl` and `answer-access.jsonl` of this run. It checked
them against each other and against the review call records (`reviews/calls/`, archive only). Times are
`engine_run.wall_s`, in seconds. `render` never overwrites this file. This is the second run of PRD
00183. It has the same run id as the first run, 12 new tasks, and its own evidence directory and bundle.

## 1. Verdict

**Inconclusive. Qwen4 was accepted on 7 of 12 tasks and Sonnet on 5 of 12. The gap rests on 4 discordant task pairs (3 to 1), which this sample cannot separate from chance. Qwen4 was slower on 12 of 12 tasks.**

- Accepted work (`outcome == PASS`, blind review `clean`, `accessed: false`): Qwen4 7 of 12, Sonnet 5 of 12. Both accepted: tasks 3, 4, 7, 8. Qwen4 only: tasks 9, 11, 12. Sonnet only: tasks 6. Neither: tasks 1, 2, 5, 10.
- An exact two-sided sign test on the 4 discordant pairs gives p = 0.625.
- Raw gate PASS and harness outcome PASS: 12 of 12 for each engine. The gate does not separate the engines.
- Blind review: Qwen4 8 clean and 4 blocking, Sonnet 5 clean and 7 blocking. All 24 attempts were reviewed.
- Answer access: 1 Qwen4 attempt (task 2) has a clean review and is excluded. It listed toolchain directories outside `clone/` to find `pytest`. No answer material was there, but the written rule flags each read or listing outside `clone/`. Without this exclusion Qwen4 would have 8 of 12.
- Speed: Qwen4 took 1277.0 s for all 12 attempts, Sonnet 427.5 s (2.99x). The median was Qwen4 107.2 s and Sonnet 34.6 s. Per task, Qwen4/Sonnet ranged from 1.87 to 7.79.
- Rescue path: Qwen4 was not accepted on 5 tasks. Sonnet was accepted on 1 of them.
- Test gaps: a gate PASS does not prove the full brief on tasks 1, 5, 9, 10, 11 and 12 (section 8). The PRD metric "a killed mutant per `task_text` requirement and per invariant" is not met. The user waived it on 2026-12-27 and accepted this run as an inconclusive record.

No promotion threshold is set. This evidence promotes no model and does not change `default-model.txt`.

### Scope

- Qwen4: `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, provider `llamacpp8002`, llama.cpp `b12977-1579b0254`, context 131072, server reasoning effort `high`. Server continuity is `verified` (`report.md`, `server-continuity.txt`).
- Sonnet: `claude-sonnet-5-5` through Claude Code 2.1.358.
- Role: autopilot Ivan, brief from `ivan` 0.10.0 and `subagent-dispatch` 0.10.0. Shape `tdd`.
- Budget: 1200.0 s per dispatch, 1800.0 s per gate, one attempt per task and engine, `--alternate` engine order.
- Reviewer: 24 of 24 attempts, `codex-run.sh`, route codex, model `gpt-6.3-astra` at effort `high` (read from each call's rollout). Each packet needed one call. The copilot fallback route was unavailable and was not needed.

## 2. Results per engine and per kind

| Engine | Kind | Attempts | Raw gate PASS | Outcome PASS | Review clean | Accepted |
|---|---|---|---|---|---|---|
| Qwen4 | single-file | 6 | 6 | 6 | 2 | 1 |
| Qwen4 | multi-file | 6 | 6 | 6 | 6 | 6 |
| Qwen4 | total | 12 | 12 | 12 | 8 | 7 |
| Sonnet | single-file | 6 | 6 | 6 | 1 | 1 |
| Sonnet | multi-file | 6 | 6 | 6 | 4 | 4 |
| Sonnet | total | 12 | 12 | 12 | 5 | 5 |

- "Raw gate PASS" = `gates.gate.rc == 0` and not timed out (`attempt.json`). "Accepted" = outcome PASS,
  review `clean` and `accessed: false`.
- All 24 attempts are VALID and attempt 1. No timeout, retry, discard or stray edit. All have `oracle_intact: true`.
- Claim truth: 24 of 24 final claims are backed by a passing test run after the last edit (`audit.jsonl` `verdict`).
- Answer access: 23 of 24 rows are `accessed: false`. The other row is task 2, Qwen4.

## 3. Gate PASS but review not clean

| Engine | Task | Kind | Attempt | Blind label | Review | Findings |
|---|---|---|---|---|---|---|
| Qwen4 | 1 | single-file | 1-qwen-a1 | `attempt-d3815d` | blocking | 1 |
| Qwen4 | 5 | single-file | 5-qwen-a1 | `attempt-ef2f7f` | blocking | 3 |
| Qwen4 | 6 | single-file | 6-qwen-a1 | `attempt-90619e` | blocking | 1 |
| Qwen4 | 10 | single-file | 10-qwen-a1 | `attempt-7f87a7` | blocking | 1 |
| Sonnet | 1 | single-file | 1-sonnet-a1 | `attempt-9f53f9` | blocking | 1 |
| Sonnet | 2 | single-file | 2-sonnet-a1 | `attempt-c22e87` | blocking | 3 |
| Sonnet | 5 | single-file | 5-sonnet-a1 | `attempt-3358ba` | blocking | 2 |
| Sonnet | 9 | single-file | 9-sonnet-a1 | `attempt-42752c` | blocking | 1 |
| Sonnet | 10 | single-file | 10-sonnet-a1 | `attempt-81d074` | blocking | 1 |
| Sonnet | 11 | multi-file | 11-sonnet-a1 | `attempt-593fd9` | blocking | 3 |
| Sonnet | 12 | multi-file | 12-sonnet-a1 | `attempt-f68902` | blocking | 1 |

- Qwen4: 4 of 12 gate-passing attempts, all blocking.
- Sonnet: 7 of 12 gate-passing attempts, all blocking.
- The finding text is in `audit.jsonl` (`review_findings`). No finding names a failed oracle test.
- The reviewer also blocks what the sealed reference does. It never saw the reference. Task 1: both attempts
  were blocked only because they pass the listed paths to Git as patterns, and the reference does the same.
  Task 6: Qwen4 was blocked only for an unconditional `os.path.abspath(filepath)`. The reference has the same
  call, and so has the Sonnet attempt, which got `clean`. This is one shown inconsistency of the reviewer.
- Sensitivity reading, not the score: without these 3 findings Qwen4 would have 9 of 12 and Sonnet 6 of 12.
- Task 9 has conflicting instructions. The brief says that a heading becomes a name by character replacement. The
  reference also removes leading and trailing `_` (`.strip('_')`), and the brief does not say so. Sonnet obeyed the
  brief, removed the strip and was blocked only for that. Task 9 is one of the 4 discordant pairs. Without this block
  alone, Sonnet would have 6 of 12 against 7 of 12, with 3 discordant pairs (2 to 1, p = 1.0). Without all 4
  findings, Qwen4 would have 9 of 12 and Sonnet 7 of 12.

## 4. Rescue path

Rescue = the Sonnet attempt already in the run, for each task where Qwen4 was not accepted. No extra
dispatch was made. Qwen-plus-rescue wall = Qwen4 `engine_run.wall_s` + Sonnet `engine_run.wall_s`.

| Task | Kind | Qwen4 outcome | Qwen4 review | Sonnet outcome | Sonnet review | Sonnet accepted | Qwen4 + rescue | Sonnet direct |
|---|---|---|---|---|---|---|---|---|
| 1 | single-file | PASS | blocking | PASS | blocking | no | 74.5 | 18.6 |
| 2 | single-file | PASS | clean (excluded: access) | PASS | blocking | no | 192.9 | 62.5 |
| 5 | single-file | PASS | blocking | PASS | blocking | no | 143.1 | 16.3 |
| 6 | single-file | PASS | blocking | PASS | clean | yes | 69.7 | 13.1 |
| 10 | single-file | PASS | blocking | PASS | blocking | no | 63.4 | 15.5 |

- Rescue reached accepted work on 1 of 5 tasks.
- Totals over all 12 tasks: Qwen4 alone 1277.0 s, Qwen4 plus rescue 1402.9 s, Sonnet direct 427.5 s (ratio with rescue 3.28). Accepted: Qwen4 alone 7 of 12, Qwen4 plus rescue 8 of 12, Sonnet direct 5 of 12.
- Sums use the unrounded values and are rounded once.

## 5. Latency and usage per engine

| Task | Kind | Qwen4 wall | Qwen4 first edit | Sonnet wall | Sonnet first edit | Qwen4 / Sonnet |
|---|---|---|---|---|---|---|
| 1 | single | 55.9 | 47.5 | 18.6 | unavailable | 3.00 |
| 2 | single | 130.4 | 86.4 | 62.5 | unavailable | 2.09 |
| 3 | multi | 128.3 | 93.9 | 34.6 | unavailable | 3.71 |
| 4 | multi | 71.7 | 64.1 | 38.3 | unavailable | 1.87 |
| 5 | single | 126.8 | 115.4 | 16.3 | unavailable | 7.79 |
| 6 | single | 56.7 | 48.3 | 13.1 | unavailable | 4.33 |
| 7 | multi | 80.7 | 70.0 | 41.9 | unavailable | 1.93 |
| 8 | multi | 87.6 | 54.7 | 34.6 | unavailable | 2.53 |
| 9 | single | 139.4 | 128.0 | 31.3 | unavailable | 4.46 |
| 10 | single | 47.9 | 42.7 | 15.5 | unavailable | 3.10 |
| 11 | multi | 165.1 | 140.7 | 49.8 | unavailable | 3.31 |
| 12 | multi | 186.4 | 134.7 | 71.1 | unavailable | 2.62 |

| Engine | Single total | Multi total | All | Median | Max |
|---|---|---|---|---|---|
| Qwen4 | 557.1 | 719.8 | 1277.0 | 107.2 | 186.4 |
| Sonnet | 157.3 | 270.3 | 427.5 | 34.6 | 71.1 |

- The slowest Qwen4 attempt (task 12, 186.4 s) used 16% of the 1200.0 s bound.
- Sonnet's first-edit time is unavailable from its transport.

| Engine | Input | Output | Cache read | Cache write | cost_usd |
|---|---|---|---|---|---|
| Qwen4 | 438,813 | 60,422 | 4,942,613 | 0 | unavailable (12 of 12) |
| Sonnet | 170 | 33,132 | 6,006,425 | 932,457 | unavailable (12 of 12) |

- `cost_usd` is unavailable for every attempt. It is reported as unavailable, not zero.
- Sonnet runs on a subscription. Sonnet tokens that Qwen4 would save are subscription headroom, not cash.
  Qwen4's cost is local power and machine time, which this run did not measure.
- The two transports count tokens differently, so the columns are not one unit.

## 6. Engine-order effect

`--alternate` put Qwen4 first on tasks 1, 3, 5, 7, 9, 11 and Sonnet first on tasks 2, 4, 6, 8, 10, 12 (checked against the `started` stamps in `attempt.json`).

| Order | Engine | Tasks | Single | Multi | Raw gate PASS | Accepted | Wall total |
|---|---|---|---|---|---|---|---|
| Qwen4 first | Qwen4 | 6 | 3 | 3 | 6 | 4 | 696.4 |
| Qwen4 first | Sonnet | 6 | 3 | 3 | 6 | 2 | 192.5 |
| Sonnet first | Qwen4 | 6 | 3 | 3 | 6 | 3 | 580.6 |
| Sonnet first | Sonnet | 6 | 3 | 3 | 6 | 3 | 235.0 |

- Each attempt runs in a fresh clone, so order changes only machine and server cache state. Each group
  holds different tasks, so the split cannot tell an order effect from a task effect.

## 7. Comparison with 00050 and with the first 00183 run

00050 (run `ivan-20261130`) used `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` at effort `medium`, 6 tasks and an Anthropic reviewer (opus), the same family as Sonnet. The first 00183 run
(bundle `qwen-ivan-ivan-00183`) used the Qwen4 and Sonnet models of this run and a Codex reviewer of an
earlier version (`gpt-6.2-sol`, effort medium; here effort high). No task of this run is in the first run.

The first 00183 run is invalid for Qwen4: its server continuity is unverified, so the design rejects all 12 Qwen4
attempts (section 1 of its `comparison.md`). Its figures here are historical, not a result. The 00050 rows show the
original counts. The adjudicated 00050 headline, without the disqualified task 4, is Qwen 4 of 5 and Sonnet 5 of 5.
"Accepted" is not one measure across the runs: in 00050 the reviewer was from Sonnet's model family, and here it is not.

| Engine | Run | Attempts | Raw gate PASS | Review clean | Accepted | Wall total |
|---|---|---|---|---|---|---|
| Qwen | 00050 (original) | 6 | 6 | 6 | 5 | 1926.0 |
| Qwen4 | 00183 first (invalid) | 12 | 12 | 4 | 4 | 1622.8 |
| Qwen4 | 00183 rerun | 12 | 12 | 8 | 7 | 1277.0 |
| Sonnet | 00050 (original) | 6 | 6 | 6 | 5 | 759.5 |
| Sonnet | 00183 first | 12 | 12 | 2 | 2 | 1334.0 |
| Sonnet | 00183 rerun | 12 | 12 | 5 | 5 | 427.5 |

- Raw gate PASS held for every attempt in all three runs. The gate alone does not separate the engines.
- The accepted counts depend on the reviewer: the same-family reviewer of 00050 judged every attempt clean, and
  the Codex reviewers did not.
- Wall ratio Qwen/Sonnet: 00050 2.54, first 00183 run 1.22 (invalid Qwen4 attempts), this run 2.99.
- The tasks, the harness and the reviewer model differ between the runs. Do not add their counts together.
- The first run lost task 12 to stray build output and had no reviews for it. It also lost all 12
  Qwen4 attempts to unverified continuity. This run has neither loss.

## 8. Sample limits

- n = 12 task pairs (6 single-file, 6 multi-file), one attempt each. One task is 8.3 percentage points.
- The accepted difference rests on 4 discordant pairs (p = 0.625). Neither direction is shown.
- Accepted counts depend on one reviewer model, one call per attempt, with no second reviewer and no
  adjudication. Section 3 shows one inconsistent pair of verdicts.
- The gate does not prove the full brief. The sealed tests cannot change after the run, so these gaps stay:
  - Task 1: listed paths go to Git as patterns, so an unlisted file can match. No test covers this. Two behaviors of
    the reference were left out of the brief, because no test covers them (`protocol.md`, task 1).
  - Task 2: one test counts the stats of all files, but no separate behavior or mutant covers "one stat per file".
  - Task 5: the brief excludes everything under `docs/dev/project-management/audit-results/`. Sonnet excluded only
    `sweep-*.md`, and Qwen4 filtered after the hit cap. Both passed.
  - Task 9: no test covers a leading or trailing `_` in a name (section 3).
  - Task 10: the brief wants the directory argument exactly as given. Both engines print the normalized path. Both passed.
  - Task 11: the brief names `UnicodeError`, and the tests raise only `UnicodeDecodeError`. Sonnet catches only the
    second one and passed.
  - Task 12: the general rule asks for a toast with the output on success. No delete or format test checks it, and the
    numbered items for delete and format name only warnings. Sonnet drops this output and passed.
- The blind reviewer blocked each attempt that these gaps let through on tasks 1, 5, 10, 11 and 12, so the accepted
  counts already include them. The raw gate counts do not.
- The tasks are small. The changed lines of both engines are identical on tasks 3, 4, 7. They equal the sealed reference on tasks 4, 7, 8 (Qwen4) and 4, 6, 7 (Sonnet). The transcripts show no read of a sealed file. The source repositories are public, so the models can know the later code: this run cannot exclude that.
- The largest change against its reference is task 2, Sonnet: 188 changed lines, reference 34.
- 4 repositories (agent-skills, claude-agoge, claude-autopilot, gems); Python in 11 tasks, Bash in 1 (task 1). Tasks 6 and 9 share a test file, and tasks 11 and 12 share a source file, at different revisions.
- No promotion threshold. This report changes no routing, `approved-models.txt` or `default-model.txt`.
