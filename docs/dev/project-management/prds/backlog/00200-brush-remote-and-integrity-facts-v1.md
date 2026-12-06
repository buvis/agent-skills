---
design: skip
default_model: sonnet
model_tier_rationale: fact shapes, commands and doc lines are given exactly; every fact has a named test; no new AUTO action, so no destructive blast radius
---

# Brush: integrity, remote branch, tag and history-secret facts

Source: conversation of 2026-12-06 (gap review of the `brush` skill). No discovery doc: the scope came complete from that review.

## Overview

### Problem Statement

`brush` cleans the local side of a repo well, but it cannot see four things:

1. Repo corruption. It never runs `git fsck`, so it can delete refs in a broken repo.
2. Dead remote branches. The report template shows a `remote-delete` MANUAL item, but `skills/brush/scripts/collect_facts.py` collects no remote branch facts, so the item is never produced from evidence.
3. Tags. Nothing reports a local tag that was never pushed, or a tag that points elsewhere on `origin`.
4. Secrets in history. The `SECRETS` patterns match only file names of untracked paths. A key committed and later deleted stays in history and brush never says so.

All four are read-only facts. They become report items only: MANUAL items or one new guard. This PRD adds no AUTO action and no ASK action.

### Target Users

The repo owner who runs `/brush` and reads `docs/dev/project-management/audit-results/brush-report.md`.

### Success Metrics

- The tests named in Phases 0-1 pass: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k "integrity or remote_branches or tags or history_secrets or fast_mode_skips"`.
- `uv run python scripts/gate.py` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` passes.

## Functional Decomposition

### Capability: Read-only facts

New keys in the JSON that `collect_facts.py` prints. Each runs through the existing `sections` loop in `main()`, so a raised `RuntimeError`, `ValueError` or `subprocess.SubprocessError` becomes a `warnings` entry and a `null` fact.

#### Feature: integrity
- **Description**: Repo integrity from `git fsck`.
- **Inputs**: repo root. Full mode only: the key is absent under `--fast`.
- **Outputs**: `{"ok": bool, "errors": [str]}`. `errors` holds at most 20 non-empty lines of fsck stdout plus stderr.
- **Behavior**: Run `git -C <root> fsck --no-dangling --no-progress` through `subprocess.run` with a new constant `FSCK_TIMEOUT = 300`. `ok` is `returncode == 0`. A nonzero exit is a fact, not an error, so it never raises for that.

#### Feature: remote_branches
- **Description**: Branches on `origin` and whether the default branch contains them.
- **Inputs**: repo root, default branch name.
- **Outputs**: a list, at most 200 entries, of `{"name": "origin/x", "branch": "x", "sha": "<short>", "age_days": int, "merged": bool}`. An empty list when there is no `origin` remote.
- **Behavior**: `git for-each-ref refs/remotes/origin --format=%(refname:short)|%(objectname:short)|%(committerdate:unix)`. Skip `origin/HEAD`, the bare `origin` symref line, and `origin/<default>`. `merged` is `git merge-base --is-ancestor <sha> <base>` exit 0, where `<base>` is `origin/<default>` when that ref exists, else `<default>`. Runs in both modes.

#### Feature: tags
- **Description**: Local tags that `origin` lacks or holds at another object.
- **Inputs**: repo root.
- **Outputs**: `{"remote": "origin" | null, "local_only": [str], "differs": [str]}`, both lists sorted by name.
- **Behavior**: When `git remote` does not list `origin`, return `{"remote": null, "local_only": [], "differs": []}`. Else read local tags with `git for-each-ref refs/tags --format=%(refname:strip=2)|%(objectname)` and remote tags with `git ls-remote --tags origin` (lines `<sha>\trefs/tags/<name>`; ignore names that end in `^{}`). A local name absent on the remote goes to `local_only`. A name on both with a different object id goes to `differs`. An `ls-remote` failure raises through `git_out`, so it becomes a warning and a `null` fact. Runs in both modes.

#### Feature: history_secrets
- **Description**: A history secret scan, when `gitleaks` is installed.
- **Inputs**: repo root. Full mode only: the key is absent under `--fast`.
- **Outputs**: `{"tool": "gitleaks" | null, "count": int | null, "findings": [{"rule": str, "file": str, "commit": str, "line": int}]}`. At most 50 findings, `commit` cut to 12 characters. When `shutil.which("gitleaks")` is `None`: `{"tool": null, "count": null, "findings": []}`.
- **Behavior**: Make a temp file with `tempfile.mkstemp(suffix=".json")`. Run `gitleaks git --no-banner --redact --exit-code 0 --report-format json --report-path <tmp> <root>` with timeout 300. A nonzero exit raises `RuntimeError` with the first 200 characters of stderr. Read the JSON list, map the gitleaks report keys "RuleID", "File", "Commit", "StartLine" to the output keys, and copy no other field, so no secret or match text ever reaches the facts. Delete the temp file in a `finally`. The gitleaks key names and flags come from the gitleaks 8 docs, not from a local install, so the tests use a fake `gitleaks` script.

### Capability: Rules and report

#### Feature: hygiene rules for the new facts
- **Description**: Turn each fact into MANUAL items or a guard.
- **Inputs**: the four facts.
- **Outputs**: rule lines in `skills/brush/references/hygiene-rules.md`.
- **Behavior**: `integrity.ok == false` blocks every branch deletion and worktree removal, AUTO and ASK, and goes at the top of the report. A merged remote branch becomes a `remote-delete` MANUAL item unless its branch has an open PR or `open_prs` is null. Each `local_only` tag becomes a `tag-push` MANUAL item. Each `differs` tag becomes a `tag-diverged` MANUAL item. A nonzero `history_secrets.count` becomes one `secret-history` MANUAL item, first in section 3. `history_secrets.tool == null` is a section 5 skip line.

#### Feature: report template and skill text
- **Description**: Show the new items and narrow the non-goals.
- **Inputs**: the rules above.
- **Outputs**: edits to `skills/brush/references/report-template.md` and `skills/brush/SKILL.md`, and a CHANGELOG entry.
- **Behavior**: See Phase 1 for the exact text.

## Structural Decomposition

### Repository Structure

```
skills/brush/
├── SKILL.md                         # Non-goals line
├── references/
│   ├── hygiene-rules.md             # Maps to: hygiene rules for the new facts
│   └── report-template.md           # Maps to: report template and skill text
└── scripts/
    ├── collect_facts.py             # Maps to: Read-only facts
    └── test_brush_scripts.py        # tests for the four facts
CHANGELOG.md                         # Added entry
```

### Module: facts
- **Maps to capability**: Read-only facts
- **Location**: `skills/brush/scripts/collect_facts.py`, tests in `skills/brush/scripts/test_brush_scripts.py`
- **Responsibility**: Collect the four facts, read-only.
- **Exports**:
  - `gather_integrity(root)` - the integrity fact
  - `gather_remote_branches(root, default)` - the remote_branches fact
  - `gather_tags(root)` - the tags fact
  - `gather_history_secrets(root)` - the history_secrets fact
- New symbols: `gather_integrity`, `gather_remote_branches`, `gather_tags`, `gather_history_secrets`, `FSCK_TIMEOUT`, `remote_branches`, `local_only`, `history_secrets`, `history_secrets.count`, `test_integrity_is_ok_on_a_healthy_repo`, `test_integrity_reports_errors_for_a_missing_object`, `test_remote_branches_marks_a_merged_branch_merged`, `test_remote_branches_marks_an_unmerged_branch_unmerged`, `test_remote_branches_skips_head_and_the_default_branch`, `test_remote_branches_is_empty_without_origin`, `test_tags_reports_a_local_only_tag`, `test_tags_reports_a_tag_that_differs_on_origin`, `test_tags_reports_no_remote_without_origin`, `test_history_secrets_reports_no_tool_when_gitleaks_is_missing`, `test_history_secrets_maps_findings_and_drops_secret_values`, `test_history_secrets_raises_when_gitleaks_fails`, `test_fast_mode_skips_integrity_and_history_secrets`

### Module: rules
- **Maps to capability**: Rules and report
- **Location**: `skills/brush/references/hygiene-rules.md`, `skills/brush/references/report-template.md`, `skills/brush/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Say what brush does with each fact.
- **Exports**: none (prose read by the model).

## Dependency Graph

### Foundation Layer (Phase 0)
No dependencies - built first.

- **facts**: the four JSON keys.

### Core Layer (Phase 1)
- **rules**: Depends on [facts]

### Integration Layer (Phase 2)
None. Phase 1 is the last phase.

## Implementation Phases

### Phase 0: Foundation
**Goal**: `collect_facts.py` prints the four new keys.

**Tasks**:
- [ ] Add `FSCK_TIMEOUT = 300` and `gather_integrity(root)` per the integrity Feature; register `"integrity"` in `sections` only when `args.fast` is false (no deps) - Acceptance: `test_integrity_is_ok_on_a_healthy_repo` and `test_integrity_reports_errors_for_a_missing_object` pass. The second test deletes the loose object file of a committed blob under `.git/objects/` and asserts `ok` is false and `errors` is not empty.
- [ ] Add `gather_remote_branches(root, default)` per its Feature; register `"remote_branches"` in both modes (no deps) - Acceptance: `test_remote_branches_marks_a_merged_branch_merged`, `test_remote_branches_marks_an_unmerged_branch_unmerged`, `test_remote_branches_skips_head_and_the_default_branch` and `test_remote_branches_is_empty_without_origin` pass. The fixtures push to a bare repo made with `git init --bare` in `tmp_path`, added as `origin`.
- [ ] Add `gather_tags(root)` per its Feature; register `"tags"` in both modes (no deps) - Acceptance: `test_tags_reports_a_local_only_tag`, `test_tags_reports_a_tag_that_differs_on_origin` (push tag `v1`, then `git tag -f v1` at a new commit locally) and `test_tags_reports_no_remote_without_origin` pass.
- [ ] Add `gather_history_secrets(root)` per its Feature; register `"history_secrets"` in `sections` only when `args.fast` is false (no deps) - Acceptance: `test_history_secrets_reports_no_tool_when_gitleaks_is_missing` (monkeypatch `cf.shutil.which` to return `None`), `test_history_secrets_maps_findings_and_drops_secret_values` (a fake `gitleaks` script on `PATH` writes a report whose entries carry `Secret` and `Match` values; the test asserts those values are absent from `json.dumps` of the result and the four keys are mapped), and `test_history_secrets_raises_when_gitleaks_fails` (fake script exits 2) pass.
- [ ] Update the `--fast` help text to `skip squash probes, greps, size, dirty, fsck and history-secret scans` (no deps) - Acceptance: `test_fast_mode_skips_integrity_and_history_secrets` passes: `_collect` (which passes `--fast`) returns JSON with neither `integrity` nor `history_secrets` key, and with `remote_branches` and `tags` keys.

**Exit Criteria**: `uv run pytest skills/brush/scripts/test_brush_scripts.py` passes.

### Phase 1: Core
**Goal**: brush acts on the facts through MANUAL items and one guard.

**Tasks**:
- [ ] In `skills/brush/references/hygiene-rules.md`, add this bullet to `## Guards`: `- Integrity: facts \`integrity.ok\` false blocks every branch deletion and worktree removal, AUTO and ASK; put the fsck errors at the top of the report as MANUAL (repo-integrity) with cmd \`git fsck --full\`.` Add these bullets to `## MANUAL`: `- Merged remote branches (facts \`remote_branches\`, \`merged\` true): one MANUAL (remote-delete) item each, cmd \`git push origin --delete <branch>\`; skip a branch with an open PR, and skip all when \`open_prs\` is null.`, `- Local-only tags (facts \`tags.local_only\`): MANUAL (tag-push), cmd \`git push origin <tag>\`. Tags in \`tags.differs\`: MANUAL (tag-diverged), investigate; never force-push a tag.` and `- History secrets (facts \`history_secrets.count\` > 0): one MANUAL (secret-history) item, first in section 3, listing rule, file and commit per finding, never a value; rotate any live secret first, history rewrite is the human's. \`history_secrets.tool\` null: note "gitleaks not installed, history scan skipped" in section 5.` (depends on: Phase 0) - Acceptance: `rg -c "remote_branches|tags.local_only|tags.differs|history_secrets|integrity.ok" skills/brush/references/hygiene-rules.md` prints 5 or more.
- [ ] In `skills/brush/references/report-template.md`, add after the `MANUAL BR-6` example line: `- MANUAL BR-7 (tag-push) tag \`v1.2.0\` exists only locally - you run: \`git push origin v1.2.0\`` and `- MANUAL BR-8 (secret-history) 2 gitleaks findings: generic-api-key in \`config/old.yml\` @ \`abc123def456\` - rotate first; rewriting history is yours`. Replace the line `MANUAL items carry no checkbox and start with \`MANUAL\`.` with `MANUAL items carry no checkbox and start with \`MANUAL\`. MANUAL kinds: remote-delete, repo-size, repo-integrity, tag-push, tag-diverged, secret-history.` (depends on: Phase 0) - Acceptance: `rg -c "tag-push|secret-history|repo-integrity" skills/brush/references/report-template.md` prints 3 or more.
- [ ] In `skills/brush/SKILL.md`, replace the Non-goals body `Remote branch/tag lifecycle, history rewriting, secret scanning depth, CI config, cross-repo sweeps (run brush per repo).` with `Acting on remote branches and tags (brush reports them as MANUAL items, never pushes or deletes), history rewriting, secret remediation, CI config, cross-repo sweeps (run brush per repo).` (depends on: Phase 0) - Acceptance: `rg -c "never pushes or deletes" skills/brush/SKILL.md` prints 1, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exits 0.
- [ ] Add under `## [Unreleased]` → `### Added` in `CHANGELOG.md`: `- **brush**: reports repo corruption (\`git fsck\`), merged branches on \`origin\`, tags missing or different on \`origin\`, and gitleaks history findings, as manual report items; a failed fsck blocks branch and worktree deletion.` (depends on: Phase 0) - Acceptance: `rg -c "brush\*\*: reports repo corruption" CHANGELOG.md` prints 1.

**Exit Criteria**: `uv run python scripts/gate.py` passes, `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exits 0.

## Test Strategy

### Critical Scenarios
- **Happy path**: healthy repo with `origin`, one merged pushed branch, one local-only tag → Expected: `integrity.ok` true, the branch has `merged` true, the tag is in `local_only`.
- **Edge case**: repo with no remote → Expected: `remote_branches` is `[]`, `tags.remote` is null, no warning.
- **Edge case**: `--fast` → Expected: no `integrity` and no `history_secrets` key.
- **Error case**: missing object → Expected: `integrity.ok` false with errors; the guard blocks deletions.
- **Error case**: gitleaks exits nonzero → Expected: a `history_secrets:` warning and a null fact, never an empty finding list.
- **Security case**: gitleaks report carries secret values → Expected: no value reaches the JSON.

## Risks

- **gitleaks CLI drift**: the `git` subcommand exists from gitleaks 8.19; an older binary exits nonzero. That becomes a visible warning and a null fact, never a silent "clean". gitleaks is not installed on the build machine, so tests use a fake script.
- **fsck time on big repos**: full mode only, 300 s cap; a timeout becomes a warning.
- **ls-remote needs the network**: a failure is a warning and a null `tags` fact. Phase 2 of brush already fetches, so the network is expected.
- **Stale preflight facts**: `remote_branches` is fetch-dependent. The existing Phase-2 order already re-runs collect_facts after `git fetch --prune`.
