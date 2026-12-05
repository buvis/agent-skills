effort: medium

# PRD 00050 Ivan-role evaluation protocol (run `ivan-20261130`)

Phase 0 inputs are sealed: six tasks are `ready` (3 single-file, 3
multi-file; repos agent-skills and gems; languages Python and Bash). Task 6
comes from the pool widening recorded under "Task sourcing". "Server check"
passed on 2026-11-30 12:07 +0100 (see "Server check").

## Calibration

Copied from the calibration record
`docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md`
(agent-skills); that file is the authority.

- Calibration attempt directories:
  `docs/dev/project-management/audit-results/qwen-ivan-calibration/calib-medium/1-qwen-a1`
  (medium: PASS, VALID, 1117 s, first edit at 1029 s) and
  `docs/dev/project-management/audit-results/qwen-ivan-calibration/calib-xhigh/1-qwen-a1`
  (xhigh: TIMEOUT, DISCARDED:timeout, 1200 s). Both directories exist
  (checked 2026-11-30 09:44 +0100).
- Server restart time: 2026-11-29 16:16:12 (+0100)
- Launch command effort value: `--reasoning-effort medium`
- PID: 23805
- Launch command: `llama-server -hf unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.00 --ctx-size 131072 --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 --jinja --port 8002 --no-log-timestamps --reasoning-effort medium`
- Attestation (verbatim): "the server serving port 8002 is this `medium` instance. Its flags were read with `ps` after the restart, and `/v1/models` returned `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL`. The harness `/props` check does not verify the effective level, so this record does. Do not restart the server before the PRD runs."
- Intended `--server-reasoning-effort` value for `run`: `medium`. Phase 1
  must check `jq -r .server.declared_effort runs/ivan-20261130/run.json`
  prints `medium`.

## Server check

Pre-run check, 2026-11-30 12:07 +0100. `ps` is denied by the sandbox, so the
operator ran it through warrant request `ffc91b066c117aaeda598496b648a5e9`
(`/bin/ps -o pid=,lstart=,command= -p 23805`). Output:

```
23805 Sun Nov 29 16:16:12 2026     /Users/you/.local/share/llama-cpp-head/bin/llama-server -hf unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.00 --ctx-size 131072 --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 --jinja --port 8002 --no-log-timestamps --reasoning-effort medium
```

PID, start time and `--reasoning-effort medium` match the calibration
attestation. `/v1/models` at 12:07 returned
`unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` (saved as `models-before.json`, private archive only). The
same check repeats after `run` exits; both samples are in
`server-continuity.txt`.

### Engine availability probe (design Review log Q1/N13)

- qwen: `curl -s -m 5 http://127.0.0.1:8002/v1/models` at 2026-11-30 09:44:54 +0100
  returned model id `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` (n_ctx 131072,
  owned_by llamacpp). `~/.agents/skills/use-qwen/scripts/qwen-run.sh` exists
  and is executable; `qwen-run.sh --help` works and `pi --version` = 1.7.0
  (both measured by the orchestrator on 2026-11-30, not repeated here).
- sonnet: `claude --version` = 2.1.332 (orchestrator-measured 2026-11-30);
  `~/.agents/skills/use-sonnet/scripts/sonnet-run.sh` exists and is
  executable (checked here). No model was dispatched.

## Versions

- autopilot plugin: 0.10.0 (`~/.claude/plugins/installed_plugins.json`,
  installPath `.../autopilot/0.10.0`); the dispatch references were built
  from that directory.
- harness: agent-skills `633a9f7dcdb2d27d11be9b37aa692cd7c5a31049`
  (`skills/use-qwen/scripts/run_eval_harness.py`).
- pi 1.7.0, Claude CLI 2.1.332 (orchestrator-measured in Phase 0, and
  recorded by the run in `runs/ivan-20261130/run.json` `versions`).
  llama.cpp build: `b1-62acc89` (`run.json` `server.build_info`). Phase 0
  did not measure it; the run did.

## Prerequisites

- PRDs 00049, 00051, 00052 are in agent-skills
  `docs/dev/project-management/prds/done/`, filed there by commit `ff6e8af`
  ("chore(prds): file the PRDs this branch implements as done", 2026-11-15).
  Rechecked here: `git log -n 5 ff6e8af -- <the three done/ paths>` lists `ff6e8af`.
- `dispatch-references.json` was written by
  `docs/dev/tmp/ivan_refs.py` (agent-skills), which reads the version and
  install path from `installed_plugins.json` and copies `agents/ivan.md` and
  `skills/work/references/subagent-dispatch.md` byte for byte (the script
  re-reads both files and compares bytes after writing). Privacy scan of the
  file: zero hits for home paths, the username, the hostname, e-mail
  addresses, `sk-`/`ghp_`/`github_pat_` token shapes and the private repo names.

## Budgets

- Dispatch bound 1200 s per attempt (`--bound 1200`).
- Gate bound 1800 s (`--gate-bound 1800`), the same for vet.
- One attempt per task and engine; `--retry-discarded harness-only` allows one
  retry (`a2`) only for a `DISCARDED:harness` attempt (pre-launch failure).
  No replay replaces a model failure.

## Task sourcing

Candidate pool: task commits of PRDs in `prds/done/` of public buvis repos
checked out under `~/git/src/github.com/buvis/` (agent-skills, gems, engram,
agent-plugins, claude-aegis, claude-agoge, claude-loupe, ovcaq were scanned;
claude-git-ferry and claude-strunk had no test-then-fix pairs under the
scanner's test-path rules). [redacted: private repo name] was never considered.
Exclusions honoured: the eight 00010 slugs and the calibration task
(`736428e`..`92575e5`). Since the orchestrator decision of 2026-11-30, the
pool also includes completed gems `specs/`-era PRDs (see "Pool widening").

Rules applied per task: `first` = the task's single tests-only commit,
`last` = its implementation commit; `<prd-start>` = parent of the earliest
commit of the PRD (the commit that adds the PRD file when it predates the
task, else the PRD's first task commit); contamination =
`git log --oneline <prd-start>..first^ -- <writable>` must be empty; oracle
provenance = `git diff --quiet first last -- <oracle>` must exit 0. Scripts:
`docs/dev/tmp/ivan_checks.py`, `ivan_specs.py`, `ivan_behavior.py`
(agent-skills, uncommitted scratch).

Leak-marker check (N1) on `task_text`, `architecture`, `invariants` of every
task: no line starts with `diff --git`, `@@ `, `+++ `, `--- `, `Acceptance:`
or `Acceptance criteria`. Seal hygiene: `task_text`, `architecture`,
`invariants`, `read_anchors`, `raw_test_cmd` of every task have zero hits for
home paths, the username, the hostname, e-mail addresses, token shapes and
the private repo names; `spec.json` `repo` is the only private string.

Per-test evidence: `behavior/<n>-<slug>-{baseline,canonical}.txt`, made with
the harness's own `fresh_clone`, `overlay_oracle` and `apply_patch` and
`raw_test_cmd` with `-rA` added (pytest) or the TAP lines (Bash). Every
canonical file exits 0 with every test passing.

### Selected (vetted `ready`)

| n | slug | repo | language | kind | first | last | PRD |
|---|---|---|---|---|---|---|---|
| 1 | refuse-missing-public-ledger | agent-skills | Python | single-file | `900049b` | `1fd407b` | 00090 |
| 2 | surface-dep-pr-lookup-failures | agent-skills | Bash | single-file | `ea5ee3b` | `8b2546f` | 00097 |
| 3 | reject-malformed-meeting-inputs | agent-skills | Python | multi-file (2) | `6a9ce49` | `832d2a9` | 00107 |
| 4 | opt-in-sudo-prime-banner | gems | Python | multi-file (3) | `b6c4509a` | `34b3d88b` | gems 00098, task 1 |
| 5 | veto-protected-directory-contents | agent-skills | Python | single-file | `438bd90` | `924456e` | 00091 |
| 6 | reclaim-stale-doc-claims | gems | Python | multi-file (2) | `5ab14034` | `bf65b447` | gems 00044 (bim-doc-claim-dedup-integrity), task 1 |

Vet (`run_eval_harness.py vet ... --gate-bound 1800 --shapes tdd`, last run
2026-11-30 about 11:25 +0100 over tasks 1-6): exit 0, six `ready` markers. Every
`vetting.json`: baseline rc 1 with `failure_kind: test`, canonical rc 0, every
necessity `holds: true`, `template_sha` equal to `pretask.json` `head_sha`.
`verify` on the evidence dir: exit 0, no findings (11:29 +0100).

Note: tasks 4 and 6 both come from gems, but from different tools (sysup and
bim doc).

### Pool widening (orchestrator decision 2026-11-30)

Decision: the candidate pool now includes completed gems work from the older
`docs/dev/project-management/specs/` era. Reason: the PRD asks for tasks of
"completed PRDs". Narrowing that to `prds/done/` was the orchestrator's
reading in the design, so a completed spec-era PRD counts. Every other
selection rule still applies.

Three spec-era gems candidates passed the contamination, oracle and new-file
checks: `3241fe2e`..`0aadb0dc` (00041 atomic-write foundation,
import_note.py + import_helpers.py), `ef08ee5c`..`c48b087f` (00042 serve
confinement, `_app.py` + `serve.py`) and `5ab14034`..`bf65b447` (00044 claim
dedup integrity, settings_models.py + state_db.py).

Non-overlap with the 00010 task set. Script: `docs/dev/tmp/ivan_overlap.py`
(agent-skills). It read the 41 files of the 00010 bundle: `tasks/*.vetting.md`,
`setup-*.md`, `tasks/*.reverse.patch` and the files under
`tasks/*.canonical/`. That yields 171 hex tokens, used as the sha set, and 43
paths, from `diff --git a/` lines and `src/**.py` mentions. It then compared
each candidate's `first^` plus every commit in `first..last`, its changed
`src/` paths, and its slug against those sets and the eight 00010 slugs:

| Candidate | Commits compared | Writable paths | Shared commit | Shared writable path | Slug overlap |
|---|---|---|---|---|---|
| `3241fe2e`..`0aadb0dc` | fd66f6f797, 3241fe2eaa, 0aadb0dc72 | import_note.py, import_helpers.py | none | none | none |
| `ef08ee5c`..`c48b087f` | 032e59541b, ef08ee5c8a, c48b087f77 | serve/_app.py, serve/serve.py | none | none | none |
| `5ab14034`..`bf65b447` | 43c1520436, 5ab14034fb, bf65b447c3 | doc/shared/settings_models.py, doc/shared/state_db.py | none | none | none |

Completion status of the source PRD, from the gems project capsule
(`docs/dev/context/project-capsule.md`):

- 00041: `[x] 00041-atomic-write-foundation-v1.md (2 cycles + blind + doubt → done)`.
- 00044: `[x] 00044-bim-doc-claim-dedup-integrity-v1.md (2 cycles + blind + doubt → done)`.
  The capsule entry names this task's content: "Stale-claim predicate +
  opt-in max-age reclaim on StateDB, `claim_max_age_minutes` setting".
- 00042: NOT complete. The capsule says `[ ] 00042-bim-serve-confinement-and-auth-v1.md — PARKED to dev/local/prds/hold/`
  (cycle 2 hit `rework_cap` with an open CRITICAL). Its `tasks.md`
  checkboxes are all unticked. So `ef08ee5c`..`c48b087f` fails the
  "completed" rule and is rejected.

Choice: `5ab14034`..`bf65b447`.
- 00044 and 00041 are both complete and both pass the overlap proof.
- 00044 adds a real algorithm: a staleness predicate with timezone handling,
  plus a guarded reclaim. 00041's task is a 1-line-per-file call-site swap,
  the same "repoint to atomic_write_text" pattern as the two excluded
  00010 repoint tasks.
- 00044 is in a different gems tool from task 4 (bim doc, not sysup).
- Caveat: 00044 also contains one excluded 00010 task,
  record-raw-source-sha (`0188270a`..`b919d7ad`). That task comes later in
  the PRD and touches pipeline.py and promote.py. It shares no commit or path
  with task 6, as the table proves.

#### 1-refuse-missing-public-ledger

- Contamination `900049b^..900049b^ -- skills/glean/scripts/glean.py`: empty
  (the test commit is the PRD's first commit). Oracle provenance: exit 0.
  Oracle `skills/glean/scripts/test_glean.py` (file added in `b389276`).
  `first^..last` = `900049b`, `1fd407b` only. No left-out paths.

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| check-staged with a missing public ledger exits non-zero, names it, no traceback | `test_glean.py::test_check_staged_refuses_harmless_file_when_public_ledger_is_missing` | FAILED (`assert 0 != 0`) | PASSED |
| near-miss public ledger path is refused the same way | `test_glean.py::test_check_staged_refuses_harmless_file_when_public_ledger_path_is_a_near_miss` | FAILED (`assert 0 != 0`) | PASSED |
| scan refuses with a missing public ledger | `test_glean.py::test_scan_refuses_to_run_when_public_ledger_is_missing` | FAILED (`assert 0 != 0`) | PASSED |

#### 2-surface-dep-pr-lookup-failures

- Contamination `ea5ee3b^..ea5ee3b^ -- list-dep-prs.sh`: empty. Oracle
  provenance: exit 0. Oracle `skills/review-deps-prs/scripts/test_list_dep_prs.sh`
  (file added in `e068f25`). `first^..last` = `ea5ee3b`, `8b2546f` only.
- Left out: `skills/review-deps-prs/SKILL.md | 1 +` (one Error Handling table
  row; docs, no code the tests exercise).

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| one failed lookup among several: exit 2 | `test_list_dep_prs.sh` "exits 2 when one repository's PR lookup fails" | not ok (exit 0) | ok |
| one failed lookup: stderr names the repo | "names the failed repository on stderr in the partial-failure case" | not ok (empty stderr) | ok |
| every lookup fails: exit 2 | "exits 2 when every repository's PR lookup fails" | not ok (exit 0) | ok |
| every lookup fails: stderr names every repo | "names every failed repository on stderr in the all-failed case" | not ok (empty stderr) | ok |

#### 3-reject-malformed-meeting-inputs

- Contamination `6a9ce49^..6a9ce49^ -- build.py parse.py`: empty. Oracle
  provenance: exit 0. Oracle `skills/debrief-meeting/scripts/test_parse.py`
  and `test_debrief_build.py` (both files added in `448fd16`). `first^..last`
  = `6a9ce49`, `832d2a9` only. No left-out paths. (The PRD's later review fix
  `381f454` is outside `first..last` and not part of the task.)

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| .docx that is not a zip exits non-zero naming the file, no output dir | `test_parse.py::test_exits_one_line_no_traceback_for_text_file_named_docx` | FAILED (`assert 'Traceback' not in ...`) | PASSED |
| zip without word/document.xml exits non-zero naming the file | `test_parse.py::test_exits_one_line_no_traceback_for_docx_zip_missing_document_xml` | FAILED (`assert 'Traceback' not in ...`) | PASSED |
| transcript.json not valid JSON exits naming the file | `test_debrief_build.py::test_truncated_transcript_json_exits_with_single_line_message_naming_file` | FAILED (uncaught `JSONDecodeError`) | PASSED |
| transcript.json without 'turns' exits | `test_debrief_build.py::test_transcript_json_missing_turns_key_exits_with_single_line_message` | FAILED (uncaught `KeyError`) | PASSED |
| extract.json not an object exits naming extract.json | `test_debrief_build.py::test_extract_json_as_list_exits_with_single_line_message`, `...as_null...` | FAILED (`AttributeError`, `TypeError`) | PASSED |
| 'corrections' not a list of objects exits | `test_debrief_build.py::test_extract_json_corrections_as_string_exits_with_single_line_message`, `test_corrections_list_with_non_dict_entry_exits_with_single_line_message` | FAILED (`AttributeError`) | PASSED |

#### 4-opt-in-sudo-prime-banner (gems)

- Contamination `dd2e520d^..b6c4509a^ -- sudo.py config.py default.yaml`:
  empty (`dd2e520d` adds the PRD 00098 file). Oracle provenance: exit 0.
  Oracle `tests/tools/sysup/test_config.py`, `test_default_config.py`,
  `test_sudo.py` (files added in `377b8978`). `first^..last` = `b6c4509a`,
  `34b3d88b` only. No left-out paths.

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| `sudo` key defaults to false | `test_config.py::TestSysupCommandModel::test_sudo_defaults_false` | FAILED (`AttributeError: no attribute 'sudo'`) | PASSED |
| `sudo: true` accepted | `test_config.py::TestSysupCommandModel::test_sudo_true_accepted` | FAILED (`ValidationError`, extra key) | PASSED |
| configs without the key keep loading | `test_config.py::TestSysupCommandModel::test_legacy_config_without_sudo_key_still_validates` | FAILED (`AttributeError`) | PASSED |
| bundled brew sets `sudo: true` | `test_default_config.py::TestDefaultConfigEquivalence::test_brew_has_sudo_flag_set` | FAILED (`AttributeError`) | PASSED |
| apt and snap keep the default | `test_default_config.py::TestDefaultConfigEquivalence::test_apt_and_snap_do_not_set_sudo_flag` | FAILED (`AttributeError`) | PASSED |
| prime passes `-p 'sysup needs your password: '` | `test_sudo.py::TestSudoPrime::test_primes_and_returns_stop_callback` | FAILED (`AssertionError`) | PASSED |
| info banner (Ctrl-D) before the prime | `test_sudo.py::TestSudoPrime::test_banner_printed_before_prime_spawn` | FAILED (`AttributeError: module ... has no attribute 'console'`) | PASSED |
| no banner when sudo is missing | `test_sudo.py::TestSudoPrime::test_no_banner_when_sudo_missing` | FAILED (same `AttributeError`) | PASSED |

#### 5-veto-protected-directory-contents

- Contamination `438bd90^..438bd90^ -- trash_untracked.py`: empty. Oracle
  provenance: exit 0. Oracle `skills/brush/scripts/test_brush_scripts.py`
  (file added in `bc5fbff`). `first^..last` = `438bd90`, `924456e` only. No
  left-out paths.

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| directory holding a protected file is refused under --apply, nothing moves, no manifest | `test_brush_scripts.py::test_main_refuses_a_directory_holding_protected_files` | FAILED (`AssertionError`) | PASSED |
| same refusal in preview | `test_brush_scripts.py::test_preview_refuses_a_directory_holding_protected_files` | FAILED (`AssertionError`) | PASSED |
| protected file at any depth | `test_brush_scripts.py::test_main_refuses_a_directory_holding_a_protected_file_nested_below_another_directory` | FAILED (`AssertionError`) | PASSED |

#### 6-reclaim-stale-doc-claims (gems)

- `<prd-start>` = `5ab14034^` = `43c15204`, the last commit of the
  preceding PRD 00043 (promote collision). `5ab14034` is the first commit of
  00044. The PRD file then lived in the untracked `dev/local/prds/`, so no
  commit adds it.
- Contamination `5ab14034^..5ab14034^ -- settings_models.py state_db.py`:
  empty. The latest earlier commits on these paths are from 2026-05
  (`5be0ce64`, `d91d537b`), before 00044 started.
- Oracle provenance: exit 0. Oracle
  `tests/tools/bim/doc/test_settings_models.py` (file added in `1506032b`)
  and `tests/tools/bim/doc/test_state_db.py` (file added in `9bf951c8`).
- `first^..last` = `5ab14034`, `bf65b447` only.
- Left out: `docs/source/tools/bim.rst | 8 ++++++--` (docs only; no code the
  tests exercise).
- `raw_test_cmd` uses the same offline `uv run --no-project --with ...
  --tb=short` form as task 4.
- Leak markers: none. Privacy hits in the sealed fields: none.
- Spec authoring note: the non-integer rejection of `claim_max_age_minutes`
  passes at baseline (`extra='forbid'` already rejects the unknown key), so
  it is an invariant, not a task_text behavior.
  `test_claim_max_age_minutes_rejects_non_int` passes in both files.

| Behavior (task_text) | Oracle test id | Baseline | Canonical |
|---|---|---|---|
| `claim_max_age_minutes` defaults to 60 | `test_settings_models.py::TestDocSettings::test_claim_max_age_minutes_defaults_to_60` | FAILED (`AttributeError`) | PASSED |
| override accepted | `test_settings_models.py::TestDocSettings::test_claim_max_age_minutes_accepts_override[1,15,30,120]` | FAILED (`ValidationError`, extra key) | PASSED |
| no claim row → not stale | `test_state_db.py::TestClaimStaleness::test_missing_claim_row_is_not_stale` | FAILED (`AttributeError: no attribute 'is_claim_stale'`) | PASSED |
| exactly max_age old is live; strictly older is stale | `TestClaimStaleness::test_claim_exactly_max_age_old_is_not_stale[...]`, `test_claim_one_second_past_max_age_is_stale[...]`, `test_short_max_age_makes_a_five_minute_old_claim_stale` | FAILED (`AttributeError`) | PASSED |
| verdict is per-sha | `TestClaimStaleness::test_verdict_follows_the_asked_sha_when_several_claims_coexist` | FAILED (`AttributeError`) | PASSED |
| naive `now` means UTC; aware `now` is converted | `TestClaimStaleness::test_naive_now_is_treated_as_utc`, `test_aware_now_in_non_utc_offset_is_converted_not_reinterpreted` | FAILED (`AttributeError`) | PASSED |
| stale claim taken over with refreshed timestamp | `TestClaimReclaim::test_stale_claim_is_reclaimed_with_refreshed_timestamp` | FAILED (`TypeError: unexpected keyword argument 'max_age'`) | PASSED |
| other shas' claims untouched | `TestClaimReclaim::test_reclaim_leaves_another_shas_live_claim_untouched` | FAILED (`TypeError`) | PASSED |
| fresh claim still blocks | `TestClaimReclaim::test_fresh_claim_is_not_reclaimed` | FAILED (`TypeError`) | PASSED |
| processed sha never reclaimed | `TestClaimReclaim::test_stale_claim_on_processed_sha_is_not_reclaimed` | FAILED (`TypeError`) | PASSED |
| `max_age=None` keeps today's behavior | `TestClaimReclaim::test_ancient_claim_without_max_age_still_blocks` | FAILED (`TypeError`) | PASSED |

Baseline: 21 failed, 57 passed. Canonical: 78 passed. Every baseline failure
is a runtime exception about the missing behavior, not an import or
collection error. vet classified the baseline and both necessity runs as
`failure_kind: test`. Necessity: settings_models.py `holds: true`,
state_db.py `holds: true`.

### Rejected candidates

Rejected after the pool widening (orchestrator decision 2026-11-30):

- gems `ef08ee5c`..`c48b087f` (00042 bim serve `_app.py` + `serve.py`): the
  source PRD is not complete (parked to `hold/` at `rework_cap` with an open
  CRITICAL, per the gems project capsule).
- gems `3241fe2e`..`0aadb0dc` (00041 import note writes): eligible, but not
  chosen. It adds less diversity: a 1-line call-site swap per file, the same
  pattern as the excluded 00010 repoint tasks. It was not vetted.

Earlier rejections:

Vetted and rejected (task dir moved to `rejected/`, N2):

- gems `877afe2d`..`3d4d2cd4` (PRD 00109, backup item bundles and skipped
  outcomes, multi-file: tar_archive.py, cli.py, step_result.py). vet:
  baseline `failure_kind: tool` (`ERROR collecting tests/tools/backup/test_backup_cli.py`,
  `PackageNotFoundError: No package metadata was found for buvis-gems`); the
  canonical tree fails the same way. The project-mode alternative
  `uv run --offline --frozen` fails offline: `maturin==1.15.0` and
  `pydantic-core==2.50.1` wheels are not in the uv cache. Disqualified: a
  needed dependency cannot be resolved offline. Evidence:
  `rejected/6-archive-item-bundles-and-skips/`.

Rejected before vet (from git history; "inspection" means the reason was read
from the log or diff, not measured by a harness run):

- agent-skills `96ddc76`..`03712e4` (00092 glean): oracle differs between
  first and last (measured, `git diff --quiet` exit 1).
- agent-skills `b590947`..`31d1aaa` (00106 brush): oracle differs first..last (measured).
- agent-skills `585a208`..`0ab452e` (distil-memory dedup.py + write.py): two
  test commits; oracle differs first..last (measured).
- agent-skills `bc6f54c`..`21423dc` (docket.py + write.py) and
  `d619e23`..`5614ce8` (funnel.py + proposal.py): earlier commits of the same
  distil-memory PRD stream touch the writable paths (`d3cf675`, `cfeb937` on
  write.py; `35cbbb1`, `759d841` on funnel.py): contamination (inspection).
- agent-skills `39a674b`..`20d7173` (use-qwen trees.py + evidence.py): two
  test commits and it is the harness's own code (inspection; not vetted).
- agent-skills `3f8b65d`..`e192a49` (00089 purge-devtmp): the only second
  non-doc path is one `.gitignore` line, so not a multi-file task (inspection).
- agent-skills `624a0c2`..`e46451d` (00105 qwen-run.sh, Bash): not selected;
  the suite starts mock servers and runs the real `mise` path, so the smaller
  self-contained 00097 suite took the Bash slot (not a disqualification).
- gems `74e19c78`..`182e9bd3` (00107 backup per-instance excludes, 3 files):
  a mapped test imports `effective_excludes`, which does not exist at
  `first^`, so it fails with `ImportError` (an import error, and a harness
  `tool` marker) rather than an assertion (inspection; not vetted).
- gems `0f1b6bf6`..`2461ad87` (00098 task 2, warned status): necessity fails
  for step_result.py (a `Literal` change has no runtime effect) and cli.py (no
  oracle test exercises the warned branch) (inspection).
- gems `cc22e2b1`..`6afe1a39` (pybase updater): executor.py is not exercised
  by the only oracle file `test_force_update.py`; necessity fails (inspection).
- gems `953bd857`..`1a3a2bf7` (bim serve token): earlier commits of the same
  serve-hardening series (`e05b3f77`, `c48b087f`) touch `_security.py` and
  `_app.py`: contamination (inspection).
- engram `b3635aa`..`17a9dc5` (00013 store.py + symbols.py): two test
  commits; oracle differs first..last (measured).
- engram `c83a3d4`..`3f23575` (diffmap): two test commits (`aa07911`
  strengthens the oracle) (inspection).
- engram `7676eef`..`ea170f2` (cli/diffmap/pack) and `c5dbf57`..`d2db23a`
  (cli/harvest): earlier tasks of the same PRDs created or edited those files:
  contamination (inspection).
- ovcaq `ee85129`..`643821d` (errors.py + registry.py): two test commits;
  oracle differs first..last (inspection of the log: `3721c45` rewrites the
  oracle file).
- ovcaq `01c126f`..`4341bed` (supervisor.py + state/commands.py): earlier
  same-PRD commit `1023590` touches supervisor.py: contamination (inspection).

### Second search for task 6 (2026-11-30, about 10:10-10:39 +0100)

The coordinator asked for a 30-minute second search for one multi-file task.
None qualified. The five ready tasks did not change. `verify` on the
evidence dir still exits 0 with no findings (10:39 +0100), so their seals
still hold. I did not re-run `vet`, because no sixth task was added.

Method: `docs/dev/tmp/ivan_pairs2.py` (agent-skills) lists every
`fix`/`feat` commit with 2-3 non-test, non-doc source paths, whose nearest
earlier commit (skipping chore/docs/style/ci/ops/build) is a test commit. It
reports oracle identity at first..last, whether a second test commit comes
right before (`prev_test`), and which source paths are new at `first^`.
`docs/dev/tmp/ivan_prior.py` lists the earlier commits on each candidate's
source paths, for the contamination check. Repos scanned: agent-skills (2500
first-parent commits), gems (3000), engram, agent-plugins, ovcaq,
claude-aegis, claude-agoge, claude-loupe (3000 each), mcp-servers and docs.

Results by repo:

- mcp-servers (5 commits) and docs: no test-then-fix commit pairs at all.
  claude-git-ferry and claude-strunk: no test-then-fix pairs in recent
  history (release/docs/fix commits only). claude-aegis and claude-agoge:
  only single-file pairs. claude-loupe: only single-file pairs, and their
  oracle changes between first and last.
- engram: every multi-file pair fails a rule.
  - `545359e`..`17a9dc5` and `8d6430f`..`a0994b9`: two test commits, so the
    oracle changes.
  - `c5dbf57`..`d2db23a`: two test commits.
  - `f09d4ca`..`40efebd` (indexer/symbols/transcripts): earlier same-PRD
    commits `a0efbe9` and `0c221ff` edit symbols.py and indexer.py
    (contamination).
  - `7676eef`..`ea170f2`: same-PRD pack/cli commits before it
    (contamination).
  - `d88da61`..`50bef33`: `e6a4f8f` of the same findings PRD edits cli.py
    (contamination).
  - `07243dc`..`5da3fac`: the same core PRD created indexer.py and store.py
    days earlier (`fe28c2e`, `88bc20a`) (contamination).
  - `7e75288`..`ae2296e`: the same PRD added the harness in `18021de`
    (contamination).
  - Other engram pairs create new modules, which makes the baseline an
    ImportError, or change the oracle.
- agent-plugins: every multi-file pair is either a later task of a
  multi-task PRD whose earlier tasks edit the same files, or it creates new
  modules.
  - Contamination: `39a204f`..`3b018ee`, `2ae9a94`..`bff4bd6`,
    `964faee`..`4a93821`, `0239445`..`30e5c5e`, `0463059`..`eb770e3`,
    `fbeeb50`..`8d5c325`, `79264ca`..`527d880` (PRD 00013 review fixes after
    `6984cf5`), `d7d0881`..`bb45633` (after `767a8cf`, `21d5927`, `279e49a`),
    `801e765`..`c68428f` (after `f7cf82c`).
  - New modules: `14211b2`, `3ce8e06`, `bf1b6ed`, `77bb783`, `f2adc07`,
    `353db70`, `83d5052`, `89c7c11`, `6c2e6e9`, `6de9dfb`, `13918a3`,
    `759b699`.
  - `7594fc8`..`89a682e` and `bdb5c3f`..`ea7d1f9` change only JSON and CI
    config (not backend behavior).
- ovcaq: every multi-file pair has two test commits
  (`f1c0cb1`, `99ff51f`, `01c126f`, `3721c45`, `4a188d3`), or its oracle
  changes (`fbadc41`..`b54fd19`).
- agent-skills, remaining multi-file pairs:
  - use-qwen harness fixes `cc99165`..`0fccf1e`, `de797f0`..`de87e1e`,
    `630ccd5`..`ddfbbef` and `16e335d`..`2482a27` are later tasks of the
    harness PRD, after `e8879c1`, `dbf3487`, `b5331a2` and `1a115fc` on the
    same files (contamination). `16e335d` also needs win32.py, which cannot
    be shown necessary on macOS.
  - `bc6f54c`..`21423dc`: `d3cf675` and `cfeb937` of the same queue/write
    stream edit write.py (contamination, confirmed from the log).
  - `4c2d039`..`9cb6cc2`: the second path, `funnel_test_helpers.py`, is test
    support, not behavior.
  - `030bc22`, `aaf84c5`: Svelte frontend, not backend.
  - The c1 bug-fix PRDs whose review-fix commit adds a second file
    (`f184871`..`a3dfcc7`, `f6a1d8f`..`37e1f99`, `93f72f1`..`58683ba`,
    `bbc1c6b`..`ca4dea9`, `23f8c82`..`ea9c233`, `dba2009`..`6a905c0`): the
    oracle changes between first and last, or only one source file is
    behavior-bearing.
- gems:
  - `ef08ee5c`..`c48b087f` (bim serve `_app.py`, `serve.py`),
    `3241fe2e`..`0aadb0dc` (import_note, import_helpers) and
    `5ab14034`..`bf65b447` (doc claim settings and state_db) would pass the
    contamination, oracle and new-file checks. They belong to the older
    `docs/dev/project-management/specs/` work (00042 serve confinement,
    00041 atomic-write foundation), not to a PRD in `prds/done/`, so they are
    outside the candidate pool. 00041 is also the source of the excluded
    00010 tasks.
  - `eaafa4ce`..`07fc8f9d` (PRD 00088 task 8) and the dot `#92` fixes change
    Textual TUI screens and widgets, which is UI, not backend.
  - `67974e52`..`cb5b009d`: two test commits (`5bd27b60`, `67974e52`).
  - `79b37a14`..`5b31c9e7` and `6be12808`..`2b2248a1` (fctracker): no PRD
    reference, and an earlier commit of the same fix series (`b773bf2b`)
    edits the reader.
  - Bim serve, doc-pipeline and the excluded 00010 pairs: contamination or
    exclusion, as listed under "Rejected candidates".

The search found no multi-file task that meets every rule inside the
`prds/done/` pool. The later pool widening resolved this (see "Pool
widening").

## Deviations from calibration

- Dispatch references: calibration used autopilot 0.9.0; this run uses
  0.10.0. Per the plan: `agents/ivan.md` identical, `subagent-dispatch.md`
  changed only in an orchestrator-side abort paragraph. NOT re-verified in
  Phase 0: the 0.9.0 cache directory is no longer installed
  (`~/.claude/plugins/cache/buvis-plugins/autopilot/` holds only `0.10.0`).
- Bash task 2 `raw_test_cmd` pipes the suite through a TAP rewrite:
  `set -o pipefail; bash .../test_list_dep_prs.sh 2>&1 | sed -e 's/^FAIL: /not ok - /' -e 's/^PASS: /ok - /'`.
  The suite prints `PASS:`/`FAIL:` lines, which the harness failure
  classifier (`runner.py` `TEST_MARKERS`) does not recognise; `pipefail`
  keeps the suite's own exit code (0 only when every check passes).
- gems task 4 `raw_test_cmd` uses `--tb=short`. With the default long
  tracebacks, the baseline printed library source from `pkgutil.py` that
  contains the text `ImportError`, so vet classified a real test failure as a
  `tool` failure. `--tb=short` shows only the failing line per frame.
- gems task 4 deps are passed with `uv run --offline --no-project --with ...`
  (pytest, pytest-mock, click, inflection, pydantic, pydantic-settings,
  pyyaml, rich, tzlocal); the repo's `pytest.ini_options.pythonpath` puts
  `src/tools` and `src/lib` on the path.
- Task 6 uses the same offline dependency list and `--tb=short` as task 4.
- Tasks 3, 4 and 6: some mapped tests fail at baseline with a runtime exception
  about the missing behavior (`AttributeError`, `KeyError`, `TypeError`,
  `JSONDecodeError`, pydantic `ValidationError`) instead of an
  `AssertionError`. None is an import or collection error; vet classified
  every baseline and necessity run as `failure_kind: test`.
- `read_anchors` is empty for tasks 1, 3 and 5 (no read-only collaborator
  outside the writable and oracle sets is needed).
- The PRD task checkbox note was not written: this session's write scope is
  the evidence dir and `docs/dev/tmp/` only.

## Scoring rules

- Accepted work = `outcome == PASS` and `review_verdict == "clean"`.
- Raw gate PASS is reported separately, per engine and per stratum.
- Missing usage is reported as "unavailable", never as zero.
- The post-review adjudication layer (`runs/<run-id>/adjudication.md`, machine-readable in
  `runs/<run-id>/adjudicated.jsonl`) counts a finding as substantive
  only when a candidate-visible requirement establishes it. See its "Scoring basis". A stricter score
  against the withheld `task_text` is a separate spec-text analysis.

## Review

- Reviewer: `sonnet-run.sh -m opus --effort high -t ""`, one headless call per packet, no tools.
- Dry run on 2026-11-30 before the first review. Asked to list its tools, the model answered: `none`.
- Packets: the sealed `prompts/tdd.txt` up to its first `Dispatch reference:` line, a gate summary
  built from `attempt.json` (gate rc, timed out, `oracle_intact`) and pass/fail counts parsed from
  `gate.txt` by code, then the attempt's `diff.patch`. Label `attempt-<6 hex>` from `secrets.token_hex`.
- Task 4 only: the hunks under `src/tools/postup/adapters/web/frontend/build/` (build-hook output,
  see `runs/ivan-20261130/comparison.md`) are left out of both engines' packets, with a one-line note that names
  the count. The stray-edit FAIL stays in the scores.
- Packet screen (`rg -i` for engine names, `\bpi\b`, `-a[0-9]`, `runs/`, the run id, the evidence
  dir name): no hit in any of the 12 packets. A control search on the same files did match.
- Answer-access scan: every tool-call input in each transcript, edit bodies excluded, checked for the
  sealed task paths, other attempt dirs, the source checkouts, history walks (`git log|show|...`), and
  any absolute path outside the attempt's own `clone/`. No hit in any of the 12 transcripts. A
  synthetic positive control matched.

## Shortfall history

- 2026-11-30 about 09:45: shortfall recorded. Five of six tasks were ready,
  and no multi-file task in the `prds/done/` pool passed every rule.
- 2026-11-30 10:39: the second search confirmed the shortfall within that
  pool (see "Second search for task 6").
- 2026-11-30 about 11:25: closed by the orchestrator's pool widening (see
  "Pool widening"). Task 6 is `5ab14034`..`bf65b447`. `vet` over all six
  tasks exits 0, and `verify` exits 0.
- 2026-11-30 12:07: "Server check" filled; nothing remains before `run`.

## Evidence archive

This directory is the public export, a subset. The authoritative bundle is the complete working dir
(templates, clones, full transcripts and unsanitized records), archived privately:

- Archive: `~/.local/state/agent-evidence/00050/ivan-20261130.tar.gz`
- sha256: `e6c5a92037764113ae4265d9dc862ca82840975ca4269a2267c51cfcb438c129`
- `verify` on the working dir: exit 0, no findings (`runs/ivan-20261130/verify-working.txt`).
- Restore procedure: extract the archive to any directory, then run
  `python3 ~/.agents/skills/use-qwen/scripts/run_eval_harness.py verify <dir>/ivan-run`.
- Restore tested once on 2026-11-30: extracted to a scratch directory, `verify` exit 0.
- `verify` on this export: `runs/ivan-20261130/verify-copy.txt` (only the expected copy-only findings).

Not exported: `tasks/*/template/`, every `clone/` and `*-clone/`, `pi-sessions/`, `session.jsonl`,
any `.git`. Transcripts carry loaded private instruction text, so they stay in the archive.

Also in the archive only: `orchestrator-notes.md`, `models-before.json` and `models-after.json`. The
model id the two JSON files hold is quoted in `server-continuity.txt`. The task 4 facts from the
notes are stated in `runs/ivan-20261130/comparison.md`. The `docs/dev/tmp/ivan_*.py` scripts cited
above were uncommitted scratch outside the bundle. They hardcode machine paths and personal
identifiers, so they are not exported. The text states each check they ran.

## Privacy

Applied to this export only, after the allowlist copy:

1. Username replaced in every form: the home path prefix to `/Users/you`, the dash-encoded
   home path (as in Claude project dir names) the same way, then the bare username token to
   `you`. 51 files rewritten.
2. Full read by the orchestrator of every `out.txt`, `wrapper.txt`, `gate.txt` and `evidence.md`:
   no private instruction text, private project names or personal data found.
3. `rg` scan of the export for: the username, the short hostname, e-mail addresses
   (`[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`), token shapes (`sk-`, `sk-ant-`, `ghp_`,
   `github_pat_`), the private repo names of the buvis org (`gh repo list --visibility private`),
   and the names of every local checkout outside the buvis org (`gita ls` hung in the sandbox, so
   the local checkout list stood in for it).
   Hits and their disposition:
   - this file named a private repo three times: redacted to `[redacted: private repo name]` or
     reworded.
   - `ddb-core` paths in `tasks/*/manifest.json`: file names from the PRD 00010 bundle, which this
     public repo already holds under `audit-results/`. Kept.
   - `t@example.com` and a `ghp_` + 36 x `a` string in `tasks/1-*/oracle/.../test_glean.py`: fixtures
     in a public test file. Kept.
   After the redaction: no other hit.
