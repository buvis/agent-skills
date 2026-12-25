# Assumptions: PRD 00230 (harden eval evidence)

## 1: Probe /props and /v1/models into a credential-free server sample

- Tess: a `/v1/models` body that is a JSON array gets the `_get_json` "answered a JSON list, not an object" text, not the no-id-list text, because the object check runs first.
- Tess: when one endpoint fails, the other endpoint's fields are still filled.
- Tess: a `/props` value of the wrong type, including a missing `default_generation_settings.n_ctx`, gives `None` and does not raise.
- Tess: `public_url("")` returns `""`.
- Tess (strengthen): a socket that listens but never accepts counts as a server that never answers; "a few seconds" means under 5 s.
- Orchestrator: `/v1/models` is all-or-nothing: any entry that is not an object with a non-empty string `id` gives the no-id-list error and `model_ids` None.
- Orchestrator: an empty `data` list gives `model_ids == []` and no error; duplicate ids are kept, sorted.
- Ivan: an HTTP, network or not-an-object error on `/v1/models` stays in `models_error`; the no-id-list text is used only for a JSON object without a valid id list.

## 2: Record contract: run.json schema 2, server sample kinds, side_effects v2, server_continuity

- Tess: problem values are plain `str()` text, for example `model_ids changed: ['x'] -> ['x', 'y']`; problem order is not part of the contract.
- Tess: a field error inside a sample names `before` or `after` in its path.
- Tess: `run_record()` stays the eight-key schema 1 builder; only `sample("run")` and the domain tests build the nine-key form.
- Ivan: `<which> does not serve <model>` is added only when that sample's `model_ids` is non-empty; an empty or null list is reported only as missing.
- Ivan: with no `config.qwen_model`, a non-empty id list gives "does not serve None" (still unverified).
- Ivan: the before-vs-started check is skipped when the run has no `started` key.
- Orchestrator: a qwen engine anywhere in `run["engines"]` makes a qwen run; a five-key side_effects block checks every field even with a refusal.
- Orchestrator: the test helper `continuity()` was corrected so `("not-applicable", [])` is legal (Devon found the contradiction).

## 3: Record provider_url and before/after server samples around dispatch

- Tess: a sample write is made to fail with `RecordError` by a probe spy that drops `n_ctx`, so `sample_server` passes the probe dict through unrepaired.
- Tess: when the probe raises, only `props_error`, `models_error` and validity are pinned; the other fields are not.
- Tess (strengthen): a stubbed `NOT_LAUNCHED` dispatch classes a qwen attempt `DISCARDED:harness`.
- Ivan: `probe_server` gets the raw resolved URL (credentials kept for the real server); only its output and the spies apply `public_url`.
- Ivan: after a failed `before` write, the `after` write still runs with the same invalid `before` and fails validation, so it is logged too (one or two log lines).
- Ivan: a failed sample write logs only the exception type, never its message, so no URL text reaches progress.log.
- Orchestrator: the `_admit` refusal of three-key side_effects moved to task 5, because vetting.py writes three keys until then.
- Orchestrator: a test that iterated `samples.values()` was changed to index by key (Devon: JSON key order is not a contract).
- Pat (LOW, not fixed): `sampled` duplicates `before is not None` in `run`/`_finish`.

## 4: Render server continuity in report.md and verify server-samples.json

- Tess: a qwen engine is `{"id": "qwen"}`; the near-miss id `qwen-local` is not qwen.
- Tess: a verified render needs `config.qwen_model` in the samples' `model_ids` and `run.started` before `before.taken`.
- Tess: verify reports an invalid samples file whatever the schema or engines ("when server-samples.json exists").
- Tess: a schema 2 non-qwen run with `provider_url: null` owes no samples file.
- Tess: sample lines pin key order and the `str()` of scalar fields; the print format of `model_ids` and null errors is not pinned.
- Ivan: sample values print with plain `%s` (`None`, list repr for `model_ids`).
- Ivan: an invalid samples file renders `unverified` with the qualification even on a non-qwen run (literal contract; no test covers it). Pat LOW: a design decision for the review.
- Ivan: schema 2 without `provider_url` fails with `missing provider_url`.
- Orchestrator: Devon broke the first test commit (no sample comparison, lax samples shape check, int-only `provider_url` check); Tess strengthened once.
- Orchestrator: Pat LOW "a non-object top level could traceback" was refuted: `validate_record("server_samples", [] | None | 5 | "x")` raises `RecordError`.
- Pat (LOW, not fixed): inline sample-line formatting in `_run_section`; invalid-file rule split between `_load_samples` and `render`.

## 5: Vet side_effects in uv projects (uv sync first, uv run candidates only)

- Tess: a bypass flag given with a value (`--directory=sub`) is named by the flag alone in the refusal.
- Tess: the setup refusal text is the literal `` `uv sync` `` even when `PROJECT_SETUP` is patched.
- Tess: a non-project clone still writes all five keys, with `setup` and `refusal` set to `None`.
- Tess: one segment with a valid `uv ... run` is enough; which refusal wins across different segments is not tested.
- Tess: a candidate timeout in a uv project leaves `refusal` unset; the check still fails on `timed_out`.
- Tess: the shared-bound test uses bound 6.0, sync 3 s, candidate 4.5 s for wider timing margins.
- Ivan: `candidate_refusal` applies each check across all segments before the next check (not segment by segment); a mixed case like `("uvx pytest", "uv run --no-project pytest")` answers with the bypass flag. No test pins this.
- Ivan: only a basename of exactly `uvx` is an isolated tool; `uvx.exe` is not.
- Orchestrator: `_uv_verb` takes the first non-dash token after `uv`, so `uv --python 3.12 run` is refused as "does not run the tests through uv run" (fails closed). No test covers an option with a separate value.
- Orchestrator: Devon broke the first test commit (only the last segment checked, stray measured before the candidate ran, env scrubbed only for the value "1"); Tess strengthened once.
- Orchestrator: style gate flagged `run_checks` at 52 lines; Ivan extracted `_side_effects_failed` (4d255aa). Pat: NO FINDINGS.

## 6: Document the rerun procedure in eval-runbook.md section 7 and add the CHANGELOG entry

- Tess: names pass only in backticks; `runs/<run-id>/` is a literal in the test (no constant exists); a span like `runs/<run-id>/server-samples.json` counts for both the location and the file name.
- Orchestrator: Devon broke the first test commit with a hidden HTML comment; Tess strengthened once (comments stripped, one paragraph must hold the file, location, `before`/`after` and every sample key).
- Ivan: the operator-check commands (`lsof`, `ps -o lstart=,command=`, `shasum -a 256`) are a macOS choice; the task named only what to record.
- Ivan: `provider_url` is described as the credential-free `baseUrl` of the qwen provider in `models.json` (checked against `admission.resolved_provider_url`).
- Ivan: the CHANGELOG bullet sits after the existing use-qwen `### Fixed` bullets.
- Pat LOW (refuted): "vet drops the bypass variables from the check environment" is true: `vetting._project_run` builds `env` without the `UV_BYPASS_ENV` names.
- Pat LOW (deferred to the review): the runbook lists `UV_BYPASS_FLAGS` and `UV_BYPASS_ENV` by hand and no test binds them; the task capped the change at one test.
