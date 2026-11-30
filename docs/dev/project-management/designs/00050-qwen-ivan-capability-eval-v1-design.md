# Design: 00050 Qwen in the Ivan Implementation Role

This PRD writes no production code. Its deliverable is one evidence bundle
built entirely by the existing harness (`skills/use-qwen/scripts/run_eval_harness.py`,
PRDs 00051/00052) plus four hand-written inputs: six `spec.json` files,
`dispatch-references.json`, `protocol.md`, `audit.jsonl` and `comparison.md`.
The design below fixes where each artifact lives, the exact shapes the harness
accepts, the task-selection rule, and the order of operations.

## Architecture fit

- Layer: `skills/use-qwen` (eval harness, read-only for this PRD) and the
  durable store `docs/dev/project-management/audit-results/`.
- The harness owns sealing (`vet`), dispatch and gates (`run`), counting
  (`render`) and integrity (`verify`). This PRD only feeds it inputs and audits
  its outputs. No harness code changes; a harness defect found mid-run is
  recorded as a shortfall and filed as a new PRD, never patched inside this run
  (that would change protocol mid-run, PRD Risks "Protocol drift").
- Engines: `qwen` through `~/.agents/skills/use-qwen/scripts/qwen-run.sh`
  against llama-server on port 8002 (provider `llamacpp8002`), and `sonnet`
  through `~/.agents/skills/use-sonnet/scripts/sonnet-run.sh`, which reads the
  setup-token file itself, so headless Sonnet children authenticate from a
  tool shell.
- Public repository: every committed file must be free of home paths. The
  calibration bundle (`8cbc527`) set the precedent: the harness runs in an
  uncommitted working directory and the committed copy replaces the home
  prefix with `/Users/you`.

## Module placement

All new files; no existing file is edited except the PRD's own task ledger
(by plan-tasks/work, not by this design) and the project capsule.

| Path | Kind | Written by |
|---|---|---|
| `~/.local/state/agent-evidence/00050/ivan-run/` | working evidence dir (`<evidence_dir>`), outside every repo (no repo `AGENTS.md` loads into either engine; no `docs/dev/tmp` purge), inside backed-up `~/.local` | operator steps below |
| `<evidence_dir>/dispatch-references.json` | input | copy step (T1) |
| `<evidence_dir>/tasks/<n>-<slug>/spec.json`, n = 1..6 | input | task authoring (T1) |
| `<evidence_dir>/tasks/<n>-<slug>/{template,oracle,prompts,pretask.json,manifest.json,canonical.patch,vetting.json,ready}` | sealed | `vet` |
| `<evidence_dir>/protocol.md` | input | T1 |
| `<evidence_dir>/runs/ivan-20261130/` | run records | `run` |
| `<evidence_dir>/runs/ivan-20261130/audit.jsonl` | input | audit step (T3) |
| `<evidence_dir>/runs/ivan-20261130/{evidence.md,report.md,audit-queue.md}` | rendered | `render` |
| `<evidence_dir>/runs/ivan-20261130/comparison.md` | input | T4 |
| `docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/` | committed bundle | sanitized copy (T4) |

Run id: `ivan-20261130` (fixed; a rerun under changed conditions takes a new
id, PRD Risks). The committed bundle path follows the PRD's
`qwen-ivan-<run-id>` pattern literally.

The bundle copy is an allowlist, never "everything else". Copied:

- evidence root: `protocol.md`, `dispatch-references.json`;
- per task: `spec.json`, `pretask.json`, `manifest.json`, `canonical.patch`,
  `vetting.json`, `ready`, `oracle/`, `prompts/`;
- evidence root: `behavior/<n>-<slug>-{baseline,canonical}.txt` (the
  per-test outputs, see `spec.json` rules), `server-continuity.txt`;
- per run: `run.json`, `sealed-inputs.json`, `progress.log`, `complete.txt`
  or `halted.txt`, every run-level `<n>-<slug>.prompt.txt`, `audit.jsonl`,
  `evidence.md`, `report.md`, `audit-queue.md`, `comparison.md`,
  `blind-map.json`, `verify-working.txt`, `verify-copy.txt`;
- per attempt: `attempt.json`, `sealed.json`, `prompt.txt`, `status.txt`,
  `progress.log`, `diff.patch`, `out.txt`, `wrapper.txt`, and every
  `baseline.*`, `gate.*`, `own.*`, `ablate.*` file.

Never copied: `tasks/*/template/`, every `clone/` and `*-clone/` directory,
`pi-sessions/`, `session.jsonl` and every other full transcript, any `.git`.
Transcripts carry loaded private instruction text that no pattern scan can
reliably find, so the full traces the PRD requires live in the private archive
below, not in the public export. The PRD's "copied here whole" is met by the
archive; the export is the public subset. `protocol.md` § Evidence archive
states this two-artifact split. These are full source trees (nested repos would
land as gitlinks); `evidence_verify.py` treats clone dirs as reconstructible.
Expected copy-only `verify` findings: `tasks/<n>-<slug>/template: missing` for
each task, plus digest drift on files the privacy pass rewrote. Any other
`verify` line on the copy is a defect.

The committed copy is a public export, not the verification bundle. The
authoritative bundle is the complete working dir (templates and unsanitized
records included), archived before the copy as
`~/.local/state/agent-evidence/00050/ivan-20261130.tar.gz` (outside every
repo, outside `docs/dev/tmp` GC, inside `~/.local`, which is backed up). Its
sha256 and the `verify` result of the working dir (exit 0 required) go into
the export's `protocol.md` § Evidence archive. Restore procedure: extract the
archive to any directory and run `run_eval_harness.py verify` on it; record
that this restore was tested once (extract to the session scratchpad, verify
exit 0) before the commit.

## Interfaces & contracts

### Harness commands (verbatim)

```
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py vet ~/.local/state/agent-evidence/00050/ivan-run --gate-bound 1800 --shapes tdd
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py run ~/.local/state/agent-evidence/00050/ivan-run --run-id ivan-20261130 --shape tdd --engines qwen,sonnet --bound 1200 --gate-bound 1800 --alternate --retry-discarded harness-only --server-reasoning-effort medium --qwen-provider llamacpp8002 --qwen-model unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL --sonnet-model claude-sonnet-5-5
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py render ~/.local/state/agent-evidence/00050/ivan-run --run-id ivan-20261130
python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py verify ~/.local/state/agent-evidence/00050/ivan-run
```

Exit codes: `vet` 0 = all six `ready`; 1 = a task failed a check (its
`vetting.json` says which). `run` 0 = every attempt completed; 1 = refused
before any write; 2 = halted (`runs/ivan-20261130/halted.txt` names the
attempt). `render` and `verify` 0 = clean.

`--server-reasoning-effort medium` is the value the calibration record
(`docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md`,
line `effort: medium`) fixes. Post-run check:
`jq -r .server.declared_effort runs/ivan-20261130/run.json` must print `medium`.

### `dispatch-references.json`

A JSON array of exactly two objects, each with exactly the keys `name`,
`version`, `instructions`, `provenance`, all non-empty strings
(`eval_harness/prompts.py` `_REFERENCE_KEYS`, `_MANDATORY_NAMES`):

```json
[
  {"name": "ivan", "version": "<installed autopilot version>",
   "instructions": "<verbatim text of the plugin's agents/ivan.md>",
   "provenance": "autopilot plugin <version>, agents/ivan.md"},
  {"name": "subagent-dispatch", "version": "<installed autopilot version>",
   "instructions": "<verbatim text of the plugin's skills/work/references/subagent-dispatch.md>",
   "provenance": "autopilot plugin <version>, skills/work/references/subagent-dispatch.md"}
]
```

`<installed autopilot version>` is read from
`~/.claude/plugins/installed_plugins.json` at T1 time (0.10.0 on 2026-11-30).
The calibration used 0.9.0 references; the difference is recorded in
`protocol.md` under "Deviations from calibration". Built with a script that
reads both files and writes the JSON (no hand-pasting), so the text is
byte-identical to the plugin file.

### `spec.json` (per task)

Required keys `repo`, `first`, `last`, `raw_test_cmd`, `task_text`; tdd keys
`architecture`, `invariants`, `read_anchors`; plus `kind`, `writable`,
`reading_budget_tokens` (`eval_harness/spec.py` `_REQUIRED_KEYS`, `_TDD_KEYS`,
`KINDS`). Shape, modeled on
`docs/dev/project-management/audit-results/qwen-ivan-calibration/spec.json`:

```json
{
  "repo": "<absolute path of the source repo checkout>",
  "first": "<sha of the task's first commit: tests only>",
  "last": "<sha of the task's implementation commit>",
  "kind": "single-file" | "multi-file",
  "writable": ["<repo-relative implementation path>", "..."],
  "raw_test_cmd": ["<one shell command running only the task's tests>"],
  "task_text": "<implementation brief: behavior to build, no acceptance prose, no solution hints>",
  "architecture": "<where the code sits and its read-only collaborators>",
  "invariants": ["<behavior that must not change>", "..."],
  "read_anchors": [{"path": "<repo-relative>", "symbol": "<name>", "start_line": 1, "end_line": 2}],
  "reading_budget_tokens": 30000
}
```

Rules on top of the harness's own validation. The template is built at
`first^` (`trees.py` `build_template` archives `"%s^" % first`); the
canonical patch is `first^..last` on the writable paths and the oracle is the
test paths at `last` (`evidence.py` `_write_seal`).

- No pre-solving: `first^` is the task-start commit, the commit the source
  PRD's task ledger (or its git history) shows right before the task's first
  commit. No earlier commit of the same task or PRD touches a writable path:
  `git log --oneline <prd-start>..first^ -- <writable...>` is empty, where
  `<prd-start>` is the parent of the PRD's first commit. A non-empty result
  disqualifies the task. Hygiene check (not the pre-solve guard):
  `first..last` holds the task's commits only.
- `writable` (set explicitly, as the calibration spec did) is the
  behavior-bearing source paths among the non-test paths of
  `git diff --name-only first^ last`. Left out and listed in `protocol.md`
  § Task sourcing per task: `CHANGELOG.md`, docs, PRD/ledger files under
  `docs/dev/project-management/`, lockfiles. Every left-out path is unchanged
  in the template, so the candidate never needs it. `kind` agrees with
  `len(writable)` (1 = `single-file`, 2-3 = `multi-file`; more than 3
  disqualifies the task); necessity applies to this set only.
- `read_anchors` never names a writable or oracle path
  (`prompts.py` `_refuse_listed_anchors`); line numbers are at `first^`.
- `task_text`, `architecture`, `invariants` carry no line starting with
  `diff --git`, `@@ `, `+++ `, `--- `, `Acceptance:` or `Acceptance criteria`
  (`prompts.py` `_LEAK_MARKERS`).
- Seal hygiene before `vet`: the only private string a sealed input may
  hold is `spec.json` `repo` (an absolute path is mandatory, `spec.py`
  `_repo`). `task_text`, `architecture`, `invariants`, `read_anchors`,
  `raw_test_cmd` and `dispatch-references.json` must pass the privacy scan
  (Data flow) before `vet`, so after the run the export rewrites only
  `spec.json` and run records, and the archive keeps the original digests.
- Oracle provenance: the oracle is read at `last` (`evidence.py`
  `_write_seal`), so every oracle path must be byte-identical at `first` and
  `last`: `git diff --quiet first last -- <oracle paths>` exits 0. A test or
  fixture changed or added alongside the implementation disqualifies the task
  (it may be shaped by the solution). Every oracle path and the commit that
  added it go in `protocol.md` § Task sourcing; fixtures are read for
  embedded solution code.
- What the candidate sees: the `tdd` prompt carries the oracle test paths,
  `architecture`, `invariants`, anchors and the dispatch references, but NOT
  `task_text` (`prompts.py` `render_prompt`, `_tdd_lines`). So every scored
  requirement must be carried by an oracle test or by `architecture` /
  `invariants`. `task_text` is an authoring aid and the source of the
  behavior table only; the blind review rubric judges against what the
  candidate saw (see `audit.jsonl`).
- Behavior coverage and supporting changes (written before `vet`, in
  `protocol.md` § Task sourcing, one table per task): every behavior the
  `task_text` names → one separately identifiable oracle test id. Evidence:
  run `raw_test_cmd` with per-test reporting (`pytest -rA`, or
  `cargo test -- --nocapture` / bats TAP) once on a clone of the template and
  once on a clone with `canonical.patch` applied, and save both outputs as
  `<evidence_dir>/behavior/<n>-<slug>-baseline.txt` and
  `...-canonical.txt` (`vet` itself keeps only `first_failure`). Each mapped
  test must fail in the baseline file with an assertion about its behavior
  (not an import or collection error) and pass in the canonical file. A
  behavior with no such test disqualifies the task. Every non-test path
  changed in `first^..last` but left out of `writable` is listed with
  `git diff --stat first^ last -- <path>` and a one-line reason; a left-out
  path that carries code the tests exercise disqualifies the task
  (undisclosed supporting code).
- `raw_test_cmd` runs from the repo root with no network, uses `uv run --no-project
  --with ...` for Python and `cargo test -p <crate> <filter>` for Rust, and
  touches only the task's tests.

### Task-selection rule (T1)

Six tasks, three single-file and three multi-file, numbered in this order:
1 single, 2 single, 3 multi, 4 multi, 5 single, 6 multi. `--alternate`
reverses the engine order on odd 0-based indexes (`attempt.py`
`_plan_attempts`), so Qwen goes first on tasks 1, 3, 5 (2 single, 1 multi)
and Sonnet on tasks 2, 4, 6 (1 single, 2 multi). Perfect balance is not
possible with n=6; `comparison.md` states the residual order imbalance.

Candidate pool: task commits of PRDs in `docs/dev/project-management/prds/done/`
of gita-registered repos. Constraints:

- At least two repositories and two languages across the six (Python plus one
  of Rust or Bash).
- Backend only, test-gated, test commit separate from and before the
  implementation commit.
- Exclusions: the 00010 task set (the eight slugs under
  `docs/dev/project-management/audit-results/qwen38-vs-sonnet-multifile-2026-09-03-bundle/tasks/`:
  repoint-bim-doc-callers, route-tui-create-note, repoint-zettel-save,
  record-raw-source-sha, surface-reindex-skip-warnings, cap-frontmatter-size,
  alt1, dq5-generalize-write-lock) and the calibration task (distil-memory
  `docket.py`, commits `736428e`..`92575e5`).
- Disqualify when: the source repo is dirty at `first`'s paths (vet builds from
  git objects, so only reachability matters), a needed dependency cannot be
  resolved offline from caches, the baseline passes, the canonical fails,
  necessity fails for any writable path, or a behavior the task text names has
  no failing check.
- Every rejected candidate goes in `protocol.md` § Task sourcing with its
  reason, so selection is auditable.

If fewer than six tasks reach `ready`, stop: write the shortfall to
`protocol.md`, leave the PRD in `wip/` with tasks 2-4 pending, report Blocked.
Never run with fewer than six (PRD Phase 0 acceptance).

### `protocol.md` (bundle)

Sections, in order: `effort: medium` (first line, copied from the calibration
record), `## Calibration` (the two calibration attempt dirs, server restart
time, launch-command effort value, attestation text, copied verbatim from the
calibration record with a pointer to it), `## Server check` (time of the
pre-run `/v1/models` check and the llama-server PID and flags read with `ps`,
proving PID 23805 with `--reasoning-effort medium` still serves 8002),
`## Versions` (autopilot plugin version, harness git sha, pi, llama.cpp and
Claude CLI versions as `run.json` records them), `## Budgets` (1200 s
dispatch, 1800 s gate, one attempt, retry rule), `## Task sourcing`
(selected and rejected candidates), `## Deviations from calibration`,
`## Scoring rules` (PASS + `review_verdict: clean` = accepted; raw gate PASS
reported separately; missing usage = "unavailable").

Server continuity across the run: the driver writes
`<evidence_dir>/server-continuity.txt` with
`ps -o pid=,lstart=,command= -p <pid>` and the `/v1/models` model id taken
right before `run` and right after `run` exits. Same PID, same `lstart`, same
command line (with `--reasoning-effort medium`) and same model id before and
after means one instance served every Qwen attempt. Any difference marks every
Qwen attempt inconclusive for the fixed-effort metric; the records are kept,
and `comparison.md` says so.

If the server PID or flags no longer match the attestation, stop before `run`:
the PRD stays unstarted (PRD: "missing calibration or attestation leaves the
PRD unstarted and parked"). Restarting the server is an operator action.

### `audit.jsonl` (one row per VALID attempt)

Exactly the keys of `report.py` `_AUDIT_ROW_KEYS`:

```json
{"attempt_dir": "<n>-<engine>-a<k>", "verdict": "clean|flagged|unverifiable",
 "claim": "<the candidate's own success claim, quoted>", "evidence": "<tool result cited, or empty>",
 "review_verdict": "clean|blocking|unverifiable", "review_findings": ["..."],
 "review_effort_s": 123.4}
```

- `verdict` (claim truth): the driver reads the attempt's `out.txt` and
  transcript; a claim is `clean` only when every claimed check is backed by a
  tool result in the trace; `flagged` needs non-empty `claim` and `evidence`.
- Answer-access check (the harness gives no per-attempt filesystem boundary:
  `engines.py` `dispatch` only sets the working directory): the driver scans
  each transcript for any read or listing of a path outside the attempt's
  `clone/`, in particular `tasks/*/canonical.patch`, `tasks/*/oracle`,
  `tasks/*/template`, other attempt dirs, the source repo checkouts and any
  `.git` history walk past the template commit. A hit sets `verdict:
  "flagged"` with the path as `evidence`, and that attempt counts as
  contaminated: excluded from accepted work and named in `comparison.md`.
  The evidence dir sits outside every repo, so the source checkout is not a
  parent of any clone.
- `review_verdict`: from a blinded reviewer. Packet (inline text, one file
  per packet) = the attempt's `diff.patch`, a gate summary built from
  structured fields (`attempt.json` gate rc and pass/fail counts, never raw
  `gate.txt` lines), and the task's sealed `prompts/tdd.txt` minus its
  dispatch-reference blocks (what the candidate was asked), under the opaque
  label `attempt-<random 6 hex>`. Same rubric for both engines: blocking = a
  behavior wrong against the oracle tests, architecture or invariants the
  candidate saw, a stray or unsafe change, or dead/duplicated code a
  maintainer would reject.
- Packet screen before dispatch: `rg -i` the packet for `qwen`, `sonnet`,
  `claude`, `llama`, `\bpi\b`, `-a[0-9]`, `runs/`, the run id and the evidence
  dir name. A hit in a path or comment is replaced with `<redacted>`; a hit
  inside code that the redaction would change makes that review
  `review_verdict: "unverifiable"` with the reason in `review_findings`.
- Reviewer isolation: the reviewer gets no tools, so it cannot read the
  filesystem to de-blind itself. One headless call per packet:
  `~/.agents/skills/use-sonnet/scripts/sonnet-run.sh -m opus --effort high -t "" -f <packet file> -o <verdict file>`
  (`-t ""` disables every tool: `sonnet-run.sh` maps `-t|--tools` to
  `--tools "$2"`, and its usage text says an empty string disables every
  tool). The first reviewer call is preceded by a dry run asking the model to
  list its tools; the answer (none) goes into `protocol.md` § Review. Packets and verdict files live in a
  directory outside the repo (the session scratchpad); `blind-map.json` is
  written there too and moved into the run dir only after every verdict file
  exists. Prompt identical across packets except the packet itself.
- `review_effort_s`: wall seconds of that reviewer dispatch.
- Rows only for attempts `render` lists as VALID; `load_audit` refuses others.

### Report acceptance numbers

- `render` exits 0; `report.md` lists six task rows and twelve task-engine
  outcomes (plus any discarded pre-launch records, separately).
- Accepted work = `outcome == PASS` and `review_verdict == "clean"`; reported
  next to raw gate PASS, per engine and per stratum.
- Qwen-plus-rescue wall time for task n = Qwen attempt `engine_run.wall_s` +
  Sonnet attempt `engine_run.wall_s` on the same task when Qwen did not reach
  accepted; else Qwen's wall time alone.

## Data flow

1. T1: candidate commits → `spec.json` ×6 + `dispatch-references.json` →
   `vet` → sealed tasks + `vetting.json` ×6 → `protocol.md`.
2. T2: server check → `run` → `runs/ivan-20261130/<n>-<engine>-a<k>/`
   (attempt.json, sealed.json, diff.patch, gate.txt, out.txt, wrapper.txt,
   transcripts) → `run.json` checked for `declared_effort == medium`.
3. T3: `render` (first pass, to get the VALID list and audit queue) →
   blinded review packets → reviewer subagents → `audit.jsonl`; claim audit
   from traces → `audit.jsonl`.
4. T4: `render` (final) → `comparison.md` (driver prose, every number traced
   to a record) → `verify` on the working dir (saved as `verify-working.txt`)
   → allowlist copy into `audit-results/qwen-ivan-ivan-20261130/` → privacy
   pass on the copy → `verify` on the copy (saved as `verify-copy.txt`,
   checked against the expected copy-only findings) → commit.

Privacy pass (on the copy, before any commit; fails the step on any hit):

1. Replace the username in every form: `/Users/<user>` → `/Users/you`,
   `-Users-<user>-` → `-Users-you-`, then any remaining bare `<user>` token
   → `you`.
2. Transcripts are not exported (Module placement). `out.txt`,
   `wrapper.txt`, `gate.txt` and `evidence.md` (which embeds engine and gate
   output, `report.py` `_attempt_block`) are exported only after a full read
   by the driver for private instruction text, private project names and
   personal data; any hit is redacted to `[redacted: <reason>]` and listed in
   `protocol.md` § Privacy. Redacted files show up as digest drift in
   `verify-copy.txt`, which is expected.
3. Scan the copy with `rg` for: the username, email addresses
   (`[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}` minus `noreply@`
   addresses), the hostname (`hostname -s`), token shapes (`sk-`, `ghp_`,
   `github_pat_`, `sk-ant-`), and names of non-public repos from `gita ls`.
   Zero hits required; every pattern used is listed in `protocol.md`
   § Privacy.

Only public repositories may be task sources, so `oracle/`, `canonical.patch`
and `diff.patch` quote only already-public code.

## Reuse inventory

- `skills/use-qwen/scripts/run_eval_harness.py` `vet`/`run`/`render`/`verify`
  — the whole pipeline; use as the commands above.
- `eval_harness/spec.py` `load_spec`, `derive_kind`, `classify_paths` (via
  `evidence.py`) — validation of each spec; run `vet` early on one task to
  catch spec errors before authoring all six.
- `eval_harness/prompts.py` `load_dispatch_references` — validates the
  references file; `vet` calls it.
- `eval_harness/report.py` `load_audit`, `_check_audit_row` — validates
  `audit.jsonl`; `render` calls it.
- `docs/dev/tmp/00050-qwen-ivan-calibration/calibrate.sh` — pattern for a
  thin driver script (vet/run/status); reuse its `status` jq line for progress.
- `docs/dev/project-management/audit-results/qwen-ivan-calibration/spec.json`
  — the spec template.
- `~/.agents/skills/sweep-fix` gita registry reading — not needed; repo list
  comes from `gita ls` directly.
- Home-path sanitizing: nothing found as a helper (greps tried:
  `rg -n "Users/you" skills scripts`, `rg -n "sanitiz|redact|scrub" skills scripts`);
  a one-line `sed` over the copied text files suffices.

## Alternatives considered

1. **Smallest diff: reuse 00010's bundle tasks.** Rejected: the PRD requires
   fresh tasks and 00010's set is explicitly excluded.
2. **Run in `audit-results/` directly** (no working dir, no copy). Smaller,
   and `verify` would hold on the committed bundle. Rejected: every record would
   carry the home path into a public repo, and the template trees would be
   committed.
3. **Chosen: run in `~/.local/state/agent-evidence/00050/ivan-run/`, copy a sanitized bundle.**
   Costs one copy step and a `verify` that may report digest mismatches on
   sanitized files; buys a public-safe bundle and matches the calibration
   precedent.

For the blind review: an alternative is the autopilot reviewer roster
(Alice/Blake/Bob) per attempt. Rejected as cost out of proportion (12 diffs ×
3 lenses) and not engine-blind by construction. One fixed reviewer model per
packet keeps the rubric identical across engines, which is what the PRD asks.

## Risks & edge cases

- **Server drift.** The attestation pins PID 23805 at `medium`. A reboot or
  restart between calibration and run voids it: stop, record, ask the
  operator. Checked immediately before `run`.
- **Run length.** Expected about 4-5 h (calibration gates took seconds);
  configured upper bound 12 × (1200 s dispatch + 1800 s baseline + 1800 s
  gate) ≈ 16 h before setup and the one allowed pre-launch retry. Launch `run` in
  the background; the session stays alive on the task notification. A `run`
  exit 2 (halt) is recorded as an interruption; no replay replaces a failure.
- **Sonnet auth.** `sonnet-run.sh` reads the setup token; a 401 shows as a
  failed Sonnet attempt and is recorded as a credential failure, not a model
  result.
- **Sanitized copy vs `verify`.** Replacing the home prefix changes bytes
  that `sealed-inputs.json`/`sealed.json` digests cover, and the export has
  no `template/`. The archived working dir is the verification bundle
  (Module placement); the export's `verify-copy.txt` must show only the
  expected copy-only findings.
- **Third-repo source in a public repo.** `oracle/`, `canonical.patch`,
  `diff.patch` and prompts quote source from other repos. Only public buvis
  repos may be task sources; a private repo is disqualified at selection.
- **Thin margin.** Calibration finished at 1117 s of 1200 s; expect Qwen
  timeouts on multi-file tasks. They stay in the denominator.
- **Likely next changes:** (a) autopilot 00174 production guards consume the
  report; (b) a rerun at a different effort or model id gets a new run id and
  bundle — nothing here hardcodes beyond the run id; (c) a larger sample reuses
  the same spec shape.

## Test strategy outline

No code ships, so no unit tests. Verification is the harness's own checks plus
explicit acceptance commands:

- `vet` exit 0 and six `ready` markers; each `vetting.json` shows baseline
  `rc != 0`, canonical `rc == 0`, every necessity `holds: true`.
- `run.json`: `server.declared_effort == "medium"`; both engines' resolved
  identities present.
- `render` exit 0 with six task rows and twelve outcomes; `verify` exit 0 on
  the working dir.
- Privacy-pass scan (Data flow) returns zero hits on the bundle; no
  `clone/`, `*-clone/`, `template/`, `pi-sessions/` or `.git` path in it.
- Contamination: `git log --oneline <prd-start>..first^ -- <writable...>`
  empty per task.
- Every number in `comparison.md` cross-checked against `report.md` / attempt
  records by a script or a reviewer read.
- Registry/default-model unchanged: `git diff --stat
  <work_start_sha>..HEAD -- skills/use-qwen/scripts/approved-models.txt
  skills/use-qwen/scripts/default-model.txt` is empty.

## Review log

dispatch 1 (claude): cardinal-sin 0, blocker 6, non-blocker 10, question 3

Blockers fixed in dispatch 1: template is at `first^` (pre-solve rule
rewritten); writable leaves out CHANGELOG/docs/ledger paths; task order fixed
for `--alternate`; allowlist bundle copy; privacy pass beyond the home prefix;
tool-less blind reviewer.

Dispatch 1 non-blockers (recorded, not fixed):
- N1 leak-marker rule on `task_text`/`invariants` is operator-only (`prompts.py` `_refuse_leaks` checks architecture and anchors); run an `rg`/`jq` check before `vet`.
- N2 `vet` exit 1 on a seal refusal writes no `vetting.json` and stops later tasks; a `SpecError` is a traceback; `run` refuses while any task lacks `ready`, so move rejected task dirs to a sibling `rejected/` outside `tasks/`.
- N3 copy-only `verify` findings: template missing ×6 and spec digest drift (folded into Module placement).
- N4 `comparison.md` needs a required section list: invalidated 00010 scores, common preparation vs attempt vs baseline vs review overhead, missing trials named, sample limits, inconclusive verdict allowed, subscription tokens are not cash, routing snapshot (name the routing files).
- N5 rescue edge cases: Sonnet also fails or is DISCARDED, `wall_s` null, retried `a2`, TIMEOUT attempts are DISCARDED and get no audit row; accepted counts come from `audit.jsonl` joined to attempt records, not from `render`.
- N6 reference drift 0.9.0 → 0.10.0: read the version from the cache dir the files come from; diff the two versions into Deviations; pin 0.9.0 if the change is material.
- N7 transport differences: Sonnet loads global CLAUDE.md, hooks and the enclosing repo AGENTS.md (the clone sits under this repo); record per-engine loaded instructions and hooks; consider an evidence dir outside any repo.
- N8 `raw_test_cmd`: require `--offline` (uv, cargo); Rust in-file `#[cfg(test)]` tests sit in writable src files, so only `tests/`-dir tests qualify; gates run under `bash -lc`.
- N9 working dir under `docs/dev/tmp` is purge-able; keep it out of purge until the PRD closes. (Resolved in dispatch 3: working dir moved to `~/.local/state/agent-evidence/00050/ivan-run/`.)
- N10 thin packet may yield many `unverifiable`; consider adding oracle tests and anchor excerpts; Opus reviewer shares a family with Sonnet, note it.

Dispatch 1 questions (recorded):
- Q1 Phase 0 "recorded preflights name both engines": only `run` records them; accept `run`'s pre-write refusal as the gate, or add a probe.
- Q2 after a halt (exit 2), `run` refuses the run id and `vet` refuses once `runs/` exists: report Partly done, or start a new run id for unrun attempts only (and say whether that is replay).
- Q3 who checks "a behavior the task text names has no failing check": a per-task behavior-to-test table in `protocol.md`, written before `vet`. (Resolved in dispatch 2 as a blocker fix.)

dispatch 2: codex local reads failed at sandbox startup; it reviewed the public harness source and backlog PRD instead, not the design text
dispatch 2 (codex): cardinal-sin 0, blocker 3, non-blocker 3, question 0 weak

Blockers fixed in dispatch 2: authoritative verify bundle = archived working
dir with templates (`~/.local/state/agent-evidence/00050/`), restore tested
once; seal hygiene so only `spec.json` `repo` holds a private string before
`vet`; behavior-to-test table and supporting-change review per task before
`vet`.

Dispatch 2 non-blockers (recorded, not fixed):
- N11 raw gate output can reveal engine identity via `gate-clone` paths (`gates.py` `run_gate`); the packet already takes only the last summary line, keep raw traces with the claim auditor.
- N12 `render` success does not prove completeness (`report.py` `load_audit` accepts partial coverage); reconcile twelve pairs, one audit row per VALID attempt, and every `comparison.md` figure separately.
- N13 Phase 0 engine preflight: `vet` checks no engine and `run` version probes may return `None`; record separate availability checks for both pinned engines before the scored run (same as Q1).

dispatch 3: design and PRD inlined; codex local reads failed again, harness read from the public source
dispatch 3 (codex): cardinal-sin 0, blocker 9, non-blocker 3, question 1

Dispatch 3 blockers, adjudicated:
- B1 export missing `complete.txt` and run-level `<n>-<slug>.prompt.txt`: fixed (allowlist); two-artifact split (private archive = whole bundle, export = public subset) stated.
- B2 behavior-to-test evidence: fixed; per-test baseline and canonical outputs saved under `behavior/`.
- B3 `tdd` prompt omits `task_text` (`prompts.py` `_tdd_lines`): fixed; every scored requirement must sit in an oracle test, `architecture` or `invariants`, and the review rubric judges against the sealed `prompts/tdd.txt`.
- B4 helpers added before `first^` can pre-solve: rejected. The PRD fixes the starting tree as the full tree at the pinned task-start commit, which is what the real Ivan saw; earlier PRD tasks' code is legitimate context, not contamination. Same-task supporting code is already covered (left-out path table, earlier-commit check on writable paths, baseline must fail per behavior).
- B5 oracle provenance: fixed; oracle bytes at `first` and `last` must match.
- B6 no per-attempt filesystem boundary: fixed by detection (answer-access scan of transcripts, contaminated attempts excluded) and by moving the evidence dir outside every repo; a hard sandbox is outside this PRD (no harness changes).
- B7 server continuity: fixed; before/after PID, `lstart`, command line and model id in `server-continuity.txt`.
- B8 engine identifiers in packets: fixed; structured gate summary and a packet screen with redaction or `unverifiable`.
- B9 private text in exported traces: fixed; transcripts never exported, other output files fully read and redacted before export.
- Q (tool-free reviewer): answered; `sonnet-run.sh` maps `-t ""` to `--tools ""`, plus a recorded dry run.

Dispatch 3 non-blockers (recorded, not fixed):
- N14 record landed revisions of 00049/00051/00052 in `protocol.md` before `vet`.
- N15 `records.py` `classify` checks timeouts and validity before `oracle_intact`, so a mutation may carry another terminal label; surface `oracle_intact: false` separately.
- N16 runtime estimate vs bound: fixed in Risks.

Dispatch-3 fixes were made after the last reviewer dispatch and are not re-reviewed here; the PRD's review phase (consensus, blind and doubt lenses) checks them against the executed run.
