---
design: skip
default_model: sonnet
model_tier_rationale: One header check against a named constant before an existing read, with exact message text and in-process tests.
---
# debrief parse has no size cap on DOCX members

Source: agoge run 2026-12-06, finding 19 of 34 (LOW, verified, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`read_source` reads the whole `word/document.xml` member of a DOCX into memory in one call (skills/debrief-meeting/scripts/parse.py:49-60). Nothing checks how large the member unpacks to, so a small zip bomb inflates into memory before any parsing starts.

If unchanged: a hostile transcript file can exhaust memory. The input is usually the user's own meeting export, so this is unlikely.

## Solution

Add a module constant `MAX_DOCX_XML_BYTES = 200_000_000` (200 MB) to `parse.py`. In `read_source`, look up the `word/document.xml` entry in the archive before reading it. When its uncompressed size (as the zip directory states it) is greater than `MAX_DOCX_XML_BYTES`, exit through the existing one-line error path with exactly:

`<path>: word/document.xml unpacks to <size> bytes, over the <MAX_DOCX_XML_BYTES> byte limit`

where `<path>` is the transcript path and both numbers are plain integers. The exit code is 1, there is no traceback, and no `-debrief` directory is created (`main` creates it only after `normalize` returns). A member of exactly `MAX_DOCX_XML_BYTES` bytes is still read.

Why 200 MB. This is an estimate, not a measurement of real exports. A meeting produces about 1 KB of spoken text a minute. Word markup per transcript cue (paragraph, run, speaker and timestamp) adds roughly 0.5 to 1 KB, at about ten cues a minute, so a document grows by about 10 KB a minute, or 0.6 MB an hour. 200 MB then covers hundreds of hours, and still covers about 30 hours if the markup is ten times heavier than assumed. Memory stays bounded: the finding measured a peak RSS of about 4.3 times the member size (1,285,177,344 bytes for 300 MB), so the cap holds the peak near 860 MB.

A zip directory that understates the size must not get around the cap. An unbounded `archive.read` does not help: it inflates the whole member and only then cuts the result to the stated size (measured in review on 2026-12-27: 600 MB inflated for a stated size of 1,000 bytes, peak RSS 624 MB). So `read_source` opens the member and reads exactly the size it checked, which bounds the inflation of a stored or deflated member (the methods a DOCX uses). Known limit: a bzip2 or LZMA member with an understated size still inflates in full on a Python whose `zipfile` does not bound those two methods (measured on 3.9.6; 3.15.3 is bounded). The CRC check then fails and raises the bad-zip error, which `read_source` already turns into its `is not a readable .docx file` exit.

## Requirements

### Must have
- A DOCX whose `word/document.xml` unpacks to more than `MAX_DOCX_XML_BYTES` exits 1 with the one-line message above, no traceback, and no output directory.
- The size check runs before any byte of the member is inflated.
- A member of exactly `MAX_DOCX_XML_BYTES` bytes, and every smaller valid DOCX, parses as before.
- `MAX_DOCX_XML_BYTES` is `200_000_000`.
- `skills/debrief-meeting/SKILL.md`, in step 1 (Normalize), states that a DOCX whose document part unpacks to more than 200 MB is refused.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **debrief-meeting**: `parse.py` refuses a DOCX whose `word/document.xml` unpacks to more than 200 MB, with a one-line error and exit 1, instead of inflating it into memory.
  ```

### Nice to have
- None.

## Implementation

### Module: DOCX reader
- **Location**: `skills/debrief-meeting/scripts/parse.py`, `skills/debrief-meeting/scripts/test_parse.py`, `skills/debrief-meeting/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Refuse an oversized DOCX document member before inflating it.
- **Exports**: new constant `MAX_DOCX_XML_BYTES`.
- New symbols: `MAX_DOCX_XML_BYTES`, `test_exits_one_line_for_docx_member_over_size_cap`, `test_checks_docx_member_size_before_inflating_it`, `test_reads_docx_member_exactly_at_size_cap`, `test_docx_size_cap_allows_very_long_meetings`, `test_bounds_memory_for_docx_member_with_understated_size`
- **Risk**: A real export over 200 MB is refused. By the estimate above that needs a meeting of many hours with unusually heavy markup; the message names the limit, so the cause is clear. PRD 00219 also changes `parse.py` and `test_parse.py` and is ordered after this one.

### Dependencies
- DOCX reader: No dependencies (foundation)

## Test Strategy

Add the tests to `skills/debrief-meeting/scripts/test_parse.py`, beside `test_exits_one_line_no_traceback_for_docx_zip_missing_document_xml`. They run in process so the cap can be lowered: monkeypatch the module's `MAX_DOCX_XML_BYTES` to 1000 and write a DOCX with the standard zip module whose `word/document.xml` holds 2000 bytes of valid paragraph markup. Call `read_source` under `pytest.raises(SystemExit)` and assert the message is one line holding the path, `word/document.xml unpacks to 2000 bytes, over the 1000 byte limit`. For the before-inflating test, also monkeypatch the archive class's read method to raise an assertion error, and assert that the exit still comes from the size check. For the boundary test, make the member exactly 1000 bytes and assert the text comes back. The fourth test asserts the constant equals `200_000_000`.

The finding's evidence, verbatim (verified, real run):

```
Evidence (confirmed): A 300 MB deflated member gave rc 0, 3.56 s and a peak RSS of 1,285,177,344 bytes.
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_exits_one_line_for_docx_member_over_size_cap`, `test_checks_docx_member_size_before_inflating_it`, `test_reads_docx_member_exactly_at_size_cap` and `test_docx_size_cap_allows_very_long_meetings`; watch them fail - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_parse.py -k "size_cap or before_inflating"` fails on the unmodified code.
- [ ] Add `MAX_DOCX_XML_BYTES` and the size check in `read_source` (depends on: previous task) - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_parse.py` passes.
- [ ] State the 200 MB limit in `skills/debrief-meeting/SKILL.md` and add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n "200 MB" skills/debrief-meeting/SKILL.md CHANGELOG.md` matches in both files, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/debrief-meeting` exits 0.

## Constraints

- Resume 2026-12-27: the code exists on branch `fast-track/00218-debrief-docx-member-size-uncapped-v1-c1` and no reviewer has seen it: `dbc2cb47` (tests) and `b4791256` (fix, SKILL.md, CHANGELOG line). Cherry-pick both commits, in that order. Do not build it again.
- If `CHANGELOG.md` conflicts, keep the lines of both sides.
- Run the gates, then run every review lens on the two picked commits. The PRD is done only after that review.
- The last gate stopped on two `use-qwen` runtime-budget tests at a machine load of 52 to 60. The cause of the load is gone.

## Success Criteria

- `uv run pytest skills/debrief-meeting/scripts` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
