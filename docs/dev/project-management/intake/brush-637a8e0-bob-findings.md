# Brush follow-up fixes: Codex review of ce4167b..637a8e0

Scope: worktree feature/backlog-brush

Source: plan step 22b, run 2026-12-22. One reviewer only. The severities are the reviewer's.
Not adjudicated, except the `load_tracked` item: confirmed by reading the code (it never checks the
`git ls-files` exit code). Decide on these before the draft PR.

## Outcome (plan step 22d, 2026-12-25)

Each fix has a regression test that failed on the old code.

- Fixed: remote merge base. PRD 00200 says `origin/<default>`. One old test asserted the wrong
  value (`merged` False for a branch merged into master); it now asserts True.
- Fixed: unqualified delete command. Reproduced: `--delete refs/tags/v1` removed the tag and left
  the branch. The tag-push command had the same fault.
- Fixed: worktree branch truncation (U+2028, U+0085).
- Fixed: `load_tracked` exit code.
- Rejected: `veto_reason` contract. `rg veto_reason skills scripts tests` shows one production
  caller (`trash_untracked.main`) and tests, all updated in 637a8e0. It is not a public API.
- Fixed: both planners and trashed units. No data was lost, but a restore misplaced files.
- Fixed: `--rule` tabs and line breaks.
- Fixed: stale `origin/HEAD` without `origin`.
- Open, step 25: Linux and Windows CI.
- Fixed: added the local pipe-branch test and the `probe_squash` argument test.
- Confirmed, step 22a: split `test_purge_devtmp.py` (980 lines).
- Open: gitleaks scan. Warrant 5834e0fb07c71b9d731eabd64560e5e9 waits for approval.

## Critical

- `collect_facts.py:251` `gather_remote_branches` uses the `origin/HEAD` target as the ancestry base instead of `origin/<default>`; it can suggest deleting branches merged only elsewhere.
- `references/hygiene-rules.md:67` report deletion commands are not fully qualified; a branch named `refs/tags/v1` targets the tag `v1`.
- `collect_facts.py:320` worktree parsing uses `splitlines()` and `strip()`; a branch with a Unicode line separator can be truncated to another branch.
- `trash_untracked.py` `load_tracked` ignores a failed `git ls-files`, so tracked files can be moved.

## High

- `trash_untracked.py` `veto_reason` changed its contract to a precomputed index.
- Both destination planners reuse directories that are themselves trashed units, which breaks restore order.
- `--rule` accepts tabs and line breaks into the manifest.
- `detect_default_branch` trusts a stale `origin/HEAD` without a configured `origin`.
- Verify: Linux and Windows CI on the head.

## Medium

- No test for a pipe-containing local branch or the `probe_squash` full-ref arguments.
- `test_purge_devtmp.py` is over 800 lines.
- Verify: a redacted gitleaks scan of this repository finds nothing.
