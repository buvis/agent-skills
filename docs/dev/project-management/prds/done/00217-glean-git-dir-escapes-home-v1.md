---
design: skip
default_model: sonnet
model_tier_rationale: One containment check changes from lexical to resolved paths; the CLI tests assert exact exit codes and message text.
---
# glean accepts a git_dir that climbs out of HOME

Source: agoge run 2026-12-06, finding 18 of 34 (LOW, verified, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`load_ledgers` checks that the ledger's `git_dir` sits under HOME with a lexical path comparison (skills/glean/scripts/glean.py:109-112). An absolute path outside HOME is refused, but a relative `git_dir` such as `../gout/outside.git` is joined to HOME by `git_dir` (skills/glean/scripts/glean.py:125-127), still starts with HOME as text, and passes. glean then runs a full scan with that repository. A symlink under HOME that points outside passes the same way.

If unchanged: a ledger edit can point glean at a repository outside HOME. The ledger is operator-owned, so the impact is low.

## Solution

In `load_ledgers`, resolve both paths before the containment check: the `git_dir` path (after `git_dir` has expanded `~` and joined a relative value to HOME) and HOME itself, each with the pathlib resolve call (which collapses `..` and follows symlinks). Refuse when the resolved `git_dir` is not inside the resolved HOME. The refusal is unchanged: exit 1 with `glean: git_dir <path> is outside the supported home layout (<HOME>)`, where `<path>` is the configured path as `git_dir` returns it.

Decided: resolving follows symlinks, so a `git_dir` that is a symlink under HOME to a directory outside HOME is refused too. A `git_dir` whose `..` stays inside HOME (for example `.config/../.dots`) is still accepted. `cmd_scan` builds its exclude pathspec from the resolved path too (amended 2026-12-26 after review: with the configured path, `.config/../.dots` exits 0 but lists `.dots/` as a candidate, and a real-path `git_dir` under a symlinked HOME raises `ValueError`).

## Requirements

### Must have
- A relative `git_dir` that climbs out of HOME with `..` exits 1 with `outside the supported home layout` on stderr, no traceback, and no scan output.
- A `git_dir` symlink under HOME that resolves outside HOME exits 1 the same way.
- An absolute `git_dir` outside HOME is still refused (the existing `test_load_ledgers_rejects_git_dir_outside_supported_home_layout`).
- A relative `git_dir` under HOME, and one whose `..` stays inside HOME, still scan with exit 0.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **glean**: a ledger `git_dir` that leaves `$HOME` through `..` or a symlink is now refused as outside the supported home layout, the same as an absolute path outside `$HOME`.
  ```

### Nice to have
- None.

## Implementation

### Module: glean ledger check
- **Location**: `skills/glean/scripts/glean.py`, `skills/glean/scripts/test_glean_ledger.py`, `CHANGELOG.md`
- **Responsibility**: Refuse a `git_dir` whose resolved path is outside the resolved HOME.
- **Exports**: none changed.
- New symbols: `test_load_ledgers_rejects_git_dir_climbing_out_of_home_with_dotdot`, `test_load_ledgers_rejects_git_dir_symlink_resolving_outside_home`, `test_scan_accepts_git_dir_whose_dotdot_stays_inside_home`
- **Risk**: A setup whose bare repository is a symlink under HOME to a disk outside HOME stops working and must point `git_dir` at a path inside HOME.

### Dependencies
- glean ledger check: No dependencies (foundation)

## Test Strategy

Add the three tests to `skills/glean/scripts/test_glean_ledger.py`, beside `test_load_ledgers_rejects_git_dir_outside_supported_home_layout`. Use the existing `home` fixture, `write_raw` and `run_cli`. For the climb-out case, create a bare repository with `git init --bare` in a sibling of the test's HOME (name it after the test's HOME directory so parallel tests never share it) and set `git_dir` to the relative path that reaches it through `..`; assert exit 1, `outside the supported home layout` in stderr, and no `Traceback`. For the symlink case, link a name under HOME to that outside repository and set `git_dir` to the link. For the accept case, set `git_dir` to `.config/../.dots` and assert exit 0.

The finding's evidence, verbatim (verified, real CLI runs):

```
Evidence (confirmed): An absolute outside path gave `outside the supported home layout` (rc 1). `"../gout/outside.git"` gave rc 0 and a full scan. Secret values never appeared in the output.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_load_ledgers_rejects_git_dir_climbing_out_of_home_with_dotdot`, `test_load_ledgers_rejects_git_dir_symlink_resolving_outside_home` and `test_scan_accepts_git_dir_whose_dotdot_stays_inside_home`; watch the two rejection tests fail - Acceptance: `uv run pytest skills/glean/scripts/test_glean_ledger.py -k "climbing_out_of_home or symlink_resolving_outside_home"` fails on the unmodified code.
- [ ] Resolve the `git_dir` path and HOME before the containment check in `load_ledgers` (depends on: previous task) - Acceptance: `uv run pytest skills/glean/scripts/test_glean_ledger.py -k "git_dir"` passes, and `uv run pytest skills/glean/scripts` passes.
- [ ] Add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n -F "or a symlink is now refused as outside the supported home layout" CHANGELOG.md` matches.

## Success Criteria

- `uv run pytest skills/glean/scripts` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
