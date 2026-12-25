---
design: skip
default_model: sonnet
model_tier_rationale: two small argparse entry points with exact messages and exit codes; every check is a named test or an rg count that fails loudly
---
# md_to_confluence and md_to_docx traceback on --help or a missing file

Source: agoge run 2026-12-06, finding 20 of 34 (LOW, verified, lane heidi), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

Both converters read the raw argument list by hand. `skills/publish-confluence-docs/scripts/md_to_confluence.py:219-228` takes the first argument as the input path, so `--help` becomes a path and `convert` raises a file-not-found error with a traceback. `skills/publish-confluence-docs/scripts/md_to_docx.py:314-318` prints its usage only when the argument count is wrong, and a missing input file reaches `convert` and ends in the same traceback. `md_to_docx.py --help` prints the usage line and exits 1.

If unchanged, the output is ugly, but nothing is lost.

## Solution

Use argparse plus an input file check in both scripts.

Replace each script's `if __name__ == "__main__":` block with a `main(argv=None)` function and `sys.exit(main())`, following `confluence_attach.py`:

- `md_to_confluence.py`: `argparse.ArgumentParser(description=__doc__)`, a positional `input` (help `Markdown file to convert`) and an optional `--output` (default None, help `Write the storage markup to this file instead of stdout`).
- `md_to_docx.py`: `argparse.ArgumentParser(description=__doc__)`, a positional `input` (help `Markdown file to convert`) and a positional `output` (help `Word file to write`).

After parsing, if the input path is not an existing regular file (the path's `is_file()` is false), call the parser's error method with this message. argparse prints usage plus the line below to stderr and exits 2:

```
<script name>: error: input file not found: <input path>
```

Otherwise call `convert` with the parsed arguments exactly as today and return 0.

Results:

- `--help` prints argparse usage and help to stdout and exits 0.
- A missing input file prints the error above, no traceback, and exits 2.
- A call with no arguments, or `md_to_docx.py` with a wrong argument count, prints argparse usage and an error to stderr and exits 2 (today: usage on stdout, exit 1).
- A valid call converts exactly as today.

CHANGELOG line, under `## [Unreleased]` then `### Fixed`:

```
- **publish-confluence-docs**: `md_to_confluence.py` and `md_to_docx.py` print usage for `--help` and a one-line error for a missing input file, instead of a traceback.
```

## Requirements

### Must have
- `md_to_confluence.py --help` and `md_to_docx.py --help` exit 0 with `usage:` on stdout and no traceback.
- A missing input file to either script exits 2 with `input file not found` on stderr and no traceback.
- `md_to_confluence.py <input> --output <file>` and `md_to_docx.py <input> <output>` still write their output file and exit 0.
- The CHANGELOG line above sits under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md`.

### Nice to have
- None.

## Implementation

### Module: converter CLIs
- **Location**: `skills/publish-confluence-docs/scripts/md_to_confluence.py`, `skills/publish-confluence-docs/scripts/md_to_docx.py`, `skills/publish-confluence-docs/tests/test_confluence_portability.py`, `CHANGELOG.md`
- **Responsibility**: Parse converter arguments with argparse and refuse a missing input cleanly.
- **Exports**: a new `main` in each script; `convert` keeps its signature.
- New symbols: `ConverterCliTests`, `test_md_to_confluence_help_prints_usage`, `test_md_to_confluence_missing_input_is_clean_error`, `test_md_to_confluence_cli_writes_output_file`, `test_md_to_docx_help_prints_usage`, `test_md_to_docx_missing_input_is_clean_error`, `test_md_to_docx_cli_writes_output_file`
- **Risk**: Usage errors now exit 2, not 1; a caller that tests for exit 1 changes behaviour. `md_to_docx.py` imports python-docx at the top, so without the extras installed even `--help` fails with an import error; that is a dependency problem and out of scope here. The extras run below creates an untracked lock file and a gitignored virtualenv in the skill directory (seen on 2026-12-10); leave the lock file out of the commit.

### Dependencies
- converter CLIs: No dependencies (foundation)

## Test Strategy

The regression checks live in a new `ConverterCliTests` class in `skills/publish-confluence-docs/tests/test_confluence_portability.py`. Each runs the script as a subprocess with the test interpreter, the same way `PortabilityTests` does. The three `md_to_docx` tests carry the existing `NEEDS_DEPS` skip, because the script imports python-docx at module load, so the root gate skips them. They must run in the skill's extras environment:

```
uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests
```

That command ran on 2026-12-10 with 23 passed and 0 skipped. Python 3.12 matters: on the default 3.15 the skill's lock fails to install (an onnxruntime wheel is missing).

The finding's evidence is verified (run in the extras environment), verbatim:

```
**Evidence (confirmed, extras env):** `md_to_confluence.py --help` gave a traceback ending `FileNotFoundError: ... '--help'`. A missing input to either script gave a traceback.
```

## Tasks

### Phase 0: Fix
- [ ] Add `ConverterCliTests` with `test_md_to_confluence_help_prints_usage`, `test_md_to_confluence_missing_input_is_clean_error`, `test_md_to_docx_help_prints_usage` and `test_md_to_docx_missing_input_is_clean_error` to `skills/publish-confluence-docs/tests/test_confluence_portability.py`; decorate the two `md_to_docx` tests with `NEEDS_DEPS`; watch all four fail. The help tests assert exit 0, "usage:" in stdout and "Traceback" absent from stderr. The missing-input tests pass a path inside a temp dir that does not exist (plus an output path for `md_to_docx.py`) and assert exit 2, "input file not found" in stderr and "Traceback" absent from stderr - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "md_to_confluence_help or md_to_confluence_missing_input"` fails on the unmodified code, and `uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests -k "md_to_docx_help or md_to_docx_missing_input"` fails on the unmodified code.
- [ ] Replace both main-guard blocks with the `main` functions in Solution (depends on: previous task) - Acceptance: `uv run pytest skills/publish-confluence-docs/tests -k "md_to_confluence_help or md_to_confluence_missing_input"` passes, and `uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests -k "ConverterCliTests" -rs` passes with no skip.
- [ ] Add `test_md_to_confluence_cli_writes_output_file` and `test_md_to_docx_cli_writes_output_file` (the second with `NEEDS_DEPS`) to `ConverterCliTests`. Each writes "# Report" to an input file in a temp dir, runs the script with that input and an output path (`--output` for `md_to_confluence.py`), and asserts exit 0 and that the output file exists; the Confluence test also asserts the file holds "<h1" (depends on: previous task) - Acceptance: `uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests -k "cli_writes_output_file" -rs` passes with no skip.
- [ ] Add the CHANGELOG line in Solution under `## [Unreleased]` then `### Fixed` in `CHANGELOG.md` (depends on: previous task) - Acceptance: `rg -c "one-line error for a missing input file" CHANGELOG.md` prints 1.

## Success Criteria

- `uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests -rs` passes with no skip.
- The project's full test gate passes: `uv run python scripts/gate.py`. It skips the `NEEDS_DEPS` tests, so the extras run above is required as well.
