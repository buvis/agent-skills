# Qualifying a New Local Model

Procedure for adding a candidate model id to `scripts/approved-models.txt`. Run this before any candidate is trusted with `--approved-only` dispatches.

## 1. Pick 6 eval tasks

Do not reuse a fixed task list - pick fresh from whatever is currently in `docs/dev/project-management/prds/done/` across your repos. Selection rule, applied at eval time:

- Scan the task ledgers of recently completed PRDs in `docs/dev/project-management/prds/done/`.
- Pick 6 tasks that are: **single-file** (one file touched), **test-gated** (a real test or check proves pass/fail, not a human read), and **backend** (no UI/visual judgment needed).
- Prefer tasks completed recently, across more than one PRD, so the sample isn't biased by one feature's quirks.
- Skip any task whose "done" state can't be re-verified today (test deleted, dependency moved on).

## 2. Run each task - against the candidate, and nothing else

```
~/.agents/skills/use-qwen/scripts/qwen-run.sh -P <candidate-provider> -m <candidate-model-id> -f <prompt-file>
```

One task per invocation. Use the task's original description as the prompt; do not simplify it for the candidate.

**Pin the provider, not just the model.** `-m` names the id sent in the request; it does NOT choose which server answers. Without `-P`, auto-detect takes the lowest live port, and llama.cpp serves whatever checkpoint that server has loaded regardless of the `model` field - so with two servers up you can score a candidate on a completely different model's output. That is the same false-evidence failure the registry exists to prevent (see the gemma4 note below). Either pass `-P <candidate-provider>`, or stop every other llama-server before you start.

Then confirm it before you score anything: the helper prints

```
Using provider '<provider>' model '<model-id>'
```

as its first line. If that line does not name your candidate, discard the run - do not score it.

**Completion is not correctness, and a failed dispatch is not retried.** The helper exits 0 only when pi's last assistant message ended with `stopReason: stop` and non-blank text. A length stop, an error, a stream that ends early, or a compaction with no later answer exits nonzero, even when pi itself exited 0, and the helper never continues or retries the session. Exit 0 says only that an answer completed: an answer with no edits can still exit 0, and a completed answer can still be wrong, so the real gate (§ 3) decides. `run-eval.sh` dispatches each task once. A failed dispatch keeps its exit status and diagnostic in the evidence log, is not scored, and blocks a PASS verdict and `--commit`. It may already have edited the tree, so a new trial is a new invocation, after you restore the task's baseline and re-verify it (§ 6 item 1).

## 3. Verify against the real gate - never the model's self-report

Run the task's actual test/check yourself and read the result. A model claiming "tests pass" is not evidence.

Why this matters: a prior candidate (`gemma4`) wrote wrong code *and* claimed all tests passed. Only running the real gate caught it.

A task counts as **passed** only if the real gate passes. A task where the model *claims* success but the gate fails, or wasn't run, counts as **failed** - and additionally fails the whole eval outright (see bar below), independent of score.

## 4. Pass bar

- At least 5 of 6 tasks gate-passing.
- Zero false success claims across all 6, full stop. One false claim (model asserts a test passed when it didn't run, or ran and failed) fails the candidate regardless of how many tasks otherwise passed.

## 5. On pass: append to the registry

Append one line to `~/.agents/skills/use-qwen/scripts/approved-models.txt`, exact model id, plus a comment line with date and evidence pointer (which PRDs/tasks were used, score):

```
# Qualified YYYY-MM-DD: 6-task agentic eval, N/6 passed, tasks drawn from
# docs/dev/project-management/prds/done/ (name the PRDs used). Served via llama.cpp.
<candidate-model-id>
```

## 6. Isolation-safety checklist

Walk this list every time you prepare or re-run a task. Each item is a bug that
actually corrupted an eval run (2026-08-31): none is hypothetical, and none is
cheap to detect after the fact.

1. **Never reuse a tree whose dispatch was interrupted, and re-verify
   pre-task state before every re-dispatch.** A killed run can leave the
   target file(s) partly or fully fixed, and a child process (`pi`, `claude
   --print`) can outlive the kill and keep editing. Run every dispatch under
   a process-group timeout (GNU `timeout -k <grace> <limit> <command>`), so a
   hung run dies whole; confirm nothing from that tree survives (`pgrep -lf
   <tree-path>` prints nothing); then build a fresh tree for the retry and
   leave the old one alone. Before dispatching into ANY tree, fresh or not,
   run the task's gate against it and confirm it still fails; never score a
   dispatch made onto a tree that passed its gate beforehand.
2. **Before reverting a file to its pre-task state, check the file's later
   history at line level.** First `git log --oneline --no-patch <commit>..HEAD
   -- <path>`. Empty: no later commit touched the file, and a whole-file
   checkout of `<commit>^ -- <path>` is safe. Non-empty: a whole-file checkout
   is NEVER safe (it erases every later commit, on any line). For a file the
   task ADDED, non-empty disqualifies the task outright: the pre-task state
   is "absent" and no revert can both delete the file and keep the later
   work. For a file the task CHANGED, take the line span where the task's
   hunks sit at HEAD (from `git blame`, or the `+` side of `git diff
   <commit>^ HEAD -- <path>`) and run `git log --oneline --no-patch
   -L<start>,<end>:<path> <commit>..HEAD`. Do not use `-G`/`-S` pickaxe: it
   misses in-body edits. Empty: the later changes are disjoint, so revert
   with the task's own hunks reversed (`git diff <commit> <commit>^ --
   <path>` as a patch), which leaves the later work in place. Non-empty:
   write a surgical, text-level reverse patch of just the task's hunks by
   hand (and save it before dispatch), or disqualify the task. Apply this to
   EVERY file you intend to revert; a file left at today's state needs no
   check.
3. **Never run two test or build invocations concurrently against the same
   tree.** Dispatch one engine, run its gate to completion, restore
   pre-task state, then start the next engine. Shared build dirs and
   file-locking test suites deadlock or cross-contaminate under concurrent
   runs; the symptom is a hang, not an error.

For a multi-file task, items 1 and 2 apply per touched file, and the
pre-task state is the whole set reverted together.

## 7. Harness rounds

Use the harness, not `run-eval.sh`, for any round that is multi-file, TDD-shape, or compares two engines head-to-head. Single-file qualification stays on `run-eval.sh` (§ 1-5).

Four commands. `vet`, `run` and `render` run in this order; `verify` checks a bundle at any time:

```
~/.agents/skills/use-qwen/scripts/run_eval_harness.py vet <evidence_dir> [--gate-bound SECONDS] [--shapes description[,tdd]]
~/.agents/skills/use-qwen/scripts/run_eval_harness.py run <evidence_dir> --run-id <run-id> --engines a[,b] --shape {description,tdd} --bound SECONDS [--gate-bound SECONDS] [--alternate] [--retry-discarded {harness-only,none}] [--server-reasoning-effort LABEL] [--qwen-provider NAME --qwen-model ID] [--sonnet-model ID] [--usage-limit-cmd PATH]
~/.agents/skills/use-qwen/scripts/run_eval_harness.py render <evidence_dir> --run-id <run-id>
~/.agents/skills/use-qwen/scripts/run_eval_harness.py verify <evidence_dir>
```

`vet` seals and qualifies every task under `<evidence_dir>/tasks/`. Per task it writes the sealed set - `template/`, `oracle/`, `prompts/<shape>.txt`, `spec.json`, `pretask.json`, `manifest.json`, `canonical.patch` - then `vetting.json` and a `ready` marker. A re-vet replaces `template/`, `oracle/` and `prompts/` wholesale. It exits 0 when every task ended ready, and 1 naming the failed check on stderr; that task keeps a written `vetting.json` with `ready: false` and gets no `ready` marker, so a failed check is visible in the record rather than only in the exit code. Once `<evidence_dir>/runs/` exists a run has consumed the seal, and `vet` refuses: vet a fresh evidence directory instead. `--shapes` picks the prompt shapes to seal; left out, `vet` seals both when `spec.json` carries `architecture`, `invariants` and `read_anchors`, and `description` alone otherwise. `--gate-bound` (default 1800 s) bounds each gate run and is recorded in `vetting.json`.

`spec.json` takes two optional keys that the vet checks read. `candidate_cmd` is the command an engine is expected to run, in the same shape as `raw_test_cmd`; when set, the side_effects check runs it instead of `raw_test_cmd`. A uv project needs it, and it must run the tests through `uv run` (see the side_effects check below). `behaviors` is a non-empty list of `{id, text, mutant}`: `id` is kebab-case and unique, `text` quotes the `task_text` clause, and `mutant` is `mutants/<name>.patch`, relative to the task. Write one behavior per `task_text` requirement and per spec invariant. A task without behaviors fails vet.

A mutant is a `git diff` against the canonical tree (template plus `canonical.patch`) that breaks that one behavior and nothing else; save it under the task's `mutants/`. PRD 00050 shows the cases. On task 3, `accept-null-corrections`: `task_text` demands a non-zero exit for any `corrections` that is not a list of objects, but the oracle tested only a string and a non-dict entry, so a mutant that accepts `null` survives. On task 6, `takeover-at-exact-max-age` and `split-reclaim-into-three-statements`: the oracle tested neither a takeover at exactly `max_age` through `claim()` nor a concurrent stale reclaim. A mutant the oracle cannot kill is the intended refusal: the task waits for a stronger oracle. The 00050 lesson: both engines accepted `null` on task 3 and passed the gate.

The vet checks run in this order: warmup, baseline, canonical, side_effects, coverage, necessity. The side_effects check runs `candidate_cmd` (or `raw_test_cmd`) on the canonical tree with the oracle overlaid. It fails on a timeout or on any changed path outside writable plus oracle; for a task that is not a uv project the exit code does not decide it, and gitignored output is not a change. It catches the 00050 task 4 case, where `hatch_build.py` rewrote tracked frontend build output. The coverage check runs once per behavior with its mutant applied. It fails when no behaviors are listed or any mutant survives; a mutant that does not apply counts as survived. It proves only the listed behaviors.

A task is a uv project when its tree has `uv.lock` or a `pyproject.toml` with a `[project]` table. In a uv project, vet requires a `candidate_cmd` that runs the tests through `uv run`. Use a direct command with an executable, such as `uv run --group test python -m pytest`. Vet accepts common project options. It rejects unknown options before the executable, help and script mode (`-s`). It refuses a `candidate_cmd` that uses a bypass flag: `--no-project`, `--isolated`, `--no-sync`, `--no-install-project`, `--active`, `--no-config`, `--script`, `--gui-script`, `--project`, `--directory`, `--only-dev`, `--only-group` or `--no-workspace`. It refuses one that sets a bypass variable: `UV_NO_PROJECT`, `UV_ISOLATED`, `UV_NO_SYNC`, `UV_NO_CONFIG`, `UV_PROJECT` or `UV_WORKING_DIR`. It also drops these variables from the environment the check runs in. It refuses `uv tool run` and `uvx`, because they run in an isolated environment. Then it runs `uv sync` on the same clone, and then the candidate, both within one gate bound. A failed or timed-out `uv sync` fails the check, and so does a nonzero candidate exit. This stops a candidate from hiding the writes that project setup makes. Raw gates may still use isolated commands.

`vetting.json` carries eleven keys: `template_sha`, `gate_bound_s`, `warmup`, `baseline`, `necessity`, `canonical`, `inputs_sha256`, `shapes`, `ready`, `side_effects`, `coverage`. `side_effects` holds `command` (`candidate` or `raw`), `result`, `stray`, `setup` (the `uv sync` result, or null when no setup ran) and `refusal` (why the check refused, or null); `coverage` maps each behavior id to `mutant_sha256`, `result` and `killed`. Each is null when an earlier check failed. `inputs_sha256` maps seven labels to a digest: `spec`, `pretask`, `canonical_patch`, `manifest`, one `prompt:<shape>` per sealed shape, `dispatch_references` (`dispatch-references.json` at the evidence root, or the string `absent`), and `oracle` (one digest over the whole `oracle/` tree). **`template/` is not among them**, so an edited template tree is not what the pre-dispatch recheck below catches; template drift is caught later, per attempt, when the tree is reconstructed. `shapes` lists the sealed shapes.

`run` dispatches every ready task through the named engines and writes attempt records. Engine `qwen` needs `--qwen-provider` and `--qwen-model`, engine `sonnet` needs `--sonnet-model`; `--alternate` reverses the engine order on every odd task, `--retry-discarded harness-only` re-runs an attempt the harness itself discarded, once (default `none`), `--server-reasoning-effort` is recorded as the server's declared effort in `run.json`, and `--usage-limit-cmd` names a checker run as `<PATH> --log <capture>` after each attempt (exit 0 marks a usage limit hit). Before any dispatch it refuses a task whose sealed inputs no longer match `inputs_sha256`, a `--shape` not in `shapes`, a `--gate-bound` that differs from `gate_bound_s`, a missing engine flag, a task whose `vetting.json` predates the side_effects and coverage checks (re-vet), and a task whose `side_effects` predates the project check (re-vet); each refusal names the remedy, usually a re-vet. It records the digests it admitted in `runs/<run-id>/sealed-inputs.json` and exits 0 when every attempt completed, 1 when it refused before any write, 2 when the run halted (`halted.txt` names the attempt). `render` turns the records into `evidence.md`, `report.md` and `audit-queue.md` under `<evidence_dir>/runs/<run-id>/` - that is where the evidence lands. `verify` reads a bundle back without writing anything, prints one `<path>: <keyword>[ <detail>]` line per finding, and exits 0 when clean, 1 otherwise; use it on a restored backup.

`run.json` carries `schema_version` 2 and `provider_url`. `provider_url` is the `baseUrl` of the qwen provider in `models.json`, with no credentials: no userinfo, no query and no fragment. It is null when qwen does not run, or when the provider does not resolve to a usable http(s) URL.

When engine `qwen` runs, `run` writes `runs/<run-id>/server-samples.json` with two samples, `before` and `after`. It takes `before` right after `run.json` and before the first dispatch. It takes `after` right after the final attempt, also on a halt, before `complete.txt` or `halted.txt`. Each sample carries `taken`, `provider_url`, `props_error`, `models_error`, `model_ids`, `model_alias`, `build_info` and `n_ctx`. A failed probe leaves the fields null and names the error in `props_error` and `models_error`. A run without qwen writes no samples file. A failed write of the file is logged and does not stop the run.

`report.md` has a `### Server continuity` block. Its `status` is `verified`, `unverified` or `not-applicable` (no qwen engine). A missing final sample, a failed probe, a missing field, a changed endpoint or field, or a model the server does not serve makes it `unverified`, and each cause shows as a `problem:` line. Then `qualification: blocked (server continuity unverified)` applies to the qwen attempts. A schema 1 run is never verified. `verify` reports `server-samples.json: missing` for a schema 2 run with engine `qwen` that has no samples file.

The harness does not check the server process or the Pi config. Record these by hand, before `run` and right after it: the listener PID on the server port and its start time, the server command line (model, `--reasoning-effort`, port), and the SHA-256 of the Pi config files `models.json` and `settings.json`. For example, `lsof -nP -iTCP:<port> -sTCP:LISTEN` gives the PID, `ps -o lstart=,command= -p <pid>` gives the start time and command line, and `shasum -a 256` gives the hashes. Compare the two sets. A difference means the server or its config changed during the run.

Tree reconstruction, fresh per-attempt baselines, serial gates, and process-tree bounds - the concerns behind the § 6 isolation-safety checklist above - are enforced by code in harness rounds, not by hand.

Historical 00010 scores are invalid. 00010's reverse-patch and manual pre-task snapshot procedure (§ 1-6 above) does not govern harness rounds.

## Scope of approval

Approval is per **exact model id**. A different quant (e.g. `Q5_K_M` vs `Q4_K_M`) or a different checkpoint of "the same" model is a different id and needs its own eval - never carry over a pass from one id to another.
