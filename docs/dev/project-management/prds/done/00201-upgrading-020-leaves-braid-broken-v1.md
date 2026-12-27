---
design: skip
model_tier_rationale: docs-only note in CHANGELOG.md and README.md with the exact text given below; the retirement guard tests fail loudly on any forbidden string.
---
# Upgrading 0.2.0 by the new README leaves braid broken

Source: agoge run 2026-12-06, finding 2 of 34 (HIGH, verified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-06.

## Problem

Commit 2e2fe36 (the breaking braid change) removed the bundled braid package. Version 0.2.0 told users to install braid from this checkout with `uv tool install --editable .`, which installs a uv tool named agent-skills-braid whose `braid` entry point imports a module that no longer exists. A 0.2.0 user who pulls master gets `ModuleNotFoundError` from `braid`. The new install step, `uv tool install buvis-gems`, then fails with `Executable already exists: braid` (rc 2). No document tells the user to uninstall the old tool, to move the old `sources.d` files into the buvis-gems config, or that the 0.2.0 environment variables and `--config-root` no longer work.

If unchanged, every 0.2.0 user who pulls master loses braid and has no path forward. PRD 00203 cuts 0.3.0 only after this note lands, because a release without it ships the trap.

## Solution

Write a migration note. The full steps go in CHANGELOG.md, nested under the existing braid entry in `[Unreleased]` / `### Removed`. README.md gets one pointer sentence at the top of `## Install`.

The split is forced: `tests/test_retire_bundled_braid.py` fails when README.md (or any tracked file except CHANGELOG.md and `docs/dev/`) names the old package, module, launcher, config directory, `sources.d`, `--config-root` or the old config variable. CHANGELOG.md is exempt, so the commands live there.

Every fact in the note comes from this repository:

- `git show v0.2.0:pyproject.toml`: project name agent-skills-braid, script `braid`. The v0.2.0 README installed it with `uv tool install --editable .`.
- `git show v0.2.0:README.md`: sources are files under `~/.config/agent-skills/sources.d/` (one path per line, `#` comments); `.braidignore` is also loaded from that config directory; `--config-root` overrides that directory ahead of AGENT_SKILLS_CONFIG; AGENTS_ROOT, CLAUDE_ROOT and KIRO_ROOT override the roots.
- Current README.md: sources are the `sources` list in `~/.config/buvis/buvis-braid.yaml`, machine-only sources go in `~/.local/.config/buvis/buvis-braid.yaml`, and extra `.braidignore` files are listed under `policies` in that file.
- `docs/dev/project-management/prds/done/00159-retire-bundled-braid-v1.md`: its eligibility gate required that the buvis-gems `braid --help` does not list `--config-root`.

The note does not name the new variable spellings. They live in buvis-gems, which this repository cannot verify, so the note points at `braid --help`.

Leave the existing braid bullet line byte-identical (`test_changelog_records_the_removal` matches the whole line) and insert these three nested lines directly below it:

```markdown
  - Upgrading from 0.2.0: after you pull, the old `braid` fails with `ModuleNotFoundError: No module named 'agent_skills_braid.cli'`, and `uv tool install buvis-gems` fails with `Executable already exists: braid`. Run `uv tool uninstall agent-skills-braid` first, then `uv tool install buvis-gems`.
  - Move every source path from the files in `~/.config/agent-skills/sources.d/` (or `$AGENT_SKILLS_CONFIG/sources.d/`) to the `sources:` list in `~/.config/buvis/buvis-braid.yaml`. Add the path of this checkout too: 0.2.0 used it without an entry. Machine-only sources go in `~/.local/.config/buvis/buvis-braid.yaml` under `sources+:`; a plain `sources:` there replaces the shared list, and `braid` then removes the shared skills. Add the path of a `.braidignore` from the old config directory under `policies:` in `~/.config/buvis/buvis-braid.yaml`, or under `policies+:` in the machine-only file.
  - The new braid has no `--config-root` and does not read `AGENT_SKILLS_CONFIG`. The 0.2.0 variables `AGENTS_ROOT`, `CLAUDE_ROOT` and `KIRO_ROOT` are renamed; `braid --help` names the variables it reads. Run `braid --check` to confirm the move.
```

Amended 2026-12-27 after the review: the first text of the second line named only the plain `sources:` and `policies:` keys. The buvis-gems loader replaces a list on a plain key and appends only on `sources+:` and `policies+:`, so a user with shared and machine-only sources lost the shared skills. The line also missed that 0.2.0 used its own checkout as a source without an entry. README.md gets one more sentence with the same key rule after its sources sentence.

Insert this sentence as the first paragraph under `## Install` in README.md, followed by one blank line, so it sits above the sentence that starts `If ~/.config/buvis/buvis-braid.yaml already exists`:

```markdown
If braid came from this repository (0.2.0 or earlier), first follow the upgrade steps under the braid entry in CHANGELOG.md. Without them, `braid` fails with `ModuleNotFoundError` and `uv tool install buvis-gems` fails with `Executable already exists: braid`.
```

## Requirements

### Must have

- CHANGELOG.md carries the three nested lines above, directly below the unchanged braid entry under `[Unreleased]` / `### Removed`.
- README.md carries the pointer sentence as the first paragraph of `## Install`, above the existing install sentence, install block and docs sentence, whose order is unchanged.
- `uv run pytest tests/test_retire_bundled_braid.py` passes with that test file unchanged.
- No separate CHANGELOG entry: the note is itself the change, and it is documentation.

### Nice to have

- None.

## Implementation

### Module: upgrade note
- **Location**: `CHANGELOG.md`, `README.md`, `docs/dev/tmp/00201-braid-help.txt` (scratch output of the premise check, gitignored)
- **Responsibility**: tell a 0.2.0 user how to move from the bundled braid to buvis-gems braid.
- **Exports**: none
- **Risk**: the note relies on reading; a user who skips it still meets the error, but the error text in the README pointer makes the note findable. The README pointer must not name any string the retirement guard forbids, or `test_no_tracked_file_mentions_the_old_braid` and the README tests fail. If buvis-gems braid still reads one of the old variable names, the "renamed" clause is wrong; the premise task below catches that.

### Dependencies
- upgrade note: No dependencies (foundation)

## Test Strategy

The regression check is the `rg` acceptance commands below plus `uv run pytest tests/test_retire_bundled_braid.py`, which proves the README pointer adds no forbidden string. Every `rg` command matches nothing on the unmodified files (checked 2026-12-10 at 7f7e126).

The finding's evidence, verbatim:

```
In a scratch clone at v0.2.0, the editable install worked and `braid --version` printed `0.2.0`. After checking out HEAD: `ModuleNotFoundError: No module named 'agent_skills_braid.cli'`. Then `uv tool install buvis-gems` gave `error: Executable already exists: braid` (rc 2). No document mentions uninstalling the old tool, moving `sources.d`, or the `AGENTS_ROOT`/`CLAUDE_ROOT` and `--config-root` changes.
```

## Tasks

### Phase 0: Fix
- [ ] Confirm the premise: run `braid --help > docs/dev/tmp/00201-braid-help.txt` (the buvis-gems braid on PATH), then check that the help names none of the old spellings. If the second command matches a name, drop that name from the "renamed" or "does not read" clause in the CHANGELOG text and report it in the task notes (no deps) - Acceptance: `braid --help` exits 0; `rg -n -w -e AGENTS_ROOT -e CLAUDE_ROOT -e KIRO_ROOT -e AGENT_SKILLS_CONFIG -e config-root docs/dev/tmp/00201-braid-help.txt` exits 1.
- [ ] Insert the three nested lines from the Solution directly below the braid entry in `[Unreleased]` / `### Removed` of CHANGELOG.md, leaving the entry line itself unchanged (depends on: previous task) - Acceptance: `rg -n -F "uv tool uninstall agent-skills-braid" CHANGELOG.md` matches one line; `rg -n -F "Upgrading from 0.2.0" CHANGELOG.md` matches one line, whose number is one more than the line `rg -n -F "install braid from buvis-gems" CHANGELOG.md` prints; `rg -n -F "names the variables it reads" CHANGELOG.md` matches one line; `uv run pytest tests/test_retire_bundled_braid.py` passes.
- [ ] Insert the pointer sentence from the Solution as the first paragraph under `## Install` in README.md (depends on: previous task) - Acceptance: `rg -n -F "first follow the upgrade steps under the braid entry in CHANGELOG.md" README.md` matches one line, whose number is smaller than the line `rg -n -F "If ~/.config/buvis/buvis-braid.yaml already exists" README.md` prints; `uv run pytest tests/test_retire_bundled_braid.py` passes.

## Success Criteria

- Every acceptance command above holds on the finished tree.
- The full gate passes: `uv run python scripts/gate.py` ends with `FAIL 0`.
