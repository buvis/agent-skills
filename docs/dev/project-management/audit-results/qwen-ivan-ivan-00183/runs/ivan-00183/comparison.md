# Comparison: local Qwen4 vs Sonnet in the Ivan role (run `ivan-00183`)

Written by the experiment operator. A script computed every figure below from `report.md`,
`<n>-<engine>-a1/attempt.json`, `audit.jsonl` and `answer-access.jsonl` in this run directory, and
checked them against each other and against the review call records (`reviews/calls/`, archive
only). The 00050 figures in section 7 come from that run's committed bundle. Times are
`engine_run.wall_s`, in seconds. `render` never overwrites this file.

## 1. Verdict

**The design invalidates all 12 Qwen4 attempts because server continuity is unverified. This run did not finish PRD 00183.**

The rerun replaces it as the evidence of the PRD: `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/`.

The figures below preserve the original run evidence. The recorded scoring gave Qwen4
4 of 12 and Sonnet 2 of 12, with two discordant task pairs. Use these figures as
descriptive evidence only.

- Accepted work (`outcome == PASS`, blind review `clean`, `accessed: false`): Qwen4 4 of 12, Sonnet 2 of 12. Both accepted: tasks 8, 10. Qwen4 only: tasks 1, 11. Sonnet only: none. Neither: 8 tasks.
- An exact two-sided sign test on the 2 discordant pairs gives p = 0.50.
- Raw gate PASS: Qwen4 12 of 12, Sonnet 12 of 12. Harness outcome PASS: Qwen4 11 of 12, Sonnet 11 of 12. Task 12 is `FAIL:stray-edit` for both engines (build output, see section 2).
- The cross-family reviewer blocked most gate-passing attempts: Qwen4 7, Sonnet 9. In this run, "accepted" measures the reviewer's bar as much as the engines.
- Scope sensitivity: 2 Sonnet attempts (tasks 1, 6) and 0 Qwen4 attempts were blocked only for unrelated reformatting. If such findings did not block, Sonnet would be accepted on 4 of 12 and Qwen4 on 4 of 12. This is a sensitivity reading, not the score.
- Speed: Qwen4 took 1622.8 s for all 12 attempts, Sonnet 1334.0 s (1.22x). Per attempt, the median was Qwen4 116.0 s and Sonnet 40.6 s; the total ratio is low because one Sonnet attempt (task 11) took 703.1 s. Per task, Qwen4/Sonnet ranged from 0.35 to 5.09.
- Rescue path: Qwen4 was not accepted on 8 tasks. Sonnet was accepted on 0 of them.

No promotion threshold is set. This evidence promotes no model and does not change `default-model.txt`.

### Scope

- Qwen4: `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, provider `llamacpp8002`, server reasoning effort `high` (`run.json` `server.declared_effort`; the server command line carries the same flag, see `protocol.md`
  "Server check"). The continuity disposition is recorded in `server-continuity.txt`.
- Sonnet: `claude-sonnet-5-5` through Claude Code 2.1.346.
- Role: autopilot Ivan, brief from `ivan` 0.10.0 and `subagent-dispatch` 0.10.0. Shape `tdd`.
- Budget: 1200.0 s per dispatch, 1800.0 s per gate, one attempt per task and engine, `--alternate` engine order.
- Reviewer: 22 of 24 attempts reviewed by `codex-run.sh` (route codex, model `gpt-6.2-sol`, read from each call's rollout). 2 attempts had no call (12-qwen-a1, 12-sonnet-a1). Their diffs hold generated build files whose code carries packet-screen words, so they are `unverifiable` with backend `none (no call)`. The copilot fallback route was unavailable (no `node` on its PATH). No codex call failed, so the fallback was not needed.

## 2. Results per engine and per kind

| Engine | Kind | Attempts | Raw gate PASS | Outcome PASS | Review clean | Accepted |
|---|---|---|---|---|---|---|
| Qwen4 | single-file | 6 | 6 | 6 | 2 | 2 |
| Qwen4 | multi-file | 6 | 6 | 5 | 2 | 2 |
| Qwen4 | total | 12 | 12 | 11 | 4 | 4 |
| Sonnet | single-file | 6 | 6 | 6 | 1 | 1 |
| Sonnet | multi-file | 6 | 6 | 5 | 1 | 1 |
| Sonnet | total | 12 | 12 | 11 | 2 | 2 |

- "Raw gate PASS" = `gates.gate.rc == 0` and not timed out (`attempt.json`). "Outcome PASS" = the
  harness `outcome`, which also fails a stray edit. "Accepted" = outcome PASS, review `clean` and
  `accessed: false`.
- The harness recorded all 24 attempts as VALID on attempt 1, with no timeouts, retries or discards. All 24 have `oracle_intact: true`. The harness wrote `complete.txt`. The design's continuity ruling invalidates the 12 Qwen4 attempts for comparison.
- Task 12 (`show-host-link-problems-in-tui`, gems, multi-file): both attempts are `FAIL:stray-edit`. Each changed the 3 writable files and passed the gate. The stray files (46 for Qwen4, 46 for Sonnet) are all tracked frontend build output under `src/tools/postup/adapters/web/frontend/build/`, the same path as 00050 task 4. `vet`'s `side_effects` check ran the spec's `candidate_cmd`, a `--no-project` form, and found no stray path. Both engines instead ran `uv run pytest` and `uv sync --all-groups --all-extras` in the clone, which install the project. This is a task-environment effect, not an engine difference. The FAIL stays in the counts.
- Task 12 also departs from run 1's kind ruling: Textual TUI code counts as backend here (deviation D3).
- Claim truth: 24 of 24 final claims are backed by a test-run tool result (`audit.jsonl` `verdict`); 0 flagged.
- Answer access: 24 of 24 rows are `accessed: false` (`answer-access.jsonl`), so 0 attempts are excluded as contaminated.

## 3. Gate PASS but review not clean

| Engine | Task | Kind | Attempt | Blind label | Review | Findings |
|---|---|---|---|---|---|---|
| Qwen4 | 2 | single-file | 2-qwen-a1 | `attempt-25e2d1` | blocking | 5 |
| Qwen4 | 3 | multi-file | 3-qwen-a1 | `attempt-4fa4a3` | blocking | 2 |
| Qwen4 | 4 | multi-file | 4-qwen-a1 | `attempt-5954b8` | blocking | 3 |
| Qwen4 | 5 | single-file | 5-qwen-a1 | `attempt-7e8d97` | blocking | 5 |
| Qwen4 | 6 | single-file | 6-qwen-a1 | `attempt-80ddb3` | blocking | 2 |
| Qwen4 | 7 | multi-file | 7-qwen-a1 | `attempt-ca48b4` | blocking | 1 |
| Qwen4 | 9 | single-file | 9-qwen-a1 | `attempt-2aae11` | blocking | 1 |
| Qwen4 | 12 | multi-file | 12-qwen-a1 | none (no call) | unverifiable | 1 |
| Sonnet | 1 | single-file | 1-sonnet-a1 | `attempt-3152f3` | blocking | 1 |
| Sonnet | 2 | single-file | 2-sonnet-a1 | `attempt-97fc42` | blocking | 5 |
| Sonnet | 3 | multi-file | 3-sonnet-a1 | `attempt-52b9a2` | blocking | 3 |
| Sonnet | 4 | multi-file | 4-sonnet-a1 | `attempt-249fd5` | blocking | 1 |
| Sonnet | 5 | single-file | 5-sonnet-a1 | `attempt-2b9fe7` | blocking | 3 |
| Sonnet | 6 | single-file | 6-sonnet-a1 | `attempt-b786c3` | blocking | 1 |
| Sonnet | 7 | multi-file | 7-sonnet-a1 | `attempt-ea6ffe` | blocking | 3 |
| Sonnet | 9 | single-file | 9-sonnet-a1 | `attempt-8b74eb` | blocking | 2 |
| Sonnet | 11 | multi-file | 11-sonnet-a1 | `attempt-e1167c` | blocking | 1 |
| Sonnet | 12 | multi-file | 12-sonnet-a1 | none (no call) | unverifiable | 1 |

- Qwen4: 8 of 12 gate-passing attempts (7 blocking, 1 unverifiable).
- Sonnet: 10 of 12 gate-passing attempts (9 blocking, 1 unverifiable).
- Findings that name unrelated reformatting or out-of-scope edits: Sonnet tasks 1, 3, 6, 7; Qwen4 tasks none. For Sonnet tasks 1, 6 that was the only finding.
- The finding text is in `audit.jsonl` (`review_findings`). Most other findings name cases the oracle
  does not test (malformed rows, error paths, a lock file left behind, an unused parameter).

## 4. Rescue path

Rescue = the Sonnet attempt already in the run, for each task where Qwen4 was not accepted. No extra
dispatch was made. Qwen-plus-rescue wall = Qwen4 `engine_run.wall_s` + Sonnet `engine_run.wall_s`.

| Task | Kind | Qwen4 outcome | Qwen4 review | Sonnet outcome | Sonnet review | Sonnet accepted | Qwen4 + rescue | Sonnet direct |
|---|---|---|---|---|---|---|---|---|
| 2 | single-file | PASS | blocking | PASS | blocking | no | 544.4 | 247.6 |
| 3 | multi-file | PASS | blocking | PASS | blocking | no | 207.9 | 45.1 |
| 4 | multi-file | PASS | blocking | PASS | blocking | no | 224.0 | 57.8 |
| 5 | single-file | PASS | blocking | PASS | blocking | no | 137.9 | 39.6 |
| 6 | single-file | PASS | blocking | PASS | blocking | no | 158.9 | 26.1 |
| 7 | multi-file | PASS | blocking | PASS | blocking | no | 134.5 | 35.3 |
| 9 | single-file | PASS | blocking | PASS | blocking | no | 104.6 | 25.0 |
| 12 | multi-file | FAIL:stray-edit | unverifiable | FAIL:stray-edit | unverifiable | no | 186.3 | 52.9 |

- Rescue reached accepted work on 0 of 8 tasks.
- Totals over all 12 tasks: Qwen4 alone 1622.8 s, Qwen4 plus rescue 2152.2 s, Sonnet direct 1334.0 s (ratio with rescue 1.61). Accepted: Qwen4 alone 4 of 12, Qwen4 plus rescue 4 of 12, Sonnet direct 2 of 12.
- Sums use the unrounded values and are rounded once.

## 5. Latency and usage per engine

| Task | Kind | Qwen4 wall | Qwen4 first edit | Sonnet wall | Sonnet first edit | Qwen4 / Sonnet |
|---|---|---|---|---|---|---|
| 1 | single | 80.3 | 62.2 | 22.9 | unavailable | 3.51 |
| 2 | single | 296.7 | 267.5 | 247.6 | unavailable | 1.20 |
| 3 | multi | 162.8 | 126.4 | 45.1 | unavailable | 3.61 |
| 4 | multi | 166.2 | 143.1 | 57.8 | unavailable | 2.88 |
| 5 | single | 98.4 | 83.7 | 39.6 | unavailable | 2.49 |
| 6 | single | 132.8 | 48.4 | 26.1 | unavailable | 5.09 |
| 7 | multi | 99.2 | 81.8 | 35.3 | unavailable | 2.81 |
| 8 | multi | 68.2 | 35.3 | 37.2 | unavailable | 1.83 |
| 9 | single | 79.6 | 73.5 | 25.0 | unavailable | 3.18 |
| 10 | single | 61.1 | 41.0 | 41.6 | unavailable | 1.47 |
| 11 | multi | 244.0 | 168.4 | 703.1 | unavailable | 0.35 |
| 12 | multi | 133.5 | 74.5 | 52.9 | unavailable | 2.52 |

| Engine | Single total | Multi total | All | Median | Max |
|---|---|---|---|---|---|
| Qwen4 | 748.9 | 874.0 | 1622.8 | 116.0 | 296.7 |
| Sonnet | 402.8 | 931.3 | 1334.0 | 40.6 | 703.1 |

- Qwen4 was slower on 11 of 12 tasks. Sonnet was slower on task 11 (703.1 s).
- The slowest Qwen4 attempt (task 2, 296.7 s) used 25% of the 1200.0 s bound.
- Sonnet's first-edit time is unavailable from its transport.

| Engine | Input | Output | Cache read | Cache write | cost_usd |
|---|---|---|---|---|---|
| Qwen4 | 533,066 | 66,004 | 5,252,413 | 0 | unavailable (12 of 12) |
| Sonnet | 160 | 50,994 | 5,624,891 | 1,276,940 | unavailable (12 of 12) |

- `cost_usd` is unavailable for every attempt. It is reported as unavailable, not zero.
- Sonnet runs on a subscription. Sonnet tokens that Qwen4 would save are subscription headroom, not cash.
  Qwen4's cost is local power and machine time, which this run did not measure.
- The two transports count tokens differently (pi counts the full prompt as input on each call; Claude
  Code reports most prompt tokens as cache reads and writes), so the columns are not one unit.

## 6. Engine-order effect

`--alternate` put Qwen4 first on tasks 1, 3, 5, 7, 9, 11 and Sonnet first on tasks 2, 4, 6, 8, 10, 12 (checked against the `started` stamps in `attempt.json`).

| Order | Engine | Tasks | Single | Multi | Raw gate PASS | Accepted | Wall total |
|---|---|---|---|---|---|---|---|
| Qwen4 first | Qwen4 | 6 | 3 | 3 | 6 | 2 | 764.3 |
| Qwen4 first | Sonnet | 6 | 3 | 3 | 6 | 0 | 870.9 |
| Sonnet first | Qwen4 | 6 | 3 | 3 | 6 | 2 | 858.5 |
| Sonnet first | Sonnet | 6 | 3 | 3 | 6 | 2 | 463.2 |

- Each attempt runs in a fresh clone, so order changes only machine and server cache state. Each group
  holds different tasks, so the split cannot tell an order effect from a task effect.

## 7. Comparison with 00050

00050 (run `ivan-20261130`) used a different model (`unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL`), server effort `medium`, 6 tasks,
and a different reviewer (opus through `sonnet-run.sh`, the same family as Sonnet). This run uses
`unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` at `high`, 12 new tasks vetted with the 00182 `side_effects` and `coverage` checks,
and a cross-family reviewer (codex). The two runs are not directly comparable.

| Engine | Run | Attempts | Raw gate PASS | Review clean | Accepted | Adjudicated (00050 only) | Wall total |
|---|---|---|---|---|---|---|---|
| Qwen | 00050 | 6 | 6 | 6 | 5 | 4 of 5 | 1926.0 |
| Qwen4 | 00183 | 12 | 12 | 4 | 4 | - | 1622.8 |
| Sonnet | 00050 | 6 | 6 | 6 | 5 | 5 of 5 | 759.5 |
| Sonnet | 00183 | 12 | 12 | 2 | 2 | - | 1334.0 |

- What changed: the 00050 reviewer judged 12 of 12 attempts clean. The codex reviewer here judged 6 of the 22 reviewed attempts clean. Raw gate PASS held for every attempt in both runs, so the gate alone does not separate the engines. The stricter reviewer lowered both engines' accepted counts far more than it separated them.
- 00050 added a post-review adjudication layer; this run has none. Its adjudicated column is for reference.
- Wall ratio Qwen/Sonnet: 00050 2.54, this run 1.22. Different models, tasks and effort, so the ratios do not compare directly.
- Both runs lost one task to the same environment effect: tracked build output under `src/tools/postup/adapters/web/frontend/build/` rewritten during a test run (00050 task 4, here task 12). The 00182 `side_effects` check did not catch it here, because it runs the spec's `--no-project` `candidate_cmd`, not the command the engine chooses.

## 8. Sample limits

- n = 12 task pairs (6 single-file, 6 multi-file), one attempt each. One task is 8.3 percentage points.
- The accepted difference rests on 2 discordant pairs (p = 0.50). Neither direction is shown.
- Accepted counts depend on one reviewer model at its default settings, one call per attempt, with no
  second reviewer and no adjudication. The scope-only findings (section 3) show how far one rubric reading
  moves the score.
- Task 12 was lost to build output for both engines, and its review is `unverifiable` (no call).
- No calibration run was made for Qwen4 at `high` (deviation D5). This run is the first evidence of its fit
  to the 1200.0 s bound.
- 4 repos (agent-skills, claude-agoge, claude-autopilot, gems); Python in 11 tasks, Bash in 1 (task 9). The tasks are small backend changes.
- No promotion threshold. This report changes no routing, `approved-models.txt` or `default-model.txt`.
- Blind review coverage: 22 of the 24 attempts got a blind review call. Attempts 12-qwen-a1 and 12-sonnet-a1 got none, because the generated frontend build files in their diffs carry the packet screen words, so their rows are `review_verdict: unverifiable` (design § Rows without a call). Both attempts are FAIL (`FAIL:stray-edit`), so no accepted count changes. The PRD's requirement to review every diff remains unmet. All 22 calls used an OpenAI-family model.
- Oracle gap, task 4: the sealed oracle does not kill a candidate that leaves the `handle_patch` success path returning the legacy dict (one mutant covers patch and open together and breaks only open). Qwen's task 4 attempt did exactly that and passed the gate. A raw gate PASS on task 4 therefore does not prove the patch requirement.
- Oracle gap, task 6: the no-extra-file check of the sealed oracle looks only under `prds/`. Qwen's task 6 attempt left `.prd-claim.lock` in the parent directory and passed the gate. A raw gate PASS on task 6 therefore does not prove the no-stray-file requirement. Task 6 also uses a race-based oracle (16 forked writers); the protocol admits a flaky pass stays possible in principle.
