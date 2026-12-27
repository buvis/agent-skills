# Assumptions: PRD 00234 (importers, conversion errors)

## 1: Report conversion errors of the three Markdown importers in one ERROR line

- Tess: `{input}` in the message is the string that was passed on the command line or to `main()`.
- Tess: the corrupt-input tests of all three importers also check that no output file exists afterwards.
- Tess: the stdin test replaces `sys.stdin` with an object whose `read()` raises, so it expects the importer to read stdin through `sys.stdin.read()`.
- Tess: not tested: a line break in the input name. The code joins the whole message, so it becomes one space too.
- Ivan: none.
- Orchestrator: no design reviewer saw the last two design fixes (the output path in a full-disk error, and the join of line breaks). The tests cover both.

## 2: Tail sweep: keep an existing output file when the text cannot be encoded as UTF-8

- Orchestrator: the review names `confluence_to_md.py` only. The Word and PDF importers had the same defect (measured with a patched file name), so the fix goes into all three.
- Orchestrator: macOS refuses to create a file with an invalid byte in its name, so the Word and PDF tests patch `pathlib.Path.name`. No real file with such a name was tested.
- Tess: a fix that never overwrites an existing output passes the new tests. An existing stdin test covers an overwrite for the Confluence importer; no test covers it for Word and PDF.
- Tess: no case for empty input and no separate accept case, because the task asked for two small tests.
- Ivan: none.
