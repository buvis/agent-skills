---
design: skip
default_model: opus
model_tier_rationale: widens a guard on two paths that move and delete files
eligibility: rg -q OUTWARD_REASON skills/brush/scripts/trash_untracked.py
---

# devtmp store containment beyond the top link

Source: `docs/dev/project-management/intake/processed/00231-devtmp-store-containment/discovery.md`
Scope: worktree feature/backlog-brush

## Overview

### Problem Statement
PRD 00225 refuses a `docs/dev/tmp` that is a symlink leading out of its repo. It checks that one
directory only. Three gaps remain:

- A link below an ordinary store still leaves the repo. With `docs/dev/tmp/.trash` linked outside,
  purge deletes dated batches there and writes files there, and brush moves files there. A linked
  `.trash/manifest.tsv` gets rows appended to its target.
- A `docs/dev/tmp` linked to the repo root counts as inward, so purge lists `.git` files and source
  files as stale temp.
- `DEVTMP_OUTWARD_STORES` checks path containment only, so any clone can link into an allowed root.
  The docs and the CHANGELOG claim more than the guard gives.

### Target Users
Anyone who runs purge-devtmp or brush on a repository they cloned.

### Success Metrics
- The new tests named below pass, and each outside target stays byte-identical.
- `uv run python scripts/gate.py` passes.

## Functional Decomposition

### Capability: Store containment
Both tools refuse a store that can write or delete outside itself.

#### Feature: Refuse a linked trash path
- **Description**: Refuse a store whose trash paths resolve outside the store.
- **Inputs**: the store path. Four paths under it: `.trash`, `.trash/<today>`,
  `.trash/manifest.tsv`, `.trash/manifest.tsv.tmp`.
- **Outputs**: purge prints `<label>: refused-outward-trash <real path of the offending entry>`.
  brush lists every path in `refused` with a reason that starts `refused-outward-trash`. Exit code 0.
- **Behavior**: an entry offends when it exists as a path or a link (`os.path.lexists`) and its real
  path is not relative to the real path of the store. A missing entry is not a refusal. purge skips
  the whole store: no walk, move, prune or `empty_old_trash`. brush moves nothing, in preview and
  under `--apply`.

#### Feature: Refuse a store that holds the repo
- **Description**: Refuse a store that is the repo root, holds it, or lies in its `.git`.
- **Inputs**: the store path and the repo root.
- **Outputs**: the token `refused-repo-root-store`, printed by purge and given by brush as above.
- **Behavior**: refuse when the real repo root is relative to the real store path, or the real store
  path is relative to the real `<repo root>/.git`. `DEVTMP_OUTWARD_STORES` does not lift it. This
  check runs before the `refused-outward-store` check.

#### Feature: State what the guard covers
- **Description**: Make the documented claim match the guard.
- **Inputs**: `skills/purge-devtmp/SKILL.md`, `skills/brush/README.md`, `CHANGELOG.md`.
- **Outputs**: corrected text.
- **Behavior**: the SKILL.md says that the store, its trash directories and its manifest must stay
  inside the store. It says to list exact real store directories, because a parent widens what any
  clone may link into. The "or a parent of them" advice goes. The brush README names both new tokens
  and points at purge-devtmp. The CHANGELOG gets one `Fixed` line under Unreleased, and the older
  `purge-devtmp` line no longer says a cloned repo could only aim the delete through the top link.

## Structural Decomposition

### Repository Structure

```
skills/
├── purge-devtmp/
│   ├── SKILL.md                         # State what the guard covers
│   └── scripts/
│       ├── purge_devtmp.py              # Both refusals
│       └── test_purge_devtmp.py
└── brush/
    ├── README.md
    └── scripts/
        ├── trash_untracked.py           # Both refusals, own copy
        └── test_brush_scripts.py
CHANGELOG.md
```

### Module: purge-devtmp guard
- **Maps to capability**: Store containment
- **Responsibility**: refuse a store before `process_store` in `main`.
- **Location**: `skills/purge-devtmp/scripts/purge_devtmp.py`, `skills/purge-devtmp/scripts/test_purge_devtmp.py`
- **Exports**: one function that returns the refusal token and path, or None.

### Module: brush guard
- **Maps to capability**: Store containment
- **Responsibility**: refuse every path in `main` when the store is refused. The skills ship alone,
  so brush keeps its own copy of the check.
- **Location**: `skills/brush/scripts/trash_untracked.py`, `skills/brush/scripts/test_brush_scripts.py`
- **Exports**: the same function, private to the script.

### Module: documentation
- **Maps to capability**: Store containment
- **Responsibility**: state the guard as built.
- **Location**: `skills/purge-devtmp/SKILL.md`, `skills/brush/README.md`, `CHANGELOG.md`

## Dependency Graph

### Foundation Layer (Phase 0)
No dependencies - built first.

- **purge-devtmp guard**: the two refusals in purge.
- **brush guard**: the two refusals in brush.

### Core Layer (Phase 1)
- **documentation**: Depends on [purge-devtmp guard, brush guard]

## Implementation Phases

### Phase 0: Foundation
**Goal**: both tools refuse.

**Tasks**:
- [ ] Add both refusals to `skills/purge-devtmp/scripts/purge_devtmp.py`, with tests in
  `skills/purge-devtmp/scripts/test_purge_devtmp.py` (no deps) - Acceptance:
  `uv run pytest skills/purge-devtmp/scripts` passes, with tests for: a linked `.trash`, a linked
  batch directory, a linked manifest and a linked `manifest.tsv.tmp` are refused and the outside
  target is unchanged; a store linked to the repo root or into `.git` is refused even when
  allowlisted; a plain store and a store linked inside the repo still work.
- [ ] Add the same refusals to `skills/brush/scripts/trash_untracked.py`, with tests in
  `skills/brush/scripts/test_brush_scripts.py` (no deps) - Acceptance:
  `uv run pytest skills/brush/scripts/test_brush_scripts.py` passes, with the same cases, run in
  preview and under `--apply`.

**Exit Criteria**: both test files pin the two tokens as literal strings.

### Phase 1: Core
**Goal**: the documents match the guard.

**Tasks**:
- [ ] Edit `skills/purge-devtmp/SKILL.md`, `skills/brush/README.md` and `CHANGELOG.md` as the third
  Feature says (depends on: Phase 0) - Acceptance: `rg -c 'refused-repo-root-store'
  skills/purge-devtmp/SKILL.md skills/brush/README.md CHANGELOG.md` prints a count for all three
  files, and `rg -n 'or a parent of them' skills/purge-devtmp/SKILL.md` prints nothing.

**Exit Criteria**: `uv run python scripts/gate.py` passes.

## Test Strategy

### Critical Scenarios
- **Happy path**: a store with no links → purged and trashed as before.
- **Edge case**: first run, no `.trash` → not refused.
- **Error case**: `.trash` linked to an outside directory that holds a `2000-01-01/` batch → refused,
  and the batch still exists.

## Risks

- **A setup that links `.trash` on purpose**: none found in 25 clones on 2026-12-13. The refusal is
  per store with exit 0, so an unattended purge does not fail.
- **The two copies drift**: both test files pin the tokens.
- **Out of scope**: binding an allowlisted store to one repo, links deeper inside a batch, and a race
  between check and move.
