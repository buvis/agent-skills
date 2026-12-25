---
design: skip
default_model: sonnet
model_tier_rationale: one digit check, one shape check and one except clause with exact message text; every check is a named test or an rg count that fails loudly
---
# confluence_embed_images crashes on a non-JSON answer and trusts the page id

Source: agoge run 2026-12-06, findings 11 and 15 of 34, by-catch found on 2026-12-11 while writing PRDs 00206 and 00207. The report is `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted the follow-up on 2026-12-11. The finding text names `confluence_attach.py`; this PRD applies the same two fixes to its sibling.

## Problem

`get_page` and `update_page` in `skills/publish-confluence-docs/scripts/confluence_embed_images.py:25-46` parse the answer as JSON and `main` indexes the result. The handlers in `skills/publish-confluence-docs/scripts/confluence_embed_images.py:70-98` catch only OSError. When Confluence, an SSO gateway or a proxy answers 200 with an HTML page, the parse raises a JSON decode error and the script dies with a traceback. A JSON answer without `body.storage.value` or `version.number` ends in a KeyError traceback.

The page id from the command line also goes raw into every request URL. A page id such as `../../x` makes the script send `GET /rest/api/content/../../x`, and that request carries the bearer token.

If unchanged, users behind SSO or a proxy get a confusing traceback instead of a clear message, and a hostile page id steers the authenticated request path.

## Solution

Refuse a bad page id before any request. Treat a non-JSON or wrongly shaped answer as a clean error.

1. **Page id.** In `main`, right after argument parsing and before any other check or request, refuse a page id unless it is non-empty and every character is an ASCII digit 0-9 (the string methods isascii and isdigit both return true). Refuse with the argparse error call, so the script prints usage plus this line to stderr and exits 2:

   ```
   confluence_embed_images.py: error: PAGE_ID must be digits only (0-9), got '<value>'
   ```

   Build the message with an f-string that ends `got {args.page_id!r}`. Change the help text of the page id argument to `Confluence page ID (digits only)`.
2. **Shape.** In `get_page`, after the JSON parse, raise ValueError with the message `expected a page object with body.storage.value and version.number` when the parsed value is not a dict, or when `body.storage.value` is not a str, or when `version.number` is not an int. In `update_page`, raise ValueError with the message `expected a page object with version.number` when the parsed value is not a dict or its `version.number` is not an int.
3. **Handlers.** In `main`, keep both OSError clauses and their messages. Change each to catch `(OSError, ValueError)`. The read clause keeps the text `ERROR: could not read page:` and the update clause keeps `ERROR: page update failed:`. Each prints the exception text after it, so a ValueError prints its message. A JSON decode error and a UnicodeDecodeError are ValueError subclasses, so the clauses catch an HTML page, a binary body and a wrong shape alike. Move the two dict reads of `page` into `get_page`'s checked result: `main` keeps reading `page["body"]["storage"]["value"]` and `page["version"]["number"]` after the try block.

Exit codes stay: 0 when the page updated, 1 on any failure, 2 for the page id.

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `confluence_embed_images.py` prints a one-line error and exits 1, not a traceback, when Confluence answers with a login or proxy page, and refuses a page id that is not all ASCII digits before it sends any request.
```

## Requirements

### Must have
- A page id of `../../x`, `12a`, an empty string, ` 12`, or Arabic-Indic digits makes `main` exit 2 with `PAGE_ID must be digits only` on stderr, and no request is made.
- A 200 page read with an HTML body makes `main` return 1 and print an `ERROR: could not read page:` line to stderr, with no traceback.
- A 200 page read whose JSON is a list, or lacks `body.storage.value`, gives the same result.
- A 200 update answer that is HTML or lacks `version.number` makes `main` return 1 with `ERROR: page update failed:` on stderr.
- A read or update that fails with OSError keeps its current message and exit code 1.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: embed page read and id
- **Location**: `skills/publish-confluence-docs/scripts/confluence_embed_images.py`, `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`, `CHANGELOG.md`
- **Responsibility**: Keep the page id to digits and turn a non-JSON or wrongly shaped answer into a clean error.
- **Exports**: `get_page`, `update_page` and `main` keep their signatures.
- New symbols: `test_embed_page_id_must_be_ascii_digits`, `test_embed_read_html_page_is_clean_error`, `test_embed_update_wrong_shape_is_clean_error`
- **Risk**: The shape check rejects a page whose `version.number` is a string; real Confluence sends an int. A page id that once worked but is not numeric now fails; Confluence Server and Data Center page ids are numeric. PRDs 00206 and 00207 make the same two fixes in `confluence_attach.py`; they touch a different file, so landing order does not matter.

### Dependencies
- embed page read and id: No dependencies (foundation)

## Test Strategy

The regression checks are the three named tests, added to `EmbedTests`. Each patches the urllib open call (the existing `response` helper builds JSON answers; an HTML answer is a context manager returning raw bytes), captures stderr, and asserts the exit code and the message. All three fail on the current code: the page id test with a return of 1 and no SystemExit, the second with a JSON decode error, the third with a KeyError.

The finding's evidence is **mocked** in `confluence_attach.py`; here a local stub reproduced both defects on 2026-12-11 against the unmodified script. Serve a directory with Python's built-in HTTP server on 127.0.0.1, holding an `index.html` login page at `rest/api/content/1/`. Run `confluence_embed_images.py 1 a.png --token t` with `CONFLUENCE_BASE_URL` set to that server and `CONFLUENCE_SPACE_KEY=S`:

```
Traceback (most recent call last):
  ...
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

The same server log, for the page id `../../x`, shows the unvalidated path going out:

```
"GET /rest/api/content/../../x?expand=body.storage,version HTTP/1.1" 404 -
```

A check against a Confluence behind SSO needs operator access.

The finding's evidence, verbatim:

```
**Evidence (mocked):** `d;type=text.png` gave `FAIL ... (HTTP )` with no POST sent. Real curl with `file=@r.png;filename=renamed.png` uploaded `r.png`'s bytes as `renamed.png`. `page_id` `../../x` produced `GET /rest/api/content/../../x/child/attachment`, carrying the token.
**Evidence (mocked, stub):** 200 `text/html` gave rc 1 and a traceback ending `json.decoder.JSONDecodeError`.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_embed_page_id_must_be_ascii_digits`, `test_embed_read_html_page_is_clean_error` and `test_embed_update_wrong_shape_is_clean_error` to `EmbedTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`; watch all three fail. The first runs subtests for the page ids "../../x", "12a", "", " 12" and "١٢٣"; each patches the urllib open call with a mock, calls `main` with the page id then "d.png", "--token", "t", and asserts SystemExit with code 2, "PAGE_ID must be digits only" in stderr, and the mock not called. The second feeds the body "<html>Sign in</html>" to the read and asserts return 1, "could not read page" in stderr and no raise. The third gives a valid read, then an update answer of `{}`, and asserts return 1 and "page update failed" in stderr - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "embed_page_id_must_be_ascii_digits or embed_read_html_page_is_clean_error or embed_update_wrong_shape_is_clean_error"` fails on the unmodified code.
- [ ] Add the page id check, the two shape checks and the `(OSError, ValueError)` clauses to `confluence_embed_images.py`, exactly as in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "embed or EmbedTests"` passes.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "confluence_embed_images.py. prints a one-line error" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs/tests -k "embed_page_id_must_be_ascii_digits or embed_read_html_page_is_clean_error or embed_update_wrong_shape_is_clean_error"` passes.
- The project's full test gate passes: `uv run python scripts/gate.py`.
