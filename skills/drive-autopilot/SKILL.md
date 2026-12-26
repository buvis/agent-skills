---
name: drive-autopilot
description: Use when asked to run or resume Autopilot on one PRD outside Claude Code, or check Autopilot status. Exclude PRD drafting, standalone reviews and batch drains.
compatibility: "Interactive host with Git, POSIX Python 3.11+, a trusted Autopilot runtime and isolated agents. Claude Code uses the autopilot plugin skill."
---

# Drive one PRD

Coordinate one gate per fresh session. Use interactive mode only. Never launch a session loop.

## Dependencies

- Invoke `autopilot:run-autopilot` and its phase skills from the installed package. The helper resolves the user installation or a trusted absolute `_AUTOPILOT_SKILL_ROOT` pointing to its run-autopilot directory. The helper accepts a 0.10 release only. Without Claude Code, check out the autopilot plugin at such a release and set the variable. No slash command registration is needed.
- Invoke shared `catchup` for `git-ferry:catchup` and `use-sonnet`, `use-codex`, `use-gemini` or `use-qwen` for corresponding external routes when needed. Use the installed procedure's fallback if unavailable. Stop on missing required capabilities. Only status works without the runtime.

## Start

Work at the target Git root with a local project store. Read its agent instructions. Take the PRD basename from the request. Use `resume` for the active PRD. Resolve a number only if unique. Never pick another PRD.

Run this read-only check. Substitute a basename for a named request or `status` for inspection. When loaded directly from a checkout, use this skill's own directory for both helper commands.

```bash
python3 -IB ~/.agents/skills/drive-autopilot/scripts/prepare.py resume
```

For status, report the result and stop. On refusal, report the blocker. Preserve stalled, corrupt, foreign and other refused state. Never start a second writer. Legacy `blind` and `doubt` states require a runtime that supports both review exits.

Read `core` and `gate` from the result. Follow their interactive procedures and load each referenced phase in this session. The installed files show the `CLAUDE_PLUGIN_ROOT` placeholder unsubstituted, also where their banner says otherwise. Replace it with `plugin_root` in every path and command. Never pass it to a shell. Use the printed `autopilot` and `statectl` command prefixes. The latter already includes the state path. Only their documented verbs may mutate state. Never edit JSON, copy state or substitute a new task store.

Read [dispatch.md](references/dispatch.md) before dispatch. Enforce the plugin's checks explicitly where host hooks are absent.

- In **build**, run the exact `enter` command. Handle its JSON `stop` even on exit zero. After `batch_init`, mint the batch as the build gate directs. Omit `plugin_versions` for a plugin the registry does not list. If the stop reports a closed batch, then apply `phase-done --outcome more_prds`. Repeat `enter` with the same basename. Check the returned PRD matches. Review it before work. Follow `lane_effective`, the resume target and artifact checks. Preserve catchup, design, plan, work and verification gates.
- In **review**, require a new session without work history. Run one review cycle, including decisions and prescribed rework. Respect the cap and recovery rules.
- In **paused**, the review cap stopped the PRD. Follow only the Cap-Pause Resume Handler in `gate`. Show the findings and let the user choose to resume, with or without a higher cap, or to abandon. Abandon keeps the pause, and no other PRD can start. If the user gives the PRD up for good, do not move the file by hand. Run the `autopilot` prefix with `stall --prd <basename> --site escalation_exhausted --detail "abandoned at the review cap"`. Use `--site cap_critical` when an unresolved finding is CRITICAL. It moves the PRD to `hold/` and clears the pause. End the turn after each choice.
- In **done**, finalize only the selected PRD. Resume at `resume_target`. Verify existing moves, ledger entries, deferrals and reports before continuing. Never repeat `complete-prd` for a recorded PRD. Follow the continuation procedure and stop even if more PRDs remain.

No hook watches context on this host. After each completed task, if about half the context window is used or the host has compacted, stop at that task boundary. Follow the work skill's `references/task-boundary-handoff.md` from its clean-tree check, as if its marker named the current phase. After any compaction, reread this skill and the contract card before the next step.

No hook guards a push either. Never push while `custody_pending` is nonzero. Resolve it first with the build gate's pending-custody procedure.

## Handoff

Before a build or review transition, rerun the helper with the same basename and `--check` followed by the proposed outcome. Require success. This previews the transition. Apply it once via `phase-done --outcome`. Follow the core handoff procedure including contract card, brief, leave record, store and banner. Report checks, blockers and next gate. End the turn. Resume with `drive-autopilot resume` in a new session. Compaction or a child in this session cannot replace that boundary.
