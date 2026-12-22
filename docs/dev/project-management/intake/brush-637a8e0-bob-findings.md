# Brush follow-up fixes: Codex review of ce4167b..637a8e0

Scope: worktree feature/backlog-brush

Source: plan step 22b, run 2026-12-22. One reviewer only. The severities are the reviewer's.
Not adjudicated, except the `load_tracked` item: confirmed by reading the code (it never checks the
`git ls-files` exit code). Decide on these before the draft PR.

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
