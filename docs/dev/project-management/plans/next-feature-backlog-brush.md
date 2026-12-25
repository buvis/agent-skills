# Plan: feature/backlog-brush

One session runs this plan. Close other sessions in this worktree (decided 2026-12-24).
Implement the four brush trash PRDs in order. Each builds on the one before.

1. Run 00223 (brush trash: path case differs) DONE 2026-12-13
   Command: /autopilot:run-autopilot 00223-brush-trash-path-case-differs-v1.md
   Status: finalized 2026-12-13 (commits 6188a42, 8c6030e); PRD in prds/done/.
   Follow-ups from review: three MEDIUM items recorded in autopilot/deferred/202612131200-deferred.json (mixed-case tracked-name tests, casefold aliases, .git gitlink veto).
2. Run 00224 (brush trash: symlink trashes target) DONE 2026-12-13.
   Command: /autopilot:run-autopilot 00224-brush-trash-symlink-trashes-target-v1.md
   Give the filename. Without it, autopilot picks 00183 from wip/ (an older batch).
   Status: finalized 2026-12-13 (commits 4092750, 407f25b, 79debf6); PRD in prds/done/.
   Review: Alice, Blake, Eve, Carl reported; Bob (codex) failed twice, sandbox did not start. Five LOW residuals are in the batch deferred file (see steps 12 and 6).
3. Export DEVTMP_OUTWARD_STORES before 00225 runs DONE 2026-12-13
   Skipped 2026-12-13: none of the 25 clones under ~/git/src/github.com has a docs/dev/tmp symlink, so no export is needed. Set it only if you link a store outside a repo later.
   Run this in the launching shell, before step 4. Without it, linked stores stop being purged.
   Value: absolute store directories (or a parent of them), separated by `:`.
   Example: export DEVTMP_OUTWARD_STORES="$HOME/scratch-stores"
   Name the target of every linked docs/dev/tmp you want purged. Avoid broad entries such as $HOME.
4. Run 00225 (outward devtmp link leaves repo) DONE 2026-12-13.
   Command: /autopilot:run-autopilot 00225-outward-devtmp-link-leaves-repo-v1.md
   Step 3 was skipped: no export needed.
   Status: built and reviewed 2026-12-13 (commits 4db0279, fa3d543, 473bdbc); finalized in step 16, PRD in prds/done/. Review: all five lenses reported; Bob (codex) needed an inlined retry. One rework round fixed 1 HIGH and 5 MEDIUM; residuals in step 15.
5. Run 00226 (trash manifest mixes path bases) DONE 2026-12-14.
   Command: /autopilot:run-autopilot 00226-trash-manifest-mixes-path-bases-v1.md
6. Consolidate the 00224 review findings DONE 2026-12-20.
   autopilot/deferred/"202612131200"-deferred.json (quotes are in the file name) holds the five 00224 LOW items. Move them into 202612131200-deferred.json, then delete the stray file and its .lock.
7. Triage the review findings from all five PRDs DONE 2026-12-20.
   Start with the 00223 findings below. Include steps 9, 10, 12, 13, 15 and 17.
   Check for unintended file moves or deletes, incorrect restore paths and incorrect branch deletion suggestions. Fix confirmed risks in this branch and add regression tests. Record separate work in a PRD or intake.
   Source for the 00223 MEDIUM findings: docs/dev/project-management/autopilot/deferred/202612131200-deferred.json.
   Items: mixed-case tracked-name test cases; `.lower()` misses casefold aliases; `.git` gitlink file passes every veto.
   Tool: /autopilot:run-autopilot review-batch, or /create-prd.
8. Find why codex (Bob) sandbox fails to start DONE 2026-12-20.
   In the 00223 review, codex failed twice with "sandbox failed to start", so the Bob lens did not run. It failed the same way twice in the 00224 review (2026-12-13).
   Fix it before more reviews, if possible. A fix outside this repo goes in the repo that owns it.
9a. Verify the installed Bob runner or inline the complete review inputs before the next review DONE 2026-12-20.
9. Triage the 00226 review residuals (new PRD or intake, all LOW): brush docstring skills/brush/scripts/trash_untracked.py:13-14 lacks an old-row caveat (Eve); skills/brush/README.md:66 restore text is vague (Blake); test_brush_scripts.py is over 800 lines. Fold into the step 7 triage. Source: reviews/00226-trash-manifest-mixes-path-bases-v1-review-1.md. DONE 2026-12-20.
10. Add LOW 00223 items to the step 7 triage: dot argument crashes shutil, unused pairs element, redundant os.utime, quadratic tracked-side check DONE 2026-12-20.
11. Run 00200 (brush: integrity, remote branch, tag and history-secret facts) after step 5 and before step 22 DONE 2026-12-16.
   Command: /autopilot:run-autopilot 00200-brush-remote-and-integrity-facts-v1.md
   Added to this lane on 2026-12-13 by the user. Finalized in step 23, PRD in prds/done/.
12. Triage the five 00224 review residuals (new PRD or intake) DONE 2026-12-20.
   Source: autopilot/deferred/202612131200-deferred.json and reviews/00224-brush-trash-symlink-trashes-target-v1-review-1.md (all LOW).
   Items: parent and leaf .dup<ts> collision gives a wrong manifest row (use while); trash_dest raises ValueError for rel '.'; no test for the not-is_dir parent branch; CHANGELOG omits the .git/docs exact-name refusal and the nested-trash fix; stale trash_dest docstring.
   Fold into the step 7 triage.
13. Decide where the purge-devtmp dedup fix goes DONE 2026-12-20.
   purge_devtmp._dedup_dest (skills/purge-devtmp/scripts/purge_devtmp.py) uses .exists(): a dangling link at the trash leaf gets no .dup suffix, and a link parent is accepted. Same defect 00224 fixed in brush.
   Assess with step 15. PRDs 00225 and 00226 are closed.
14. Check the flaky use-qwen warmup test DONE 2026-12-22.
   test_a_later_warmup_segment_gets_what_the_earlier_ones_left_of_the_bound (skills/use-qwen/scripts/test_run_eval_vet.py) failed once in the full gate under load (5410 passed, 1 failed), then passed alone (17 passed). Related: PRD 00086 (budgets survive load).
15. Save PRD draft docs/dev/tmp/discovery-devtmp-store-containment-beyond-the-top-link.md (waiting for the autopilot state to clear: step 16 is done, but docs/dev/project-management/autopilot/state.json is still in this worktree, and the save step of elicit-requirements refuses to run while it exists; the draft is a ready discovery doc, only the save and /create-prd remain). Then run /elicit-requirements save step and /create-prd on it; PRD title: devtmp store containment beyond the top link (Scope: worktree feature/backlog-brush). Source: reviews/00225-outward-devtmp-link-leaves-repo-v1-review-1.md (Eve). Items: links below an ordinary store (.trash, batch dir, manifest.tsv) still leave the repo, so the CHANGELOG and SKILL.md claim "cannot aim the delete outside" is too strong; an inward link to the repo root is trusted (purge lists .git files as stale-temp); the allowlist does not bind a store to a repo. DONE 2026-12-22.
16. Finalize 00225: run /autopilot:run-autopilot in a fresh session (state is phase done). It moves 00225 from wip/ to done/ and writes the report. Do this before step 5. Build and review finished 2026-12-13: review file reviews/00225-outward-devtmp-link-leaves-repo-v1-review-1.md, head 473bdbc. DONE 2026-12-13.
17. Triage the 00200 review residuals (new PRD or intake). Source: reviews/00200-brush-remote-and-integrity-facts-v1-review-1.md. Items: gather_remote_branches still names refs with refname:short, so a tag origin/<default> shows the default branch as merged (use refname:lstrip=3, skip HEAD and default); guard wording for integrity absent under --fast and null on timeout; no fsck-timeout test; origin/<default> base and --exit-code 0 unpinned; 200 cap applied after merge-base work; pipe in ref names nulls the fact (NUL separator); gitleaks missing from the SKILL.md and README dependency list; check the gitleaks zero-finding report is [] with a real 8.19+ binary; the Windows fixes were never run, so run the windows CI job (step 25). Fold into the step 7 triage. DONE 2026-12-20.
   Include the stale tracking refs reproduced at closeout. With no origin configured, Brush still lists branches under refs/remotes/origin. See autopilot/deferred/202612132010-deferred.json for all eight follow-ups.
18. Resolve conflicts with origin/master and rerun checks before step 22 DONE 2026-12-22.
   On 2026-12-20, a merge preview against origin/master (8a38a19) found conflicts in CHANGELOG.md and both copies of dispatch-metrics.jsonl. Preserve both histories. Check the current target again before merging.
19. Fix --all reporting gap in purge_devtmp.find_stores (LOW, from the 00225 review): a refused outward link is reported only when its label sorts before its owner's store. In add(), return when real is not a directory, test is_refused_outward_store(real, repo_root) before the seen check so a refused link is always recorded and never touches seen. Parametrize test_all_refused_link_does_not_hide_the_store_it_points_at over both name orders. Check: uv run pytest skills/purge-devtmp/scripts. (waiting for the step 16 done-gate session to finish; it holds the tree) DONE 2026-12-13.
20. Add the rule to skills/brush/SKILL.md that an agent must not set DEVTMP_OUTWARD_STORES: on refused-outward-store it reports the refusal and stops (same sentence as skills/purge-devtmp/SKILL.md). Check: rg -q DEVTMP_OUTWARD_STORES skills/brush/SKILL.md, then validate_skill.py on skills/brush. (waiting for the step 16 done-gate session to finish) DONE 2026-12-13.
21. Finalize 00226: run /autopilot:run-autopilot in a fresh session (state is phase done). It moves 00226 from wip/ to done/ and writes the report. Build and review finished 2026-12-14: review file reviews/00226-trash-manifest-mixes-path-bases-v1-review-1.md, head 4b970c3. Do this before step 11 (00200) and step 22. DONE 2026-12-14.
22b. Give Bob the verified brush-637a8e0 packet on the next review's first dispatch DONE 2026-12-22.
22c. Run 00231 (devtmp store containment) before the draft PR DONE 2026-12-22.
23. Finalize 00200: run /autopilot:run-autopilot in a fresh session (state is phase done). It moves 00200 from wip/ to done/ and writes the report. Build and review finished 2026-12-16: review file reviews/00200-brush-remote-and-integrity-facts-v1-review-1.md, head 307c4de (commits 5c4b44d, 1f8a8fd, 307c4de). Do this before step 22. DONE 2026-12-18.
22f. Finalize 00231 in this session: /autopilot:run-autopilot DONE 2026-12-24.
   State is phase done. It moves 00231 from wip/ to done/ and writes the report.
>>> 22d. Verify and fix the Codex findings in intake/brush-637a8e0-bob-findings.md
   4 critical, 4 high and 3 medium from one reviewer, plus a CI check that steps 24 and 25 cover.
   Only the load_tracked item is confirmed. It is still unfixed (checked 2026-12-25).
   Fix confirmed ones with regression tests. Record rejected ones with evidence.
   Start: a new session. A bare /autopilot:run-autopilot picks PRD 00183 from another batch.
22e. Fix the 00231 review residuals in intake/devtmp-containment-review-residuals.md
   Small fixes first. Decide the four gaps the PRD does not cover: fix here or new PRD.
22a. Do the Brush test work in intake/brush-review-follow-ups.md
   Only "Brush tests and CI" is left. 00231 covers the containment section.
   It comes after 22d and 22e, because they add tests to the file that gets split.
26. Merge origin/master, run the full gate, then push the branch
   Why: origin/master conflicts again (checked 2026-12-24, d76004d).
   Do: keep both sides in CHANGELOG.md, the metrics and attempts logs and project-capsule.md.
   Check: uv run python scripts/gate.py passes, then push.
22. Open a draft pull request to run CI
   Check the Linux and Windows results in steps 24 and 25 before marking it ready.
24. Check the 00223 case-sensitive e2e test branch on Linux CI
   Why: the branch never ran on this macOS volume.
25. Check the Windows job on the draft pull request
   Confirm test_allowed_outward_roots_expands_a_leading_tilde and the two dangling_outward_link tests pass, not skip. Check them on the pull request head.
   Also check that the PRD 00231 tests ran on Linux and Windows.
