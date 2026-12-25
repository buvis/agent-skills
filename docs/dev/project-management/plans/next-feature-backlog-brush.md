# Plan: feature/backlog-brush

One session runs this plan. Close other sessions in this worktree (decided 2026-12-24).
Harden brush and purge-devtmp, then open a pull request. PRDs 00223-00226, 00200, 00231 are done.
Do not run a bare /autopilot:run-autopilot here: it picks PRD 00183 from another batch.
The details of finished steps are in git: this file at commit 7dde32d.

## Open

>>> 22d. Verify and fix the Codex findings in intake/brush-637a8e0-bob-findings.md
   4 critical, 4 high and 3 medium from one reviewer, plus a CI check that step 25 covers.
   Only the load_tracked item is confirmed. It is still unfixed (checked 2026-12-25).
   Fix confirmed ones with regression tests. Record rejected ones with evidence.
22e. Fix the 00231 review residuals in intake/devtmp-containment-review-residuals.md
   Small fixes first. Decide the four gaps the PRD does not cover: fix here or new PRD.
22a. Do the Brush test work in intake/brush-review-follow-ups.md
   Only "Brush tests and CI" is left. 00231 covers the containment section.
   Split test_purge_devtmp.py too if step 22d confirms that finding.
   It comes after 22d and 22e, because they add tests to the files that get split.
26. Merge origin/master, run the full gate, then push the branch
   Why: origin/master conflicts (checked 2026-12-25, 1cb9d4b).
   Do: keep both sides in CHANGELOG.md, the metrics and attempts logs and project-capsule.md.
   Check: uv run python scripts/gate.py passes, then push.
22. Open a draft pull request to run CI
   Mark it ready only after step 25 passes.
25. Check the Linux and Windows CI jobs on the draft pull request
   Check on the pull request head.
   Linux: the 00223 case-sensitive e2e test branch runs (it never ran on this macOS volume).
   Windows: test_allowed_outward_roots_expands_a_leading_tilde passes, not skips.
   Windows: the two dangling_outward_link tests pass, not skip.
   Windows: the Git-object test runs, and only the POSIX-only scanner tests skip.
   Both: the PRD 00231 tests ran.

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
