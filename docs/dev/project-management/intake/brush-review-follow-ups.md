# Brush review follow-ups

Branch intake, recorded 2026-12-20. The numbered intake and PRD save
are pending because this worktree contains Autopilot's `state.json`.

## Devtmp store containment beyond the top link

Source: [00225 review](../reviews/00225-outward-devtmp-link-leaves-repo-v1-review-1.md).

Reproduced on this branch with disposable fixtures. Both tools wrote through
a linked `.trash`, purge removed an expired batch at its target, and a
repo-root alias listed `.git/HEAD` as stale temp in preview.

- Check both tools before listing, moving, appending, pruning or expiring
  paths. Refuse an outward `.trash`, a redirected dated batch, or a redirected
  manifest. Keep the purge manifest rewrite's temporary write inside the
  store too. Permit missing trash components whose paths stay inside the store.
- Refuse a store that resolves to the owning repo root or includes its Git
  metadata, even if the store is allowlisted. Report `refused-outward-trash`
  or `refused-repo-root-store` in preview and apply, with no file changes.
- Add fixture tests for both tools. Assert that outside files and Git metadata
  keep their names and bytes. Cover first use and a valid inward scratch link.
- Narrow the skill and changelog claims to the checks the tools make. Explain
  that allowing a parent directory lets other clones select stores within it.
  Repo-to-store binding and concurrent link replacement need separate design.

Done 2026-12-22: PRD 00231 built this section. Do not save the older drafts
in `docs/dev/tmp/`. What its review left is in
[the residuals](devtmp-containment-review-residuals.md).

## Brush tests and CI

- Split `skills/brush/scripts/test_brush_scripts.py` by responsibility
  while preserving its existing scenarios. The size finding recurs in
  00224, 00225 and 00226.
- Add focused coverage for the remaining 00200 paths: peeled annotated
  tags and remote tag lookup errors, scanner output cap and failed report
  cleanup. Source: [00200 deferred findings](../autopilot/deferred/202612132010-deferred.json).
- Verify the Windows tilde-expansion and dangling-store tests execute on
  the draft PR. Also verify the Windows Git-object test and the expected
  POSIX-only scanner skips. Check the case-sensitive Brush test on Linux.
  The existing worktree plan tracks these checks in steps 22, 24 and 25.

Done 2026-12-26: the first two items. The Brush suite is five modules, the
purge-devtmp suite three, and every 00200 path in the list has a test that a
broken copy of `collect_facts.py` fails. Only the CI checks are open (plan
step 25).

## Dispositions

| PRD | Result |
|---|---|
| 00223 | Mixed-case tracked-name coverage and Unicode casefold vetoes added. The exact `.git` veto already covered gitfiles after 00224, now pinned with a linked-worktree test. Root input refusal and tracked path indexing applied. Removed the unused tuple element and redundant timestamp update. |
| 00224 | Fixed repeated leaf and parent collisions. Tests verify the manifest path and preserve occupied destinations. Updated the destination docstring and changelog. Root-input handling shares the 00223 fix. |
| 00225 | This branch already includes the discovery-order fix and the rule that agents do not set the allowlist. Deeper containment, repo-root aliases and allowlist scope remain in the intake above. |
| 00226 | Clarified current and legacy restore paths. The old purge prefix heuristic is ambiguous for an old store-relative name beginning with `docs/dev/tmp/`. Verify the original location before moving an ambiguous row. The test file split remains in intake. |
| 00200 | Fixed default-branch spelling, protection of the origin HEAD target, stale refs without origin, NUL field parsing and the order of the ancestry cap. Fixed the same ref ambiguity in local-branch and worktree facts. Tested the remote base and fsck timeout. Clarified integrity guards and scanner guidance. Verified an empty report with gitleaks 8.24.3. Remaining coverage and CI are listed above. |
