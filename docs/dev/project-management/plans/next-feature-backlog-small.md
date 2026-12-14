# Plan for lane A, `feature/backlog-small`

Run the PRDs one at a time, in this order. Start each in a fresh session with
`/autopilot:run-autopilot <file>`. Each build ends with a hand-off to a fresh
review session. 00210 and 00211 are in `prds/done/`; the other six are in `prds/backlog/` (checked 2026-12-14).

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
>>> 4. Run 00212
   /autopilot:run-autopilot 00212-rerun-sweep-scans-own-report-v1.md
5. Run 00213
   /autopilot:run-autopilot 00213-sweep-out-limit-undocumented-v1.md
6. Run 00214
   /autopilot:run-autopilot 00214-rich-copy-unescaped-html-files-v1.md
7. Run 00215
   /autopilot:run-autopilot 00215-list-dep-prs-errors-splitting-v1.md
8. Run 00216
   /autopilot:run-autopilot 00216-failed-triage-report-looks-successful-v1.md
9. Run 00217
   /autopilot:run-autopilot 00217-glean-git-dir-escapes-home-v1.md
10. Save PRD draft docs/dev/tmp/00229-check-review-treats-help-directory-v1.md (waiting for the autopilot loop to end: `state.json` exists, so `/create-prd` refuses to save)
   Fix `check_review.py --help`: it still prints `not a directory: --help` and exits 2. Same cause as 00211, which left it out of scope.
   The draft is grounded and numbered 00229 (highest number on every ref: 00228). Save it with `/create-prd` on `master`, then merge `master` into this branch.
   After the save, change this step to `Run PRD 00229`: `/autopilot:run-autopilot 00229-check-review-treats-help-directory-v1.md`.
11. Rebase on master, merge and push
   Start only after 00217 and step 10 are done.
   Rebase `feature/backlog-small` on `master`.
   Resolve a `CHANGELOG.md` conflict by keeping both lines.
   Merge into `master` and push.