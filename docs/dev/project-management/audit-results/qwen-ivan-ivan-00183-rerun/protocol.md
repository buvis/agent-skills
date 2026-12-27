effort: high

# PRD 00183 fresh rerun

## Calibration

The 00050 calibration in docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md selected medium for Qwen3.8. Qwen4 rejected medium with HTTP 500. Use high (D5).

## Server check

Two samples, one before the first attempt (2026-12-25 23:12:53 +0100) and one after the last (23:50:48 +0100),
are in `server-continuity.txt`. They are equal in all fields: one listener on port 8002, PID 77669, process start
Fri Dec 25 22:42:19 2026, the same command line (it ends with `--reasoning-effort high`), the same model id, `n_ctx`
131072, build `b12977-1579b0254`, and the same sha256 of `models.json` and `settings.json`. The harness took its
own two samples (`runs/ivan-00183/server-samples.json`) and `report.md` says `status: verified`. The user started the
server in an own terminal (`server-start.txt`). An earlier server, started by the operator on 2026-12-24, got a stop
signal after about 80 minutes. The cause was not found. It served no attempt of this run.

## Versions

- Harness: agent-skills commit 6c5cbe3b (PRD 00230, run schema 2). `git log 94b752f..6c5cbe3b` over
  `skills/use-qwen` and `skills/use-sonnet` is empty, so vet and run used the same harness code.
- Dispatch references: autopilot 0.10.0, byte for byte.
- Pi 1.10.0, Claude Code 2.1.358, llama.cpp `b12977-1579b0254`.
- Reviewer: codex CLI 0.179.0 (`codex --version`, 2026-12-25), through autopilot 0.10.0 `codex-run.sh`.

## Budgets

Allow 1200 seconds for each dispatch and 1800 seconds for each gate. Use one attempt per engine per task. Retry only DISCARDED:harness.

## Task sourcing

Read-only Git search of 24 locally available public repositories. Checked
visibility with gh. Scanned 1,278 adjacent tests-first pairs and 63 pairs
with intervening documentation. Extended the search to other refs including
archived branches in gems, agent-plugins, agent-skills and ovcaq. Retained
the 00010, calibration and 00050 exclusions and excluded the prior 00183
attempts' commits and writable paths. The original source PRDs and their
completed commits are recorded in selection.json and the sourcing notes.
The first candidate is from 00216, task 8 from 00118 (8fa4392c), task 12
from the completed 00054 spec. For each of the twelve selected pairs the
start was an ancestor, the log over the writable paths was empty between
the recorded start and first^, and the oracle diff from first to last was
empty. The tests-only boundary follows the prior D4 rule for successive
tests-only commits. Task 7 includes both date test files, including the
one added at 6eb40cd8. Neither changed at implementation.

The selection has six single-file and six multi-file tasks in the required
order. Four repositories, Bash and Python. Tasks 11 and 12 both touch
src/tools/bim/tui/query.py at different revisions for different behaviors.
They use the earlier D3 treatment of Textual Python as backend. Tasks 6
and 9 use different revisions of the same test file for separate tools.
Do not treat these as independent repository samples. Each attempt needs
an isolated context. Task 1 has a screen hit in a test comment. Redact
that comment in the review packet. No hits inside selected oracle code
or canonical code in the preliminary screen. Screen actual packets again.

Each selected baseline failed with test failures, the reference passed,
and omitting each writable file produced test failures. See the saved
specs and logs under single, project and supplement. Task 2 had one skip.
The plain uv invocation lacked pytest for gems. Use its test dependency
group and the relevant extras. Task 4 requires BUVIS_AUTO_UPDATE=0 in
the parent environment to prevent the CLI from attempting a self-update.
Task 12 needs anyio. Prepared missing locked dependencies separately in
temporary environments before offline testing. No reference test edits.

| n | slug | repo | language | kind | first | last | PRD |
|---|---|---|---|---|---|---|---|
| 1 | scope-review-diff-to-paths | claude-autopilot | Bash | single-file | 7d104b9e | 88bb7a79 | 00216 |
| 2 | memoize-symlink-ancestor-checks | claude-agoge | Python | single-file | d527d81a | 8e136c51 | 00024 |
| 3 | report-out-of-range-dates-in-show-archive | gems | Python | multi-file | bb9d0580 | 8a6d95e7 | 00248 |
| 4 | exit-nonzero-on-failed-status-brief | gems | Python | multi-file | 708a744d | afdaf718 | 00138 |
| 5 | exclude-audit-results-from-sweeps | agent-skills | Python | single-file | 88a017f4 | 1ba6e755 | 00093 |
| 6 | keep-confluence-token-off-argv | agent-skills | Python | single-file | c7ec3a08 | ffdb8dfc | 00205 |
| 7 | date-templates-in-configured-zone | gems | Python | multi-file | f11afc56 | 946c2d0b | 00242 |
| 8 | use-local-time-note-identity | gems | Python | multi-file | c1f4300b | 263a5719 | 00118 |
| 9 | number-duplicate-mermaid-names | agent-skills | Python | single-file | 15656066 | 6ecadeaf | 00208 |
| 10 | refuse-trust-check-without-docs | agent-skills | Python | single-file | fbfa7d7c | 86cb3317 | 00210 |
| 11 | report-unreadable-note-in-edit-tuis | gems | Python | multi-file | a44383b5 | 47f225c8 | 00264 |
| 12 | report-command-results-by-severity | gems | Python | multi-file | 6d5c3368 | 67cb582c | 00054 |

### Task 1 (1-scope-review-diff-to-paths)

#### Sourcing provenance

- Selection row 1 of `selection.json`; prescreen `single/specs/1-7d104b9e` read (baseline fails at test 2, canonical 8/8 ok).
- PRD 00216 found at claude-autopilot `646c3094` (`prds/done/`). Task commits: `7d104b9e` test, `88bb7a79` feat; both after PRD start `5f0acd5e`.
- Contamination: `git log --oneline 5f0acd5e..7d104b9e^ -- skills/review-work-completion/scripts/gather-context.sh` is empty.
- Oracle provenance: `git diff --quiet 7d104b9e 88bb7a79 -- skills/review-work-completion/scripts/test_gather_context_paths.sh` exits 0.
- `first^..last` changes 2 paths: the writable script and the oracle test. Template at `first^` built by `t1c.py setup`.
- read_anchors: `skills/run-autopilot/cli/wave_review.py` `review_paths` 24-32 and the marker write in `review` 230-232 (neither writable nor oracle).

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: scope line `path-scoped review (<count> paths from ...review-paths)` | scope-line-names-marker | `marker present: scope line names the marker and path count` | not ok | ok |
| task_text: diff file limited to listed paths | diff-limited-to-listed-paths | `marker present: diff includes the listed path`, `marker present: diff excludes the unlisted path` | not run (fail-fast after test 2) | ok |
| invariant: no marker file keeps full review | no-marker-stays-unscoped | `no marker file: scope line stays unscoped full review`, `no marker file: diff stays unscoped (whole-repo diff)` | not run (fail-fast) | ok |
| invariant: empty marker behaves as absent | empty-marker-stays-unscoped | `empty marker file: scope line stays unscoped full review`, `empty marker file: diff stays unscoped (whole-repo diff)` | not run (fail-fast) | ok |

Test `marker present: both context and diff files are created` passes on baseline and canonical (pre-existing behavior, carried by the oracle, no separate behavior).

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd with TAP mapping)

| mutant | change (one line each) | rc | killing test |
|---|---|---|---|
| scope-line-names-marker | drop the `${#REVIEW_PATHS[@]}` count from the scope text | 1 (test) | `scoped: scope line` |
| diff-limited-to-listed-paths | drop `-- "${REVIEW_PATHS[@]}"` from the diff-file call | 1 (test) | `scoped: diff excludes b.py` |
| no-marker-stays-unscoped | scope condition gains `\|\| ! -e "$REVIEW_PATHS_MARKER"` | 1 (test) | `no marker: scope line` |
| empty-marker-stays-unscoped | scope condition becomes `-e "$REVIEW_PATHS_MARKER"` | 1 (test) | `empty marker: scope line` |

All 4 killed by the intended test, each mutant touches one line of the writable script.

#### Exact test outcomes

- baseline (`behavior/1-scope-review-diff-to-paths-baseline.txt`): rc 1, failure_kind test, first failure `scoped: scope line`.
- canonical (`behavior/1-scope-review-diff-to-paths-canonical.txt`): rc 0, 8/8 ok.
- candidate_cmd `bash skills/review-work-completion/scripts/test_gather_context_paths.sh` on canonical+oracle: rc 0, 8 PASS.

#### Left-outs and problems

- Left out of task_text (not oracle-backed, a mutant would survive): stat listing also scoped to the listed paths; blank lines in the marker skipped. Canonical implements both; no oracle test checks the context file's stat block or blank lines.
- Problem: the oracle exits at its first FAIL, so baseline evidence shows one failing test and no result for tests 3-8. Recorded, not changed (oracle bytes from git).
### Task 2 (2-memoize-symlink-ancestor-checks)

#### Sourcing provenance

- Selection row 2; prescreen `single/specs/1-d527d81a` read (canonical 28 passed, 1 skipped).
- Contamination: `git log --oneline abee71af..d527d81a^ -- skills/run-agoge/scripts/target_snapshot.py` is empty.
- Oracle provenance: `git diff --quiet d527d81a 8e136c51 -- skills/run-agoge/scripts/test_target_snapshot.py` exits 0.
- `first^..last` paths: target_snapshot.py (writable), test_target_snapshot.py (oracle), CHANGELOG.md (left out: release note, no behavior).
- read_anchors: `skills/run-agoge/SKILL.md` 28-30, `skills/run-agoge/scripts/snapshot_fixtures.py` 8 (neither writable nor oracle).
- candidate_cmd: `uv run --with pytest python -m pytest skills/run-agoge/scripts/test_target_snapshot.py` (no project install; the repo has no test group). PRD text itself not read (budget); requirement taken from the commit diff and the new tests.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: about one stat per file, ancestor checks cached per directory | ancestor-checks-cached-per-directory | `test_fingerprinting_many_files_stats_each_file_once` | FAILED | PASSED |
| invariant: path below an escaping directory symlink -> `external-symlink` | external-symlink-ancestor-detected | `test_fingerprints_unchanged_by_symlink_cache`, `test_tracked_dir_replaced_by_external_symlink_does_not_follow_traversal` | PASSED | PASSED |
| invariant: symlink -> `link:<sha256 of target text>` | symlink-fingerprints-target-text | `test_fingerprints_unchanged_by_symlink_cache` | PASSED | PASSED |
| invariant: unreadable regular file raises PermissionError | unreadable-file-raises | `test_fingerprint_of_unreadable_file_raises`, `test_unreadable_dirty_file_exits_2_with_one_line`, `test_unreadable_untracked_file_exits_2_with_one_line` | PASSED | PASSED |

All other 24 oracle tests pass on baseline and canonical except the skip below; none excluded.

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd -rA)

| mutant | change | rc | killing test(s) |
|---|---|---|---|
| ancestor-checks-cached-per-directory | remove `@functools.lru_cache(maxsize=None)` (1 line) | 1 (test) | `test_fingerprinting_many_files_stats_each_file_once` |
| external-symlink-ancestor-detected | escaping-symlink verdict `return os.path.commonpath(...) != repo` -> `return False` | 1 (test) | `test_tracked_dir_replaced_by_external_symlink_does_not_follow_traversal`, `test_fingerprints_unchanged_by_symlink_cache` |
| symlink-fingerprints-target-text | `os.readlink(full)` -> `os.path.realpath(full)` in the link fingerprint | 1 (test) | `test_fingerprints_unchanged_by_symlink_cache` |
| unreadable-file-raises | `if not os.access(full, os.R_OK): return "unreadable"` before the read | 1 (test) | `test_fingerprint_of_unreadable_file_raises`, two exit-2 tests |

All 4 killed by the intended tests.

#### Exact test outcomes

- baseline: rc 1, `1 failed, 27 passed, 1 skipped`; FAILED `test_fingerprinting_many_files_stats_each_file_once`.
- canonical: rc 0, `28 passed, 1 skipped`.
- skip (both): `test_non_utf8_paths_round_trip` (line 502), "filesystem rejects non-UTF-8 names: [Errno 92] Illegal byte sequence" (APFS). Environment skip, test kept.
- candidate_cmd on canonical+oracle: rc 0, `28 passed, 1 skipped`.

#### Left-outs and problems

- CHANGELOG.md left out (not behavior-bearing).
### Task 3 (3-report-out-of-range-dates-in-show-archive)

#### Sourcing provenance

- Selection row 3; prescreen `project/specs/1-bb9d0580` read: baseline `13 failed, 18 passed`, canonical `31 passed`, minus archive_note.py `7 failed, 24 passed`, minus show_note.py `6 failed, 25 passed`.
- Start `4aee7a7e^` (4aee7a7e "docs(bim): add PRD 00248 bim-date-range-remaining-surfaces"); start is an ancestor of first (rc 0).
- Contamination: `git log --oneline 4aee7a7e^..bb9d0580^ -- <both writable>` is empty.
- Oracle provenance: `git diff --quiet bb9d0580 8a6d95e7 -- tests/tools/bim/date_range_cases.py tests/tools/bim/test_archive_note.py tests/tools/bim/test_show_note.py` exits 0.
- `first^..first` = the three oracle files only (tests-only commit). `first..last` = archive_note.py, show_note.py (writable, both behavior-bearing: each omission fails tests) and CHANGELOG.md (left out).
- Oracle includes `tests/tools/bim/date_range_cases.py` (shared parametrize helper changed at first, imported by both test modules). raw_test_cmd runs the two test modules; the helper runs through them. No oracle test excluded.
- read_anchors: UpdateZettelUseCase, DeleteZettelUseCase, PrintZettelUseCase in src/lib/buvis/pybase/zettel/application/use_cases/ (lines checked at bb9d0580^; neither writable nor oracle).
- candidate_cmd: `uv run --group test --extra bim python -m pytest tests/tools/bim/test_archive_note.py tests/tools/bim/test_show_note.py` (project-aware, as screened; same group and extra as raw_test_cmd, without `--offline`, `-q`, `--tb=short`). All gems runs had `BUVIS_AUTO_UPDATE=0` exported in the parent (driver sets it in `os.environ`).
- PRD text not read (budget); requirements taken from the commit diff, the CHANGELOG line and the oracle tests.
- Packet-screen pre-scan (design N2) over oracle, canonical.patch and spec.json: 0 hits; positive control on the 00183 design file: 59 hits.
- `load_spec(task_dir, "tdd")` accepted the spec (t1c setup ran through it).

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: show turns an out-of-range date into `<file name>: <error>` and shows the rest | show-range-error-becomes-warning | `TestShowNoteDateRange::test_show_date_range_returns_failed_result_with_the_error`, `::test_show_date_range_skips_failing_path_and_shows_the_rest`, `::test_show_date_range_error_joins_every_failure`, `::test_show_date_range_follows_configured_zone[prague-upper,chicago-lower,tokyo-upper]` | FAILED | PASSED |
| task_text: archive (and `--undo`) turns an out-of-range date into `<file name>: <error>` and moves the rest | archive-range-error-becomes-warning | `TestArchiveNoteDateRange::test_archive_date_range_keeps_note_and_returns_failed_result`, `::..._skips_failing_path_and_archives_the_rest`, `::..._error_joins_every_failure`, `::..._undo_keeps_note_in_archive_and_returns_failed_result`, `::..._follows_configured_zone[3 ids]` | FAILED | PASSED |
| task_text: failed note stays where it was, unchanged, nothing written, not counted | archive-failed-note-stays-unmoved | `::test_archive_date_range_keeps_note_and_returns_failed_result`, `::..._skips_failing_path_and_archives_the_rest`, `::..._error_joins_every_failure`, `::..._undo_keeps_note_in_archive_and_returns_failed_result` | FAILED | PASSED |
| invariant: archive missing path -> `<path> doesn't exist`, not loaded | archive-missing-path-warning | `TestCommandArchiveNote::test_missing_note_is_a_failed_result_not_an_exception`, `::test_missing_note_beside_a_real_one_is_a_warning` (also `..._error_joins_every_failure`) | PASSED (joins: FAILED) | PASSED |
| invariant: show missing path -> `<path> doesn't exist`, not loaded | show-missing-path-warning | `TestCommandShowNote::test_execute_missing_path_returns_failure`, `::test_execute_mixed_paths_returns_warning` (also `test_show_date_range_error_joins_every_failure`) | PASSED (joins: FAILED) | PASSED |
| invariant: archive nothing moved -> failed, error = warnings joined by newline in path order | archive-failure-error-joins-warnings | `::test_archive_date_range_error_joins_every_failure` | FAILED | PASSED |
| invariant: show nothing shown -> failed, error = warnings joined by newline in path order | show-failure-error-joins-warnings | `::test_show_date_range_error_joins_every_failure` | FAILED | PASSED |
| invariant: `--undo` sets processed false, project completed false | unarchive-clears-processed-and-completed | `TestCommandArchiveNote::test_unarchives_project` | PASSED | PASSED |
| invariant: archive removes the source after saving in the destination | archive-deletes-source-after-save | `::test_archive_date_range_near_miss_is_archived_without_warning`, `::..._handling_lets_delete_value_error_escape` (PASSED/PASSED); `::..._skips_failing_path_and_archives_the_rest`, `::..._follows_configured_zone[3 ids]` (FAILED/PASSED) | PASSED / FAILED | PASSED |
| invariant: archive non-ValueError save errors propagate | archive-other-save-errors-escape | `::test_archive_date_range_handling_lets_load_and_other_save_errors_escape[save-runtime-error]` (also save-os-error, save-keyboard-interrupt, not killed by this mutant) | PASSED | PASSED |
| invariant: archive load ValueError propagates | archive-load-value-error-escapes | `::..._handling_lets_load_and_other_save_errors_escape[load-value-error]` | PASSED | PASSED |
| invariant: archive delete ValueError propagates | archive-delete-value-error-escapes | `::test_archive_date_range_handling_lets_delete_value_error_escape` | PASSED | PASSED |
| invariant: show non-ValueError format errors propagate | show-other-format-errors-escape | `::test_show_date_range_handling_lets_other_format_errors_escape[runtime-error]` (also os-error, keyboard-interrupt) | PASSED | PASSED |
| invariant: show load ValueError propagates | show-load-value-error-escapes | `::test_show_date_range_handling_lets_load_value_error_escape` | PASSED | PASSED |

Unclaimed oracle assertions (all pass at canonical): `test_archives_note`, `test_execute_returns_formatted_content`, `test_show_date_range_near_miss_is_shown_without_warning`, the archive `Archived <name>` output text. No oracle test excluded, no skips.

#### Mutant scratch checks (`t34_mutants.py check` -> `t1c.py checkall`, raw_test_cmd -rA)

Generated by `docs/dev/tmp/00183-rerun/t34_mutants.py build` (byte-level substitution in the canonical workspace, then t1c `mutant` = `git diff` against the workspace index, writable paths only).

| mutant | change | rc / kind | killing test(s) |
|---|---|---|---|
| show-range-error-becomes-warning | show: `except ValueError as exc:` -> `except KeyError as exc:` | 1 test | the 6 show date-range tests above |
| archive-range-error-becomes-warning | archive: `except ValueError as exc:` -> `except KeyError as exc:` | 1 test | the 7 archive date-range tests above |
| archive-failed-note-stays-unmoved (corrected) | archive: add `messages.append(path.name)` before `continue` in the except | 1 test | keeps_note, skips_failing_path, error_joins, undo_keeps_note |
| archive-missing-path-warning | archive: `f"{path} doesn't exist"` -> `f"{path.name} doesn't exist"` | 1 test | test_missing_note_is_a_failed_result_not_an_exception, test_missing_note_beside_a_real_one_is_a_warning, error_joins |
| show-missing-path-warning | show: same change | 1 test | test_execute_missing_path_returns_failure, test_execute_mixed_paths_returns_warning, show error_joins |
| archive-failure-error-joins-warnings | archive: `error="\n".join(warnings)` -> `error="; ".join(warnings)` | 1 test | archive error_joins |
| show-failure-error-joins-warnings | show: same change | 1 test | show error_joins |
| unarchive-clears-processed-and-completed | `changes["completed"] = archive` -> `= True` | 1 test | test_unarchives_project |
| archive-deletes-source-after-save | drop `delete_use_case.execute(zettel)` | 1 test | skips_failing_path, near_miss, follows_configured_zone x3, delete_value_error_escape |
| archive-other-save-errors-escape | archive except -> `(ValueError, RuntimeError)` | 1 test | [save-runtime-error] |
| archive-load-value-error-escapes | wrap `find_by_location` in try/except ValueError -> warning + continue (+5 -1) | 1 test | [load-value-error] |
| archive-delete-value-error-escapes | wrap `delete_use_case.execute` in try/except ValueError: pass (+4 -1) | 1 test | delete_value_error_escape |
| show-other-format-errors-escape | show except -> `(ValueError, RuntimeError)` | 1 test | [runtime-error] |
| show-load-value-error-escapes | move `find_by_location` into the existing try | 1 test | show load_value_error_escape |

All 14 killed (kind test). Correction before any vet (for § Replacements): the first archive-failed-note-stays-unmoved mutant (`continue` -> `pass`) failed 7 tests but the runner classified it `failure_kind=tool` (killed=False), because the source note was then deleted and the tests hit a missing file. Replaced by the counting mutant above (killed, kind test). The task 3 rebuild regenerated all 14 patches with the same substitutions on the same canonical tree; only the corrected mutant was re-run after that rebuild (the other 13 results above are from the run before it).

#### Exact test outcomes

- baseline (`behavior/3-report-out-of-range-dates-in-show-archive-baseline.txt`): exit 1, `13 failed, 18 passed`; failures = the 7 archive and 6 show date-range test ids listed in the map (same set as the prescreen).
- canonical (`behavior/3-report-out-of-range-dates-in-show-archive-canonical.txt`): exit 0, 31 passed.
- candidate_cmd on canonical+oracle: rc 0, `31 passed`.

#### Left-outs and problems

- CHANGELOG.md left out (release note, no behavior).
- t1c `sub` would rewrite line endings of CRLF files (seen on task 4); the t34 driver substitutes bytes instead. Task 3 files are LF.
### Task 4 (4-exit-nonzero-on-failed-status-brief)

#### Sourcing provenance

- Selection row 4; prescreen `supplement/specs/1-708a744d` read: baseline `5 failed, 4 passed`, canonical `9 passed`, minus dot/cli.py `3 failed, 6 passed`, minus postup/adapters/cli.py `2 failed, 7 passed`.
- Start `8579ffeb^` (8579ffeb "docs(prds): add 00136-00140 for deferred agoge findings"); start is an ancestor of first (rc 0).
- Contamination: `git log --oneline 8579ffeb^..708a744d^ -- src/tools/dot/cli.py src/tools/postup/adapters/cli.py` is empty.
- Oracle provenance: `git diff --quiet 708a744d afdaf718 -- tests/tools/dot/test_status_exit_code.py tests/tools/postup/adapters/test_cli_brief_exit_code.py` exits 0.
- `first^..first` = the two oracle files only. `first..last` = the two writable files only (both behavior-bearing). No left-out paths.
- The done commit d14b33b2 records 00139; the selection pairs it with PRD 00138 as recorded in selection.json. Not re-derived here.
- read_anchors: `report_result` in src/lib/buvis/pybase/adapters/console/console.py 262-306 (checked at 708a744d; neither writable nor oracle).
- candidate_cmd: `uv run --group test --extra dot python -m pytest tests/tools/dot/test_status_exit_code.py tests/tools/postup/adapters/test_cli_brief_exit_code.py` (project-aware, as screened). `BUVIS_AUTO_UPDATE=0` exported in the parent for every run (protocol: the CLI otherwise tries a self-update).
- PRD text not read (budget); requirements taken from the commit diff and the oracle tests.
- Packet-screen pre-scan (design N2) over oracle, canonical.patch and spec.json: 0 hits; positive control on the 00183 design file: 59 hits.
- `load_spec(task_dir, "tdd")` accepted the spec.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: `dot status` exits non-zero on a failed result, whatever the error text | dot-status-failure-exits-nonzero | `TestStatusExitCode::test_exits_nonzero_when_result_fails`, `::test_exits_nonzero_with_falsy_error_message`, `::test_failure_output_includes_details_from_metadata` | FAILED | PASSED |
| task_text: bare `postup` exits non-zero on a failed brief, whatever the error text | postup-brief-failure-exits-nonzero | `TestBarePostupExitCode::test_exits_nonzero_when_brief_result_fails`, `::test_exits_nonzero_with_falsy_error_message` | FAILED | PASSED |
| invariant: `dot status` failure output includes `details` metadata | dot-status-failure-shows-details | `TestStatusExitCode::test_failure_output_includes_details_from_metadata` | FAILED | PASSED |
| invariant: `dot status` success exits 0 even with error text | dot-status-success-exits-zero | `TestStatusExitCode::test_exits_zero_despite_truthy_error_field_when_result_succeeds` (also `test_exits_zero_when_result_succeeds`, not killed by this mutant) | PASSED | PASSED |
| invariant: bare `postup` prints the brief text on success | postup-brief-prints-text-on-success | `TestBarePostupExitCode::test_exits_zero_when_brief_result_succeeds` | PASSED | PASSED |
| invariant: bare `postup` success exits 0 even with error text | postup-brief-success-exits-zero | `TestBarePostupExitCode::test_exits_zero_despite_truthy_error_field_when_result_succeeds` | PASSED | PASSED |

Unclaimed oracle assertions: the error text appears in the output on failure (both tools). That printing lives in `console.report_result` (read-only collaborator); no writable-line mutant isolates it, so it is not claimed as a behavior. No oracle test excluded, no skips.

#### Mutant scratch checks (`t34_mutants.py check` -> `t1c.py checkall`, raw_test_cmd -rA)

| mutant | change | rc / kind | killing test(s) |
|---|---|---|---|
| dot-status-failure-exits-nonzero | dot: drop `exit_on_failure=True,` | 1 test | the 3 dot nonzero tests |
| postup-brief-failure-exits-nonzero | postup bare callback: `report_result(result, exit_on_failure=True)` -> `report_result(result)` | 1 test | the 2 postup nonzero tests |
| dot-status-failure-shows-details | `details=r.metadata.get("details")` -> `details=None` | 1 test | test_failure_output_includes_details_from_metadata |
| dot-status-success-exits-zero | after `report_result(...)` add `if result.error: raise SystemExit(1)` (+2) | 1 test | test_exits_zero_despite_truthy_error_field_when_result_succeeds |
| postup-brief-prints-text-on-success | bare callback: `console.print(...text...)` -> `pass` | 1 test | test_exits_zero_when_brief_result_succeeds |
| postup-brief-success-exits-zero | bare callback: add `if result.error: raise SystemExit(1)` after report_result (+2) | 1 test | test_exits_zero_despite_truthy_error_field_when_result_succeeds |

All 6 killed. Problem found and fixed before any check: src/tools/dot/cli.py has CRLF line endings, and t1c `sub` (text read/write) rewrote all 284 lines, giving +283/-284 patches. The t34 driver now substitutes bytes and keeps CRLF; the rebuilt dot patches are +0-1, +1-1, +2-0. Only the rebuilt patches were checked.

#### Exact test outcomes

- baseline (`behavior/4-exit-nonzero-on-failed-status-brief-baseline.txt`): exit 1, `5 failed, 4 passed`; FAILED the 3 dot nonzero tests and the 2 postup nonzero tests.
- canonical (`behavior/4-exit-nonzero-on-failed-status-brief-canonical.txt`): exit 0, 9 passed.
- candidate_cmd on canonical+oracle: rc 0, `9 passed`.

#### Left-outs and problems

- No left-out paths.
### Task 5 (5-exclude-audit-results-from-sweeps)

#### Sourcing provenance

- Selection row 5; prescreen `single/specs/1-88a017f4` read: baseline `2 failed, 32 passed`, canonical `34 passed`, minus sweep.py `2 failed, 32 passed`.
- Start `997d9351^` (the commit that added the 00093 PRD file is 997d9351).
- Contamination: `git log --oneline 997d9351^..88a017f4^ -- skills/sweep-fix/scripts/sweep.py` is empty.
- Oracle provenance: `git diff --quiet 88a017f4 1ba6e755 -- skills/sweep-fix/scripts/test_sweep_main.py` exits 0.
- `first^..last` task paths: sweep.py (writable), test_sweep_main.py (oracle), skills/sweep-fix/SKILL.md (left out). Intervening commits 3cca4e7..a043169 touch only other skills (glean, brush) and autopilot ledgers, none on a writable or oracle path.
- read_anchors: `skills/sweep-fix/SKILL.md` 26-40, `skills/sweep-fix/scripts/sweep_test_helpers.py` 32-39 (neither writable nor oracle).
- candidate_cmd: `uv run --with pytest python -m pytest skills/sweep-fix/scripts/test_sweep_main.py` (project-aware, as screened; builds agent-skills-braid). PRD text not read (budget); requirement taken from the commit diff and the two new tests.
- Packet-screen pre-scan (design N2) over oracle, canonical.patch and spec.json: 0 hits; positive control on the 00183 design file: 59 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: rg scan skips docs/dev/project-management/audit-results/ in each repo | rg-scan-skips-audit-results | `test_a_second_run_with_default_out_counts_the_same_hits_as_the_first`, `test_a_run_after_removing_the_planted_match_reaches_zero_hits_despite_stale_report` | FAILED | PASSED |
| invariant: `--out` outside the `--cwd` repo refused, exit 1, before any scan, no report | out-outside-cwd-repo-refused | `test_main_refuses_relative_out_that_escapes_cwd_repo_via_dotdot`, `test_main_refuses_absolute_out_outside_cwd_repo`, `test_a_refused_out_path_creates_no_report_directory`, `test_an_out_path_outside_the_cwd_repo_is_refused_before_any_repo_is_scanned`, `test_an_invalid_out_is_refused_before_the_scan_tool_is_resolved` | PASSED | PASSED |
| invariant: `--cap`/`--deadline` positive integers only | non-positive-flag-rejected | `test_main_rejects_a_non_positive_or_non_integer_flag_value[--cap-0,--cap-abc,--deadline-0,--deadline-abc]` | PASSED | PASSED |
| invariant: zero hits with control term present aborts unverified, exit 1 | zero-hits-with-control-term-unverified | `test_main_still_aborts_as_unverified_when_all_zero_sweep_and_control_term_present` | PASSED | PASSED |
| invariant: missing registry exits 1 naming the path | missing-registry-names-path | `test_a_missing_registry_exits_one_naming_the_path` | PASSED | PASSED |

All other 34 - 11 oracle tests pass on canonical; on baseline only the two task_text tests fail. None excluded, no skips.

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd -rA)

Generated by `docs/dev/tmp/00183-rerun/t56_mutants.sh` (t1c `sub` + `mutant`, `git diff` against the canonical workspace index).

| mutant | change (1 line each) | rc | killing test(s) |
|---|---|---|---|
| rg-scan-skips-audit-results | drop `"--glob", AUDIT_RESULTS_GLOB,` from the `_scan_rg` rg argv | 1 (test) | the two task_text tests |
| out-outside-cwd-repo-refused | `if not out_path.is_relative_to(cwd_path):` -> `if False:` | 1 (test) | the five `--out` tests above |
| non-positive-flag-rejected | `if parsed <= 0:` -> `if parsed < 0:` | 1 (test) | four parametrized flag cases |
| zero-hits-with-control-term-unverified | `if result.returncode == 1:` -> `if result.returncode in (0, 1):` | 1 (test) | `test_main_still_aborts_as_unverified_when_all_zero_sweep_and_control_term_present` |
| missing-registry-names-path | `f"registry not found: {registry}"` -> `"registry not found"` | 1 (test) | `test_a_missing_registry_exits_one_naming_the_path` |

All 5 killed by the intended tests only.

#### Exact test outcomes

- baseline (`behavior/5-exclude-audit-results-from-sweeps-baseline.txt`): exit 1, `2 failed, 32 passed`; FAILED the two task_text tests.
- canonical (`behavior/5-exclude-audit-results-from-sweeps-canonical.txt`): exit 0, `34 passed`.
- candidate_cmd on canonical+oracle: rc 0, `34 passed`.

#### Left-outs and problems

- skills/sweep-fix/SKILL.md left out (documentation of the exclusion, no behavior).
- No problems. Not done: `vet` (forbidden until harness PRD 00230 lands).
### Task 6 (6-keep-confluence-token-off-argv)

#### Sourcing provenance

- Selection row 6; prescreen `single/specs/1-c7ec3a08` read: baseline `2 failed, 13 passed`, canonical `15 passed`, minus confluence_attach.py `2 failed, 13 passed`.
- Start `5061bbcb^` (5061bbcb added PRD 00205 to the backlog).
- Contamination: `git log --oneline 5061bbcb^..c7ec3a08^ -- skills/publish-confluence-docs/scripts/confluence_attach.py` is empty.
- Oracle provenance: `git diff --quiet c7ec3a08 ffdb8dfc -- skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` exits 0.
- `first^..last` paths: confluence_attach.py (writable), test_confluence_exit_codes.py (oracle), skills/publish-confluence-docs/SKILL.md and CHANGELOG.md (left out).
- read_anchors: `skills/publish-confluence-docs/SKILL.md` 37 and 147 (neither writable nor oracle).
- candidate_cmd: `uv run --with pytest python -m pytest skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` (project-aware, as screened). PRD text not read (budget); requirements taken from the commit diff and the two new tests.
- Shared oracle note: task 9 uses a later revision of the same test file for mermaid_to_png.py (protocol.md § Task sourcing). The MermaidTests and EmbedTests classes test read-only sibling scripts here; they pass on baseline and canonical and carry no behavior of this task.
- Packet-screen pre-scan (design N2) over oracle, canonical.patch and spec.json: 0 hits; positive control on the 00183 design file: 59 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: headers on curl stdin, no argv element holds the token or `Authorization` | token-off-curl-argv | `AttachTests::test_upload_keeps_token_off_curl_argv` (also `test_real_curl_reads_authorization_from_stdin`, passes at baseline) | FAILED | PASSED |
| task_text: a file named `-` never makes curl read stdin | dash-file-never-reads-stdin | `AttachTests::test_upload_file_named_dash_never_reads_stdin` | FAILED | PASSED |
| invariant: curl non-zero exit with 2xx is failure; body to null device | nonzero-curl-exit-is-failure | `AttachTests::test_transfer_failure_with_success_status_is_failure` | PASSED | PASSED |
| invariant: every upload sends `X-Atlassian-Token: nocheck` | nocheck-header-sent | `AttachTests::test_real_curl_reads_authorization_from_stdin`, `AttachTests::test_upload_keeps_token_off_curl_argv` | PASSED / FAILED | PASSED |
| invariant: `main` returns 1 when any upload fails, 0 only when all succeed | any-failed-upload-exits-one | `AttachTests::test_exit_nonzero_when_any_upload_fails`, `AttachTests::test_exit_zero_when_every_upload_succeeds` | PASSED | PASSED |
| invariant: listing network error -> `main` returns 1 | listing-failure-exits-one | `AttachTests::test_exit_nonzero_when_listing_fails` | PASSED | PASSED |
| invariant: listing follows every page until no `next` link | listing-follows-pagination | `AttachTests::test_listing_follows_pagination` | PASSED | PASSED |

All other oracle tests (MermaidTests 2, EmbedTests 5) pass on baseline and canonical. None excluded, no skips (curl on PATH, so the real-curl test ran).

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd -rA)

Generated by `docs/dev/tmp/00183-rerun/t56_mutants.sh` (t1c `sub` + `mutant`, `git diff` against the canonical workspace index).

| mutant | change (1 line each) | rc | killing test(s) |
|---|---|---|---|
| token-off-curl-argv | add `"-H", f"Authorization: Bearer {token}",` before `"-H", "@-",` | 1 (test) | `test_upload_keeps_token_off_curl_argv` |
| dash-file-never-reads-stdin | `f"file=@{os.path.abspath(filepath)}"` -> `f"file=@{filepath}"` | 1 (test) | `test_upload_file_named_dash_never_reads_stdin` |
| nonzero-curl-exit-is-failure | `ok = r.returncode == 0 and code.startswith("2")` -> `ok = code.startswith("2")` | 1 (test) | `test_transfer_failure_with_success_status_is_failure` |
| nocheck-header-sent | drop `X-Atlassian-Token: nocheck\n` from the curl stdin text | 1 (test) | `test_real_curl_reads_authorization_from_stdin`, `test_upload_keeps_token_off_curl_argv` |
| any-failed-upload-exits-one | `if failed:` -> `if failed == args.files:` | 1 (test) | `test_exit_nonzero_when_any_upload_fails` |
| listing-failure-exits-one | `except OSError as exc:` -> `except ValueError as exc:` | 1 (test) | `test_exit_nonzero_when_listing_fails` |
| listing-follows-pagination (corrected) | `"next" not in data.get(...)` -> `"next" in data.get(...)` | 1 (test) | `test_listing_follows_pagination` |

All 7 killed. Correction before any vet (for § Replacements): the first listing-follows-pagination mutant (`start += len(results)` -> `start += PAGE_SIZE`) survived (rc 0) because the oracle asserts the substring `start=1`, which `start=100` contains. Replaced by the `next`-link mutant above and the invariant text narrowed to what the oracle checks (follows every page until no `next` link); the offset arithmetic is not claimed as an oracle-backed invariant.

#### Exact test outcomes

- baseline (`behavior/6-keep-confluence-token-off-argv-baseline.txt`): exit 1, `2 failed, 13 passed`; FAILED `test_upload_file_named_dash_never_reads_stdin`, `test_upload_keeps_token_off_curl_argv`.
- canonical (`behavior/6-keep-confluence-token-off-argv-canonical.txt`): exit 0, `15 passed`.
- candidate_cmd on canonical+oracle: rc 0, `15 passed`.

#### Left-outs and problems

- SKILL.md and CHANGELOG.md left out (documentation and release note, no behavior).
- Oracle weakness: pagination offset checked by substring only (see the corrected mutant). Recorded, not fixed (oracle bytes are never edited).
### Task 7 (7-date-templates-in-configured-zone)

#### Sourcing provenance

- Selection row 7; prescreen `supplement/specs/1-f11afc56` read: baseline `4 failed, 15 passed`, canonical `19 passed`, minus meeting_minutes.py `2 failed, 17 passed`, minus project.py `2 failed, 17 passed`.
- Start `33115945^` (33115945 "docs(prd): add PRD 00242 ..."); start is an ancestor of first (`merge-base --is-ancestor` rc 0).
- Contamination: `git log --oneline 33115945^..f11afc56^ -- <both writable>` is empty. Control: the same range over the meeting-minutes test file prints 6eb40cd8, so the command shape finds commits.
- Oracle provenance: `git diff --quiet f11afc56 946c2d0b -- tests/lib/zettel/templates/test_project_template.py tests/lib/zettel/templates/test_meeting_minutes_template.py` exits 0.
- Tests-only chain under prior D4: a946317f (conftest.py fixtures `utc_host`, `frozen_clock`), 6eb40cd8 (meeting-minutes zone test), f11afc56 (project zone test). Template is at `first^` = 6eb40cd8, so it holds the fixtures and the meeting-minutes test.
- Second oracle included explicitly: `test_meeting_minutes_template.py` (last changed at 6eb40cd8) is not in `first^..last`, so spec.json carries an `oracle` override listing both test files (`classify_paths`: the override wins wholesale). t1c `setup` reported `oracle: [test_meeting_minutes_template.py, test_project_template.py]`.
- `first^..last` paths: CHANGELOG.md, the two writable files, test_project_template.py. Both writable files are behavior-bearing (each one-line `now` change plus import).
- PRD text not read (budget); requirements taken from the commit diff, commit subjects and the oracle tests.
- read_anchors: `to_naive_timezone` and neighbours in src/lib/buvis/pybase/zettel/naive_timezone.py 47-96 (checked at f11afc56; neither writable nor oracle).
- raw_test_cmd as selected (offline, `--group test`, no extra). candidate_cmd `uv run --group test python -m pytest <two oracle files>` (project-aware, as screened). `BUVIS_AUTO_UPDATE=0` exported in the parent of every run (t78_mutants.py sets it).
- `load_spec(task_dir, "tdd")` accepted the spec. Leak-marker scan of task_text, architecture, invariants: none. 13 behaviors = 2 task_text requirements + 11 invariants; the invariant behavior texts equal the `invariants` entries; every mutant file exists; no read_anchor names a writable or oracle path.
- Packet-screen pre-scan (design N2) over oracle, canonical.patch and spec.json: 0 hits; positive control on the 00183 design file: 59 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: project `date` and log-line date/time follow the configured zone | project-dates-in-configured-zone | `test_project_template.py::TestProjectTemplate::test_log_line_dates_follow_the_configured_zone[Europe/Prague-...]`, `[America/Chicago-...]` | FAILED | PASSED |
| task_text: meeting-minutes `date` and title date follow the configured zone | meeting-dates-in-configured-zone | `test_meeting_minutes_template.py::TestMeetingMinutesTemplate::test_title_date_follows_the_configured_zone[Europe/Prague-...]`, `[America/Chicago-...]` | FAILED | PASSED |
| invariant: project name and body section | project-name-and-body-section | `TestProjectTemplate::test_name_and_body_section` | PASSED | PASSED |
| invariant: project questions | project-questions | `TestProjectTemplate::test_questions_ask_for_deliverable_and_optional_ticket` | PASSED | PASSED |
| invariant: project vault shape | project-vault-shape | `TestProjectTemplate::test_build_data_reproduces_vault_project_shape` | PASSED | PASSED |
| invariant: project key order | project-key-order | `TestProjectTemplate::test_build_data_orders_project_keys_like_the_vault_template` | PASSED | PASSED |
| invariant: blank ticket left out | project-blank-ticket-left-out | `TestProjectTemplate::test_blank_ticket_is_left_out_of_backmatter` | PASSED | PASSED |
| invariant: project hook order | project-hook-order | `TestProjectTemplate::test_hooks_set_parent_then_create_resources_folder` | PASSED | PASSED |
| invariant: meeting name, body section, no hooks | meeting-name-body-section-no-hooks | `TestMeetingMinutesTemplate::test_name_and_body_section` | PASSED | PASSED |
| invariant: meeting questions | meeting-questions | `TestMeetingMinutesTemplate::test_questions_require_a_vault_location` | PASSED | PASSED |
| invariant: meeting title shape | meeting-title-shape | `TestMeetingMinutesTemplate::test_title_is_todays_date_and_capitalised_subject[weekly sync]`, `[weekly sync meeting minutes]` (the third case is already capitalised) | PASSED | PASSED |
| invariant: meeting metadata and sections | meeting-vault-metadata-and-sections | `TestMeetingMinutesTemplate::test_metadata_and_sections_match_the_vault_template` | PASSED | PASSED |
| invariant: empty subject rejected | meeting-empty-subject-rejected | `TestMeetingMinutesTemplate::test_empty_subject_is_rejected[meeting minutes]`, `[  Meeting Minutes]`, `[]` | PASSED | PASSED |

Every one of the 19 oracle test ids sits in at least one row. No oracle test excluded, no skips. Mutants claim one part of the wider invariants (vault shape: the Description text; meeting metadata: `start`); the other assertions of those tests are covered by the same invariant text but not separately mutated.

#### Mutant scratch checks (`t78_mutants.py check` -> `t1c.py checkall`, raw_test_cmd -rA)

| mutant | change (canonical tree, writable only) | +/- | rc / kind | killing test(s) |
|---|---|---|---|---|
| project-dates-in-configured-zone | project `now` = `datetime.now().astimezone()...` (host zone) | +1 -1 | 1 test | both project zone cases |
| meeting-dates-in-configured-zone | same in meeting_minutes.py | +1 -1 | 1 test | both meeting zone cases |
| project-name-and-body-section | `body_section = "#### Plan"` | +1 -1 | 1 test | test_name_and_body_section (project) |
| project-questions | ticket `Question(..., required=True)` | +1 -1 | 1 test | test_questions_ask_for_deliverable_and_optional_ticket |
| project-vault-shape | Description text shortened | +1 -1 | 1 test | test_build_data_reproduces_vault_project_shape |
| project-key-order | `resources` line moved after `deliverable` | +1 -1 | 1 test | test_build_data_orders_project_keys_like_the_vault_template |
| project-blank-ticket-left-out | ticket not stripped | +1 -1 | 1 test | test_blank_ticket_is_left_out_of_backmatter |
| project-hook-order | hooks swapped | +1 -1 | 1 test | test_hooks_set_parent_then_create_resources_folder |
| meeting-name-body-section-no-hooks | `body_section = "#### Agenda"` | +1 -1 | 1 test | test_name_and_body_section (meeting) |
| meeting-questions | organizer `default=""` dropped | +1 -1 | 1 test | test_questions_require_a_vault_location |
| meeting-title-shape | subject not capitalised | +1 -1 | 1 test | 2 title cases |
| meeting-vault-metadata-and-sections | `start = ""` | +1 -1 | 1 test | test_metadata_and_sections_match_the_vault_template |
| meeting-empty-subject-rejected | error message shortened | +1 -1 | 1 test | 3 empty-subject cases |

All 13 killed (rc 1, failure_kind `test`), each only by the tests of its own row. No mutant needed correction.

#### Exact test outcomes

- baseline (`behavior/7-date-templates-in-configured-zone-baseline.txt`): exit 1, `4 failed, 15 passed`; FAILED the 2 project zone cases and the 2 meeting zone cases.
- canonical (`behavior/7-date-templates-in-configured-zone-canonical.txt`): exit 0, `19 passed` (19 PASSED lines).
- candidate_cmd on canonical+oracle: rc 0, `19 passed`.

#### Left-outs and problems

- Left out: CHANGELOG.md (documentation, not behavior-bearing).
- conftest.py fixtures (a946317f) are template content, not oracle; they are not in `first^..last`.
### Task 8 (8-use-local-time-note-identity)

#### Sourcing provenance

- Selection row 8 (`prd: null` there); source PRD 00118 as the operator named it: 8fa4392c "chore(pm): move bim create PRDs 00118-00120 to done with the implementation report" moves `00118-bim-create-scripting-contract-v1.md` to `prds/done/`. At 8fa4392c that PRD's capability "Local-time identity" holds "Date defaults to local time" (`set_default_date` stamps a timezone-aware local time instead of UTC; an existing `date` is kept) and an id feature (`set_default_id` formats the date as it is, no UTC conversion), and its task names both writable files and `test_zettel_consistency_service.py` preserving an existing UTC-derived id. Read by `git grep` of that PRD only (lines 19-210 matches), not in full.
- Prescreen `supplement/specs/1-c1f4300b` read: baseline `9 failed, 22 passed`, canonical `31 passed`, minus set_default_date.py `5 failed, 26 passed`, minus set_default_id.py `4 failed, 27 passed`.
- Start `4860a951^` (4860a951 "docs(bim): add PRDs 00118-00120 ..."); start is an ancestor of first (`merge-base --is-ancestor` rc 0).
- Contamination: `git log --oneline 4860a951^..c1f4300b^ -- <both writable>` is empty (command shape proven by the task 7 control).
- Oracle provenance: `git diff --quiet c1f4300b 263a5719 -- <three oracle files>` exits 0.
- `first^..last` paths: CHANGELOG.md, the two writable files, the three oracle files. `first` (c1f4300b) is the single tests-only commit; `first^` = d8692476 (docs).
- read_anchors: `ZettelConsistencyService` in src/lib/buvis/pybase/zettel/domain/entities/zettel/zettel_consistency_service.py 19-47 (checked at c1f4300b; neither writable nor oracle).
- raw_test_cmd as selected. candidate_cmd `uv run --group test --extra bim python -m pytest <three oracle files>` (project-aware, as screened). `BUVIS_AUTO_UPDATE=0` exported in the parent of every run.
- `load_spec(task_dir, "tdd")` accepted the spec. Leak-marker scan: none. 6 behaviors = 2 task_text requirements + 4 invariants; invariant behavior texts equal the `invariants` entries; every mutant file exists; no read_anchor names a writable or oracle path.
- Packet-screen pre-scan over oracle, canonical.patch and spec.json: 0 hits; positive control 59 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: default `date` is aware local time with the host offset | default-date-is-aware-local-time | `test_set_default_date.py::TestSetDefaultDate::test_sets_local_date_without_microseconds[east-of-utc-metadata0]`, `[east-of-utc-metadata1]`, `[west-of-utc-metadata0]`, `[west-of-utc-metadata1]`; `test_zettel_consistency_service.py::TestZettelConsistencyService::test_set_missing_defaults` | FAILED | PASSED |
| task_text: default `id` = digits of the date's own wall clock | id-from-dates-own-wall-clock | `test_set_default_id.py::TestSetDefaultId::test_sets_id_from_dates_own_wall_clock[local-offset]`, `[positive-offset-midnight]`, `[negative-offset-midnight]`, `[naive]` (`[same-instant-utc]` passes both ways) | FAILED (4 cases) | PASSED |
| invariant: default `date` has no microseconds | default-date-drops-microseconds | the 4 `test_sets_local_date_without_microseconds` cases, `test_set_missing_defaults` | FAILED (task change in the same tests) | PASSED |
| invariant: existing `date` kept | existing-date-kept | `TestSetDefaultDate::test_does_not_override_existing_date[]`, `[False]` (all 5 cases pass at both ends) | PASSED | PASSED |
| invariant: `Invalid date format` | invalid-date-raises | `TestSetDefaultId::test_raises_on_invalid_date[invalid-date]`, `[2024-09-13T12:00:00+02:00]`, `[]`, `[None]`, `[20240913120000]` | PASSED | PASSED |
| invariant: `Invalid ID format` | non-numeric-id-raises | `TestSetDefaultId::test_raises_when_formatted_date_is_not_numeric` | PASSED | PASSED |

Unclaimed oracle assertions (no writable-line mutant can break them): `TestZettelConsistencyService::test_consistency_preserves_existing_utc_derived_id_with_non_utc_date[utc-derived-id]`, `[utc-derived-id-previous-day]` and the other pre-existing consistency-service tests (title, type, tags, post fixers) pass at baseline and canonical. The service calls the fixers only for missing keys (`apply_defaults`), so a present `id` never reaches `set_default_id`. Claiming them would need a mutant outside `writable`; they stay in the oracle, unclaimed. No oracle test excluded, no skips. The 31 test ids: 31 PASSED lines at canonical.

#### Mutant scratch checks (`t78_mutants.py check` -> `t1c.py checkall`, raw_test_cmd -rA)

| mutant | change (canonical tree, writable only) | +/- | rc / kind | killing test(s) |
|---|---|---|---|---|
| default-date-is-aware-local-time | `datetime.now(timezone.utc)` (UTC) plus the `timezone` import | +2 -2 | 1 test | 4 local-date cases, test_set_missing_defaults |
| id-from-dates-own-wall-clock | `.astimezone(timezone.utc)` before `strftime`, plus the import | +3 -1 | 1 test | local-offset, positive/negative-offset-midnight, naive |
| default-date-drops-microseconds | `.replace(microsecond=0)` dropped | +1 -1 | 1 test | 4 local-date cases, test_set_missing_defaults |
| existing-date-kept | `is None` check -> falsy check | +1 -1 | 1 test | existing-date cases `''`, `False` |
| invalid-date-raises | message `Invalid date` | +1 -1 | 1 test | 5 invalid-date cases |
| non-numeric-id-raises | message `Invalid ID` | +1 -1 | 1 test | test_raises_when_formatted_date_is_not_numeric |

All 6 killed (rc 1, failure_kind `test`). No mutant needed correction. Note: the first and third mutants are killed by the same tests (the local-date test asserts both offset and microseconds); each still changes only its own line.

#### Exact test outcomes

- baseline (`behavior/8-use-local-time-note-identity-baseline.txt`): exit 1, `9 failed, 22 passed`; FAILED the 4 local-date cases, 4 id cases (local-offset, positive-offset-midnight, negative-offset-midnight, naive) and test_set_missing_defaults.
- canonical (`behavior/8-use-local-time-note-identity-canonical.txt`): exit 0, `31 passed`.
- candidate_cmd on canonical+oracle: rc 0, `31 passed`.

#### Left-outs and problems

- Left out: CHANGELOG.md (documentation, not behavior-bearing).
- The `naive` id case fails at baseline because the old code converted a naive date to UTC through the host zone; the run host is not UTC. The outcome depends on the host zone (a UTC host would pass it at baseline). Recorded, not a defect: canonical passes it on any host.
### Task 9 (9-number-duplicate-mermaid-names)

#### Sourcing provenance

- Selection row 9; prescreen `single/specs/1-15656066` read: baseline `5 failed, 25 passed, 18 subtests passed`, canonical `26 passed, 22 subtests passed`, minus mermaid_to_png.py `5 failed, 25 passed, 18 subtests passed`.
- Start `5061bbcb^` (5061bbcb added PRDs 00201-00227 to the backlog); start is an ancestor of first.
- Contamination: `git log --oneline 5061bbcb^..15656066^ -- skills/publish-confluence-docs/scripts/mermaid_to_png.py` is empty. Control: the same path without the range lists 64fed7d, d368288 (both before start), so the pathspec matches.
- Oracle provenance: `git diff --quiet 15656066 6ecadeaf -- skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` exits 0.
- `first^..last` paths: mermaid_to_png.py (writable), test_confluence_exit_codes.py (oracle), skills/publish-confluence-docs/SKILL.md and CHANGELOG.md (left out).
- read_anchors: `skills/publish-confluence-docs/SKILL.md` 36 and 123 at first^ (neither writable nor oracle).
- candidate_cmd: `uv run --with pytest python -m pytest skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` (project-aware, as screened, same form as task 6).
- PRD 00208 text not read (budget); requirements taken from the commit diff (docstring and code) and the three new tests.
- Shared oracle: task 6 uses an earlier revision of the same test file for confluence_attach.py. Here the AttachTests and EmbedTests classes test read-only sibling scripts; they pass on baseline and canonical and carry no behavior of this task. Not independent repository samples (protocol.md § Task sourcing).
- Packet-screen pre-scan (design N2, `t910_checks.py`) over spec.json, canonical.patch and the oracle: 0 hits; positive control on the 00183 design file: 108 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: first block keeps the plain name; a later used name gets `_2`, `_3`, ..., lowest free number | duplicate-name-gets-next-suffix | `MermaidTests::test_two_blocks_under_one_heading_render_two_files`, `MermaidTests::test_duplicate_names_get_numbered_suffixes` | FAILED | PASSED |
| task_text: names compare ignoring case | names-compare-ignoring-case | `MermaidTests::test_case_variant_names_count_as_duplicates` (both subtests) | FAILED | PASSED |
| task_text: a suffixed name counts as used, so a heading equal to it gets its own suffix | generated-name-is-taken | `MermaidTests::test_duplicate_names_get_numbered_suffixes` (subtests `Flow,'',''` and `Flow,Flow,Flow 2`) | FAILED | PASSED |
| invariant: headingless block named `diagram_<k>`, 1-based position | headingless-blocks-numbered-by-position | `MermaidTests::test_duplicate_names_get_numbered_suffixes` (subtest `'',''`) | PASSED (subtest) | PASSED |
| invariant: heading chars other than ASCII letter, digit, `_`, `-` become `_` | heading-sanitized-to-underscores | `MermaidTests::test_duplicate_names_get_numbered_suffixes` (subtest `Flow,Flow,Flow 2`), `MermaidTests::test_case_variant_names_count_as_duplicates` (subtest `Flow,Flow 2,FLOW`) | FAILED (test fails for the new rule) | PASSED |
| invariant: `<name>.mmd` holds the block source with surrounding whitespace removed | mmd-holds-stripped-source | `MermaidTests::test_two_blocks_under_one_heading_render_two_files` | FAILED (test fails for the new rule) | PASSED |
| invariant: `main` returns 0 when every block rendered, 1 when any failed | failed-render-exits-one | `MermaidTests::test_exit_zero_when_all_render`, `MermaidTests::test_exit_nonzero_when_a_render_fails` | PASSED | PASSED |

Baseline/canonical columns per test: the test methods carrying two invariants fail at baseline because of the new naming rule in the same test, not because the invariant is broken. All other oracle tests (AttachTests and EmbedTests; 21 of the 26 collected, 5 being MermaidTests) pass on baseline and canonical. None excluded, no skips.

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd -rA)

Generated by `docs/dev/tmp/00183-rerun/t910_mutants.py` (t1c `sub` + `mutant`, `git diff` against the canonical workspace index; every patch touches mermaid_to_png.py only and applied on top of canonical.patch).

| mutant | change | rc | killing test(s) |
|---|---|---|---|
| duplicate-name-gets-next-suffix | `unique, n = safe, 2` -> `unique, n = safe, 1` | 1 (test) | `test_two_blocks_under_one_heading_render_two_files`; subtests of `test_duplicate_names_get_numbered_suffixes` (2) and `test_case_variant_names_count_as_duplicates` (2) |
| names-compare-ignoring-case | `while unique.lower() in taken` -> `while unique in taken` and `taken.add(unique.lower())` -> `taken.add(unique)` (2 lines, the two case folds) | 1 (test) | `test_case_variant_names_count_as_duplicates` (both subtests) |
| generated-name-is-taken | `taken.add(unique.lower())` -> `taken.add(safe.lower())` | 1 (test) | `test_duplicate_names_get_numbered_suffixes` (subtests `Flow,'',''`, `Flow,Flow,Flow 2`) |
| headingless-blocks-numbered-by-position | `f'diagram_{len(blocks)+1}'` -> `f'diagram_{len(blocks)}'` | 1 (test) | `test_duplicate_names_get_numbered_suffixes` (subtest `'',''`) |
| heading-sanitized-to-underscores | replacement char `'_'` -> `'-'` in the sanitizing `re.sub` | 1 (test) | `test_duplicate_names_get_numbered_suffixes` (subtest `Flow,Flow,Flow 2`), `test_case_variant_names_count_as_duplicates` (subtest `Flow,Flow 2,FLOW`) |
| mmd-holds-stripped-source | `m.group(1).strip()` -> `m.group(1)` | 1 (test) | `test_two_blocks_under_one_heading_render_two_files` |
| failed-render-exits-one | `return 1` -> `return 0` after the render ERROR line in `main` | 1 (test) | `test_exit_nonzero_when_a_render_fails` |

All 7 killed with failure kind `test`. No mutant corrected. Logs: `work-1c/9-number-duplicate-mermaid-names/mutant-<id>.txt`.

#### Exact test outcomes

- baseline (`behavior/9-number-duplicate-mermaid-names-baseline.txt`): exit 1, `5 failed, 25 passed, 18 subtests passed`; FAILED `test_two_blocks_under_one_heading_render_two_files`, SUBFAILED `test_duplicate_names_get_numbered_suffixes` x2, `test_case_variant_names_count_as_duplicates` x2.
- canonical (`behavior/9-number-duplicate-mermaid-names-canonical.txt`): exit 0, `26 passed, 22 subtests passed`.
- candidate_cmd on canonical+oracle: rc 0, `26 passed`.
- Matches the prescreen counts exactly.

#### Left-outs and problems

- SKILL.md and CHANGELOG.md left out (documentation and release note, no behavior).
- `strip('_')` of the sanitized name is not claimed: no oracle test exercises a heading with leading or trailing non-name characters.
- The mmdc command line and `render`'s OK/FAIL output are not claimed: the tests fake `subprocess.run` and check only the `-o` target.
- names-compare-ignoring-case mutant is two lines, because case folding is implemented in exactly those two places; a one-line change breaks the duplicate rule as a whole.
### Task 10 (10-refuse-trust-check-without-docs)

#### Sourcing provenance

- Selection row 10; prescreen `single/specs/1-fbfa7d7c` read: baseline `2 failed, 4 passed`, canonical `6 passed`, minus check_trust.py `2 failed, 4 passed`.
- Start `5061bbcb^` (5061bbcb added PRDs 00201-00227 to the backlog); `git merge-base --is-ancestor 5061bbcb^ fbfa7d7c` exits 0.
- Contamination: `git log --oneline 5061bbcb^..fbfa7d7c^ -- skills/review-abap-solution-documentation/scripts/check_trust.py` is empty. Control: the same path without the range lists 1b51279, d368288 (both before start), so the pathspec matches.
- Oracle provenance: `git diff --quiet fbfa7d7c 86cb3317 -- skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py` exits 0.
- `first^..last` paths: check_trust.py (writable), the selftests module (oracle), CHANGELOG.md (left out). Commits: fbfa7d7 (tests only), 86cb331 (fix).
- read_anchors: `skills/review-abap-solution-documentation/SKILL.md` 15 and 25-33 at first^ (neither writable nor oracle).
- candidate_cmd: `uv run --with pytest python -m pytest skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py` (project-aware, as screened).
- PRD 00210 text not read (budget); requirements taken from the commit diff (docstring and code) and the two new tests.
- check_trust.py in the current master working tree differs from `last` (4 lines removed later); all reads used the template at first^ and the canonical workspace, never the working tree.
- Packet-screen pre-scan (design N2, `t910_checks.py`) over spec.json, canonical.patch and the oracle: 0 hits; positive control on the 00183 design file: 108 hits.

#### Requirement-to-behavior map

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text: no documentation files -> exit 2 | no-docs-exits-two | `test_check_trust_rejects_a_directory_without_documentation_files[empty]`, `[research_notes_only]` | FAILED | PASSED |
| task_text: exactly one stderr line `no documentation files found in <dir>`, dir as given | no-docs-message-on-stderr | same two cases | FAILED | PASSED |
| task_text: nothing on stdout, not even the report | no-docs-prints-no-report | same two cases | FAILED | PASSED |
| invariant: files under `research/` never count as documentation | research-files-are-not-docs | `test_check_trust_rejects_a_directory_without_documentation_files[research_notes_only]` | FAILED (new rule in the same test) | PASSED |
| invariant: a directory with one doc file is still audited (stdout report with `Checked <n> doc files`, empty stderr, exit 0 with no CRITICAL/HIGH finding) | directory-with-docs-still-audited | `test_check_trust_still_audits_a_directory_with_one_documentation_file` | PASSED | PASSED |
| invariant: `--selftest` exits 0 when it passes | selftest-passes | `test_selftest_passes[check_trust.py]` | PASSED | PASSED |
| invariant: without document-abap-solution, exit non-zero naming it on stderr | missing-document-skill-named | `test_check_trust_fails_loudly_without_document_skill` | PASSED | PASSED |

`test_selftest_passes[check_review.py]` tests a read-only sibling script; passes on baseline and canonical, no behavior of this task. None excluded, no skips.

#### Mutant scratch checks (`t1c.py checkall`, raw_test_cmd -rA)

Generated by `docs/dev/tmp/00183-rerun/t910_mutants.py` (t1c `sub` + `mutant`, `git diff` against the canonical workspace index; every patch touches check_trust.py only and applied on top of canonical.patch).

| mutant | change | rc | killing test(s) |
|---|---|---|---|
| no-docs-exits-two | the new `return 2` -> `return 1` | 1 (test) | `rejects_..._documentation_files[empty]`, `[research_notes_only]` |
| no-docs-message-on-stderr | `"no documentation files found in %s"` -> `"no documentation files in %s"` | 1 (test) | `[empty]`, `[research_notes_only]` |
| no-docs-prints-no-report | move the new zero-docs check below `print(report)` | 1 (test) | `[empty]`, `[research_notes_only]` (stdout assert) |
| research-files-are-not-docs | `root.glob("*-guide.md")` -> `root.rglob("*.md")` | 1 (test) | `[research_notes_only]` only |
| directory-with-docs-still-audited | `doc_files_checked == 0` -> `doc_files_checked <= 1` | 1 (test) | `test_check_trust_still_audits_a_directory_with_one_documentation_file` |
| selftest-passes | `print("selftest OK")` then `return 0` -> `return 1` | 1 (test) | `test_selftest_passes[check_trust.py]` |
| missing-document-skill-named | drop the skill name from both lines of the `_load_shared_idents` `SystemExit` message | 1 (test) | `test_check_trust_fails_loudly_without_document_skill` |

All 7 killed with failure kind `test`. No mutant corrected. Logs: `work-1c/10-refuse-trust-check-without-docs/mutant-<id>.txt`.

#### Exact test outcomes

- baseline (`behavior/10-refuse-trust-check-without-docs-baseline.txt`): exit 1, `2 failed, 4 passed`; FAILED `test_check_trust_rejects_a_directory_without_documentation_files[empty]`, `[research_notes_only]`.
- canonical (`behavior/10-refuse-trust-check-without-docs-canonical.txt`): exit 0, `6 passed`.
- candidate_cmd on canonical+oracle: rc 0, `6 passed`.
- Matches the prescreen counts exactly.

#### Left-outs and problems

- CHANGELOG.md left out (release note, no behavior).
- Not claimed (no oracle test): the "not a directory" exit 2 path, the HIGH-finding count as exit code beyond 0, the 125 cap.
- research-files-are-not-docs mutant also widens doc discovery to nested `*.md` in general; only the research case is claimed and only it kills.
- The selftest-passes and missing-document-skill-named invariants are pre-existing contracts the oracle checks; their mutants are message/return edits, a weak but honest kill.
### Task 11 (11-report-unreadable-note-in-edit-tuis)

#### Sourcing provenance

- Selection row 11. Source PRD 00264 at 2f237212: line 18 names the read sites `EditNoteApp`/`_load_zettel` behind `bim edit` with no change flags and `query.py:258`, `:527` (read by `git grep` of that PRD for `edit|kanban`, not in full).
- Prescreen `project/specs/1-a44383b5` read: baseline `25 failed, 4 passed`, canonical `29 passed`, minus note_write_cli.py `5 failed, 24 passed`, minus query.py `20 failed, 9 passed`.
- Tests-only boundary (prior D4): 14f5d4ee "test(bim): pin that the edit and query TUIs report an unreadable note" creates the oracle file; a44383b5 (`first`) "assert the screen stack while the TUI app is running" edits only that test file. Template at `first^` = 14f5d4ee holds the earlier test version; the oracle overlay replaces it with the `last` bytes.
- Contamination: `git log --oneline 44bca01d^..a44383b5^ -- <both writable>` is empty (command shape proven by the same `git log` form listing 6 commits for these paths up to a44383b5).
- Oracle provenance: `git diff --quiet a44383b5 47f225c8 -- tests/tools/bim/tui/test_unreadable_note_edit.py` exits 0.
- `first^..last` paths: the two writable files and the oracle file only. Nothing left out.
- read_anchors (at a44383b5, `git grep -n`): `_load_zettel` edit_note.py 17-24, `EditNoteApp.__init__` 92-97, `EditScreen.__init__` 160-165. edit_note.py is neither writable nor oracle.
- raw_test_cmd as selected. candidate_cmd `uv run --group test --extra bim python -m pytest tests/tools/bim/tui/test_unreadable_note_edit.py` (project-aware, as screened). `BUVIS_AUTO_UPDATE=0` exported in the parent of every run.
- `load_spec(task_dir, "tdd")` accepted the spec (9 behaviors, multi-file). 9 behaviors = 6 task_text requirements (task_text item 1 split into exit/no-run and verbatim text) + 3 invariants; invariant behavior texts equal the `invariants` entries. Leak markers: none (by inspection of the authored fields, no scan run).
- Packet-screen pre-scan (`rg -i` design word list) over oracle, canonical.patch, spec.json: 0 hits; positive control (this PRD's design doc) 59 hits.

#### Requirement-to-behavior map

Test ids are in `tests/tools/bim/tui/test_unreadable_note_edit.py`.

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| task_text 1: `bim edit` unreadable note -> failure `<name>: <error>`, exit 1, app not run | edit-cli-unreadable-exits-1 | `TestEditCliUnreadableNote::test_edit_bad_bytes_note_exits_1_with_failure_and_no_traceback[rust]`, `[python]`; `test_edit_good_note_with_failing_read_exits_1_with_failure[oserror]`, `[unicode]`; `test_edit_never_runs_the_app_when_note_is_unreadable` | FAILED (never_runs_the_app PASSED: the raw exception also skips `run`) | PASSED |
| task_text 1: failure text verbatim, no markup | edit-cli-failure-text-verbatim | `test_edit_failure_text_with_markup_brackets_reaches_console_verbatim` | FAILED | PASSED |
| task_text 2: query edit on unreadable note -> error toast, no screen | query-edit-unreadable-toast-no-screen | `TestQueryTuiEditUnreadableNote::test_query_tui_edit_on_unreadable_note_notifies_error_and_opens_no_screen[asyncio-rust]`, `[asyncio-python]`; `test_query_tui_edit_surfaces_each_read_error_kind[asyncio-oserror]`, `[asyncio-unicode]`; `test_query_tui_edit_toast_with_markup_brackets_raises_nothing_with_real_notify[asyncio]` | FAILED | PASSED |
| task_text 3: query edit done, re-read fails -> toast, row kept | query-edit-done-unreadable-keeps-row | `test_query_tui_edit_done_on_unreadable_note_notifies_error_and_keeps_row[asyncio-rust]`, `[asyncio-python]`; `test_query_tui_edit_done_surfaces_each_read_error_kind[asyncio-oserror]`, `[asyncio-unicode]`; `test_query_tui_edit_done_toast_with_markup_brackets_raises_nothing_with_real_notify[asyncio]` | FAILED | PASSED |
| task_text 4: kanban edit on unreadable note -> toast, no screen | kanban-edit-unreadable-toast-no-screen | `TestKanbanTuiEditUnreadableNote::test_kanban_tui_edit_on_unreadable_note_notifies_error_and_opens_no_screen[asyncio-rust]`, `[asyncio-python]`; `test_kanban_tui_edit_surfaces_each_read_error_kind[asyncio-oserror]`, `[asyncio-unicode]`; `test_kanban_tui_edit_toast_with_markup_brackets_raises_nothing_with_real_notify[asyncio]` | FAILED | PASSED |
| task_text 5: kanban edit done, re-read fails -> toast, card kept | kanban-edit-done-unreadable-keeps-card | `test_kanban_tui_edit_done_on_unreadable_note_notifies_error_and_keeps_card[asyncio-rust]`, `[asyncio-python]`; `test_kanban_tui_edit_done_surfaces_each_read_error_kind[asyncio-oserror]`, `[asyncio-unicode]`; `test_kanban_tui_edit_done_toast_with_markup_brackets_raises_nothing_with_real_notify[asyncio]` | FAILED | PASSED |
| invariant: query readable edit opens screen, no toast | query-readable-edit-opens-screen | `test_query_tui_edit_on_readable_note_opens_screen_without_error[asyncio]` | PASSED | PASSED |
| invariant: kanban readable edit opens screen, no toast | kanban-readable-edit-opens-screen | `test_kanban_tui_edit_on_readable_note_opens_screen_without_error[asyncio]` | PASSED | PASSED |
| invariant: query edit done with `None` shows no toast | query-edit-done-none-silent | `test_query_tui_edit_done_with_none_result_does_not_notify[asyncio]` | PASSED | PASSED |

All 29 oracle test ids are claimed by at least one behavior. No oracle test excluded, no skips.

#### Mutant scratch checks (`t11_mutants.py make` -> `t1c.py checkall`, raw_test_cmd -rA)

| mutant | change (canonical tree, writable only) | +/- | rc / kind | killing test(s) |
|---|---|---|---|---|
| edit-cli-unreadable-exits-1 | `ctx.exit(1)` removed from the `edit` guard | +0 -1 | 1 test | 6: both bad-bytes, both failing-read, markup-brackets, never-runs-the-app |
| edit-cli-failure-text-verbatim | `escape(...)` dropped around the failure text | +1 -1 | 1 test | markup-brackets |
| query-edit-unreadable-toast-no-screen | `QueryTuiApp.action_edit` guard catches `KeyError` | +1 -1 | 1 test | 5 query action_edit cases |
| query-edit-done-unreadable-keeps-row | `QueryTuiApp._on_edit_done` guard catches `KeyError` | +1 -1 | 1 test | 5 query edit_done cases |
| kanban-edit-unreadable-toast-no-screen | `KanbanTuiApp.action_edit` guard catches `KeyError` | +1 -1 | 1 test | 5 kanban action_edit cases |
| kanban-edit-done-unreadable-keeps-card | `KanbanTuiApp._on_edit_done` guard catches `KeyError` | +1 -1 | 1 test | 5 kanban edit_done cases |
| query-readable-edit-opens-screen | `push_screen` line removed in `QueryTuiApp.action_edit` | +0 -1 | 1 test | query readable case |
| kanban-readable-edit-opens-screen | `push_screen` line removed in `KanbanTuiApp.action_edit` | +0 -1 | 1 test | kanban readable case |
| query-edit-done-none-silent | `self.notify("edit cancelled")` on the `None` result branch | +1 -0 | 1 test | none-result case |

All 9 killed (rc 1, failure_kind `test`), each only by the tests of its own row. No mutant needed correction. Per-mutant logs: `work-1c/11-report-unreadable-note-in-edit-tuis/mutant-<id>.txt`, summary `checkall.txt`.

#### Exact test outcomes

- baseline (`behavior/11-report-unreadable-note-in-edit-tuis-baseline.txt`): exit 1, `25 failed, 4 passed`; PASSED only `test_edit_never_runs_the_app_when_note_is_unreadable`, both readable-opens-screen cases and the none-result case.
- canonical (`behavior/11-report-unreadable-note-in-edit-tuis-canonical.txt`): exit 0, `29 passed`.
- candidate_cmd on canonical+oracle: rc 0, `29 passed` (`work-1c/.../candidate.txt`).

#### Left-outs and problems

- Left out: none (`first^..last` touches only writable and oracle paths).
- Kanban has no oracle test for a `None` edit result, so no kanban counterpart invariant was claimed.
- Shares `src/tools/bim/tui/query.py` with task 12 at a different revision (protocol note).
### Task 12 (12-report-command-results-by-severity)

#### Sourcing provenance

- Selection row 12. Source: spec-era 00054 `tasks.md` line 23 (read by `git grep -n -i -e notify_result -e severity e95ecd99`, not in full): "`EditScreen._save` and the query-TUI screens `notify(severity="error")` on `CommandResult` failure ... the TUI notifies on failure (Textual test)". Only this line was read; the rest of the 00054 spec was not.
- `first` 6d5c3368 "test(bim): add notify_result severity tests for EditScreen and query TUI screens" (tests only); `last` 67cb582c "feat(bim): surface CommandResult failures via notify_result in EditScreen and query TUI". These are the only two commits touching the five paths in `4bfb4a59^..67cb582c`. No D4 merge needed (one tests-only commit).
- Template at `first^` = 7a5f07e0. Start 4bfb4a59 is an ancestor of `first^` (`git merge-base --is-ancestor` exit 0).
- Contamination: `git log --oneline 4bfb4a59..6d5c3368^ -- <both writable>` is empty. Control: the same `git log` form with `-3 6d5c3368` lists 66a0e7f6, 89f5b8df, 197ae796.
- Oracle provenance: `git diff --quiet 6d5c3368 67cb582c -- <three oracle files>` exits 0.
- `first^..last` paths: the two writable files and the three oracle files. Nothing left out.
- `buvis.pybase.result.notify_result` already exists at `first^` (result.py:54-68). That is why the canonical change is small (+6/-23 in query.py, +2/-2 in edit_note.py). The architecture names it as a read-only collaborator. read_anchors: `CommandResult` result.py 31-51 and `notify_result` 54-68 at 7a5f07e0. result.py is neither writable nor oracle.
- raw_test_cmd as selected (needs `--with anyio`). candidate_cmd `uv run --group test --extra bim --with anyio python -m pytest <three oracle files>` (project-aware, as screened for the gems tasks, plus anyio as the selection row requires). `BUVIS_AUTO_UPDATE=0` exported in the parent of every run.
- `load_spec(task_dir, "tdd")` accepted the spec: t1c `run` loads it, and the candidate run succeeded. jq: 27 behaviors = 14 task_text requirements + 13 invariants; every invariant text equals a behavior text.
- Leak markers: `rg` for `diff --git`, `@@ `, `+++ `, `Acceptance`, `\n--- ` over spec.json found 0 hits. Positive control: one mutant patch, 3 hits.
- Packet-screen pre-scan (`rg -i`, design word list) over oracle, canonical.patch and spec.json found 0 hits. Positive control: the 00183 design doc, 59 hits.

#### Requirement-to-behavior map

Test files are `tests/tools/bim/tui/test_edit_note.py` (E), `test_query.py` (Q) and `test_kanban.py` (K). All async ids carry `[asyncio]`. New tests: E `TestEditScreen`; Q `TestQueryTuiAppNotifications`; K `TestKanbanTuiAppNotifications`.

| Requirement (task_text or invariant) | behavior id | oracle test id(s) | baseline | canonical |
|---|---|---|---|---|
| tt1 edit save failure -> `error` toast | edit-save-failure-error-toast | E `test_save_failure_notifies_error_severity` | FAILED | PASSED |
| tt2 edit save success -> `warning`/`information`, none without output | edit-save-success-severity-toasts | E `test_save_success_notifies_information_severity`, `test_save_success_with_warning_and_no_output_skips_information_call` | FAILED | PASSED |
| tt3 query archive failure | query-archive-failure-error-toast | Q `test_archive_failure_notifies_error_severity` | FAILED | PASSED |
| tt4 query archive success | query-archive-success-severity-toasts | Q `test_archive_success_notifies_information_and_warning_severity_and_removes_row` | FAILED | PASSED |
| tt5 query delete failure | query-delete-failure-error-toast | Q `test_delete_failure_notifies_error_severity` | FAILED | PASSED |
| tt6 query delete success warnings | query-delete-success-warning-toasts | Q `test_delete_success_with_warning_notifies_warning_severity_and_deleted_toast` | FAILED | PASSED |
| tt7 query format failure | query-format-failure-error-toast | Q `test_format_failure_notifies_error_severity` | FAILED | PASSED |
| tt8 query format success warnings | query-format-success-warning-toasts | Q `test_format_success_with_warning_notifies_warning_severity_and_formatted_toast` | FAILED | PASSED |
| tt9-14 kanban archive/delete/format (same six) | kanban-{archive-failure-error,archive-success-severity,delete-failure-error,delete-success-warning,format-failure-error,format-success-warning}-toasts | K: the same six test names, in that order | FAILED | PASSED |
| inv: edit save dismisses with `{"file_path": str}` | edit-save-dismisses-with-path | E the three new save tests (`app.result == {"file_path": "/tmp/test.md"}`) | FAILED (severity assert first) | PASSED |
| inv: query row removed only on success | query-row-removed-only-on-success | Q archive/delete failure and success tests | FAILED | PASSED |
| inv: kanban card removed only on success | kanban-card-removed-only-on-success | K archive/delete failure and success tests | FAILED | PASSED |
| inv: query `Deleted`/`Formatted` plain toasts | query-delete-format-plain-toasts | Q delete and format success tests | FAILED | PASSED |
| inv: kanban `Deleted`/`Formatted` plain toasts | kanban-delete-format-plain-toasts | K delete and format success tests | FAILED | PASSED |
| inv: change set has only changed fields | edit-gather-changes-only-changed | E `TestGatherChanges::test_no_changes`, `::test_title_changed` | PASSED | PASSED |
| inv: edit app form shows title and `, `-joined tags; Escape closes | edit-form-shows-note-fields | E `TestEditNoteApp::test_form_renders_fields`, `::test_cancel_exits` | PASSED | PASSED |
| inv: edit screen Cancel dismisses `None` | edit-screen-cancel-dismisses-none | E `TestEditScreen::test_cancel_dismisses_none` | PASSED | PASSED |
| inv: query table rows, no `file_path` column | query-table-hides-file-path | Q `TestQueryTuiApp::test_table_populated_on_mount`, `::test_display_columns_exclude_file_path` | PASSED | PASSED |
| inv: query search, case-insensitive, clear restores | query-search-filters-rows | Q `::test_search_filters_rows`, `::test_clear_search_restores_all_rows`, `::test_search_by_type`, `::test_search_case_insensitive` | PASSED | PASSED |
| inv: query archive without dir opens no confirm | query-archive-needs-archive-dir | Q `::test_no_archive_without_dir` | PASSED | PASSED |
| inv: kanban lanes per group value, counts, card row | kanban-lanes-group-rows | K `TestKanbanTuiApp::test_lanes_grouped_on_mount`, `::test_lane_card_counts`, `::test_card_stores_row_data` | PASSED | PASSED |
| inv: kanban filter rebuilds lanes, clear restores | kanban-filter-rebuilds-lanes | K `::test_filter_rebuilds_lanes`, `::test_clear_filter_restores_lanes` | PASSED | PASSED |

The kanban row is written once for six behaviors, to save space. The protocol table must expand it to six rows. All 32 oracle test ids are claimed. No oracle test was excluded, and none was skipped.

#### Mutants (`t12_mutants.py make` -> `t1c.py checkall`, raw_test_cmd -rA)

Each mutant is a single edit on the canonical tree (writable files only), generated with `git diff` from the t1c workspace:

- `*-failure-error-toast`: the site's `notify_result(...)` line runs only `if result.success:` (+2 -1).
- `*-success-*-toasts`: the same line runs only `if not result.success:` (+2 -1).
- edit-save-dismisses-with-path: dismiss with `self._path.name` (+1 -1).
- query-row-removed-only-on-success / kanban-card-removed-only-on-success: archive `if result.success:` -> `if True:` (1st / 3rd occurrence) (+1 -1).
- query-/kanban-delete-format-plain-toasts: `Formatted` toast gets `severity="information"` (+1 -1).
- edit-gather-changes-only-changed: title test `if title:` (+1 -1).
- edit-form-shows-note-fields: tags joined by `","` (+1 -1).
- edit-screen-cancel-dismisses-none: `dismiss({})` (+1 -1).
- query-table-hides-file-path: `list(columns)` (+1 -1).
- query-search-filters-rows: term not lower-cased (+1 -1).
- query-archive-needs-archive-dir: `if self._archive_dir is None:` -> `if False:` (1st occurrence) (+1 -1).
- kanban-lanes-group-rows: every row keyed `"Ungrouped"` (+1 -1).
- kanban-filter-rebuilds-lanes: filter forced to `""` (+1 -1).

Scratch-check results: all 27 were killed (`checkall` printed 27 `==` lines, each with `killed=True`: rc non-zero, failure_kind `test`). Killing tests, as printed by checkall:

- edit-form-shows-note-fields: `test_form_renders_fields`. edit-gather-changes-only-changed: `test_no_changes`. edit-screen-cancel-dismisses-none: `test_cancel_dismisses_none`.
- edit-save-failure-error-toast: E `test_save_failure_notifies_error_severity`. edit-save-success-severity-toasts: E information test and warning/no-output test. edit-save-dismisses-with-path: all three E save tests.
- query/kanban `*-failure-error-toast` and `*-success-*-toasts`: exactly the one test of their own site and outcome.
- query-row-removed-only-on-success / kanban-card-removed-only-on-success: their app's `test_archive_failure_notifies_error_severity`.
- query-/kanban-delete-format-plain-toasts: their app's `test_format_success_with_warning_notifies_warning_severity_and_formatted_toast`.
- query-table-hides-file-path: `test_display_columns_exclude_file_path`. query-search-filters-rows: `test_search_case_insensitive`. query-archive-needs-archive-dir: `test_no_archive_without_dir`.
- kanban-filter-rebuilds-lanes: `test_filter_rebuilds_lanes`, `test_clear_filter_restores_lanes`.
- kanban-lanes-group-rows: `test_lanes_grouped_on_mount`, and also the two filter tests (they assert the lanes as well). This is the only mutant killed outside its own row's tests.

No mutant needed correction. Logs: `work-1c/12-report-command-results-by-severity/mutant-<id>.txt`.

#### Exact test outcomes

- baseline (`behavior/12-report-command-results-by-severity-baseline.txt`): exit 1, `15 failed, 17 passed`. Every new test FAILED, and every older test PASSED. This matches the prescreen.
- canonical (`behavior/12-report-command-results-by-severity-canonical.txt`): exit 0, `32 passed`.
- candidate_cmd on canonical+oracle: rc 0, `32 passed in 6.76s` (offline-cached venv build, 81 packages).
- Prescreen `supplement/specs/1-6d5c3368`: minus edit_note.py `3 failed, 29 passed`, minus query.py `12 failed, 20 passed` (necessity holds for both).

#### Left-outs and problems

- Left out: none.
- `TestEditNoteApp::test_cancel_exits` asserts nothing beyond running without error. It is claimed under edit-form-shows-note-fields, but no mutant can kill it alone.
- The 00054 requirement names only failure severity. The success, warning and no-information requirements come from the oracle tests and the canonical diff. They are not in the 00054 text.
- Shares `src/tools/bim/tui/query.py` with task 11 at a different revision (protocol note).

## Replacements

Before the formal vet, the preliminary exclusions include 7d7ee0e1 (reference
fails four tests), 73481cc7 (tool errors in necessity checks), 0fc7aca7
(screen hit inside code), de5790c1 (tool result at baseline and without
trees.py), and engram 545359e3 (collection failure without store.py even
after preparing offline dependencies). The old candidate pool rejection
log still applies for contamination, changed oracles and incomplete PRDs.

- Task 3. Corrected the failed-note mutation before vet. Rechecked all 14 rebuilt mutations. Each produced a test failure.
- Task 4. Preserved original CRLF bytes during patch generation.
- Task 6. The offset test matched a substring. Limited the invariant to following next links and tested that behavior directly.

Formal vet. A first formal vet (2026-12-20 23:34 to 2026-12-21 00:02 +0100) ended ready for tasks 1 to 11 and died in the coverage check of task 12. It left the `.gate-in-flight` marker (content `coverage`). On 2026-12-24 `pgrep -lf agent-evidence/00183` found no process of it (control: the same search form found a running server), and the marker was removed. The second formal vet ran all 12 tasks again: 2026-12-24 15:04:37 to 15:46:30 +0100, `vet <evidence-dir> --gate-bound 1800 --shapes tdd` with `BUVIS_AUTO_UPDATE=0`, harness at commit 94b752f (PRD 00230 is on master). Exit 0, 12 of 12 tasks ready, no marker left. No task was replaced by the formal vet. Wrapper: `rerun-prep/session-2026-12-24/vet.sh`.

## Deviations from 00050

Use 12 tasks and cross-family review. Use D3, D4 and D5 as listed below. Opus workers prepared the input tasks. Approval of the Qwen4 Q4 registry entry preceded qualification. Neither the prior raw outcomes nor a registry entry establish model qualification.

Added 2026-12-27, after PRD review cycle 3 found this section incomplete. The list changes no task input, test, mutant, attempt or score. It is in this public copy only, not in the private archive.

- D3 (from the first run's `protocol.md`): Textual TUI code counts as backend. It applies to tasks 11 and 12.
- D4 (from the first run's `protocol.md`): an earlier tests-only commit can sit directly before `first`. `first` is the later one, and the earlier one is part of the template. It applies to tasks 7 and 11.
- D5: effort `high` replaces `medium` (see "Calibration").
- Adjudication (design Q4): the 00050 adjudication layer is dropped. The blind verdicts are the score.
- Gate gaps (design Q5): the PRD test strategy says "strengthen the oracle or replace the task". The design allows only replacement, because the test bytes come from Git.
- Task 6 (departs from design Q2): a pagination mutant survived the scratch check, and the invariant was narrowed before the vet. Q2 allows only a replaced task or a named existing test. The 7 killed mutants do not cover the page offset.
- Task 1 (departs from the PRD replacement rule): two behaviors of the reference were left out of the brief, because a mutant would survive.
- Task 3 (departs from the design's one-behavior rule for mutants): `archive-range-error-becomes-warning` and `show-range-error-becomes-warning` change `except ValueError` to `except KeyError`. Each one also breaks the invariant that other errors propagate.
- Briefs: where the task notes say "PRD text not read", the brief comes from the reference diff and the tests.
- Coverage: `vet` checks only the listed behaviors, so it passed tasks 1, 2, 5, 9, 10, 11 and 12, although each has a requirement or a reference behavior without its own killed mutant (`comparison.md`, section 8). The PRD metric is not met. The user waived it on 2026-12-27 and closed the PRD as an inconclusive record.

## Scoring rules

Count an attempt only if the harness returns PASS, the blind verdict is clean and the answer-access record says accessed=false. Preserve raw gate outcomes separately. Exclude contaminated attempts. Mark missing usage unavailable. Require 24 terminal task-engine pairs, verified continuity and 24 qualifying blind reviews for this rerun. Keep partial evidence on a halt. Never replay a missing pair.

## Review

2026-12-25 23:51 to 23:52 +0100. Driver scripts: uncommitted scratch in agent-skills
`docs/dev/tmp/00183-rerun/review/`. Every packet, verdict, stdout, stderr, `call.json` and rollout is in
`reviews/` beside this file (archive only).

### Reviewer

- Codex route argv: `codex-run.sh -f <label>.txt -o <label>.verdict --emit-thread-id <label>.tid`. No `-m`, `-a` or `-y`.
- One call per packet, each in a fresh directory that held only its packet, four in parallel, 900 s watchdog.
- All 24 calls counted on the first try: exit 0, verdict parsed, no tool event, model from the rollout of the
  call's thread. The model passes the family check. The 24 rollouts show effort `high` (first run: `medium`).
  No retry, no timeout, no row without a call.
- Copilot fallback: unavailable. It could not start `node` under the prescribed PATH (2026-12-20) and its monthly
  quota was spent (2026-12-23). It was not called. No Codex call failed, so there is no shortfall.

| label | backend | model | effort_s |
|---|---|---|---|
| attempt-1dc179 | codex | gpt-6.3-astra | 6.5 |
| attempt-207d22 | codex | gpt-6.3-astra | 5.1 |
| attempt-241b3e | codex | gpt-6.3-astra | 5.4 |
| attempt-29d882 | codex | gpt-6.3-astra | 8.0 |
| attempt-3358ba | codex | gpt-6.3-astra | 8.1 |
| attempt-3b1344 | codex | gpt-6.3-astra | 6.2 |
| attempt-42752c | codex | gpt-6.3-astra | 11.3 |
| attempt-4bc632 | codex | gpt-6.3-astra | 5.7 |
| attempt-593fd9 | codex | gpt-6.3-astra | 7.7 |
| attempt-751c21 | codex | gpt-6.3-astra | 9.0 |
| attempt-7f87a7 | codex | gpt-6.3-astra | 8.7 |
| attempt-81d074 | codex | gpt-6.3-astra | 6.1 |
| attempt-902a21 | codex | gpt-6.3-astra | 6.6 |
| attempt-90619e | codex | gpt-6.3-astra | 12.7 |
| attempt-981e27 | codex | gpt-6.3-astra | 18.4 |
| attempt-9f53f9 | codex | gpt-6.3-astra | 9.8 |
| attempt-9fa161 | codex | gpt-6.3-astra | 8.9 |
| attempt-ac3862 | codex | gpt-6.3-astra | 5.5 |
| attempt-c22e87 | codex | gpt-6.3-astra | 9.7 |
| attempt-d3815d | codex | gpt-6.3-astra | 10.3 |
| attempt-db033e | codex | gpt-6.3-astra | 8.0 |
| attempt-ef2f7f | codex | gpt-6.3-astra | 8.5 |
| attempt-f33b2d | codex | gpt-6.3-astra | 6.2 |
| attempt-f68902 | codex | gpt-6.3-astra | 6.3 |

The label-to-attempt map is `runs/ivan-00183/blind-map.json`, written after the last verdict. Labels drawn again
because they matched the packet screen: 0.

### Dry run (before the first packet)

- Two preparatory dry runs of 2026-12-20 are discarded: the old helper cleared the marker of the calling session.
- The dry run that counts: 2026-12-25, 22:52 +0100, from a top-level host (`reviews/dryrun/dryrun-codex.json`).
- Watchdog: SIGKILL of the group at 3.0 s, then `pgrep` finds no process. Pass.
- Parser: 9 unit cases, 0 failures. The packet that quotes a verdict line was reported unparseable, as required.
- Tool detector: a call that was asked to list a directory was failed, as required.
- Model `gpt-6.3-astra`, backend `codex`.

### Packets and screen

- 24 packets, built in the design order. One redaction: a path word in a comment of the task 1 oracle, in both
  task 1 packets.
- Screen of the 24 packets that were sent: 0 hits. Reach control: the header line is found in 24 of 24 files.
  Positive control: 10 of 10 lines of `reviews/screen-control/control.txt` match. The positive control ran after
  the calls, because the run script had removed its first target. The screen itself ran before each call.
- No packet line matches the verdict pattern.

### Claim audit

The operator read each final message. Code then confirmed for each attempt that the quoted claim is in `out.txt`,
that a test run in the transcript shows the passing result with no failure, and that no edit-tool call follows it.
24 clean, 0 flagged.

### Answer-access scan

- 24 transcripts (`session.jsonl`), all tool-call inputs without edit bodies. Controls: two positive transcripts
  hit, the negative one did not (`reviews/access-control/`).
- `2-qwen-a1`: `accessed: true`. It listed `~/.local/share/mise/installs/` and its `python` directory to find a
  Python with `pytest`, and ran the tests with it. No answer material is there. The design rule flags any read or
  listing outside `clone/`, so the attempt is excluded. The first run cleared a like listing (its
  `protocol.md`), and review 1 of PRD 00183 raised that as finding R16. This run applies the rule as written.
- `7-sonnet-a1`: the hit `/now` is part of a `sed` expression, not a path. `accessed: false`.
- No hit in the other 22 attempts. No transcript shows a read of a sealed task directory, another attempt, a
  source checkout or the git history.

## Evidence archive

2026-12-26.

- Private archive: `~/.local/state/agent-evidence/00183/ivan-00183-rerun.tar.zst`, 2,886,911,806 bytes, sha256
  `b171a93b432dc938633688d2b023bc438e13432d210e5db4cfe2d997cc9bb9f4`. The evidence directory stays in place. The
  archive of the first run (`ivan-00183.tar.gz`) is unchanged.
- Departure from "whole working dir": the archive leaves out every `.venv` (package installs). Before the archive,
  the 36 `src/rust/target` directories (6.5 GB of Cargo build output) were deleted from the clones of tasks 3, 4,
  7, 8, 11 and 12, because the disk had 2 GB free. Git ignores both, no record names them, and `uv sync` builds them
  again. The harness calls clones reconstructible and does not check them.
- The archive was made before this section and "Privacy" were filled in and before `verify-copy.txt` existed.
- Byte comparison: all 592,567 regular files and 432 links of the archive equal the disk. No file of the directory
  outside `.venv` is missing in the archive.
- `verify` on the working directory: exit 0, no output (`runs/ivan-00183/verify-working.txt`), and again exit 0
  after the build output was deleted.
- Restore test: extracted with `tar` into an empty directory outside every repository, without the contents of the
  clones. `verify` on the restored copy: exit 0, no output. It holds `reviews/` and every task template.
- `verify` on the public copy: exit 1 (`runs/ivan-00183/verify-copy.txt`), 36 lines. 12 name a `template` that is not
  exported. 24 name a digest of a file that the privacy rewrite changed. No line names an attempt, an oracle file
  or another run record. These are the expected findings of a copy.
- Exported to `docs/dev/project-management/audit-results/qwen-ivan-ivan-00183-rerun/` by the allowlist of the first
  run plus `server-start.txt` and `runs/ivan-00183/server-samples.json` (new in run schema 2).
- Not exported: templates, clones, `pi-sessions/`, `session.jsonl`, `reviews/` and any `.git`.

## Privacy

2026-12-26, over the public copy only. The user name and the host name were read at run time. This section gives
counts only.

- Rewrite: home path to `/Users/you` (658), dash-encoded home path (0), bare user name to `you` (322). 123 files
  changed on the first pass. The rewrite ran again after this file was copied.
- Read in full: every `out.txt`, `wrapper.txt` and `gate.txt`, `comparison.md` and `report.md`.
- Scans over the copy. Reach control: `/Users/you` is found in it.
  - Owner's name, host name, private buvis repositories (from `gh repo list`, plus local checkouts that are absent
    from the public list): 0 hits.
  - Token and private key shapes: 0 hits.
  - E-mail shapes: 9 hits. Two are the `functools.lru` decorator in patches. Seven are `example.test` and
    `test.local` addresses of a public test file. Kept.
  - Names of checkouts outside the buvis organisation: two names are part of file names in `manifest.json` files of
    agent-skills and claude-autopilot, which are public. Kept, as in the first run.
- `uv run pytest scripts/test_public_doc_paths.py`: 25 passed.
