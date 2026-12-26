# brush

Unattended-safe project hygiene for one repo. Reversible actions run on
their own; anything irreversible waits for your written approval in a
report. You stay in control through one file and one command.

## Quick start

```
/brush dry      # first run on any repo: report only, changes nothing
/brush quick    # routine pass: git hygiene only (phases 1, 2, 6)
/brush          # full pass: adds evolution, backlog, AGENTS.md
/brush apply    # execute the BR items you marked [x] in the report
```

## Workflow

```
            /brush [quick|dry]
                  |
   preflight guards (non-repo, home work-tree,
   autopilot live, mid-rebase/merge, dirty WIP)
                  |
   1 catchup ── 2 git hygiene ── 3 assess ── 4 backlog ── 5 AGENTS.md
                  |                    (3-5 full mode only)
                  v
   6 report: docs/dev/project-management/audit-results/brush-report.md
                  |
        +---------+----------+
        |                    |
   AUTO actions          decisions
   (already done,        (waiting as "- [ ] BR-n ... cmd: ...")
   each with undo)            |
                              v
              YOU: edit report, mark [x] on approved lines
                              |
                              v
                    /brush apply  (same repo)
              re-verifies sha/path, runs each cmd,
              marks the line done - stale items skipped
```

Every run ends with a printed block telling you the report path, the
counts, and the exact resume command. If you are away and the optional
notifier is installed, it pings you when decisions are pending.

## Safety model

| class | examples | policy |
|---|---|---|
| AUTO | fetch --prune, merged-branch delete (SHA logged), junk to trash, gitignore fixes | runs unattended, undo listed in report |
| ASK | unmerged branches, stashes, scratch files, rebases, config | waits for your [x] |
| MANUAL | remote deletes, history rewrites, secrets | never executed by apply, listed for you |
| NEVER | git clean -f, any push, force-push, tags, docs, tracked project-management records, .env | brush will not do these |

Untracked never means disposable: default is KEEP. File removals are
trash-first moves into `docs/dev/tmp/.trash/<date>/` with a manifest line
(purge-devtmp's columns, batch dir and 30-day cleanup window). Tracked `docs/dev/project-management/` records are never
cleanup targets. If `docs/dev/tmp` is a symlink that leads out of the repo,
every trash move is refused with `refused-outward-store` unless
`DEVTMP_OUTWARD_STORES` names its target (see purge-devtmp). A store that
holds the repo or sits in its `.git` (`refused-repo-root-store`), a trash path
that leads out of the store (`refused-outward-trash`), and a trash path that is
any other link or the wrong type (`refused-unusable-trash`) are always refused.

## Recovery

- Trashed file: read its row in `docs/dev/tmp/.trash/manifest.tsv`. The third
  field is the original path relative to the repo root. The fourth is the
  trash path relative to `docs/dev/tmp`. From the repo root, create the
  original parent directory if needed, then move the file back. Check the
  legacy-row instructions in purge-devtmp for older records.
- Deleted branch: report row has the SHA - `git branch <name> <sha>`.
- Hygiene commit: `git revert <sha>` (sha in the report).

## Files

- `SKILL.md` - the orchestrator Claude follows
- `scripts/collect_facts.py` - read-only repo facts as JSON
- `scripts/trash_untracked.py` - trash-first mover with manifest
- `scripts/test_brush_scripts.py` - regression net (`python3 -m pytest ... -q`)
- `references/hygiene-rules.md` - full AUTO/ASK/MANUAL/NEVER matrix + guards
- `references/report-template.md` - report format and BR-item grammar

## Depends on

Skills: git-ferry:catchup, purge-devtmp, assess-evolution,
review-prd-backlog, manage-agents-md. Optional: gh, gitleaks 8.19 or later (full-mode history scan), notify.py,
git-ferry:resolve-git-conflicts, git-ferry:review-deps-prs. A missing
dependency skips its phase and lands in the report's Failures section.
