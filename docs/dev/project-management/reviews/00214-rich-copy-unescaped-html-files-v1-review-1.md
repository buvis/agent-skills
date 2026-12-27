---
head_sha: 907519e1132aec00fbbd90365bbe2e46d0c8addd
reviewers: alice, blake, eve, bob
---

## Alice

**00214-rich-copy-unescaped-html-files-v1-c1**
[ALICE] 🟡 `_inline_markdown` grew to 68 lines, over the 50-line limit, due to new stash helpers | File: skills/copy-rich-text/scripts/copy_rich.py:544 | Task: 2
[ALICE] ⚪ New docstring line in `_render_image` is 118 chars, over ruff's 100-char limit (new E501) | File: skills/copy-rich-text/scripts/copy_rich.py:516 | Task: 2

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: fail
R13: pass

## Blake

**00214-rich-copy-unescaped-html-files-v1-c1**
[BLAKE] ✅ No issues found

B1-B19: all pass.

## Eve

**00214-rich-copy-unescaped-html-files-v1-c1**

FIX (13), VERIFY (2), KNOWN (7):

FIX:
- 🟡 A relative image src resolves against the working directory, not the image root; PRD Solution (Images, condition 2) says it joins to the input file's directory. SKILL.md documents the wrong behavior too. | skills/copy-rich-text/scripts/copy_rich.py:524
- 🟡 Any `data:` URI is kept as an image source; the PRD allows only `data:image/`. No test touches the `data:` branch. | skills/copy-rich-text/scripts/copy_rich.py:521
- ⚪ The link URL and the image src are not stripped of surrounding whitespace, though the PRD strips both. | skills/copy-rich-text/scripts/copy_rich.py:578
- ⚪ The stderr warning text does not match the PRD's prescribed line, and the tests only assert it is non-empty. | skills/copy-rich-text/scripts/copy_rich.py:531
- 🟡 SKILL.md does not say that HTML input is copied as given with nothing escaped and the link/image rules skipped. | skills/copy-rich-text/SKILL.md:115
- 🟡 Marker escaping for `[image not embedded: ...]` / `[image not found: ...]` is not pinned by any test. | skills/copy-rich-text/scripts/copy_rich.py:536
- 🟡 `_attribute_source` is not pinned by any test. | skills/copy-rich-text/scripts/copy_rich.py:565
- ⚪ The image-root threading through table cells, list items, headings and blockquotes is not pinned by any test. | skills/copy-rich-text/scripts/copy_rich.py:161
- ⚪ The disallowed-scheme test does not pin that the bare URL text itself is dropped. | skills/copy-rich-text/scripts/test_copy_rich.py:241
- ⚪ Case-insensitive matching of allowed link/image schemes is not pinned by any test. | skills/copy-rich-text/scripts/copy_rich.py:506
- ⚪ One docstring line in `_render_image` is 118 characters, over ruff's 100-char limit (new E501; ruff excludes `skills/`). | skills/copy-rich-text/scripts/copy_rich.py:516
- ⚪ The CHANGELOG carries two entries in the implementer's own words rather than the PRD's prescribed single line. | CHANGELOG.md:37
- ⚪ `self.assertEqual(copy_rich.markdown_to_html(""), "")` does not test escaping. | skills/copy-rich-text/scripts/test_copy_rich.py:287

VERIFY:
- The full gate was red in the working tree because the PRD move (backlog -> wip) was not staged in the index (index vs tree mismatch), not because of these 4 changed files. Resolved by the orchestrator: staged the move as commit 907519e; the full `uv run python scripts/gate.py` suite then passed (5430 passed, 0 failed, 12 skipped).
- No real paste was done into Teams or Outlook (manual acceptance step, out of scope for this lane).

KNOWN:
- HTML input is not sanitized: a tag not in `is_html`'s list moves the whole input to the pass-through path, skipping escaping/allowlist/containment. PRD did not choose a sanitizer for that path.
- `auto_link_jira_keys` can write `<a>` inside a generated `<img>` attribute with `JIRA_BASE_URL` set; pre-existing, outside this PRD's scope.
- `<strong>`, `<em>`, `<u>` and written HTML entities in Markdown-path input show as literal text; PRD Risk section accepts this.
- A literal NUL placeholder in input is an existing assumption shared with `_FENCE_PLACEHOLDER`.
- Image containment is by guessed MIME type from the file name, per PRD condition 4.
- The card given to the implementor held only the PRD's Problem and task list, not its Solution/Must-have/Test-Strategy; several FIX items follow from that card-generation gap, outside this diff.
- Tests sit in `MarkdownEscapingTests`/`LocalImageEmbeddingTests`, not the PRD's named `MarkdownSafetyTests`; no gate reads the class name.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Bob

**00214-rich-copy-unescaped-html-files-v1-c1**
[BOB] 🟡 An in-directory path with an image extension that is missing or is a directory returns `[image not found: ...]` without the documented warning. | File: skills/copy-rich-text/scripts/copy_rich.py:538 | Task: 4
[BOB] 🟡 `_inline_markdown` spans 68 lines, exceeding the 50-line limit. | File: skills/copy-rich-text/scripts/copy_rich.py:545 | Task: 2
[BOB] ⚪ Cannot statically verify: the `/tmp/test_payload.md` copy step and HTML passthrough instructions. | File: skills/copy-rich-text/SKILL.md:113 | Task: 5
[BOB] ⚪ Cannot statically verify: every new test fails against its preceding implementation. | File: skills/copy-rich-text/scripts/test_copy_rich.py | Task: general
[BOB] ⚪ Cannot statically verify: stdin image handling has regression coverage. | File: skills/copy-rich-text/scripts/test_copy_rich.py | Task: 3
[BOB] ⚪ Cannot statically verify: both Python files meet the 800-line limit. | File: N/A | Task: general
[BOB] ⚪ Vulnerability discovery excluded from this static review. | File: N/A | Task: general

R1: fail (static sandbox, cannot run tests)
R2: fail (static sandbox)
R3: pass
R4: pass
R6: fail (static sandbox)
R7: fail (static sandbox)
R8: fail (static sandbox)
R9: fail (static sandbox)
R10: fail (static sandbox)
R11: pass
R12: fail
R13: fail (static sandbox, could not run wc -l)
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Unavailable this cycle: copilot backend model `gemini-3.8-flash` reported "not available"; retried with `GEMINI_BACKEND=gemini` (native CLI), which is not installed. One retry exhausted per the roster rule; lane counted as failed/unavailable.

Verdict: converged
Tests: 5430 passed, 0 failed, 12 skipped (fast-track batch suite, `uv run python scripts/gate.py`)
codex_rung_guard: not fired
