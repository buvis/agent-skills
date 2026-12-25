# PRD 00209 direct review

The user requested a direct run without Autopilot. This review covers
`7e8177f..52ba327`. It records the independent reviews and local checks.
It does not certify an Autopilot run.

## Review results

The test author used GPT-6.2 Sol at medium effort. Claude Code ran
`claude-sonnet-5-5` at medium effort for the two entry points. The coordinator
handled the changelog, test revisions and verification.

Each of three rounds used fresh GPT-6.3 Astra agents at high effort and
fresh Claude Code sessions with `claude-opus-5-5` at xhigh effort. Each
provider ran all three reviews. Blake received the PRD and rubric, with no
diff, implementation summary or other findings. Three interrupted Claude
sessions in round two exited 143 and were replaced with fresh sessions.

| Review | Disposition |
| --- | --- |
| Alice, implementation and tests | Both entry points match the PRD. Updated the dependency skip message to give the tested Python 3.12 command. |
| Blake, blind audit | Reproduced four subtest failures with forced terminal colors on Python 3.15. Disabled colors for the test children only. Both blind reviewers accepted the final behavior. |
| Bob, doubt and simplification | Added checks for the exact argument descriptions, independent of line wrapping. Both reviewers found no remaining fix in the final round. |

The OpenAI consensus and doubt reviewers marked R2 failed because both
output tests pass on the old scripts. Keep these tests. The PRD requires
preserving valid conversions. In a temporary copy, replacing conversion with
creation of an empty file broke both tests. The two extra argument-count
tests cover the third result specified in the PRD.

## Verification

- `uv run pytest` reported 5,411 passed and 16 skipped. The first gate
  process exited 143. The retry of `uv run python scripts/gate.py` reported
  `PASS 5411 FAIL 0 SKIP 16 EXIT 0`. After the test-only color change during
  the gate, the affected suite ran again in both environments.
- Both help tests and both missing-input tests failed before the fix. Both
  scripts also raised tracebacks for directories.
- All eight CLI tests ran with dependencies. They check the output streams,
  exit codes, exact missing-path errors, HTML contents and Word paragraphs.
- The Python 3.12 and 3.13 skill runs each passed 46 tests with no skips.
  The six existing warnings concern `fitz` and SWIG. Plan step 16 tracks them.
- The Python 3.10 and 3.15 skill runs each passed 40 tests and skipped six
  tests that require the converter dependencies.
- Skill validation succeeded. `braid --check` reported zero drift. The
  changelog phrase occurs once. The skill lock file is absent from the commit.

## Limits and follow-up

- Invalid arguments now exit 2. Use `./-draft.md` for a file named
  `-draft.md`. Inputs must be regular files. Word help requires python-docx.
- Output write errors, invalid input encoding and other conversion errors
  remain outside this change. The existing long conversion functions are
  unchanged. Evaluate those errors separately.
- Confirmed that `confluence_to_md.py`, `docx_to_md.py` and `pdf_to_md.py`
  exit 1 for help and raise a traceback for missing files. Handle these
  importers separately, preserving the Confluence stdin interface.
- Before publishing, exclude personal home paths in earlier 00208 history.
  Commits `1443b2d`, `0a068e3` and `edda725` introduced them. Later commits
  removed them from the files. A clean integration from the final tree
  can keep the intermediate commits private.
