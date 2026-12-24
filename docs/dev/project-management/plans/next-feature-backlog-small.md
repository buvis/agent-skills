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
>>> 9. Run 00217
   /autopilot:run-autopilot 00217-glean-git-dir-escapes-home-v1.md
   STALLED 2026-12-23: the PRD is in `prds/hold/`. A HIGH finding parked the work on branch `fast-track/00217-glean-git-dir-escapes-home-v1-c1`.
   `test_load_ledgers_rejects_git_dir_symlink_loop` fails on Python 3.13: `Path.resolve()` no longer raises `RuntimeError` there.
   Fix the test, then move the PRD back to `prds/backlog/` and run the command above.
10. Run PRD 00229 check-review-treats-help-directory
   /autopilot:run-autopilot 00229-check-review-treats-help-directory-v1.md
   Fixes `check_review.py --help`: it still prints `not a directory: --help` and exits 2. Same cause as 00211.
   The PRD is saved on `master` (commit 8a38a19, 2026-12-14) but not yet in this branch.
   Before this step, once the loop in this worktree has ended: `git merge --no-edit origin/master` into this branch. Never merge while a loop runs.
11a. Return held PRDs: drop the hold-move commit DONE 2026-12-23.
   Dropped with `git rebase --onto <commit>^ <commit>`. 00183 is back in `wip/`, 00200-00209 and 00218-00228 in `backlog/`.
   The rebase stopped four times on a directory-rename conflict whenever a PRD left `wip/`. Each time the fix was to keep 00183 in `wip/` and delete the copy git placed in `done/`.
11b. Walk the agoge QA packets (waiting for the user)
   Why: the batch-end product-QA pass wrote packets and logged "walkthrough pending" (autopilot/wrapper.log, 2026-12-24).
   Do: read `docs/dev/project-management/audit-results/agoge-2026-12-23.md` and decide each finding.
   Order: findings may add work to this branch, so decide them before the rebase and push.
11. Rebase on master, merge and push
   Start only after 00217 and step 10 are done.
   Rebase `feature/backlog-small` on `master`.
   Resolve a `CHANGELOG.md` conflict by keeping both lines.
   Merge into `master` and push.
   Check: run `uv run pytest scripts/test_public_doc_paths.py` after the rebase. Master CI has failed this test since 2026-12-14 (run 49331427197): a home-prefix string in a 00183 task-11 oracle file. It passes on this branch now (25 passed, 2026-12-24); the fix on master belongs to the 00183 operator.
12. Process 00212 review follow-ups: run /follow-up on docs/dev/project-management/reviews/00212-rerun-sweep-scans-own-report-v1-review-1.md (open MEDIUMs: Windows slash in same-named test, weak Unverified assertion, _scan_repo resolve outside error handler, cap/astgrep tests, verify_control 53 lines, SKILL.md wording 'never') DONE 2026-12-18.