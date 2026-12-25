# devtmp store containment beyond the top link

Status: processed, specced as PRD 00231. Recorded 2026-12-22.

## Idea (from the user)

devtmp store containment beyond the top link (Scope: worktree feature/backlog-brush).

Source: the PRD 00225 review (Eve). Items: links below an ordinary store (.trash, batch dir,
manifest.tsv) still leave the repo, so the CHANGELOG and SKILL.md claim "cannot aim the delete
outside" is too strong; an inward link to the repo root is trusted (purge lists .git files as
stale-temp); the allowlist does not bind a store to a repo.
