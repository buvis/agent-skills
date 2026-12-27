---
design: skip
model_tier_rationale: release bookkeeping with exact text and rg checks; the one external action waits for the operator's go.
eligibility: test -f docs/dev/project-management/prds/done/00201-upgrading-020-leaves-braid-broken-v1.md && test -f docs/dev/project-management/prds/done/00202-fixes-lack-changelog-entries-v1.md
---
# A breaking change sits unreleased under version 0.2.0

Source: agoge run 2026-12-06, finding 17 of 34 (LOW, verified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

Depends on: PRD 00201 (braid upgrade note) and PRD 00202 (changelog backfill). The `eligibility` check holds this PRD in the backlog until both are in `prds/done/`. Releasing before the upgrade note ships the trap that finding 2 describes.

## Problem

`pyproject.toml` and `uv.lock` say 0.2.0, while master carries the breaking braid removal (commit 2e2fe36) and more than 100 feat and fix commits since the v0.2.0 tag. CHANGELOG.md has no compare-link definitions, so its version headings link nowhere. Master users get breaking changes under an old version number, and the gap grows with each commit.

## Solution

Cut 0.3.0 the way 0.1.0 (PRD 00029) and 0.2.0 (commit f2b82d8, `chore(release): cut 0.2.0 and reopen Unreleased`) were cut, and publish it the way PRD 00135 published v0.1.0 and v0.2.0:

1. Set `version = "0.3.0"` in `pyproject.toml` and run `uv lock`, so the `agent-skills` entry in `uv.lock` reads 0.3.0. Nothing else pins 0.2.0 (`rg -F "0.2.0"` outside CHANGELOG.md, `docs/dev/` and lock files finds only `pyproject.toml`).
2. Rename `## [Unreleased]` in CHANGELOG.md to `## [0.3.0] - <release commit date, YYYY-MM-DD>` and insert a new empty `## [Unreleased]` heading, followed by one blank line, directly above it.
3. Append these four link definitions at the end of CHANGELOG.md, after one blank line:

```markdown
[Unreleased]: https://github.com/buvis/agent-skills/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/buvis/agent-skills/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/buvis/agent-skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/buvis/agent-skills/releases/tag/v0.1.0
```

4. Commit with the subject `chore(release): cut 0.3.0 and reopen Unreleased`, then create the lightweight tag `v0.3.0` on the commit that carries the finished CHANGELOG.md, `pyproject.toml` and `uv.lock` (v0.1.0 and v0.2.0 are lightweight tags too).
5. Prepare the release notes in `docs/dev/tmp/00203-v0.3.0-release-notes.md`: the body of the `[0.3.0]` section, from the line after its heading up to the line before `## [0.2.0]`, unchanged.
6. Publish, only after the operator's explicit go: push the tag without force, then create the GitHub release for the existing remote tag with `--verify-tag --latest`, so v0.3.0 replaces v0.2.0 as Latest.

Pushing a tag and creating a release are public and cannot be taken back cleanly, so step 6 is the last task and has its own gate. An unattended loop stops before it.

## Requirements

### Must have

- `pyproject.toml` and `uv.lock` say 0.3.0; `uv lock --check` exits 0.
- CHANGELOG.md has an empty `## [Unreleased]`, then `## [0.3.0] - <date>` holding every bullet and nested line the old `[Unreleased]` held, unchanged.
- CHANGELOG.md ends with the four link definitions above.
- A local lightweight tag `v0.3.0` points at the release commit.
- The tag push and the GitHub release happen only after the operator's go is written in this PRD, only when the tagged commit is on `origin/master`, and only when the latest CI run for the current `origin/master` head completed with success. Never force-push, move or re-create an existing tag.
- No CHANGELOG entry of its own: a release cut is not a feat or fix.

### Nice to have

- None.

## Implementation

### Module: release metadata
- **Location**: `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
- **Responsibility**: make the version, the changelog and the tag agree on 0.3.0.
- **Exports**: none
- **Risk**: a bullet lost while editing CHANGELOG.md; the bullet count is checked before and after. `uv lock` may re-resolve dev dependencies; `uv lock --check` and the full gate catch a broken lock.

### Module: publication
- **Location**: `docs/dev/tmp/00203-v0.3.0-release-notes.md`, `docs/dev/project-management/prds/backlog/00203-breaking-change-unreleased-under-020-v1.md`
- **Responsibility**: hold the prepared notes, the operator's go and the publication record.
- **Exports**: none
- **Risk**: a public tag on the wrong commit. The publish task checks that the tag is an ancestor of `origin/master` and that no remote tag of that name exists with another target, and it stops on any conflict instead of overwriting.

### Dependencies
- release metadata: Depends on PRD 00201 and PRD 00202 (done)
- publication: Depends on [release metadata] and the operator's go

## Test Strategy

The regression checks are the `rg` and `git` commands in the task acceptance lines. Measured on 2026-12-10 at 7f7e126: `rg -n "^version" pyproject.toml` printed `3:version = "0.2.0"`; `uv.lock` held `name = "agent-skills"` with `version = "0.2.0"`; `rg -c "^\[.*\]: " CHANGELOG.md` matched nothing; `git tag -l` and `git ls-remote --tags origin` both listed only v0.1.0 (f4f2de0) and v0.2.0 (f2b82d8).

The finding's evidence, verbatim:

```
`version = "0.2.0"`. Tags v0.1.0 and v0.2.0 match origin. `rg '^\[.*\]: '` finds no links.
```

## Tasks

### Phase 0: Cut the release locally
- [x] Confirm the premise: `rg -n -F "uv tool uninstall agent-skills-braid" CHANGELOG.md` (PRD 00201) and `rg -n -F "print a one-line usage and exit 0 on" CHANGELOG.md` (PRD 00202) each match one line; if either fails, stop and report. Record N0, the output of `rg -c "^- \*\*" CHANGELOG.md`, in the task notes. Then set `version = "0.3.0"` in `pyproject.toml` and run `uv lock` (no deps) - Acceptance: `rg -n "^version = \"0.3.0\"$" pyproject.toml` matches one line; `rg -U -c "name = \"agent-skills\"\nversion = \"0.3.0\"" uv.lock` prints 1; `uv lock --check` exits 0; `uv run pytest tests/test_retire_bundled_braid.py` passes.
- [x] Rename `## [Unreleased]` to `## [0.3.0] - <today, YYYY-MM-DD>` and insert an empty `## [Unreleased]` heading and one blank line above it (depends on: previous task) - Acceptance: `rg -n "^## \[0\.3\.0\] - [0-9]{4}-[0-9]{2}-[0-9]{2}$" CHANGELOG.md` matches one line; `rg -n "^## \[Unreleased\]$" CHANGELOG.md` matches one line whose number is two less than the `[0.3.0]` heading's; `rg -c "^## \[" CHANGELOG.md` prints 4; `rg -c "^- \*\*" CHANGELOG.md` prints N0.
- [x] Append the four link definitions from the Solution at the end of CHANGELOG.md, after one blank line (depends on: previous task) - Acceptance: `rg -c "^\[(Unreleased|0\.3\.0|0\.2\.0|0\.1\.0)\]: https://github\.com/buvis/agent-skills/" CHANGELOG.md` prints 4; `python3 -c "import pathlib; t=pathlib.Path('CHANGELOG.md').read_text().splitlines(); assert t[-4].startswith('[Unreleased]: ') and t[-1].startswith('[0.1.0]: '), t[-4:]"` exits 0; `rg -c "^- \*\*" CHANGELOG.md` prints N0.
- [x] Commit the three files with the subject `chore(release): cut 0.3.0 and reopen Unreleased`, then run `git tag v0.3.0` on that commit; skip the tag and report if `git tag -l v0.3.0` already prints a tag (depends on: previous task) - Acceptance: `git tag -l v0.3.0` prints `v0.3.0`; `git cat-file -t v0.3.0` prints `commit`; `git diff --quiet v0.3.0 HEAD -- CHANGELOG.md pyproject.toml uv.lock` exits 0.
- [x] Write the body of the `[0.3.0]` section of `v0.3.0:CHANGELOG.md`, unchanged, to `docs/dev/tmp/00203-v0.3.0-release-notes.md` (depends on: previous task) - Acceptance: `rg -c -F "uv tool uninstall agent-skills-braid" docs/dev/tmp/00203-v0.3.0-release-notes.md` prints 1; `rg -c "^## " docs/dev/tmp/00203-v0.3.0-release-notes.md` exits 1 with no match; `rg -c "^### Removed$" docs/dev/tmp/00203-v0.3.0-release-notes.md` prints 1.

### Phase 1: Publish (needs the operator's explicit go)
- [x] **Operator go required.** Premise, all checked immediately before acting: (a) this PRD has a `## Operator go` section with a line `Operator go: <YYYY-MM-DD>` that the operator wrote; if it is absent, stop before this task, leave it unchecked and report the PRD as waiting for the operator's go; (b) after `git fetch origin`, `git merge-base --is-ancestor v0.3.0 origin/master` exits 0; (c) the latest CI run for the current `origin/master` head completed with success: `python3 -c 'import json,subprocess,sys; rows=json.loads(subprocess.check_output(["gh","run","list","--repo","buvis/agent-skills","--workflow","ci.yml","--branch","master","--limit","1","--json","headSha,status,conclusion"],text=True)); head=subprocess.check_output(["gh","api","repos/buvis/agent-skills/git/ref/heads/master","--jq",".object.sha"],text=True).strip(); sys.exit(0 if rows and rows[0]["headSha"]==head and rows[0]["status"]=="completed" and rows[0]["conclusion"]=="success" else 1)'` exits 0; (d) `git ls-remote --tags origin refs/tags/v0.3.0` prints nothing, or prints the same commit as `git rev-parse v0.3.0` (then skip the push). If (b), (c) or (d) fails, stop and report; never force. Then run `git push origin v0.3.0`, then `gh release create v0.3.0 --repo buvis/agent-skills --verify-tag --latest --title v0.3.0 --notes-file docs/dev/tmp/00203-v0.3.0-release-notes.md`, and record the tag target, release URL, CI run and notes file in a `## Publication record` section of this PRD (depends on: Phase 0) - Acceptance: `git ls-remote --tags origin refs/tags/v0.3.0` prints the commit that `git rev-parse v0.3.0` prints; `gh release view v0.3.0 --repo buvis/agent-skills --json tagName,isDraft,isPrerelease` prints `"tagName":"v0.3.0"` with `isDraft` and `isPrerelease` false; `gh api repos/buvis/agent-skills/releases/latest --jq .tag_name` prints `v0.3.0`.

## Operator go

Operator go: 2026-12-27

The operator chose "Publish as it is" in the build session. The question named the tag `v0.3.0` at `83615d2e`, the public release marked Latest, green CI on `master` as the condition, and the four LOW text defects of the review. It said that the session writes this line for the operator.

## Publication record

Published 2026-12-27T13:39:26Z. All four premises were checked immediately before the tag push.

- Tag: lightweight `v0.3.0` at `83615d2e05abb7fbbecd284506c09984de4007c6`, pushed without force. The remote tag shows the same commit. No remote tag of that name existed before.
- Release: [v0.3.0](https://github.com/buvis/agent-skills/releases/tag/v0.3.0) (id `499592696`), created with `--verify-tag --latest`. `isDraft` and `isPrerelease` are false, and `/releases/latest` answers `v0.3.0`.
- CI: run [52113819150](https://github.com/buvis/agent-skills/actions/runs/52113819150) completed with success on `6cbff91e913a60593c4d5c2507f0c76d0865caa6`, the head of `origin/master` at that time. That head is the tagged commit plus one commit of project records.
- Notes: `docs/dev/tmp/00203-v0.3.0-release-notes.md`, from `v0.3.0:CHANGELOG.md`, section `[0.3.0] - 2026-12-27`. SHA-256 `8a049fb9236594bfd142d9a6de2f0b88593b8dc113d827f382f1efacdf0615bb`. The live release body is identical to the file.
- N0 (bullets in CHANGELOG.md before and after the cut): 385. The `[0.3.0]` section holds 194 of them.

## Success Criteria

- Every Phase 0 acceptance command holds on the finished tree, and the full gate passes: `uv run python scripts/gate.py` ends with `FAIL 0`.
- After the operator's go, the Phase 1 acceptance commands hold; until then the PRD reports itself as waiting for the operator's go.
