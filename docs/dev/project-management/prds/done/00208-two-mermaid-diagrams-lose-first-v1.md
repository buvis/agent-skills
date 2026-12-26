---
design: skip
default_model: sonnet
model_tier_rationale: one naming rule with worked examples and exact doc lines; every check is a named test or an rg count that fails loudly
---
# Two Mermaid diagrams under one heading lose the first

Source: agoge run 2026-12-06, finding 14 of 34 (MEDIUM, mocked, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`extract_mermaid_blocks` in `skills/publish-confluence-docs/scripts/mermaid_to_png.py:19-31` names each diagram after the nearest heading above it. Two blocks under one heading get the same name, so `render` in `skills/publish-confluence-docs/scripts/mermaid_to_png.py:33-49` writes the same `.mmd` and `.png` file twice. The second diagram overwrites the first, and the run still prints `OK` twice and exits 0.

If unchanged, a published Confluence page silently misses a diagram. That is likely for any page with several diagrams in one section.

## Solution

Suffix duplicate names with `_2`, `_3`, and so on. The first occurrence keeps its current name.

In `extract_mermaid_blocks`, after the name is sanitized, make it unique within the run:

- Two names are the same when they are equal after lowercasing. The default macOS and Windows file systems ignore case, so `Flow.png` and `flow.png` are one file there.
- If the name is not taken, keep it unchanged.
- If it is taken, append `_N` with the smallest N from 2 upward whose result is not taken.
- Record each final name as taken. Blocks are processed in document order.

Worked examples (heading text, then the names produced, one block per heading unless stated):

| Input | Names |
|---|---|
| `## Flow` with three blocks | Flow, Flow_2, Flow_3 |
| `## Flow`, `## Flow`, `## Flow 2` | Flow, Flow_2, Flow_2_2 |
| `## Flow`, `## flow` | Flow, flow_2 |
| `## One`, `## Two` | One, Two |
| two blocks and no heading | diagram_1, diagram_2 (unchanged) |

`render`, the CLI and the exit codes stay as they are.

Replace the last paragraph of the module docstring (`Output files are named based on the heading preceding each mermaid block, or diagram_1.png, diagram_2.png if no heading found.`) with:

```
Output files are named based on the heading preceding each mermaid block,
or diagram_1.png, diagram_2.png if no heading found. A name already used in
the run (compared ignoring case) gets _2, _3, ... appended; the first block
keeps the plain name.
```

Add this bullet at the end of `## Notes` in `skills/publish-confluence-docs/SKILL.md`:

```
- `mermaid_to_png.py` names each PNG after the heading above its block; a repeated name (ignoring case) gets `_2`, `_3`, ... appended, so embed those names too
```

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `mermaid_to_png.py` names a second diagram under the same heading `<heading>_2.png` (then `_3`, ...), instead of overwriting the first.
```

## Requirements

### Must have
- A file with two Mermaid blocks under `## Flow` renders "Flow.png" and "Flow_2.png"; "Flow.mmd" holds the first diagram and "Flow_2.mmd" the second.
- Every row of the worked-examples table holds for the names `extract_mermaid_blocks` returns.
- The docstring and the SKILL.md Notes bullet above are in place.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: mermaid naming
- **Location**: `skills/publish-confluence-docs/scripts/mermaid_to_png.py`, `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`, `skills/publish-confluence-docs/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Give every diagram in one run its own output file.
- **Exports**: `extract_mermaid_blocks` keeps its signature and its list of (name, source) pairs.
- New symbols: `test_two_blocks_under_one_heading_render_two_files`, `test_duplicate_names_get_numbered_suffixes`, `test_case_variant_names_count_as_duplicates`
- **Risk**: A page that already holds an attachment from a repeated heading keeps it; the newly suffixed PNGs upload as new attachments, and the old one can stay orphaned on the page. A heading that sanitizes to an empty name still yields `.png`; that is out of scope here.

### Dependencies
- mermaid naming: No dependencies (foundation)

## Test Strategy

The regression check is `test_two_blocks_under_one_heading_render_two_files`. It reproduces the finding through `main` with the renderer call faked (the fake writes the `-o` file, as `MermaidTests` already does), and it fails on the current code because "Flow_2.png" is never written. `test_duplicate_names_get_numbered_suffixes` and `test_case_variant_names_count_as_duplicates` pin the worked-examples table.

The finding's evidence is **mocked**: an `npx` shim stood in for Mermaid CLI. A real render needs the skill's `npm install`, Node 22.13 or newer and Chromium; run `mermaid_to_png.py` on a two-block file there and check that two PNGs appear. That is not part of the test gate (see finding 34 of the same report).

The finding's evidence, verbatim:

```
**Evidence (mocked, `npx` shim):** `## Flow` with two blocks gave `OK: .../Flow.png` twice and rc 0. `Flow.mmd` held only the second diagram.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_two_blocks_under_one_heading_render_two_files`, `test_duplicate_names_get_numbered_suffixes` and `test_case_variant_names_count_as_duplicates` to `MermaidTests` in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`; watch them fail. The first writes a Markdown file with `## Flow` followed by two Mermaid blocks, "graph TD; A-->B" then "graph TD; C-->D", runs `main` with the faked renderer and a temp output dir, and asserts it returns 0, "Flow.png" and "Flow_2.png" exist, and "Flow.mmd" and "Flow_2.mmd" hold the first and second diagram. The second and third call `extract_mermaid_blocks` on temp files and assert the names of each table row in Solution, as subtests - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "two_blocks_under_one_heading or duplicate_names_get_numbered or case_variant_names"` fails on the unmodified code.
- [ ] Add the unique-name rule to `extract_mermaid_blocks` and replace the docstring paragraph, as in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "two_blocks_under_one_heading or duplicate_names_get_numbered or case_variant_names or MermaidTests"` passes, and `rg -c "compared ignoring case" skills/publish-confluence-docs/scripts/mermaid_to_png.py` prints 1.
- [ ] Add the SKILL.md Notes bullet in Solution (depends on: previous task) - Acceptance: `rg -c "a repeated name \(ignoring case\)" skills/publish-confluence-docs/SKILL.md` prints 1, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs` exits 0.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "names a second diagram under the same heading" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run pytest skills/publish-confluence-docs/tests -k "two_blocks_under_one_heading or duplicate_names_get_numbered or case_variant_names"` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs` exits 0.
- The project's full test gate passes: `uv run python scripts/gate.py`.
