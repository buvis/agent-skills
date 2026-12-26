---
head_sha: e8373f473ac339b0a99f0daa731c9bfeab967ba2
reviewers: alice,blake,eve,bob
---

# Review: 00228-embed-images-crashes-and-unvalidated-page-id-v1

Diff range: `a4c6c16..e8373f4` (fast-track lane, one card, one rework)

codex_rung_guard: not fired

Gemini (Carl) did not report: Copilot says model `gemini-3.8-flash` is not available, and the one retry on the native CLI also exited 1.

## Alice

**00228-embed-images-crashes-and-unvalidated-page-id-v1-c1** (review-fanout workflow)

No blocking findings. Advisory notes:

- MEDIUM: `get_page` and `update_page` use a `valid` flag that a direct return would replace.
- MEDIUM: a token with a stray CR or LF is printed in the error line. The old traceback printed the same text.
- LOW: `run_with_answers` rebuilds the mock that the `response` helper builds.
- LOW: the comment on the wider except clause does not say why it catches ValueError.
- Rubric fails: R2 (the accept-path test passes on the old code; kept, it guards over-rejection), R12 (`main` is 52 lines, was 50).

## Blake

**00228-embed-images-crashes-and-unvalidated-page-id-v1-c1**

- MEDIUM: a page answer with no `title` raises KeyError. Fixed in `e8373f4`.
- MEDIUM: a token with a stray CR or LF is printed in the error line.
- MEDIUM, older than this card: a redirect to another host receives the bearer token.
- LOW: a cut-short HTTP response (`IncompleteRead`) still gives a traceback.
- LOW: a bad answer to the PUT says the update failed although it may have been applied.
- LOW, older than this card: the `urlopen` calls set no timeout.

## Eve

**00228-embed-images-crashes-and-unvalidated-page-id-v1-c1**

First pass: no in-scope defect. One low FIX (no binary-body test), one VERIFY (real SSO-fronted Confluence, needs operator access), five KNOWN (redirect token, IncompleteRead, missing title, raw decoder text, boolean version).

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Delta pass over `5c73bc4..e8373f4`: the missing-title crash is resolved. One new LOW: a missing or non-string `title` reports the body/version message. Not fixed; the lane allows one rework.

## Bob

**00228-embed-images-crashes-and-unvalidated-page-id-v1-c1** (codex; the first run could not read any file, the retry had the inputs pasted in)

- HIGH: missing `title` raises KeyError. Confirmed by verification, fixed in `e8373f4`.
- HIGH: JSON booleans pass the version check. Refuted by verification: the card asks to reject a non-int, and no login or proxy page gives this shape.
- MEDIUM: the accept-path test passes on the old code.
- MEDIUM: `main` is 52 lines.
- MEDIUM: `run_with_answers` wraps `BytesIO` in a mock without need.

R2: fail
R9: fail
R10: fail
R12: fail
D1: pass
D2: pass
D3: pass
D4: pass
D5: fail

Verdict: 1 findings
Tests: 5418 passed, 0 failed, 19 skipped (fast-track batch suite)
