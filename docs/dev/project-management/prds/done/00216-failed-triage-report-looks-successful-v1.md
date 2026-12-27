---
design: skip
default_model: sonnet
model_tier_rationale: One pure renderer change with exact report text; every check is a string assertion that fails loudly.
---
# A failed distil-memory triage saves a report that looks successful

Source: agoge run 2026-12-06, finding 16 of 34 (MEDIUM, mocked, lane heidi), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

When the judge model call fails, `funnel.py` exits 1 and prints the error to stderr, but the report it saves never mentions the error. `_run_triage` (skills/distil-memory/scripts/funnel.py:286-323) returns the error message, and `_report_outcome` (skills/distil-memory/scripts/funnel.py:519-550) prints it to stderr only. `render_yield` (skills/distil-memory/scripts/funnel.py:241-283) never sees it: it renders `survivors: n/a` and the normal "How to proceed" text, so the saved file matches a dry-run report line for line. The same happens when every judge reply is unclassified, which also sets the triage error.

If unchanged: a later reader of the saved file cannot tell a failed run from a dry run. This matters when the report is the only artifact a reader keeps.

## Solution

`render_yield` takes a new keyword argument `triage_error` (a string or `None`, default `None`). `_report_outcome` passes the triage error it already holds, so the printed report and the saved file are the same text.

When `triage_error` is not `None`:

1. A line `triage_error: <text>` goes directly after the `unclassified:` line. `<text>` is the message on one line:
   - every run of whitespace (newlines included) becomes one space, and leading and trailing whitespace is stripped;
   - every occurrence of the operator's home directory path is replaced by `~`, because the report lands in a public repository;
   - a result longer than 500 characters keeps its first 497 characters followed by `...`.
2. The closing `How to proceed:` paragraph is replaced by exactly this line:
   `Triage failed: the judge gave no usable answers, so this report holds no judged survivors. Do not promote anything from it. Fix the triage_error above and rerun funnel.py.`

When `triage_error` is `None` (a dry run or a triage that answered), the report is unchanged, byte for byte.

The exit code stays 1 for a failed triage, the stderr message stays as it is, and the report is still written.

## Requirements

### Must have
- A run whose judge call fails (non-zero exit, missing binary, or timeout) saves a report that holds a `triage_error:` line and the failure note, and no `How to proceed:` line. It exits 1.
- A run where every judge reply is unclassified saves the same two markers, with the `triage failed: none of the N judge replies was ...` text on the `triage_error:` line.
- A dry run and a successful run render exactly as before.
- The `triage_error:` text is one line, holds no home directory path, and is at most 500 characters.
- The existing tests that build the expected report for a failed judge call pass the matching `triage_error` to `render_yield`. Their contract changes by design: `test_main_prints_known_counts_and_survivors_n_a_and_writes_stderr_and_returns_nonzero_when_judge_fails` and `test_main_never_leaks_transcript_slice_text_to_stderr_when_claude_cli_times_out`.
- `skills/distil-memory/SKILL.md`, section "Yield report", describes the `triage_error:` line and the failure note.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **distil-memory**: a `funnel.py` run whose triage failed now says so in the saved report: a `triage_error:` line names the error, and a failure note replaces "How to proceed", so the file no longer reads like a dry run.
  ```

### Nice to have
- None.

## Implementation

### Module: funnel report
- **Location**: `skills/distil-memory/scripts/funnel.py`, `skills/distil-memory/scripts/test_funnel_report.py`, `skills/distil-memory/scripts/test_funnel_main.py`, `skills/distil-memory/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Make a saved yield report state that its triage failed, and why.
- **Exports**: `render_yield` gains the keyword argument `triage_error`.
- New symbols: `triage_error`, `test_render_yield_states_the_triage_error_and_replaces_how_to_proceed_when_triage_failed`, `test_render_yield_folds_a_multiline_triage_error_onto_one_line_without_the_home_path`, `test_render_yield_cuts_a_long_triage_error_to_500_characters`, `test_main_saved_report_names_the_triage_error_when_the_judge_call_fails`, `test_main_saved_report_names_the_triage_error_when_every_reply_is_unclassified`
- **Risk**: The error text now lands in a repository file. The home path is masked and the timeout message already carries no command line, but any other secret that the `claude` CLI prints on stderr would reach the report too. A reader that expects the last line to start with `How to proceed:` sees the failure note instead on failed runs.

### Dependencies
- funnel report: No dependencies (foundation)

## Test Strategy

In `skills/distil-memory/scripts/test_funnel_report.py`, call `render_yield` with a triage error and assert the exact `triage_error:` line, its position after `unclassified:`, the exact failure note as the last line, and no `How to proceed:` line. Feed a message with newlines and the value of the home directory to check folding and masking, and a 600-character message to check the cut. In `skills/distil-memory/scripts/test_funnel_main.py`, drive `main` with the existing `_fail_with_runtime_error` stand-in and with all-unclassified replies, then read the saved `distil-memory-*.md` under the test's audit-results directory and assert both markers and exit code 1.

The finding's evidence, verbatim. It is **mocked**: a `claude` shim stood in for the CLI. The real check is a run on a machine whose `claude` CLI rejects a flag or fails to authenticate.

```
Evidence (mocked, `claude` shim): stderr showed `error: unknown option --tools` and rc 1. The saved `distil-memory-*.md` matched a dry-run report line for line.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_render_yield_states_the_triage_error_and_replaces_how_to_proceed_when_triage_failed`, `test_render_yield_folds_a_multiline_triage_error_onto_one_line_without_the_home_path` and `test_render_yield_cuts_a_long_triage_error_to_500_characters`; watch them fail - Acceptance: `uv run pytest skills/distil-memory/scripts/test_funnel_report.py -k triage_error` fails on the unmodified code.
- [ ] Add the `triage_error` keyword argument to `render_yield` with the line, the folding, the masking, the cut and the failure note (depends on: previous task) - Acceptance: `uv run pytest skills/distil-memory/scripts/test_funnel_report.py` passes.
- [ ] Add `test_main_saved_report_names_the_triage_error_when_the_judge_call_fails` and `test_main_saved_report_names_the_triage_error_when_every_reply_is_unclassified`; watch them fail - Acceptance: `uv run pytest skills/distil-memory/scripts/test_funnel_main.py -k saved_report_names_the_triage_error` fails on the code from the previous task.
- [ ] Pass the triage error from `_report_outcome` to `render_yield`, and update the two existing tests named in the requirements to expect it (depends on: previous task) - Acceptance: `uv run pytest skills/distil-memory/scripts` passes.
- [ ] Document the `triage_error:` line and the failure note in `skills/distil-memory/SKILL.md`, and add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n "triage_error" skills/distil-memory/SKILL.md CHANGELOG.md` matches in both files, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/distil-memory` exits 0.

## Success Criteria

- `uv run pytest skills/distil-memory/scripts` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
