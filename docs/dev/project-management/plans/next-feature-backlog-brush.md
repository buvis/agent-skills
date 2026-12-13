# Plan: feature/backlog-brush

Implement the four brush trash PRDs in order. Each builds on the one before.

1. Run 00223 (brush trash: path case differs) DONE 2026-12-13
   Command: /autopilot:run-autopilot 00223-brush-trash-path-case-differs-v1.md
   Status: finalized 2026-12-13 (commits 6188a42, 8c6030e); PRD in prds/done/.
   Follow-ups from review: three MEDIUM items recorded in autopilot/deferred/202612131200-deferred.json (mixed-case tracked-name tests, casefold aliases, .git gitlink veto).
>>> 2. Run 00224 (brush trash: symlink trashes target)
   Command: /autopilot:run-autopilot 00224-brush-trash-symlink-trashes-target-v1.md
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
