---
eligibility: test -f docs/dev/project-management/prds/done/00234-importers-traceback-on-conversion-errors-v1.md
design: skip
default_model: sonnet
model_tier_rationale: exact functions given and proven in a throwaway build, additive tests
---
# Word links, code marks, table pipes and list numbers do not survive the converters

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, findings 4, 19, 20 and 21.

## Problem

`docx_to_md.py` reads the runs of a paragraph, and a link is not a run, so the link disappears together with its words. Both Markdown converters treat asterisks inside code marks as italics: `` `*.tmp` `` gives invalid Confluence markup and loses characters in Word. Both split a table row at an escaped pipe, and Word drops the last cell. In Confluence, each numbered step from Word is a list of its own and starts at 1, and nested points move to the top level.

## Solution

Walk runs and links in order in the Word importer. Take code marks out of the text before other marks are read. Split a row only at pipes that are not escaped. Collect a whole list, blank lines included, and write it nested by its indentation.

## Requirements

### Must have
- A web link in a Word paragraph or list item becomes `[text](address)`. A link inside the document becomes its text.
- The text in code marks reaches Confluence and Word unchanged. The Confluence markup is valid XML. Word shows code text in the code font without the marks.
- A cell with `\|` stays one cell and shows `|`, in Confluence and in Word.
- Word list items that follow each other have no blank line between them in the Markdown.
- In Confluence, items with a blank line between them stay in one list, and an item with an indentation of two or more spaces below its parent becomes a nested list inside the item of the parent. A change between numbers and bullets on one level starts a new list.
- A `CHANGELOG.md` entry under `Fixed` for each script.

### Nice to have
- None.

## Implementation

### Module: word-importer
- **Location**: `skills/publish-confluence-docs/scripts/docx_to_md.py`
- **Responsibility**: convert Word to Markdown
- **Exports**: `para_to_md()`, `convert()`, `main()`
- New symbols: `link_to_md`

`Hyperlink` comes from `docx.text.hyperlink` (unverified library claim), and `iter_inner_content()` of a paragraph gives runs and links in order (unverified library claim).

```python
def link_to_md(link) -> str:
    return f"[{link.text}]({link.url})" if link.address else link.text
```

List items use the joined text of runs and links without bold and italic marks, as today. Headings keep the paragraph text. In `convert()`, remove the blank line before an item when the previous line starts with the same marker, `- ` or `1. `.

### Module: confluence-exporter
- **Location**: `skills/publish-confluence-docs/scripts/md_to_confluence.py`
- **Responsibility**: convert Markdown to Confluence storage format
- **Exports**: `inline_format()`, `convert_table()`, `convert()`, `main()`
- New symbols: `split_row`, `convert_list`, `ITEM_RE`

`inline_format()` replaces each code span with a numbered mark, runs its other rules, and puts the spans back:

```python
spans = []
text = re.sub(r"`([^`]+)`", lambda m: spans.append(m[1]) or f"\0{len(spans) - 1}\0", text)
# bold, italic and link rules as today
return re.sub(r"\0(\d+)\0", lambda m: f"<code>{spans[int(m[1])]}</code>", text)
```

```python
def split_row(line: str) -> list:
    row = re.sub(r"^\||(?<!\\)\|$", "", line.strip())
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", row)]
```

`convert_list()` takes items as `(indent, "ul" or "ol", text)`:

```python
out, stack = [], []  # open lists as (indent, kind)
for indent, kind, text in items:
    while len(stack) > 1 and indent < stack[-1][0]:
        out.append(f"</li></{stack.pop()[1]}>")
    if not stack or indent > stack[-1][0] + 1:
        out.append(f"<{kind}>")
        stack.append((indent, kind))
    else:
        out.append("</li>")
        if kind != stack[-1][1]:
            out.append(f"</{stack[-1][1]}><{kind}>")
            stack[-1] = (stack[-1][0], kind)
    out.append(f"<li>{inline_format(escape_html(text))}")
while stack:
    out.append(f"</li></{stack.pop()[1]}>")
return "".join(out)
```

In `convert()`, a line that fits `ITEM_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")` starts a list. The list takes each next item, and a blank line when the next line with text is an item too. Tabs count as four spaces. The old list state and its two branches go.

### Module: word-exporter
- **Location**: `skills/publish-confluence-docs/scripts/md_to_docx.py`
- **Responsibility**: convert Markdown to Word
- **Exports**: `parse_table_block()`, `convert()`, `main()`
- New symbols: `split_row`

The function `split_row` is the same as in the Confluence exporter, because each script runs alone. The inline split of a paragraph takes code marks first, `` (`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*) ``, and a code part becomes a run in `FONT_CODE`.

### Module: tests
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_portability.py`
- **Responsibility**: converter behavior
- **Exports**: none

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- word-importer: no dependencies
- confluence-exporter: no dependencies
- word-exporter: no dependencies
- tests: depends on [word-importer, confluence-exporter, word-exporter]
- changelog: depends on [word-importer, confluence-exporter, word-exporter]

## Tasks

### Phase 0: Foundation
- [ ] Keep links and list spacing in `skills/publish-confluence-docs/scripts/docx_to_md.py`, with tests: a link in the middle of a sentence, a paragraph that is only a link, a link inside the document, a link in a list item, three numbered steps. Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py` passes, and the new tests fail on the old code.
- [ ] Protect code marks and escaped pipes in `skills/publish-confluence-docs/scripts/md_to_confluence.py` and `skills/publish-confluence-docs/scripts/md_to_docx.py`, with tests: two code spans with asterisks in one line parse as XML and keep their text, bold text around a code span, a cell with an escaped pipe in both formats. Acceptance: as the first task.

### Phase 1: Core
- [ ] Write whole nested lists in `skills/publish-confluence-docs/scripts/md_to_confluence.py`, with tests: three steps with blank lines give one numbered list, a bullet below a step is inside its item, three levels, a change of kind on one level, text after a list (depends on: Phase 0). Acceptance: as the first task.
- [ ] Add the `CHANGELOG.md` entries (depends on: Phase 0). Acceptance: `rg "publish-confluence-docs" CHANGELOG.md` shows them under `[Unreleased]`.

## Success Criteria

- The tests named above pass on Python 3.12 and later.
