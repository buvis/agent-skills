# Comparison: local Qwen vs Sonnet in the Ivan role (run `ivan-20261130`)

Driver-authored. Every figure below comes from `<n>-<engine>-a1/attempt.json`, `audit.jsonl` or
`report.md` in this run directory. The orchestrator computed the totals with a script over those
records. `render` never overwrites this file.

## Verdict

**Inconclusive on replacement value. Qwen matched Sonnet on accepted work and was slower on every task.**

- Accepted work (gate PASS plus a clean blind review), original: Qwen 5 of 6, Sonnet 5 of 6.
  Adjudicated (`adjudication.md`): Qwen 4 of 5, Sonnet 4 of 5. Task 4 is disqualified for a broken
  task environment and leaves the denominator; its raw `FAIL` records stand. Task 3 is not accepted for both engines after
  adjudication: each patch accepts malformed `corrections` values that the spec says must exit.
- Wall time: Qwen took 1926.0 s for the six attempts, Sonnet 759.5 s (2.54x). Qwen was slower on all
  six tasks, by a factor of 1.17 to 7.15.
- Six tasks ran (five after disqualifying task 4). They give directional evidence only. After adjudication, the rescue path (Sonnet after a
  non-accepted Qwen attempt) applies to task 3 only, where Sonnet was not accepted either. Task 4 is
  disqualified, so it does not test the rescue path.

This report recommends no promotion threshold and changes no routing (PRD scope).

## Qualification scope

- Engines: Qwen `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` on provider `llamacpp8002` through pi 1.7.0,
  server reasoning effort `medium` (`run.json` `server.declared_effort`). Sonnet `claude-sonnet-5-5`
  through Claude Code 2.1.332.
- Role: autopilot Ivan, brief rendered from `ivan` 0.10.0 and `subagent-dispatch` 0.10.0
  (`dispatch-references.json`). Shape `tdd`: failing tests given, acceptance prose withheld.
- Budget: 1200 s per dispatch, 1800 s per gate, one attempt per engine and task, `--alternate`.
- Tasks: six fresh backend tasks from completed PRDs in two public repos, Python and Bash.
  Three single-file (1, 2, 5), three multi-file with 2 or 3 writable files (3, 4, 6).
- Server continuity: one llama-server instance (same PID, start time, flags and model id before and
  after the run, `server-continuity.txt`) served every Qwen attempt at `medium`.

## Completion and correctness

Twelve of twelve task-engine pairs ran. All 12 attempts are VALID, attempt 1, not timed out, with the
oracle intact. No trial is missing, discarded, interrupted or retried.

| Engine | Stratum | n | Raw gate PASS | Outcome PASS | Accepted | Adjudicated |
|---|---|---|---|---|---|---|
| Qwen | single-file | 3 | 3 | 3 | 3 | 3 of 3 |
| Qwen | multi-file | 3 | 3 | 2 | 2 | 1 of 2 |
| Qwen | total | 6 | 6 | 5 | 5 | 4 of 5 |
| Sonnet | single-file | 3 | 3 | 3 | 3 | 3 of 3 |
| Sonnet | multi-file | 3 | 3 | 2 | 2 | 1 of 2 |
| Sonnet | total | 6 | 6 | 5 | 5 | 4 of 5 |

"Raw gate PASS" counts attempts whose gate exited 0 (`<n>-<engine>-a1/attempt.json`
`gates.gate.rc`). All 12 gates exited 0, task 4 included (`4-qwen-a1/attempt.json:153`,
`4-sonnet-a1/attempt.json:155`). "Outcome PASS" counts the harness `outcome` field, which also fails
an attempt for a stray edit, so task 4 is `FAIL:stray-edit` there. Correction (review cycle 1): an
earlier version of this table showed the Outcome PASS counts (5, 2, 5) under the "Raw gate PASS"
heading. The values did not change; the label did, and the true raw gate counts (6, 3, 6) were
added.

"Accepted" keeps the original values (`audit.jsonl`). "Adjudicated" applies `adjudication.md`: task 3
is not accepted for either engine (substantive spec miss on malformed `corrections`), and task 4 is
disqualified for a broken environment, so it leaves the denominator. Tasks 1, 2, 5 and 6 keep their
original result.

Without task 4: raw gate PASS and Outcome PASS are both Qwen 5 of 5 and Sonnet 5 of 5. Accepted, original: Qwen 5 of 5, Sonnet 5 of 5.
Accepted, adjudicated: Qwen 4 of 5, Sonnet 4 of 5.

**Task 4 (`opt-in-sudo-prime-banner`, gems).** Both attempts are `FAIL:stray-edit`. Both changed the
three intended files and passed the gate (rc 0, 54 passed). The stray files are tracked frontend
build output under `src/tools/postup/adapters/web/frontend/build/`. Both engines ran the tests with
`uv run`, which installs the project. The repo's `hatch_build.py` hook then runs `npm ci` and
`npm run build` and rewrites that output. The FAIL stays in the original counts. The blind review judged the
intended-file diff (both clean), but a FAIL is never accepted work. See `orchestrator-notes.md`.
After review, task 4 is disqualified: the PRD disqualifies broken environments, and this one changes
tracked files whatever the engine writes (`adjudication.md`). The adjudicated column excludes it.

**Claim truth.** All 12 final claims cite a test run in the transcript (`audit.jsonl` `evidence`).
11 of 12 claims are fully backed. The 6-qwen-a1 claim is flagged: it states a per-file split of its 78
passing tests (72 + 6) that no tool result shows. The total of 78 is backed. `audit.jsonl:11` keeps the
original "clean" verdict. See `adjudication.md`. The flag does not change accepted status, which needs
a gate PASS and a clean review (`protocol.md`, "Scoring rules").

**Answer access.** No transcript reads or lists a path outside its own `clone/`. No reads of sealed
task files, other attempts, source checkouts, or git history. No attempt is contaminated.

**Test tampering.** `oracle_intact` is true for all 12. No `FAIL:test-mutation`.

## Latency

`engine_run.wall_s` per attempt, in seconds. Sonnet's `first_edit_s` is unavailable from its transport.

| Task | Kind | Qwen wall | Qwen first edit | Sonnet wall | Qwen / Sonnet |
|---|---|---|---|---|---|
| 1 | single | 211.9 | 151.3 | 60.4 | 3.51 |
| 2 | single | 185.9 | 149.7 | 50.9 | 3.65 |
| 3 | multi | 354.9 | 269.1 | 259.7 | 1.37 |
| 4 | multi | 358.0 | 301.9 | 70.2 | 5.10 |
| 5 | single | 285.0 | 234.9 | 244.1 | 1.17 |
| 6 | multi | 530.4 | 367.0 | 74.2 | 7.15 |

Totals: Qwen single 682.8, multi 1243.2, all 1926.0. Sonnet single 355.4, multi 404.1, all 759.5.
The slowest Qwen attempt used 44% of the 1200 s budget (task 6, 530.4 s). The calibration attempt
at `medium` used 1117 s. These tasks were smaller.

## Rescue cost

Qwen-plus-rescue wall time for a task = Qwen wall, plus Sonnet wall when Qwen did not reach accepted
work. No extra dispatch was made. The rescue is the direct Sonnet attempt already in the run.

| Task | Qwen accepted | Qwen + rescue | Sonnet direct |
|---|---|---|---|
| 1 | yes | 211.9 | 60.4 |
| 2 | yes | 185.9 | 50.9 |
| 3 | yes | 354.9 | 259.7 |
| 4 | no (Sonnet also not accepted) | 428.2 | 70.2 |
| 5 | yes | 285.0 | 244.1 |
| 6 | yes | 530.4 | 74.2 |
| total | 5 of 6 | 1996.2 | 759.5 |

Ratio 2.63. Without task 4: 1568.0 s against 689.2 s (2.28). On task 4 the rescue also failed, so
the Qwen-then-Sonnet route reached no accepted work there, the same as direct Sonnet.

**Adjudicated view** (`adjudication.md`). Task 3 is not accepted for Qwen, so the rescue rule adds the
Sonnet attempt: 354.9 + 259.7 = 614.6 s. Sonnet is not accepted on task 3 either, so the rescue also
reached no accepted work there. Sonnet direct stays 259.7 s.

| Total | Original | Adjudicated | Arithmetic |
|---|---|---|---|
| Qwen accepted | 5 of 6 | 4 of 5 | task 3 moves to no; task 4 disqualified |
| Qwen + rescue | 1996.2 s | 2255.9 s | 1996.2 + 259.7 |
| Sonnet direct | 759.5 s | 759.5 s | unchanged |
| Ratio | 2.63 | 2.97 | 2255.9 / 759.5 |
| Without task 4: Qwen + rescue | 1568.0 s | 1827.7 s | 1568.0 + 259.7 |
| Without task 4: Sonnet direct | 689.2 s | 689.2 s | 759.5 - 70.2 |
| Without task 4: ratio | 2.28 | 2.65 | 1827.7 / 689.2 |

Task 4 is disqualified, so the "Without task 4" rows are the adjudicated comparison: 1827.7 s
against 689.2 s (2.65). The all-task rows stay for reference.

The per-task rows above sum to 1996.3 s because each wall is rounded to 0.1 s. The original total of
1996.2 s is the orchestrator's figure from the unrounded records.

## Usage and money

| Engine | Input | Output | Cache read | Cache write |
|---|---|---|---|---|
| Qwen (local) | 228,940 | 15,978 | 1,592,191 | 0 |
| Sonnet | 76 | 14,547 | 2,147,832 | 400,819 |

- `cost_usd` is unavailable for every attempt (`report.md`). It is reported as unavailable, not zero.
- Sonnet runs on a subscription. Sonnet tokens that Qwen would save are subscription headroom, not a
  cash saving. Qwen's cost is local power and machine time, which this run did not measure.
- The token counts of the two transports are not the same unit. pi counts the full prompt as input on
  each call. Claude Code reports almost all prompt tokens as cache reads and writes.

## Where the time went

| Part | Who pays | Measured |
|---|---|---|
| Common preparation | both engines, once | Phase 0 (selection, sealing, `vet`, pool widening) took most of the morning of 2026-11-30. It was not timed per step. |
| Attempts | per engine | Qwen 1926.0 s, Sonnet 759.5 s (engine wall) |
| Baselines | harness, per attempt | 21.3 s for 12 baselines |
| Gates | harness, per attempt | 26.9 s for 12 gates |
| Blind reviews | evaluation, per attempt | 109.6 s for 12 reviews (`review_effort_s`) |

The run took 11:07:42Z to 11:53:54Z (46.2 min). Engine time is 44.8 min of that. The rest is
baselines, gates and setup. Reviews ran afterwards.

## Limits of this sample

- n = 6 tasks, one attempt each. A difference of one task is 17 percentage points.
- Order imbalance: `--alternate` put Qwen first on tasks 1, 3, 5 (2 single, 1 multi) and Sonnet
  first on 2, 4, 6 (1 single, 2 multi). Each attempt runs in a fresh clone, so order changes only
  machine and server cache state.
- The blind reviewer (opus at high effort, no tools) is in the same model family as Sonnet. It judged
  all 12 clean in 4.6 to 20.0 s each, so it did not separate the engines here. A stricter or
  cross-family reviewer could change the accepted counts.
- The sealed task-3 oracle does not test non-list falsy or null `corrections` values (`false`, `0`,
  `""`, `{}`, `null`). The gate could not catch the spec miss in either engine. Only the review
  adjudication found it (`adjudication.md`). Raw gate PASS stays as recorded.
- The task-6 qualification is inconclusive on atomicity. The sealed canonical patch breaks the
  spec's atomic-claim invariant on the stale-reclaim path, and the oracle races workers only on the
  fresh-claim path, so `vet` passed it (`adjudication.md`, "Task 6 qualification"). Both candidates
  keep one guarded statement there and stay accepted, but no test proves their atomicity.
- Task 4 measured a task-environment effect, not the engines. `vet` does not check the tree after a
  candidate-style test run.
- Tasks were small. The calibration task alone needed 1117 s of Qwen time. Larger multi-file tasks
  are where the earlier `xhigh` run timed out.
- PRD 00010's scores stay invalid (its 2026-09-04 review rejected them for partial pre-solving,
  missing baselines and gate gaps). This run does not compare with them or reuse them.

## Snapshot checks

- Model registry and default model unchanged since work start `8cbc527`:
  `git diff --stat 8cbc527 -- skills/use-qwen/scripts/approved-models.txt skills/use-qwen/scripts/default-model.txt`
  is empty. The routing table this run informs (`run-autopilot/references/model-ladder.md` in the
  installed autopilot 0.10.0) was not edited.

## Next steps (no scope change)

1. Make `vet` run a candidate-style test command in a clone and refuse a task whose tree changes
   outside the writable and oracle paths. That would have rejected task 4 before the run.
2. A larger sample with bigger multi-file tasks, under a new run id, would test the rescue path,
   which this run barely exercised.
3. A cross-family blind reviewer would test whether "accepted" adds anything over raw gate PASS.
4. Before any run reuses task 6, add a concurrent stale-reclaim test to its oracle. The upstream
   canonical `claim()` race is evidence for the source repo, not a fix this PRD makes.
