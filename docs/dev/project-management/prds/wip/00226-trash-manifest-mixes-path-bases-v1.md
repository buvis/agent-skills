---
design: skip
default_model: opus
model_tier_rationale: a byte-level manifest row format shared by two tools and a restore doc changes, and old mixed rows must stay readable without migration
---
# The shared trash manifest mixes two path bases

Source: agoge run 2026-12-06, finding 6 of 34 (MEDIUM, verified, lane heidi), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-06.

## Problem

brush (`note_manifest` in `skills/brush/scripts/trash_untracked.py`) and purge-devtmp (`trash_file` in `skills/purge-devtmp/scripts/purge_devtmp.py`) append rows to one `docs/dev/tmp/.trash/manifest.tsv`. The third column, the original path, has two bases:

- brush writes it relative to the repo root;
- purge-devtmp writes it relative to `docs/dev/tmp`.

The restore recipe in `skills/purge-devtmp/SKILL.md` assumes the second base for every row. Following it on a brush row moves a file that came from the repo root to `docs/dev/tmp/<path>`.

Done PRD 00106 aligned only the fourth column, the trash path: both tools now write it relative to `docs/dev/tmp`. This PRD keeps that and fixes the third column.

If unchanged: a manual restore puts brush files in the wrong place without any warning. This is likely whenever someone restores a brush row by the doc.

## Solution

Both tools write the original path relative to the repo root.

1. **purge-devtmp.** `trash_file` writes `docs/dev/tmp/` in front of the store-relative path in the third column. The full row becomes `f"{batch}\tstale-temp\tdocs/dev/tmp/{rel.as_posix()}\t{destination.relative_to(store).as_posix()}\n"`. The fourth column stays store-relative (`.trash/<batch>/...`), as PRD 00106 decided. The store is always `<repo>/docs/dev/tmp`, also when it is a linked store, so the prefix is a constant. `empty_old_trash` reads only the first field and needs no change. `path_has_unsafe_characters` is unchanged.
2. **brush.** No code change: `note_manifest` already writes the repo-relative path. Replace the restore sentence at the end of the module docstring of `trash_untracked.py` ("Restore: mv docs/dev/tmp/<fourth field> back to the original path (second to last manifest column).") with:

```text
Restore, from the repo root: mv docs/dev/tmp/<fourth field> <third field>.
The third field is repo-relative in rows from both brush and purge-devtmp.
```

3. **Old rows.** Do not migrate or rewrite existing manifest rows. The doc explains them.
4. **Restore doc.** In `skills/purge-devtmp/SKILL.md`, replace the paragraph that starts "The manifest at `docs/dev/tmp/.trash/manifest.tsv` records" with this paragraph. Keep the line breaks as given:

```text
The manifest at `docs/dev/tmp/.trash/manifest.tsv` records date, rule,
original path, and trash path. brush appends to the same manifest. In the
rows both tools write, the original path is relative to the repo root and the
trash path is relative to `docs/dev/tmp`. Pruning may have removed the
original parent directory, for a trashed file or a trashed directory unit
alike. From the repo root, create it before moving the path back:
```

Replace the two lines of the bash block that follows with:

```text
mkdir -p <original path's parent>
mv docs/dev/tmp/<trash path> <original path>
```

Add this paragraph directly after that bash block:

```text
Rows written before this format change can hold the old base. A
`stale-temp` row whose original path does not start with `docs/dev/tmp/` is
relative to `docs/dev/tmp`: put `docs/dev/tmp/` in front of it before you use
the commands above. Every other row's original path is already relative to
the repo root.
```

## Requirements

### Must have

- A row that purge-devtmp writes for `docs/dev/tmp/nested/old.txt` has `docs/dev/tmp/nested/old.txt` as its third field and `.trash/<batch>/nested/old.txt` as its fourth. Following the new recipe from the repo root puts the file back. Checked by `test_manifest_original_path_is_repo_relative`.
- One manifest holds a brush row for `sub/x.log` and a purge-devtmp row for `docs/dev/tmp/sub/x.log`. Following the new recipe for every row puts each file back where it came from, with its content. Checked by `test_restore_recipe_puts_rows_from_both_tools_back_in_place`.
- The four existing assertions on purge-devtmp's third field show the new base, and nothing else in their tests changes. The tests are `test_apply_moves_to_trash_and_records_manifest`, `test_nested_repo_fixture_moves_as_one_unit`, `test_apply_classifies_empty_repository_units_by_their_own_age` and `test_apply_trashes_the_directory_symlink_and_leaves_the_target_untouched`, all in `skills/purge-devtmp/scripts/test_purge_devtmp.py`. This is the intended format change, not a weakened test.
- `test_brush_and_purge_devtmp_manifest_rows_share_one_store_base` and every test in `skills/purge-devtmp/scripts/test_purge_devtmp_manifest.py` pass unchanged.
- `skills/purge-devtmp/SKILL.md` carries the new recipe and the old-row paragraph, and no longer carries the old recipe line.
- `CHANGELOG.md` carries this line under `## [Unreleased]`, `### Changed`:

```text
- **purge-devtmp**: manifest rows now record the original path relative to the repo root (`docs/dev/tmp/<path>`), like brush rows, so one restore command works for rows from either tool; SKILL.md explains how to read older rows.
```

### Nice to have
- None.

## Implementation

### Module: manifest original-path base
- **Location**: `skills/purge-devtmp/scripts/purge_devtmp.py`, `skills/purge-devtmp/scripts/test_purge_devtmp.py`, `skills/purge-devtmp/SKILL.md`, `skills/brush/scripts/trash_untracked.py`, `skills/brush/scripts/test_brush_scripts.py`, `CHANGELOG.md`
- **Responsibility**: Give the third manifest column one base, the repo root, in every new row from both tools.
- **Exports**: none new. `trash_file` and `note_manifest` keep their signatures.
- New symbols: `test_manifest_original_path_is_repo_relative`, `test_restore_recipe_puts_rows_from_both_tools_back_in_place`
- **Risk**: This is a format change for purge rows. Old manifests keep mixed rows until their batches age out (30 days by default), so the doc must explain both bases, and it does. The old-row rule keys on the `stale-temp` rule name and the `docs/dev/tmp/` prefix. It misreads one rare case: an old purge row for a file that sat in a `docs/dev/tmp/` folder inside the store itself. A brush run with `--rule stale-temp` would also blur the rule name. Both are accepted. A script that reads the third column of purge rows must handle the new prefix. No such reader exists in this repo: `empty_old_trash` reads only the first field.

### Dependencies
- manifest original-path base: depends on PRD 00225. Both edit `skills/purge-devtmp/SKILL.md`, `skills/purge-devtmp/scripts/test_purge_devtmp.py`, `skills/brush/scripts/test_brush_scripts.py` and `CHANGELOG.md`. Build PRDs 00223, 00224 and 00225 first, in that order; this is the last of the four.

## Test Strategy

`test_manifest_original_path_is_repo_relative` (in `skills/purge-devtmp/scripts/test_purge_devtmp.py`) runs `process_store` with `--apply` semantics on an old `nested/old.txt` and reads the one row. `process_store` prunes the emptied `nested/` folder, so the test also proves that the recipe's `mkdir -p` step is needed.

`test_restore_recipe_puts_rows_from_both_tools_back_in_place` (in `skills/brush/scripts/test_brush_scripts.py`) replays the evidence. It imports purge-devtmp the way `test_brush_and_purge_devtmp_manifest_rows_share_one_store_base` does. On the unmodified code, both rows name "sub/x.log", so the second restore lands on the first, and `docs/dev/tmp/sub/x.log` is never restored.

The finding's evidence, verbatim:

```
In one manifest, rows `brush-junk sub/x.log` and `stale-temp sub/x.log` came from different directories. Following SKILL.md lines 45-52 on the brush row moves the repo-root file to `docs/dev/tmp/sub/x.log`.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_manifest_original_path_is_repo_relative` to `skills/purge-devtmp/scripts/test_purge_devtmp.py`. Use `repo_store` and an old file `nested/old.txt` with content "x". Run `process_store` with apply and read the single manifest row. Assert that its third field is "docs/dev/tmp/nested/old.txt" and its fourth is ".trash/<batch>/nested/old.txt". Then follow the recipe from the repo: create the parent of the third field, and move the store path named by the fourth field onto the repo path named by the third. Assert that `nested/old.txt` in the store reads "x" again. Watch it fail - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k original_path_is_repo_relative` fails on the unmodified code.
- [ ] Add `test_restore_recipe_puts_rows_from_both_tools_back_in_place` to `skills/brush/scripts/test_brush_scripts.py`. Create `docs/dev/tmp/sub/x.log` with content "purge" and trash it with purge-devtmp's `trash_file` (batch "2026-07-13"). Then create an old `sub/x.log` at the repo root with content "brush" and trash it through `_run_main` with `--apply`. For each manifest row, in file order, follow the recipe from the repo root. Assert that `sub/x.log` reads "brush" and `docs/dev/tmp/sub/x.log` reads "purge". Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k rows_from_both_tools_back_in_place` fails on the unmodified code.
- [ ] Change the third field in `trash_file` as the Solution states. Update the four named assertions in `skills/purge-devtmp/scripts/test_purge_devtmp.py` to the `docs/dev/tmp/` prefix and change nothing else (depends on: previous tasks) - Acceptance: `uv run pytest skills/purge-devtmp/scripts skills/brush/scripts/test_brush_scripts.py -k "manifest or original_path or back_in_place or moves_as_one_unit or own_age or directory_symlink"` passes.
- [ ] Replace the restore sentence in the module docstring of `skills/brush/scripts/trash_untracked.py` as the Solution states (depends on: previous task) - Acceptance: `rg -c "repo-relative in rows from both brush and purge-devtmp" skills/brush/scripts/trash_untracked.py` prints 1.
- [ ] Rewrite the restore section of `skills/purge-devtmp/SKILL.md` as the Solution states (depends on: previous task) - Acceptance: `rg -qF "mv docs/dev/tmp/<trash path> <original path>" skills/purge-devtmp/SKILL.md` and `rg -q "does not start with" skills/purge-devtmp/SKILL.md` exit 0, and `rg -qF "docs/dev/tmp/<original path>" skills/purge-devtmp/SKILL.md` exits 1.
- [ ] Add the CHANGELOG line from Requirements under `## [Unreleased]`, `### Changed` (depends on: previous task) - Acceptance: `rg -c "record the original path relative to the repo root" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/purge-devtmp/scripts skills/brush/scripts/test_brush_scripts.py` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/purge-devtmp` and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exit 0.
- `uv run python scripts/gate.py` passes.
