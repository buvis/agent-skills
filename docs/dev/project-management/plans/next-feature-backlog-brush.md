# Plan: feature/backlog-brush

Implement the four brush trash PRDs in order. Each builds on the one before.

1. Run 00223 (brush trash: path case differs) DONE 2026-12-13
   Command: /autopilot:run-autopilot 00223-brush-trash-path-case-differs-v1.md
   Status: finalized 2026-12-13 (commits 6188a42, 8c6030e); PRD in prds/done/.
   Follow-ups from review: three MEDIUM items recorded in autopilot/deferred/202612131200-deferred.json (mixed-case tracked-name tests, casefold aliases, .git gitlink veto).
>>> 2. Run 00224 (brush trash: symlink trashes target)
   Command: /autopilot:run-autopilot 00224-brush-trash-symlink-trashes-target-v1.md
   Give the filename. Without it, autopilot picks 00183 from wip/ (an older batch).
3. Export DEVTMP_OUTWARD_STORES before 00225 runs
   Run this in the launching shell, before step 4. Without it, linked stores stop being purged.
   Value: absolute store directories (or a parent of them), separated by `:`.
   Example: export DEVTMP_OUTWARD_STORES="$HOME/scratch-stores"
   Name the target of every linked docs/dev/tmp you want purged. Avoid broad entries such as $HOME.
4. Run 00225 (outward devtmp link leaves repo)
   Command: /autopilot:run-autopilot 00225-outward-devtmp-link-leaves-repo-v1.md
   Needs step 3 done in the same shell.
5. Run 00226 (trash manifest mixes path bases)
   Command: /autopilot:run-autopilot 00226-trash-manifest-mixes-path-bases-v1.md
6. Open the pull request
   Not before step 11 (00200) is done.
7. Triage the three 00223 review follow-ups (new PRD or intake)
   Source: docs/dev/project-management/autopilot/deferred/202612131200-deferred.json (all MEDIUM).
   Items: mixed-case tracked-name test cases; `.lower()` misses casefold aliases; `.git` gitlink file passes every veto.
   Tool: /autopilot:run-autopilot review-batch, or /create-prd.
8. Find why codex (Bob) sandbox fails to start
   In the 00223 review, codex failed twice with "sandbox failed to start", so the Bob lens did not run.
   Fix it before more reviews, if possible. A fix outside this repo goes in the repo that owns it.
9. Check the 00223 case-sensitive e2e test branch on Linux CI (never ran on this macOS volume)
10. Add LOW 00223 items to the step 7 triage: dot argument crashes shutil, unused pairs element, redundant os.utime, quadratic tracked-side check
11. Run 00200 (brush: integrity, remote branch, tag and history-secret facts) after step 5 and before step 6
   Command: /autopilot:run-autopilot 00200-brush-remote-and-integrity-facts-v1.md
   Added to this lane on 2026-12-13 by the user. The PRD is in prds/backlog/ of this worktree. It was in no lane before.
