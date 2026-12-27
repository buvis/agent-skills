# Decision Audit Log: 00234-importers-traceback-on-conversion-errors-v1

PRD: `00234-importers-traceback-on-conversion-errors-v1.md`
Started: 2026-12-27T17:34:54Z
Completed: 2026-12-27T17:34:54Z
Autonomous: 11  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: Design: the is_file() check of the three importers raises PermissionError for a file in a folder without access (Python 3.12, 3.13)

**Choice**: Put is_file() inside the try and parser.error() after it

**Rationale**: Unreadable input is a PRD case; argument errors stay outside the try, as the PRD says

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: Design: codex kept two blockers after dispatch 3 (a write error without the output path, a line break in the message)

**Choice**: Set exc.filename at the write and join the lines of the message

**Rationale**: Both follow the PRD sentences on the output path and the one ERROR line; the fixes came after the last dispatch, so the tests and the review must check them

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R1: A write-time `UnicodeEncodeError` is not an `OSError`, so its `ERROR:` line does not name the output path, and an existing output file is left empty (reproduced with a non-UTF-8 byte in `--title`; the old `write_text` call truncated the same way, so this is not a regression)

**Choice**: Fix in the tail sweep (review cycle 1)

**Rationale**: all three reviewers raised it; encode the text before the output file is opened, so the error is a conversion error and an existing output file keeps its content

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R2: The tests cover line breaks in exception text but leave line breaks in input names untested. Add an in-process case with a newline in the source name and assert the normalized prefix.

**Choice**: Discarded (review cycle 1)

**Rationale**: single-voice; the join is pinned by the full-disk case, whose error text holds a line break, and the same join covers the whole message; probed with a line break in the input name: one ERROR line

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R3: The mechanical replay reports that the combined Word and PDF test passes against the old code. With HEAD tests overlaid on `f925f8975737` and both dependencies installed, run `python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_portability.py -k test_word_and_pdf_importers_report_denied_access_and_full_disk -v` and check both subtest outcomes.

**Choice**: Discarded (review cycle 1)

**Rationale**: contradicted by measurement: the replay script does not count SUBFAILED; all 9 new tests fail on the old code, this one in both subtests

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R4: The fail-first [MECH] line for `test_word_and_pdf_importers_report_denied_access_and_full_disk` is a false positive: run against the f925f897 scripts, both of its subtests report SUBFAILED (`docx_to_md.py` and `pdf_to_md.py`), so the test does pin the change and needs no rework

**Choice**: Discarded (review cycle 1)

**Rationale**: single-voice; no change asked for, it confirms the measurement in R3

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R5: On Python 3.14+ `Path.is_file()` swallows all OSError, so an input inside a non-searchable folder prints argparse "input file not found" with exit 2, not the `ERROR: cannot convert` line with exit 1 (probed on 3.15; same guard in docx_to_md.py:141 and pdf_to_md.py:174); the test at skills/publish-confluence-docs/tests/test_confluence_portability.py:341 forces `is_file` to raise, which real 3.14+ does not do

**Choice**: Discarded (review cycle 1)

**Rationale**: single-voice; settled in the design (Limits of the contract): Python 3.14 keeps its current result, exit 2 without a traceback, and the PRD keeps the argument errors

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R6: Outside the PRD's exception cases: a PDF truncated to half its size exits 0, prints "MuPDF error:" on stdout, reports "Converted 3 pages" and writes only the first page's text, so the loss of the other pages raises no `ERROR:`

**Choice**: Discarded (review cycle 1)

**Rationale**: single-voice; no exception is raised, so it is outside the PRD; MuPDF repairs the file, as the design review noted

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: R7: The PRD's acceptance command, run as written in the root environment, passes with 14 skips, including the Word and PDF cases (4 of the 6 new ones); they ran and passed only with the skill dependencies added (31 passed), which the CI `skill-integrations` job also installs

**Choice**: Discarded (review cycle 1)

**Rationale**: single-voice; no change asked for: the CI job skill-integrations installs the dependencies, and the tests ran with them in this cycle (31 passed)

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: A write-time `UnicodeEncodeError` is not an `OSError`, so its `ERROR:` line does not name the output path, and an existing output file is left empty (reproduced with a non-UTF-8 byte in `--title`; the old `write_text` call truncated the same way, so this is not a regression)

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-27T17:34:54Z

**Decision**: Tail sweep: the encode failure of R1 is reported for the Confluence importer only

**Choice**: Fix all three importers in the sweep task, in the normal lane

**Rationale**: Measured: the Word and PDF importers empty an existing output file in the same way when the file name holds an invalid byte; the write block is identical by contract
