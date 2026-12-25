---
design: skip
default_model: opus
model_tier_rationale: byte-level contract with curl's form parser (quote and backslash escaping inside -F), checked against the real curl binary
---
# Confluence attach misreads `;` in file names and sends an unencoded page id

Source: agoge run 2026-12-06, finding 11 of 34 (MEDIUM, mocked, lane heidi+trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`upload` in `skills/publish-confluence-docs/scripts/confluence_attach.py:42-62` puts the file path raw into the curl form argument (`file=@<path>`). curl reads `;type=` or `;filename=` inside a name as form options, and a comma as a file list separator. The page id from the command line goes unencoded into every request URL, for the listing in `skills/publish-confluence-docs/scripts/confluence_attach.py:29-33` (`page_id`) and for the upload.

If unchanged, a file with an unusual name fails to upload, or uploads a different file under another name. A hostile page id such as `../../x` steers the authenticated request path, and that request carries the bearer token. The failure is reported, not silent.

## Solution

Quote the path inside the `-F` value per curl's form rules, and require the page id to be ASCII digits. Keep curl; do not move the upload to urllib.

1. **Page id.** In `main`, right after argument parsing and before any other check or request, refuse a page id unless it is non-empty and every character is an ASCII digit 0-9 (the string methods isascii and isdigit both return true). Unicode digits such as Arabic-Indic digits are refused. Refuse with the argparse error call, so the script prints usage plus this line to stderr and exits 2:

   ```
   confluence_attach.py: error: PAGE_ID must be digits only (0-9), got '<value>'
   ```

   Build the message with an f-string that ends `got {args.page_id!r}`, so the page id `../../x` prints as `got '../../x'`. Change the help text of the page id argument to `Confluence page ID (digits only)`.

2. **Form path.** In `upload`, build the `-F` element as `file=@"` + escaped path + `"`. The escaped path is the absolute path (as PRD 00205 already passes it) with every backslash doubled first, then every double quote prefixed with a backslash. For the path `/work/q"b\s.png` the element is:

   ```
   file=@"/work/q\"b\\s.png"
   ```

   The rest of the argv, the stdin header text from PRD 00205, the return value and the `OK:`/`FAIL:` line stay as they are. The existing-attachment lookup still keys on the file's base name.

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `confluence_attach.py` uploads a file whose name holds `;`, `,` or `"` under its own name and bytes, and refuses a page id that is not all ASCII digits before it sends any request.
```

## Requirements

### Must have
- A page id of `../../x`, `12a`, an empty string, ` 12`, or Arabic-Indic digits makes `main` exit 2 with `PAGE_ID must be digits only` on stderr, and no listing request and no curl call happen.
- The `-F` element is the quoted, escaped absolute path exactly as in Solution, for names holding `;`, `,`, `"` and a backslash.
- The real curl binary uploads `r;filename=renamed.png` and `a,b.png` under their own names with their own bytes, and finds a file whose name holds `"` and a backslash.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: attach form and page id
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`, `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`, `CHANGELOG.md`
- **Responsibility**: Make curl read the whole file name as a path, and keep the page id to digits.
- **Exports**: `upload` and `main` keep their signatures.
- New symbols: `test_page_id_must_be_ascii_digits`, `test_upload_quotes_form_path`, `test_real_curl_uploads_special_names_intact`
- **Risk**: Quoting rules are subtle; the real-curl test is the guard. curl 8 sends a `"` in the multipart file name as `%22` (measured with curl 8.7.1 on 2026-12-10), so Confluence may title such a file differently from its base name; the existing-attachment lookup then misses it and uploads a new attachment instead of updating. A page id that once worked but is not numeric now fails; Confluence Server and Data Center page ids are numeric, so none should.

### Dependencies
- attach form and page id: Depends on [PRD 00205, PRD 00206]. PRD 00205 changes the same `-F` element to the absolute path and adds the recording_server test helper this PRD reuses. PRD 00206 edits `main` in the same file. Land both first so the edits do not collide.

## Test Strategy

The regression checks are `test_page_id_must_be_ascii_digits`, `test_upload_quotes_form_path` (the subprocess call faked) and `test_real_curl_uploads_special_names_intact` (the installed curl against the local stub server from PRD 00205). All three fail on the code as PRD 00205 and PRD 00206 leave it.

The finding's evidence is **mocked**: a shim stood in for curl on the failing path, and no real Confluence instance was contacted. `test_real_curl_uploads_special_names_intact` is the real check for curl's parsing: it runs the real curl binary against 127.0.0.1 and needs no network or credentials. A probe on 2026-12-10 with curl 8.7.1 confirmed the quoted form: `r;filename=renamed.png`, `a,b.png` and `q"b\s.png` all uploaded their bytes, while the raw form failed with curl exit 26 for the first two. A check against a real Confluence instance needs operator credentials and a test page.

The finding's evidence, verbatim:

```
**Evidence (mocked):** `d;type=text.png` gave `FAIL ... (HTTP )` with no POST sent. Real curl with `file=@r.png;filename=renamed.png` uploaded `r.png`'s bytes as `renamed.png`. `page_id` `../../x` produced `GET /rest/api/content/../../x/child/attachment`, carrying the token.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_page_id_must_be_ascii_digits` and `test_upload_quotes_form_path` to `AttachTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`; watch both fail (depends on: PRD 00205 and PRD 00206 done). The first runs subtests for the page ids "../../x", "12a", "", " 12" and "١٢٣" (Arabic-Indic digits); each patches the urllib open call and the subprocess call with mocks, captures stderr, calls `main` with the page id then "a.png", "--token", "t", and asserts SystemExit with code 2, "PAGE_ID must be digits only" in stderr, and neither mock called. The second runs subtests that call `upload` with the absolute paths "/work/d;type=text.png", "/work/a,b.png" and the path /work/q, double quote, b, backslash, s.png; it asserts the element after `-F` equals the expected string written out literally in the test (not computed with the same replace calls), as given in Solution - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "page_id_must_be_ascii_digits or upload_quotes_form_path"` fails on the unmodified code.
- [ ] Add the page id check and help text to `main`, and the quoted, escaped `-F` element to `upload`, exactly as in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "page_id_must_be_ascii_digits or upload_quotes_form_path or AttachTests"` passes.
- [ ] Add `test_real_curl_uploads_special_names_intact`, skipped with reason `SKIPPED, NOT PASSED: needs curl on PATH` when curl is absent. It reuses the recording_server helper from PRD 00205, patches `BASE_URL` in the globals of `upload` to the stub URL, sets the environment variables "NO_PROXY" and "no_proxy" to "127.0.0.1", and runs three subtests in a temp dir, each file holding the bytes "PNGDATA": for "r;filename=renamed.png" and "a,b.png" it asserts `upload` returns true and the recorded body holds the bytes "PNGDATA" and the Content-Disposition file name equal to the file's own name; for the name q, double quote, b, backslash, s.png it asserts `upload` returns true and the body holds "PNGDATA" (curl versions escape a quote in the file name differently, so the test does not pin that header) (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k real_curl_uploads_special_names_intact -rs` passes and reports no skip on a machine with curl.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "refuses a page id that is not all ASCII digits" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs/tests -k "page_id_must_be_ascii_digits or upload_quotes_form_path or real_curl_uploads_special_names_intact" -rs` passes with no skip.
- The project's full test gate passes: `uv run python scripts/gate.py`.
