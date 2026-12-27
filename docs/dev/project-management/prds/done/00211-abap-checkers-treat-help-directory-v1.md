---
design: skip
default_model: sonnet
model_tier_rationale: two small argparse entry points with every flag, message and exit code given; each check fails loudly
---
# ABAP checkers treat --help as a directory

Source: agoge run 2026-12-06, finding 21 of 34 (LOW, verified, lane heidi+wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`python3 skills/document-abap-solution/scripts/check_run.py --help` and
`python3 skills/review-abap-solution-documentation/scripts/check_trust.py --help`
both print `not a directory: --help` and exit 2. Both scripts hand-parse
`argv`, so any flag they do not know is taken as the directory. A user or
agent that asks for usage the normal way gets an error instead. It is a small
papercut, but these are the documented entry points of two skills.

## Solution

Replace the hand-written argument handling in `main` of both scripts with
argparse. Keep each script's `main(argv)` signature and parse `argv[1:]`.

`check_run.py`:

- `argparse.ArgumentParser(prog="check_run.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)`
- a positional `output_dir` with `nargs="?"`, a `--research-only` flag and a
  `--selftest` flag, both `store_true`.

`check_trust.py`:

- the same parser with `prog="check_trust.py"`, a positional `output_dir`
  with `nargs="?"` and a `--selftest` flag (`store_true`).

Behaviour, the same in both scripts:

- `-h` and `--help` print argparse help to stdout (it starts with
  `usage: check_run.py` or `usage: check_trust.py` and includes the module
  docstring) and exit 0. No directory check and no audit runs.
- Exactly one of `output_dir` and `--selftest` is required. With neither, or
  with both, call `parser.error("give exactly one of <output_dir> or --selftest")`:
  usage plus that message on stderr, exit 2.
- An unknown option is an argparse usage error on stderr, exit 2.
- `--selftest` runs the self-test exactly as today. In `check_run.py` it
  ignores `--research-only`, as today.
- `check_run.py` still accepts `--research-only` before or after the
  directory.
- Everything after parsing stays as it is: the `not a directory: <dir>`
  message (stdout in `check_run.py`, stderr in `check_trust.py`) with exit 2,
  the zero-documentation-files exit that PRD 00210 adds to `check_trust.py`,
  the reports, and the exit codes of a real run.

## Requirements

### Must have

- `check_run.py -h`, `check_run.py --help`, `check_trust.py -h` and
  `check_trust.py --help` each exit 0 with help on stdout that starts with
  `usage: <script name>` and holds no `not a directory`.
- `check_run.py` help names `--research-only` and `--selftest`;
  `check_trust.py` help names `--selftest`.
- Either script run with no arguments exits 2 with `usage: <script name>` on
  stderr.
- `check_run.py --research-only <dir>` and `check_run.py <dir> --research-only`
  both print the `SELF-CHECK (research-only) <dir>` header.
- Both `--selftest` runs still exit 0.
- CHANGELOG.md gains, under `## [Unreleased]` / `### Fixed`:
  `- **document-abap-solution**, **review-abap-solution-documentation**: check_run.py and check_trust.py answer -h and --help with their usage and exit 0, instead of failing with "not a directory: --help".`

### Nice to have

- None.

## Implementation

### Module: run-integrity checker entry point

- **Location**: `skills/document-abap-solution/scripts/check_run.py`, `skills/document-abap-solution/tests/test_document_abap_solution_selftests.py`
- **Responsibility**: parse the command line with argparse and answer help.
- **Exports**: `main`, signature unchanged.
- New symbols: `test_check_run_help_prints_usage_and_exits_zero`, `test_check_run_without_a_directory_is_a_usage_error`, `test_check_run_accepts_research_only_before_or_after_the_directory`
- **Risk**: with no arguments the script used to print its docstring to stdout;
  now argparse prints usage to stderr. Same exit code 2, different stream. An
  unknown option now gets an argparse error instead of `not a directory`.

### Module: trust checker entry point

- **Location**: `skills/review-abap-solution-documentation/scripts/check_trust.py`, `skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py`, `CHANGELOG.md`
- **Responsibility**: parse the command line with argparse and answer help.
- **Exports**: `main`, signature unchanged.
- New symbols: `test_check_trust_help_prints_usage_and_exits_zero`, `test_check_trust_without_a_directory_is_a_usage_error`
- **Risk**: same stream change as above. The parser must run after the
  module-level shared-helper import, which already fails loudly when
  document-abap-solution is missing; `test_check_trust_fails_loudly_without_document_skill` keeps guarding that.

### Dependencies

- run-integrity checker entry point: No dependencies (foundation).
- trust checker entry point: depends on PRD 00210 (finding 8), which adds the
  zero-documentation-files exit to the same `main`. Land 00210 first, then
  keep its check after the parsing added here.

## Test Strategy

All new tests run the scripts as subprocesses, the way `test_selftest_passes`
does in both test files.

- `test_check_run_help_prints_usage_and_exits_zero` and
  `test_check_trust_help_prints_usage_and_exits_zero` are parametrized over
  `-h` and `--help`. Each asserts return code 0, stdout starting with
  `usage: check_run.py` (or `usage: check_trust.py`), the flag names listed in
  Must have, and no `not a directory` in stdout or stderr.
- `test_check_run_without_a_directory_is_a_usage_error` and
  `test_check_trust_without_a_directory_is_a_usage_error` run the script with
  no arguments and assert return code 2 and `usage: <script name>` in stderr.
- `test_check_run_accepts_research_only_before_or_after_the_directory` is
  parametrized over the two orders against an empty `tmp_path` and asserts
  `SELF-CHECK (research-only)` in stdout. It guards the refactor; it passes
  before and after.

The finding's evidence, verbatim (the packet's "What" line carries the quoted
output, its evidence line the status):

```
`check_run.py --help` and `check_trust.py --help` print `not a directory: --help` (rc 2).
Evidence (confirmed): Quoted output, rc 2.
```

## Tasks

### Phase 0: Fix

- [ ] Add the three `check_run.py` tests and the two `check_trust.py` tests; watch the help and no-directory tests fail - Acceptance: `uv run pytest skills/document-abap-solution/tests skills/review-abap-solution-documentation/tests -k "help_prints_usage or usage_error"` fails on the unmodified code, and `uv run pytest skills/document-abap-solution/tests -k research_only_before_or_after` passes.
- [ ] Move `check_run.py` to argparse as specified (depends on: previous task) - Acceptance: `uv run pytest skills/document-abap-solution/tests` passes.
- [ ] Move `check_trust.py` to argparse as specified, keeping PRD 00210's zero-documentation-files exit (depends on: previous task) - Acceptance: `uv run pytest skills/review-abap-solution-documentation/tests` passes.
- [ ] Add the CHANGELOG.md line under `## [Unreleased]` / `### Fixed` (depends on: previous task) - Acceptance: `rg -F "instead of failing with \"not a directory: --help\"" CHANGELOG.md` prints one line.

## Success Criteria

- `uv run pytest skills/document-abap-solution/tests skills/review-abap-solution-documentation/tests` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/document-abap-solution` and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/review-abap-solution-documentation` pass.
- The full gate `uv run python scripts/gate.py` passes.
