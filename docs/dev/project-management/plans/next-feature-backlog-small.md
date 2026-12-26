# Plan for lane A, `feature/backlog-small`

Run the PRDs one at a time, in this order. Start each in a fresh session with
`/autopilot:run-autopilot <file>`. Each build ends with a hand-off to a fresh
review session. 00210 and 00211 are in `prds/done/`; 00212 is in `prds/wip/` (built and reviewed, done session pending); 00213 to 00217 are in `prds/backlog/`; 00229 is on `master` only (checked 2026-12-16).

1. Run 00210 DONE 2026-12-13.
   /autopilot:run-autopilot 00210-trust-check-passes-empty-directory-v1.md
   Built, gated and reviewed on 2026-12-13 (commits fbfa7d7, 86cb331). State is `phase: done`.
   Only the done session is left: run the command above once to finalize it into `prds/done/`.
2. Finish 00210 follow-ups DONE 2026-12-13.
   Add a trailing-slash reject case to the `check_trust.py` tests, so the raw directory echo is pinned.
   Wrap the message in the `CHANGELOG.md` entry in a code span.
   Mention the new refusal in `SKILL.md` step 2 of `review-abap-solution-documentation`.
   Do it in a separate commit before 00211 rewrites `main`.
3. Run 00211 DONE 2026-12-14.
   /autopilot:run-autopilot 00211-abap-checkers-treat-help-directory-v1.md
   Built, gated and reviewed on 2026-12-14 (commits fbfbdc6, 00feeef, d15db2c). Gate: PASS 5407 FAIL 0. State is `phase: done`.
4. Run 00212 DONE 2026-12-16.
   /autopilot:run-autopilot 00212-rerun-sweep-scans-own-report-v1.md
   Built and reviewed on 2026-12-16 (fast-track lane; commits 0b2a3c1, 7cfc8a8). Gate: PASS 5414 FAIL 0. State is `phase: done`.
   Only the done session is left: it finalizes the PRD into `prds/done/`.
5. Run 00213 DONE 2026-12-23.
   /autopilot:run-autopilot 00213-sweep-out-limit-undocumented-v1.md
6. Run 00214 DONE 2026-12-23.
   /autopilot:run-autopilot 00214-rich-copy-unescaped-html-files-v1.md
7. Run 00215 DONE 2026-12-23.
   /autopilot:run-autopilot 00215-list-dep-prs-errors-splitting-v1.md
8. Run 00216 DONE 2026-12-23.
   /autopilot:run-autopilot 00216-failed-triage-report-looks-successful-v1.md
9. Launch autoclaude for 00217 and 00229 (waiting for the user) DONE 2026-12-26.
   Why: autoclaude takes the lowest PRD in `prds/wip/`, then `prds/backlog/`. Only 00217 and 00229 are in `backlog/` now. 00183 and the other PRDs wait in `prds/hold/` (commits b40a3704 and 9586df10).
   Proof: `autopilot select` in this worktree returns 00217 from `backlog/` (checked 2026-12-25 after commit 9586df10). Before that commit it returned 00183 from `wip/`.
   A fresh batch pins the aegis and warden versions at selection, so no version-drift halt is expected. Do not run `plugin update` during the batch.
   Do: in a terminal in this worktree, with no other loop running, type `autoclaude`. It runs both PRDs, with reviews in fresh sessions, and stops when the backlog is empty.
   Check: `prds/backlog/` is empty and both PRDs are in `prds/done/`. If one stalls, it sits in `prds/hold/` and the batch report names the reason.
   Wait check: test ! -e docs/dev/project-management/prds/backlog/00229-check-review-treats-help-directory-v1.md
10. Run 00217 DONE 2026-12-26.
   /autopilot:run-autopilot 00217-glean-git-dir-escapes-home-v1.md
   STALLED 2026-12-23: a HIGH finding parked the work on branch `fast-track/00217-glean-git-dir-escapes-home-v1-c1`.
   FIXED 2026-12-25: the 3 parked commits are cherry-picked here, and `glean.py` now refuses a symlink-loop `git_dir` on Python 3.13 (commit 3f2bed64). Glean tests pass on 3.12 and 3.13 (119 each).
   The PRD is back in `prds/backlog/`. The autoclaude run re-reviews it with the fix in place.
11. Run PRD 00229 check-review-treats-help-directory DONE 2026-12-26.
   /autopilot:run-autopilot 00229-check-review-treats-help-directory-v1.md
   Fixes `check_review.py --help`: it still prints `not a directory: --help` and exits 2. Same cause as 00211.
   The PRD is in `prds/backlog/`. `origin/master` was merged into this branch on 2026-12-25 (commit b33d98fa). Never merge while a loop runs.
12. Return held PRDs: drop the hold-move commit DONE 2026-12-23.
   Dropped with `git rebase --onto <commit>^ <commit>`. 00183 is back in `wip/`, 00200-00209 and 00218-00228 in `backlog/`.
   The rebase stopped four times on a directory-rename conflict whenever a PRD left `wip/`. Each time the fix was to keep 00183 in `wip/` and delete the copy git placed in `done/`.
13. Walk the agoge QA packets DONE 2026-12-26.
   Why: the batch-end product-QA pass wrote packets and logged "walkthrough pending" (autopilot/wrapper.log, 2026-12-24).
   Do: read `docs/dev/project-management/audit-results/agoge-2026-12-23.md` and decide each finding.
   Order: findings may add work to this branch, so decide them before the rebase and push.
   Result: both agoge reports and the deferred item are decided in `docs/dev/project-management/reviews/agoge-2026-12-23-and-26-triage.md`. No PRD came out of it.
13a. Return held PRDs again: drop the hold commit DONE 2026-12-26.
   Why: step 9 moved 26 PRDs and 00183 to `prds/hold/` so autoclaude sees only 00217 and 00229. Pushing those moves would hide them from `master`.
   Do: drop two commits, one at a time: `git log --oneline --grep "hold 00183 so autoclaude picks 00217"` and `git log --oneline --grep "hold out-of-lane PRDs, queue 00217"`. Drop each with `git rebase --onto <commit>^ <commit>`.
   Check: `prds/hold/` holds no 002xx PRD that was in `backlog/` before, and 00183 is in `prds/wip/` again. Expect a directory-rename conflict when `wip/` empties: keep 00183 in `wip/`.
   Order: autoclaude must have ended, and the rebase must come before the rebase on master in the next step.
   Done 2026-12-26: the 00183 hold commit is dropped, and 00183 is back in `prds/wip/`. Only the expected conflict came (twice).
   The drop of b40a3704 (26 PRDs) was aborted: it also moved 00217 from `hold/` to `backlog/`, and that gives a rename/rename conflict.
   Decided by session t2d3: keep b40a3704 and return the 25 PRDs with one commit, 28a66740. `prds/hold/` is empty.
   18 went to `backlog/`. 00204 to 00209 and 00228 went to `done/`, because `origin/master` has them there.
   Gate on 28a66740: 5964 passed, 0 failed, 13 skipped.
   Backups: `backup/backlog-small-before-13a` and `backup/backlog-small-13a-first-drop`. Delete both after the push of step 14.
14. Rebase on master, merge and push DONE 2026-12-26.
   Start only after steps 10 and 11 are done.
   Decided by session t2d3: merge `origin/master` into this branch, do not rebase the 101 commits.
   Before the merge, the commit that removed a home path was folded into the commit that added it. The later commits got new hashes: 28a66740 is now 2f7a912d.
   Merge 5bc865cf: conflicts in `CHANGELOG.md`, four metrics files and 00207 only. Each PRD has one place.
   Gate on 5bc865cf: 5994 passed, 0 failed, 20 skipped. No unpushed commit added a home path or a known secret format.
   Pushed to `master` on 2026-12-26 as a fast-forward. The main checkout was fast-forwarded too.
   CI run 52001980752: the Windows job passed, so the fix of its 18 failures is proved. Only `test (3.10)` failed.
   1a5d97e4 fixes that: Python 3.10 has no handler for a 308 redirect, so two Confluence tests saw another message. CI run 52004679079 on it passed in every job.
15. Process 00212 review follow-ups: run /follow-up on docs/dev/project-management/reviews/00212-rerun-sweep-scans-own-report-v1-review-1.md (open MEDIUMs: Windows slash in same-named test, weak Unverified assertion, _scan_repo resolve outside error handler, cap/astgrep tests, verify_control 53 lines, SKILL.md wording 'never') DONE 2026-12-18.