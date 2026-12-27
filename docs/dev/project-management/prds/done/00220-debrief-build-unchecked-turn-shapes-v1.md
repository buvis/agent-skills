---
design: skip
default_model: sonnet
model_tier_rationale: Input shape checks at one CLI boundary with exact one-line messages; every check fails loudly in process.
---
# debrief build tracebacks on unchecked turn shapes and succeeds on a turns value that is not a list

Source: agoge run 2026-12-06, findings 30 and 31 of 34 (LOW, mocked, lane heidi), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10 and clustered finding 31 with finding 30 (same shape check).

## Problem

`main` in `build.py` checks only that `transcript.json` is a JSON object with a `turns` key (skills/debrief-meeting/scripts/build.py:118-127). It never checks what `turns` holds, and it reads both JSON files as UTF-8 without handling a decode error.

- Finding 30: a turn without `i` meets a turn-scoped correction and raises `KeyError: 'i'` in `apply_corrections` (skills/debrief-meeting/scripts/build.py:57-69). A string `turns` combined with any correction raises `TypeError: string indices must be integers`. A UTF-16 `transcript.json` raises a Unicode decode error. Each ends in a traceback, exit 1.
- Finding 31: a string `turns` with no corrections builds a page and exits 0. The page looks empty and nothing says why.

PRD 00107 added the current checks and asked for consumed fields to be validated; the turn fields were missed.

If unchanged: hand-edited files give ugly tracebacks, and a broken `turns` value gives an empty-looking debrief with no error.

## Solution

Add a function `check_turns(turns, source)` to `build.py`. `main` calls it right after the existing `turns` key check, before `load_extract`, so a bad transcript is refused before any warning or output. It exits through the existing one-line error path (exit 1, no traceback, no output file) with exactly one of these messages:

- `turns` is not a list: `<source> has a malformed 'turns' value: expected a list of turn objects`
- an element is not an object, or its `i` is not an integer, or its `text` is not a string: `<source> has a malformed turn at position <n>: each turn needs an integer 'i' and a string 'text'`

`<source>` is the path of `transcript.json` and `<n>` is the element's 0-based position in the list. A boolean `i` is not an integer here. An empty list is valid (an existing test builds from `{"turns": []}`). Other turn fields are not checked.

Both file reads in `build.py` (`transcript.json` in `main`, `extract.json` in `load_extract`) also catch the decode error and exit with `<file> is not UTF-8 text: <error>`, where `<error>` is the decoder's one-line message.

`apply_corrections` does not change. Its unit tests pass turns without `i` directly, and that stays valid because the shape check lives at the CLI boundary.

## Requirements

### Must have
- `{"turns": "abc"}` exits 1 with the `malformed 'turns' value` message and writes no page, with and without an `extract.json` that holds corrections.
- A turn that is not an object, lacks `i`, has a non-integer or boolean `i`, lacks `text`, or has a non-string `text` exits 1 with the `malformed turn at position <n>` message naming its position, and writes no page.
- A UTF-16 `transcript.json` or `extract.json` exits 1 with the `is not UTF-8 text` message naming that file, and writes no page.
- Valid transcripts build as before.
- Three existing build tests write turns without `i`. Their fixtures gain `"i": 0`, because `parse.py` always writes `i` and those fixtures predate the shape check: `test_warns_about_correction_matching_nothing`, `test_no_transcript_text_can_reach_the_html_tokenizer`, `test_backslash_correction_produces_page_without_regex_error`. Their assertions do not change.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **debrief-meeting**: `build.py` refuses a `transcript.json` whose `turns` is not a list of turns with an integer `i` and a string `text`, and a `transcript.json` or `extract.json` that is not UTF-8, with a one-line error and exit 1, instead of a traceback or an empty-looking page.
  ```

### Nice to have
- None.

## Implementation

### Module: build input checks
- **Location**: `skills/debrief-meeting/scripts/build.py`, `skills/debrief-meeting/scripts/test_debrief_build.py`, `CHANGELOG.md`
- **Responsibility**: Refuse a malformed `turns` value or a non-UTF-8 input file before any output.
- **Exports**: new function `check_turns`.
- New symbols: `check_turns`, `test_turns_value_that_is_not_a_list_exits_with_single_line_message`, `test_malformed_turn_exits_with_single_line_message_naming_its_position`, `test_non_utf8_transcript_json_exits_with_single_line_message`, `test_non_utf8_extract_json_exits_with_single_line_message`
- **Risk**: A hand-written `transcript.json` that omits `i` and used to build (with no turn-scoped correction) is now refused. `parse.py` always writes `i`, so only hand-made files are affected, and the message names the turn to fix.

### Dependencies
- build input checks: No dependencies (foundation)

## Test Strategy

Add the four tests to `skills/debrief-meeting/scripts/test_debrief_build.py`, beside `test_transcript_json_missing_turns_key_exits_with_single_line_message`, in the same in-process style: point `build.TEMPLATE` at `_make_template`, call `main` under `pytest.raises(SystemExit)`, and assert a truthy code, one line, the file path in the message, no `Traceback`, and no `debrief.html`.

- `test_turns_value_that_is_not_a_list_exits_with_single_line_message`: parametrize over no `extract.json` and an `extract.json` with one correction; assert `malformed 'turns' value`.
- `test_malformed_turn_exits_with_single_line_message_naming_its_position`: put a valid turn `{"i": 0, "text": "ok"}` at position 0 and a bad one at position 1, parametrized over `{"text": "hi"}`, `{"i": "1", "text": "hi"}`, `{"i": true, "text": "hi"}`, `{"i": 1}`, `{"i": 1, "text": null}` and the string `"hi"`; assert `malformed turn at position 1`. Add an `extract.json` with a correction scoped to turn 0 so the missing-`i` case would have hit the old key error.
- The two UTF-8 tests write the file with UTF-16 encoding and assert `is not UTF-8 text` and the file path.

The findings' evidence, verbatim. Both are **mocked**: heidi built the fixtures by hand rather than from a real export.

```
Finding 30 - Evidence (mocked fixtures): Quoted tracebacks, rc 1.
Finding 31 - Evidence (mocked): `wrote .../b6b.html (92 kB)` rc 0.
```

Re-run on 2026-12-10 with `python3 -I build.py <dir> --out <file>` on hand-made fixtures (paths shortened):

```
turns [{"text": "hello world"}] + correction {"turn": 0} -> KeyError: 'i'                                        (exit 1)
turns "abc" + correction                                 -> TypeError: string indices must be integers, not 'str' (exit 1)
turns "abc", no extract.json                             -> wrote .../out.html (92 kB)                             (exit 0)
transcript.json written as UTF-16                        -> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte (exit 1)
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_turns_value_that_is_not_a_list_exits_with_single_line_message`, `test_malformed_turn_exits_with_single_line_message_naming_its_position`, `test_non_utf8_transcript_json_exits_with_single_line_message` and `test_non_utf8_extract_json_exits_with_single_line_message`; watch them fail - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_debrief_build.py -k "not_a_list or naming_its_position or non_utf8"` fails on the unmodified code.
- [ ] Add `check_turns`, call it from `main`, catch the decode error on both reads, and add `"i": 0` to the three existing fixtures named in the requirements (depends on: previous task) - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_debrief_build.py` passes.
- [ ] Add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n -F "is not a list of turns with an integer" CHANGELOG.md` matches.

## Constraints

- Resume 2026-12-27: the code is already on this branch and no reviewer has seen it: `062959ae` (tests) and `f62bf604` (fix, CHANGELOG line). Do not build it again and do not write the tests again.
- Run the gates, then run every review lens on `2343509d..f62bf604`. The PRD is done only after that review.
- The last gate stopped on `use-qwen` runtime-budget tests at a machine load of 60 to 80. The cause of the load is gone.

## Success Criteria

- `uv run pytest skills/debrief-meeting/scripts` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
