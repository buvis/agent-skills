---
design: skip
model_tier_rationale: docs-only, one sentence given verbatim and checked by rg
---
# sweep's --out limit is undocumented

Source: agoge run 2026-12-06, finding 24 of 34 (LOW, verified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`skills/sweep-fix/scripts/sweep.py` refuses an `--out` that resolves outside
the `--cwd` directory: `_resolve_report_path` prints a one-line error naming
both paths and exits 1 before any repo is scanned. `skills/sweep-fix/SKILL.md`
shows `[--out PATH]` in the usage block and says nothing about that limit. A
user who points `--out` at a scratch directory finds out only by failing. The
error message is clear, so the cost is one wasted run.

## Solution

Add one sentence to `skills/sweep-fix/SKILL.md`, as its own paragraph right
after the usage code block in "### 2. Sweep (deterministic)" and before the
paragraph that starts "`--deadline N` is a wall-clock budget":

```
`--out PATH` must resolve inside the `--cwd` directory (a relative path is read from `--cwd`); any other path makes `sweep.py` exit 1 with an `outside the --cwd repo` line on stderr before it scans anything, and no report is written.
```

The sentence says "directory", not "repo", because `_resolve_report_path`
compares against the resolved `--cwd` path itself, not its git root. The
quoted fragment `outside the --cwd repo` is the text the script prints, so a
reader can match the doc to the error. No code changes.

## Requirements

### Must have

- `skills/sweep-fix/SKILL.md` holds the sentence above, once, in the place
  named.
- The skill validator still passes on `skills/sweep-fix`.
- No CHANGELOG.md entry: this is a `docs` change, which the changelog policy
  exempts.

### Nice to have

- None.

## Implementation

### Module: sweep-fix instructions

- **Location**: `skills/sweep-fix/SKILL.md`
- **Responsibility**: tell the user where `--out` may point before the first run.
- **Exports**: none.
- **Risk**: none in code. PRD 00212 (finding 23) adds a different sentence to
  another paragraph of the same file; the two edits do not overlap and either
  can land first.

### Dependencies

- sweep-fix instructions: No dependencies (foundation).

## Test Strategy

The regression check is an rg against SKILL.md: before the edit it prints
nothing, after it prints the one line. The validator guards the file's
frontmatter and bash blocks.

The finding's evidence, verbatim (`<S>` is the agoge scratch root):

```
`--out <S>/sw/a.md` gave `outside the --cwd repo` rc 1. SKILL.md line 42 is the only mention.
```

## Tasks

### Phase 0: Fix

- [ ] Add the sentence to `skills/sweep-fix/SKILL.md` in the place named - Acceptance: `rg -F "must resolve inside the" skills/sweep-fix/SKILL.md` prints nothing before the edit and exactly one line after it, and `rg -F "outside the --cwd repo" skills/sweep-fix/SKILL.md` prints exactly one line.

## Success Criteria

- `rg -c -F "must resolve inside the" skills/sweep-fix/SKILL.md` prints 1.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/sweep-fix` passes.
- The full gate `uv run python scripts/gate.py` passes.
