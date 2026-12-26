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

## Dispositions (2026-12-26, plan step 22e)

Each item was checked against the code at 3a5e04fa. A reviewer with a fresh context read the fixes
twice and ran hostile fixtures.

- Fixed: the `DEVTMP_OUTWARD_STORES` example, the agent instructions, the upper-case tests, the
  escaped output, the single store resolution, the fixed test clock, the raising snapshot helpers,
  `all()`, the private brush guard, and the path in the brush reason.
- Fixed: gaps 1 and 2. The new token `refused-unusable-trash` covers every link at `.trash`, today's
  batch, `manifest.tsv` and `manifest.tsv.tmp`, also a link inside the store. This is stricter than
  PRD 00231, which accepted links inside the store. The reviewer showed that such a link made purge
  delete files in the run that trashed them.
- Fixed, found by the reviewer: a store that fails no longer stops `--all`; a manifest or file name
  that is not UTF-8, an over-long link target and a batch named `0001-01-01` no longer crash.
- Fixed in the text only: gap 3. SKILL.md now says that a `docs/dev/tmp` link inside the repo is
  followed and its target is treated as temporary.
- Rejected: "make the success tests fail against the old code". They guard against refusing too
  much, so they pass on the old code by design.
- Dropped: gap 4. A real git directory behind a `.git` file lies outside the worktree, so
  `refused-outward-store` already refuses it (tested in a worktree). One function for token and path:
  style only.
- Dropped, all LOW and without data loss: brush previews a move into a store that is a file or a
  broken link inside the repo; `.TRASH` on a case-insensitive disk counts as content; the purge total
  omits files moved before a store failed (the manifest has their rows).

## Not verified

- Linux and Windows CI jobs on 7b844b7.
