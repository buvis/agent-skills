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
- The Windows-only process containment test in `use-qwen` needs a Windows
  runner. The optional Confluence test suite emits PyMuPDF and SWIG warnings.
  Check its legacy `fitz` import when updating those test dependencies.
