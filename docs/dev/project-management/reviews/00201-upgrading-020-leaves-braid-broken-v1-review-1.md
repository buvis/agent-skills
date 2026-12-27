---
prd: 00201
review: 1
date: 2026-12-27
head_sha: 0613f7f05b19a9c2eb05e9622f352f675a23fa92
reviewers: fanout
consensus_run_id: wf_956b2ad5-034
---

Solo lane: one zero-context pass over `3116ff6b..cebf5fe0` with the `review-fanout` workflow, one fix commit, and one delta review by Alice over `cebf5fe0..0613f7f0`.

## Fanout

✅ No issues found - all agents passed (table after the delta review)

First pass at `cebf5fe0`, 5 findings, all in the second nested line of the CHANGELOG note, all fixed in `0613f7f0` and confirmed resolved by the delta review:

- 🟠 The note named only the plain keys `sources:` and `policies:` for the machine-only file. In buvis-gems a plain key replaces the shared list, so `braid` removed the shared skills (correctness lens; confirmed by the adversarial verifier).
- 🟠 The same defect for `sources+:` (quality lens; confirmed by the adversarial verifier).
- 🟡 The same defect (requirements lens). It also named the README sources sentence, where the omission was older than this PRD.
- 🟡 The note did not say that 0.2.0 used its own checkout as a source without an entry.
- ⚪ "the same file" was ambiguous, and the note told the user to list the `.braidignore`, not its path.

The defect was in the text that the PRD prescribed. The PRD Solution text is amended with the reason. README.md got one more sentence after the pinned sources sentence, and `tests/test_retire_bundled_braid.py` is unchanged.

Check with the installed braid (buvis-gems 0.21.0) in a scratch home, one shared and one machine-only source: with `sources+:` and `policies+:` both sources link and both policies apply. With the plain keys the shared skill is gone and `braid --check` exits 0.

Rubric after the delta: R1 to R4 and R6 to R13 pass. In the first pass R13 failed only because CHANGELOG.md has more than 800 lines, which is older than this change.

Verdict: converged
Tests: 6264 passed, 0 failed, 19 skipped (`autopilot verify` with `uv run python scripts/gate.py` at 0613f7f05b19a9c2eb05e9622f352f675a23fa92, in a clean worktree because another session had open edits in the main checkout)
codex_rung_guard: not fired
