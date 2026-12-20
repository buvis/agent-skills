# Drive Autopilot verification

The adapter targets the interactive Autopilot 0.10.0 package and a local
`docs/dev/project-management/autopilot/state.json`. It reads the installed
phase instructions, personas and CLI. It needs no session launcher.

## Reproduce the checks

1. Set `_AUTOPILOT_SKILL_ROOT` to the absolute directory of the trusted
   package's `run-autopilot` skill. Keep its sibling skills and agents in place.
2. Run `uv run pytest -q -rs skills/drive-autopilot` from this repository.
   Expect 28 passes. Without the variable, 11 runtime tests skip.

The tests use disposable Git repositories and isolated home directories.
They exercise the installed CLI through selection, task completion, review,
rework, finalization and drain. They also check refusals and blind inputs.
Python 3.11 and 3.15 both passed.

In separate fresh sessions, one agent refused a different PRD while another
was active. A blind reviewer found a seeded carton-count error for exact
multiples of twelve. Its prompt excluded the plan, diff and test results.
Braid linked the skill for shared discovery and excluded the duplicate
Claude command in a disposable installation.

## Limits and follow-up

- These checks do not run a live PRD across providers. On the first live run,
  verify the served models and session boundaries in the dispatch records.
- Autopilot 0.10.0 routes legacy `blind` and `doubt` states to review but
  rejects both review transitions. The adapter stops before dispatch.
  Retest those states when the runtime supports their exits.
- The repository validator and Agent Skills reference validator accept
  `compatibility`. The Codex quick validator rejects that field. Keep it
  for the shared skill policy and recheck when the validator changes.
- Gap analysis against the 0.10.0 plugin, 2026-12-20. All items are open.
  Sources: the plugin's `hooks/hooks.json`, `cli/enter.py`, `use-codex` and
  `use-sonnet` launchers, `work/references/attempt-logging.md`, and
  `scripts/prepare.py` here.
  1. **Model family inversion (high).** The Codex doubt guard counts attempts
     with `implementor: "codex"`. The work procedure stamps a native subagent
     as `"claude"`. On an OpenAI host the guard then reads zero, the helper's
     guard check passes at zero, and OpenAI reviews OpenAI code. The same
     inversion applies to each "Claude Task subagent" fallback (Bob, Eve,
     design review): translated to a native subagent, it loses the family it
     was meant to add. Fix: state the stamp for native dispatch by served
     family, and bind each Claude fallback to an Anthropic route.
  2. **Second PRD is refused (high).** An interactive batch end writes
     `phase: done` with an empty `next_phase` and keeps `state.json`. The
     helper refuses that state, named PRD or not, so the next PRD in the
     repository cannot start. `autopilot enter` already handles it with its
     `batch_init` stop. Fix: let a named PRD enter build from a closed batch.
  3. **No exit inside a build (medium).** The context cap hook and the
     review-file Stop hook act only in the loop. One build session holds
     selection, catchup, design, plan and all tasks. Hosts with smaller
     windows compact first, and no hook restores the contract card. The
     helper resumes a build by artifact, but the skill names no trigger for
     the task-boundary handoff. Fix: add a budget rule that ends the session
     at a task boundary.
  4. **Session and writer boundaries are on trust (medium, inherent).** The
     helper cannot tell a fresh session from the build session, and it sees
     loops and controllers but not a second interactive session. `--check`
     is a preview that nothing forces before `phase-done`.
  5. **Runtime supply and drift (medium).** The runtime comes from the Claude
     Code plugin cache or a hand-set `_AUTOPILOT_SKILL_ROOT`. No step says how
     to get it on a machine without Claude Code. The helper uses private
     symbols of 0.10.0 with no version pin, and 11 of 28 tests skip in the
     default gate, so a plugin update breaks it unseen until first use. It
     fails closed.
  6. **No Anthropic launcher off Claude Code (medium).** `sonnet-run.sh` calls
     `claude -p` only. The Kiro and Copilot routes for Alice, Blake and Eve
     have no script, so the driver builds each command by hand.
  7. **Literal `${CLAUDE_PLUGIN_ROOT}` (low).** Other hosts read it raw, also in
     the pack banner that says it was substituted. One clause in the skill
     covers about a hundred sites.
  8. **Push guard outside build (low).** `enter` stops on pending custody.
     The review and done gates have no such check, and no host hook blocks
     `git push`. Custody arises only from Claude loop runs.
  9. **Enforcement pin (low).** The batch pins aegis and warden versions from
     the Claude registry. A Claude-side update of either refuses the next
     gate here, where neither plugin enforces anything.
- The Windows-only process containment test in `use-qwen` needs a Windows
  runner. The optional Confluence test suite emits PyMuPDF and SWIG warnings.
  Check its legacy `fitz` import when updating those test dependencies.
