---
design: skip
default_model: opus
model_tier_rationale: preserve curl upload behavior, including the stdin header and the path for a file named dash, while changing form parsing
---
# Confluence attachment paths and page ID validation

Source: [Agoge finding 11](../../audit-results/agoge-2026-12-06.md), accepted on 2026-12-10, and the [00205 completion review](../../reviews/00205-confluence-token-on-curl-argv-v1-review-1.md).

## Overview

### Problem Statement

curl interprets commas and semicolons in an unquoted `-F` path as form syntax. Since 00205 adds the working directory to relative paths, even `a.png` fails if that directory contains a comma or semicolon. The same change uses `os.path.abspath`, which collapses `..` before the filesystem can follow a directory symlink and can select a different file.

The attachment command also accepts arbitrary text as a page ID and inserts it into authenticated request URLs. The attachment test module docstring still claims that every HTTP call is faked, although 00205 added a real curl test against loopback.

### Target Users

Users who upload or update Confluence attachments with `confluence_attach.py` and maintainers of its regression tests.

### Success Metrics

- The named regression tests below pass. Both real-curl tests added here run with no skip on a host with curl.
- The project gate passes with `uv run python scripts/gate.py`.
- 00205 and 00207 reach master together after 00207 passes review.

## Functional Decomposition

### Capability: Confluence attachment uploads

#### Feature: Preserve the attachment path in curl
- **Description**: Pass one literal path to curl, including delimiters anywhere in the path and parent directory components.
- **Inputs**: The supplied path and the current working directory.
- **Outputs**: A single argv element immediately after `-F`.
- **Behavior**: Use `os.path.join(os.getcwd(), filepath)`. Preserve `link/../a.png` and leave a fully qualified path intact. Escape each backslash first, then each double quote, and enclose the entire path in double quotes after `file=@`. The quotes are part of the curl argument. Keep the existing basename lookup, HTTP status and exit behavior, and `-H @-` with the header text on stdin. The joined path for `-` still names a local file.

The following expressions define the argument:

```python
path = os.path.join(os.getcwd(), filepath)
escaped_path = path.replace("\\", "\\\\").replace('"', '\\"')
form_value = f'file=@"{escaped_path}"'
```

For a path containing a quote and a backslash the resulting argv element is:

```text
file=@"/work/q\"b\\s.png"
```

#### Feature: Validate the page ID before requests
- **Description**: Accept only a nonempty string of ASCII digits.
- **Inputs**: The parsed `PAGE_ID` argument.
- **Outputs**: The original ID for valid input, or argparse usage and exit status 2 for invalid input.
- **Behavior**: Set the argument help to `Confluence page ID (digits only)`. Immediately after parsing, before any other check or request, use `if not (args.page_id.isascii() and args.page_id.isdigit()):` and call `p.error(f"PAGE_ID must be digits only (0-9), got {args.page_id!r}")` on failure.

#### Feature: Describe the attachment test coverage
- **Description**: Describe the fakes and the real curl loopback calls in the module docstring.
- **Inputs**: The test module has the stale sentence “All HTTP and renderer calls are faked”.
- **Outputs**: The exact replacement docstring below.
- **Behavior**: Recheck the premise before editing. If the docstring changed, skip this edit and report the change.

```python
"""Exit codes, attachment pagination, and curl uploads to a local test server."""
```

CHANGELOG entry under `## [Unreleased]` and `### Fixed`:

```markdown
- **publish-confluence-docs**: Confluence attachment uploads preserve parent directory components and handle commas and semicolons in file and directory names. The command rejects page IDs that contain anything other than ASCII digits.
```

## Structural Decomposition

### Repository Structure

```text
.
├── CHANGELOG.md
└── skills/publish-confluence-docs/
    ├── scripts/confluence_attach.py
    └── tests/test_confluence_exit_codes.py
```

### Module: Attachment command
- **Maps to capability**: Confluence attachment uploads
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`
- **Responsibility**: Validate the page ID and pass the supplied path to curl.
- **Exports**: `upload` and `main` retain their signatures.

### Module: Attachment regression tests
- **Maps to capability**: Confluence attachment uploads
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`
- **Responsibility**: Check the curl argument, page ID rejection, and the multipart uploads. Update the test module docstring.
- **Exports**: Reuse `AttachTests` and `recording_server`.
- New symbols: `test_page_id_must_be_ascii_digits`, `test_upload_quotes_form_path`, `test_upload_preserves_parent_path_component`, `test_real_curl_uploads_special_names_intact`, `test_real_curl_uploads_from_delimited_working_directory`

### Module: Release note
- **Maps to capability**: Confluence attachment uploads
- **Location**: `CHANGELOG.md`
- **Responsibility**: Record the upload and page ID fixes under Unreleased.
- **Exports**: The Fixed entry specified above.

## Dependency Graph

### Foundation Layer (Phase 0)

- **Attachment regression tests**: Use the command and loopback recorder from 00205 and the listing behavior delivered by 00206. Start 00207 after both PRDs are done.

### Core Layer (Phase 1)

- **Attachment command**: Depends on the regression tests exposing the failures. 00206 edits the listing error handler in the same file.

### Integration Layer (Phase 2)

- **Release note**: Depends on the verified attachment command change. Merge 00205 and 00207 to master together.

## Implementation Phases

### Phase 0: Foundation

**Goal**: Reproduce the attachment failures before changing the command.

**Tasks**

- [ ] Add `test_page_id_must_be_ascii_digits`, `test_upload_quotes_form_path` and `test_upload_preserves_parent_path_component` to `AttachTests` (depends on: 00205 and 00206 done). Use the exact cases and assertions under Critical Scenarios. - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "page_id_must_be_ascii_digits or upload_quotes_form_path or upload_preserves_parent_path_component"` reports an assertion failure in each of the three named tests against the baseline.
- [ ] Add `test_real_curl_uploads_special_names_intact` and `test_real_curl_uploads_from_delimited_working_directory` to `AttachTests` (depends on: 00205 and 00206 done). Use the loopback setup and cases under Critical Scenarios. - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "real_curl_uploads_special_names_intact or real_curl_uploads_from_delimited_working_directory" -rs` exercises both tests on a host with curl and fails on the unquoted baseline, including both working directory cases.

**Exit Criteria**: The five tests collect and reproduce their respective failures on the baseline with curl installed.

### Phase 1: Core

**Goal**: Validate page IDs and upload paths with their intended spelling.

**Tasks**

- [ ] Apply the page ID check and help text in `main` and the quoted form argument in `upload` (depends on: Phase 0). Verify the baseline still uses `os.path.abspath` in the `-F` element and accepts unchecked page IDs. Skip and report a premise that has changed. In `test_upload_file_named_dash_never_reads_stdin`, compare the whole `-F` element to a quoted absolute path ending in `-`. Escape the cwd's backslashes and quotes in the expected argument, or patch the cwd to a fixed value and use a literal expected argument. - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k AttachTests -rs` passes with curl installed and no skip.

**Exit Criteria**: The five new tests and existing attachment tests pass, including the stdin header and dash-path regressions.

### Phase 2: Integration

**Goal**: Record the verified change and correct the test docstring.

**Tasks**

- [ ] Update the module docstring in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` (depends on: Phase 1). Confirm the first line still holds the stale sentence before editing. Skip and report if the premise has changed. - Acceptance: `head -n 1 skills/publish-confluence-docs/tests/test_confluence_exit_codes.py | rg -Fx '"""Exit codes, attachment pagination, and curl uploads to a local test server."""'` matches.
- [ ] Add the specified Fixed entry to `CHANGELOG.md` (depends on: Phase 1). - Acceptance: `awk '/^## / { unreleased = ($0 == "## [Unreleased]") } /^### / { fixed = ($0 == "### Fixed") } /Confluence attachment uploads preserve parent directory components/ { total++; if (unreleased && fixed) matched++ } END { exit !(total == 1 && matched == 1) }' CHANGELOG.md` exits 0.

**Exit Criteria**: The two documentation checks pass and `uv run python scripts/gate.py` succeeds.

## Test Strategy

### Critical Scenarios

- **Invalid IDs**: In `test_page_id_must_be_ascii_digits`, call `main` with each of `../../x`, `12a`, the empty string, ` 12` and `١٢٣`, then `a.png` and `--token t`. Fake `urllib.request.urlopen` with a valid empty listing using `response`, and `subprocess.run` with HTTP 200. For every case assert `SystemExit` code 2, stderr containing `PAGE_ID must be digits only`, and neither mock called. Capture stderr directly.
- **Quoted argument**: In `test_upload_quotes_form_path`, fake `subprocess.run` with HTTP 200 and call `upload` for `d;type=text.png`, `a,b.png` and `q"b\s.png` as absolute paths. Assert that the element after `-F` is exactly the literal expected argument for each case. Use `/work/` as the absolute prefix on POSIX and `C:/work/` on Windows. These mock cases need no filesystem entries.
- **Parent component**: In `test_upload_preserves_parent_path_component`, fake `subprocess.run` with HTTP 200 and patch `os.getcwd` to `/work/` on POSIX or `C:/work/` on Windows. Call `upload` with the literal relative path `link/../a.png`. Assert the element after `-F` equals the literal `file=@"/work/link/../a.png"` on POSIX or `file=@"C:/work/link/../a.png"` on Windows. No real symlink is needed.
- **Real curl setup**: Reuse `recording_server` on `127.0.0.1`, patch `BASE_URL` in the globals of `upload`, and set both `NO_PROXY` and `no_proxy` to `127.0.0.1`. Each case must return true and add exactly one recorded POST with the case's file bytes. When curl is absent, skip with `SKIPPED, NOT PASSED: needs curl on PATH`.
- **Special filenames**: In `test_real_curl_uploads_special_names_intact`, write files with bytes `PNGDATA` in a temp directory. Pass absolute paths to `upload`. For `r;filename=renamed.png` and `a,b.png` assert that the recorded multipart Content-Disposition contains each original filename. On POSIX also upload `q"b\s.png` and check the bytes. Windows reserves the quote and backslash in a filename, so the faked test covers that case there. curl versions encode that quote differently in Content-Disposition.
- **Special working directories**: In `test_real_curl_uploads_from_delimited_working_directory`, create separate temp directories named `with,comma` and `with;semicolon`. In each, write `a.png` with bytes `PNGDATA`, make the directory the actual cwd, and pass just `a.png` to `upload`. Assert filename `a.png` in the recorded multipart Content-Disposition and restore the original cwd in `finally` before temp cleanup. Run both cases as subtests on POSIX and Windows.

The original finding used a shim for the failed upload and unvalidated ID. A local curl 8.7.1 probe on 2026-12-10 confirmed the quoted path cases. The new tests use fakes for argument inspection and loopback for curl parsing. All acceptance runs without a Confluence account.

## Risks

- curl 8.7.1 sends `%22` for a double quote in multipart filenames. A Confluence server that preserves that encoding may title the attachment differently from the local basename, which can affect later updates. The byte assertion for this case allows curl's existing encoding behavior.
- Quoting applies to the whole joined path, including Windows path separators. The dash-path and cwd tests cover the stdin guard and the native paths. The argv test covers `..` without requiring a filesystem symlink.
- Keep the working tree integration order from the Confluence plan. 00206 starts next, and 00205 stays off master until 00207 is complete.
