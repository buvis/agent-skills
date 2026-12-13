---
head_sha: d15db2c9386f6a093c1b27426e02726a70ba1371
reviewers: alice, blake, eve, bob, carl
---

# Review 1: 00211 ABAP checkers treat --help as a directory

Fast-track lane, one card (`00211-abap-checkers-treat-help-directory-v1-c1`).

## Alice

**00211-c1:** R1 to R13 pass. 2 LOW: the research-only order test passes before and after the change (the card declares it a refactor guard); no test covered directory plus `--selftest` or an unknown option. The second is fixed in `d15db2c`.

## Blake

**00211-c1:** no issues. B1 to B19 pass.

## Eve

**00211-c1:** 5 FIX, 5 KNOWN, D1 to D5 pass.
- HIGH, workflow state: full gate red because the backlog-to-wip PRD move was unstaged. Staged; `scripts/test_public_doc_paths.py` passes.
- MEDIUM: exactly-one rule half pinned. Fixed with both-selector and error-text tests.
- LOW: help docstring unpinned, colour fragility on Python 3.14+, argparse abbreviation. All fixed (`allow_abbrev=False`, `PYTHON_COLORS=0`, docstring assertion).
- KNOWN (deferred): `check_review.py --help` still prints `not a directory: --help`. Out of the card's file list; needs a follow-up PRD or plan step.

## Bob

**00211-c1:** first codex run was unusable (sandbox rejected `cat`); the inlined retry gave 2 MEDIUM, 3 LOW. `--self` abbreviation and the test gaps were fixed. The "CHANGELOG entry omitted" finding is a false positive: the retry prompt inlined an excerpt of the diff, and the entry is present at CHANGELOG.md under `[Unreleased]` / `### Fixed`. The double-negation guard is kept as the PRD text gives it.

## Carl

**00211-c1:** no issues. R1 to R13 pass.

Verdict: converged

Tests: 5407 passed, 0 failed, 12 skipped (fast-track batch suite)

codex_rung_guard: not fired
