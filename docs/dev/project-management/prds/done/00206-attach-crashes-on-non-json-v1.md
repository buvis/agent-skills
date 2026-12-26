---
design: skip
default_model: sonnet
model_tier_rationale: one shape check and one except clause with exact message text; every check is a named test or an rg count that fails loudly
---
# confluence_attach crashes on a 200 non-JSON answer

Source: agoge run 2026-12-06, finding 15 of 34 (MEDIUM, mocked, lane heidi), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`get_existing_attachments` in `skills/publish-confluence-docs/scripts/confluence_attach.py:24-40` parses the attachment listing as JSON and indexes it as a dict. When Confluence, an SSO gateway or a proxy answers 200 with an HTML page, the parse raises a JSON decode error. The handler around the call in `skills/publish-confluence-docs/scripts/confluence_attach.py:80-84` catches only OSError, so the script dies with a traceback ending in a JSON decode error. A 401 already gives a clean error. A JSON answer of the wrong shape (a list, or a `results` value that is not a list) also ends in a traceback.

If unchanged, users behind SSO or a proxy get a confusing traceback instead of a clear message. That is moderately likely on corporate networks.

## Solution

Catch ValueError alongside OSError, and check the payload shape.

1. In `get_existing_attachments`, after the JSON parse, raise ValueError with the message `expected a JSON object with a results list` when the parsed value is not a dict, or when its `results` value (default: an empty list) is not a list.
2. In `main`, keep the OSError clause and its message as they are. Add a ValueError clause after it. It prints this line to stderr and returns 1:

   ```
   ERROR: could not list attachments: response is not Confluence JSON (a login or proxy page?): <exception text>
   ```

   A JSON decode error and a UnicodeDecodeError are both ValueError subclasses, so this clause catches an HTML page, a binary body and a wrong shape alike.

No upload runs after a listing failure. Exit codes stay: 0 when every file uploads, 1 on any failure.

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `confluence_attach.py` prints a one-line error and exits 1, not a traceback, when the attachment listing answers 200 with a login or proxy page instead of Confluence JSON.
```

## Requirements

### Must have
- A 200 listing with an HTML body makes `main` return 1, print the `response is not Confluence JSON` line to stderr, raise nothing, and start no upload.
- A 200 listing whose JSON is a list, or whose `results` value is a string, gives the same result.
- A listing that fails with OSError keeps its current message and exit code 1.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: attach listing
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`, `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`, `CHANGELOG.md`
- **Responsibility**: Turn a non-JSON or wrongly shaped attachment listing into a clean error.
- **Exports**: `get_existing_attachments` and `main` keep their signatures.
- New symbols: `test_listing_html_page_is_clean_error`, `test_listing_wrong_json_shape_is_clean_error`
- **Risk**: The message guesses "a login or proxy page"; a broken Confluence answer gets the same hint. The same unguarded parse exists in `skills/publish-confluence-docs/scripts/confluence_embed_images.py:25-46` (`get_page`, `update_page`); it is out of scope here. PRD 00207 (finding 11) edits `main` in the same file, so it lands after this PRD.

### Dependencies
- attach listing: No dependencies (foundation)

## Test Strategy

The regression checks are `test_listing_html_page_is_clean_error` and `test_listing_wrong_json_shape_is_clean_error`. Both patch the urllib open call to return a context manager whose body is raw bytes, patch the subprocess call so the test can assert no upload ran, and capture stderr. Both fail on the current code: the first with a JSON decode error, the second with an AttributeError (list payload) and a TypeError (string `results`).

The finding's evidence is **mocked**: a stub answered the listing, and no real Confluence instance was contacted. A real check needs no Confluence. Serve a directory with Python's built-in HTTP server on 127.0.0.1, holding an `index.html` login page at the path `rest/api/content/1/child/attachment/`. The server redirects the listing URL to that directory and answers 200 with the HTML. Then run `confluence_attach.py 1 a.png` with `CONFLUENCE_BASE_URL` set to that server and any `CONFLUENCE_TOKEN`. Expect the one `ERROR:` line and exit 1. This check ran on 2026-12-10 against the unmodified script and reproduced the finding (the server logged a 301 to the directory, then a 200):

```
rc 1
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

A check against a Confluence behind SSO needs operator access.

The finding's evidence, verbatim:

```
**Evidence (mocked, stub):** 200 `text/html` gave rc 1 and a traceback ending `json.decoder.JSONDecodeError`.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_listing_html_page_is_clean_error` and `test_listing_wrong_json_shape_is_clean_error` to `AttachTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`; watch both fail. The first feeds the body "<html><body>Sign in</body></html>"; the second runs two subtests, with the bodies "[]" and the JSON object whose "results" is the string "x". Each calls `main` with the arguments "1", "a.png", "--token", "t" and asserts: it returns 1, stderr contains "response is not Confluence JSON", and the patched subprocess call was never made - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "listing_html_page_is_clean_error or listing_wrong_json_shape_is_clean_error"` fails on the unmodified code.
- [ ] Add the shape check to `get_existing_attachments` and the ValueError clause to `main`, with the exact messages in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "listing_html_page_is_clean_error or listing_wrong_json_shape_is_clean_error or AttachTests"` passes.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "login or proxy page instead of Confluence JSON" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs/tests -k "listing_html_page_is_clean_error or listing_wrong_json_shape_is_clean_error"` passes.
- The project's full test gate passes: `uv run python scripts/gate.py`.
