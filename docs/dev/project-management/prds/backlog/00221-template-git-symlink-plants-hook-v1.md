---
design: skip
default_model: opus
model_tier_rationale: Security containment in the template archive and write path; a landing predicate over raw and folded link walks must refuse every `.git` alias without refusing look-alike names.
---
# An eval template symlink to .git lets an oracle overlay plant a git hook that runs on commit

Source: agoge run 2026-12-06, finding 13 of 34 (MEDIUM, mocked, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A plus B on 2026-12-10.

## Problem

Template extraction refuses an archive member whose own name has a `.git`
component, but it never asks where a symlink member points. In
`skills/use-qwen/scripts/eval_harness/trees.py`, `_refuse_duplicate_or_crossing_members`
calls `_names_a_git_directory` on each member name only, so `alias -> .git`
passes `_extract_bundle` and `_seal_template`, and the sealed template carries
the link into every clone.

The write side has the same gap. `_place` (behind `contained`, `hash_paths` and
`overlay_oracle`) lands a path through the clone's links and refuses only a
landing that leaves the tree. A landing inside the clone's own `.git` is inside
the tree, so `overlay_oracle` with the oracle path `alias/hooks/post-commit`
writes a hook into `.git/hooks`, and `commit_all` runs it on the next commit.
The direct spelling `.git/hooks/post-commit` is not refused either.

If unchanged: a hostile or careless task template runs code on the operator's
machine during an eval. The attack needs a crafted template, but the harness
exists to run third-party-shaped tasks.

## Solution

Two refusals, both raising the existing `TreeError`, both judged with the rule
the archive already uses for member names: `_names_a_git_directory` in
`skills/use-qwen/scripts/eval_harness/trees_names.py` (any case, trailing dots
or spaces, the NTFS short name `git~1`). No new name rule.

**A. Archive vetting refuses a symlink that lands in a git directory.** Add
`_refuse_links_into_git(members, links)` to `trees.py` and call it at the end of
`_refuse_duplicate_or_crossing_members`, after `_ancestor_crossing`. For every
symlink member it lands the link's target from the link's own directory,
`posixpath.join(posixpath.dirname(member.name), member.linkname)`, through the
archive's `links` map with `_land`, twice: once raw (`fold=False`) and once
folded (`fold=True`). If `_names_a_git_directory` is true for either landing,
it raises `TreeError("%s points into a git directory" % member.name)`. A chain
(`a -> b`, `b -> .git`) is judged by where it ends, because `_land` follows it.
A `TreeError` that `_land` raises itself (escape, cycle) propagates unchanged.

**B. The write point refuses any landing in a git directory.** In `_place`,
keep the folded landing that is computed today and discarded. If
`_names_a_git_directory` is true for the raw landing or for the folded landing,
raise `TreeError("%s lands in a git directory" % relpath)` before returning.
This covers `contained`, `hash_paths` and `overlay_oracle` at once. The packet
named the first component; this PRD checks every component, which includes the
first. Git cannot track a path with a `.git` component anywhere, so no path a
task can legitimately declare is lost.

The folded check is what closes the case-alias route: with `alias -> .git` on
disk, the raw walk of `ALIAS/hooks/post-commit` lands on `ALIAS/hooks/post-commit`,
which a case-insensitive host opens through the link.

A template sealed before this fix may still carry such a link. B refuses every
harness write and hash through it; re-vetting the task rebuilds the template
through A.

Names that only resemble git stay legal: `.github`, `.gitignore`, `.gitkeep`,
and links to them.

## Requirements

### Must have
- `_refuse_duplicate_or_crossing_members` raises `TreeError` matching "points into a git directory" for a symlink member whose target lands in `.git`, `.GIT/hooks`, `git~1` or `.git.`, through a relative climb (`pkg/alias -> ../.git`) or through a chain (`a -> b`, `b -> .git`).
- `build_template` refuses each of those archives on both tar seams (with and without `data_filter`), leaves no staging tree, and changes nothing outside the destination.
- `contained` raises `TreeError` matching "lands in a git directory" for `.git/hooks/post-commit`, `.GIT/config`, `git~1/config` and `.git./config`, and, with `alias -> .git` and `here -> .` on disk, for `alias/hooks/post-commit`, `ALIAS/hooks/post-commit` and `here/.git/hooks/post-commit`.
- `overlay_oracle` with the oracle path `alias/hooks/post-commit` over a clone holding `alias -> .git` raises `TreeError`, writes no `post-commit` into the clone's `.git/hooks`, and a following `commit_all` leaves no hook marker.
- An archive with `.github/ci.yml`, `.gitignore`, `ci -> .github` and `ignore -> .gitignore` still seals, and `contained` still places `.github/workflows/ci.yml`, `.gitignore` and `pkg/.gitkeep` at the root-relative path they name.
- `CHANGELOG.md` gains, under `[Unreleased]` / `### Fixed`: `- **use-qwen**: template extraction refuses a symlink that lands in \`.git\` (any case, NTFS trailing dots or spaces, \`git~1\`), and \`contained()\` refuses any path that lands there, so an eval task's oracle overlay can no longer plant a git hook that runs on the next commit.`

### Nice to have
- None.

## Implementation

### Module: template and write-point containment
- **Location**: `skills/use-qwen/scripts/eval_harness/trees.py`, `skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py`, `CHANGELOG.md`
- **Responsibility**: refuse every archive link and every harness write or hash that lands in the clone's `.git`.
- **Exports**: none new. `contained`, `hash_paths` and `overlay_oracle` keep their signatures and gain one refusal.
- New symbols: `_refuse_links_into_git`, `LINKS_INTO_GIT`, `test_archive_vetting_refuses_a_link_that_lands_in_a_git_directory`, `test_build_template_refuses_a_link_that_lands_in_a_git_directory`, `test_build_template_seals_a_link_to_a_name_that_only_resembles_git`, `test_contained_refuses_a_path_that_names_the_git_directory`, `test_contained_refuses_a_path_through_a_link_that_lands_in_the_git_directory`, `test_contained_still_places_a_name_that_only_resembles_git`, `test_overlay_oracle_refuses_an_oracle_path_through_a_link_to_git`
- **Risk**: two more `_land` walks per archive symlink in a path whose cost already grows with members times links (finding 9, PRD 00222, which lands after this one and builds the shared link index). A `.git` landing in `hash_paths` now raises inside `prove_state` and the gates; only crafted input reaches that. The NTFS spellings `.git.` and `.git ` are refused on every host, as the archive rule already does for member names.

### Dependencies
- template and write-point containment: No dependencies (foundation). PRD 00222 (finding 9) depends on this PRD and must land after it.

## Test Strategy

The regression tests drive the product functions on temporary trees, the same
level trudy probed. `LINKS_INTO_GIT` is one parametrize list of archive member
sets (in the `_crafted_tar` tuple shape the file already uses), shared by the
vetting test and the both-seams build test. The link cases for `contained` and
`overlay_oracle` carry `NEEDS_SYMLINKS`; the direct-spelling cases need no link
and run on every host. The two tests whose names end in only_resembles_git are controls: they
pass before and after, and fail only if the refusal grows too wide.

The evidence is mocked: trudy called `_extract_bundle`, `_seal_template`,
`overlay_oracle` and `commit_all` on crafted tars, not the full `vet` CLI. The
unmocked check is a `run_eval_harness.py vet` against a task repo whose pre-task
tree carries `alias -> .git` and whose `spec.json` lists `alias/hooks/post-commit`
as oracle; run it in a scratch repo only.

Finding evidence, verbatim:

```
`alias -> .git` passed `_extract_bundle` and `_seal_template`. `overlay_oracle(..., ['alias/hooks/post-commit'])` gave `hook landed in .git: True`. `commit_all` then gave `HOOK-MARKER exists: True`.
```

Re-run on 2026-12-10 against the current code (archive vetting on one
`alias -> .git` member, then `contained` on a scratch tree holding `.git/hooks`
and that link):

```
vetting accepted alias -> .git
alias/hooks/post-commit -> .git/hooks/post-commit
.git/hooks/post-commit -> .git/hooks/post-commit
ALIAS/hooks/post-commit -> ALIAS/hooks/post-commit
```

The last line is the case-alias route: raw, it reads as a plain directory; on
macOS or Windows it opens `alias` and lands in `.git/hooks`.

## Tasks

### Phase 0: Fix
- [ ] Add `LINKS_INTO_GIT`, `test_archive_vetting_refuses_a_link_that_lands_in_a_git_directory` and `test_build_template_refuses_a_link_that_lands_in_a_git_directory` (both seams via `SEAMS` and `_assert_refused_on_seam`) to `skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py`; watch them fail - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py -k "link_that_lands_in_a_git_directory"` fails on the unmodified code.
- [ ] Add `test_contained_refuses_a_path_that_names_the_git_directory`, `test_contained_refuses_a_path_through_a_link_that_lands_in_the_git_directory` and `test_overlay_oracle_refuses_an_oracle_path_through_a_link_to_git` to the same file; watch them fail - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py -k "contained_refuses or overlay_oracle_refuses"` fails on the unmodified code.
- [ ] Add the controls `test_build_template_seals_a_link_to_a_name_that_only_resembles_git` and `test_contained_still_places_a_name_that_only_resembles_git` to the same file - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py -k "only_resembles_git"` passes on the unmodified code.
- [ ] Add `_refuse_links_into_git` to `skills/use-qwen/scripts/eval_harness/trees.py` and call it from `_refuse_duplicate_or_crossing_members` (depends on: the first task) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py -k "link_that_lands_in_a_git_directory or only_resembles_git"` passes.
- [ ] Refuse a raw or folded landing in a git directory in `_place`, and say so in the `contained` docstring (depends on: the second task) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py -k "contained_refuses or overlay_oracle_refuses or only_resembles_git"` passes.
- [ ] Add the Fixed line to `CHANGELOG.md` under `[Unreleased]` - Acceptance: `rg -n "refuses a symlink that lands in" CHANGELOG.md` prints exactly one line, starting with `- **use-qwen**:`.

## Success Criteria

- `uv run pytest skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py` passes.
- `uv run pytest skills/use-qwen` passes, every existing tree and containment test included.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/use-qwen` passes.
- The project's full test gate, `uv run python scripts/gate.py`, ends with `EXIT 0`.
