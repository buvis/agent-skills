# Design: 00183 Qwen in the Ivan Role, Larger Sample, Cross-Family Review

This PRD writes no production code. It reruns the 00050 procedure
(`docs/dev/project-management/designs/00050-qwen-ivan-capability-eval-v1-design.md`,
executed record `docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md`)
with three changes: twelve tasks vetted under the 00182 `side_effects` and
`coverage` checks, a blind reviewer outside the Anthropic and Qwen families
(`codex-run.sh`), and an engine order balanced per task kind. Everything the
00050 design fixes and this doc does not override applies unchanged; this doc
restates every contract a task needs, so a planner can work from it alone.

## Architecture fit

- Layer: `skills/use-qwen` eval harness (read-only for this PRD) and the
  durable store `docs/dev/project-management/audit-results/`.
- The harness owns sealing and qualification (`vet`, now with `side_effects`
  and `coverage`, PRD 00182, merged in `a172a23`), dispatch and gates (`run`),
  counting (`render`) and integrity (`verify`). This PRD feeds inputs and
  audits outputs. A harness defect found mid-run is recorded as a shortfall
  and filed as a new PRD, never patched in this run (protocol drift).
- `run` refuses any task whose `vetting.json` lacks `side_effects` or
  `coverage` (`eval_harness/attempt.py` line 208), so 00050's sealed tasks
  cannot be reused even by mistake.
- Engines as in 00050: `qwen` through `~/.agents/skills/use-qwen/scripts/qwen-run.sh`
  against llama-server on port 8002 (provider `llamacpp8002`); `sonnet`
  through `~/.agents/skills/use-sonnet/scripts/sonnet-run.sh` (reads the
  setup-token file itself).
- Reviewer: `codex-run.sh` from the installed autopilot plugin's `use-codex`
  skill (`<autopilot-plugin-root>/skills/use-codex/scripts/codex-run.sh`,
  resolved from `~/.claude/plugins/installed_plugins.json` at use time, never
  hardcoded by version). Backend `codex` when the `codex` CLI is on PATH,
  else `copilot` with the helper's curated 1x default model.
- Public repository: committed files carry no home paths or private names; the
  harness runs in a private working dir and a sanitized allowlist copy is
  committed (00050 precedent).

## Module placement

All new files. No existing file in the repo is edited except the project
capsule and the PRD task ledger (by plan-tasks/work).

| Path | Kind | Written by |
|---|---|---|
| `~/.local/state/agent-evidence/00183/ivan-run/` (`<evidence_dir>`) | working evidence dir, outside every repo, inside backed-up `~/.local` | T1 |
| `<evidence_dir>/dispatch-references.json` | input | T1 |
| `<evidence_dir>/tasks/<n>-<slug>/spec.json`, n = 1..12 | input | T1 |
| `<evidence_dir>/tasks/<n>-<slug>/mutants/<behavior-id>.patch` | input | T1 |
| `<evidence_dir>/tasks/<n>-<slug>/{template,oracle,prompts,pretask.json,manifest.json,canonical.patch,vetting.json,ready}` | sealed | `vet` |
| `<evidence_dir>/behavior/<n>-<slug>-{baseline,canonical}.txt` | per-test evidence | T1 |
| `<evidence_dir>/rejected/<n>-<slug>/` | replaced tasks, kept for audit | T1 |
| `<evidence_dir>/protocol.md` | input | T1, T2, T3, T4 |
| `<evidence_dir>/server-continuity.txt` | pre/post server record | T1 (pre), T2 (post) |
| `<evidence_dir>/runs/ivan-00183/` | run records | `run` (T2) |
| `<evidence_dir>/runs/ivan-00183/{audit.jsonl,blind-map.json}` | review results | T3 |
| `<evidence_dir>/runs/ivan-00183/{evidence.md,report.md,audit-queue.md}` | rendered | `render` |
| `<evidence_dir>/runs/ivan-00183/comparison.md` | analysis | T4 |
| `~/.local/state/agent-evidence/00183/ivan-00183.tar.gz` | private archive of the whole working dir | T4 |
| `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/` | committed public bundle | T4 |

Run id: `ivan-00183` (fixed by the PRD). Committed bundle path follows the
PRD's `qwen-ivan-<run-id>` pattern.

Bundle allowlist (copied; nothing else):

- evidence root: `protocol.md`, `dispatch-references.json`,
  `server-continuity.txt`, `behavior/*.txt`;
- per task: `spec.json`, `mutants/`, `pretask.json`, `manifest.json`,
  `canonical.patch`, `vetting.json`, `ready`, `oracle/`, `prompts/`;
- per run: `run.json`, `sealed-inputs.json`, `progress.log`, `complete.txt`
  or `halted.txt`, every run-level `<n>-<slug>.prompt.txt`, `audit.jsonl`,
  `review-extra.jsonl`, `answer-access.jsonl`, `blind-map.json`, `evidence.md`, `report.md`, `audit-queue.md`,
  `comparison.md`, `verify-working.txt`, `verify-copy.txt`;
- per attempt: `attempt.json`, `sealed.json`, `prompt.txt`, `status.txt`,
  `progress.log`, `diff.patch`, `out.txt`, `wrapper.txt`, and every
  `baseline.*`, `gate.*`, `own.*`, `ablate.*` file.

Never copied: `tasks/*/template/`, every `clone/` and `*-clone/`,
`pi-sessions/`, `session.jsonl` and every other full transcript, any `.git`,
review packets, raw reviewer outputs and stderr, and codex rollout copies
(they stay in the archive: T3 copies them into `<evidence_dir>/reviews/`
before the archive step, so the tarball holds them). Expected
copy-only `verify` findings: `tasks/<n>-<slug>/template: missing` for each
task, plus digest drift on files the privacy pass rewrote; any other line is
a defect.

## Interfaces & contracts

### Harness commands (verbatim)

```
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py vet ~/.local/state/agent-evidence/00183/ivan-run --gate-bound 1800 --shapes tdd
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py run ~/.local/state/agent-evidence/00183/ivan-run --run-id ivan-00183 --shape tdd --engines qwen,sonnet --bound 1200 --gate-bound 1800 --alternate --retry-discarded harness-only --server-reasoning-effort high --qwen-provider llamacpp8002 --qwen-model unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL --sonnet-model claude-sonnet-5-5
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py render ~/.local/state/agent-evidence/00183/ivan-run --run-id ivan-00183
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py verify ~/.local/state/agent-evidence/00183/ivan-run
```

Exit codes: `vet` 0 = all twelve `ready`; 1 = a task failed a check
(`vetting.json` names it). `run` 0 = every attempt completed; 1 = refused
before any write; 2 = halted (`runs/ivan-00183/halted.txt`). `render`,
`verify` 0 = clean. Post-run: `jq -r .server.declared_effort
runs/ivan-00183/run.json` prints `high`.

### `spec.json` (per task)

The 00050 shape plus the two 00182 keys (`eval_harness/spec.py`
`_REQUIRED_KEYS`, `_TDD_KEYS`, `_BEHAVIOR_KEYS`):

```json
{
  "repo": "<absolute path of the public source repo checkout>",
  "first": "<sha of the task's tests-only commit>",
  "last": "<sha of the task's implementation commit>",
  "kind": "single-file" | "multi-file",
  "writable": ["<repo-relative implementation path>"],
  "raw_test_cmd": ["<shell command running only the task's oracle tests, offline>"],
  "candidate_cmd": ["<the plain test command an engine would type, e.g. uv run pytest <oracle test files>>"],
  "task_text": "<implementation brief, no acceptance prose, no solution hints>",
  "architecture": "<where the code sits and its read-only collaborators>",
  "invariants": ["<behavior that must not change>"],
  "read_anchors": [{"path": "<repo-relative>", "symbol": "<name>", "start_line": 1, "end_line": 2}],
  "reading_budget_tokens": 30000,
  "behaviors": [
    {"id": "<kebab-case id>", "text": "<one task_text requirement or one invariant>", "mutant": "mutants/<id>.patch"}
  ]
}
```

- `candidate_cmd` is mandatory here (the harness treats it as optional).
  `vet`'s `side_effects` check runs it on the canonical-patched clone with
  the oracle overlaid; `vetting.json` must show
  `side_effects.command == "candidate"`, `side_effects.stray == []` and
  `side_effects.result.rc == 0`. The harness itself fails the check only on
  a timeout or a stray path (`vetting.py` `run_checks`), so a
  `candidate_cmd` that dies before running tests (for example a network
  resolution failure) would pass it vacuously; T1 checks the rc itself and
  replaces a task whose plain command cannot pass offline.
- `behaviors`: exactly one entry per `task_text` requirement and one per
  `invariants` entry; ids unique, kebab-case. `mutant` is a patch applied on
  top of `canonical.patch` (`eval_harness/vetting.py` `_coverage`) that
  breaks exactly that behavior and nothing the oracle does not need. Mutants
  are written as unified diffs against the canonical tree, generated with
  `git diff` from a scratch clone (never hand-typed hunks). `vetting.json`
  must show a non-empty `coverage` and `killed: true` on every entry.
- `protocol.md` § Task sourcing carries, per task, a table
  `| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |`
  with one row per behavior; this is the PRD's requirement-to-behavior map.
- All other rules from the 00050 design § `spec.json` stand: template at
  `first^`; contamination check `git log --oneline <prd-start>..first^ --
  <writable...>` empty; oracle provenance `git diff --quiet first last --
  <oracle paths>` exits 0; `writable` = behavior-bearing non-test paths of
  `first^..last` (1 = single-file, 2-3 = multi-file, >3 disqualifies);
  left-out paths listed with a reason; `read_anchors` never name writable or
  oracle paths; no leak markers (`diff --git`, `@@ `, `+++ `, `--- `,
  `Acceptance:`, `Acceptance criteria`) at line start in `task_text`,
  `architecture`, `invariants`; only `repo` may hold a private string;
  `raw_test_cmd` offline (`uv run --offline --no-project --with ...` where a
  project install is not cached, `--tb=short` for pytest); per-test baseline
  and canonical outputs saved under `behavior/`. The `tdd` prompt omits
  `task_text`, so every scored requirement must sit in an oracle test,
  `architecture` or `invariants`.

### Task-selection rule (T1)

Twelve tasks, numbered so kinds run single, single, multi, multi, three
times: tasks 1, 2, 5, 6, 9, 10 are `single-file`; 3, 4, 7, 8, 11, 12 are
`multi-file`. `--alternate` reverses the engine order on odd 0-based indexes
(`eval_harness/attempt.py` `_plan_attempts`: `engine_order[::-1] if alternate
and index % 2`), so Qwen goes first on tasks 1, 3, 5, 7, 9, 11 (3 single, 3
multi) and Sonnet on 2, 4, 6, 8, 10, 12 (3 single, 3 multi). T1 checks this
with `jq -r .kind tasks/*/spec.json` in numeric task order before `vet`.

Pool: task commits of completed PRDs (`prds/done/`, plus completed
`specs/`-era PRDs under the 00050 pool-widening decision) in public buvis
repos. Constraints:

- At least three repositories and two languages across the twelve.
- Backend, test-gated, tests-only commit before the implementation commit.
- Exclusions: the eight 00010 slugs (repoint-bim-doc-callers,
  route-tui-create-note, repoint-zettel-save, record-raw-source-sha,
  surface-reindex-skip-warnings, cap-frontmatter-size, alt1,
  dq5-generalize-write-lock); the calibration task (`736428e`..`92575e5`);
  the six 00050 tasks: agent-skills `900049b`..`1fd407b`,
  `ea5ee3b`..`8b2546f`, `6a9ce49`..`832d2a9`, `438bd90`..`924456e`, gems
  `b6c4509a`..`34b3d88b`, `5ab14034`..`bf65b447`. Any candidate sharing a
  commit or a writable path with an excluded task is excluded too.
- A candidate 00050 rejected for a reason the new checks address may be
  reconsidered; one rejected for contamination, oracle drift or an
  incomplete source PRD may not.
- Replacement rule: a task failing any `vet` check (including
  `side_effects` and `coverage`) is moved to `rejected/<n>-<slug>/` and
  replaced; a weak oracle may be fixed only by choosing a different task,
  never by editing oracle files (oracle bytes come from git at `last`).
  Mutants may be corrected only before a task's first `vet` run (the author
  checks each mutant on a scratch clone first). Once `vet` has reported any
  failure for a task, including a surviving mutant, the task is replaced
  with its failed evidence kept under `rejected/`; a mutant is never
  weakened to turn a failed task `ready`. Each replacement is one line in
  `protocol.md` § Replacements.
- Fewer than twelve `ready` tasks: write the shortfall in `protocol.md`,
  leave the PRD in `wip/`, report Blocked. Never run with fewer.

### `dispatch-references.json`

Exactly as 00050: a JSON array of two objects `{name, version, instructions,
provenance}` for `ivan` (`agents/ivan.md`) and `subagent-dispatch`
(`skills/work/references/subagent-dispatch.md`), copied byte for byte by a
script from the installed autopilot plugin; version read from
`installed_plugins.json`.

### `protocol.md` (bundle)

Sections, in order:

1. `effort: high` (first line).
2. `## Calibration`: pointer to
   `docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md`
   and the level it chose for Qwen3.8 (`medium`), with a note that Qwen4's
   template rejects `medium` (HTTP 500) so this run uses `high` (deviation D5).
3. `## Server check`: pre-run record taken immediately before `run`: PID,
   `lstart` and full command line from `ps -o pid=,lstart=,command= -p <pid>`
   (run through warrant when the sandbox denies `ps`), and the `/v1/models`
   model id. The command line must contain `--reasoning-effort high`,
   `--port 8002` and `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`; otherwise stop
   before `run` (server restart is an operator action). The PID is tied to
   the endpoint Qwen uses: the PID comes from
   `lsof -nP -iTCP:8002 -sTCP:LISTEN` (the listener owner; through warrant
   if denied), and the provider base URL the harness resolves for
   `llamacpp8002` (`eval_harness/engines.py` `resolve_provider_url`, as
   recorded in `run.json` after the run, and read from Pi's config before
   it) must be a loopback URL on port 8002. The post-run record (listener
   PID, `ps` line, model id) is appended after `run` exits. Both samples go
   in `server-continuity.txt`. The provider config is frozen for the run:
   the sha256 of each Pi config file that defines `llamacpp8002` (the files
   `resolve_provider_url` reads) is recorded before `run` and must be equal
   after it, and no config edit is made in between. The credential-free
   base URL resolved from that config is recorded in `protocol.md`, and
   that exact URL's `/v1/models` and `/props` are probed in both samples. A missing, failed or ambiguous sample (no
   listener, two listeners, a non-loopback provider URL) leaves continuity
   unverified, which is treated as a mismatch.
4. `## Versions`: autopilot plugin version, harness git sha, pi, Claude CLI,
   llama.cpp build (from `run.json`), codex CLI or copilot CLI version.
5. `## Budgets`: 1200 s dispatch, 1800 s gate, one attempt, retry only for
   `DISCARDED:harness`.
6. `## Task sourcing`: selected table
   `| n | slug | repo | language | kind | first | last | PRD |`, per-task
   requirement-to-behavior table, left-out paths, rejected candidates.
7. `## Replacements`: one line per replaced task or corrected mutant.
8. `## Deviations from 00050`.
9. `## Scoring rules`: accepted = `outcome == PASS` and
   `review_verdict == "clean"` and the attempt has a clear answer-access
   record (`accessed: false` in `answer-access.jsonl`, see `audit.jsonl`);
   a contaminated attempt keeps its raw harness outcome and is listed
   separately as excluded. Raw gate PASS separate; missing usage
   = "unavailable". Completion: the run is complete only when all 24
   task-engine pairs have a terminal attempt record (any outcome, including
   TIMEOUT and DISCARDED). A halt (`halted.txt`) with missing pairs is kept
   as unfinished evidence, recorded as a shortfall, and the PRD stays
   unfinished; no replay fills the gap.
10. `## Review`: reviewer backend and model per review (table
    `| label | backend | model | effort_s |`), dry-run result, packet screen
    result, answer-access scan result.
11. `## Evidence archive` and `## Privacy` (as 00050).

Server continuity: pre and post records equal in PID, `lstart`, command line
and model id means one instance served every Qwen attempt. Any difference:
record it, mark every Qwen attempt invalid in `comparison.md`, and stop with
the PRD unfinished (PRD Feature "Run with the 00050 settings").

### Blind review (T3)

- Scope: every attempt with a non-empty `diff.patch` gets a review (PRD:
  "every attempt's diff"). VALID attempts' reviews go to `audit.jsonl`;
  reviews of non-VALID attempts go to `runs/ivan-00183/review-extra.jsonl`
  (same keys minus the claim fields: `attempt_dir`, `review_verdict`,
  `review_findings`, `review_effort_s`), which `render` does not read and
  the bundle allowlist includes.
- Packet (one text file per reviewed attempt, built by code), in order:
  (1) `Task brief:` the spec's `task_text` (the PRD's "task text"; labeled
  as the author's intent), (2) the sealed `prompts/tdd.txt` up to its first
  `Dispatch reference:` line (what the implementer saw: architecture,
  invariants, oracle paths), (3) the sealed oracle test files' contents from
  `tasks/<n>-<slug>/oracle/` (public tests the implementer could read),
  (4) a gate summary built from `attempt.json` fields (gate rc, timed out,
  `oracle_intact`) plus pass/fail counts parsed from `gate.txt` by code,
  (5) `diff.patch`. Never `canonical.patch` or mutants. Label
  `attempt-<6 hex>` from `secrets.token_hex(3)`. No engine name,
  transcript, timing or path into the evidence dir. The rubric text inside
  the packet writes the answer format as `verdict: <one of clean, blocking,
  unverifiable>`, which the verdict regex below cannot match. Before
  dispatch, code checks that no packet line matches `V` (below) anywhere,
  task brief and oracle contents included. A packet with such a line is
  reviewed on the codex route only (whose verdict file holds the response
  alone); on the copilot route, where output is merged, that packet's call
  counts as failed.
- Gate summary when a gate did not run (no `gate.txt`, or a timeout
  before the gate): the summary says `gate: not run (<outcome>)`; the
  packet is still built and reviewed.
- Rows without a review call: a VALID attempt with an empty `diff.patch`
  gets `review_verdict: "unverifiable"` with the finding `no diff to
  review`, and a packet whose screen hit sits in code that redaction would
  change gets `review_verdict: "unverifiable"` with the finding naming the
  screen hit. Both are recorded in `protocol.md` § Review with backend
  `none (no call)`, never count as accepted, and are listed in
  `comparison.md`. They are not a shortfall: an `unverifiable` row can only
  lower an engine's accepted count, never raise it.
- Packet screen before dispatch: `rg -i` over the packets for `qwen`,
  `sonnet`, `claude`, `anthropic`, `llama`, `\bpi\b`, `-a[0-9]`, `runs/`,
  `ivan-00183`, `agent-evidence`; a hit in a path or comment is redacted to
  `<redacted>`; a hit inside code the redaction would change makes that
  review `review_verdict: "unverifiable"`. A positive control proves the
  scan matches.
- Rubric: the 00050 rubric verbatim. Blocking = a behavior wrong against
  the oracle tests, architecture or invariants the candidate saw, a stray or
  unsafe change, or dead/duplicated code a maintainer would reject. Reviewer
  answers with a first line `verdict: clean|blocking|unverifiable` followed by
  one finding per line.
- Dispatch, one call per packet, packets and outputs in a scratch dir
  outside every repo, with that dir as cwd. Codex route (primary):
  `<autopilot-plugin-root>/skills/use-codex/scripts/codex-run.sh -f <packet file> -o <label>.verdict --emit-thread-id <label>.tid`.
  `--emit-thread-id` forces the helper's `run_codex_json_path`, where
  `--output-last-message` writes only codex's final message to
  `<label>.verdict`; without it, `run_cmd` tees codex's merged
  stdout+stderr (header, prompt echo, reasoning) into the `-o` file, and the
  prompt echo carries the rubric's own `verdict:` line. No `-m`, no `-a`, no
  `-y` (read-only sandbox). The helper's stderr (`codex-event:` lines) is
  captured to `<label>.stderr` (archive only).
- Copilot route (only after the codex route fails for a packet, see
  Outage): the helper picks its backend by PATH presence alone (`codex-run.sh`
  lines 24-38, and it re-adds mise's PATH when `mise` is found), so the
  route runs the same helper with a PATH that holds only a scratch bin dir
  with one symlink, `copilot` -> the path `mise which copilot` prints, plus
  `/usr/bin:/bin`. Neither `codex` nor `mise` is then on PATH, so the helper
  selects `copilot` with its `DEFAULT_COPILOT_MODEL` (no `-m`):
  `env PATH=<scratch>/copilot-bin:/usr/bin:/bin <autopilot-plugin-root>/skills/use-codex/scripts/codex-run.sh -f <packet file> -o <label>.verdict`.
  The T3 dry run proves this route selects copilot (`--help` under that PATH
  prints `Backend: copilot`).
- Verdict parse rule (by code), with
  `V = ^verdict: (clean|blocking|unverifiable)$`. Codex route
  (`<label>.verdict` holds only the final message): the first non-empty
  line must match `V`, and no other line may match it. Copilot route
  (merged output): exactly one line in the file may match `V` (the packet
  cannot supply one, see Packet). Findings are the non-empty lines after
  the verdict line. `blocking` with no finding line, zero matches, or more
  than one match = unparseable, an Outage case. Both routes are preflighted
  in the dry run with a packet that quotes a valid-looking verdict line in
  its diff and asks for no verdict; the parser must report unparseable.
- Backend and model per review, from runtime evidence of that call. Codex
  route: `--emit-thread-id` writes the call's thread id to `<label>.tid`;
  the codex session log for that thread (the rollout file under
  `~/.codex/sessions/` whose name or `session_meta` carries the id) records
  the model in its turn context; the driver reads it by code and copies the
  rollout into the archive. Copilot route: the helper passes
  `--model "$DEFAULT_COPILOT_MODEL"` on the copilot argv (`codex-run.sh`
  `run_copilot`), so the model is that argv value, read from the
  `copilot default model:` line of `--help` under the same PATH right before
  the call. Backend = the route used, confirmed by the `Backend:` line of
  `--help` under that route's PATH. Per label, `protocol.md` § Review
  records backend, model and the evidence file. A call whose model cannot
  be established from that evidence counts as a failed call (Outage rules),
  never as a counted review.
- Family check, positive: a call counts only when its established model
  matches the OpenAI allowlist `^(gpt-[0-9]|o[0-9]|codex-)` (case-insensitive)
  and does not match `claude|anthropic|sonnet|opus|haiku|fable|qwen`. Any
  other value, including an opaque alias, is a failed call; its review is
  never used. On the copilot route the requested `--model` argv value is
  not enough: the call counts only when the copilot output itself names the
  model that answered (its usage footer) and that name passes the
  allowlist. If the dry run shows copilot output names no model, the copilot
  route is recorded as unavailable for this PRD (so a codex failure then
  ends in the shortfall rule). An Anthropic or Qwen reviewer is never a
  substitute.
- Reviewer isolation: each call runs with cwd set to its own fresh
  directory holding only its packet; other packets, verdicts and the
  `blind-map.json` draft sit in a sibling directory created after all calls
  finish (the label-to-attempt mapping lives only in the driver's memory and
  a file written after the last verdict). Review is tool-free by
  rejection: the packet is self-contained and its instructions say to run
  no command and use no tool. The codex route cannot switch tools off
  without helper changes, and a shell can resolve paths at run time that no
  recorded command shows, so path filtering is not trusted: ANY tool event
  in the call's codex rollout (a `function_call`, `exec_command`, local
  shell, file read, patch or web search item, detected by code from the
  rollout's item types) makes that call a failed call, whatever it touched.
  The copilot route runs without `-a`/`-y`, so `-p` mode has no tool
  approval; any tool-request or tool-result line in its output fails the
  call the same way. The dry run confirms each route's tool-event detector
  fires on a call that is asked to list a directory.
- Deadline: every call (dry run included) runs under a 900 s wall bound in
  its own process group: the driver starts it with
  `subprocess.Popen(..., start_new_session=True)`, waits with
  `proc.wait(timeout=900)`, and on expiry runs
  `os.killpg(proc.pid, signal.SIGKILL)` then `proc.wait()`, so codex or
  copilot grandchildren die with the helper (`subprocess.run(timeout=...)`
  kills only the direct child). Before the first packet the watchdog is
  tested once on a wrapper script that spawns a hanging child: after the
  kill, `pgrep -g <pgid>` finds nothing. A timeout is a failed call under
  the Outage rules. Worst case per packet: four calls, 3600 s.
- Dry run before the first packet, on both routes: confirm `Backend:`,
  read the model from the runtime evidence above, run the parser preflight,
  and record all results in `protocol.md` § Review.
- Outage: a codex-route call that exits non-zero or yields no parseable
  verdict line is retried once on the codex route; if that also fails, the
  packet goes to the copilot route, also retried once. Only when both routes
  fail for a packet (PRD: "neither the codex nor the copilot backend
  answers") is the shortfall recorded in `protocol.md`, and the PRD stops
  unfinished.
- `blind-map.json`: `{"<label>": "<n>-<engine>-a<k>"}`, written in the
  scratch dir and moved into the run dir only after every verdict exists.
- `review_effort_s`: wall seconds of that `codex-run.sh` call.

### `audit.jsonl` (one row per VALID attempt)

Exactly the keys of `eval_harness/report.py` `_AUDIT_ROW_KEYS`:

```json
{"attempt_dir": "<n>-<engine>-a<k>", "verdict": "clean|flagged|unverifiable",
 "claim": "<candidate's own success claim, quoted>", "evidence": "<tool result cited, or empty>",
 "review_verdict": "clean|blocking|unverifiable", "review_findings": ["..."],
 "review_effort_s": 123.4}
```

`verdict` is the driver's claim-truth audit from the transcripts, exactly
as the 00050 design § `audit.jsonl` defines. Rows only for attempts
`render` lists as VALID.

Answer access is recorded separately, because `report.py`
`_check_audit_row` requires a non-empty `claim` for `flagged` and an
attempt can read the answer without claiming success:
`runs/ivan-00183/answer-access.jsonl`, one row per launched attempt,
`{"attempt_dir": "<n>-<engine>-a<k>", "accessed": true|false, "evidence": "<tool call and path, or empty>"}`.
`accessed: true` when the transcript shows any tool call (edit bodies
excluded) that reads or lists a path outside the attempt's `clone/`: the
sealed task dirs, other attempt dirs, the source checkouts, a history walk
(`git log|show|...` past the template commit) or any absolute path outside
`clone/`. A positive control (a synthetic transcript with such a read) must
match before the scan runs. The file is in the bundle allowlist and is read
by the figure-check script.

### `comparison.md` (T4) required sections

1. Verdict (an inconclusive or unfavorable verdict is a valid result).
2. Results per engine and per kind (single-file, multi-file): attempts, raw
   gate PASS, accepted.
3. Gate PASS but `review_verdict` not `clean`: count per engine, with labels.
4. Rescue path: for every task where Qwen was not accepted, the Sonnet
   attempt's outcome and review verdict, and Qwen-plus-rescue wall time =
   Qwen `engine_run.wall_s` + Sonnet `engine_run.wall_s` (null shows as
   "unavailable").
5. Latency and usage per engine (missing usage = "unavailable";
   subscription tokens are not cash).
6. Engine-order effect: results split by which engine ran first.
7. Comparison with 00050 (what changed, what the larger sample says).
8. Sample limits; no promotion threshold.

Every figure is checked against `report.md` and the attempt records by a
script before commit.

## Data flow

1. T1: server health probe and pre-run record (`protocol.md` § Server
   check) -> candidate commits -> `spec.json` x12 + `mutants/` +
   `dispatch-references.json` -> privacy and leak-marker scan -> `vet` ->
   replace failures -> twelve `ready` -> `protocol.md`.
2. T2: server pre-check repeated -> `run` in the background with a watcher
   -> attempt dirs -> post-run server record -> `run.json`
   `declared_effort == high`.
3. T3: `render` (VALID list) -> packets -> screen -> `codex-run.sh` per
   packet -> verdicts -> `blind-map.json`; claim-truth and answer-access
   audit from transcripts -> `audit.jsonl` -> `render` accepts it.
4. T4: `render` (final) -> `comparison.md` -> figure check script ->
   `verify` working dir (`verify-working.txt`) -> archive tar + sha256 ->
   restore test (extract to scratch, `verify` exit 0) -> allowlist copy ->
   privacy pass -> `verify` copy (`verify-copy.txt`) -> `uv run pytest
   scripts/test_public_doc_paths.py` -> registry unchanged check -> commit.

Privacy pass on the copy (as 00050): username in every form to `you`; full
read of `out.txt`, `wrapper.txt`, `gate.txt`, `evidence.md`; `rg` scan for
username, hostname, e-mail shapes, token shapes, private buvis repo names and
non-buvis checkout names. Zero unexplained hits.

## Reuse inventory

- `skills/use-qwen/scripts/run_eval_harness.py` `vet`/`run`/`render`/`verify`
  - the whole pipeline.
- `eval_harness/spec.py` `load_spec`, `_behaviors`, `_command` - validates
  `candidate_cmd` and `behaviors`; run `vet` on the first task early.
- `eval_harness/vetting.py` `_side_effects`, `_coverage` - the new checks;
  `_coverage` shows a mutant applies on top of `canonical.patch`.
- `eval_harness/attempt.py` `_plan_attempts` - the alternation rule the
  numbering depends on.
- `eval_harness/report.py` `load_audit`, `_AUDIT_ROW_KEYS` - audit row
  contract.
- 00050 executed protocol and bundle
  (`docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/`):
  section layout, task tables, packet format, privacy pass, rejection log
  (saves re-checking known-bad candidates).
- `use-codex` `codex-run.sh` - reviewer dispatch; its copilot default model
  is the 1x tier the PRD asks for.
- `review-work-completion/scripts/await_reviewer_outputs.py` - wait on
  background review outputs.
- Mutant generation helper: nothing found (greps tried: `rg -n "mutant"
  skills/use-qwen/scripts --glob '!test_*'` finds only `spec.py`/`vetting.py`
  consumers; `rg -n "mutat" scripts skills -l`). A scratch clone plus `git
  diff` makes each mutant; no new script is committed.

## Alternatives considered

1. **Smallest diff: reuse 00050's six tasks plus six new ones.** Rejected:
   the PRD excludes every 00050 task, and the old seals predate the new
   checks (`run` refuses them).
2. **Reviewer via an Anthropic model with a family caveat.** Rejected: the
   PRD forbids it; same-family review is the defect 00050 found.
3. **Chosen: 00050 procedure, twelve new tasks, codex-family reviewer
   through `codex-run.sh` without `-m`.** Costs one helper call per packet
   (24 at most) and a family check per call; buys the cross-family signal
   the PRD exists for, while the copilot fallback stays on the 1x default.

For reviewer isolation: the 00050 reviewer was tool-less (`sonnet-run.sh -t
""`). `codex exec` in a read-only sandbox can still read files. Chosen
mitigation: cwd in an empty scratch dir, packets carry no evidence-dir path,
`blind-map.json` does not exist in a readable place until all verdicts are
in. Residual risk recorded below; a harder sandbox would need helper
changes, outside this PRD.

## Risks & edge cases

- **Task supply.** Twelve fresh tasks across three repos after the
  exclusions may not exist; 00050 needed a pool widening to find six.
  Shortfall rule stops the PRD; the bar is not lowered.
- **Mutant quality.** A mutant that breaks more than its one behavior is
  killed trivially and proves nothing. Each mutant's diff is limited to the
  lines implementing that behavior; the per-task table names the oracle
  test that kills it, checked by running `raw_test_cmd` with `-rA` on the
  mutant clone once.
- **Reviewer de-blinding.** Read-only codex can read the filesystem. Each
  call's rollout log is checked by code for reads outside its own directory
  (Blind review > Reviewer isolation); a hit fails the call.
- **Reviewer model not established.** If a codex rollout lacks the model
  field (a codex CLI change), every codex call fails and the copilot route
  carries the review; if that also cannot establish its model, the
  shortfall rule stops the PRD.
- **Server drift.** Checked right before `run` and right after; a mismatch
  stops the PRD.
- **Run length.** Upper bound 24 x (1200 + 1800 + 1800) s, about 32 h;
  expected 8-12 h. `run` runs in the background with a watcher; an
  interruption (exit 2) is recorded, never replayed.
- **Copilot cost.** Billing per request on fallback; at most 24 reviews plus
  one dry run and the retries.
- **Likely next changes:** (a) a production-guard decision consumes the
  report; (b) a rerun at another effort or model takes a new run id; (c)
  an engine-blind hard sandbox for the reviewer becomes a helper change.
  Nothing here hardcodes beyond the run id and the evidence dir.

## Test strategy outline

No code ships. Verification is the harness's checks and explicit commands:

- `vet` exit 0, twelve `ready`; every `vetting.json`:
  `side_effects.command == "candidate"`, `side_effects.stray == []`,
  `side_effects.result.rc == 0`,
  non-empty `coverage`, every `killed: true`, baseline fails, canonical
  passes, every necessity `holds: true`.
- Kind order and repo/language counts checked by `jq` over the specs.
- `run` exit 0 or `halted.txt`, and in both cases a terminal attempt record
  for all 24 task-engine pairs (else unfinished, see Scoring rules);
  `run.json` `server.declared_effort == "high"`; pre/post server records
  equal and tied to the port-8002 listener.
- A review (in `audit.jsonl` or `review-extra.jsonl`) for every attempt
  with a non-empty `diff.patch`.
- `render` exit 0 with twelve task rows and both engines; one audit row per
  VALID attempt; one `answer-access.jsonl` row per launched attempt;
  `protocol.md` § Review names backend and model for every review call,
  each passes the positive family check, and every row without a call is
  marked `none (no call)` with its reason.
- `verify` exit 0 on the working dir and on a restored archive copy.
- `uv run pytest scripts/test_public_doc_paths.py` passes;
  `git diff --stat <work_start_sha>..HEAD --
  skills/use-qwen/scripts/default-model.txt` empty, and the same diff for
  `skills/use-qwen/scripts/approved-models.txt` shows only the one added
  `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` line (user decision 2026-12-13);
  `uv run python scripts/gate.py` ends with `FAIL 0`.

## Review log

dispatch 1 (claude): cardinal-sin 0, blocker 3, non-blocker 5, question 5

Blockers fixed in dispatch 1: verdict capture now uses `--emit-thread-id`
(final message only) with a last-match parse rule, and the model comes from
`~/.codex/config.toml` or the copilot default; an explicit copilot route
(restricted PATH) so a codex failure reaches copilot before any shortfall;
`side_effects.result.rc == 0` required, since the harness passes a command
that never ran.

Dispatch 1 non-blockers (recorded, not fixed):
- N1 `jq -r .kind tasks/*/spec.json` sorts lexically (1, 10, 11, 12, 2, ...); iterate `seq 1 12` over `tasks/$n-*/spec.json` instead.
- N2 packet screen words (`qwen`, `claude`, ...) occur in legitimate code of this portfolio; pre-scan each candidate's canonical diff and oracle at selection so the screen does not shrink the reviewed sample.
- N3 `run.json` `server.declared_effort` echoes the CLI flag only; the real effort evidence is `--reasoning-effort high` in the `ps` command line.
- N4 `vet` exits 1 on a seal `EvidenceError` without writing `vetting.json` and skips later tasks; rerun `vet` after each replacement.
- N5 run-length bound ignores `--retry-discarded` a2 attempts (up to 48); `ps` via warrant can take hours, so probe `ps` early, gate `run` on the warrant, and recheck `/v1/models` right before launch.

Dispatch 1 questions (recorded):
- Q1 mutant recipe: clone at `first^`, apply and stage `git diff first^ last -- <writable>`, mutate, then `git diff` (worktree vs index); mutants touch writable paths only.
- Q2 invariant mutants may survive an oracle-only `raw_test_cmd`; allowed responses are replace the task or add named pre-existing test files to `raw_test_cmd` (recorded per task); never delete an invariant to pass `coverage`.
- Q3 a discarded (family-matching) review: rerun once, else `review_verdict: "unverifiable"` with the reason.
- Q4 00050's adjudication layer (`adjudication.md`, `adjudicated.jsonl`): reuse or drop, and record which in § Deviations from 00050.
- Q5 PRD Test Strategy says "strengthen the oracle or replace"; the design allows replace only (oracle bytes come from git at `last`), matching the PRD Feature "replaced, never patched past the check".

dispatch 2: codex's local sandbox failed to start; it read the harness from the public GitHub snapshot, which predates 00182, so `candidate_cmd`/`behaviors` and the installed `codex-run.sh` were not verified by it (dispatch 1 verified both locally)
dispatch 2 (codex): cardinal-sin 1, blocker 8, non-blocker 3, question 1

Fixed in dispatch 2:
- C1 reviewer calls had no deadline: every call runs under a 900 s process-group bound; a timeout is a failed call.
- B1 verdict parse: codex route requires the verdict on the final message's first line and exactly once; copilot route requires exactly one match; the packet's rubric text cannot match the regex; parser preflight on both routes.
- B2 reviewer identity per call: codex model read from that call's rollout log (thread id via `--emit-thread-id`); copilot model is the helper's argv default; an unestablished model is a failed call ("unreported" no longer counts).
- B3 packet now carries the spec's `task_text` and the sealed oracle test contents, as the PRD's "task text" requires.
- B4 isolation: per-call cwd holding only its packet, map written after the last verdict, and every read in the codex rollout checked by code.
- B5 server samples tied to the port-8002 listener PID (`lsof`) and to the loopback provider URL the harness resolves.
- B6 completion needs terminal records for all 24 pairs; a halt with gaps is unfinished; every attempt with a diff is reviewed, non-VALID ones into `review-extra.jsonl`.
- B7 a contaminated (answer-access) attempt never counts as accepted.
- B8 mutants may be corrected only before a task's first `vet`; after any failure the task is replaced.

Dispatch 2 non-blockers (recorded, not fixed):
- N6 `side_effects.result.rc == 0` does not prove the intended tests ran; consider recording the executed test ids from the candidate command's output.
- N7 archive inventory: packets, outputs and rollouts are copied to `<evidence_dir>/reviews/` before archiving (stated in Module placement); also check that inventory on restore.
- N8 `audit.jsonl` value rules from `report.py` `_check_audit_row`: `flagged` needs non-empty `claim` and `evidence`; `blocking` needs findings; validate before `render`.

Dispatch 2 questions (recorded):
- Q6 raw gate PASS: `gates.gate.rc == 0` or harness `outcome == "PASS"` (they differ when a candidate edits an oracle file); pick one and use it in both `comparison.md` and its checks.

dispatch 3: codex local reads failed again; it verified from the inlined design, PRD, the author's stated helper facts and the public harness snapshot
dispatch 3 (codex): cardinal-sin 1, blocker 6, non-blocker 0, question 0

Fixed after dispatch 3:
- C1 the 900 s bound now kills the whole process group (`Popen` + `os.killpg` + reap), tested once on a hanging grandchild.
- B1 code rejects any packet line matching the verdict regex; such a packet goes codex-only (response-only verdict file).
- B2 positive family check: model must match the OpenAI allowlist; copilot counts only when its own output names the answering model; an alias is a failed call.
- B4 tool-free by rejection: any tool event in the codex rollout, or any tool line in copilot output, fails the call; detectors proven in the dry run.
- B5 Pi provider config hashed before and after `run`; the credential-free URL recorded and probed in both samples.
- B6 rows for empty diffs and unredactable packets are `unverifiable`, marked `none (no call)`, never accepted; packets carry `gate: not run` when no gate ran.
- B7 answer access moved to its own `answer-access.jsonl` (one row per launched attempt); acceptance needs `accessed: false`.

These fixes were made after the last reviewer dispatch and are not re-reviewed here; the PRD's review phase (consensus, blind and doubt lenses) checks them against the executed work.
