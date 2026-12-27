# Assumptions: PRD 00233 (Confluence scripts, bad answers)

## 1: Refuse bad tokens and base URLs before any request in both scripts

- Tess: an empty or absent token gives the script's no-token line, the same as a token of only whitespace.
- Tess: with a bad base URL and a bad token, only the base URL line is printed.
- Tess: every trailing slash of the base URL is dropped, so `http://other.invalid//` becomes `http://other.invalid`.
- Tess (strengthen): a refusal prints nothing on stdout, and a good run prints neither the first 4 nor the last 4 characters of the token.
- Tess: not tested, because the contract gives no text: an empty, unset or whitespace-only base URL, and a blank `--token` while `CONFLUENCE_TOKEN` is set.
- Orchestrator: a token with a space or a tab inside it is sent unchanged; only CR and LF are refused.
- Orchestrator: a base URL of only whitespace now counts as missing and gives the argument error with exit 2.
- Orchestrator: the 50-line limit asked for `place_image` in the embed script. It moves code only.

## 2: Add timeouts and catch transport and shape errors in both scripts

- Tess: an integer `id` may come back from `get_existing_attachments` as `7` or `"7"`; the tests compare the text form.
- Tess: `start` counts every item so far, repeated ones included.
- Tess: a page that repeats a title with a different `id` brings no new title, so it is refused.
- Tess: whitespace folding applies to the exchange text of all four requests: listing, second listing page, page read and page update.
- Tess: `RemoteDisconnected` is an `OSError` too, so its text is the plain error text.
- Tess: a failed update is checked by the start and the content of its line, not by the whole line, because task 3 adds text at the end.
- Ivan: a JSON boolean `id` is accepted, because `bool` is a subclass of `int` in Python and the contract does not name it.
- Orchestrator: for a token outside latin-1, the error line may name the one character that cannot be encoded, in escaped form. It never holds the token.

## 3: Say that the update may have been applied and name title

- Tess: an empty title is a string, so it is accepted; no test covers it, because the contract does not name it.
- Tess: `{}`, `[]`, a page inside a list and a `titles` key without `title` are wrong page shapes and give the same line.
- Tess: the stdout of a failed update with two images is not checked.
- Orchestrator: the update warning is also checked in `test_confluence_transport.py`, because the adversarial round showed that most kinds of failure were not covered.
