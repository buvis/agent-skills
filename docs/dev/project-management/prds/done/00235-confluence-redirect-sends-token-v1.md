---
catchup: skip
design: skip
default_model: sonnet
model_tier_rationale: record of a shipped fix; nothing is left to build
---

# Confluence scripts send the token to another host on a redirect

Scope: worktree feature/backlog-confluence
Status: implemented in commit 17bc1bab, saved straight to done/.

## Problem

`urllib.request.urlopen` follows a redirect and copies the `Authorization` header to the new location, also when the host differs. An SSO gateway that redirects to its login host therefore receives the Confluence token. The PRD 00228 review reproduced this with two local servers.

## Solution

Both scripts install a redirect handler that refuses a redirect to another origin (scheme, host or port), or one that carries userinfo. Following without the header was rejected: it only ends at a login page and hides the cause. An `http` to `https` redirect is refused too.

## Requirements

### Must have
- No request with the token reaches another origin.
- The script prints one error line that names the redirect target, and exits 1.
- A redirect within the same origin still works.

## Implementation

### Module: confluence scripts
- **Location**: `skills/publish-confluence-docs/scripts/confluence_attach.py`, `skills/publish-confluence-docs/scripts/confluence_embed_images.py`
- **Responsibility**: refuse redirects that leave the origin of the request
- **Exports**: `SameOriginRedirect`, `origin`

### Dependencies
- No dependencies.

## Tasks

### Phase 0: Foundation
- [x] Refuse cross-origin redirects in both scripts - `RedirectTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` passes.

### Phase 1: Core
- [x] CHANGELOG `Fixed` entry (depends on: Phase 0) - `CHANGELOG.md` names the refusal.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs -k RedirectTests` passes.
