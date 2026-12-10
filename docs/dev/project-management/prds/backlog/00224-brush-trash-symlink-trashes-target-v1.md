---
design: skip
default_model: sonnet
model_tier_rationale: four small edits in one script, each given as an exact rule that matches purge-devtmp's existing link handling; every check is a named pytest on real links
---
# brush trash of a symlink trashes its target

Source: agoge run 2026-12-06, finding 4 of 34 (MEDIUM, verified, lane walter), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-06.

## Problem

`main` in `skills/brush/scripts/trash_untracked.py` resolves each candidate path with `.resolve()`. That follows a symlink before the vetoes and before the move. So a request to trash a link moves the directory or file it points to, and leaves the link dangling. The checks follow the link too: `veto_reason` tests existence and walks a directory through the link, and `newest_mtime` reads the target's times. A dangling link cannot be trashed at all: it resolves to a missing path and is refused as `missing`.

purge-devtmp gets this right. Its `walk_store` reads links with lstat and never enters them, and `trash_file` moves the link object.

If unchanged: the tool trashes something other than what the user named. The target is restorable from the trash, but this is surprising, and it can reach a tracked target that the checks miss.

## Solution

Treat the named path as the object to trash, the way purge-devtmp does. Four edits, all in `skills/brush/scripts/trash_untracked.py`:

1. **Candidate path, in `main`.** Resolve only the parent and append the name.
   - `joined = cand if cand.is_absolute() else root / cand`.
   - When `joined.name` is `..` or empty, keep today's full resolve, `p = joined.resolve()`. Such a path names a directory, never a link.
   - Otherwise `p = joined.parent.resolve() / joined.name`.
   - The parent still resolves, so `sub/../x`, `./x` and an absolute path through a symlinked parent behave as today. A path whose parent escapes the repo is still refused as `outside repo`.
2. **Checks, in `veto_reason` and `newest_mtime`.** See the link, not its target.
   - Existence: `os.path.lexists(p)`. A dangling link is no longer `missing`.
   - When `p.is_symlink()`, skip the directory walk. Only the link moves, so the target's contents are not vetoed.
   - Age: `newest_mtime` returns `p.lstat().st_mtime` when `p.is_symlink()`. A link is judged by its own age, as purge-devtmp judges a directory link.
   - The static vetoes run on the link's own repo-relative path, so a tracked link is refused as `tracked`.
3. **Collision check, in `trash_dest`.** Test the destination with `os.path.lexists(dest)` instead of `.exists()`. A dangling link already in the trash then gets the `.dup<ts>` suffix instead of being replaced by the rename. Update the docstring sentence that names `.exists()` to name lexists.
4. **Move, in `relocate`.** No change. Its `shutil.move(str(root / rel), str(dest))` renames the link itself on one file system. The manifest row and the JSON `path` name the link ("buildlink"), never its target.

A link inside the repo that points outside it is now trashed as a link (before, it was refused as `outside repo`). Its target is never touched.

## Requirements

### Must have

- `--apply --min-age-days 0 scratch.log buildlink`, with `buildlink -> build`, reports `moved` paths "scratch.log" and "buildlink". Afterwards `build/` and its file are in place, "buildlink" is gone from the repo root, and the trash holds a link named "buildlink". Checked by `test_apply_moves_a_directory_symlink_and_leaves_its_target`.
- A dangling link is trashed as a link, with its link text unchanged. Checked by `test_apply_moves_a_dangling_symlink`.
- A fresh link to an old target is refused as too fresh. Checked by `test_symlink_age_comes_from_the_link_not_its_target`.
- A link to a directory that holds `.env` moves as a link, and the `.env` file stays in place unchanged. Checked by `test_apply_moves_a_link_to_a_directory_of_protected_files_and_leaves_them`.
- A link inside the repo that points to a directory outside it moves as a link, and the outside directory stays in place unchanged. Checked by `test_apply_moves_a_link_that_points_outside_the_repo`.
- A tracked link is refused as tracked under its own name. Checked by `test_main_refuses_a_tracked_symlink`.
- `trash_dest` adds the `.dup<ts>` suffix when a dangling link holds the destination. Checked by `test_trash_dest_appends_a_dup_suffix_when_a_dangling_link_holds_the_dest`.
- `test_main_refuses_an_absolute_path_that_escapes_through_a_symlink` and every other existing test in `skills/brush/scripts/test_brush_scripts.py` pass unchanged.
- `CHANGELOG.md` carries this line under `## [Unreleased]`, `### Fixed`:

```text
- **brush**: `trash_untracked.py` trashes a symlink itself, judged by its own age, instead of the file or directory it points to; a dangling link can now be trashed, and a link already in the trash is no longer replaced.
```

### Nice to have
- None.

## Implementation

### Module: brush trash path handling
- **Location**: `skills/brush/scripts/trash_untracked.py`, `skills/brush/scripts/test_brush_scripts.py`, `CHANGELOG.md`
- **Responsibility**: Trash the path the caller named, never what a link at that path points to.
- **Exports**: none new. `main`, `veto_reason`, `newest_mtime`, `trash_dest` and `relocate` keep their signatures.
- New symbols: `test_apply_moves_a_directory_symlink_and_leaves_its_target`, `test_apply_moves_a_dangling_symlink`, `test_symlink_age_comes_from_the_link_not_its_target`, `test_apply_moves_a_link_to_a_directory_of_protected_files_and_leaves_them`, `test_apply_moves_a_link_that_points_outside_the_repo`, `test_main_refuses_a_tracked_symlink`, `test_trash_dest_appends_a_dup_suffix_when_a_dangling_link_holds_the_dest`
- **Risk**: Callers may rely on resolving `./` and `..` forms. The parent still resolves, and a path that ends in `..` keeps the full resolve, so those forms behave as today. A path typed with a trailing slash (`buildlink/`) now names the link, because pathlib drops the slash. A caller who meant the target must name the target. A link to a directory of protected files is no longer refused, because only the link moves. Across file systems, shutil.move recreates the link at the destination; it never copies the target.

### Dependencies
- brush trash path handling: depends on PRD 00223. Both change `veto_reason` and its neighbours in `skills/brush/scripts/trash_untracked.py`, and both add tests and a CHANGELOG line. Build PRD 00223 first. PRD 00225 builds on this one.

## Test Strategy

Seven tests in `skills/brush/scripts/test_brush_scripts.py`, built on the `repo` fixture with `_old_file` and `_run_main`. Each creates real links with Path.symlink_to, as the existing `test_main_refuses_an_absolute_path_that_escapes_through_a_symlink` does. The tests that are not about age pass `--min-age-days 0`, because a link made in the test is fresh. Each new test except the `trash_dest` one fails on the unmodified code, because the old code reports the target's path, refuses the link as `missing`, as `outside repo` or by the target's contents, or moves the old target. The `trash_dest` test fails because `.exists()` is false for a dangling link.

The finding's evidence, verbatim:

```
`--apply scratch.log buildlink` (`buildlink -> build`) gave `"moved": [... {"path": "build", ...}]`. Afterwards `buildlink` dangled and `build/` was in `.trash/`.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_apply_moves_a_directory_symlink_and_leaves_its_target`. Create an old `scratch.log` and an old `build/out.o`, and the link `buildlink -> build`. Run `--apply --min-age-days 0 scratch.log buildlink`. Assert that the `moved` paths are "scratch.log" and "buildlink" in that order. Assert that `build/out.o` still exists and that nothing named "buildlink" is left at the repo root. Assert that the trash entry for "buildlink" is a link, and that the manifest row for it names "buildlink" in its third field. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k directory_symlink_and_leaves_its_target` fails on the unmodified code.
- [ ] Add `test_apply_moves_a_dangling_symlink`: the link `stale -> missing-target` and `--apply --min-age-days 0 stale`. Assert that "stale" is moved, and that the trash entry is a link whose link text is "missing-target". Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k moves_a_dangling_symlink` fails on the unmodified code.
- [ ] Add `test_symlink_age_comes_from_the_link_not_its_target`: an old `build/out.o`, a fresh link `buildlink -> build`, and `--apply buildlink` with the default minimum age. Assert that "buildlink" is refused with a reason that starts with "too fresh", and that both the link and `build/` remain. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k link_not_its_target` fails on the unmodified code.
- [ ] Add `test_apply_moves_a_link_to_a_directory_of_protected_files_and_leaves_them`: an old `sdir/.env` with content "TOKEN=x", the link `envlink -> sdir`, and `--apply --min-age-days 0 envlink`. Assert that "envlink" is moved and that `sdir/.env` still reads "TOKEN=x". Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k directory_of_protected_files_and_leaves_them` fails on the unmodified code.
- [ ] Add `test_apply_moves_a_link_that_points_outside_the_repo`: a directory beside the repo that holds a sentinel file, the link "outlink" to it inside the repo, and `--apply --min-age-days 0 outlink`. Assert that "outlink" is moved and that the sentinel still exists with its content. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k link_that_points_outside_the_repo` fails on the unmodified code.
- [ ] Add `test_main_refuses_a_tracked_symlink`: commit the link `trackedlink -> tracked.log`, then run `--apply --min-age-days 0 trackedlink`. Assert that the one refused entry has path "trackedlink" and a reason that starts with "tracked", and that the link is still there. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k refuses_a_tracked_symlink` fails on the unmodified code.
- [ ] Add `test_trash_dest_appends_a_dup_suffix_when_a_dangling_link_holds_the_dest`: put a dangling link at `docs/dev/tmp/.trash/2026-07-13/old_junk.log` under `tmp_path`. Assert that the name `trash_dest` returns for "old_junk.log" starts with "old_junk.log.dup". Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k dangling_link_holds_the_dest` fails on the unmodified code.
- [ ] Make the four edits in the Solution (depends on: previous tasks) - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k "symlink or dangling_link or link_that_points_outside or directory_of_protected_files"` passes.
- [ ] Add the CHANGELOG line from Requirements under `## [Unreleased]`, `### Fixed` (depends on: previous task) - Acceptance: `rg -c "trashes a symlink itself" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/brush/scripts/test_brush_scripts.py` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exits 0.
- `uv run python scripts/gate.py` passes.
