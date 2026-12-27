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
