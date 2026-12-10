---
design: skip
default_model: sonnet
model_tier_rationale: one guard in one entry point with the exact message and exit code given; both new checks fail loudly
---
# The ABAP trust check passes an empty directory

Source: agoge run 2026-12-06, finding 8 of 34 (MEDIUM, verified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`python3 skills/review-abap-solution-documentation/scripts/check_trust.py <dir>`
prints "**No mechanical findings.**" and exits 0 when it checked zero
documentation files. An empty directory, or a directory that holds only
`research/`, gets the same clean bill as a real package. Step 2 of the
review-abap-solution-documentation workflow relies on this script to cover D1,
D2, D5 and D6, so a mistyped path yields a false "trustworthy" verdict on
documentation, and nothing on screen says so. The sibling `check_run.py`
already fails the same directory.

## Solution

In `main` of `skills/review-abap-solution-documentation/scripts/check_trust.py`,
after `run_audit` returns and before the report is printed: when the metadata
field `doc_files_checked` is 0, print exactly one line to stderr and return 2.

- stderr: `no documentation files found in <dir>`, where `<dir>` is the
  directory argument exactly as given on the command line, followed by a
  newline.
- stdout: empty. The markdown report is not printed.
- Exit code: 2, the code the script already uses for its other input errors
  (`not a directory: <dir>` and the wrong argument count).

"Documentation files" means the set `run_audit` already loads: the
`DOC_FILES` names, any `*-guide.md`, and `operations.md`, at the top of the
directory. Nothing else changes: a directory with at least one of these files
is audited and reported exactly as today, and `--selftest` is untouched
(it calls `run_audit` directly, not `main`).

Add one line to the module docstring after the existing "Exit code" line:
`Exit 2 with one stderr line when <output_dir> holds no documentation files.`

## Requirements

### Must have

- `check_trust.py <empty dir>` exits 2, prints nothing on stdout, and prints
  exactly `no documentation files found in <dir>` on stderr.
- A directory that holds `research/notes.md` but no documentation file gets
  the same result.
- A directory holding only `README.md` still exits 0 and prints the report,
  whose first summary line reads `Checked 1 doc files against ...`.
- `check_trust.py --selftest` still exits 0.
- CHANGELOG.md gains, under `## [Unreleased]` / `### Fixed`:
  `- **review-abap-solution-documentation**: check_trust.py on a directory with no documentation files prints "no documentation files found in <dir>" and exits 2, instead of reporting "No mechanical findings." and exiting 0.`

### Nice to have

- None.

## Implementation

### Module: trust check entry point

- **Location**: `skills/review-abap-solution-documentation/scripts/check_trust.py`, `skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py`, `CHANGELOG.md`
- **Responsibility**: refuse to report a verdict on a directory with no documentation files.
- **Exports**: none changed; `main` gains the zero-file exit.
- New symbols: `test_check_trust_rejects_a_directory_without_documentation_files`, `test_check_trust_still_audits_a_directory_with_one_documentation_file`
- **Risk**: exit 2 is also what two HIGH findings return, because the script's
  exit code is the HIGH-plus count. That ambiguity already exists for
  `not a directory`; a caller tells the cases apart by the empty stdout and
  the stderr line. A real package that ships only `*-guide.md` files still
  counts as documented, so nothing legitimate is refused.

### Dependencies

- trust check entry point: No dependencies (foundation). PRD 00211 (finding 21)
  edits the same `main` afterwards and depends on this one.

## Test Strategy

Both new tests go in
`skills/review-abap-solution-documentation/tests/test_review_abap_solution_documentation_selftests.py`
and run the script as a subprocess, the way `test_selftest_passes` does.

- `test_check_trust_rejects_a_directory_without_documentation_files` is
  parametrized over two layouts of `tmp_path`: empty, and holding only
  `research/notes.md` with the text `Status: COMPLETE`. It asserts return
  code 2, stdout `""`, and stderr equal to
  `f"no documentation files found in {tmp_path}\n"`.
- `test_check_trust_still_audits_a_directory_with_one_documentation_file`
  writes only `README.md` containing `# Solution`, and asserts return code 0,
  `Checked 1 doc files` in stdout, and empty stderr. It guards against the new
  check firing on a real package; it passes before and after the change.

The finding's evidence, verbatim:

```
On an empty directory: `Checked 0 doc files against 0 research identifiers ... No mechanical findings.` rc 0. The sibling `check_run.py` on the same directory gave `10 FAIL -> NOT DELIVERABLE` rc 1.
```

## Tasks

### Phase 0: Fix

- [ ] Add `test_check_trust_rejects_a_directory_without_documentation_files` and `test_check_trust_still_audits_a_directory_with_one_documentation_file`; watch the first fail - Acceptance: `uv run pytest skills/review-abap-solution-documentation/tests -k without_documentation_files` fails on the unmodified code, and `uv run pytest skills/review-abap-solution-documentation/tests -k one_documentation_file` passes.
- [ ] Add the zero-file exit to `main` in `skills/review-abap-solution-documentation/scripts/check_trust.py` and the docstring line (depends on: previous task) - Acceptance: `uv run pytest skills/review-abap-solution-documentation/tests` passes.
- [ ] Add the CHANGELOG.md line under `## [Unreleased]` / `### Fixed` (depends on: previous task) - Acceptance: `rg -F "no documentation files found" CHANGELOG.md` prints one line.

## Success Criteria

- `uv run pytest skills/review-abap-solution-documentation/tests` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/review-abap-solution-documentation` passes.
- The full gate `uv run python scripts/gate.py` passes.
