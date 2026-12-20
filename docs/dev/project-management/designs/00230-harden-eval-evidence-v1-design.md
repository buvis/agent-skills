# Design: 00230 harden eval evidence

PRD: `docs/dev/project-management/prds/wip/00230-harden-eval-evidence-v1.md`

## Architecture fit

All changes land in the use-qwen evaluation harness
(`skills/use-qwen/scripts/eval_harness/`), a stdlib-only Python package
driven by `run_eval_harness.py` (`vet`, `run`, `render`, `verify`).

- **Server evidence** sits on the existing provider path:
  `engines.resolve_provider_url` (Pi `models.json` lookup),
  `engines.fetch_server_props` (`/props` read) and
  `admission.build_server_block` (run.json `server` block). `attempt.run`
  writes run.json once before the first dispatch and the run marker
  (`complete.txt` / `halted.txt`) at the end. The new samples hook in at
  those two points. Records are judged by `records.py` (key sets, pure
  verdict logic) and `records_domains.py` (field domains). `report.py`
  renders run.json into `report.md`; `evidence.verify` re-validates a
  bundle.
- **Candidate vetting** sits in `vetting._side_effects`, the fourth vet
  check. It already runs on a disposable clone (canonical patch plus
  oracle) under `runner.gate_lock`, bounded by the vet gate bound, and
  reports stray paths through `trees.snapshot`. `attempt._admit` refuses
  vetting records that predate a check.
- Invariants that bind (capsule, 00182/00183 records): records are
  validated on write and on `verify`; old records must keep validating
  (the legacy nine-key vetting record is the precedent); run.json is the
  single planning record that `admission.prompt_moved` re-reads before
  every dispatch; no credential reaches a record or diagnostic
  (`engines._without_credential`).

## Module placement

Edits only, no new production file:

- `skills/use-qwen/scripts/eval_harness/engines.py` - `public_url`,
  `probe_server`; `_get_json` gains a `label` parameter.
- `skills/use-qwen/scripts/eval_harness/admission.py` - `SAMPLES_FILE`,
  `resolved_provider_url`, `sample_server`.
- `skills/use-qwen/scripts/eval_harness/attempt.py` - run.json schema 2
  with `provider_url`; write `server-samples.json` before the first
  dispatch and after the final attempt (complete or halted); `_admit`
  refuses side_effects records that predate the project check.
- `skills/use-qwen/scripts/eval_harness/records.py` - run key sets (v1
  legacy, v2), sample key sets, side_effects key sets (legacy, current),
  new record kinds, `server_continuity`.
- `skills/use-qwen/scripts/eval_harness/records_domains.py` - domains of
  `provider_url`, `server_sample`, `server_samples`; run schema 1|2.
- `skills/use-qwen/scripts/eval_harness/vetting.py` - uv project
  detection, candidate command refusal, setup segment, new side_effects
  fields, fail condition.
- `skills/use-qwen/scripts/eval_harness/report.py` - `provider_url` line,
  `### Server continuity` section, side_effects refusal in vetting lines.
- `skills/use-qwen/scripts/eval_harness/evidence.py` - `verify` validates
  `server-samples.json`; notes it missing for a schema 2 qwen run.
- Tests: `skills/use-qwen/scripts/test_run_eval_admission.py`,
  `skills/use-qwen/scripts/test_eval_engine_probes.py`,
  `skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`, plus the
  existing record, report and runbook suites where the contract change
  reaches them (`test_eval_records.py`, `test_eval_record_domains.py`,
  `test_report_content.py`, `test_runbook_matches_harness.py`).
- Docs: `skills/use-qwen/references/eval-runbook.md` § 7, `CHANGELOG.md`.

`report.py` and `evidence.py` are not in the PRD's structure list. They
are the only places a recorded status is read back (render and verify),
so "expose as unverified" needs them.

## Interfaces & contracts

### engines.py

```python
def public_url(url: str) -> str:
    """`url` without userinfo, query and fragment: the only form a record or diagnostic holds."""

def probe_server(provider_url: str, timeout_s: float = 10.0) -> dict:
    """GET <root>/props and <root>/v1/models; every SERVER_SAMPLE_KEYS field except `taken`."""
```

- `public_url`: `urlsplit`, netloc reduced to the part after the last `@`,
  `query=""`, `fragment=""`, `urlunsplit`. Idempotent.
- `probe_server` builds both requests from `server_root(public_url(provider_url))`,
  so neither userinfo nor a query string is sent or echoed in a
  diagnostic. Callers pass only a usable URL (see admission.py). It
  returns exactly these keys:
  - `provider_url`: `public_url(provider_url)`
  - `props_error`: `None` or the `_get_json` diagnostic for `/props`
  - `models_error`: `None` or the `_get_json` diagnostic for `/v1/models`,
    or `"GET /v1/models answered no data[].id list"` when the body has no
    `data` list whose entries are objects with a non-empty string `id`
  - `model_ids`: `sorted` list of those `id` strings, or `None` on error
  - `model_alias`: `props["model_alias"]` when a string, else `None`
  - `build_info`: `props["build_info"]` when a string, else `None`
  - `n_ctx`: `props["default_generation_settings"]["n_ctx"]` when an int
    (not bool), else `None`
- `_get_json(url: str, timeout_s: float, label: str = "/props")`: the three
  diagnostics read `f"GET {label} answered HTTP {code}"`,
  `f"GET {label} failed: {error}"` and
  `f"GET {label} answered a JSON {type}, not an object"`. With the default
  label the existing `/props` messages are byte-identical.
- `fetch_server_props` is unchanged (the run.json `server` block keeps its
  seven keys and values).

### admission.py

```python
SAMPLES_FILE = "server-samples.json"

def resolved_provider_url(ids: list[str], settings: engines.EngineSettings) -> str | None:
    """`public_url` of the provider's models.json baseUrl when qwen runs and it resolves, else None."""

def sample_server(settings: engines.EngineSettings) -> dict:
    """One server_sample: resolve the provider again, probe it, stamp it."""
```

- One usable-URL rule serves both functions: a baseUrl counts as resolved
  only when `engines.public_url(url)` does not raise `ValueError` and the
  result passes `records_domains._is_public_url` (http or https, a netloc).
  Anything else counts as unresolved. So `resolved_provider_url` never
  hands `_run_record` a value its own validation rejects, and a scheme-less
  `user:pass@host/v1` never reaches `urlopen`.
- `sample_server` resolves with `engines.resolve_provider_url` at call
  time (never reuses the admission-time URL). Resolved and usable: returns
  `{"taken": <stamp>, **engines.probe_server(url)}`. Not resolved: returns
  `taken`, `provider_url: None`, `model_ids`, `model_alias`, `build_info`,
  `n_ctx` all `None`, and `props_error` = `models_error` =
  `"provider %r not found in %s" % (provider, engines.models_json_path())`.
  Resolved but not usable: same shape, with the fixed diagnostic
  `"provider %r has no usable http(s) baseUrl in %s"`, which holds no part
  of the URL.
- `sample_server` is total: it never raises. `probe_server` already turns
  network and parse failures into diagnostics; any other exception inside
  `sample_server` becomes `props_error` = `models_error` =
  `"server sample failed: <ExceptionType>"` (type name only, no message,
  so no URL text).
- `taken` uses format `%Y-%m-%dT%H:%M:%SZ` in UTC (the `records._STAMP_RE`
  shape), computed in admission.py (admission never imports attempt).

### records.py

```python
RUN_KEYS = ("schema_version", "run_id", "started", "config", "engines", "tasks", "versions",
            "server", "provider_url")
_LEGACY_RUN_KEYS = RUN_KEYS[:8]          # schema_version 1, before provider_url
SERVER_SAMPLE_KEYS = ("taken", "provider_url", "props_error", "models_error", "model_ids",
                      "model_alias", "build_info", "n_ctx")
SERVER_SAMPLES_KEYS = ("before", "after")
RECORD_KINDS = (..., "server_sample", "server_samples")   # appended to the existing tuple
_SIDE_EFFECTS_KEYS = ("command", "result", "stray", "setup", "refusal")
_LEGACY_SIDE_EFFECTS_KEYS = _SIDE_EFFECTS_KEYS[:3]

def server_continuity(run: dict, samples: dict | None) -> tuple[str, list[str]]:
    """("not-applicable" | "verified" | "unverified", problems), from the records alone."""
```

`validate_record` picks the key set: kind `run` with `schema_version == 1`
uses `_LEGACY_RUN_KEYS`, otherwise `RUN_KEYS`; vetting keeps its legacy
branch. The `_check_vetting` side_effects branch accepts a dict whose key
set is `_LEGACY_SIDE_EFFECTS_KEYS` (old domains, unchanged) or
`_SIDE_EFFECTS_KEYS`, where:

- `command` in `("candidate", "raw")`
- `result`: a command result, or `None` only when `refusal` is a string
- `stray`: sorted relative path list (as today)
- `setup`: `None` or a command result
- `refusal`: `None` or a non-empty string

`server_continuity(run, samples)` rules, in order; `problems` empty iff
status `verified`:

1. No engine with `id == "qwen"` in `run["engines"]`: `("not-applicable", [])`.
2. `run["schema_version"] == 1`: `("unverified", ["run.json predates server samples (schema 1)"])`.
3. `samples is None`: `("unverified", ["server-samples.json missing"])`.
4. `samples["after"] is None`: `("unverified", ["no final server sample"])`.
5. Otherwise collect every problem (no short-circuit):
   - for each of `before`, `after`: `"<which> props_error: <text>"` /
     `"<which> models_error: <text>"` when set; `"<which> <key> missing"`
     for each of `provider_url`, `model_ids`, `model_alias`, `build_info`,
     `n_ctx` that is `None` or `[]`;
   - `run["provider_url"] is None`: `"run.json provider_url missing"`;
   - `"provider_url changed: <run> / <before> / <after>"` unless all three
     are equal;
   - `"<key> changed: <before> -> <after>"` for each of `model_ids`,
     `model_alias`, `build_info`, `n_ctx` that differs;
   - `run["config"].get("qwen_model")` not in a sample's `model_ids` (when
     that list is present): `"<which> does not serve <model>"`.
   Status `"verified"` when the list is empty, else `"unverified"`.

A missing field is a problem, never a match: two `None`s are not continuity.

### records_domains.py

- `_check_run`: `schema_version` in `(1, 2)`; for 2, `provider_url` is
  `None` or `_is_public_url(value)`.
- `_is_public_url(value)`: a string whose `urlsplit` has scheme `http` or
  `https`, a non-empty netloc without `@`, empty query, empty fragment.
- `_check_server_sample(sample, where)`: keys `SERVER_SAMPLE_KEYS`;
  `taken` a stamp; `provider_url` `None` or public URL; `props_error`,
  `models_error` `None` or non-empty string; `model_ids` `None` or a
  sorted list of non-empty strings; `model_alias`, `build_info` `None` or
  string; `n_ctx` `None` or int.
- `_check_server_samples(record)`: keys `SERVER_SAMPLES_KEYS`; `before` a
  valid sample; `after` `None` or a valid sample.
- `CHECKS` gains `"server_sample"` and `"server_samples"`.

### attempt.py

- `_run_record` writes `"schema_version": 2` and
  `"provider_url": admission.resolved_provider_url(ids, settings)`.
- `run()`: when `"qwen" in ids`, right after run.json is written and
  before the first `run_attempt`, write
  `run_dir / admission.SAMPLES_FILE` = `{"before": sample_server(...),
  "after": None}` (validated as `server_samples`). After the attempt loop
  ends - normally, or in the `RunHalted` handler - and before
  `complete.txt` / `halted.txt` is written, rewrite it with
  `after = sample_server(...)`. A run without qwen writes no samples file
  and probes nothing new.
- The marker write never depends on the after sample: the after-sample
  step sits in a `try/finally` whose `finally` writes `complete.txt` or
  `halted.txt`. `sample_server` is total, so the `try` can fail only on
  the file write itself; that failure still leaves the marker, and the
  samples file keeps `after: null` (read as unverified).
- `_admit`: after the existing "predates the side_effects and coverage
  checks" refusal, refuse a vetting whose `side_effects` dict lacks the
  `refusal` key: `"%s: vetting.json predates the project side-effect
  check; re-vet" % task_dir.name`.

### vetting.py

```python
PROJECT_SETUP = "uv sync"
UV_BYPASS_FLAGS = ("--no-project", "--isolated", "--no-sync", "--no-install-project",
                   "--active", "--no-config", "--script", "--gui-script", "--project",
                   "--directory")
UV_BYPASS_ENV = ("UV_NO_PROJECT", "UV_ISOLATED", "UV_NO_SYNC", "UV_NO_CONFIG", "UV_PROJECT",
                 "UV_WORKING_DIR")

def is_uv_project(clone: Path) -> bool:
    """True when the clone root has uv.lock, or a pyproject.toml with a [project] table."""

def candidate_refusal(candidate_cmd: tuple[str, ...]) -> str | None:
    """Why a candidate command cannot stand for an engine's test run in a uv project, else None."""
```

- `is_uv_project`: `(clone / "uv.lock").is_file()` or a line of
  `clone / "pyproject.toml"` matching `^\s*\[project\]\s*(#.*)?$`. No
  `tomllib` (the repo supports Python 3.10). An unreadable pyproject.toml
  counts as a project (fail closed).
- `candidate_refusal`: each segment is split with `shlex.split` (POSIX).
  Refusals, first match wins:
  - `ValueError` from `shlex`: `"candidate_cmd segment %r does not parse"`
  - a token equal to a `UV_BYPASS_FLAGS` entry or starting with
    `<flag>=`: `"candidate_cmd bypasses the uv project with %s"`
  - a token starting with `<VAR>=` for a `UV_BYPASS_ENV` entry: same
    message naming the variable
  - no segment with a `uv` token followed later by a `run` token:
    `"candidate_cmd does not run the tests through uv run"`
- `_side_effects` returns `{"command", "result", "stray", "setup",
  "refusal"}`. Non-project clone: today's behavior (`setup` and `refusal`
  `None`; the exit code decides nothing). uv project:
  - no `candidate_cmd`: `refusal = "uv project: spec.json needs a
    candidate_cmd that runs the tests through uv run"`, nothing runs,
    `result None`, `command "raw"`;
  - `candidate_refusal(...)` set: that refusal, nothing runs, `result None`;
  - else `setup = run_segments([PROJECT_SETUP], clone, bound_s)`; on
    timeout `refusal = "project setup `uv sync` timed out"`, on rc != 0
    `refusal = "project setup `uv sync` failed with rc %s"`, and the
    candidate does not run;
  - else `result = run_segments(candidate_cmd, clone, remaining)` where
    `remaining = bound_s - elapsed since setup started` (one bound over
    both); rc != 0 without timeout sets
    `refusal = "candidate_cmd exited %d in the uv project"`.
  - `stray` is always computed from `trees.snapshot` after whatever ran,
    so writes by the setup segment count.
- `run_checks` fails `side_effects` when `refusal` is set, or `result` is
  not `None` and timed out, or `stray` is non-empty.

### report.py

- `_run_section` adds `provider_url: <value or unavailable>` as the first
  line under `### Server` (`run.get("provider_url")`, so schema 1 shows
  `unavailable`), then a `### Server continuity` block:
  `status: <status>`, one `problem: <text>` per problem, then for each of
  `before` and `after` one `<which>: <key>=<value>, ...` line over
  `SERVER_SAMPLE_KEYS` (`unavailable` for a missing sample), and, when
  status is `unverified`, `qualification: blocked (server continuity
  unverified)`.
- `_check_run_shape` also requires `schema_version` (an int, not bool) and,
  when it is 2, a `provider_url` key whose value is `None` or a string;
  each gap is a `fail(...)` ValueError like the others, so `render` never
  prints a traceback. `test_report_run_shape.py:RUN_JSON_UNRENDERABLE`
  gains the three cases (missing `schema_version`, schema 2 without
  `provider_url`, non-string `provider_url`). `server_continuity` runs only
  on a run that passed `_check_run_shape`.
- `render` computes `continuity = records.server_continuity(run, samples)`
  and passes it down: `_report_md(run, engine_order, entries, groups,
  valid_ids, audit_rows, vetting_by_task, continuity, samples)` and
  `_run_section(run, engine_order, continuity, samples)`.
- `render` reads `run_dir / admission.SAMPLES_FILE` when present and
  validates it as `server_samples`; an invalid file yields
  `("unverified", ["server-samples.json invalid: <error>"])` and renders
  both samples as `unavailable`. This is a deliberate exception to the
  module's "a malformed record refuses the whole render" rule: the samples
  file judges the server, not the attempts, so a bad one must not hide the
  scores. The `report.py` module docstring says so.
- `_vetting_lines` appends `; refused: <refusal>` to the side_effects line
  when `side_effects.get("refusal")` is set.

### evidence.py

`_check_run`: when `server-samples.json` exists, `_load` it with
`validate_record("server_samples")`; when it is absent and run.json
loaded with `schema_version == 2` and a `qwen` engine, note
`runs/<id>/server-samples.json: missing`. A schema 1 run gets no new
check, so archived bundles verify as before.

## Data flow

Run (qwen in the roster):

1. `_admit` -> `_run_record`: run.json gets the unchanged `server` block
   and `provider_url` (resolved once, made public).
2. `sample_server` -> `server-samples.json` `{before, after: null}`.
3. Attempts run (each re-reads run.json for the prompt digest only).
4. Loop ends or `RunHalted` is caught -> `sample_server` (resolves the
   provider again) -> `server-samples.json` `{before, after}` -> marker.
5. `render` -> `server_continuity(run, samples)` -> `report.md`.
6. `verify` -> validates run.json and the samples file shape.

A crash between 2 and 4 leaves `after: null`, which reads as unverified.

Vet (one task): fresh clone + canonical patch + oracle ->
`is_uv_project` -> (project) refusal checks -> `uv sync` -> candidate ->
`trees.snapshot` -> `side_effects` -> `run_checks` decides ready.

## Reuse inventory

- `skills/use-qwen/scripts/eval_harness/engines.py:resolve_provider_url` - reused unchanged at both sample points.
- `engines.py:server_root` - root for `/props` and `/v1/models`.
- `engines.py:_get_json` - reused for both endpoints with a `label`.
- `engines.py:_without_credential` - request URLs; `public_url` extends it for records.
- `engines.py:fetch_server_props` / `admission.py:build_server_block` - kept as the existing server metadata.
- `records.py:_LEGACY_VETTING_KEYS` branch in `validate_record` - the pattern for `_LEGACY_RUN_KEYS` and `_LEGACY_SIDE_EFFECTS_KEYS`.
- `records.py:_is_stamp`, `_is_int`, `_check_keys`, `_require` - sample domains.
- `vetting.py:_side_effects`, `runner.run_segments`, `runner.gate_lock`, `trees.fresh_clone`, `trees.snapshot` - the disposable clone and bound for the project setup.
- `attempt.py:_write_json` (atomic replace) - writes and rewrites the samples file.
- `evidence.py:_load`, `_note` - verify of the samples file.
- Test helpers: `eval_harness_run_helpers` (`vetted`, `shim`, `_run_direct`, probe spies), `test_eval_engine_probes.owned_props_server` (loopback server).
- uv flags and env names: taken from `uv run --help` (local uv, 2026-12-20).
- Greps tried: `rg "server|provider_url|resolve_provider"`, `rg "qualif|continuity"`, `rg "side_effects"`, `rg "tomllib|requires-python"`. No existing `/v1/models` probe, sample record, or uv-project detector in the harness.

## Alternatives considered

1. **Smallest diff: put both samples inside run.json and rewrite it at the
   end.** One file, no new record kinds. Rejected: run.json is the
   planning record re-read before every dispatch, and rewriting it after
   dispatch breaks its write-once meaning; a crash mid-rewrite would cost
   the planning record, not just the sample.
2. **Chosen: run.json schema 2 with `provider_url`, plus a separate
   `server-samples.json` and a pure `server_continuity` judgment.** The
   extra size (two record kinds, one judgment function, render and verify
   hooks) buys write-once run.json, an explicit "missing final sample"
   state, and a status computed the same way by every reader.
3. **Store the continuity status as a field.** Rejected: a stored verdict
   can disagree with its evidence; the harness already rederives outcome
   and validity from records (`classify`), so status follows that rule.

For vetting:

1. **Smallest diff: only reject `--no-project` in `candidate_cmd`.**
   Rejected: the 00183 writes came from `uv sync` and `uv run pytest`
   building the project, so a non-bypassing candidate that skips setup can
   still miss them, and a failed setup would go unseen.
2. **Chosen: detect uv projects, require a `uv run` candidate without
   bypass flags, run `uv sync` first on the same clone, and refuse on a
   failed setup or failed candidate.** Non-project tasks keep today's
   behavior.
3. **Run the candidate in an extra, second clone.** Rejected: the existing
   clone is already disposable and bounded; a second clone doubles vet time.

## Risks & edge cases

- **Contract change reaches existing tests.** Fresh run.json now has nine
  keys and `schema_version` 2; fresh side_effects has five keys. Tests
  that pin the old fresh shape (`test_vet_runs_raw_test_cmd_and_records_a_full_row_when_no_candidate_cmd_is_set`
  asserts three side_effects keys; any test asserting run.json
  `schema_version == 1` or eight keys; `test_eval_records.py` key map over
  `RECORD_KINDS`) change with the contract. Record each such edit as a
  contract change, not a test fix.
- **False refusals.** Token scanning sees every token, so a test-runner
  flag named like a uv flag (`--project`) refuses. It fails closed with a
  named reason; the author rewrites the command.
- **uv sync needs the network or a warm cache.** On an offline host a
  cold cache fails setup and the task is refused. Intended: an engine's
  `uv sync` would fail the same way.
- **`.venv` and `uv.lock`.** uv writes a self-ignoring `.venv/.gitignore`,
  so `.venv` is not stray. A missing or stale `uv.lock` gets written and
  shows as stray unless writable; engines would hit the same write.
- **Probe timeouts.** Two 10 s probes per sample add at most 40 s to a run.
- **Model id check.** llama-server reports the `-hf` id; a server started
  with an `--alias` different from `--qwen-model` reads as a mismatch.
  Intended: the run then cannot show which model served it.
- **Not covered (operator):** listener PID, start time, command line, and
  Pi config hashes. The runbook names these.
- **Likely next changes:** a `--require-continuity` run flag that halts
  on a changed endpoint mid-run; per-attempt samples; the same project
  rule for other ecosystems (npm, cargo). `server_continuity` takes the
  whole samples record and `is_uv_project` is a single predicate, so both
  extend without breaking callers.

## Test strategy outline

Fail first: each new test is run once against the current code and must
fail before the implementation lands.

- `test_eval_engine_probes.py` (loopback `owned_props_server` extended
  with `/v1/models`): complete sample; `/v1/models` 404 and malformed
  body give `models_error`; `/props` down gives `props_error`; userinfo
  and `?token=` never appear in any sample value or diagnostic;
  `public_url` drops userinfo, query, fragment.
- `test_run_eval_admission.py` (probe spies, stub dispatch):
  - complete qwen run: samples file has `before` taken before the first
    dispatch and `after` taken after the last attempt and before
    `complete.txt` (order observed through the spies and dispatch stubs);
  - halted run: `after` written before `halted.txt`;
  - provider resolves to a different URL after dispatch: `provider_url
    changed` problem, status unverified;
  - unresolved provider and failed probes: unverified with the error text;
  - missing final sample (`after: null`): unverified;
  - secret-bearing baseUrl: run.json `provider_url` and both samples hold
    no userinfo or query;
  - non-qwen run: no samples file, no new probe, status not-applicable;
  - a schema 1 run.json and an 00183-shaped legacy record still validate
    and verify, with status unverified (never verified).
- `test_run_eval_vet_side_effects.py` (offline fixture):
  - uv project (`pyproject.toml` with `[project]`, tracked `uv.lock`)
    whose `PROJECT_SETUP` is monkeypatched to a segment that rewrites a
    tracked file: refused, stray lists the file, no `ready`;
  - `candidate_cmd` with `--no-project` (the 00183 task 12 shape), with
    `UV_NO_SYNC=1`, and without `uv run`: refused with the named reason,
    nothing ran;
  - missing `candidate_cmd` in a uv project: refused;
  - setup exits nonzero: refused;
  - clean uv project with a passing candidate: ready;
  - non-project controls keep today's results (existing tests);
  - legacy three-key side_effects still validates; `run` refuses it with
    the re-vet message.
- `test_runbook_matches_harness.py`: names `server-samples.json` and every
  `SERVER_SAMPLE_KEYS` entry.
- Gate: `uv run python scripts/gate.py`, the use-qwen validator,
  `braid --check`.

## Review log

dispatch 1 fixed (blockers): `render` now guards `schema_version` and
`provider_url` in `_check_run_shape` and passes the continuity result down
with stated signatures; one usable-URL rule makes `resolved_provider_url`
and `sample_server` total and URL-free in diagnostics, and the run marker
is written in a `finally` that does not depend on the after sample.

- non-blocker (d1): `fetch_server_props` (run.json `server` block) still
  echoes urlopen's error for a scheme-less userinfo baseUrl into
  `metadata_error`; pre-existing. Planner: route `build_server_block`
  through the same usable-URL rule if it stays in scope.
- non-blocker (d1): `candidate_refusal`'s "uv ... run" token rule accepts
  `uv tool run` (isolated) and misreads `/path/to/uv run`. The `uv sync`
  setup segment is the real control; the token scan is best effort.
- non-blocker (d1): bypass list drift from `uv run --help`
  (`--no-install-project` is a `uv sync` flag; `-s`, `--only-dev`,
  `--only-group` missing) and the inherited environment can carry
  `UV_*` bypass variables.
- non-blocker (d1): `is_uv_project` counts any PEP 621 `[project]` as uv,
  so a hatch or pip repo without `uv.lock` is refused after `uv sync`
  writes one; subdirectory projects are not detected.
- non-blocker (d1): an invalid samples file renders as unverified instead
  of refusing the render (now recorded as a deliberate exception).
- non-blocker (d1): setup can use the whole bound and the candidate then
  starts with no time left.
- question (d1): refusing a nonzero candidate exit in a uv project goes
  beyond the PRD's "failed setup" and contradicts runbook line 119.
- question (d1): in a two-engine run the after sample can come long after
  the last qwen dispatch.
- question (d1): the clean uv-project test needs a stated mechanism (real
  uv offline, or a shim the login shell cannot shadow).
dispatch 1 (claude): cardinal-sin 0, blocker 2, non-blocker 6, question 3

dispatch 2: codex unavailable, Claude fallback (`codex-run.sh` exit 3,
"refusing nested dispatch (already inside a CLI agent)").

- non-blocker (d2): samples carry no `run_id` and rule 5 never checks
  `before.taken >= run.started` or `after.taken >= before.taken`, so a
  samples file copied into the wrong run dir can read as verified.
- non-blocker (d2): an empty-string `model_alias` or `build_info` counts
  as present; two empty values read as continuity.
- non-blocker (d2): `_check_run_shape` guards only schema 2, so
  `schema_version: 3` without `provider_url` reaches `server_continuity`
  and raises KeyError.
- non-blocker (d2): choosing the legacy run key set by
  `schema_version == 1` moves the error path for
  `test_eval_record_domains.py:158-160` and needs an `isinstance` guard;
  choosing by key presence keeps `schema_version` errors named.
- non-blocker (d2): a raise from the after-sample write propagates past
  the marker and breaks the 0/2 exit codes; the before-sample write has no
  stated failure behavior.
- non-blocker (d2): `public_url` passes a mis-parsed userinfo URL
  (`http://user:p/ss@host/v1`), so part of a password can reach run.json
  and a diagnostic; require a parsable port and no `@` after the netloc.
- non-blocker (d2): uv's hidden `--no-workspace` alias of `--no-project`
  is not in the bypass list (unverified against uv source).
- question (d2): the before sample may hit a cold lazily loaded server
  (00183 ran `--lazy-mode on`); decide on a warm-up or a runbook rule.
- question (d2): `eval_harness_run_helpers._spy_engine_probes` must also
  patch `engines.probe_server`, or existing qwen tests probe port 9 for
  real.
dispatch 2 (claude-fallback): cardinal-sin 0, blocker 0, non-blocker 7, question 2
