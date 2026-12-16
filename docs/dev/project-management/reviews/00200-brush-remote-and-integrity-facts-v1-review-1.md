---
head_sha: 307c4deda6aa6b15b0941f843857a6bab90e5de9
reviewers: alice, blake, eve, bob
---

Fast-track lane, one card (00200-brush-remote-and-integrity-facts-v1-c1), one rework round, one delta review. Carl (gemini) did not run (known unavailable). Full per-card report: docs/dev/tmp/00200-brush-remote-and-integrity-facts-v1-c1-fast-track-review.md (untracked scratch; the content below is the durable copy).

## Alice

**00200-brush-remote-and-integrity-facts-v1-c1**
- 🟡 Full-mode registration of integrity and history_secrets had no test. Fixed in rework (two main() tests without --fast).
- 🟡 main() was 52 lines. Fixed in rework (build_sections helper, main() is 27 lines).
- 🟡 Integrity guard did not treat a null fact as blocking. Fixed in rework (one sentence added; wording refinements deferred, see Eve).
- ⚪ gather_history_secrets raised KeyError on a malformed report. Fixed in rework (ValueError, three shapes tested).
- ⚪ Pipe in a ref name nulls the fact with a visible warning. Not fixed, informational.
- ⚪ Non-goals line is one long line. Not fixed, style only, text is verbatim from the card.

## Blake

**00200-brush-remote-and-integrity-facts-v1-c1**
- ⚪ KeyError on a malformed gitleaks entry. Fixed in rework.
- ⚪ 200-entry cap on remote_branches is not in the spec. Harmless, left as is.
- ⚪ The fsck guard is prose only, as the spec asks.

## Eve

**00200-brush-remote-and-integrity-facts-v1-c1**
- 🟠 Fake gitleaks script fails on Windows CI. Confirmed, fixed in rework with a POSIX-only skipif.
- 🟠 Read-only git object unlink fails on Windows. Confirmed, fixed in rework with chmod.
- 🟠 Full mode unpinned by tests. Confirmed, fixed in rework.
- 🟡 Not fixed (deferred): origin/default base unpinned by a test, --exit-code 0 unpinned, 200 cap applied after merge-base work, temp-file cleanup and caps unpinned, gitleaks missing from the SKILL.md and README dependency list, fsck-timeout path untested.
- Delta review: items fixed except the short-ref spelling. A tag named origin/default makes the default branch show as a merged remote branch (name from refname:short). 1 MEDIUM survives; deferred.

## Bob

**00200-brush-remote-and-integrity-facts-v1-c1**
- First codex run could not read files (sandbox_apply failed). Retry with inlined inputs reported.
- 🟠 Ambiguous short refs mark an unmerged branch merged. Confirmed (reproduced), base and tip fixed in rework; spelling residual noted under Eve.
- 🟠 MANUAL command templates unquoted. Refuted: MANUAL items are human-run, like every other cmd in the skill.
- 🟠 Raw gitleaks stderr in warnings. Refuted: nonzero exit means an operational error, stderr is bounded to 200 characters like existing git and gh paths.
- 🟡 Items overlapping Alice and Eve (malformed report, main() size, full-mode test) fixed in rework. NUL separator, 200-cap early stop, secret-history ordering note in the report template: deferred.
- The codex output also echoed the format example lines, which the consolidation table lists as rows; they are noise, not findings.

Verdict: 1 findings
Tests: 5451 passed, 0 failed, 12 skipped (fast-track batch suite)
codex_rung_guard: not fired
