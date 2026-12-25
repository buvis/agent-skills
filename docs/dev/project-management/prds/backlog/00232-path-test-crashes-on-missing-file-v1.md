---
default_model: sonnet
model_tier_rationale: transcription only - exact git arguments and skip rule given
---
# Home-path test crashes on a tracked file missing from the tree

Scope: repo
Source: `scripts/test_public_doc_paths.py`, read on 2026-12-24.

## Problem

`scripts/test_public_doc_paths.py` lists documents with `git ls-files` and reads each one. A tracked file that is missing from the working tree raises `FileNotFoundError`. A PRD moved from `wip/` to `done/` and not yet committed does this, so a gate run in that window is red and checks nothing. The new path of the moved file is untracked, so the listing does not include it.

## Solution

`_tracked_documents()` lists with `git ls-files -z -co --exclude-standard` (tracked, plus untracked files that are not ignored) and returns only the paths where `(ROOT / path).is_file()` is true. Skipping missing paths alone would leave a moved, unstaged document unchecked.

## Requirements

### Must have
- A tracked file that is missing from the working tree does not fail the test.
- A moved document that is not yet staged is checked at its new path.
- Ignored files are not checked.

## Implementation

### Module: path test
- **Location**: `scripts/test_public_doc_paths.py`
- **Responsibility**: check project-management documents for personal home prefixes
- **Exports**: none

### Dependencies
- path test: no dependencies

## Tasks

### Phase 0: Foundation
- [ ] Change `_tracked_documents()` in `scripts/test_public_doc_paths.py` as the Solution says, and add a regression test that monkeypatches `ROOT` to a temporary git repository with one deleted tracked document, one untracked document and one ignored document. Acceptance: the new test fails on the old function and `uv run pytest scripts/test_public_doc_paths.py` passes.

## Success Criteria

- The new test returns the untracked document only, out of the three.
