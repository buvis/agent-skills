---
eligibility: test -f docs/dev/project-management/prds/done/00234-importers-traceback-on-conversion-errors-v1.md
design: skip
default_model: sonnet
model_tier_rationale: exact expressions given, one function, additive tests
---
# The image embed step breaks on a path and adds an image again on a second run

Source: docs/dev/project-management/reviews/agoge-2026-12-27-triage.md, findings 43 and 44.

## Problem

`confluence_attach.py` names an attachment by the file name of a path. `confluence_embed_images.py` writes the whole path into the page, so the same arguments give a broken image, and the placeholder stays. A second run finds no placeholder and appends the image once more. Both cases exit 0 and report success.

## Solution

Use the file name of each argument, as the attach step does, and leave the page alone when it already shows the attachment.

## Requirements

### Must have
- `out/Wide.png` embeds the attachment `Wide.png` and replaces its placeholder.
- When the page has no placeholder for an image but already shows the attachment in an `ac:image`, the script prints `Wide.png is already on the page` and does not add it.
- A placeholder is replaced also when the page shows the attachment in another place.
- A link to the attachment does not count as a shown image.
- When no image changes the page, the script sends no update, prints `Nothing to update` and exits 0.
- A `CHANGELOG.md` entry under `Fixed`.

### Nice to have
- None.

## Implementation

### Module: embed
- **Location**: `skills/publish-confluence-docs/scripts/confluence_embed_images.py`
- **Responsibility**: put attached images into a page
- **Exports**: `image_tag()`, `main()`

`main()` passes `os.path.basename(img)` for each image. In the function that places one image, the branch without a placeholder first runs this search, and returns the content unchanged on a hit:

```python
shown = (r'<ac:image\b(?:(?!</ac:image>).)*<ri:attachment\b[^>]*\bri:filename="'
         + re.escape(html.escape(img, quote=True)) + '"')
re.search(shown, content, re.DOTALL)
```

`main()` compares the content before and after the loop, and skips the page update when they are equal.

### Module: tests
- **Location**: `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`
- **Responsibility**: command behavior against a local server
- **Exports**: none

### Module: changelog
- **Location**: `CHANGELOG.md`
- **Responsibility**: user-visible changes
- **Exports**: none

### Dependencies
- embed: no dependencies
- tests: depends on [embed]
- changelog: depends on [embed]

## Tasks

### Phase 0: Foundation
- [ ] Use the file name, skip an image that is shown, and skip an empty update, with one test for each line under "Must have" and the `CHANGELOG.md` entry. Acceptance: `uv run pytest skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` passes, and the tests for a path and for a second run fail on the old code.

## Success Criteria

- Two runs with the same arguments leave one copy of the image on the page.
