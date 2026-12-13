---
head_sha: 473bdbc6504468569720a7be3cf6cda174be1ded
reviewers: alice, blake, eve, bob, carl
---

# Review: 00225-outward-devtmp-link-leaves-repo-v1

Diff range: `f6c6217c5306444b96e9c39d0d23b8ab921a454c..473bdbc6504468569720a7be3cf6cda174be1ded`

codex_rung_guard: not fired

Lane: fast-track, one card (`00225-outward-devtmp-link-leaves-repo-v1-c1`). Consensus lane ran as the `autopilot:alice` subagent (workflow path not used). Bob's first codex run hit a sandbox start error and reported nothing usable; the one retry with the diff inlined produced the findings below.

## Alice

**00225-outward-devtmp-link-leaves-repo-v1-c1**
- ⚪ brush copy of the allowlist helpers had no direct tests (fixed in rework).
- ⚪ `test_brush_scripts.py` over 800 lines; 1496 before this diff (out of scope).
- ⚪ purge copy of `allowed_outward_roots` wraps differently from the brush copy (style).
- ⚪ four control tests pass on pre-change code by design.

## Blake

**00225-outward-devtmp-link-leaves-repo-v1-c1**
- ⚪ tilde expansion goes beyond the card (harmless).
- ⚪ check-then-act window on the symlink (needs local write access).
- ⚪ `--repo <outside>/docs/dev/tmp` typed as a real path is not refused (intended).

## Eve

**00225-outward-devtmp-link-leaves-repo-v1-c1**
- 🟠 Windows CI break: tilde test set only HOME. Confirmed, fixed in rework (own test using `isolate_home`).
- 🟡 purge dry-run refusal, brush allowlist copy, dangling outward link, brush every-path-as-typed, `--all` refused link hiding its owner's store: all fixed and pinned in rework.
- ⚪ allowlist-setter doc sentence: added to SKILL.md.
- Delta review (rework): all seven resolved, no regression. Residual LOW: under `--all` a refused link is reported only when its label sorts before its owner's (reporting gap, no unsafe action). KNOWN: inward link to the repo root is trusted; `.trash`, batch dir and manifest links below an ordinary store still leave the repo; the allowlist does not bind a store to a repo; brush SKILL.md lacks the "agent must not set the variable" rule.

## Bob

**00225-outward-devtmp-link-leaves-repo-v1-c1**
- 🟡 an ancestor symlink above a missing `docs/dev/tmp` can be refused (correct: writes would land outside).
- 🟡 tests omit missing and dangling stores (dangling fixed in rework).
- ⚪ assertion strictness; brush test file size.

## Carl

**00225-outward-devtmp-link-leaves-repo-v1-c1**
- ✅ No issues found.

Verdict: converged
Tests: 5429 passed, 0 failed, 12 skipped (fast-track batch suite, `uv run python scripts/gate.py`, exit 0, at 473bdbc)
