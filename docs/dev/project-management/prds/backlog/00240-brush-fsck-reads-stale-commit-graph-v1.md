---
design: skip
default_model: sonnet
model_tier_rationale: one git option, the reproduction is given as commands, one new test
---
# brush reports a healthy repository as damaged when its commit graph is stale

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, finding 7.

## Problem

`git fsck` also checks the commit graph, an index that git rebuilds when it needs to. After a branch deletion and a prune, the index still names commits that are gone. That is harmless, but `git fsck` exits 16 with `Could not read` lines. brush then reports a damaged repository, and its rules block each branch deletion and worktree removal. The deletions of brush itself lead to this state.

## Solution

Run the check with `core.commitGraph=false`, so that it reads the objects and refs only.

## Requirements

### Must have
- A repository whose only fault is a stale commit graph has `integrity.ok` true and no errors.
- A missing object still gives `integrity.ok` false.
- The report tells the user to run the same command: `git -c core.commitGraph=false fsck --full`.
- A `CHANGELOG.md` entry under `Fixed`.

### Nice to have
- None.

## Implementation

### Module: facts
- **Location**: `skills/brush/scripts/collect_facts.py`
- **Responsibility**: collect the facts of a repository
- **Exports**: `gather_integrity()`

The command in `gather_integrity()` becomes `["git", "-C", str(root), "-c", "core.commitGraph=false", "fsck", "--no-dangling", "--no-progress"]`.

### Module: rules
- **Location**: `skills/brush/references/hygiene-rules.md`
- **Responsibility**: what the report says about integrity
- **Exports**: none

### Module: tests
- **Location**: `skills/brush/scripts/test_brush_remote_facts.py`
- **Responsibility**: integrity facts
- **Exports**: none

The timeout test finds the call by `cmd[:4]`, which ends before the new option. It must look for `"fsck" in cmd`.

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- facts: no dependencies
- rules: depends on [facts]
- tests: depends on [facts]
- changelog: depends on [facts]

## Tasks

### Phase 0: Foundation
- [ ] Add the option to `skills/brush/scripts/collect_facts.py`, the command to `skills/brush/references/hygiene-rules.md` and the `CHANGELOG.md` entry, and test it in `skills/brush/scripts/test_brush_remote_facts.py`. The new test makes one commit on the default branch and one on a side branch, runs `git commit-graph write --reachable`, deletes the side branch, runs `git reflog expire --expire=now --all` and `git prune --expire=now`, and expects `{"ok": True, "errors": []}`. Acceptance: `uv run pytest skills/brush/scripts/test_brush_remote_facts.py` passes, and the new test fails on the old code with exit code 16 from git.

## Success Criteria

- The new test and the existing test for a missing object pass.
