---
design: skip
default_model: sonnet
model_tier_rationale: one private function changes by an exact rule (fold case on both sides of every veto); every check is a named pytest that fails loudly
---
# brush trash moves tracked files and .git internals when the path case differs

Source: agoge run 2026-12-06, finding 1 of 34 (HIGH, verified, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-06.

## Problem

`skills/brush/scripts/trash_untracked.py` decides whether a path is safe to trash in `_static_veto`, and every check there is case-sensitive:

- the tracked-file set from `load_tracked` (git's own spelling);
- the `PROTECT_PREFIXES` (`docs/`, `doc/`, `docs/dev/project-management/`, `.git/`);
- the `PROTECT_SUFFIXES` (`.md`, `.rst`, `.txt`, `.adoc`).

On a case-insensitive disk (the macOS and Windows default), `DOCS/...`, `.GIT/...`, `SRC/keep.py` or `notes.MD` passes every check yet names the protected file, and `--apply` moves it into the trash. Only the `PROTECT_GLOBS` check already lower-cases the name.

If unchanged: a typo or an agent-chosen path can move tracked work, a project record, or `.git/config` or the `.git` head file, which breaks the repo. Unlikely per run, but the damage is severe and an agent may not notice it.

## Solution

Fold case on both sides of every comparison in `_static_veto`. Lower-case with `.lower()`, as the operator chose.

1. Compute `folded = rel.lower()` once at the top of `_static_veto`.
2. Tracked: refuse when any tracked entry `t` satisfies `t.lower() == folded` or `t.lower().startswith(folded + "/")`. Reason text unchanged: `tracked (use git rm via a reviewed commit instead)`.
3. Prefix: refuse when `folded.startswith(PROTECT_PREFIXES)`. The prefixes are already lower case. Reason text unchanged: `protected path (docs/dev/project-management, docs, .git)`.
4. Suffix: refuse when `PurePosixPath(folded).suffix in PROTECT_SUFFIXES`. Reason text unchanged: `documentation suffix - never auto-trashed`.
5. Name globs: unchanged.

Nothing else changes:

- `load_tracked` keeps returning git's spelling. Only the comparison folds.
- The JSON `path` field keeps the spelling the caller typed (after `normalise_rel`).
- `veto_reason` keeps its signature. Its directory walk already passes each child path through `_static_veto`, so children fold too.
- The rule is the same on every OS. A case-sensitive disk now also refuses an untracked `Docs/x.bin` or `Src/keep.py` (the accepted cost of option A).

## Requirements

### Must have

- In a repo where `docs/dev/project-management/record.json` exists, `src/keep.py` is tracked and `.git/description` exists, `trash_untracked.py --apply DOCS/dev/project-management/record.json .GIT/description SRC/keep.py notes.MD` moves nothing. Each path is refused with the reason its lower-case form gets. No manifest is written. Checked by `test_main_refuses_protected_and_tracked_paths_typed_in_another_case`.
- `_static_veto` returns the tracked, protected-path or documentation-suffix reason for a spelling that differs from a protected one only in case, on any disk. Checked by `test_static_veto_folds_case_before_every_check`.
- A mixed-case junk name that matches nothing protected after folding still passes the veto. Checked by `test_veto_permits_a_mixed_case_junk_name`.
- Every existing test in `skills/brush/scripts/test_brush_scripts.py` passes unchanged.
- `CHANGELOG.md` carries this line under `## [Unreleased]`, `### Fixed`:

```text
- **brush**: `trash_untracked.py` folds case before its vetoes, so `DOCS/...`, `.GIT/...`, `SRC/keep.py` or `notes.MD` typed on a case-insensitive disk is refused instead of moving a project record, `.git` internals or a tracked file.
```

### Nice to have
- None.

## Implementation

### Module: brush trash vetoes
- **Location**: `skills/brush/scripts/trash_untracked.py`, `skills/brush/scripts/test_brush_scripts.py`, `CHANGELOG.md`
- **Responsibility**: Refuse a path whose case-folded form is tracked or protected.
- **Exports**: none new. `_static_veto`, `veto_reason` and `load_tracked` keep their signatures.
- New symbols: `test_static_veto_folds_case_before_every_check`, `test_main_refuses_protected_and_tracked_paths_typed_in_another_case`, `test_veto_permits_a_mixed_case_junk_name`
- **Risk**: On a case-sensitive disk (Linux) brush now refuses some legal paths, for example an untracked `Src/keep.py` beside a tracked `src/keep.py`. That over-refusal is the accepted cost. Out of scope: Unicode normalization aliases. APFS also treats the NFC and NFD forms of a name (`café` composed or decomposed) as one file, so a tracked name typed in the other form still passes the tracked check. Case folding does not close that gap; it needs its own check and its own PRD. Out of scope too: the full Unicode case rules that casefold covers and lower does not ("ß" and "ss"); no protected prefix or suffix contains such a letter.

### Dependencies
- brush trash vetoes: No dependencies (foundation). This is the first of four PRDs from this agoge run that change `skills/brush/scripts/trash_untracked.py`. PRD 00224 (symlinks), PRD 00225 (outward store) and PRD 00226 (manifest base) build on it in that order.

## Test Strategy

The regression net is three tests in `skills/brush/scripts/test_brush_scripts.py`. The unit test calls `_static_veto` directly with typed spellings and a literal tracked set, so it fails on the unmodified code on any disk.

The end-to-end test replays the evidence through `_run_main` with `--apply`. It must also fail on a case-sensitive disk, so it makes the typed spelling exist there too. For each pair (protected spelling, typed spelling): create the protected file old with `_old_file`. When the typed spelling does not exist afterwards (a case-sensitive disk), create it old too. On that disk the typed path is a distinct untracked file, and the old code moves it, so the test still fails first.

The finding's evidence, verbatim:

```
In a scratch repo, `--apply DOCS/dev/project-management/record.json .GIT/description SRC/keep.py notes.MD` moved all four. Afterwards `git status` showed ` D docs/dev/project-management/record.json` and ` D src/keep.py`, and `.git/description` was gone.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_static_veto_folds_case_before_every_check`, parametrized over (typed rel, tracked set, expected reason prefix): ("DOCS/dev/project-management/record.json", empty, "protected path"), (".GIT/description", empty, "protected path"), ("Docs/keep.bin", empty, "protected path"), ("SRC/keep.py", {"src/keep.py"}, "tracked"), ("SRC", {"src/keep.py"}, "tracked"), ("notes.MD", empty, "documentation suffix"), ("guide.Rst", empty, "documentation suffix"). Each case asserts that the reason returned by `_static_veto` starts with the expected prefix. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k static_veto_folds_case` fails on the unmodified code.
- [ ] Add `test_main_refuses_protected_and_tracked_paths_typed_in_another_case`. Set up the `repo` fixture: commit `src/keep.py`, create an old `docs/dev/project-management/record.json` and an old `notes.MD`, and age `.git/description` to the `OLD` timestamp. Make each typed spelling exist as described in Test Strategy. Run `_run_main` with `--apply DOCS/dev/project-management/record.json .GIT/description SRC/keep.py notes.MD`. Assert that `moved` is empty. Assert the refused reasons, in argument order: `protected path (docs/dev/project-management, docs, .git)` twice, then `tracked (use git rm via a reviewed commit instead)`, then `documentation suffix - never auto-trashed`. Assert that `docs/dev/project-management/record.json`, `.git/description` and `src/keep.py` still exist, and that `docs/dev/tmp/.trash/manifest.tsv` does not. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k typed_in_another_case` fails on the unmodified code.
- [ ] Add `test_veto_permits_a_mixed_case_junk_name`: an old untracked "Build.LOG" at the repo root gets None from `_veto` (a control: folding must not refuse ordinary junk) - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k mixed_case_junk_name` passes.
- [ ] Fold case in `_static_veto` exactly as the Solution states (depends on: previous tasks) - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k "static_veto_folds_case or typed_in_another_case or mixed_case_junk_name"` passes.
- [ ] Add the CHANGELOG line from Requirements under `## [Unreleased]`, `### Fixed` (depends on: previous task) - Acceptance: `rg -c "folds case before its vetoes" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/brush/scripts/test_brush_scripts.py` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exits 0.
- `uv run python scripts/gate.py` passes.
