# Design: importers report conversion errors in one line

PRD: `prds/wip/00234-importers-traceback-on-conversion-errors-v1.md`

## Architecture fit

The change lands in the `publish-confluence-docs` skill. Its scripts are standalone command-line programs: each one runs with `python3 <script>` or `uv run`, and none imports another. The three importers (`confluence_to_md.py`, `docx_to_md.py`, `pdf_to_md.py`) turn a document into Markdown. They have no code consumers. `write-abap-specs/SKILL.md` tells an agent to run two of them, and the skill's own tests load them.

`confluence_attach.py` and `confluence_embed_images.py` already follow the target convention: a failed operation prints one `ERROR:` line to stderr, `main()` returns 1, and `argparse` keeps exit 2 for argument errors. This change brings the importers to the same convention.

Measured on 2026-12-27 with Python 3.12, python-docx 1.2 and pymupdf 2: every failure below ends in a traceback and exit 1 today.

| Case | Confluence | Word | PDF |
|---|---|---|---|
| Corrupt input | `UnicodeDecodeError` | `PackageNotFoundError` | `FileDataError` |
| Input without read permission | `PermissionError` | `PackageNotFoundError` | `FileDataError` |
| Input in a folder without access | `PermissionError` from `is_file()` | the same | the same |
| Missing output folder | `FileNotFoundError` | the same | the same |
| Output is a folder | `IsADirectoryError` | the same | the same |
| Other | invalid bytes on stdin | `.doc` without LibreOffice: `FileNotFoundError` | encrypted: `ValueError` |

This confirms the library claim that the PRD marks as unverified.

## Module placement

Edits only, no new files:

- `skills/publish-confluence-docs/scripts/confluence_to_md.py`: `main()`, and the write in `convert()`.
- `skills/publish-confluence-docs/scripts/docx_to_md.py`: `main()`, and the write in `convert()`.
- `skills/publish-confluence-docs/scripts/pdf_to_md.py`: `main()`, which holds the write.
- `skills/publish-confluence-docs/tests/test_confluence_portability.py`: new tests in `ConverterCliTests`.
- `CHANGELOG.md`: one bullet under `[Unreleased]`, `### Fixed`, directly after the bullet that starts with `- **publish-confluence-docs**: when a page update fails`. The bullets of 00233 and 00234 then stand together, and the merge to `master` must move both.

`convert()` and every other function keep their signature. A caller that loads `convert()` still gets the same exception. An `OSError` from the write now always names the output path.

## Interfaces & contracts

`main(argv=None)` in all three scripts keeps its signature. It returns `0` on success and `1` on a conversion error. An argument error still leaves through `parser.error()` (exit 2).

The handler is identical in the three scripts:

```python
    except Exception as exc:
        message = f"ERROR: cannot convert {args.input}: {exc}"
        print(" ".join(message.splitlines()), file=sys.stderr)
        return 1
```

The join changes only a text with a line break, which then stays on one line. All other texts are printed as they are.

The write of the output file is identical in the three scripts, apart from the path and the text:

```python
    try:
        Path(output_path).write_text(content, encoding="utf-8")
    except OSError as exc:
        exc.filename = output_path  # an error after the open, such as a full disk, has no path
        raise
```

- `confluence_to_md.py`, `convert()`: the path is `output_path`, the text is `front_matter + md + "\n"`.
- `docx_to_md.py`, `convert()`: the path is `output_path`, the text is `"\n".join(lines)`.
- `pdf_to_md.py`, `main()`: the path is `args.output`, the text is `content`.

`parser.error(f"input file not found: {args.input}")` keeps its text and stands after the `try` statement, so argument errors stay outside the `try`. The `is_file()` check stands inside the `try`, because it raises `PermissionError` for a file in a folder without access (Python 3.12 and 3.13), and that is unreadable input, not an argument error.

`docx_to_md.py`, from `args = parser.parse_args(argv)` to the end of `main()`:

```python
    args = parser.parse_args(argv)
    try:
        if Path(args.input).is_file():
            convert(args.input, args.output)
            return 0
    except Exception as exc:
        message = f"ERROR: cannot convert {args.input}: {exc}"
        print(" ".join(message.splitlines()), file=sys.stderr)
        return 1
    parser.error(f"input file not found: {args.input}")
```

`confluence_to_md.py`, the same region:

```python
    args = parser.parse_args(argv)
    from_stdin = args.input == "-"
    try:
        if from_stdin or Path(args.input).is_file():
            text = sys.stdin.read() if from_stdin else Path(args.input).read_text(encoding="utf-8")
            convert(text, args.output, args.title)
            return 0
    except Exception as exc:
        message = f"ERROR: cannot convert {args.input}: {exc}"
        print(" ".join(message.splitlines()), file=sys.stderr)
        return 1
    parser.error(f"input file not found: {args.input}")
```

For stdin the line reads `ERROR: cannot convert -: ...`.

`pdf_to_md.py`, the same region:

```python
    args = parser.parse_args(argv)
    source = Path(args.input)
    try:
        if source.is_file():
            with pymupdf.open(args.input) as doc:
                meta = extract_metadata(doc, source)
                pages_md = [convert_page(page) for page in doc]

            content = build_front_matter(meta) + "\n" + clean_markdown("\n\n".join(pages_md))
            try:
                Path(args.output).write_text(content, encoding="utf-8")
            except OSError as exc:
                exc.filename = args.output  # an error after the open, such as a full disk, has no path
                raise
            print(f"Converted {len(pages_md)} pages → {args.output}", file=sys.stderr)
            return 0
    except Exception as exc:
        message = f"ERROR: cannot convert {args.input}: {exc}"
        print(" ".join(message.splitlines()), file=sys.stderr)
        return 1
    parser.error(f"input file not found: {args.input}")
```

Limits of the contract:

- **What counts as unreadable input:** an exception from `is_file()`, the read or the conversion. If `is_file()` returns `False`, the input is an argument error, as today. Python 3.14 returns `False` for a file in a folder without access, so it keeps its current result there: `input file not found`, exit 2, no traceback. The PRD keeps the current exit code and message of argument errors. A `stat()` call in place of `is_file()` would change them on 3.14.
- **What names the output path:** every `OSError` from the write. A failed open (a missing folder, an output that is a folder, a folder without write permission) carries the path already. For a later error, such as a full disk, the write block sets `exc.filename`, and Python adds it to the text: `[Errno 28] No space left on device: 'out.md'`. Checked on Python 3.12 and 3.14.
- **What "one `ERROR:` line" means:** the handler prints exactly one line. Other code can print its own lines, such as the onnxruntime warning.

Changelog bullet, verbatim:

```markdown
- **publish-confluence-docs**: `confluence_to_md.py`, `docx_to_md.py` and `pdf_to_md.py` print one `ERROR:` line that names the input, and exit 1, when the input cannot be read or converted or the output cannot be written, such as into a missing folder; before, they ended with a traceback.
```

## Data flow

1. `argparse` parses the arguments. A bad argument count ends here with exit 2.
2. `is_file()` decides if the input exists. `False` leaves the `try` and reaches `parser.error()`: exit 2, `input file not found`.
3. Read, convert and write run in the `try`. The output is written last, so a failed read or conversion leaves an existing output file as it was.
4. An exception in step 2 or 3 gives one `ERROR:` line on stderr and exit 1. A missing output folder is not created. The text of an `OSError` from the write holds the output path.

`except Exception` does not catch `KeyboardInterrupt` or `SystemExit`, so Ctrl-C keeps its behavior.

## Reuse inventory

- `skills/publish-confluence-docs/scripts/confluence_embed_images.py:155-158`: the pattern to copy, `print(f"ERROR: ...: {exc}", file=sys.stderr)` and `return 1`.
- `skills/publish-confluence-docs/tests/test_confluence_portability.py`: `ConverterCliTests.run_converter(name, *args, stdin=None)` runs a script and returns the completed process. `load_script(name)` loads a script in process. `NEEDS_DEPS` skips a test without python-docx and pymupdf. Reuse all three.
- Shared error helper: nothing found, greps tried: `def (fail|die|abort|error_exit|report_error|exit_with|run_main|cli_main)`, `ERROR: cannot`, `except Exception as`. The hits belong to other skills, and the scripts of this skill do not import each other.

## Alternatives considered

1. **Handler in each `main()`, `parser.error()` after the `try` (chosen).** Three copies of a four-line handler and a five-line write block. It keeps the scripts standalone, and it covers `is_file()` too. The write block and the join of lines are more than the smallest diff: they hold the PRD sentences "An output error also names the output path" and "one `ERROR:` line" for every error, not only for the measured ones.
2. **Smallest diff: keep the `is_file()` check where it is and wrap only the lines after it.** It leaves a traceback for a file in a folder without access, which the probe reproduced in all three importers. Moving the check into the `try` costs no extra statement.
3. **A shared `run_importer()` helper module.** It removes two copies of the handler, but the scripts would no longer run alone, and `sys.path` would matter for each way to start them. Not worth it for so few lines.
4. **Catch named exceptions (`OSError`, `ValueError`, `PackageNotFoundError`, `FileDataError`).** The probe shows that the libraries raise many types (`KeyError` for a zip without the Word parts is one more). The PRD asks for `except Exception`.

## Risks & edge cases

- **`except Exception` can hide a bug in the converter.** The line then holds the exception text without its type or place. Accepted: the PRD asks for it, and `convert()` still raises for a caller that loads it.
- **Python 3.14:** `Path.is_file()` returns `False` there for a file in a folder without access. The importers then report `input file not found` with exit 2. No traceback in both cases.
- **Extra stderr lines:** in a sandbox, pymupdf's onnxruntime can print its own warning on stderr. Tests must count the lines that start with `ERROR:`, not compare the whole stderr.
- **Windows:** the text of an `OSError` holds the `repr` of the path, with doubled backslashes. A test must look for `repr(str(target))`, not `str(target)`.
- **Permissions in tests:** `chmod 0` has no effect for root and on Windows. Tests use corrupt bytes for bad input, and a patched `is_file()` for the folder case.
- **Likely next changes:** the same handler for `md_to_confluence.py` and `md_to_docx.py`, which still raise on such errors, and a password option for encrypted PDFs. Nothing here blocks them.

## Test strategy outline

All in `ConverterCliTests`. One helper holds the assertions, and one test per importer and case calls it, so the six PRD cases have six test names.

`assert_conversion_error(self, result, source)` checks: exit code 1; exactly one stderr line starts with `ERROR:`, it starts with `ERROR: cannot convert {source}: `, and text follows; no `Traceback` in stderr; empty stdout. It returns that line, so a test can check more of it.

1. Corrupt input, three tests: the bytes `b"\xff\xfe\x00 not a document \x80\x81"` in a `.html`, `.docx` and `.pdf` file. Also check that the output file does not exist.
2. Missing output folder, three tests: a valid input and an output path in a folder that does not exist. Also check that the `ERROR:` line holds `repr(str(target))`, and that the folder was not created.
3. In process, one test for Confluence and one with `NEEDS_DEPS` for Word and PDF, each with these two cases. Load the script with `load_script`, redirect stdout and stderr, call `main([str(source), str(target)])` with a valid input, and give the return value and the two texts to the same helper in a `subprocess.CompletedProcess`.
   - Folder without access: patch `pathlib.Path.is_file` to raise `PermissionError(13, "Permission denied", str(source))`. The line holds `Permission denied`.
   - Full disk: patch `pathlib.Path.write_text` to raise `OSError(28, "No space left\non device")`. The line holds `No space left on device` and `repr(str(target))`. The line break in the text also checks the join.

Every new test fails on the old code: the exit code was already 1, so the `ERROR:` line and the absent traceback are the checks that bind. The existing `check_importer` tests hold the argument errors at exit 2 and stay unchanged.

Run with dependencies, because the root environment skips the Word and PDF tests:
`uv run --project skills/publish-confluence-docs --python 3.12 --with pytest pytest skills/publish-confluence-docs/tests/test_confluence_portability.py -rs`

## Review log

- non-blocker (dispatch 1): Data flow step 3 is too broad. A failed read or parse leaves an existing output file as it was, but a failure during the write can leave it empty. Probe: `PYTHONUTF8=1` decodes invalid stdin bytes with `surrogateescape`, so the error comes from `write_text`. The old code does the same. Do not write a stdin test that checks the decode message or the old output.
- non-blocker (dispatch 1): `convert()` prints `Created: ...` inside the `try` (Word and Confluence). If stdout cannot encode the output name, the script reports `cannot convert` although the file is written. The old code also exits 1 there, with a traceback. Accepted, because `convert()` keeps its behavior.
- non-blocker (dispatch 1, closed after dispatch 3): Data flow step 4 is true for a failed open only. An error after the open, such as a full disk, does not name the output path.
- non-blocker (dispatch 1): MuPDF repairs some damaged PDFs, reports that on stdout, and the script exits 0. Keep the garbage bytes as the test input. A truncated PDF does not work as a fixture.
- question (dispatch 1): how does the in-process test use `assert_conversion_error`? Answer: redirect stdout and stderr, then wrap them with the return value in `subprocess.CompletedProcess(args, rc, out, err)`.

dispatch 1 (claude): cardinal-sin 0, blocker 0, non-blocker 4, question 1

- blocker (dispatch 2, resolved in Interfaces & contracts, "Limits of the contract"): on Python 3.14 a file in a folder without access is an argument error. That is its result today, without a traceback, and the PRD keeps it.
- blocker (dispatch 2, closed after dispatch 3): an output error can lack the output path.
- blocker (dispatch 2, closed after dispatch 3): the handler does not guarantee one line.
- non-blocker (dispatch 2): the corrupt-input checks accept an unrelated exception or an empty text. The tests can require text after `ERROR: cannot convert {source}: `, and the test with the patched `is_file()` can check for `Permission denied`. A `NameError` in the read step also breaks the existing tests of a good conversion.
- non-blocker (dispatch 2): on Windows, a temporary folder with a name outside the code page breaks a path check. The existing `assert_cli_error` has the same limit, and CI uses an ASCII user name.

dispatch 2 (codex): cardinal-sin 0, blocker 3, non-blocker 2, question 0

- blocker (dispatch 3, fixed in Interfaces & contracts): an output error can omit the output path. The limit written after dispatch 2 did not hold against the PRD sentence. The write block now sets `exc.filename`.
- blocker (dispatch 3, fixed in the same place): a line break in the input name or in the exception text gives more than one line. The handler now joins the lines.
- Both fixes came after the last dispatch, so no reviewer saw them in the design. The mechanism was probed on Python 3.12 and 3.14, and test 3 covers both.
- Dispatch 3 confirmed the resolution for Python 3.14.
- non-blocker (dispatch 3): `main()` needs strings, not `Path` objects. Test 3 now says so, because it was rewritten for the two fixes.
- non-blocker (dispatch 3): the corrupt-input checks accept an empty text. The helper now wants text after the prefix.
- non-blocker (dispatch 3): the Windows code page, the same as in dispatch 2.
- non-blocker (dispatch 3): no test covers a failed read of stdin. The planner can add one: patch `sys.stdin` with an object whose `read()` raises `OSError`, and expect `ERROR: cannot convert -: `.

dispatch 3 (codex): cardinal-sin 0, blocker 2, non-blocker 4, question 0
