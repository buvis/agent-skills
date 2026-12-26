---
design: skip
default_model: sonnet
model_tier_rationale: the curl argv, the stdin text, the doc lines and the CHANGELOG line are given exactly; every check is a named test or an rg count that fails loudly
---
# The Confluence bearer token appears on curl's command line

Source: agoge run 2026-12-06, finding 10 of 34 (MEDIUM, mocked, lane heidi+wendy+trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`upload` in `skills/publish-confluence-docs/scripts/confluence_attach.py:42-62` runs `curl` with `-H "Authorization: Bearer <token>"`, so the token sits in curl's argv for as long as each upload runs. SKILL.md tells users to prefer the `CONFLUENCE_TOKEN` environment variable for safety, but the script copies the token to argv anyway. The attachment listing (urllib) keeps the token in a request header only, so only the upload leaks it.

If unchanged, other local processes, process accounting and EDR logs can read the token while an upload runs.

## Solution

Pass both request headers to curl on stdin with `-H @-` (curl 7.55 and newer). Keep curl.

`upload` calls curl with exactly this argv, in this order:

```
["curl", "-s", "-o", os.devnull, "-w", "%{http_code}",
 "-H", "@-",
 "-X", "POST", "-F", f"file=@{os.path.abspath(filepath)}", url]
```

and passes this text as the `input` keyword of the same subprocess call (with `capture_output=True, text=True` kept):

```
f"Authorization: Bearer {token}\nX-Atlassian-Token: nocheck\n"
```

No argv element contains the token or the text `Authorization`. `-H` occurs once.

The `-F` value uses the absolute path. curl reads stdin for a form file named `-`, and stdin now carries the token header. With the absolute path, a file argument named `-` becomes `<cwd>/-` and curl reads that file, never stdin.

Return value, `OK:`/`FAIL:` line and exit codes stay as they are. The listing in `get_existing_attachments` is unchanged.

SKILL.md (`skills/publish-confluence-docs/SKILL.md`) gets three edits:

1. In the `compatibility:` frontmatter value, replace `curl for uploads` with `curl 7.55+ for uploads`.
2. In the `## Dependencies` section, replace this sentence:

   ```
   Uploads need `curl`.
   ```

   with:

   ```
   Uploads need `curl` 7.55 or newer: `confluence_attach.py` passes the token header to curl on stdin (`-H @-`), never on its command line.
   ```

3. In `## Notes`, replace the bullet that starts `Tokens come only from` with:

   ```
   - Tokens come only from `CONFLUENCE_TOKEN` or the explicit `--token` option; prefer the environment, because `--token` puts the token in shell history and the process list
   ```

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `confluence_attach.py` hands the Confluence token to curl on stdin, so it no longer shows in the process list during an upload. Uploads need curl 7.55 or newer.
```

## Requirements

### Must have
- `upload` puts no argv element containing the token or `Authorization` on the curl command line; the element after `-H` is `@-`.
- curl's stdin is exactly `Authorization: Bearer <token>` and `X-Atlassian-Token: nocheck`, each line ending in a newline.
- A file argument named `-` reaches curl as its absolute path, so curl never reads the token header as file content.
- The real curl binary, run against a local stub server, sends `Authorization: Bearer <token>` and `X-Atlassian-Token: nocheck`.
- SKILL.md names curl 7.55 as the minimum in the frontmatter and in `## Dependencies`, and the Notes bullet names the process list.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: attach upload
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`, `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`, `skills/publish-confluence-docs/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Hand the bearer token to curl on stdin, never on its argv.
- **Exports**: `upload` keeps its signature and return value.
- New symbols: `test_upload_keeps_token_off_curl_argv`, `test_upload_file_named_dash_never_reads_stdin`, `test_real_curl_reads_authorization_from_stdin`, `recording_server`
- **Risk**: A curl older than 7.55 does not read `-H @-`, so the request goes out without the Authorization header; Confluence rejects it, the script prints `FAIL` with the HTTP code and exits 1. That failure is loud. The `--token` option still puts the token on the Python process argv; this PRD only documents that and keeps the option. PRD 00207 (finding 11) later quotes the same `-F` value; `test_upload_file_named_dash_never_reads_stdin` asserts only that the absolute path appears in it, so it survives that change.

### Dependencies
- attach upload: No dependencies (foundation)

## Test Strategy

The regression checks are `test_upload_keeps_token_off_curl_argv` (argv and stdin contract, with the subprocess call faked) and `test_upload_file_named_dash_never_reads_stdin`. Both fail on the current code.

The finding's evidence is **mocked**: a `curl` shim on PATH recorded the argv, and no real Confluence instance was contacted. The real check runs in two places:

- `test_real_curl_reads_authorization_from_stdin` runs the installed curl against a local stub HTTP server on 127.0.0.1. It proves the installed curl reads the headers from stdin. It needs no network and no credentials.
- Against a real Confluence instance, the operator can run `confluence_attach.py <test page id> <file>` with `CONFLUENCE_TOKEN` set, and run `pgrep -fl curl` during the upload. The listed command line must not hold the token. This needs operator credentials and a test page.

The finding's evidence, verbatim:

```
**Evidence (mocked):** A `curl` PATH shim recorded `-H` and `Authorization: Bearer <marker>` on every upload. The listing path (urllib) keeps the token in a header only.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_upload_keeps_token_off_curl_argv` and `test_upload_file_named_dash_never_reads_stdin` to `AttachTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`; watch both fail. The first patches the subprocess call to return HTTP 200, calls `upload` with page id `"1"`, file `"a.png"`, token `"tok-marker"` and an empty dict, then asserts: no argv element contains `tok-marker` or `Authorization`; `-H` occurs once and the element after it is `@-`; the `input` keyword equals `"Authorization: Bearer tok-marker\nX-Atlassian-Token: nocheck\n"`. The second calls `upload` with file `"-"` and asserts the element after `-F` contains the absolute path of `-` and is not `file=@-` - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "keeps_token_off_curl_argv or file_named_dash_never_reads_stdin"` fails on the unmodified code.
- [ ] Change `upload` to the argv and `input` text in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "keeps_token_off_curl_argv or file_named_dash_never_reads_stdin or AttachTests"` passes.
- [ ] Add a `recording_server` context manager to the test module: it serves a `BaseHTTPRequestHandler` subclass from the http.server module on 127.0.0.1 port 0 in a daemon thread, records each POST as a dict of its headers plus the body bytes it read by `Content-Length`, answers 200 with an empty body, keeps request logging off stderr, yields the base URL and the record list, and shuts the server down on exit. Add `test_real_curl_reads_authorization_from_stdin`, skipped with reason `SKIPPED, NOT PASSED: needs curl on PATH` when curl is absent: it writes `a.png` holding the bytes "PNGDATA" to a temp dir, patches `BASE_URL` in the globals of `upload` to the stub URL, sets the environment variables "NO_PROXY" and "no_proxy" to "127.0.0.1" so a configured proxy cannot intercept the call, calls `upload` with token `tok-marker`, and asserts it returns true, one request was recorded, its `Authorization` header is `Bearer tok-marker` and its `X-Atlassian-Token` header is `nocheck` (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k real_curl_reads_authorization -rs` passes and reports no skip on a machine with curl.
- [ ] Make the three SKILL.md edits in Solution (depends on: previous task) - Acceptance: `rg -c "7\.55" skills/publish-confluence-docs/SKILL.md` prints 2, `rg -c "process list" skills/publish-confluence-docs/SKILL.md` prints 1, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs` exits 0.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "token to curl on stdin" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs/tests -k "keeps_token_off_curl_argv or file_named_dash_never_reads_stdin or real_curl_reads_authorization" -rs` passes with no skip.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs` exits 0.
- The project's full test gate passes: `uv run python scripts/gate.py`.
