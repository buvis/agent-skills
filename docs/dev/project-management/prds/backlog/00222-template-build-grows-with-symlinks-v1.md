---
design: skip
default_model: opus
model_tier_rationale: Refactor inside the security-critical archive containment code; the shared link index must be built with the same fold mode as every walk that reads it, or an alias check silently weakens.
---
# use-qwen template build cost grows with members times symlinks: 1,000 links in 10,000 files take 11 s

Source: agoge run 2026-12-06, finding 9 of 34 (MEDIUM, verified, lane peggy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

Building an eval template rebuilds the same link data over and over. In
`skills/use-qwen/scripts/eval_harness/trees.py`:

- `_land` builds its link lookup (every link name, folded under `_fold` when
  `fold=True`) on every call, and again on every recursive hop through a link.
- `_ancestor_crossing` calls `_land` for every proper prefix of every member,
  and `_refuse_colliding_landings` calls it once or twice per member. Each call
  pays one fold per archive link before it walks a single segment.
- `_lay_links_typed` calls `_symlink_targets_a_directory(member, members)` for
  every symlink, and each call rebuilds the links map and the folded directory
  set from every member of the archive.

So the cost grows with members times links. peggy measured 865x the folds for
100x the links. If unchanged: `vet` on a large real repo with many symlinks is
slow, the cost compounds with repo size, and no budget is stated.

## Solution

Build the folded link index and the folded directory set once per archive, and
pass them in. Behaviour, refusals and messages stay exactly as they are.

- Add `_link_index(links, *, fold)` to `trees.py`. It returns the dict `_land`
  builds today: `{(_fold(key) if fold else key): key for key in links}`.
- Give `_land` a keyword-only `index: dict[str, str] | None = None`. When it is
  None, `_land` builds `_link_index(links, fold=fold)` itself, so one-off
  callers (`_place`, the direct `_land` call in
  `skills/use-qwen/scripts/test_eval_tree_links.py`) behave as today. The
  recursive call always passes the index it already holds. Contract, stated in
  the docstring: a caller that passes `index` built it from the same `links`
  with the same `fold`.
- `_refuse_duplicate_or_crossing_members` builds the folded index once, right
  after its `links` map, and passes it to `_refuse_colliding_landings`,
  `_ancestor_crossing` and the `.git` link check PRD 00221 adds. That check
  walks raw as well as folded; build the raw index once too, with
  `_link_index(links, fold=False)`, and pass each walk the index of its own
  fold mode.
- Add `_archive_directories(members)`. It returns the folded directory set
  `_symlink_targets_a_directory` builds today: every directory member, `.`,
  and every proper ancestor of every member, each through `_fold`.
- `_symlink_targets_a_directory` takes `(member, links, index, directories)`
  instead of `(member, members)`. `_lay_links_typed` builds `links`, the folded
  index and `_archive_directories(members)` once, before its loop.
- `_refuse_escaping_links` (behind `fresh_clone`) builds its raw index once and
  passes it to each `_land` call.

`_place` stays as it is: it runs per declared path, not per archive member, and
already shares one links map across a `hash_paths` or `overlay_oracle` call.

## Requirements

### Must have
- On archives of 200 files under `pkg/` plus root links `l<i> -> pkg/f<i>.txt`, the number of `_fold` calls `trees.py` makes in `_extract_bundle`, divided by the archive's member count, is less than twice as large at 160 links as at 20 links. Today it is 9.1 times as large (628.1 against 68.9 folds per member).
- Every existing tree, link and containment test passes unchanged: `uv run pytest skills/use-qwen/scripts -k tree` with no existing test edited.
- `_land(links, path)` called without `index` returns and raises exactly what it does today.
- `CHANGELOG.md` gains, under `[Unreleased]` / `### Changed`: `- **use-qwen**: a template build checks archive links against one link index and one directory set per archive, so its cost grows with members plus links instead of members times links.`

### Nice to have
- None.

## Implementation

### Module: template link index
- **Location**: `skills/use-qwen/scripts/eval_harness/trees.py`, `skills/use-qwen/scripts/test_eval_tree_links_typed.py`, `CHANGELOG.md`
- **Responsibility**: build each archive's link index and directory set once and share them across every landing walk.
- **Exports**: none. `build_template`, `fresh_clone` and `contained` keep their signatures.
- New symbols: `_link_index`, `_archive_directories`, `test_template_build_folds_grow_linearly_with_links`
- **Risk**: this is the containment code that PRDs 00131 and 00221 hardened. An index built with the wrong fold mode, or shared between two different `links` maps, would let a case or Unicode alias of a link pass unseen while every count looks better. The full use-qwen tree tests are the guard, and none of them may be edited to pass.

### Dependencies
- template link index: Depends on PRD 00221 (finding 13), which lands first. It adds the `.git` link check to `_refuse_duplicate_or_crossing_members` and the `.git` landing refusal to `_place`; this PRD then passes the shared indexes into that check. Security fix first, speed second.

## Test Strategy

`test_template_build_folds_grow_linearly_with_links` counts work, not wall
time. `trees.py` imports `_fold` by name, so `monkeypatch.setattr(trees, "_fold", counting)`
with a wrapper that increments a counter and calls the real `_fold` counts
every fold the module makes (folds inside `trees_names.py` stay uncounted,
which is fine: they are per name, not per link). The test builds two archives
with `_crafted_tar`: one directory `pkg`, 200 files `pkg/f<i>.txt`, and 20 or
160 root symlinks `l<i> -> pkg/f<i>.txt`. It runs `trees._extract_bundle` on
each into its own `tmp_path` subdirectory, divides each fold count by that
archive's member count, and asserts the 160-link figure is less than twice the
20-link figure. It carries `NEEDS_SYMLINKS`, because `_extract_bundle` lays the
links. A counter is host-independent, so the test cannot flake on a slow
runner the way a timing bound would.

Finding evidence, verbatim:

```
10,000 files with 0 links: 50,300 folds, 5.4 s. 100 files with 1,000 links: 5,507,800 folds. 10,000 files with 1,000 links: 35,257,300 folds, 11.4 s. 100x the links gave 865x the folds.
```

Re-measured on 2026-12-10 with the test's own shape (folds in `_extract_bundle`,
files under `pkg/`, root links), against the current code and against a scratch
copy of `trees.py` patched as the Solution describes:

```
files  links  members  current folds  patched folds
  200     20      221         15,223          1,424
  200    160      361        226,763          2,964
 1000    100    1,101        356,103          7,104
 1000    400    1,401      2,009,403         10,404
per member, 160 links vs 20 links: current 628.1 / 68.9 = 9.1x, patched 8.2 / 6.4 = 1.3x
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_template_build_folds_grow_linearly_with_links` to `skills/use-qwen/scripts/test_eval_tree_links_typed.py`; watch it fail - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_links_typed.py -k folds_grow_linearly` fails on the unmodified code.
- [ ] Add `_link_index`, give `_land` its `index` keyword, and pass one folded index through `_refuse_duplicate_or_crossing_members`, `_refuse_colliding_landings`, `_ancestor_crossing` and the PRD 00221 `.git` link check, and one raw index through `_refuse_escaping_links` (depends on: previous task) - Acceptance: `uv run pytest skills/use-qwen/scripts -k tree` passes.
- [ ] Add `_archive_directories`, change `_symlink_targets_a_directory` to take the shared `links`, index and directory set, and build them once in `_lay_links_typed` (depends on: previous task) - Acceptance: `uv run pytest skills/use-qwen/scripts/test_eval_tree_links_typed.py -k folds_grow_linearly` passes, and `uv run pytest skills/use-qwen/scripts -k tree` passes.
- [ ] Add the Changed line to `CHANGELOG.md` under `[Unreleased]` - Acceptance: `rg -n "one link index and one directory set per archive" CHANGELOG.md` prints exactly one line, starting with `- **use-qwen**:`.

## Success Criteria

- `uv run pytest skills/use-qwen/scripts/test_eval_tree_links_typed.py -k folds_grow_linearly` passes.
- `uv run pytest skills/use-qwen` passes, and `git diff` shows no edit to any existing test function.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/use-qwen` passes.
- The project's full test gate, `uv run python scripts/gate.py`, ends with `EXIT 0`.
