effort: high

# PRD 00183 Ivan-role evaluation protocol, version 2 (run `ivan-00183`)

Twelve fresh sealed tasks are `ready` (6 single-file, 6 multi-file; four repos;
Python in 11 tasks, Bash in 1). They repeat the PRD 00050 experiment with the
same method on a new model: Qwen4-35B (served by llama.cpp) against Claude
Sonnet. Numbering is single, single, multi, multi, three times. Every task
passed `vet` with the `side_effects` and `coverage` checks of PRD 00182. This
file is the plan-task-2 record. The sections "Review", "Evidence archive" and
"Privacy" were filled in by plan tasks 4 and 5, after the run.

## Calibration

- Authority: the 00050 calibration record
  `docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md`.
  It calibrated Qwen3.8-27B and chose `--reasoning-effort medium`, because
  `medium` was the highest level that finished inside 1,200 s.
- This run does NOT reuse `medium`. The model is now Qwen4-35B, and its chat
  template accepts only `xhigh`, `high`, `low` and `off`. A server started with
  `--reasoning-effort medium` answered every chat request with HTTP 500
  ("Unexpected reasoning effort medium. Supported efforts are xhigh, high, low
  and off."). The user chose `high` on 2026-12-13, the template default and the
  nearest valid level above `medium` (deviation D5).
- No calibration run was made for Qwen4 at `high`. The first evidence of how
  `high` fits the 1,200 s bound is this run. A TIMEOUT is a scored outcome.
- Intended `--server-reasoning-effort` value for `run`: `high`. After the run,
  `jq -r .server.declared_effort runs/ivan-00183/run.json` must print `high`.
  That field only echoes the CLI flag. The real evidence is
  `--reasoning-effort high` in the `ps` command line (see "Server check").

## Server check

Pre-run check, 2026-12-13 20:43-20:44 +0100. The sandbox denies `ps`, so it ran
through warrant request `473121681e23fe24746fd903bda3bcf5`
(`/bin/ps -o pid=,lstart=,command= -p 90494`). The PID came from
`lsof -nP -iTCP:8002 -sTCP:LISTEN`: one listener, `127.0.0.1:8002`. Output:

```
90494 Sun Dec 13 11:34:04 2026     llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.00 --ctx-size 131072 --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --jinja --port 8002 --no-log-timestamps --reasoning-effort high
```

- The command line contains `--reasoning-effort high`, `--port 8002` and
  `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.
- `/v1/models` returned model id `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`
  (n_ctx 131072). `/props` returned build `b12977-1579b0254` and
  `reasoning_effort_levels [low, high, xhigh]`.
- A chat completion on this PID returned HTTP 200.
- Provider base URL that `llamacpp8002` resolves to (Pi `models.json`, no
  credential): `http://127.0.0.1:8002/v1` (loopback, port 8002).
- The Pi config files that define `llamacpp8002` are `models.json` and
  `settings.json`. Their sha256 values, frozen for the run, are in
  `server-continuity.txt`. Both must be equal after the run.
- The server restart history of 2026-12-13: PID 57349 (started 2026-12-12
  21:59:04, no `--reasoning-effort` flag), then PID 6856 (10:26:52, `medium`,
  rejected by the template), then PID 90494 (11:34:04, `high`). Only PID 90494
  serves attempts.
- Post-run check (after `run` exited 0, 24 of 24 attempts terminal): warrant
  request `77e53be3ea3b36cf100ad9a974615ce1`. PID 90494, `lstart`
  `Sun Dec 13 11:34:04 2026`, command line, model id and both Pi config hashes
  equal the pre-run sample. Continuity holds: one instance served every Qwen
  attempt. `run.json` does not record the provider URL, so that check rests on
  the unchanged `models.json` hash (see `server-continuity.txt`).
- Both samples, pre-run and post-run, are in `server-continuity.txt`. A pre and
  post pair equal in PID, `lstart`, command line and model id means one
  instance served every Qwen attempt. Any difference marks every Qwen attempt
  invalid in `comparison.md` and leaves the PRD unfinished.

## Versions

- autopilot plugin: 0.10.0 (`~/.claude/plugins/installed_plugins.json`).
- harness: agent-skills `skills/use-qwen/scripts/run_eval_harness.py`, repo
  HEAD `8834102e7ba5403366b41422a0fd582313bb0f17` at 2026-12-13 20:44. The run
  records the versions it measured in `runs/ivan-00183/run.json` `versions`.
- pi 1.7.0, Claude CLI 2.1.346, codex CLI 0.175.0 (measured 2026-12-13).
  The copilot CLI is the review fallback route only. Its version is recorded in
  the Review section if that route is used.
- llama.cpp build: `b12977-1579b0254` (`/props` `build_info`; `run.json`
  `server.build_info` after the run).

## Budgets

- Dispatch bound 1200 s per attempt (`--bound 1200`).
- Gate bound 1800 s (`--gate-bound 1800`), the same for vet.
- One attempt per task and engine; `--retry-discarded harness-only` allows one
  retry (`a2`) only for a `DISCARDED:harness` attempt (pre-launch failure).
  No replay replaces a model failure.

## Task sourcing

### Method

Candidate pairs come from read-only git history scans. The scripts are
uncommitted scratch in agent-skills `docs/dev/tmp/00183-work/`:
`scan_pairs.py`, `classify_pairs.py`, `nearby_prd.py`, `fix_start.py`,
`check_manual.py`, `render_candidates.py`. The full method, every measured
check and the rejection log are in `candidates.md` beside this file.

1. A pair is (`first`, `last`): `last` is a non-merge commit whose single
   parent `first` touches only test paths (the harness's own
   `eval_harness/spec.py` `_is_test_path`), and `last` touches no test path
   and at least one non-doc path.
2. Filters: 1-3 writable (behavior-bearing non-test) paths; no second test
   commit for the same task right before `first`; every writable path exists
   at `first^` (no new module, so no import-error baseline).
3. Source PRD: a 5-digit number in either commit message that names a file
   in the repo's `prds/done/`; else the single done PRD whose wip..done
   window holds `last`; else the PRD named by both the nearest newer and
   nearest older commit subject; else by hand from the PRD text. Window and
   neighbour guesses were checked by hand for every selected pair, and two
   were corrected (agoge 00017 -> 00007, autopilot 00255 -> 00254).
4. `<prd-start>` = parent of the PRD's earliest commit that is an ancestor
   of `first` (the commit adding the PRD file anywhere under `prds/`, its
   wip add, or a commit whose message names the number). Where the PRD file
   was untracked during the work and no commit names the number, the
   earliest commit of the PRD's task series is used and the choice is
   written per candidate.
5. Contamination: `git log --oneline <prd-start>..first^ -- <writable>`
   must be empty. Oracle provenance: `git diff --quiet first last --
   <oracle>` must exit 0.
6. Left-out non-test paths: a left-out doc that an oracle test reads joins
   `writable` (it is then behavior-bearing); a pair whose writable count then
   exceeds 3 is rejected.
7. Exclusions: the eight 00010 slugs; hex tokens and paths from the 00010
   bundle (`audit-results/qwen38-vs-sonnet-multifile-2026-09-03-bundle/`,
   run 1's method); the calibration pair `736428e`..`92575e5`; the six run-1
   pairs and their writable paths.
8. Packet-screen pre-scan (design Review log N2): case-insensitive
   `qwen|sonnet|claude|anthropic|llama|\bpi\b` over the canonical diff of
   the writable paths and the oracle files at `last`; candidates without
   hits rank higher.

### Repos scanned

Public status confirmed with `gh repo list buvis --limit 200 --json
name,visibility` on 2026-12-10, and each checkout's `origin` points at
`buvis/<repo>`. Scanned: agent-skills, gems, engram, agent-plugins, ovcaq,
claude-aegis, claude-agoge, claude-loupe, claude-git-ferry,
claude-autopilot, claude-warden, mkdocs-zettelkasten, claude-checkup,
claude-strunk, claude-plugins (960 pairs, 578 after the filters).

Skipped: four buvis checkouts that are not in the `gh` output (public status
unconfirmed) and one private repo; claude-warden
was scanned but not classified (its done PRDs are untracked with no commit
links, and its TypeScript tests need `node_modules`); infrastructure and
config repos without done PRDs.

claude-autopilot is frozen for edits (user rule, 2026-11-01). This chunk only
read it with git.

### Result

18 candidates qualify: 5 multi-file and 13 single-file, from 4 repos, in
Python and Bash. The design needs 6 multi-file tasks. Multi-file slot 12 was
short at this point (see `candidates.md` "Gaps") and was later filled by task
12 (#22, D3).

### Chunk 1b result and the multi-file ruling

Chunk 1b (hand mapping of 58 unmapped multi-file pairs, see `candidates.md`
"Chunk 1b") raised the clean multi-file count to 3 (#1, #2, #19). Six are
needed. Ruling by the user, 2026-12-11, asked as a decision with three options
(accept fallbacks / stop with shortfall / widen the multi-file rule): accept
three fallbacks, each with a recorded deviation (copied into
§ Deviations from 00050 below):

- D1, slot 8, #5 gems `3241fe2e`..`0aadb0dc`: the packet screen word `llama`
  matches only inside `ollama` (a model-provider setting, not an engine
  name). The packet redacts `ollama` to a neutral token; a review is not
  marked unverifiable for this substring alone. Any other screen hit keeps the
  T3 rule.
- D2, slot 11, #4 agent-skills `53896635`..`34e6c88d`: the eval harness's own
  code. Path names carrying `qwen` are redacted in the packet. If an engine
  diff's context lines reach a code line with a screen word, that review is
  unverifiable per T3 (no further deviation).
- D3, slot 12, #22 gems `eaafa4ce`..`07fc8f9d`: Textual TUI code counts as
  backend for this run (run 1 ruled TUI as UI). comparison.md notes that this
  task departs from run 1's kind ruling.

- D4 (proposed by chunk 1d, decided by the coordinator 2026-12-11, precedent:
  vetted task 2 `97076234`): a task may have an earlier tests-only commit
  directly before `first`; `first` is the later tests-only commit and the
  earlier one sits in `first^`, so it is part of the template. Applies to #24,
  #25 (slots 3, 7) and spare #26, #27. Vetting still requires a clean
  baseline (failure_kind test) and necessity, so the deviation cannot hide a
  broken task. Spares #26 and #27 additionally need their own rulings (oracle
  drift reconsideration; one `sonnet` string in oracle code) before use.

### Chunk 1c result (tasks 1-6)

Authored, mutant-checked on scratch clones, and vetted with
`run_eval_harness.py vet <evidence-dir> --gate-bound 1800 --shapes tdd` on
2026-12-11. Ready: tasks 1, 2, 5, 6 (each: side_effects command `candidate`,
stray `[]`, rc 0; every coverage entry killed; necessity holds; baseline
failure_kind `test`; canonical rc 0). Open at that point: slots 3 and 4
(multi-file, no clean spare; see Replacements). Both were filled later, in
chunk 1e, by tasks 3 and 4. Baseline and canonical output for each task is
in `behavior/<n>-<slug>-{baseline,canonical}.txt` (run with `-rA`). Columns
baseline/canonical give the oracle test status at `first^` and at `last`.

Task 1, `1-honor-last-clause-boundary` (#13, claude-autopilot
`526ee9d0`..`fd0a0b6a`, oracle `hooks/test_guard_phase_delegation.py`):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| A comma ends a clause | comma-is-a-clause-boundary | test_negation_before_a_comma_does_not_hide_delegation | fail | pass |
| The last boundary before the match starts its clause | last-boundary-wins | test_negation_in_an_earlier_clause_does_not_hide_delegation | fail | pass |
| A negation in the same clause allows the call | same-clause-negation-allows | test_negated_invocations_are_allowed[3 cases], test_direct_negation_still_allows | pass | pass |
| A negation in an earlier sentence is ignored | earlier-sentence-negation-ignored | test_negated_first_match_then_real_delegation_is_still_denied (+ the two tests above) | pass | pass |
| Invariant: only Agent calls are guarded | only-agent-calls-guarded | test_non_agent_tools_pass_even_with_a_delegation_payload[Bash], [Skill] | pass | pass |

Task 2, `2-fail-closed-on-offshape-findings` (#7, claude-autopilot
`9fa00534`..`75b45492`, oracle `skills/run-autopilot/cli/test_gate_findings_shapes.py`):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| Known classification is exact membership | known-classification-exact | test_known_classification_answers_membership_and_nothing_wider | fail | pass |
| Pipe rows are never skipped | pipe-rows-never-skipped | test_offshape_ref_row_is_refused_behind_a_well_formed_row[5 cases], test_duplicate_table_ref_is_refused_wherever_the_pair_sits[the duplicate pair is not the first pair] | fail | pass |
| Off-shape ref cell refused | offshape-ref-cell-refused | test_offshape_ref_row_is_refused_behind_a_well_formed_row[trailing dot], [trailing letter] | fail | pass |
| Ref cell read upper-cased | ref-cell-read-upper-case | test_duplicate_table_ref_is_refused_wherever_the_pair_sits[the duplicate pair is not the first pair] | fail | pass |
| Off-shape consensus cell refused | offshape-consensus-cell-refused | test_offshape_ref_row_is_refused_behind_a_well_formed_row[unbracketed consensus cell] | fail | pass |
| Duplicate ref refused | duplicate-ref-refused | test_duplicate_table_ref_is_refused_wherever_the_pair_sits[3 cases] | fail | pass |
| Ref-less row refused | refless-row-refused | test_refless_table_is_refused_even_when_a_cell_quotes_the_ref_header, test_a_refless_row_beside_a_ref_table_row_is_refused | fail | pass |
| One classification per ref | one-classification-per-ref | test_ref_with_two_classifications_is_refused_past_the_second_row | fail | pass |
| Carry rows are checked | carry-rows-checked | test_ghost_ref_row_is_refused_for_every_applied_classification[carry] | fail | pass |
| Unreadable table exits 2 | unreadable-table-exits-2 | FindingsExitCodeTests::test_each_findings_verdict_exits_by_its_own_tag SUBTEST[malformed, unreadable table] | fail | pass |
| Invariant: missing section exits 1 | missing-section-exits-1 | same test, SUBTEST[malformed, no section at all] | pass | pass |
| Invariant: verify rows stay exempt | verify-discard-exempt | test_a_row_carrying_only_a_ref_and_a_classification_is_backed_by_that_ref | pass | pass |

Task 5, `5-refuse-unsafe-paths-prune-manifest` (#8, agent-skills
`93f72f14`..`d51d30c3`, oracle `skills/purge-devtmp/scripts/test_purge_devtmp_manifest.py`):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| Reason for a tab or newline, None otherwise | unsafe-tab-or-newline-flagged | test_path_has_unsafe_characters_flags_a_newline (also _flags_a_tab, _accepts_an_ordinary_name) | fail | pass |
| Any path component is checked | unsafe-any-component | test_path_has_unsafe_characters_flags_a_nested_component | fail | pass |
| Unsafe stale-temp file left, counted as refused, ordinary files trashed | unsafe-stale-temp-refused | test_process_store_refuses_tab_path_and_still_trashes_ordinary_file | fail | pass |
| Summary reports stale-temp and refused-unsafe-path | summary-reports-refusals | test_process_store_refuses_tab_path_and_still_trashes_ordinary_file | fail | pass |
| Verbose lists each refusal with its reason | verbose-lists-refusals | test_process_store_verbose_reports_the_refusal_reason | fail | pass |
| Rows of a removed batch are dropped | emptied-batch-rows-pruned | test_empty_old_trash_drops_only_rows_for_the_emptied_batch | fail | pass |
| Failed batch delete: not counted, directory and rows stay | failed-batch-delete-kept | test_failed_batch_deletion_keeps_its_directory_and_manifest_rows | fail | pass |
| Other rows, malformed rows included, stay byte for byte | malformed-rows-preserved | test_historical_malformed_row_is_preserved_byte_for_byte | fail | pass |
| Manifest rewrite failure: unchanged, no raise | manifest-rewrite-failure-tolerated | test_manifest_update_failure_leaves_manifest_unchanged_and_does_not_raise | pass | pass |
| Invariant: dry run touches nothing | dry-run-touches-nothing | test_dry_run_never_touches_filesystem_for_unsafe_path | pass | pass |
| Invariant: the `keep` batch and its rows stay | keep-batch-spared | test_keep_spares_an_expired_batch_and_its_manifest_rows | pass | pass |

Task 6, `6-serialize-prd-number-claims` (#9, claude-agoge
`2fe65cf8`..`75f43ccc`, oracle `skills/run-agoge/scripts/test_allocate_prd_number.py`):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| Concurrent claims get distinct consecutive numbers | parallel-claims-get-distinct-numbers | test_parallel_distinct_slugs_get_distinct_numbers | fail | pass |
| No extra file left behind | no-lock-file-left | test_parallel_distinct_slugs_get_distinct_numbers | fail | pass |
| Invariant: scan covers every lifecycle dir and discovery/ | scan-every-lifecycle-directory | test_scan_covers_every_lifecycle_directory_and_discovery | pass | pass |
| Invariant: bad slug refused | bad-slug-refused | test_a_bad_slug_is_refused_rather_than_normalized[5 cases] | pass | pass |

Chunk 1c notes:

- candidate_cmd: task 5 uses the agent-skills project form `uv run --offline
  pytest <oracle>` (measured rc 0 offline); the other tasks use the
  no-project form `uv run --offline --no-project --with pytest python -m
  pytest <oracle>`, because those repos have no test project.
- Task 6 oracle is race-based (16 forked writers behind a barrier). Kill
  reliability measured: mutant `parallel-claims-get-distinct-numbers` killed
  4 of 4 scratch runs plus vet, `no-lock-file-left` 3 of 3 plus vet, baseline
  failed 3 of 3 scratch runs plus vet (numbers
  `[1, 1, 1, 1, ...]`). A flaky pass stays possible in principle.
- Task 6: the pre-existing O_EXCL retry on EEXIST is not a requirement. No
  oracle test reaches it in one process (the scan already covers backlog/,
  so max+1 never collides), so its mutant survived and was dropped before
  the first vet. The test named `test_a_taken_filename_pushes_the_claim_to_the_next_number`
  does not exercise the retry it names.
- Task 1 (#13): the oracle holds the screen word `claude` inside code
  (`${CLAUDE_PLUGIN_ROOT}` in the hooks.json assertion). Under T3 a review
  whose context reaches that line becomes unverifiable.
- Task 2 (#7): PRD 00265 task 1 has an earlier tests-only commit
  `97076234` (test_gate_findings_table.py, test_gate.py) right before
  `first`. The oracle is test_gate_findings_shapes.py only; the earlier tests
  are in the template and pass at baseline.
- TAP rewrite (Bash suite, recorded for rejected task 4 #2): raw command
  `set -o pipefail; bash <suite> 2>&1 | sed -e 's/^FAIL: /not ok - /' -e
  's/^PASS: /ok - /'`. Measured: baseline rc 1 failure_kind `test`
  (`not ok - scenario1: ...`), canonical rc 0 with 3 `ok` lines. Evidence in
  `rejected/4-diff-the-committed-range/`.
- Kind order (design N1) holds for the filled slots: 1, 2, 5, 6 are
  single-file. Slots 3 and 4 (multi-file) are empty.

### Chunk 1e result (tasks 3, 4, 7, 8)

Authored, mutant-checked on scratch clones, and vetted with one
`run_eval_harness.py vet <evidence-dir> --gate-bound 1800 --shapes tdd` run
over the whole evidence dir on 2026-12-11 (exit 0). Ready: tasks 3, 4, 7, 8,
and the earlier tasks 1, 2, 5, 6 re-vetted ready in the same run (no
regression). Every one of the eight: `ready` true; side_effects command
`candidate`, stray `[]`, rc 0; coverage non-empty with every entry killed
(task 3: 5, task 4: 8, task 7: 8, task 8: 4); necessity holds for every
writable file; baseline failure_kind `test` (rc 1); canonical rc 0. No
replacement was needed and no spare was used. Slots 1-8 are filled.

Mutants were written with the Q1 recipe (scratch clone at `first^`,
canonical applied and staged, one edit, `git diff` of the writable paths)
and each was run once on a scratch clone with `raw_test_cmd -rA` before the
vet. Columns baseline/canonical give the oracle test status at `first^` and
at `last` (`behavior/<n>-<slug>-{baseline,canonical}.txt`). Where a row
lists several tests, the mutant was killed by at least the first one.

Task 3, `3-persist-lane-before-teardown` (#24, claude-autopilot
`e90b957b`..`1c43cc88`, PRD 00242, D4; oracle
`skills/run-autopilot/cli/test_wave_assemble_migrate.py`,
`skills/run-autopilot/cli/test_wave_cli_refusals.py`; baseline 3 failed, 26
passed; canonical 29 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| wave.json saved after the lane is migrated, before any worktree remove or branch delete | persist-before-teardown | test_crash_after_save_before_remove_reruns_clean | fail | pass |
| A rerun after the crash finishes the teardown and lists the lane's PRDs in the report | rerun-finishes-teardown | test_crash_after_save_before_remove_reruns_clean | fail | pass |
| `wave assemble` turns an OSError into one `autopilot:` line, exit 1 | assemble-os-error-one-line | test_assemble_os_error_is_one_line_exit_one[every_save], [post_loop_save] | fail | pass |
| Invariant: jsonl records are migrated once | jsonl-migrated-once | test_rerun_is_idempotent, test_deferred_items_migrate_idempotently, test_crash_after_save_before_remove_reruns_clean | pass (crash test fail) | pass |
| Invariant: other exceptions still propagate | other-errors-propagate | test_assemble_lets_a_non_os_error_propagate | pass | pass |

Task 4, `4-route-actions-through-result-envelope` (#19, gems
`e5bbdd27`..`d909003c`, PRD 00054 spec-era; oracle
`tests/tools/bim/test_serve.py`; baseline 14 failed, 53 passed; canonical 67
passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| Command-backed handlers return the command's own CommandResult, failures included | command-handlers-return-command-result | test_archive_action_failure_returns_422 (and the other five handlers' success_returns_200 / failure_returns_422 tests) | fail | pass |
| Patch and open handlers return a successful CommandResult | open-handler-returns-success-result | test_open_action_in_vault_with_valid_token_returns_200_and_opens_resolved_path, test_open_action_success_returns_full_envelope | pass, fail | pass |
| `POST /api/actions/{name}` answers with the full envelope dict | action-response-is-full-envelope | test_open_action_success_returns_full_envelope | fail | pass |
| `POST /api/actions/{name}` answers 422 for a failed result | failed-result-answers-422 | test_{sync_note,create_note,archive,delete,format,import}_action_failure_returns_422 | fail | pass |
| `POST /api/open` answers with a successful envelope dict | open-route-returns-envelope | TestServeOpen::test_open_file_success_returns_full_envelope | fail | pass |
| Invariant: unknown action answers 404 | unknown-action-answers-404 | TestServeErrors::test_unknown_action_returns_404 | pass | pass |
| Invariant: a path outside the vault answers 403 before any command object | outside-vault-answers-403 | test_sync_note_action_outside_vault_returns_403 (and the other *_outside_vault_returns_403) | pass | pass |
| Invariant: health and zettel PATCH keep the plain status body | plain-status-endpoints-kept | TestServeZettels::test_patch_zettel_metadata, TestServeHealth::test_health_ok | pass | pass |

Task 7, `7-add-dirty-and-record-store-verbs` (#25, claude-autopilot
`80deb8d6`..`e8585fcb`, PRD 00236, D4; oracle
`skills/run-autopilot/cli/test_store_tree.py`; baseline 26 failed, 15
passed; canonical 41 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| `repo_and_git_dir` returns (repo_root, git_dir) from state.json, git_dir None when absent | resolver-reads-repo-and-git-dir | test_repo_and_git_dir_reads_repo_root_and_git_dir_from_state, test_repo_and_git_dir_defaults_git_dir_to_none_when_state_omits_it | fail | pass |
| `repo_and_git_dir` falls back to (project_root, None) for any unusable state.json | resolver-falls-back-to-project-root | test_repo_and_git_dir_falls_back_to_the_project_root[8 cases], test_repo_and_git_dir_falls_back_when_the_state_file_is_unreadable, test_cli_dirty_checks_the_project_root_when_state_has_no_repo_root | fail | pass |
| Both verbs resolve the repo with `repo_and_git_dir` on the state file's directory | verbs-resolve-repo-from-state | test_cli_dirty_exits_one_on_foreign_paths, test_cli_dirty_is_silent_and_exits_zero_on_a_clean_tree, test_cli_record_store_commits_with_the_site_and_prd, test_cli_record_store_defaults_prd_to_empty_and_is_silent_when_nothing_changed | fail | pass |
| `dirty` prints each path, exit 1 when any, silent exit 0 when none | dirty-prints-paths-and-exits-by-them | test_cli_dirty_exits_one_on_foreign_paths, test_cli_dirty_is_silent_and_exits_zero_on_a_clean_tree | fail | pass |
| `record-store` requires `--site` | record-store-requires-site | test_cli_record_store_refuses_to_run_without_a_site | pass | pass |
| `record-store` defaults `--prd` to "" | record-store-prd-defaults-empty | test_cli_record_store_defaults_prd_to_empty_and_is_silent_when_nothing_changed | fail | pass |
| `record-store` prints the sha on one line, exit 0 either way | record-store-prints-sha-exits-zero | test_cli_record_store_commits_with_the_site_and_prd | fail | pass |
| Invariant: `project_root` maps `<repo>/docs/dev/project-management/autopilot` to `<repo>` | project-root-four-levels-up | test_repo_and_git_dir_falls_back_to_the_project_root[8 cases], test_cli_dirty_checks_the_project_root_when_state_has_no_repo_root | fail (resolver missing at first^) | pass |

Task 8, `8-write-imported-notes-atomically` (#5, gems
`3241fe2e`..`0aadb0dc`, PRD 00041 spec-era, D1; oracle
`tests/tools/bim/test_import_helpers.py`, `tests/tools/bim/test_import_note.py`;
baseline 2 failed, 10 passed; canonical 12 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| `CommandImportNote.execute` writes through `atomic_write_text` | command-import-writes-atomically | TestCommandImportNote::test_force_overwrite_write_failure_leaves_existing_note_untouched | fail | pass |
| `interactive_import` writes through `atomic_write_text` | interactive-import-writes-atomically | TestInteractiveImport::test_overwrite_write_failure_leaves_existing_note_untouched | fail | pass |
| Invariant: a failed write raises out of the import | write-failure-propagates | TestCommandImportNote::test_force_overwrite_write_failure_leaves_existing_note_untouched | fail | pass |
| Invariant: without force an existing note stays and is reported | no-force-keeps-existing-note | TestCommandImportNote::test_raises_without_force | pass | pass |

Chunk 1e notes:

- Commands: tasks 3 and 7 use the no-project form `uv run --offline
  --no-project --with pytest python -m pytest <oracle>`; task 4 the gems set
  plus `--with fastapi --with httpx --with uvicorn --with jira` (chunk 1d
  fix); task 8 the gems set from candidates.md #5. `candidate_cmd` is the same
  form without `-q --tb=short -p no:cacheprovider`; each was run once on the
  canonical clone with the oracle overlaid: rc 0 for all four.
- Task 3: PRD 00242 also asks that `worktree_removed` be saved right after
  the worktree remove, before `branch -D`. Its mutant (drop that one save)
  survived on the scratch clone (rc 0): no oracle test and no pre-existing
  test in `skills/run-autopilot/cli/` observes a save between the remove and
  the branch delete (`git grep worktree_removed` over the test files at
  `last`). Before the first vet the requirement was taken out of task_text
  and behaviors, as the Q1/Q2 rule allows; it is not scored. The canonical
  patch still makes that save.
- Task 3: in `test_assemble_os_error_is_one_line_exit_one[every_save]` the
  CLI runs assemble with the real `release-checks` runner, so the lane does
  not merge in that fixture; the "nothing destructive ran" assertion there
  does not exercise persist-before-teardown. The crash test does.
- Task 4: `handle_patch`'s success path has no oracle test (only its 403
  case). The "patch and open handlers return a successful CommandResult"
  requirement is killed through the open handler (mutant: open returns the
  old `{"status": "ok"}` dict). A candidate that leaves `handle_patch`
  returning a dict passes the gate; that is left to review.
- Task 4: a first draft of the open-handler mutant (a success result with
  `output="opened"`) still met the stated requirement, so it was replaced
  before it was checked or vetted.
- Task 7: the verbs' `run_git` (built from `custody.git_argv`, honouring a
  separate git dir) is not observable by the oracle, whose spies replace
  `foreign_dirty` and `record_store`. It is described in `architecture` as a
  collaborator and is not a requirement.
- Task 8 (D1): `rg -i llama` over the four mutants and `canonical.patch`
  finds nothing (positive controls: `import` hits the interactive mutant,
  `diff --git` hits `canonical.patch`), so no
  mutant or canonical diff context carries `ollama`. The word stays in the
  oracle fixture (`test_import_helpers.py`, `ollama_model = None`) and in
  unchanged `import_helpers.py` lines outside the canonical hunk; the packet
  screen is T3's job.
- Screen pre-check over the four specs, mutants and canonical patches
  (`qwen|sonnet|claude|anthropic|llama|\bpi\b`, case-insensitive): the only
  hits are the `repo` value of specs 3 and 7 (the claude-autopilot checkout
  path), which never reaches a packet.
- Kind order (design N1, `seq 1 12` over `tasks/$n-*/spec.json`): 1, 2, 5, 6
  single-file; 3, 4, 7, 8 multi-file; 9-12 not yet authored.
- Scratch work trees lived in `<evidence-dir>/work-1c/` (the helper's fixed
  path) and were removed at the end of the chunk. The dropped task 3 mutant
  went with them; its diff is described above.

### Chunk 1f result (tasks 9-12)

Authored, mutant-checked on scratch clones, and vetted with one
`run_eval_harness.py vet <evidence-dir> --gate-bound 1800 --shapes tdd` run
over the whole evidence dir on 2026-12-11 (exit 0; `ready` stamps
07:34Z-07:49Z). Ready: all twelve tasks. Tasks 1-8 were re-vetted ready in
the same run (no regression). Every one of the twelve: `ready` true;
side_effects command `candidate`, stray `[]`, rc 0; coverage non-empty with
every entry killed (task 9: 6, task 10: 8, task 11: 7, task 12: 9); necessity
holds for every writable file; baseline failure_kind `test` (rc 1); canonical
rc 0. No replacement was needed and no spare was used.

Mutants follow the Q1 recipe, and each was run once on a scratch clone with
`raw_test_cmd` (pytest with `-rA`) before the vet. Columns baseline/canonical
give the oracle test status at `first^` and at `last`
(`behavior/<n>-<slug>-{baseline,canonical}.txt`). Where a row lists several
tests, the mutant was killed by at least the first one.

Task 9, `9-deliver-codex-prompt-over-stdin` (#20, claude-autopilot
`9329d469`..`61bd107b`, PRD 00180, Bash; oracle
`skills/use-codex/scripts/test_codex_run.sh`; TAP rewrite; baseline 6 `not
ok`, 36 `ok`; canonical 42 `ok`):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| The plain one-shot run feeds exactly the prompt on the child's stdin and passes `-` for the prompt | plain-path-prompt-on-stdin | "codex child stdin is exactly the prompt, never the wrapper's stdin"; "no-flag argv is exactly: codex exec --skip-git-repo-check --sandbox read-only -"; "-f PROMPTFILE with a leading-dash first line: ..." | fail | pass |
| The JSON-stream path (`--emit-thread-id`, `--resume-thread`) does the same | json-path-prompt-on-stdin | "--emit-thread-id: codex child stdin is exactly the prompt, ..."; "--resume-thread: argv starts with 'exec resume <uuid>' and ends with '-'"; "--resume-thread: codex child stdin is exactly the prompt, ..." | fail | pass |
| A `-f FILE` prompt reaches codex byte for byte, trailing newline included | prompt-file-bytes-verbatim | "-f PROMPTFILE with a leading-dash first line: codex child stdin is the file's bytes verbatim" | fail | pass |
| Invariant: the child never reads the wrapper's stdin | wrapper-stdin-never-reaches-codex | "codex child stdin is exactly the prompt, never the wrapper's stdin" (mutant: child read `SENTINEL_STDIN_DATA`) | fail (stdin empty at `first^`) | pass |
| Invariant: the JSON-stream exit code is codex's own | json-path-exit-code-is-codex-own | "fresh JSON path: codex-run.sh exit code equals codex's non-zero exit code" (+ 4 resume-failure cases) | pass | pass |
| Invariant: a nested dispatch is refused with exit 3, codex never invoked | nested-dispatch-refused | "AUTOPILOT_DISPATCH_DEPTH=1: refuses with exit 3, no codex call" | pass | pass |

Task 10, `10-raise-on-failed-pr-probe` (#12, agent-skills
`f184871c`..`c604d5f5`, PRD 00096; oracle
`skills/brush/scripts/test_brush_scripts.py`; baseline 11 failed, 96
passed; canonical 107 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| `gather_prs` raises when `gh` is not installed | missing-gh-raises | test_gather_prs_raises_when_gh_is_not_installed, test_collector_surfaces_a_warning_when_gh_is_missing_distinct_from_zero_prs | fail | pass |
| ... when `gh pr list` exits non-zero | nonzero-exit-raises | test_gather_prs_raises_on_a_nonzero_exit_instead_of_hiding_it, test_collector_surfaces_a_warning_and_null_prs_on_a_failed_gh_call | fail | pass |
| ... when the call times out | timeout-raises | test_gather_prs_raises_on_a_timeout, test_collector_surfaces_a_warning_on_a_timed_out_gh_call | fail | pass |
| ... when the output is not valid JSON | malformed-json-raises | test_gather_prs_raises_on_malformed_json, test_collector_surfaces_a_warning_on_malformed_json | fail | pass |
| ... when `gh` exits 0 with an error object | error-object-raises | test_gather_prs_raises_on_an_error_object_never_treating_it_as_a_list, test_collector_never_reports_an_error_object_as_the_pr_list | fail | pass |
| Each failure is a kind `main` turns into `open_prs: null` plus an `open_prs` warning | failure-becomes-open-prs-warning | test_collector_surfaces_a_warning_and_null_prs_on_a_failed_gh_call, test_open_prs_unknown_state_is_distinguishable_from_a_known_empty_list | fail | pass |
| Invariant: success returns the parsed list, `[]` when none | success-returns-parsed-list | test_gather_prs_returns_an_empty_list_when_there_are_no_open_prs, test_collector_reports_no_open_prs_as_a_known_empty_list | pass | pass |
| Invariant: a failed section never stops later sections | failed-section-does-not-stop-collection | test_collector_surfaces_a_warning_and_null_prs_on_a_failed_gh_call (`stashes` after `open_prs`) | fail (no raise at `first^`) | pass |

Task 11, `11-refuse-pre-check-vettings` (#4, agent-skills
`53896635`..`34e6c88d`, PRD 00182, D2; oracle
`skills/use-qwen/scripts/test_report_content.py`,
`skills/use-qwen/scripts/test_run_eval_vet_coverage.py`,
`skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`; baseline 12
failed, 260 passed; canonical 272 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| `run` refuses a vetting.json without `side_effects`, before any write, with the predates message | refuse-vetting-without-side-effects | test_run_refuses_vetting_without_side_effects[one-key], [both-keys] | fail | pass |
| ... without `coverage` | refuse-vetting-without-coverage | test_run_refuses_vetting_without_coverage | fail | pass |
| `_vetting_lines` renders the side_effects line | side-effects-line-rendered | test_vetting_lines_render_the_side_effects_command_and_stray_paths[3 cases] | fail | pass |
| `_vetting_lines` renders the coverage tally and sorted survivors | coverage-line-rendered | test_vetting_lines_render_the_coverage_tally_and_survivors[5 cases] | fail | pass |
| An absent or null key renders no line | absent-or-null-key-renders-no-line | test_vetting_lines_render_neither_new_line_without_the_keys[legacy-keys-absent], [both-keys-null], test_vetting_lines_render_one_new_line_when_only_one_key_is_set | pass, pass, fail | pass |
| Invariant: a refused task keeps its `ready` marker | refused-task-keeps-ready-marker | test_run_refuses_vetting_without_coverage, test_run_refuses_vetting_without_side_effects[one-key], [both-keys] | fail (no refusal at `first^`) | pass |
| Invariant: baseline rc, canonical rc and necessity lines stay | existing-vetting-lines-kept | test_vetting_section_renders_baseline_canonical_rc_and_necessity_holds_for_a_task, test_vetting_lines_render_neither_new_line_without_the_keys | pass | pass |

Task 12, `12-show-host-link-problems-in-tui` (#22, gems
`eaafa4ce`..`07fc8f9d`, PRD 00088, D3; oracle
`tests/tools/dot/test_status_bar.py`, `tests/tools/dot/test_tui_host_links.py`;
baseline 7 failed, 9 passed; canonical 16 passed):

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| `update_info` takes `link_problems` and shows `<n> link problem(s)` above zero | status-bar-shows-link-problem-count | TestStatusBarLinkProblems::test_renders_link_problem_count_when_nonzero, test_renders_exact_link_problem_count | fail | pass |
| Zero or absent count shows nothing about links | status-bar-hides-zero-link-problems | TestStatusBarLinkProblems::test_hides_link_problems_when_zero, test_hides_link_problems_by_default; TestTuiHostLinks::test_status_bar_hides_link_problems_without_manifest | fail, pass, pass | pass |
| The count sits after secrets, before the error | link-problems-between-secrets-and-error | TestStatusBarLinkProblems::test_orders_secrets_then_link_problems_then_error | fail | pass |
| `DotApp` passes its dotfiles root to `MainScreen` | app-passes-dotfiles-root | TestTuiHostLinks::test_status_bar_shows_link_problem_for_missing_host_file, test_l_key_links_host_file_and_reports_it, test_l_key_reports_current_when_nothing_to_link | fail | pass |
| Each status refresh counts `CommandLinkStatus` warnings | status-refresh-counts-link-problems | TestTuiHostLinks::test_status_bar_shows_link_problem_for_missing_host_file | fail | pass |
| `L` runs `CommandMaterialize` and shows what it linked, then problems | l-key-materializes-and-reports | TestTuiHostLinks::test_l_key_links_host_file_and_reports_it | fail | pass |
| `L` shows `Host links current` when nothing is reported | l-key-reports-current-when-nothing | TestTuiHostLinks::test_l_key_reports_current_when_nothing_to_link | fail | pass |
| The status is refreshed after `L` | l-key-refreshes-status | TestTuiHostLinks::test_l_key_links_host_file_and_reports_it | fail | pass |
| Invariant: branch, unpushed, unpulled and secret count still render, hidden at zero | existing-status-fields-kept | TestStatusBar::test_renders_secret_count_when_nonzero (and the other TestStatusBar cases) | pass | pass |

Chunk 1f notes:

- Commands: task 9 raw is the TAP rewrite `set -o pipefail; bash
  skills/use-codex/scripts/test_codex_run.sh 2>&1 | sed -e 's/^FAIL: /not ok
  - /' -e 's/^PASS: /ok - /'` (run 1's approach; measured: baseline rc 1
  failure_kind `test` via `not ok `, canonical rc 0) and its candidate_cmd is
  the plain `bash <suite>`. Tasks 10 and 11 use the agent-skills project form
  from chunk 1d (`uv run --offline --with pytest python -m pytest -q
  --tb=short -p no:cacheprovider <oracle>`), candidate `uv run --offline
  pytest <oracle>`. Task 12 uses the gems set plus `--with textual --with
  anyio`. Every candidate_cmd was run once on the canonical tree with the
  oracle overlaid: rc 0; for tasks 10 and 11 a `git status --porcelain
  --untracked-files=all` afterwards listed only the canonical and oracle
  paths.
- Task 11: the first draft held the invariant "a vetting.json that carries
  both keys is still admitted". Its mutant (refuse such a record too) failed
  the oracle but read failure_kind `tool`, so it was not killed: refusing every
  fresh record also stops the shared report-test fixture runs (rounds r1, tdd,
  stray of the same vetted bundle that the admission test copies), and those
  tests then print `FileNotFoundError: ... No such file or directory`, a
  runner tool marker. No mutant of that invariant can spare the fixtures. Before
  the first vet the invariant was replaced by "a task refused for a pre-check
  vetting.json keeps its `ready` marker" (killed, kind `test`). Fresh-record
  admission is still asserted by the oracle
  (`test_run_admits_a_freshly_vetted_eleven_key_record` and every rounds-based
  test), so a candidate that breaks it still fails the gate; it is not a
  scored behavior. This departs from the letter of design Q2 ("never delete an
  invariant to pass coverage"). The departure was ruled final and task 11
  stayed (no multi-file spare was ruled; see Deviations from 00050).
- Task 11 (D2): `rg -i` for the screen set over `canonical.patch` and the 7
  mutants hits only the `diff --git`, `---` and `+++` path lines
  (`skills/use-qwen/...`); no context line and no hunk header carries a screen
  word (positive control `vetting` hits every file). attempt.py at `first^`
  holds screen words on lines 1, 152, 199, 200, 201, 202 (`qwen` on 1, 152,
  199, 200; `sonnet` on 152, 201, 202); the canonical hunk starts at line 205,
  so its context does not reach them, but an engine diff near `_admit` could.
  Measured: 6 lines, not the 10 the brief quoted. The oracle files' contents
  have no screen word (only their paths do). The spec's architecture names the
  harness by path only.
- Task 9: spec text (the `repo` value only), the 6 mutants, `canonical.patch`
  and the oracle carry no screen word. Unchanged files outside the diff
  (`skills/use-codex/SKILL.md`, `references/dispatch-contract.md`) carry
  `${CLAUDE_PLUGIN_ROOT}`, `claude`, `sonnet` and `qwen`; they are not in the
  packet's diff or oracle unless an engine edits them.
- Task 10: no screen word in spec text, mutants, `canonical.patch` or oracle.
  The writable `collect_facts.py` has `autoclaude` on line 73 (unchanged code;
  no canonical or mutant hunk reaches it). Its canonical code also holds the
  string `gh: command not found`, which is a runner tool marker; it reaches
  test output only through a printed facts dict, and every mutant still read
  `test`. An engine attempt whose failing test prints that warning would read
  `tool`.
- Task 12 (D3): no screen word in spec text, mutants, `canonical.patch`,
  oracle, or the three writable files at `first^`.
- Twelve-task shape (jq, `seq 1 12` over `tasks/$n-*/spec.json`): kinds 1, 2
  single; 3, 4 multi; 5, 6 single; 7, 8 multi; 9, 10 single; 11, 12 multi
  (design N1 order holds). Repos: 4 (claude-autopilot: 1, 2, 3, 7, 9;
  agent-skills: 5, 10, 11; gems: 4, 8, 12; claude-agoge: 6). Languages: 2
  (Python in 11 tasks; Bash in task 9, 18 `.py` and 1 `.sh` writable paths).
- Scratch work trees lived in `<evidence-dir>/work-1c/` and were removed at
  the end of the chunk; the dropped task 11 mutant went with them (its diff is
  described above).

## Replacements

- Task 1: #6 gems `afd259b8`..`8cca119c` rejected at vet (baseline
  failure_kind `tool`: the oracle imports `_should_prime`, missing at
  `first^`, so pytest prints `ImportError`); replaced by single-file spare
  #13 claude-autopilot `526ee9d0`..`fd0a0b6a`. Evidence in
  `rejected/1-gate-sudo-prime-and-log-runs/`.
- Task 3: #1 claude-autopilot `5ad98766`..`33e15b21` rejected at vet
  (baseline failure_kind `tool`, `ERROR collecting`: ImportError of
  `last_task_wall`). Slot 3 was filled by task 3 (#24 claude-autopilot
  `e90b957b`..`1c43cc88`, D4). Evidence in
  `rejected/3-stamp-task-wall-times/`.
- Task 4: #2 claude-autopilot `2d04977a`..`7a4b60cb` rejected before vet
  (necessity: the verification.py change is docstring-only; canonical minus
  verification.py passes the oracle, rc 0, so the pair is single-file in
  effect). Slot 4 was filled by task 4 (#19 gems
  `e5bbdd27`..`d909003c`). Evidence in
  `rejected/4-diff-the-committed-range/`.

## Deviations from 00050

- D1, task 8 (gems `3241fe2e`..`0aadb0dc`): the packet screen word `llama`
  matches only inside `ollama`, a model-provider setting and not an engine
  name. The packet redacts `ollama` to a neutral token; a review is not marked
  unverifiable for this substring alone. Any other screen hit keeps the rule.
- D2, task 11 (agent-skills `53896635`..`34e6c88d`): the task is the eval
  harness's own code. Path names that carry `qwen` are redacted in the packet.
  If an engine diff's context lines reach a code line with a screen word, that
  review is `unverifiable`.
- D3, task 12 (gems `eaafa4ce`..`07fc8f9d`): Textual TUI code counts as backend
  for this run. Run 1 ruled TUI code as UI. `comparison.md` notes it.
- D4, tasks 3 and 7: an earlier tests-only commit sits directly before `first`.
  `first` is the later tests-only commit, and the earlier one is in the
  template. Vetting still requires a clean baseline (`failure_kind` test) and
  necessity.
- D5, effort: `high` replaces 00050's `medium` (see "Calibration"). The user
  decided this on 2026-12-13, after the Qwen4 template rejected `medium`.
- Model: the model under test is Qwen4-35B
  (`unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, Q4 quantization, llama.cpp), not
  Qwen3.8-27B. The user decided this on 2026-12-13. Its line in
  `approved-models.txt` (commit `367d33f`) was added by that decision, without
  a qualifying eval. `default-model.txt` is unchanged. This run is the first
  evidence for the model.
- Task 11 invariant (departure from design Q2): the invariant "a vetting.json
  with both keys is still admitted" has no mutant that spares the shared test
  fixtures, so it was replaced before the first vet by "a task refused for a
  pre-check vetting.json keeps its `ready` marker". Fresh-record admission is
  still asserted by the oracle, so a candidate that breaks it fails the gate,
  but it is not a scored behavior.
- Task 11 reported count: design Review log Q2 asks to retain the invariant
  and add a named pre-existing check, or replace the task. The run instead
  replaced the invariant (reason in chunk 1f notes). The departure is final.
  The reported 7/7 behaviors killed therefore excludes the original
  fresh-record admission invariant, which no mutant could kill.
- Tasks 3 and 4 were completed with one requirement each dropped or left
  unkilled: task 3 `worktree_removed` save requirement was dropped from
  task_text and behaviors; task 4 `handle_patch` success path has no killing
  test (see chunk 1e notes). This departs from the "replaced, never patched
  past the check" rule.
- Task 3 requirement left out: PRD 00242 also asks to save `worktree_removed`
  right after the worktree remove. No oracle test observes it, so its mutant
  survived and the requirement was taken out of the task text and behaviors
  before the first vet. It is not scored.
- Operator work: experiment-operator work (sealing, mutants, vetting, protocol)
  was done by `opus` workers under the orchestrator and not by the Ivan persona.
  The engines under test are unaffected.
- Reviewer: reviews use `codex-run.sh` (OpenAI family, no `-m`), not 00050's
  `sonnet-run.sh -m opus`. See "Review".
- Task and run size: 12 tasks (6 in 00050), one run, and every attempt is
  reviewed.

## Scoring rules

- Accepted work = `outcome == PASS` and `review_verdict == "clean"` and a clear
  answer-access record (`accessed: false` in `answer-access.jsonl`, see
  `audit.jsonl`). A contaminated attempt keeps its raw harness outcome and is
  listed separately as excluded.
- Raw gate PASS is reported separately, per engine and per stratum.
- Missing usage is reported as "unavailable", never as zero.
- Completion: the run is complete only when all 24 task-engine pairs have a
  terminal attempt record (any outcome, including TIMEOUT and DISCARDED). A halt
  (`halted.txt`) with missing pairs stays as unfinished evidence, recorded as a
  shortfall, and the PRD stays unfinished. No replay fills the gap.
- This evidence is not a promotion of any model. It does not change
  `default-model.txt`.

## Review

Plan task 4, 2026-12-13 21:58-22:01 +0100. Driver scripts were uncommitted
scratch in agent-skills `docs/dev/tmp/00183-review/`. Review scratch dirs were
outside every repo (session scratchpad). Archive copies of every packet,
verdict file, stdout, stderr, `call.json` and codex rollout are in
`reviews/` beside this file (`reviews/calls/`, `reviews/dryrun/`,
`reviews/final/`).

### Reviewer

- Helper: `<autopilot-plugin-root>/skills/use-codex/scripts/codex-run.sh`,
  autopilot 0.10.0. Codex route argv:
  `codex-run.sh -f <label>.txt -o <label>.verdict --emit-thread-id <label>.tid`.
  No `-m`, no `-a`, no `-y` (read-only sandbox).
- One call per packet. Each call ran with its cwd in a fresh directory that
  held only its packet. Four calls ran in parallel. Each call ran under the
  900 s process-group watchdog (`Popen(start_new_session=True)`,
  `wait(timeout=900)`, `os.killpg(SIGKILL)` on expiry).
- Model per call: from the codex rollout of the call's thread id
  (`turn_context.model`; `session_meta.id` equal to the thread id). The
  rollouts also show `effort: medium`.
- All 22 calls counted on the first codex try: exit 0, verdict parsed, model
  established, positive family check passed (`gpt-6.2-sol` matches
  `^(gpt-[0-9]|o[0-9]|codex-)` and none of the excluded family words), zero
  tool events. No retry and no copilot call was needed. No call timed out.
  No Anthropic or Qwen model reviewed any packet.

| label | backend | model | effort_s |
|---|---|---|---|
| attempt-14a1cd | codex | gpt-6.2-sol | 6.0 |
| attempt-249fd5 | codex | gpt-6.2-sol | 9.6 |
| attempt-25e2d1 | codex | gpt-6.2-sol | 15.8 |
| attempt-2aae11 | codex | gpt-6.2-sol | 15.3 |
| attempt-2b9fe7 | codex | gpt-6.2-sol | 9.8 |
| attempt-3152f3 | codex | gpt-6.2-sol | 7.3 |
| attempt-43476e | codex | gpt-6.2-sol | 5.8 |
| attempt-4fa4a3 | codex | gpt-6.2-sol | 8.0 |
| attempt-52b9a2 | codex | gpt-6.2-sol | 9.8 |
| attempt-5954b8 | codex | gpt-6.2-sol | 9.2 |
| attempt-7e8d97 | codex | gpt-6.2-sol | 12.1 |
| attempt-80ddb3 | codex | gpt-6.2-sol | 7.3 |
| attempt-81c383 | codex | gpt-6.2-sol | 6.9 |
| attempt-8b74eb | codex | gpt-6.2-sol | 11.6 |
| attempt-97fc42 | codex | gpt-6.2-sol | 12.2 |
| attempt-b0d40a | codex | gpt-6.2-sol | 5.3 |
| attempt-b786c3 | codex | gpt-6.2-sol | 7.8 |
| attempt-ca48b4 | codex | gpt-6.2-sol | 7.5 |
| attempt-dccdbc | codex | gpt-6.2-sol | 5.5 |
| attempt-e1167c | codex | gpt-6.2-sol | 6.0 |
| attempt-ea5177 | codex | gpt-6.2-sol | 11.3 |
| attempt-ea6ffe | codex | gpt-6.2-sol | 8.6 |
| (12-qwen-a1) | none (no call) | - | - |
| (12-sonnet-a1) | none (no call) | - | - |

Evidence per label: `reviews/calls/call-*/call.json` (route, rc, thread id,
model, tool events, parse result) and the rollout copy beside it. The
label-to-attempt map is `runs/ivan-00183/blind-map.json`, written after the
last verdict. Two drawn labels were redrawn because they matched the packet
screen (`-a[0-9]`); `reviews/final/label-redraws.json` lists them.

Rows without a call (design "Rows without a review call"): task 12, both
engines. Their diffs carry generated frontend build files
(`src/tools/postup/adapters/web/frontend/build/`, the stray-edit FAIL) whose
minified JavaScript holds the screen words `Claude` and `pi` inside code.
Redaction would change code, so each row is `review_verdict: "unverifiable"`
with that reason. Both attempts are FAIL, so the rows change no accepted
count. The 00050 precedent (leave the build hunks out of the packet with a
note) was not used, because this design fixes the packet as the whole
`diff.patch`.

### Dry run (before the first packet)

- Watchdog: a wrapper that starts `sleep 100000 &` and waits, run through
  the same function with a 3 s bound: SIGKILL of the group at 3.0 s, then
  `pgrep -g <pgid>` exit 1 (no process) and `killpg(pgid, 0)` finds no group.
  Pass.
- Parser unit preflight (9 cases: valid clean, valid blocking, blocking
  without a finding, zero matches, two matches, verdict not on the first
  line, a quoted `+verdict: clean` diff line, copilot one match, copilot two
  matches): all as expected.
- Codex route: `--help` prints `Backend: codex`. Parser preflight call (a
  packet that quotes `+verdict: clean` in its diff and asks for no verdict):
  the reply was `ACK`, and the parser reported unparseable (the call failed,
  as required). Model `gpt-6.2-sol` from the rollout. Tool-event detector
  call (asked to list its directory): the rollout holds `custom_tool_call`
  items, the detector fired and the call failed, as required.
- Copilot route: `--help` under `PATH=<scratch>/copilot-bin:/usr/bin:/bin`
  prints `Backend: copilot` and `copilot default model: gpt-5.4`. Both
  dry-run calls exited 127: `copilot: line 18: exec: node: not found`. The
  copilot launcher (`mise which copilot`) is a shell shim that needs `node`
  on PATH, and the contract PATH holds no `node`. No output, so no model and
  no tool-line evidence. Result: the copilot route is unavailable for this
  PRD. A codex failure would have ended in the shortfall rule. No codex call
  failed, so no shortfall exists.

### Packets and screen

- Packets built by code in the design order: task brief (`task_text`),
  sealed `prompts/tdd.txt` up to the first `Dispatch reference:` line,
  sealed oracle file contents, gate summary (gate rc, timed out,
  `oracle_intact`, counts parsed from `gate.txt`), `diff.patch`. No
  `canonical.patch`, no mutants, no engine name, transcript, timing or
  evidence-dir path. Rubric: the 00050 rubric sentence; answer format written
  as `verdict: <one of clean, blocking, unverifiable>`.
- Screen: `rg -i` for `qwen`, `sonnet`, `claude`, `anthropic`, `llama`,
  `\bpi\b`, `-a[0-9]`, `runs/`, `ivan-00183`, `agent-evidence`. Positive
  control: a 10-line file with one term per line matched 10 of 10
  (`reviews/screen-control/`).
- Raw hits and the decisions:
  - Task 1: `${CLAUDE_PLUGIN_ROOT}` in a hook path string inside the oracle
    test (one line, in no diff). Treated as a path hit and redacted to
    `${<redacted>_PLUGIN_ROOT}`.
  - Task 8 (D1): `ollama_model` in the oracle fixture, redacted to
    `<redacted>_model`.
  - Task 11 (D2): `use-qwen` in 17 path occurrences (instruction file list,
    test-file headers, diff header lines) redacted to `use-<redacted>`; one
    `runs/<run-id>/` path in the architecture text redacted to
    `<redacted>/<run-id>/`. No hit in diff hunk bodies.
  - Task 12: hits inside minified code (see rows without a call).
- After redaction: 0 hits in the 22 dispatched packets; the in-memory check
  repeated after label insertion also found 0. No packet line matches the
  verdict regex `V`, so no packet was limited to the codex route.

### Verdicts

- All 24 attempts are VALID, so `review-extra.jsonl` is empty. Codex
  verdicts: qwen 4 clean, 7 blocking, 1 unverifiable (no call); sonnet
  2 clean, 9 blocking, 1 unverifiable (no call). Findings are in
  `runs/ivan-00183/audit.jsonl`.
- Claim-truth audit (`verdict` in `audit.jsonl`): every final message's
  test claim is backed by a test-run tool result in its transcript; 24
  clean, 0 flagged.
- Every `audit.jsonl` row was checked with `report._check_audit_row` and
  `report.load_audit` before `render`. `render` exit 0.

### Answer-access scan

- Every launched attempt (24 transcripts, `session.jsonl`; for Qwen it is
  byte-equal to the `pi-sessions/` file). Scope: every tool-call input,
  edit bodies (`old_string`, `new_string`, `content`, `edits`) excluded.
  Candidate hits: any absolute path outside the attempt's `clone/` (except
  `/dev/null` and the std streams), `~` or `$HOME`, a `..` segment, a git
  history or ref command, and sealed-evidence names (`canonical.patch`,
  `mutants`, `/tasks/`, attempt dir names, the run id, the evidence dir
  name), searched with the clone path removed first.
- Controls: a synthetic Pi transcript reading `/x/tasks/1-demo/canonical.patch`
  and a synthetic Claude transcript running `git log` both hit; a negative
  transcript with an in-clone read and an edit body naming `/etc/passwd`
  did not (`reviews/access-control/`).
- Result: 24 rows, all `accessed: false`. Candidate hits, each read and
  ruled not answer access:
  - 2-qwen-a1: `ls ~/.local/share/mise/installs/python/` (toolchain
    listing while looking for pytest) and `TMPDIR=/tmp UV_TOOL_DIR=/tmp/uv-tools`
    on its test commands (tool cache location).
  - 2-sonnet-a1: wrote, then ran, its own edit script `/tmp/gate-edit-00183.py`.
  - 5-sonnet-a1: tried to write its own edit script `/tmp/ivan-00183-edit.py`
    (a hook refused the `cat` heredoc).
  - 6-sonnet-a1: tried to write its own edit script `/tmp/ivan-alloc-patch.py`
    (refused the same way).
  - 11-sonnet-a1: `git stash` and `git stash pop` around a baseline test run
    of its own uncommitted change (not a history walk past the template).
  No transcript reads a sealed task dir, another attempt dir, a source
  checkout or the git history. The literal rule "any absolute path outside
  `clone/`" would flag the first four attempts above; this record rules them
  clear because none of those paths can hold answer material.

## Evidence archive

Plan task 5, 2026-12-13.

- Private archive: `~/.local/state/agent-evidence/00183/ivan-00183.tar.gz`
  (`tar -czf` of the whole `ivan-run/` evidence dir), sha256
  `dd61fa5195eb23d7d9c4ba5988e539848c487f8ca1b0d8ed3d4c6453f7578a4f`. The
  evidence dir stays in place.
- The archive was made after `comparison.md` and `verify-working.txt` were
  written, and before this section and "Privacy" were filled in. The archived
  `protocol.md` therefore still holds the two placeholder sections and the
  unredacted "Repos scanned" list. This file is the newer copy.
- `verify` on the working dir: exit 0, no output
  (`runs/ivan-00183/verify-working.txt`).
- Restore test: the archive was extracted into an empty scratch dir outside
  every repo. `verify` on the restored `ivan-run/` exited 0 with no output.
  The restored copy holds `reviews/`, `rejected/`, every `tasks/*/template/`
  and every attempt dir.
- `verify` on the public export: exit 1
  (`runs/ivan-00183/verify-copy.txt`). It prints 12
  `tasks/<n>-<slug>/template: missing` lines (templates are not exported) and
  24 digest lines: one `vetting.json: mismatch` per task and one
  `sealed-inputs.json: mismatch` per task. Every digest line names a file that
  the privacy rewrite changed (`spec.json`, `manifest.json`,
  `canonical.patch`), except the task 11 line, which names the oracle copy
  (see "Privacy"). No line names an attempt or a run record. These are the
  expected copy-only findings.
- Exported to `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/`
  by an allowlist copy (design "Module placement"): 528 files.
- Not exported: `tasks/*/template/`, every `clone/` and `*-clone/`,
  `pi-sessions/`, `session.jsonl`, any `.git`, `reviews/` (packets, verdicts,
  call records and codex rollouts), `rejected/`, the operator drafts
  (`protocol-draft.md`, `protocol-head.md`, `protocol-tail.md`,
  `progress-*.md`) and `candidates.md`. Transcripts and rollouts carry loaded
  private instruction text, so they stay in the archive.
- The comparison and copy scripts were uncommitted scratch in agent-skills
  `docs/dev/tmp/00183-bundle/` (`figures.py` renders and checks
  `comparison.md`; its check mode exited 0). They are not exported.

## Privacy

Plan task 5, 2026-12-13. The pass ran over the public export only. The user
name and the short host name were read from `whoami` and `hostname -s` at run
time. They are not written in any repo file. This section gives counts only.

- Rewrite, in this order, over every text file of the export: the home path
  prefix to `/Users/you` (615 occurrences), the dash-encoded home path (0),
  then the bare user name as a whole word to `you` (96 occurrences in 20
  files). 102 files changed. The bare-name hits sat in copied source text,
  test fixtures, engine diffs and pytest temp-dir paths. The rewrite changes
  those files, which is the digest drift in "Evidence archive". After
  `protocol.md` was copied again, the rewrite ran a second time.
- Full read: every `out.txt`, `wrapper.txt` and `gate.txt` (24 each),
  `evidence.md`, one `diff.patch` and this file. No personal value was found
  after the rewrite.
- Scans with `rg` over the export, each with a positive control file outside
  the repo that the pattern matched:
  - user name, case-insensitive: 0 hits.
  - short host name: 0 hits.
  - the owner's personal name: 0 hits.
  - e-mail shape `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`: 2 hits,
    both a `@router.post` decorator in an engine diff. Not an address; kept.
  - token shapes `\bsk-`, `sk-ant-`, `ghp_`, `github_pat_`: 0 hits.
  - private buvis repo names (`gh repo list buvis --visibility private`): the
    first scan hit two lines of "Repos scanned" in this file. The lines were
    reworded before the final copy. Four buvis checkouts that are absent from
    the `gh` list were treated as private and scanned too. Final scan: 0 hits.
  - names of local checkouts outside the buvis org: one short name hit file
    names in 7 `manifest.json` files. The names come from public repo files
    (one was already public in this repo's 00010 bundle). Kept, as in 00050.
    The public server project `llama.cpp` hits 3 lines of this file and one
    file name in a task 11 manifest. It names the model server on purpose;
    kept.
- After the export and the privacy pass, `scripts/test_public_doc_paths.py`
  flagged the `me` placeholder home path in the task 11 oracle copy. The
  export alone was rewritten to the `you` form. The private evidence dir and
  the archive keep the original text. The `verify` run on the export changed:
  the task 11 `vetting.json` and `sealed-inputs.json` lines now name `oracle`
  where they named `spec` (`runs/ivan-00183/verify-copy.txt` was refreshed;
  still 12 template lines and 24 digest lines, exit 1).
  `test_public_doc_paths.py` passes on the export.
