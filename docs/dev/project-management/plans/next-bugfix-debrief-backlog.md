# Plan for the debrief lane, `bugfix/debrief-backlog`

Scope: the debrief-meeting PRDs 00218, 00219 and 00220, their follow-ups in `skills/debrief-meeting/`, and the closeout to `master`. Findings about other skills leave this lane as a PRD or are dropped.

State measured on 2026-12-27 at `3d1ef539`: tree clean, branch never pushed, 23 commits behind `master` (`96fd9334`).

1. Run 00218, 00219 and 00220 DONE 2026-12-27.
   Built and reviewed in the fast-track lane, one cycle each, converged. All three are in `prds/done/`.
   00218: 2096859f, 0b121155. 00219: a78197b8, cc483f2a. 00220: f62bf604, 2649da80.
   Batch report: `docs/dev/project-management/autopilot/reports/202612271040-report.md`.
   Tests at `8da27c60` (agoge recon): 6304 passed, 19 skipped, 0 failed.
2. Decide the 49 agoge findings and the 2 deferred items DONE 2026-12-27.
   Report: `docs/dev/project-management/audit-results/agoge-2026-12-27.md` (4 HIGH, 18 MEDIUM, 27 LOW).
   Git ignores the report, and only this worktree has it. Record each disposition in `docs/dev/project-management/reviews/agoge-2026-12-27-triage.md`.
   HIGH 1 is in scope: a new debrief shows old ticks when an earlier meeting had the same title (`Actions.svelte`).
   HIGH 2, 3 and 4 are in publish-confluence-docs: outside this lane.
   Deferred 00220-c1-1: `parse.py:487` writes `transcript.json` without `encoding="utf-8"`. Fix it with a test.
   Deferred 00219-c1-1: `J. Smith` and `S. Jones` merge into one speaker. Decide it with findings 30, 31 and 32.
   The restore commands in the report are rejected: the commits are on `origin/master` (checked 2026-12-27).
   Result: `docs/dev/project-management/reviews/agoge-2026-12-27-triage.md`. Fixes in ae05e17b, PRDs 00237 to 00242 in 52609688.
>>> 3. Return the held PRDs: revert 5f0a31e8
   Why: that commit moved ten PRDs to `prds/hold/` for this lane only. A merge without the revert hides them from `master`.
   Do it before the merge: 00183 and 00201 are in `prds/done/` on `master`, and the hold moves conflict with that.
   Check: `prds/hold/` is empty.
4. Merge `master` into this branch
   Expect conflicts in `CHANGELOG.md` (keep both sides), the metrics and ledger `.jsonl` files, and `meta/project-capsule.md`.
   Check: each PRD is in one folder only. 00183 and 00201 are in `prds/done/` only.
   `master` released 0.3.0: each debrief-meeting line of this branch must stand under `[Unreleased]`, not under `[0.3.0]`.
   `app/package-lock.json` changed on `master`: run `npm ci`, `npm run build` and `npm test` in `skills/debrief-meeting/app`, then copy `dist/index.html` to `assets/template.html`.
   PRDs 00237 to 00242 exist on this branch only: scan the numbers on all branches again, and renumber on a collision (also in the triage file).
5. Run the gate on the merge commit
   `uv run python scripts/gate.py`
   Run it on a quiet machine: the use-qwen runtime-budget tests failed at load 52 to 80 on 2026-12-27.
6. Push to `master` and check CI
   Then tick the line "Run the debrief-meeting PRDs 00218, 00219, 00220" in `next-master.md`.
7. Clean up the lane
   Copy the agoge report and its `.json` to `audit-results/` of the main checkout first.
   Delete `fast-track/00218-debrief-docx-member-size-uncapped-v1-c1`: an earlier build of 00218, replaced by 2096859f and 0b121155.
   Delete this plan, then the branch. Remove the worktree last.
