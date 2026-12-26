---
name: brush
description: Use when running a project hygiene pass on a repo - git cleanup, leftover triage, evolution check, backlog review, AGENTS.md refresh. Triggers on "brush", "project hygiene", "git hygiene", "tidy repo", "clean up this repo".
compatibility: "Portable; the git hygiene core needs only python3, git and the skills it orchestrates. Two enrichments are Claude Code only and skip themselves elsewhere: the away-from-keyboard notify ping, and the memory-promotion half of phase 5."
argument-hint: "[quick|dry|apply]"
---

# Brush

Unattended-safe project hygiene. Reversible actions run on their own;
irreversible ones queue in a report for human approval. One run ends with one
report and one exact resume instruction. Full runs are token-heavy; use
`quick` for routine passes.

Prime rule: untracked does not mean disposable. Default for any untracked
path is KEEP. Tracked work-management records under
`docs/dev/project-management/` are never cleanup targets; temporary assets
under `docs/dev/tmp/` are owned by `purge-devtmp`.

## Dependencies

Brush only orchestrates; these skills do the work. A missing or failing one:
record under Failures, skip its phase, continue. Never substitute hand-rolled
cleanup for a missing skill (especially purge-devtmp).

- `catchup` (phase 1) - repo context; `git-ferry:catchup` on Claude Code,
  where the plugin owns the name and the standalone copy is not linked
- `purge-devtmp` (phase 2) - sole owner of docs/dev/tmp cleanup
- `assess-evolution` (phase 3), `review-prd-backlog` (phase 4),
  `manage-agents-md` (phase 5)
- Optional plugins: `git-ferry:resolve-git-conflicts` (preflight pointer),
  `git-ferry:review-deps-prs` (report pointer when dep PRs pile up)
- Optional: `gh` (PR-merge proof; absent = gone-branch deletes demote to
  ASK unless the squash probe proves the merge), a notifier script at
  `~/.claude/hooks/notify.py` (Claude Code installs only; absent = no ping).
- Optional: `gitleaks` 8.19 or later for the full-mode history scan.

## Modes ($ARGUMENTS)

- (none) full: all phases
- `quick`: phases 1, 2, 6 only; pass `--fast` to collect_facts
- `dry`: like quick but execute nothing; report what would happen
  (recommended for a repo's first brush)
- `apply`: execute approved items from an existing report (see Apply)

## Preflight

1. Run `python3 ~/.agents/skills/brush/scripts/collect_facts.py --repo <cwd>`.
2. STOP and say why if: JSON has `refusals` (not a work-tree, or a dotfiles
   bare repo whose work-tree is `$HOME`),
   `autopilot_live` is true (never brush mid-batch), or `in_progress_op` is
   set (mid rebase/merge/bisect: point at `git-ferry:resolve-git-conflicts`).
3. Dirty tracked files are user WIP: never touch, never stash; list in report.
4. Read `~/.agents/skills/brush/references/hygiene-rules.md` before phase 2.
5. Repo-local extension: a `brush-local` project skill or an AGENTS.md
   `Hygiene` section adds rules; it never overrides the safety matrix.

## Phases

1. **Context**: run the `catchup` skill (`git-ferry:catchup` on Claude Code).
2. **Git hygiene**: follow the Phase-2 order in hygiene-rules.md (fetch,
   re-collect facts, then act): execute every AUTO row; queue ASK rows as
   BR-items and MANUAL rows as section 3 items. Trash moves only via
   `python3 ~/.agents/skills/brush/scripts/trash_untracked.py --repo <root> --apply <paths>`
   (it re-vetoes protected paths itself). A `refused-outward-store` refusal
   (`docs/dev/tmp` links out of the repo) goes in the report; only the user
   sets `DEVTMP_OUTWARD_STORES`, never this skill. A `refused-repo-root-store`,
   `refused-outward-trash` or `refused-unusable-trash` refusal goes in the report
   with its path; never remove or repair the link. For `docs/dev/tmp/`, invoke the
   `purge-devtmp` skill scoped to this repo: dry-run, sanity-check, apply.
   Commit tracked fixes as
   `chore(hygiene): ...`.
3. **Evolution** (full only): run the `assess-evolution` skill; tell it
   catchup already ran this session.
4. **Backlog** (full only): run the `review-prd-backlog` skill.
5. **Instructions** (full only): run the `manage-agents-md` skill, then
   **promote load-bearing memories** when the host keeps a per-project memory
   store (Claude Code: `~/.claude/projects/<hash>/memory/`; no store, no
   promotion - say so in the report and move on): scan it for
   `feedback`/`project` entries whose
   body names a skill or one of its scripts and states an operational fact the
   skill body itself does not carry (e.g. a CLI fallback, an error-salvage
   step, a required flag). For each, propose promoting the fact into that
   skill's body as a queued BR-item (never auto-edit a skill); a memory that
   only mirrors what the skill already says is left alone. Steady state on a
   well-tended install is zero proposals (PRD 00083 R4).
6. **Report + handoff**: write `docs/dev/project-management/audit-results/brush-report.md`
   (audit reports live in the curated audit-results store, never docs/dev/project-management
   root) per `~/.agents/skills/brush/references/report-template.md`.

Unattended posture for phases 3-5: take each sub-skill's recommended default
instead of asking questions; log every defaulted decision in the report. A
phase failure never aborts the run: record it under Failures and continue.

## Apply

1. Read the report; collect checked, not-yet-done `- [x] BR-n` lines.
2. Per item, in strict sequence: re-verify the recorded sha/path (mismatch =
   STALE, skip, note); execute the cmd; immediately mark the line
   `done <date>` via Edit. No batching.
3. MANUAL items are never executed, even if checked.
4. Summarize done / stale / skipped counts.

## Ending

The human must always see exactly how to proceed. Print this block verbatim,
filled in, as the last thing in the final message:

```
brush <mode> done - <repo>
report: docs/dev/project-management/audit-results/brush-report.md
auto: <N> | decisions: <M> | manual: <K> | unpushed: <U>
next: edit the report, mark [x] on approved BR items, then run
  /brush apply               (in a session opened in <repo>)
  claude -p "/brush apply"   (headless)
nothing pending and no manual items -> no action needed
```

If decisions are pending or a phase failed, also send
`python3 ~/.claude/hooks/notify.py --send "brush <repo>" "<M> decisions pending - docs/dev/project-management/audit-results/brush-report.md"`.
That notifier ships with Claude Code installs only. Skip it silently when the
script is absent (check first, never substitute another notifier) or the human
is present in an interactive session.

## Tests

`python3 -m pytest ~/.agents/skills/brush/scripts/test_brush_scripts.py -q`

## Non-goals

Acting on remote branches and tags (brush reports them as MANUAL items, never pushes or deletes), history rewriting, secret remediation, CI config, cross-repo sweeps (run brush per repo).
