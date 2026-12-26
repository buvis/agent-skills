# Plan: feature/backlog-brush

One session runs this plan. Close other sessions in this worktree (decided 2026-12-24).
Harden brush and purge-devtmp, then open a pull request. PRDs 00223-00226, 00200, 00231 are done.
Do not run a bare /autopilot:run-autopilot here: it picks PRD 00183 from another batch.
The details of finished steps are in git: this file at commit 7dde32d.

## Open

26. Push the branch after the gitleaks scan DONE 2026-12-26.
   Done 2026-12-26: origin/master 23495072 is merged, and the gate gave PASS 6264 FAIL 0 SKIP 19.
   Done: no commit in origin/master..HEAD adds or removes the home prefix (git log -G).
   Scan 2026-12-27 (gitleaks 8.30.1, whole history, all refs): 52 hits, none in the commits to push.
   Triage by session t2d3: 47 apiCallId values in custody/00135-raw-reviewer-evidence (never push it),
   4 expired bim serve tokens in 52b342a1 (already public), 1 line of prose in 5576a092.
   Scan again before a push: gitleaks git --redact --log-opts 'HEAD --not --remotes=origin' .
   The merge acff48ed only removes conflict markers (git log --remerge-diff).
   If origin/master moved, merge it and run uv run python scripts/gate.py again.
   Push without force. Then delete the local branch support/backlog-brush-pre-merge.
22. Open a draft pull request to run CI DONE 2026-12-26.
   Mark it ready only after step 25 passes.
25. Check the Linux and Windows CI jobs on the draft pull request DONE 2026-12-26.
   Check on the pull request head (PR 63).
   Run 52017447046 at 3d5a959b: all jobs pass but windows (6 failed: 1 brush bug, 2 test faults, fixed).
   Run 52021253320 at 8c587658: all 9 jobs pass. Linux 6239 passed, Windows 6187 passed, 96 skipped.
   Each check below holds. One more Windows skip in that module: a branch name with a pipe.
   Linux: the 00223 case-sensitive e2e test branch runs (it never ran on this macOS volume).
   Windows: test_allowed_outward_roots_expands_a_leading_tilde passes, not skips.
   Windows: the two dangling_outward_link tests pass, not skip.
   Windows: the Git-object test runs, and only the POSIX-only scanner tests skip.
   Both: the PRD 00231 tests ran.
>>> 27. Mark pull request 63 ready and merge it
   The last plan commit is local only: a push starts CI again (about 30 minutes). Push it before the merge.

## Done

1. Run 00223 (brush trash: path case differs) DONE 2026-12-13.
2. Run 00224 (brush trash: symlink trashes target) DONE 2026-12-13.
3. Export DEVTMP_OUTWARD_STORES before 00225 (skipped, not needed) DONE 2026-12-13.
4. Run 00225 (outward devtmp link leaves repo) DONE 2026-12-13.
16. Finalize 00225 DONE 2026-12-13.
19. Fix the --all reporting gap in purge_devtmp.find_stores DONE 2026-12-13.
20. Forbid agents to set DEVTMP_OUTWARD_STORES in the brush skill DONE 2026-12-13.
5. Run 00226 (trash manifest mixes path bases) DONE 2026-12-14.
21. Finalize 00226 DONE 2026-12-14.
11. Run 00200 (brush: remote, tag and history-secret facts) DONE 2026-12-16.
23. Finalize 00200 DONE 2026-12-18.
6. Consolidate the 00224 review findings DONE 2026-12-20.
7. Triage the review findings from all five PRDs DONE 2026-12-20.
8. Find why the codex sandbox fails to start DONE 2026-12-20.
9a. Verify the Bob runner or inline the review inputs DONE 2026-12-20.
9. Triage the 00226 review residuals DONE 2026-12-20.
10. Add the LOW 00223 items to the triage DONE 2026-12-20.
12. Triage the 00224 review residuals DONE 2026-12-20.
13. Decide where the purge-devtmp dedup fix goes DONE 2026-12-20.
17. Triage the 00200 review residuals DONE 2026-12-20.
14. Check the flaky use-qwen warmup test DONE 2026-12-22.
15. Save the containment PRD draft (became PRD 00231) DONE 2026-12-22.
18. Resolve conflicts with origin/master DONE 2026-12-22.
22b. Give Bob the verified brush-637a8e0 packet DONE 2026-12-22.
22c. Run 00231 (devtmp store containment) DONE 2026-12-22.
22f. Finalize 00231 DONE 2026-12-24.
22d. Verify and fix the Codex findings on brush-637a8e0 DONE 2026-12-25.
22e. Fix the 00231 review residuals in intake/devtmp-containment-review-residuals.md DONE 2026-12-26.
22a. Do the Brush test work in intake/brush-review-follow-ups.md DONE 2026-12-26.
