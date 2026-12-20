# Bob review startup under Seatbelt

Investigated 2026-12-20 for [00223](00223-brush-trash-path-case-differs-v1-review-1.md)
and [00224](00224-brush-trash-symlink-trashes-target-v1-review-1.md).

The saved review outputs show Codex 0.175.0 with the read-only sandbox. The installed
Autopilot 0.10.0 launcher starts Codex with its own sandbox, even when
`run-agent` has already applied the macOS Seatbelt profile. A no-op
secondary profile probe in the same kind of agent session returned exit 71
and `sandbox-exec: sandbox_apply: Operation not permitted`. The command
never started. A Codex process could still return zero after emitting a
review that said it could not read its inputs.

The fix already lives in `buvis/agent-plugins` on
`feature/seatbelt-codex-review`. Commit `630a5637` updates dispatch under
the verified parent Seatbelt profile. Commits `732dfc53` and `83f6e680`
distinguish live startup failures from quoted historical diagnostics.
The owner's live review at `03dc6031` recorded exit 0, all five verdicts,
and 13 successful read-only commands. Its before/after diff check remains
open because another job changed the reviewed worktree during the run.
Focused Codex and Bob dispatch tests against that branch passed here
(107 passed, 253 deselected).

The installed 0.10.0 runner lacks these changes. The owning repo gates
native host publication and updates, so the source fix is awaiting its
supported distribution path. Until then, supply Bob the complete review
inputs in the documented inlined prompt, as in the
[00225](00225-outward-devtmp-link-leaves-repo-v1-review-1.md) and
[00200](00200-brush-remote-and-integrity-facts-v1-review-1.md) retries.
Require substantive findings or a complete verdict and every rubric
result. Treat a review that reports blocked inputs as a failed lens.
