# Drive Autopilot verification

The adapter targets the interactive Autopilot 0.10.0 package and a local
`docs/dev/project-management/autopilot/state.json`. It reads the installed
phase instructions, personas and CLI. It needs no session launcher.

## Reproduce the checks

1. Install the autopilot plugin at a 0.10 release for the user, or set
   `_AUTOPILOT_SKILL_ROOT` to the absolute directory of the trusted package's
   `run-autopilot` skill. Keep its sibling skills and agents in place.
2. Run `uv run pytest -q -rs skills/drive-autopilot` from this repository.
   Expect 31 passes. With no tested runtime, 12 runtime tests skip.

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
- Gap analysis against the 0.10.0 plugin, 2026-12-20, with the result of
  each item. "Prose" means a rule in the skill that no code checks.
  1. **Model family inversion (high). Fixed in prose.** The Codex doubt guard
     counts attempts with `implementor: "codex"`, and the work procedure
     stamps a native subagent as `"claude"`. On an OpenAI host the guard read
     zero and OpenAI reviewed OpenAI code. `dispatch.md` now stamps by the
     provider that served the attempt, binds each Claude fallback to an
     Anthropic-served reviewer, and skips the rework micro lane off Anthropic.
     Code cannot see the served model. With correct stamps, the helper's
     guard check refuses convergence when no Anthropic voice was found.
  2. **Second PRD was refused (high). Fixed in code.** The helper refused a
     closed batch for every target. A named PRD now enters build. The skill
     gives the exit: mint the batch, apply `phase-done --outcome more_prds`,
     run `enter` again. The round-trip test runs that sequence on the real CLI.
  3. **No exit inside a build (medium). Fixed in prose.** The skill ends the
     session at a task boundary at about half the context window or after a
     compaction, through the work skill's task-boundary handoff. Half mirrors
     the loop hook's 500K cap on a 1M window. It is not measured on other hosts.
  4. **Session and writer boundaries are on trust (medium). Accepted.** No
     runtime record holds a session identity, and the helper writes nothing.
     The helper cannot tell a fresh session from the build session or see a
     second interactive writer. A host adapter in the port closes this.
  5. **Runtime supply and drift (medium). Fixed in code.** The helper accepts
     a 0.10 release only and names the version it refuses. The tests find a
     tested user installation, so the default gate runs all 31. The skill says
     how to supply the runtime without Claude Code.
  6. **No Anthropic launcher off Claude Code (medium). Accepted.**
     `dispatch.md` states what a hand-built Kiro or Copilot command must do.
     A launcher belongs to the Agent Plugins port, not to this adapter.
  7. **Literal plugin-root placeholder (low). Fixed in prose.** The skill
     says the installed files show it raw and tells the driver to replace it.
  8. **Push guard outside build (low). Fixed in code and prose.** Every gate
     result carries `custody_pending`. Unreadable custody stops the helper.
     The skill forbids a push while the count is nonzero.
  9. **Enforcement pin (low). Fixed in code.** The helper no longer checks
     the aegis and warden pin. That pin guards a loop, and interactive Claude
     Code does not check it either. The skill omits the pin for a plugin the
     registry does not list.
- Runtime defect found on the way (autopilot 0.10.0, not fixed here): with a
  kept `state.json`, `autopilot enter` reports `batch_init` for a closed batch
  again after the batch is minted, because the phase stays `done`. Its build
  gate text names no exit. The `more_prds` transition in item 2 is the exit
  this adapter uses. Carry the defect into the port inventory.
- The Windows-only process containment test in `use-qwen` needs a Windows
  runner. The optional Confluence test suite emits PyMuPDF and SWIG warnings.
  Check its legacy `fitz` import when updating those test dependencies.
