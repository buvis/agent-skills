---
design: skip
default_model: sonnet
model_tier_rationale: exact signatures, messages and exit codes given, additive tests
---
# purge-devtmp reports success when it cannot empty the trash or read a store

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, findings 8 and 41.

## Problem

`purge_devtmp.py` ignores the error when it cannot delete an expired batch or rewrite the manifest. The run says `failed=0` and exits 0, while the trash grows. On Python 3.14 and later, a dry run also reports a store that it cannot read as clean, because newer versions of `pathlib` answer False where older versions raised the error (unverified library claim). `SKILL.md` promises `failed` and exit code 1 for both.

## Solution

Collect the errors of the trash step and report the store as failed. Let the walk through a store raise its errors on each Python version.

## Requirements

### Must have
- A batch that cannot be deleted prints `<label>: failed to empty <batch>: <error>`, and a manifest that cannot be rewritten prints `<label>: failed to update manifest.tsv: <error>`. The store counts once in `failed=`, and the exit code is 1.
- The other batches and the other stores are still handled, and the summary line of the store is still printed.
- A store with a directory that cannot be read is reported as `failed` with the error and exit code 1, in a dry run and with `--apply`, and none of its files is moved.
- The error texts go through `printable()`.
- `SKILL.md` names both cases, and `CHANGELOG.md` has an entry under `Fixed`.

### Nice to have
- None.

## Implementation

### Module: purge
- **Location**: `skills/purge-devtmp/scripts/purge_devtmp.py`
- **Responsibility**: trash-first cleanup of `docs/dev/tmp`
- **Exports**: `walk_store()`, `newest_file_mtime()`, `empty_old_trash()`, `process_store()`, `main()`
- New symbols: `raise_walk_error`

`empty_old_trash()` gets a last parameter `errors: list[str] | None = None`, appends one text for each failure when it is a list, and still returns the number of emptied batches. `process_store()` passes a list, prints one line for each text, and sets `counts["failed"] = 1` when the list is not empty. `main()` adds that value to its count of failed stores.

```python
def raise_walk_error(error: OSError) -> None:
    raise error
```

`walk_store()` and `newest_file_mtime()` pass it as `onerror` to `os.walk`. An unread directory could hold the fresh file that keeps a repository unit from the trash. `prune_empty_dirs()` stays as it is: it removes empty directories only.

### Module: tests
- **Location**: `skills/purge-devtmp/scripts/test_purge_devtmp_stores.py`, `skills/purge-devtmp/scripts/test_purge_devtmp_manifest.py`
- **Responsibility**: failure reports
- **Exports**: none

### Module: docs
- **Location**: `skills/purge-devtmp/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: user-visible behavior
- **Exports**: none

### Dependencies
- purge: no dependencies
- tests: depends on [purge]
- docs: depends on [purge]

## Tasks

### Phase 0: Foundation
- [ ] Report a batch and a manifest that cannot be changed, with tests in `skills/purge-devtmp/scripts/test_purge_devtmp_manifest.py` that replace `shutil.rmtree` and `os.replace` with a function that raises: the line, `failed=1`, exit code 1, and a second batch that is still emptied. Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp_manifest.py` passes, and the new tests fail on the old code.
- [ ] Report a store that cannot be read, with a test in `skills/purge-devtmp/scripts/test_purge_devtmp_stores.py` that replaces `os.scandir` with a function that raises `PermissionError` for one directory of the store, for a dry run and for `--apply`. Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp_stores.py` passes, and the new test fails on the old code.

### Phase 1: Core
- [ ] Name both cases in `skills/purge-devtmp/SKILL.md` and add the `CHANGELOG.md` entry (depends on: Phase 0). Acceptance: `uv run python3 skills/create-skill/scripts/validate_skill.py skills/purge-devtmp` exits 0.

## Success Criteria

- The new tests pass on Python 3.10, 3.13 and 3.15.
