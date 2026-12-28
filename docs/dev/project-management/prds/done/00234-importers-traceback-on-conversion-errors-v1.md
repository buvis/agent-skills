---
default_model: sonnet
model_tier_rationale: exact message and exit code given, additive tests
---
# Markdown importers traceback on unreadable input or a missing output folder

Scope: worktree feature/backlog-confluence
Source: assessment of the PRD 00209 review, 2026-12-20.

## Problem

`confluence_to_md.py`, `docx_to_md.py` and `pdf_to_md.py` handle argument errors but no conversion errors. Unreadable input raises `PermissionError`, `PackageNotFoundError` (Word) or `FileDataError` (PDF). A missing output directory raises `FileNotFoundError`. (unverified library claim)

## Solution

In each `main()`, wrap the read, convert and write steps that follow argument parsing in `try` / `except Exception as exc`, print `ERROR: cannot convert {args.input}: {exc}` to stderr, and return 1. Argument errors stay outside the `try`.

## Requirements

### Must have
- Each case prints one `ERROR:` line that names the input path, with no traceback, and exits 1. An output error also names the output path, through `{exc}`.
- Argument errors keep their current exit code and messages.
- A missing output directory is an error. The importer does not create it.
- A `CHANGELOG.md` entry under `Fixed`.

## Implementation

### Module: importers
- **Location**: `skills/publish-confluence-docs/scripts/confluence_to_md.py`, `skills/publish-confluence-docs/scripts/docx_to_md.py`, `skills/publish-confluence-docs/scripts/pdf_to_md.py`
- **Responsibility**: convert a document to Markdown
- **Exports**: `main()`

### Module: tests
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_portability.py`
- **Responsibility**: importer command behavior
- **Exports**: none

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- importers: no dependencies
- tests: depends on [importers]
- changelog: depends on [importers]

## Tasks

### Phase 0: Foundation
- [ ] Handle conversion errors in the three importers, with one test per importer for unreadable or corrupt input and one for a missing output directory, and the `CHANGELOG.md` entry. Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py` passes, and the new tests fail on the old code.

## Success Criteria

- The six new cases print one `ERROR:` line and exit 1.
