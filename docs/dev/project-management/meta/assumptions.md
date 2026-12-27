# Assumptions: PRD 00234 (importers, conversion errors)

## 1: Report conversion errors of the three Markdown importers in one ERROR line

- Tess: `{input}` in the message is the string that was passed on the command line or to `main()`.
- Tess: the corrupt-input tests of all three importers also check that no output file exists afterwards.
- Tess: the stdin test replaces `sys.stdin` with an object whose `read()` raises, so it expects the importer to read stdin through `sys.stdin.read()`.
- Tess: not tested: a line break in the input name. The code joins the whole message, so it becomes one space too.
- Ivan: none.
- Orchestrator: no design reviewer saw the last two design fixes (the output path in a full-disk error, and the join of line breaks). The tests cover both.
