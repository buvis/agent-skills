---
prd: docs/dev/project-management/prds/wip/00230-harden-eval-evidence-v1.md
review: 1
date: 2026-12-20
head_sha: e4e2508b2c27e66c9ceda27c295592b23dfb9d34
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
dispatch_rows:
  bob: 044d6284
  carl: e7f61893
---

# Review: 00230-harden-eval-evidence-v1

Diff range: `f195093286eefb4009c44282bc3b3ecab560be83..e4e2508b2c27e66c9ceda27c295592b23dfb9d34`

codex_rung_guard: not fired

## Review Summary

Reviewed: 6 completed tasks
PRDs checked: 00230-harden-eval-evidence-v1.md
Scope: full review (cycle 1), `work_start_sha..HEAD`.
Pack: ok. Consolidation: `consolidate_findings.py` (script, not model-side).

### Agent Status

- Alice: ✅ Available (native Claude subagent `autopilot:alice`, legacy consensus engine)
- Blake: ✅ Available (native Claude subagent `autopilot:blake`, PRD-only blind lens)
- Bob: ✅ Available through the Claude fallback. `codex-run.sh` exited 3: "refusing nested dispatch (already inside a CLI agent)". The session inherits `CODEX_SESSION_ID`, so the wrapper guard fired. Per step 5 the exact Bob prompt (doubt lens D1-D5 plus de-slop plus R rubric) ran in a Claude Task subagent (`autopilot:worker-opus`, model opus). The OpenAI-family voice did not run this cycle.
- Carl: ⚠️ Unavailable: `gemini-run.sh` exited 3, "refusing nested dispatch (already inside a CLI agent)". This is a dispatch-guard refusal, not exit 4, so Carl is not latched for the batch. No backend or model was reached, so no Gemini model can be recorded. The Gemini-family voice did not run this cycle.

Mechanical test checks: 0 tautological shapes in 280 test functions. Fail-first replay: 1 touched test ran and failed against base; 11 files could not be collected at base (their tests fail there).

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/3] | ⚪ | `_load_samples` catches only `ValueError`. An unreadable `server-samples.json` (for example `PermissionError` after `is_file()` passes) escapes as a traceback. The `report.py` docstring and the design both say a bad samples file must render `unverified`, never fail the render. Add `OSError` to the except clause. | skills/use-qwen/scripts/eval_harness/report.py:598 | 4 | ALICE, BOB |
| R2 | [2/3] | ⚪ | `render` marks a run with no qwen engine `unverified` when an invalid `server-samples.json` sits in its dir. Rule 1 of `server_continuity` says such a run is `not-applicable`. Only a hand-placed file triggers this, because the harness never writes one for a non-qwen run. Applying the invalid-file override only when a qwen engine is present would keep the two paths consistent. | skills/use-qwen/scripts/eval_harness/report.py:628 | 4 | ALICE, BOB |
| R3 | [2/3] | ⚪ | `_check_run_shape` checks that `started` exists but not that it is a string. `server_continuity` compares `before["taken"] < started`, so a hand-edited `run.json` with a non-string `started` makes the `render` of a schema 2 qwen run raise `TypeError`. Add a string check beside the other shape checks, or guard the comparison with `isinstance(started, str)`. | skills/use-qwen/scripts/eval_harness/records.py:342 | 4 | ALICE, BOB |
| R4 | [2/3] | ⚪ | `candidate_refusal` matches the bypass flags (`--project`, `--directory`, `--script`, `--active` and the others) as exact tokens anywhere in the candidate command. A pytest argument that happens to equal one of them is refused, which fails closed. Wrapping the command in `sh -c "..."` is also refused, because no bare `uv` token is found, so it does not open a bypass. | skills/use-qwen/scripts/eval_harness/vetting.py:55 | 2 | BLAKE, BOB |
| R5 | [1/3] | 🟡 | `run` refuses any `vetting.json` whose `side_effects` has no `refusal` key, so a non-uv task vetted before this change must be re-vetted before it can run. The spec says to preserve non-project tasks and legacy evidence. Verification and rendering of archived runs still accept the old shapes, so only the new-run path is stricter. | skills/use-qwen/scripts/eval_harness/attempt.py:238 | 1 | BLAKE |
| R6 | [1/3] | 🟡 | The `remaining <= 0` branch at vetting.py:95-97 is new behavior with no test: the string "project setup used the whole gate bound" occurs only in vetting.py. The test named `test_vet_refuses_a_project_setup_that_uses_the_bound_without_starting_the_candidate` runs a 60 s sync against a 3 s bound, so it only covers the `uv sync` timeout branch at vetting.py:91. The branch can be reached, because `run_bounded` reaps the process tree before `remaining` is computed. | skills/use-qwen/scripts/test_run_eval_vet_side_effects_project.py:363 | 5 | BOB |
| R7 | [1/3] | 🟡 | `_finish` takes both `sampled` and `before`, but `before is not None` exactly when `sampled` is true (attempt.py:173-176). The extra parameter adds nothing: drop `sampled` and test `before is not None`. This does not change behavior. | skills/use-qwen/scripts/eval_harness/attempt.py:197 | 3 | BOB |
| R8 | [1/3] | 🟡 | The design question d2 (a cold, lazily loaded server answering the `before` probe) was never resolved. No task spec, test or runbook line covers a warm-up. 00183 ran `--lazy-mode on`, so a `before` sample with missing `n_ctx` or `model_ids` would mark every rerun `unverified`. | skills/use-qwen/references/eval-runbook.md:129 | general | BOB |
| R9 | [1/3] | ⚪ | The `admission.py` module docstring still says only `/props` is probed and does not mention `sample_server`, `resolved_provider_url` or `SAMPLES_FILE`. Update it to cover the new samples. | skills/use-qwen/scripts/eval_harness/admission.py:6 | 3 | ALICE |
| R10 | [1/3] | ⚪ | `test_run_eval_admission.py` is 786 lines, 14 under the 800-line limit. The next addition crosses it. Move the new sample tests into their own file, as the vet tests were (`test_run_eval_vet_side_effects_project.py`). | skills/use-qwen/scripts/test_run_eval_admission.py:786 | 3 | ALICE |
| R11 | [1/3] | ⚪ | `uv sync` and the candidate run through `bash -lc`. The code strips `UV_*` bypass variables from the environment it passes in, but a login-shell profile could set them again. Nothing re-checks the shell's own environment. | skills/use-qwen/scripts/eval_harness/vetting.py:92 | 2 | BLAKE |
| R12 | [1/3] | ⚪ | The diff touches files outside the PRD's structure list: `evidence.py` (verify flags a missing samples file), `report.py` (a continuity block and a `_check_schema` check), and the run and record test helpers. These support the stated "expose as unverified" behaviour and the old-record handling, so I count them as minor scope growth. | skills/use-qwen/scripts/eval_harness/report.py:331 | general | BLAKE |
| R13 | [1/3] | ⚪ | The "qualification: blocked" line is report text only. Nothing in code enforces a block on qualification beyond rendering `unverified`. The spec's "blocks qualification" is met only as a visible report status. | skills/use-qwen/scripts/eval_harness/report.py:346 | 1 | BLAKE |
| R14 | [1/3] | ⚪ | The runbook says "A failed probe leaves the fields null and names the error in `props_error` and `models_error`". That holds only when the provider is unresolved or the probe raises. When only `/props` or only `/v1/models` fails, `probe_server` fills the fields of the other endpoint and sets only its own error field (engines.py:270-290). | skills/use-qwen/references/eval-runbook.md:129 | 6 | BOB |
| R15 | [1/3] | ⚪ | The runbook lists `UV_BYPASS_FLAGS` and `UV_BYPASS_ENV` by hand, and no test checks that list. The existing pattern in test_runbook_matches_harness.py binds every flag and key to section 7, and the task's Reuse line names `vetting.UV_BYPASS_FLAGS`. Without a check, the list will drift when a flag is added. | skills/use-qwen/scripts/test_runbook_matches_harness.py:85 | 6 | BOB |
| R16 | [1/3] | ⚪ | `fetch_server_props` still sends the query string of a `?token=` baseUrl to `/props`: `server_root` does not strip the query, and `_without_credential` drops only userinfo. This is not recorded anywhere (the leak test passes). It is pre-existing, the design review log notes it as a d1 non-blocker, and task 1 freezes `fetch_server_props`. | skills/use-qwen/scripts/eval_harness/engines.py:247 | 1 | BOB |

Consolidation note: R4 merged Blake's vetting.py:55 note with Bob's vetting.py:53 KNOWN item (project-level uv config is not scanned); both are about the token scan, and the row keeps Blake's wording.

Verification-check queue: Bob's one VERIFY item (cold `--lazy-mode on` server answering the `before` probe, checked by starting llama-server and running `curl` against `/props` and `/v1/models`) was not queued: command shape (it starts a server and calls the network, so it is not a project verification command). It stays an ordinary finding, R8.

## Alice

Five low findings (R1, R2, R3, R9, R10). All R verdicts pass.

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

One medium and four low findings (R5, R4, R11, R12, R13). Blake ran the five spec-named test files (444 passed) and confirmed the sample order, credential-free URLs, old-record validation and uv-project vetting. All B verdicts pass.

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Claude fallback (codex exit 3, nested-dispatch guard). Three medium and seven low findings (R6, R7, R8, R14, R15, R1, R2, R3, R16, and the project-level uv config note merged into R4). R1 fails on the untested `remaining <= 0` branch (R6).

FIX:
- The setup-used-the-bound branch has no test — skills/use-qwen/scripts/eval_harness/vetting.py:95 — add a test that makes setup return rc 0 after the bound; rename the timeout test.
- The `sampled` parameter of `_finish` repeats `before is not None` — skills/use-qwen/scripts/eval_harness/attempt.py:197 — drop `sampled`.
- The runbook sentence about a failed probe is inaccurate — skills/use-qwen/references/eval-runbook.md:129 — say each endpoint's failure goes in its own field.
- The runbook bypass lists are not bound by a test — skills/use-qwen/scripts/test_runbook_matches_harness.py:85 — assert every `UV_BYPASS_FLAGS` and `UV_BYPASS_ENV` entry appears in section 7.
- An invalid samples file on a non-qwen run renders blocked — skills/use-qwen/scripts/eval_harness/report.py:628 — apply the invalid result only when continuity is not `not-applicable`.
- `_load_samples` does not catch OSError — skills/use-qwen/scripts/eval_harness/report.py:598 — catch `(OSError, ValueError)`.
- server_continuity can raise on a non-string `started` — skills/use-qwen/scripts/eval_harness/report.py:561 — fail `_check_run_shape` when `started` is not a string.
VERIFY:
- A cold, lazily loaded server may make the `before` sample incomplete — start llama-server with `--lazy-mode on` and `curl` `/props` and `/v1/models` before any chat request.
KNOWN:
- `fetch_server_props` sends the baseUrl query string — pre-existing, task 1 froze `fetch_server_props`, design d1 non-blocker, nothing reaches a record.
- Project-level uv config bypasses are not scanned — PRD names CLI bypasses, the operator authors the sealed template, `uv sync` is the real control.

R1: fail
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Not run: `gemini-run.sh` exit 3 (nested-dispatch guard). See Agent Status.

Verdict: 16 findings
Tests: 5820 passed, 0 failed, 12 skipped (reused from last-verification.json at 7aef0e0)
