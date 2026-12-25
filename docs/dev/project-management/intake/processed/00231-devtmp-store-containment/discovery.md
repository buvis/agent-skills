# Discovery: devtmp store containment beyond the top link

## Classification
Depth: standard | Date: 2026-12-13
Source: `idea.md` beside this file.
Source: PRD 00225 review residuals, `docs/dev/project-management/reviews/00225-outward-devtmp-link-leaves-repo-v1-review-1.md` (Eve, delta review). Scope: worktree feature/backlog-brush.

## Problem
PRD 00225 refuses a `docs/dev/tmp` that is a symlink leading out of its repo. The check looks at the real path of that one directory only. Three gaps remain, found by the 00225 review with probes on HEAD `473bdbc`. First, a link below an ordinary store still leaves the repo: with `docs/dev/tmp/.trash` linked outside, `purge_devtmp.py --repo --apply` deleted the outside `2000-01-01/` batch and wrote `<today>/stale.txt` and `manifest.tsv` there, brush `--apply` moved `junk.bin` and its manifest there, and a `.trash/manifest.tsv` linked to an outside file got an appended row. Second, a `docs/dev/tmp` linked to the repo root counts as inward, so purge lists `.git/HEAD`, `.git/objects/...` and source files as stale-temp. Third, the allowlist checks path containment only, so any clone can link into an allowed root, or to another repo's store below it, and is then purged with its own (empty) live-PRD set. The 00225 CHANGELOG line and `skills/purge-devtmp/SKILL.md` claim a cloned repo can no longer aim the delete outside, which is stronger than the guard.

## Requirements

### Must have
- Both tools refuse a store whose `.trash` directory, the dated batch directory under it, or `manifest.tsv` resolves outside the store's real path. purge prints `<label>: refused-outward-trash <real path>` and skips the store (no walk, move, prune or `empty_old_trash`). brush puts every path in `refused` with a reason that starts `refused-outward-trash` and moves nothing, in preview and under `--apply`. Exit code stays 0.
- A missing `.trash` or manifest is not a refusal (first run).
- Both tools refuse a store whose real path is the repo root, or contains the repo's `.git`, with the token `refused-repo-root-store` and the same skip and refuse behavior. The allowlist cannot lift this refusal.
- `skills/purge-devtmp/SKILL.md` and the 00225 CHANGELOG line state what the guard covers: the store, its trash directories and its manifest stay inside the store. The advice to list "a parent" of stores becomes: list the exact real store directories; a parent widens what any clone may link into.
- Each tool keeps its own copy of the new check (skills ship independently). Each test file pins the same two tokens, so drift fails a test.
- Tests, each named for its rule: a linked `.trash`, a linked batch directory and a linked manifest are refused by both tools and leave the outside target untouched (no delete, no write, no append); a store linked to the repo root is refused by both tools even when allowlisted; an ordinary store with no links and a store linked inside the repo still work.

### Nice to have
- A note in the brush README that points at purge-devtmp for the two new tokens.

### Out of scope
- Binding an allowlisted store to one repo (design change; the doc narrowing above is the mitigation).
- Links inside the store below the trash path (purge already moves them as links).
- Race between check and action (needs local write access to `docs/dev/tmp`).

## Constraints
- Reversible, recoverable behavior only: the new checks only refuse; they never move or delete.
- No new env var or flag. `DEVTMP_OUTWARD_STORES` keeps its meaning for the top link.
- Public repo: no personal paths in examples.

## Codebase Context
- **Relevant code**: `skills/purge-devtmp/scripts/purge_devtmp.py` (`is_refused_outward_store`, `allowed_outward_roots`, `find_stores`, `process_store`, `empty_old_trash`, `main`); `skills/brush/scripts/trash_untracked.py` (own copies, `trash_dest`, `relocate`, `note_manifest`, `main`).
- **Conventions**: pytest, tests named for the rule they enforce, `isolate_home` root fixture for home paths, one copy of helpers per skill.
- **Integration points**: the store check in `main` of each tool, `skills/purge-devtmp/SKILL.md`, `skills/brush/README.md`, `CHANGELOG.md`.

## Success Criteria
- The three probes from the review (linked `.trash`, linked manifest, store linked to the repo root) are refused by both tools and leave the outside target byte-identical.
- `uv run pytest skills/purge-devtmp/scripts skills/brush/scripts/test_brush_scripts.py` and `uv run python scripts/gate.py` pass.

## Risks
- **Legitimate setups that link `.trash` on purpose**: none exist in the 25 clones checked on 2026-12-13; the refusal is reported per store, exit 0, so unattended purges do not fail.
- **Copies drift**: pinned tokens in both test files.

## Open Questions
- Whether to bind allowlist entries to repos later (separate PRD if wanted).

## Discovery Log

Input was sufficiently clear: the review gives probes, evidence and fixes. Assumptions (simplest safe, no user question asked in an unattended-style run):
- New token names `refused-outward-trash` and `refused-repo-root-store`, parallel to `refused-outward-store`.
- The repo-root refusal is not allowlistable, since no operator setup needs the repo root as a store.
- Allowlist binding stays out of scope; documentation narrows the advice instead.
