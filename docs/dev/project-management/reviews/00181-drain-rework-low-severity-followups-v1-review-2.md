---
prd: docs/dev/project-management/prds/wip/00181-drain-rework-low-severity-followups-v1.md
review: 2
date: 2026-11-29
head_sha: 0db989841b20a71e0c6aed2b20f5996dcb7a9c65
codex_thread_id: 01a22510-fcdd-78b0-9033-2b9ee8181681
reviewers: alice,blake,bob,carl,eve
agents:
  alice: available
  blake: available
  bob: available
  carl: available
  eve: available
dispatch_rows:
  bob: 0fe4be69
  carl: c1dbd3e8
---

# Review: 00181-drain-rework-low-severity-followups-v1

Diff range: `de5bf50b3d8f4c71517ca4ee88792fc8ccb047c0..0db989841b20a71e0c6aed2b20f5996dcb7a9c65` (incremental, cycle 2)

codex_rung_guard: fired (2 codex-implemented task(s)); eve unavailable, doubt lens fell back to claude

Reviewers: Alice (consensus), Blake (blind lens, PRD-only), Bob (doubt lens, codex, resumed thread `01a22510`), Carl (UI/design, copilot backend, model `gemini-3.8-flash`), Eve (fifth doubt lens, added by the codex doubt-roster guard).

Reviewer provenance. The native Alice (Sonnet 5.5) and Eve (Fable 5.2) Task dispatches failed with HTTP 429 (weekly limit) before they returned output. Alice's lens ran on the Anthropic fallback route: Copilot, `claude-opus-5.5`, effort `xhigh`. Receipt: `docs/dev/tmp/alice-copilot-output-20261129-c2.txt.receipt.json`. The output sha256 `aaf314e5…` and raw sha256 `038fbf18…` were re-verified in this session. Eve's lens ran on the same route with Bob's assembled doubt prompt (receipt lens `bob`). Receipt: `docs/dev/tmp/eve-copilot-output-20261129-c2.txt.receipt.json`. The output sha256 `ead16fe6…` and raw sha256 `10a6630d…` were re-verified. Kiro outputs had no verified effort, so they were excluded. Blake's output is his native PRD-only handback in this session, saved verbatim. Original outputs are kept as `alice-copilot-output-*`, `eve-copilot-output-*` and `blake-native-output-*`. The `*-output-20261129-c2.txt` names are byte copies made for consolidation. Since the staged head, HEAD moved only by 08ad77e, which touches 4 tracked metrics files and no production file.

Consensus engine: legacy. Engram pack: ok. Consolidation: `consolidate_findings.py` with `--ledger`/`--ledger-dismiss BLAKE`. Eve's fallback output used the FIX/VERIFY/KNOWN bucket shape without `[EVE]` issue lines, so the script parsed none of her findings. The reviewer could not be re-dispatched, so her four FIX items were merged model-side (format warning). Two merged into script rows R2 and R4. Two are new rows R10 and R11. The four `[MECH]` replay lines were absorbed as R12-R15. No prior-cycle checks queue exists. No VERIFY bucket named a command, so this cycle writes no checks queue.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/5] | ⚪ | The design contract for R19 still defines `contained(root, relpath) = _place(Path(root), relpath, _links(Path(root)))`. That order walks the tree before the absolute-path check, which task 12 reversed. The code now calls `_place(Path(root), relpath)` with an optional `links`, and `_place` rejects an absolute path before it walks. Update line 67 and the `_place` signature at line 64. | docs/dev/project-management/designs/00181-drain-rework-low-severity-followups-v1-design.md:67 | 12 | ALICE, BOB |
| R2 | [3/5] | ⚪ | The new R3 deferred entry still waits for a PRD R12 wording decision at batch end because the requirement is ambiguous. The same diff already settled it: PRD R12 now says "An explicit `null` is invalid", and review-1 "Rework verification" records that. The settled-deferral row in the review ledger JSON gives the same reason, which no longer applies. At batch end, the user will be asked to decide something that is already decided. Close the entry or reword it. | docs/dev/project-management/autopilot/deferred/202611291200-deferred.json:40 | general | ALICE, BOB, EVE |
| R3 | [1/5] | 🟡 | Dispatch telemetry records two successful completions for each of the same Bob and Carl dispatch IDs, with different end times and elapsed times. Keep one verified completion per ID in both tracked copies so the records give one duration per dispatch. | docs/dev/project-management/autopilot/dispatch-metrics.jsonl:3285 | general | BOB |
| R4 | [2/5] | ⚪ | `assumptions.md` still describes tests that the rework deleted or replaced. Line 7 says R19 `hash_paths(root, [])` allows at most one walk, but the test now requires zero walks. Line 8 says R17 follows the contract formula and R21 forbids `os`/`shutil`/`stat`/`sys` imports, but tasks 9 and 12 replaced the copied-rule check and deleted the AST import check. Line 14 says queue reads are also counted by opens of the queue file, but task 9 deleted that test. No ledger section records the reasons for tasks 8–12. | docs/dev/project-management/meta/assumptions.md:14 | 11 | ALICE, EVE |
| R5 | [1/5] | ⚪ | R22 is implemented as the PRD says (`os.killpg` only while `proc.poll()` is None). It has a side effect: if the group leader has already exited but descendants still run in its process group, `_kill_tree` no longer signals the group, so those orphans survive. After the leader is reaped, the pgid could also be reused by an unrelated group, which is what R22 guards against. The two risks trade off, and the PRD picked the gate. The docstring documents it. | skills/sweep-fix/scripts/sweep.py:245 | 5 | BLAKE |
| R6 | [1/5] | ⚪ | The branch edited historical records so the R13 scrub stays green: done PRDs 00008 and 00154, `docs/dev/project-management/audit-results/agoge-2026-09-05.md`, `docs/dev/project-management/autopilot/deferred/202609040601-deferred.json` and `docs/dev/project-management/autopilot/reports/202609040601-report.md`. They replace the encoded `you` Claude-home path with `<encoded-claude-home>`. This is forced by the stricter rule and is harmless, but it is outside the PRD's file list. | docs/dev/project-management/prds/done/00008-distil-memory-proposals-v1.md:196 | 4 | BLAKE |
| R7 | [1/5] | ⚪ | R12 now rejects an explicit `sha256: null` even when `count_mtime` is set. This is what the PRD says, and the build recorded it as a deferred wording ambiguity (R3 in `docs/dev/project-management/autopilot/deferred/202611291200-deferred.json`). Any hand-written ledger with `sha256: null` and a valid `count_mtime` will now exit with an error. I found no such ledger in the repo. | skills/glean/scripts/glean.py:79 | 3 | BLAKE |
| R8 | [1/5] | ⚪ | The deferred-items section records R1 as "fixed by PRD 00180 and verified in its separate review cycle". That is a claim about out-of-scope work. PRD 00180 does exist under `prds/done`, but this branch does not verify it. The same section also adds an extra bullet about `evidence._write_seal` calling `contained` per oracle path (R19 residual). | docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md:122 | 6 | BLAKE |
| R9 | [1/5] | ⚪ | The unescaped pipe in the R21 mode expression splits the Markdown findings row into extra cells. Escape the pipe so the file, task, and reviewer stay in their columns. | docs/dev/project-management/reviews/00181-drain-rework-low-severity-followups-v1-review-1.md:52 | general | BOB |
| R10 | [1/5] | ⚪ | The new CHANGELOG line "hashing or overlaying a list of files walks the tree once, and empty lists skip the walk" describes an internal performance detail (R19), not a user-visible fix, and the PRD's CHANGELOG list does not include R19. Delete the line. | CHANGELOG.md:23 | general | EVE |
| R11 | [1/5] | ⚪ | Task 12 restored "reject an absolute path before any tree walk" only in `contained`. `hash_paths` and `overlay_oracle` still call `_links(root)` before `_place`, so a walk or `readlink` error can still replace the expected `TreeError` for an absolute entry. No test pins them. Raise `TreeError` for any absolute entry before calling `_links`, and add zero-walk tests modeled on `test_contained_refuses_an_absolute_path_without_walking`. | skills/use-qwen/scripts/eval_harness/trees.py:583 | 12 | EVE |
| R12 | [1/5] | 🟡 | 1 touched test(s) pass against the pre-change code: test_kill_tree_does_not_signal_an_exited_but_unreaped_process | skills/sweep-fix/scripts/test_sweep_scan_kill_tree.py | general | mech-check |
| R13 | [1/5] | 🟡 | 1 touched test(s) pass against the pre-change code: test_evidence_removes_trees_with_the_trees_module_s_own_remover | skills/use-qwen/scripts/test_eval_tree_archive_cleanup.py | general | mech-check |
| R14 | [1/5] | 🟡 | 3 touched test(s) pass against the pre-change code: test_safe_mode_follows_the_data_filter_rule_for_every_mode, test_build_template_lands_a_member_executable_only_by_group_or_other_as_plain | skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py | general | mech-check |
| R15 | [1/5] | 🟡 | 2 touched test(s) pass against the pre-change code: test_build_template_seals_the_exec_bit_of_members_named_with_dot_or_double_slash | skills/use-qwen/scripts/test_eval_tree_archive_staging.py | general | mech-check |

The replay base for R12-R15 is the cycle-1 head de5bf50, which already holds each fix. Eve's KNOWN bucket justifies all four: this cycle changed only guards and oracles, and the cycle-1 replay settled fail-first against the pre-PRD base.

### Auto-dismissed (ledger)

- [BLAKE] ⚪ R18 only partly meets "never skip it silently" (`_set_index_modes` raises only for an untracked, non-ignored executable member with `core.filemode` false). File: skills/use-qwen/scripts/eval_harness/trees.py:340. Reason: single-voice, and the design contract accepts it (with filemode true, `git add -A` already recorded the bit).
- [BLAKE] ⚪ Unspecified refactors beyond the R-list (`trees_names.py` move, `data=None`, `_links`/`_place`, normpath keys, early returns). File: skills/use-qwen/scripts/eval_harness/trees_names.py:1. Reason: single-voice. It is a pure move made for the file-size cap, with no behavior change.

## Alice

Three ⚪ findings: R1, R2 and R4. Rubric R1-R4 and R6-R13 all pass. Ran on the Copilot `claude-opus-5.5` xhigh fallback (see provenance).

## Blake

Six ⚪ findings. Two were ledger-dismissed. R5-R8 stand. B1-B19 all pass. He verified every requirement against the code and did not rerun the suite. Native PRD-only handback.

## Bob

One 🟡 (R3) and three ⚪ (R1, R2, R9). R1-R4 and R6-R13 all pass.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

`[CARL] ✅ No issues found`. R1-R4 and R6-R13 all pass. Backend: copilot, model `gemini-3.8-flash`. His transcript shows ruff failures on a direct path-list invocation, for example B904 in the untouched `corpus.py` and I001 in `test_docket_unpublished_data.py`. The repo-configured `uv run ruff check && uv run ruff format --check` passed, and he raised no finding.

## Eve

FIX: four ⚪ (merged into R2 and R4, plus new R10 and R11). VERIFY: none. KNOWN: four `[MECH]` justifications (R12-R15). Format warning: she wrote no `[EVE]` issue lines, so her findings were merged model-side. Ran on the Copilot `claude-opus-5.5` xhigh fallback after native Fable returned 429.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Verdict: 15 findings
Tests: 4997 passed, 0 failed, 12 skipped (suite run this cycle)
