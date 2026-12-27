---
eligibility: test -f docs/dev/project-management/prds/done/00234-importers-traceback-on-conversion-errors-v1.md
design: skip
default_model: sonnet
model_tier_rationale: exact parser code given and proven on Python 3.10, 3.13 and 3.15, additive tests
---
# The Confluence importer drops code, panels, images and the text after a panel

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, findings 2, 3 and 22.

## Problem

`confluence_to_md.py` loses content and reports success. Confluence stores code and link text in `<![CDATA[...]]>`, which the parser ignores, so each code block comes out empty. A panel is skipped on purpose, and a panel that holds a code block never ends the skip, so the rest of the page is missing. Images vanish without a message. The settings of a macro appear as text: a status reads "GreenDONE", and a code block of our own exporter gets the language `Confluence`, which is the name of its theme.

## Solution

Read CDATA through the parser hook for it, replace the skip flag with a stack of open macros, write a panel as a quote and an image as a placeholder, and use a macro setting only where it is content (the language of a code block, the title of a panel or status).

## Requirements

### Must have
- The text of a CDATA section is handled as normal text, in a code block and in a link.
- Text after a panel is kept, also when the panel holds a code block or another macro.
- An `info`, `note`, `warning` or `tip` panel becomes a quote that starts with its kind and, when set, its title: `> **Warning:** **Careful** Never run this.`. Each line of the panel starts with `>`. An empty panel gives no output.
- A panel inside a table cell leaves its plain text in the cell.
- An image becomes `[Image: Wide.png]`, with the attachment name or the URL.
- A `status` macro becomes its title only. All other macro settings are dropped. The fence language is the `language` setting only.
- A pipe in a table cell is written as `\|`.
- A `toc` macro still gives no output.
- A `CHANGELOG.md` entry under `Fixed`, and one sentence in `SKILL.md` on panels and images.

### Nice to have
- None.

## Implementation

### Module: importer
- **Location**: `skills/publish-confluence-docs/scripts/confluence_to_md.py`
- **Responsibility**: convert Confluence storage format to Markdown
- **Exports**: `ConfluenceToMd`, `convert()`, `main()`
- New symbols: `unknown_decl`, `PANELS`, `self.macros`, `self.parameter`

`HTMLParser` calls `unknown_decl` with `CDATA[` plus the text:

```python
def unknown_decl(self, data):
    # Confluence keeps code and link text in <![CDATA[...]]>
    if data.startswith("CDATA["):
        self.handle_data(data[len("CDATA["):])
```

The attributes for the skip flag and the macro name go. `self.macros` holds the open macros, innermost last, each as `[name, start, title]`, where `start` is the length of `self.md` after a flush at the start tag. At the end tag of a macro, flush and pop the entry. For a name in `PANELS`:

```python
body = re.sub(r"\n{3,}", "\n\n", "".join(self.md[start:])).strip()
del self.md[start:]
if body or title:
    label = f"**{name.title()}:** " + (f"**{title}** " if title else "")
    quoted = "\n".join(f"> {line}".rstrip() for line in (label + body).split("\n"))
    self.md.append(f"\n\n{quoted}\n\n")
```

`self.parameter` holds the `ac:name` of the open `ac:parameter`, else an empty text. While it is set, the text handler stores `language` as the fence language of a code macro, adds `title` to the title of the innermost macro, and drops the rest. The start tags `ri:attachment` and `ri:url` inside `ac:image` emit the placeholder from `ri:filename` and `ri:value`.

### Module: tests
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_portability.py`
- **Responsibility**: importer behavior
- **Exports**: none

### Module: docs
- **Location**: `skills/publish-confluence-docs/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: user-visible behavior
- **Exports**: none

### Dependencies
- importer: no dependencies
- tests: depends on [importer]
- docs: depends on [importer]

## Tasks

### Phase 0: Foundation
- [ ] Read CDATA, keep a macro stack and drop macro settings in `skills/publish-confluence-docs/scripts/confluence_to_md.py`, with tests in `skills/publish-confluence-docs/tests/test_confluence_portability.py`: a code block with `<`, `>` and two lines, a link with CDATA text, a heading after a panel that holds a code block, a code block that `md_to_confluence.py` wrote (language `bash`, not `Confluence`), a status macro. Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py` passes, and the new tests fail on the old code.

### Phase 1: Core
- [ ] Write panels as quotes, images as placeholders and pipes in cells escaped, with tests: a titled warning with a list and a code block, an empty panel, a panel in a table cell, an attachment and a URL image, a cell with a pipe (depends on: Phase 0). Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_portability.py` passes, and the new tests fail on the old code.
- [ ] Add the sentence to `skills/publish-confluence-docs/SKILL.md` and the entry to `CHANGELOG.md` (depends on: Phase 0). Acceptance: `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs` exits 0.

## Success Criteria

- The tests named above pass on Python 3.12 and later.
- Markdown to Confluence and back keeps the text and the language of a code block.
