# Design: Confluence scripts crash, hang or mislead on bad input and answers (00233)

## Architecture fit

The work stays inside one skill, `skills/publish-confluence-docs/`. Two standalone scripts talk to the Confluence REST API with `urllib`. Each script runs as `python scripts/<name>.py`, imports only the standard library, and holds its own copy of `origin`, `SameOriginRedirect` and `get_token` (PRD 00235). No other skill imports them.

Both scripts have the same three stages: check the input, call the API, and turn an exception into one `ERROR:` line with exit 1. This change completes the first stage and makes one function per script the only place that calls `urlopen`.

Python floor: CI runs the tests on 3.10 and 3.13, on Linux and Windows.

## Module placement

Edits, and one new test file:

- `skills/publish-confluence-docs/scripts/confluence_attach.py`
- `skills/publish-confluence-docs/scripts/confluence_embed_images.py`
- `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`: input checks and messages
- `skills/publish-confluence-docs/tests/test_confluence_transport.py` (new): timeouts, transport errors and listing shapes. The first file would pass the limit of 800 lines with them. It imports the helper functions from the first file, as other test files in this repo do.
- `CHANGELOG.md` (one entry under `[Unreleased]`, `### Fixed`)

## Interfaces & contracts

### Both scripts (same code in each, except the no-token text)

Add `http.client` to the import line. `get_token` does not change: `test_confluence_portability.py` pins that it returns `None` without a token and returns an explicit value as the same object. The `BASE_URL` line gains `.strip()`, because `urllib` accepts surrounding whitespace today and the new check would refuse it.

```python
BASE_URL = os.environ.get("CONFLUENCE_BASE_URL", "").strip().rstrip("/")
TIMEOUT = 30  # seconds without an answer, for every urlopen call

def input_error(token):
    """Return the text for a bad base URL or token, or None. It never quotes either value."""
    if not BASE_URL.lower().startswith(("http://", "https://")):
        return "CONFLUENCE_BASE_URL must start with http:// or https://."
    if not token:
        return "No token found. Set CONFLUENCE_TOKEN or pass --token."  # embed: "No token."
    if "\r" in token or "\n" in token:
        return "the token contains a line break."
    return None

def fetch_json(req):
    """Return the decoded answer. A failed exchange is a one-line OSError, a bad body a ValueError."""
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
    except (OSError, ValueError) as exc:
        # A redirect loop has a three-line text. str, because the repr can hold the token.
        raise OSError(" ".join(str(exc).split())) from exc
    except http.client.HTTPException as exc:
        # IncompleteRead and BadStatusLine. repr names the type and escapes line breaks.
        raise OSError(f"HTTP exchange failed: {exc!r}") from exc
    try:
        return json.loads(body)
    except RecursionError as exc:
        raise ValueError("the answer is nested too deeply") from exc
```

- The no-token line is the only difference between the two copies, and both texts are the current ones. The code above shows attach. In the embed script the line is `return "No token."`. Leave the `# embed:` comment out of both scripts.
- The text of an `OSError` stays as it is today, but each run of whitespace in it becomes one space.
- `main` replaces its `token = get_token(args.token)` line and its `if not token:` block with:

```python
    token = (get_token(args.token) or "").strip()
    problem = input_error(token)
    if problem:
        print(f"ERROR: {problem}", file=sys.stderr)
        return 1
```

- Exact line for a bad token: `ERROR: the token contains a line break.`
- Exact line for a bad base URL: `ERROR: CONFLUENCE_BASE_URL must start with http:// or https://.`
- Exit codes: 1 for both lines above. A missing `CONFLUENCE_BASE_URL`, a missing `CONFLUENCE_SPACE_KEY` and a bad `PAGE_ID` stay argument errors with exit 2, and they are still checked first.
- `urlopen` is called only in `fetch_json`. The `except` clauses in `main` keep their types and their prefixes.

### `confluence_attach.py`: `get_existing_attachments(page_id, token)`

Same signature and return value. `data = fetch_json(req)`, then these `ValueError` texts, in this order:

1. (existing) `expected a JSON object with a results list`
2. `expected a title and an id in every listing item`, unless every item is a `dict` with a `str` `title` and a `str` or `int` `id`
3. `expected _links to be a JSON object`, unless `data.get("_links", {})` is a `dict`
4. `a listing page repeats earlier attachments`, when a page with items has a `next` link but added no new title to the map. Without this check a server that ignores `start` keeps the script in the loop forever.

The end of the loop body, after the shape checks:

```python
        known = len(existing)
        existing.update({a["title"]: a["id"] for a in results})
        if not results or "next" not in links:
            return existing
        if len(existing) == known:
            raise ValueError("a listing page repeats earlier attachments")
        start += len(results)
```

An empty page ends the listing, also when it has a `next` link. That is the behavior today, and it stays.

A last page (no `next` link) may repeat a title, because an attachment added during the listing moves the page border.

`main` prints them with its existing prefix `ERROR: could not list attachments: response is not Confluence JSON (a login or proxy page?): `. No upload runs after a listing error. A listing without a `results` key still means "no attachments" (00206 decision).

### `confluence_embed_images.py`

- `get_page` and `update_page` call `fetch_json(req)`. Signatures and return values stay.
- `get_page` shape text: `expected a page object with body.storage.value and version.number, and a string title`
- The PUT failure line in `main`, for every exception it catches:
  `ERROR: page update failed: {exc}; the update may have been applied, check the page before you run this again`

### `test_confluence_exit_codes.py`

New tests, names from the PRD: `test_token_with_line_break_is_refused`, `test_schemeless_base_url_is_named`. The other names are free.

## Data flow

1. `main` parses the arguments. Argument errors exit 2.
2. `main` strips the value from `get_token`. No token gives an empty string.
3. `input_error(token)` returns a text, or `None`. A text ends the run with exit 1 before `install_opener` and before any request.
4. The caller builds a `Request` and passes it to `fetch_json`. The timeout also applies to a same-origin redirect, because `urllib` hands `req.timeout` on.
5. `fetch_json` raises `OSError` when there is no complete answer, and `ValueError` when the body is not usable JSON. The shape checks raise `ValueError`.
6. `main` prints one line and returns 1. Attach words `OSError` and `ValueError` differently, so an error from before the body is read is no longer called "not Confluence JSON".

`RemoteDisconnected` is both an `OSError` and an `HTTPException`. The first `except` clause takes it, so its text stays as it is today.

Measured with real sockets on Python 3.15 (2026-12-27). The redirect loop, the nested body and the short body give the same result on 3.10 and 3.13:

| Answer | Raised in | Type | Caught today |
|---|---|---|---|
| body shorter than `Content-Length`, or a bad chunk | `resp.read()` | `IncompleteRead`, not an `OSError` | no |
| `garbage\r\n` as status line | `urlopen` | `BadStatusLine`, not an `OSError`; its `str` ends in `\r\n` | no |
| connection closed with no answer | `urlopen` | `RemoteDisconnected`, an `OSError` | yes |
| no header or body data within the timeout | `urlopen` or `resp.read()` | `TimeoutError`, an `OSError` | yes, but no timeout is set |
| space or bad port in the base URL | `urlopen` | `InvalidURL`, not an `OSError` | no |
| redirect loop inside the same origin | `urlopen` | `HTTPError`; its `str` has three lines | yes, but it prints three lines |
| 200000 nested brackets | `json.loads` | `RecursionError` | no |
| token with CR or LF inside | `urlopen` | `ValueError`; its text holds the token | yes, and it prints the token |
| token with a character outside latin-1 | `urlopen` | `UnicodeEncodeError`; its `repr` holds the token, its `str` does not | yes, and attach calls it "not Confluence JSON" |

A folded line break (`\n` and then a space) passes the `http.client` header check and is sent. `input_error` refuses it too.

## Reuse inventory

- `skills/catchup-herdr-gallery/scripts/scout_gallery.py:97-105`: the repo's pattern for a `urllib` read (timeout, then `OSError`, `ValueError`, `RecursionError` and `http.client.HTTPException` caught together). Follow the exception set. Do not copy its `{error!r}` for `ValueError`: here the `repr` can hold the token.
- `skills/use-qwen/scripts/eval_harness/engines.py:306-310`: the same exception set, a second precedent. Not importable from this skill.
- In the test file: `load`, `quiet`, `response`, `curl`, `EmbedTests.run_with_answers`, `EmbedTests.assert_clean_failure`, `AttachTests.run_listing_body`, and `redirect_server` as the model for a raw-socket server. `RedirectTests.run_main` shows how to set `no_proxy` and `BASE_URL` for a local server.
- `test_confluence_portability.py` also runs both scripts (`PUBLISHERS`). It must pass unchanged.
- Shared request helper: nothing found, greps tried: `def (fetch|request|get_json|read_json|load_json|one_line|http|api)\w*`, `urlopen\(`, `HTTPException`.

## Alternatives considered

1. **Smallest diff: widen each `except` and add `timeout=30` to the three calls.** No new function. But attach needs a third `except` clause, the line break of `BadStatusLine` must be handled at three print sites, and an error from before the body is read is still called "not Confluence JSON".
2. **One `fetch_json` and one `input_error` in each script (chosen).** About 15 lines more per script. It buys one place for the timeout and for the rule on `repr` and `str`, and the `except` clauses in `main` stay as they are. The scripts stay standalone, as PRD 00235 left them. The cost is two copies, so every transport and input test runs against both scripts.
3. **A shared module `confluence_http.py`.** It removes the copies, also those from 00235. Rejected here: the PRD names the two scripts as the location, and the tests load each script with `runpy.run_path`, which does not put `scripts/` on `sys.path`, and patch `BASE_URL` in the script's globals. That is a refactor of shipped code, not part of this fix.

4. **A size cap with `resp.read(limit)`** (asked for by reviewer 2). Rejected. Measured on 3.10, 3.13 and 3.15: with a limit, `http.client` does not raise `IncompleteRead` for a short body. A cut body `{}` was then accepted as a valid answer. The PRD asks for the opposite. The peer is the Confluence server that the user configured, and a cap can also refuse a large page that works today.

## Risks & edge cases

- **Token leak.** No text that these scripts or the Python library make from the token may hold it. `input_error` never quotes a value, `fetch_json` uses `str` for a `ValueError`, and the one `ValueError` whose `str` holds the token needs a CR or LF, which `input_error` has refused. A server that copies the `Authorization` header into its own status line is out of scope: that server has the token already, and the line goes only to the user who owns it.
- **Token in `CONFLUENCE_TOKEN`.** This is the recorded contract of the skill (`SKILL.md` notes, PRD 00205). The caller supplies the value at run time and nothing stores it. This PRD does not change it.
- **"May have been applied" on a 4xx answer.** An HTTP 409 or 403 normally means that the page did not change. The PRD asks for the text on every failed PUT answer. The error itself (`HTTP Error 409: Conflict`) stays in the line, so the reader can judge. The message can warn too much, never too little.
- **The timeout is per socket operation, not for the whole run.** A server that sends one byte every 20 seconds is not stopped. The PRD asks for `timeout=30` only.
- **The `curl` upload has no timeout.** The PRD limits the timeout to `urlopen`. A large upload can take longer than 30 seconds.
- **`id` type.** The API documents a string. An `int` is accepted too, because it works today.
- **Not covered.** These cases exist today, nobody reported one, and the PRD does not name them:
  - A malformed IPv6 base URL fails when the `Request` is built, outside `fetch_json`. Attach still calls it "not Confluence JSON" (one line, exit 1).
  - A server that sends a new title on every listing page, without an end, is not stopped.
  - An empty page with a `next` link ends the listing early. A file whose attachment is missing from the map is then uploaded as new, and Confluence refuses the duplicate name. The script reports `FAIL` and exits 1.
  - An `id` of `true`, `0` or an empty string passes the type check. The upload then fails with the HTTP status of the server.
  - A base URL that holds `user:password@` can put the password in the `InvalidURL` text. The traceback shows the same text today.
- **`main` length.** `main` in the embed script has 53 lines after this change (52 now). Splitting it is not part of this fix.
- **Next changes.** PRD 00234 edits the converters, not these scripts. A shared module (alternative 3) stays possible: both functions are the same in each script. A retry on failure would go into `fetch_json`, for the GET only.
- **Rollback.** Revert the commit. The scripts keep no state.

## Test strategy outline

The tests go into the two files named in "Module placement". A failure case runs `main` and asserts exit 1, exactly one stderr line, and the text. An accept case asserts the request that was made. Unless noted, a test runs against both scripts with `subTest`.

- `test_token_with_line_break_is_refused`: `a\nb`, `a\rb`, `a\r\nb` and `a\n b`, through `--token` and through `CONFLUENCE_TOKEN`. The line is exact, no request is made and no upload starts.
- Surrounding whitespace: a token ` tok\n` is sent as `Bearer tok`. A token of only whitespace gives the no-token line.
- `test_schemeless_base_url_is_named`: `example.invalid`, `localhost:8080` and `ftp://example.invalid`. The line names `CONFLUENCE_BASE_URL`, does not say "not Confluence JSON", and no request is made. `HTTPS://example.invalid` and ` https://example.invalid/ ` are accepted. For the second one, patch the test module's `ENV` dictionary around `load`, because `load` clears the environment.
- A raw-socket server sends a short body and a bad status line: `IncompleteRead` and `BadStatusLine` are in the line. These use real `http.client` behavior, not a mock. The server reads the full request before it answers and closes, because a close with unread bytes can reset the connection (Windows CI). The test sets `no_proxy` to `127.0.0.1`.
- Every `urlopen` call gets `timeout=30`: the attach listing, the embed GET and the embed PUT. A `TimeoutError` from `urlopen` and one from `resp.read()` both give the line.
- A binary body and a deeply nested body give the line.
- A redirect loop inside the same origin gives one line (local server).
- A token with a character outside latin-1: the line does not hold the token and, for attach, does not say "not Confluence JSON".
- Attach only: `{"results": null}`; an item without `id`, without `title`, with a non-string `title`, and an item that is not an object; `_links` as `null`, a list and a string. A page that repeats the previous one and has a `next` link gives the line after two requests. A last page that repeats a title is accepted. Also the exact text for an `OSError` listing failure.
- Embed only: a missing and a non-string `title` give a line that names `title`. A PUT that fails with an HTTP error, a timeout, a short body, a non-JSON body or a deeply nested body gives a line with `the update may have been applied`. A failed GET does not.

The existing tests in `test_confluence_exit_codes.py` and `test_confluence_portability.py` stay unchanged and must pass.

## Review log

dispatch 1 (claude): cardinal-sin 0, blocker 1, non-blocker 5, question 2

- blocker, fixed: stripping inside `get_token` broke `test_confluence_portability.py`. The strip moved to `main`.
- non-blocker, applied: "request not sent" was wrong for a bad redirect target. The text is now "request failed".
- non-blocker, recorded: `RecursionError` from a deeply nested body. Listed under "Not covered"; the reuse inventory now names the full exception set.
- non-blocker, recorded: a same-origin redirect loop prints three lines. Listed under "Not covered".
- non-blocker, recorded: a password in the base URL can reach the `InvalidURL` text. Listed under "Not covered".
- non-blocker, applied: rules for the raw-socket test server.
- question, applied: a base URL with surrounding whitespace works today, so `BASE_URL` is stripped, not refused.
- question, applied: the test outline separates failure cases from accept cases.

dispatch 2 (codex): cardinal-sin 2, blocker 3, non-blocker 4, question 0

- cardinal-sin, half fixed and half refuted: endless pagination now ends with an error (listing check 4). A cap on the body size is refuted by measurement, see alternative 4.
- cardinal-sin, refuted: `CONFLUENCE_TOKEN` is the skill's recorded contract, not a choice of this design. See "Risks".
- blocker, refuted: a server that echoes the token in its own status line. The claim in "Risks" was too wide and now names its limit.
- blocker, fixed: `RecursionError` becomes a `ValueError`, so a nested PUT answer gets the warning too.
- blocker, fixed: `fetch_json` makes every exchange error one line, also the redirect loop.
- non-blocker, recorded: boolean, zero and empty ids. Listed under "Not covered".
- non-blocker, applied: `RemoteDisconnected` has two base classes. The `OSError` clause is first now, and the comments are correct.
- non-blocker, applied: how to set the environment for the whitespace test.
- non-blocker, applied: the contract block holds the exact no-token text, no placeholder.

dispatch 3 (codex): cardinal-sin 0, blocker 2, non-blocker 2, question 0

Both refutations of dispatch 2 were accepted. The two blockers were settled after this dispatch, by measurement and by a text fix. No reviewer has seen that last edit.

- blocker, refuted: `OverflowError` for a very large `Content-Length`. The `fetch_json` of this doc ran against real sockets with `2**64` and `10**15` on 3.10.22, 3.13.18 and 3.15.2. Each run gave one line with `IncompleteRead`. The same run covered the short body, the bad status line, the missing answer, both timeouts, the redirect loop, a binary body, the nested body and the token outside latin-1: one line each, no token in the text, no traceback.
- blocker, fixed: the text of listing check 4 did not match its code for an empty page with a `next` link. The code is right, because an error there would block uploads that work today. The text now says so, and "Not covered" names the result.
- non-blocker, applied: the contract now says that whitespace runs are collapsed, not only line breaks.
- non-blocker, rejected: a boolean `version.number`. The 00228 review refuted the same finding, because no login or proxy page gives this shape.
