---
default_model: opus
model_tier_rationale: two scripts, several new error paths, one shared behavior
---
# Confluence scripts crash, hang or mislead on bad input and answers

Scope: worktree feature/backlog-confluence
Source: review notes of PRDs 00206 and 00228.

## Problem

`confluence_attach.py` and `confluence_embed_images.py` still have failure paths that give a traceback, wait forever, or print a misleading message.

## Solution

Both scripts check their inputs before the first request, put a 30 second timeout on every `urlopen` call, and turn transport and shape errors into the one-line `ERROR:` message they already use, with exit 1.

## Requirements

### Must have
- A token is stripped of surrounding whitespace. A token that then holds CR or LF is refused before any request with `ERROR: the token contains a line break.`, and the message does not contain the token.
- `http.client.IncompleteRead` and `http.client.BadStatusLine` give the one-line error, not a traceback. (unverified library claim)
- Every `urlopen` call passes `timeout=30`. A timeout gives the one-line error.
- The embed script's message for a missing or non-string `title` names `title`.
- The attach script reports a `CONFLUENCE_BASE_URL` without `http://` or `https://` as a bad base URL, not as "not Confluence JSON".
- A listing item without `title` or `id`, or a `_links` value that is not an object, gives the one-line error.
- A failed or unreadable PUT answer says `the update may have been applied`.
- A `CHANGELOG.md` entry under `Fixed`.

## Implementation

### Module: Confluence scripts
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`, `skills/publish-confluence-docs/scripts/confluence_embed_images.py`
- **Responsibility**: upload attachments and embed them in a page
- **Exports**: `main()`

### Module: tests
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`
- **Responsibility**: exit codes and error messages with faked transport
- **Exports**: none
- **New symbols**: `test_token_with_line_break_is_refused`, `test_schemeless_base_url_is_named`

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- Confluence scripts: no dependencies
- tests: depends on [Confluence scripts]
- changelog: depends on [Confluence scripts]

## Tasks

### Phase 0: Foundation
- [ ] Refuse bad tokens and base URLs before any request in both scripts. Acceptance: tests named `test_token_with_line_break_is_refused` and `test_schemeless_base_url_is_named` pass.

### Phase 1: Core
- [ ] Add timeouts and catch transport and shape errors in both scripts (depends on: Phase 0). Acceptance: tests for a binary body (both scripts), `IncompleteRead`, a timeout, a `{"results": null}` body, a listing item without `id` and the attach OSError message pass. (unverified library claim)
- [ ] Say that the update may have been applied, name `title`, and add the `CHANGELOG.md` entry (depends on: Phase 0). Acceptance: a test asserts both messages.

## Success Criteria

- Every case above ends with one `ERROR:` line, exit 1 (argument errors keep exit 2) and no traceback.
