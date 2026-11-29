---
rework_cap: 2
default_model: opus
model_tier_rationale: R3 changes cleanup on a destructive path, R22 is a kill race, and R17 is a parity obligation between two extraction paths
---

# Close the deferred low-severity drain rework findings

Source: deferred findings R3, R7, R10-R14 and R15-R22 in `docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md`. Anchors below were re-measured on master on 2026-11-28; the review's consolidated table recorded them at tip f7a6ac7. R5 and R23-R24 are out of scope: the review records them as accepted. R1 is out of scope: PRD 00180 owns it.

## Problem

The drain rework review passed with deferrals. Fifteen low-severity findings stay open in the review file. None loses data or breaks a documented contract today, but each leaves a diagnostic, a parity gap, a weak test or a narrow race that a later change can turn into a real defect.

## Solution

Fix each finding with the smallest change and pin it with a regression test that fails against the current code. Group the work by module so one task touches one file pair.

## Requirements

### Must have

Each item: review row, code anchor, required behavior.

- **R3** (review file line 102; `skills/use-qwen/scripts/eval_harness/trees.py:531-548`, `_discard_build`). When `staging.mkdir(parents=True)` fails part-way, treat `FileNotFoundError` from `rmdir` as "already gone" and keep walking up to `created_ancestor`. Test: make the mkdir of the deepest level fail; assert no directory the build created remains.
- **R7** (line 106; `skills/distil-memory/scripts/docket.py:254`, `_has_kept_entries_for_store`). Print the "no kept queue entries belong to store" warning only when the queue holds kept entries and none belongs to the store. Test: a queue with no kept entries prints no such warning.
- **R10** (line 109; `skills/distil-memory/scripts/docket.py:427`, `Path(args.store).exists()`). A `--store` path that exists but is not a directory prints `warning: store <path> is not a directory`. Move the filesystem probe inside the CLI's OSError handler. Test: a regular file at `--store` prints that warning.
- **R11** (line 110; `skills/distil-memory/scripts/docket.py:423-429`). Decide the warning from the queue already loaded for the `unpublished` call; never load the queue a second time. Test: patch the queue loader to count calls; the zero-result path loads it once.
- **R12** (line 111; `skills/glean/scripts/glean.py:77`). A volatile entry's `sha256`, when present, must be a non-empty string. Test: `sha256: 123` with a valid `decided` date is refused and the message names the ledger file.
- **R13** (line 112; `scripts/test_public_doc_paths.py:28`, `ENCODED_HOME_PREFIX`). The generic-name exception for `you` applies only when the text after `-Users-you` starts with `-git-`, `--` (an encoded dot-directory) or `-...`, or the token ends there, or the next character is outside `[\w-]`; any other continuation counts as personal. Test: `-Users-you` followed by `-alice-git-src` is flagged; `-Users-you-git-src-example`, `-Users-you--claude/x`, `-Users-you-...` and `-Users-you` at the end of a line still pass.
- **R14** (line 113; `skills/glean/scripts/test_glean_ledger.py:52`). The mixed-entry test asserts that the diagnostic contains the ledger file path.
- **R15** (line 114; `skills/glean/scripts/test_glean_ledger.py`, the non-string verdict test). Add the same non-string verdict case for the public ledger.
- **R16** (line 114; `skills/sweep-fix/scripts/test_sweep_scan.py:766`, `test_kill_all_kills_every_process_at_once_so_stalled_kills_do_not_add_up`). Lower the barrier timeout from 5 s to 1 s.
- **R17** (line 114; `skills/use-qwen/scripts/eval_harness/trees.py:333`, `_safe_mode`). When the owner execute bit is absent, clear group and other execute bits too, as `tarfile.data_filter` does. Test: a member with mode `0o655` lands with the same disk mode on both extraction paths.
- **R18** (line 114; `skills/use-qwen/scripts/eval_harness/trees.py:389`, `_set_index_modes`). Raise `TreeError` naming the member when a member that needs a mode change has no exact match among git's tracked names. Never skip it silently.
- **R19** (line 114; `skills/use-qwen/scripts/eval_harness/trees.py:685`). `contained()`, `hash_paths` and `overlay_oracle` call `_walk` at most once per call. Test: patch `_walk` to count calls on a multi-path call.
- **R20** (line 114; `skills/use-qwen/scripts/eval_harness/trees.py:448`). Translate tarfile.ReadError from `tarfile.open` and `getmembers`, and truncated-member read errors, into `TreeError`. Test: a truncated archive raises `TreeError` and leaves no staging directory.
- **R21** (line 114; `skills/use-qwen/scripts/eval_harness/evidence.py:120-130`, the `onexc` retry helper). Delete the duplicated read-only retry removal helper in `evidence.py`; call `trees._remove_tree` instead. Existing evidence tests stay green.
- **R22** (line 114; `skills/sweep-fix/scripts/sweep.py:244`, `_kill_tree`). Call `os.killpg` only while `proc.poll()` returns `None`. Test: a reaped process is not signalled.

### Nice to have

- None.

## Implementation

### Module: archive trees

- **Location**: `skills/use-qwen/scripts/eval_harness/trees.py`, `skills/use-qwen/scripts/eval_harness/evidence.py`, `skills/use-qwen/scripts/test_eval_tree_archive_staging.py`, `skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py`
- **Responsibility**: R3, R17-R21.
- **Exports**: `build_template`, `contained`, `hash_paths`, `overlay_oracle`, `_remove_tree`.

### Module: docket CLI

- **Location**: `skills/distil-memory/scripts/docket.py`, `skills/distil-memory/scripts/test_docket_unpublished.py`
- **Responsibility**: R7, R10, R11.
- **Exports**: `main`.

### Module: glean ledger

- **Location**: `skills/glean/scripts/glean.py`, `skills/glean/scripts/test_glean_ledger.py`
- **Responsibility**: R12, R14, R15.
- **Exports**: `load_ledgers`.

### Module: public doc scrub

- **Location**: `scripts/test_public_doc_paths.py`
- **Responsibility**: R13.
- **Exports**: `ENCODED_HOME_PREFIX`.

### Module: sweep kill

- **Location**: `skills/sweep-fix/scripts/sweep.py`, `skills/sweep-fix/scripts/test_sweep_scan.py`
- **Responsibility**: R16, R22.
- **Exports**: `_kill_tree`.

### Dependencies

- All five modules are independent foundations. No module depends on another.

## Tasks

### Phase 0: Foundation

- [ ] Archive trees: R3, R17, R18, R19, R20, R21, each with its test written first. - `uv run pytest skills/use-qwen/scripts -k "tree or evidence"` passes; each new test failed once against the unchanged code, recorded in the commit message.
- [ ] Docket CLI: R7, R10, R11. - `uv run pytest skills/distil-memory/scripts/test_docket_unpublished.py` passes.
- [ ] Glean ledger: R12, R14, R15. - `uv run pytest skills/glean/scripts/test_glean_ledger.py` passes.
- [ ] Public doc scrub: R13. - `uv run pytest scripts/test_public_doc_paths.py` passes.
- [ ] Sweep kill: R16, R22. - `uv run pytest skills/sweep-fix/scripts/test_sweep_scan.py` passes.

### Phase 1: Core

- [ ] Record each item as fixed in the Deferred items section of `docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md` and add CHANGELOG `Fixed` entries for R3, R10, R12, R17, R18, R20 and R22 (depends on: Phase 0). - `rg -n "R22.*fixed" docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md` finds the line.

## Success Criteria

- Every test named in Phase 0 passes.
- `uv run python scripts/gate.py` passes after the last task.
