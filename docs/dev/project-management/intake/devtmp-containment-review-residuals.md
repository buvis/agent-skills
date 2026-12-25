# Devtmp store containment: review residuals (PRD 00231)

Scope: worktree feature/backlog-brush

Source: fast-track review of 018674b..7b844b7, 2026-12-22. No CRITICAL or HIGH. Full table:
`reviews/00231-devtmp-store-containment-v1-review-1.md`.

## Small fixes

- `skills/purge-devtmp/SKILL.md`: make the `DEVTMP_OUTWARD_STORES` example an exact store directory, not a parent.
- `skills/brush/SKILL.md` and purge-devtmp `SKILL.md`: on `refused-repo-root-store` or `refused-outward-trash` an agent reports and does not remove or repair the link.
- Add a `.GIT/hooks` and upper-case repo root test to both suites (skip on a case-sensitive disk). A text-containment mutant passes today.
- Escape a non-printable link target in the `refused-outward-trash` line.
- `outward_trash_path`: resolve the store once.
- Tests: freeze the batch date; make the snapshot helpers raise on `os.walk` errors; use `all()` in the brush refusal helper.
- Make the brush guard private. The PRD asked for one function returning token and path; purge uses two.
- Name the refused path in the brush `store_refusal` reason (Eve, LOW).
- Make the success tests fail against the pre-00231 code where they claim new behaviour (Bob, MEDIUM).

## Gaps the PRD does not cover

- A dangling or self-loop `.trash` inside the store passes, then `--apply` crashes and `--all` skips the later stores.
- A `.trash` linked to `.` makes `empty_old_trash` treat top-level dated directories as batches (not run).
- A `docs/dev/tmp` linked to `docs/` or a source directory is inward and is purged; the "never touched" claim in SKILL.md is too wide.
- With `.git` as a file (worktree, submodule) the `.git` half of `refused-repo-root-store` never fires.

## Not verified

- Linux and Windows CI jobs on 7b844b7.
