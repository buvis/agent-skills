---
prd: docs/dev/project-management/prds/wip/00181-drain-rework-low-severity-followups-v1.md
review: 1
date: 2026-11-29
head_sha: de5bf50b3d8f4c71517ca4ee88792fc8ccb047c0
codex_thread_id: 01a22510-fcdd-78b0-9033-2b9ee8181681
reviewers: alice,blake,bob,carl,eve
agents:
  alice: available
  blake: available
  bob: available
  carl: available
  eve: available
dispatch_rows:
  bob: 604f37c7
  carl: deb2d0d1
---

# Review: 00181-drain-rework-low-severity-followups-v1

Diff range: `189a1f9e866173697f916eb240a59f69276a0785..de5bf50b3d8f4c71517ca4ee88792fc8ccb047c0`

codex_rung_guard: fired (1 codex-implemented task(s))

Reviewers: Alice (consensus, Claude subagent), Blake (blind lens, PRD-only), Bob (doubt lens, codex, thread `01a22510`), Carl (UI/design, copilot backend, model `gemini-3.8-flash`), Eve (fifth doubt lens, Fable 5 — added by the codex doubt-roster guard).

Consensus engine: legacy. Engram pack: ok. Consolidation: `consolidate_findings.py` (no settled-decisions ledger exists for this PRD, so the `--ledger` flags were omitted).

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [3/5] | 🟡 | The assumptions ledger line 16 says the docket store warnings "stay OUTSIDE the (WriteError, OSError) handler" and flags this as an open gap. Task 7 moved them inside the handler (`_unpublished_verb`), so the line is stale and contradicts the code. The same rewrite also replaced the earlier PRDs' ledger entries (00131, 00160, 00162, 00164) with this PRD's ledger. | docs/dev/project-management/meta/assumptions.md:16 | 2 | ALICE, BOB, EVE |
| R2 | [3/5] | ⚪ | R22: `_kill_tree` skips `killpg` once `proc.poll()` reports an exit. A leader that exited, and so was reaped, no longer triggers a group kill, so a surviving grandchild that holds the pipe is not killed. The PRD and the design log both accept this. If `poll()` raises `OSError`, the swallow handler also skips `killpg`, though `proc.kill()` still runs. This is a residual risk, not a defect against the PRD. | skills/sweep-fix/scripts/sweep.py:243 | 5 | ALICE, BLAKE, EVE |
| R3 | [2/5] | ⚪ | Glean R12 now rejects a present `sha256: null` even when `count_mtime` is set. Before this diff such entries were accepted. The design review log decided "`sha256: null` reads as absent; pin with one test case". Task 7 then reversed that, and the design doc, CHANGELOG and tests were rewritten to match. PRD R12 ("when present") fits both readings. The gap: hand-written ledgers with an explicit null now exit with an error, and the PRD does not name that effect. | skills/glean/scripts/glean.py:80 | 3 | ALICE, BLAKE |
| R4 | [1/5] | 🟠 | `test_main_unpublished_opens_the_queue_file_exactly_once` fails on Python 3.10 in all 4 cases (`assert 0 == 1` at line 187): pathlib 3.10 binds `io.open` at import, so patching `builtins.open`/`io.open` sees no read. CI job `test (3.10)` runs this file. Fix: delete `_count_queue_opens` and this test; `test_main_unpublished_loads_the_given_queue_exactly_once` already pins R11 and fails against base. | skills/distil-memory/scripts/test_docket_unpublished_data.py:152 | 2 | EVE |
| R5 | [1/5] | 🟠 | The new R18 test will fail on the Windows CI lane (predicted, simulated locally): Win32 drops the trailing dot of directory `v1.`, so `v1./run` lands at `v1/run`; with `core.filemode=false` the new check raises `TreeError: v1./run: no exact match among git's tracked names`. Fix: add the `v1.` directory, the `v1./run` member and its expected entry only when `os.name != "nt"`. | skills/use-qwen/scripts/test_eval_tree_archive_staging.py:680 | 1 | EVE |
| R6 | [1/5] | 🟠 | No CI lane ran this head: `git branch -r --contains 4189f74` is empty and the branch has no upstream; the local gate ran on Python 3.15.2 on macOS only. Check: push the branch, dispatch `ci.yml`, read jobs `test (3.10)`, `test (3.13)` and `windows`. (not queued: command shape — pushing and dispatching CI are state changes, not project verification commands) | N/A | general | EVE |
| R7 | [1/5] | 🟡 | Two tests duplicate each other. `test_main_unpublished_loads_the_given_queue_exactly_once` counts `docket.load` calls. `test_main_unpublished_opens_the_queue_file_exactly_once` counts file opens. Both use the same four-way parametrization and assert the same single-read property. The open-count test already covers the load-count one, because `docket.load` is the only reader. Keep one, or fold the two counters into a single test. | skills/distil-memory/scripts/test_docket_unpublished_data.py:1054 | 2 | ALICE |
| R8 | [1/5] | 🟡 | The R18 integration test expects Git to preserve a directory named `v1.`. Windows path handling can strip the trailing dot, so the test can fail on Windows before it checks the mode. Keep the `./` and repeated-slash cases portable and isolate the trailing-dot case behind a filesystem capability check. | skills/use-qwen/scripts/test_eval_tree_archive_staging.py:674 | 1 | BOB |
| R9 | [1/5] | 🟡 | `contained()` now walks the tree before rejecting an absolute path. A walk or symlink-read error can replace the expected `TreeError`. Restore the early rejection and test that an absolute path triggers zero walks. | skills/use-qwen/scripts/eval_harness/trees.py:638 | 1 | BOB |
| R10 | [1/5] | 🟡 | `_set_index_modes` normalizes the same member name in both the tracked and ignored paths. Compute each regular member's normalized key once and reuse it for both lookups and index updates. | skills/use-qwen/scripts/eval_harness/trees.py:327 | 1 | BOB |
| R11 | [1/5] | 🟡 | The R17 test helper repeats `_safe_mode` verbatim, and the exhaustive test compares those two implementations. Keep the fixed input/output cases and the two-seam extraction test with explicit expected modes. | skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py:542 | 1 | BOB |
| R12 | [1/5] | 🟡 | The R21 test inspects the entire module for imports and attribute names unrelated to the removal call. Keep the shared-helper identity check and use a spy on resealing to verify that `_write_seal` calls it. | skills/use-qwen/scripts/test_eval_tree_archive_cleanup.py:126 | 1 | BOB |
| R13 | [1/5] | 🟡 | The supplied replay lists the R13 joined-name regression among the tests that passed at base. Run `uv run pytest scripts/test_public_doc_paths.py::test_encoded_you_followed_by_a_personal_name_is_flagged` with the reviewed test overlaid on `189a1f9e8661`, then run the same case at `de5bf50b3d8f`. Require fail at base and pass at the reviewed revision. | scripts/test_public_doc_paths.py:113 | 4 | BOB |
| R14 | [1/5] | 🟠 | `os.waitid` does not exist on macOS before Python 3.13, so `test_kill_tree_does_not_signal_an_exited_but_unreaped_process` ends in AttributeError (reproduced on 3.10.22 and 3.12.16). `requires-python` is >=3.10. Fix: add `pytest.mark.skipif(not hasattr(os, "waitid"), ...)`. | skills/sweep-fix/scripts/test_sweep_scan_kill_tree.py:84 | 5 | EVE |
| R15 | [1/5] | ⚪ | Two touched test files sit near the 800-line cap: `skills/distil-memory/scripts/test_docket_unpublished.py` has 798 lines and `skills/sweep-fix/scripts/test_sweep_scan.py` has 790. Both are under the limit, and the new tests were already split into sibling files. The next addition to either file will break the cap. | skills/distil-memory/scripts/test_docket_unpublished.py:798 | 2 | ALICE |
| R16 | [1/5] | ⚪ | R18 raises only for an executable member that is untracked, not ignored, and in a repo with `core.filemode=false`. An ignored executable member is skipped on purpose, and with `filemode=true` the exec bit is already on disk. The PRD says "never skip silently", so this carve-out reads the rule narrowly. | skills/use-qwen/scripts/eval_harness/trees.py:347 | 1 | BLAKE |
| R17 | [1/5] | ⚪ | Scope: trees.py's name helpers (`_fold`, `_archive_name_escapes`, `_names_a_git_directory`) were moved into a new module, `trees_names.py`, which the PRD does not list. It is a pure move, likely for file size. `unpublished()` gained a `data` parameter, which R11 needs. A new test file `test_eval_tree_archive_cleanup.py` and `test_sweep_scan_kill_tree.py` were added. | skills/use-qwen/scripts/eval_harness/trees_names.py:1 | general | BLAKE |
| R18 | [1/5] | ⚪ | Unrequested edits to done PRDs and an audit file replace the encoded Claude home example with `<encoded-claude-home>`, and project-capsule.md was updated. These keep the stricter R13 scrub test green and are benign. | docs/dev/project-management/audit-results/agoge-2026-09-05.md:718 | 4 | BLAKE |
| R19 | [1/5] | ⚪ | The R3 changelog promises removal of every created directory. Cleanup deliberately leaves an ancestor that another writer has populated. Limit the claim to empty ancestors. | CHANGELOG.md:20 | 6 | BOB |
| R20 | [1/5] | ⚪ | `test_docket_exit_codes.py` already exceeds 800 lines. Splitting that module is outside the R7 change to the empty-queue assertion. | skills/distil-memory/scripts/test_docket_exit_codes.py:863 | 2 | BOB |
| R21 | [1/5] | ⚪ | `test_safe_mode_follows_the_data_filter_rule_for_every_mode` compares `_safe_mode` with `_data_filter_rule`, a line-for-line copy of `_safe_mode`, so it cannot find a wrong rule. Use the real filter as the oracle: `tarfile.data_filter(info, dest).mode == trees._safe_mode(mode) \| 0o600`. | skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py:542 | 1 | EVE |
| R22 | [1/5] | ⚪ | The R21 test asserts file structure, not behavior: a later `import os`, `shutil`, `stat` or `sys`, or any `rmtree` attribute in evidence.py fails it. Keep `evidence._remove_tree is trees._remove_tree` and delete the AST import/attribute assertions. | skills/use-qwen/scripts/test_eval_tree_archive_cleanup.py:126 | 1 | EVE |
| R23 | [1/5] | ⚪ | `test_kill_tree_does_not_raise_or_signal_when_poll_fails` tests a state that cannot occur: CPython `Popen._internal_poll` catches OSError, so `poll()` never raises it. Delete the test and `_poll_failing_once`. | skills/sweep-fix/scripts/test_sweep_scan_kill_tree.py:36 | 5 | EVE |
| R24 | [1/5] | ⚪ | The docket CHANGELOG entry omits the R7 change a user sees (no "no kept queue entries" warning when the queue has no kept entry) and lists "reads the queue once", which a user cannot see. | CHANGELOG.md:24 | 6 | EVE |
| R25 | [1/5] | ⚪ | `[\w-]` holds a dead alternative: `(?P<name>\w+)` is greedy, so when the name is `you` the next character is never a word character. Replace the `re.match` call with `rest.startswith("-")`. | scripts/test_public_doc_paths.py:41 | 4 | EVE |
| R26 | [1/5] | 🟡 | 5 touched test(s) pass against the pre-change code: test_encoded_you_followed_by_a_personal_name_is_flagged, test_encoded_you_only_allows_the_documented_continuation, test_encoded_you_stays_generic_before_git_or_end | scripts/test_public_doc_paths.py | general | mech-check |
| R27 | [1/5] | 🟡 | 5 touched test(s) pass against the pre-change code: test_load_ledgers_rejects_non_object_entry_among_valid_ones, test_load_ledgers_rejects_a_non_string_verdict_in_public_ledger, test_load_ledgers_accepts_count_mtime_without_sha256, test_load_ledgers_rejects_non_object_entry_in_public_ledger | skills/glean/scripts/test_glean_ledger.py | general | mech-check |
| R28 | [1/5] | 🟡 | 1 touched test(s) pass against the pre-change code: test_kill_all_kills_every_process_at_once_so_stalled_kills_do_not_add_up | skills/sweep-fix/scripts/test_sweep_scan.py | general | mech-check |
| R29 | [1/5] | 🟡 | 4 touched test(s) pass against the pre-change code: test_kill_tree_signals_the_group_of_each_live_process_with_sigkill, test_kill_tree_swallows_a_killpg_failure_and_still_kills_the_process | skills/sweep-fix/scripts/test_sweep_scan_kill_tree.py | general | mech-check |
| R30 | [1/5] | 🟡 | 2 touched test(s) pass against the pre-change code: test_set_index_modes_leaves_an_ignored_executable_member_alone | skills/use-qwen/scripts/test_eval_tree_archive_cleanup.py | general | mech-check |
| R31 | [1/5] | 🟡 | 9 touched test(s) pass against the pre-change code: test_safe_mode_drops_group_and_other_exec_when_the_user_cannot_execute, test_build_template_lands_a_member_executable_only_by_group_or_other_as_plain +3 more | skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py | general | mech-check |
| R32 | [1/5] | 🟡 | 4 touched test(s) pass against the pre-change code: test_set_index_modes_refuses_an_executable_member_git_does_not_track_only_when_its_mode_must_change, test_build_template_reports_an_archive_cut_short_inside_a_member_as_unreadable | skills/use-qwen/scripts/test_eval_tree_archive_staging.py | general | mech-check |

R14 is recorded at 🟠, one step above the 🟡 Eve reported: the test ends in AttributeError on Python 3.10.22 and 3.12.16, both inside the project's `requires-python >=3.10` range and covered by the CI job `test (3.10)`, so it is a reproduced CI break. The elevation is in `state.autonomous_decisions`.

Rows R26-R32 are the mechanical fail-first replay block absorbed per the consolidation rule. Eve and Alice each addressed every one of them: each is either a replay artifact (the scanner under test lives inside the test file, so the overlay carried the fix) or a control/declared-baseline case whose sibling cases do fail at base.

The consolidator merged three rows whose citations matched only after suffix stripping: R1 (`assumptions.md:16` ~ `:1`), R2 (`sweep.py:243` ~ `:234`), R3 (`glean.py:80` ~ `:79`).

## Alice

Five findings (one 🟡, four ⚪) — see R1, R2, R3, R7, R15. She ran the touched suites herself: `uv run pytest` over skills/use-qwen/scripts, skills/distil-memory/scripts, skills/glean/scripts, skills/sweep-fix/scripts and scripts/test_public_doc_paths.py → 4145 passed, 1 skipped, 0 failed. She judged the `[MECH]` replay lines not tautological, function sizes all under 50 lines (`_set_index_modes` 48, `_unpublished_verb` 25), and `trees.py` at 768 lines.

R1: pass · R2: pass · R3: pass · R4: pass · R6: pass · R7: pass · R8: pass · R9: pass · R10: pass · R11: pass · R12: pass · R13: pass

## Blake

Blind lens, PRD-only prompt. Every R-item of PRD 00181 (R3, R7, R10-R22) is implemented and has a test; no Critical or High issues. Five ⚪ findings — see R2, R3, R16, R17, R18.

B1-B19: all pass

## Bob

Doubt lens (codex, static-only sandbox), inlined prompt, thread `01a22510-fcdd-78b0-9033-2b9ee8181681`.

FIX: six 🟡 and one ⚪ — see R1, R8, R9, R10, R11, R12, R19.
VERIFY: one 🟡 — see R13 (the R13 fail-first replay claim needs an overlaid base run).
KNOWN: one ⚪ — see R20 (`test_docket_exit_codes.py` already exceeds 800 lines, out of scope for R7).

R1: fail · R2: fail · R3: pass · R4: fail · R6: pass · R7: pass · R8: pass · R9: fail · R10: pass · R11: pass · R12: pass · R13: fail

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Backend `copilot`, model `gemini-3.8-flash`. He read the context and diff, re-ran the touched suites and the full gate, validated the four touched skills, ran `braid --check`, and checked every changed file against the size caps.

[CARL] ✅ No issues found

R1: pass · R2: pass · R3: pass · R4: pass · R6: pass · R7: pass · R8: pass · R9: pass · R10: pass · R11: pass · R12: pass · R13: pass

(He also noted pre-existing `ruff` B904 warnings across untouched modules — outside this diff, not raised as a finding.)

## Eve

Fifth doubt lens (Fable 5), added by the codex doubt-roster guard. She ran cross-version checks no other reviewer ran, which is where the two 🟠 findings come from.

Checks she ran on this host (macOS), range `189a1f9..de5bf50`, no repository file changed:
- Gate `uv run python scripts/gate.py` at HEAD, Python 3.15.2: PASS 5000 FAIL 0 SKIP 12 EXIT 0.
- `uv run ruff check` and `uv run ruff format --check`: both pass.
- The 10 touched test files under Python 3.13: 463 passed. **Under Python 3.10: 5 failed, 458 passed.**
- Docket fail-first, HEAD tests against the base `docket.py` loaded in-process: 24 failed, 128 passed. The mechanical replay could not collect those two files because its environment has no `yaml`, not because of base behavior.
- R13 probe: the base scanner returns no hit for the personal-name case, HEAD flags it.
- Not run: any Windows or Linux lane.

FIX: two 🟠 (R4, R5), one 🟡 (R14), seven ⚪ (R21, R22, R23, R24, R25, plus the assumptions/design record drift folded into R1 and the `_kill_tree` docstring folded into R2).
VERIFY: one — no CI lane ran this head (R6); not queued, because pushing a branch and dispatching `ci.yml` are state changes rather than project verification commands.
KNOWN: the seven `[MECH]` replay blocks with per-block justification, plus five accepted residual limits (R20 tarfile silence on a later-member cut, R22 unsignalled descendants, the R13 PRD-literal false positives, the R12 `count_mtime` truthiness sibling, and R18's `normpath`/filemode carve-out).

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Notes

- No settled-decisions ledger exists for this PRD (cycle 1), so no re-raise filtering ran and no `### Auto-dismissed (ledger)` section applies.
- No verification-check queue was written: the only VERIFY item naming no runnable project command is R6, and Bob is not a queue source by design.
- No carry-forward findings: this is cycle 1.

## Rework verification

- Tasks 8–11 fixed the Python 3.10 test instrumentation, the OS-specific
  archive case, the unavailable `os.waitid` test, and the assumptions ledger.
  The earlier ledger sections are present in full.
- Pat reviewed tasks 8–10 separately on Claude Sonnet at high effort. The
  two stale comments found in that review were corrected in `cac468d`.
  Pat found no issues in the subsequent review of that commit.
- The absolute-path regression failed before `cac468d` and passed afterward.
  The encoded-name test failed with the original scanner and passed with
  the candidate scanner. The candidate's full gate passed on Python 3.15
  with 4,997 passed and 12 skipped, and on Python 3.10 with 4,996 passed
  and 13 skipped. The additional skip is the unavailable `os.waitid` case.
- The PRD now states explicitly that a present null hash is invalid.

Verdict: 32 findings
Tests: 5000 passed, 0 failed, 12 skipped (suite run this cycle)
