---
design: skip
default_model: sonnet
model_tier_rationale: one small argparse entry point with every flag, message and exit code given; each check fails loudly
---
# check_review.py treats --help as a directory

Source: Eve's KNOWN item in `docs/dev/project-management/reviews/00211-abap-checkers-treat-help-directory-v1-review-1.md`, verified on 2026-12-14. PRD 00211 fixed the same defect in `check_run.py` and `check_trust.py` and left this third checker of the review skill out of its file list.

Scope: worktree feature/backlog-small

## Problem

`python3 skills/review-abap-solution-documentation/scripts/check_review.py --help`
prints `not a directory: --help` and exits 2. `main` hand-parses `argv`, so any
flag it does not know is taken as the directory, and any argument count other
than one prints the module docstring on stdout and exits 2. It is the report
validator that step 5 of `skills/review-abap-solution-documentation/SKILL.md`
tells the user to run, and its two sibling checkers already answer `--help`.

## Solution

Replace the hand-written argument handling in `main` of `check_review.py` with
argparse, exactly as PRD 00211 did for its siblings. Keep the `main(argv)`
signature and parse `argv[1:]`.

- `argparse.ArgumentParser(prog="check_review.py", description=__doc__, allow_abbrev=False, formatter_class=argparse.RawDescriptionHelpFormatter)`
- a positional `output_dir` with `nargs="?"` and a `--selftest` flag
  (`store_true`).

Behaviour:

- `-h` and `--help` print argparse help to stdout (it starts with
  `usage: check_review.py` and includes the module docstring) and exit 0. No
  directory check and no validation runs.
- Exactly one of `output_dir` and `--selftest` is required. With neither, or
  with both, call `parser.error("give exactly one of <output_dir> or --selftest")`:
  usage plus that message on stderr, exit 2. This replaces today's
  docstring-on-stdout for a wrong argument count.
- An unknown option, and an abbreviation such as `--self`, is an argparse usage
  error on stderr, exit 2.
- `--selftest` runs the self-test exactly as today.
- Everything after parsing stays as it is: the `not a directory: <dir>`
  message on stdout with exit 2, the `REVIEW-CHECK` report, and the exit codes
  of a real run.

## Requirements

### Must have

- `check_review.py -h` and `check_review.py --help` each exit 0 with help on
  stdout that starts with `usage: check_review.py`, names `--selftest`, holds
  the docstring line `    python3 check_review.py --selftest` and holds no
  `not a directory`.
- `check_review.py` with no arguments, and `check_review.py --selftest <dir>`,
  each exit 2 with `usage: check_review.py` and
  `give exactly one of <output_dir> or --selftest` on stderr.
- `check_review.py --self` exits 2 with `unrecognized arguments: --self` on
  stderr.
- `check_review.py --selftest` still exits 0, and a directory argument still
  runs the validator as before.
- The new tests run the script with `PYTHON_COLORS=0` in the environment, so a
  forced-colour run on Python 3.14+ does not break the usage assertions.
- CHANGELOG.md gains, under `## [Unreleased]` / `### Fixed`:
  `- **review-abap-solution-documentation**: check_review.py answers -h and --help with its usage and exit 0, instead of failing with "not a directory: --help".`

### Nice to have

- None.

## Implementation

### Module: review report validator entry point

- **Location**: `skills/review-abap-solution-documentation/scripts/check_review.py`, `skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py`, `CHANGELOG.md`
- **Responsibility**: parse the command line with argparse and answer help.
- **Exports**: `main`, signature unchanged.

### Dependencies

- review report validator entry point: No dependencies (foundation). Builds on
  PRD 00211, which is done.

## Tasks

### Phase 0: Foundation

- [ ] Add tests to `skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py` for the Must-have behaviours above, one test per bullet, help test parametrized over `-h` and `--help` - `uv run pytest skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py -k check_review` fails before the change and passes after it.

### Phase 1: Core

- [ ] Rewrite `main` in `skills/review-abap-solution-documentation/scripts/check_review.py` as specified (depends on: Phase 0) - the Phase 0 tests pass and `uv run pytest skills/review-abap-solution-documentation/tests -k "selftest_passes or check_review"` passes.
- [ ] Add the CHANGELOG.md line under `## [Unreleased]` / `### Fixed` (depends on: Phase 1) - `rg -c "check_review.py answers -h and --help" CHANGELOG.md` prints 1.

## Success Criteria

- The tests named in Phase 0 and Phase 1 pass.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/review-abap-solution-documentation` exits 0.
- `uv run python scripts/gate.py` exits 0.
