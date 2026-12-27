---
design: skip
default_model: opus
model_tier_rationale: Security fix with a byte-level HTML escaping contract and a path-containment predicate for image embedding.
---
# copy-rich-text passes unescaped HTML and inlines local files

Source: agoge run 2026-12-06, finding 12 of 34 (MEDIUM, mocked, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

The Markdown path of `copy_rich.py` builds HTML with regular expressions and never escapes what it copies from the input.

- Link text and link URLs go into the HTML as they are (`_inline_markdown`, skills/copy-rich-text/scripts/copy_rich.py:519-572). A quote in a URL breaks out of the `href` attribute, a `javascript:` URL stays clickable, and the emphasis rules run inside URLs, so `__` in a URL becomes a `<b>` tag inside the attribute.
- Text is not escaped either. A `<script>` tag (or any tag that `is_html` does not list) in Markdown input reaches the clipboard document as live HTML.
- An image `![alt](path)` reads any local file the path names and inlines its bytes as a base64 data URI, whatever the file is and wherever it sits (`_render_image`, skills/copy-rich-text/scripts/copy_rich.py:498-516).

If unchanged: content an agent copies from untrusted text can carry active HTML into Teams or Outlook, or carry a local secret file into a pasted message. Teams likely sanitizes some of this; that was not tested.

## Solution

All rules below apply to the Markdown path, that is, when `is_html` is false and `markdown_to_html` renders the input (skills/copy-rich-text/scripts/copy_rich.py:687-690). Input that `is_html` detects as HTML is still copied as given (option B, a sanitizer for that path, was not chosen); SKILL.md says so.

**Text.** Every piece of Markdown source text that becomes HTML text content is HTML-escaped: `<` renders as `&lt;`, `>` as `&gt;`, `&` as `&amp;`. This covers paragraphs, headings, list items, blockquotes, table cells, and link text. Bold, italic, strikethrough, and inline code still render as `<b>`, `<i>`, `<s>`, and `<code>`. Fenced and inline code keep their current escaping.

**Links** `[text](url)`. The URL is stripped of surrounding whitespace.

- When the URL starts with `http:`, `https:` or `mailto:` (case-insensitive), the link renders as `<a href="URL">TEXT</a>`. URL is the URL escaped with the standard library HTML escape and quote escaping on (`"` becomes `&quot;`). The emphasis rules never run inside the URL, so `https://example.com/a__b__c` stays `https://example.com/a__b__c` in the `href`. TEXT is the link text with the same escaping and emphasis as other text, so `[**PROJ-1**](https://example.com/x)` still renders `<a href="https://example.com/x"><b>PROJ-1</b></a>`.
- Any other URL (for example `javascript:`, `vbscript:`, `data:`, `file:`, a relative path, or a `#` anchor) renders as TEXT only, as plain inline text with no `<a>` element. The URL is dropped.

**Images** `![alt](src)`. The alt text is escaped with quote escaping on in the `alt` attribute. The src is stripped of surrounding whitespace.

- A src that starts with `http:` or `https:` (case-insensitive) renders `<img src="SRC" alt="ALT">`, with SRC escaped with quote escaping on.
- A src that starts with `data:image/` (case-insensitive) renders the same way.
- Any other src is a local path. It is embedded as `<img src="data:<mime>;base64,<bytes>" alt="ALT">` only when all of these hold:
  1. the input came from `-f FILE`, which sets the image root to the directory of FILE. Argument input and stdin (`-`) set no image root, so they never embed a local file. Decided: no current-directory fallback, because the documented workflow already uses `-f`.
  2. After `~` expansion, a relative src is joined to the image root (not to the current directory). The result is resolved with symlinks followed and lies inside the image root, resolved the same way (so `/tmp` and `/private/tmp` on macOS compare equal).
  3. The resolved path is a regular file.
  4. The MIME type that the standard library guesses from the file name starts with `image/`.
- A local src that fails condition 1, 2 or 4 renders the escaped text `[image not embedded: SRC]`. The script also prints one line to stderr: `Warning: image not embedded (only image files under the input file's directory are embedded): SRC`. A src inside the image root that is not a file keeps the existing marker, now escaped: `[image not found: SRC]`.

`markdown_to_html` takes a new keyword argument `image_root` (a path or `None`, default `None`). `main` passes the directory of the `-f` file. It passes `None` for argument and stdin input. The root flows to every place that renders images, including table cells (`_render_table`).

`auto_link_jira_keys` and `JIRA_BASE_URL` are not changed: the base URL comes from the operator's environment, not from the copied content.

## Requirements

### Must have
- A link URL cannot add an attribute or break out of `href`: a URL that contains `"` renders it as `&quot;` inside `href`.
- Only `http:`, `https:` and `mailto:` links render as `<a>` elements. Every other link renders as its plain text.
- Emphasis markers inside a link URL or image src never produce tags inside an attribute.
- `<`, `>` and `&` in Markdown text render as entities. No raw `<script>` reaches the output of `markdown_to_html`.
- A local image is embedded only from `-f` input, only from inside the input file's directory after symlinks are resolved, and only with an `image/` MIME type. Otherwise it renders `[image not embedded: SRC]` and warns once on stderr.
- Tests never write the real clipboard: they call `markdown_to_html` directly, or patch `copy_html_as_rich_text` when they drive `main`. Run them with `uv run`. The system `python3` imports AppKit and writes the real clipboard.
- SKILL.md describes the link scheme allowlist, the image rule, and that HTML input is copied as given. Its "Validating changes" steps copy `assets/test_payload.md` to `/tmp/test_payload.md` first, so section 10's `/tmp/checker.png` sits under the input file's directory.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **copy-rich-text**: Markdown input is HTML-escaped, only http, https and mailto links stay clickable, and a local image is embedded only from inside the `-f` input file's directory and only when it is an image file; argument and stdin input embed no local files.
  ```

### Nice to have
- None.

## Implementation

### Module: copy_rich
- **Location**: `skills/copy-rich-text/scripts/copy_rich.py`, `skills/copy-rich-text/scripts/test_copy_rich.py`, `skills/copy-rich-text/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Escape Markdown-derived HTML, allowlist link schemes, and contain local image embedding to the input file's directory.
- **Exports**: `markdown_to_html` gains the keyword argument `image_root`; `main` passes it.
- New symbols: `image_root`, `MarkdownSafetyTests`, `test_link_url_cannot_break_out_of_href_attribute`, `test_link_with_disallowed_scheme_renders_as_plain_text`, `test_link_with_allowed_scheme_keeps_url_verbatim`, `test_raw_html_in_markdown_text_is_escaped`, `test_image_alt_and_remote_src_are_attribute_escaped`, `test_image_outside_input_directory_is_not_embedded`, `test_non_image_file_inside_input_directory_is_not_embedded`, `test_image_symlink_escaping_input_directory_is_not_embedded`, `test_image_under_input_directory_is_embedded`, `test_local_image_without_input_file_is_not_embedded`, `test_file_input_embeds_images_from_its_own_directory`, `test_argument_input_never_embeds_local_images`
- **Risk**: Rendering changes for valid input. Markdown that relied on inline tags that `is_html` does not detect (for example `<u>` or `<sup>`) now shows them as literal text. A written entity such as `&nbsp;` shows as text. Relative or anchor links lose their link. A screenshot outside the input file's directory (for example on the Desktop) is no longer embedded; the agent must copy it next to the `-f` file. Relative image paths now resolve against the input file's directory, not the current directory. HTML input detected by `is_html` keeps passing through unescaped; option B (a sanitizer) would close that path.

### Dependencies
- copy_rich: No dependencies (foundation)

## Test Strategy

Add the tests as methods of a new `MarkdownSafetyTests` class in `skills/copy-rich-text/scripts/test_copy_rich.py`. Plant files in a temporary directory: an image root directory "in", a file "pic.png" inside it (any bytes), a file "secret.txt" inside it, the files "outside.png" and "outside.txt" beside "in", and a symlink "in/link.png" that points to "../outside.png". Assert on the exact strings from the Solution: the `&quot;` form inside `href`, the absence of `<a ` for disallowed schemes, `&lt;script&gt;`, `data:image/png;base64,` plus the base64 of the planted bytes for the embedded case, and `[image not embedded:` with no "base64" anywhere in the output for each refused case. The two `main` tests patch the argument vector and `copy_html_as_rich_text` (as the existing `test_help_flag_prints_usage_without_touching_clipboard` does) and inspect the HTML passed to the patch.

The finding's evidence, verbatim. It is **mocked**: shims replaced `pbcopy` and the real clipboard was untouched, and no paste into Teams or Outlook ran. Whether Teams sanitizes any of this was not tested. The real check runs on a macOS machine with PyObjC: copy the payload with `-f` and paste it into Teams and Outlook.

```
Evidence (mocked, shims hit, real clipboard untouched): `[x](" onmouseover="window.__m=1)` became `<a href="" onmouseover="window.<b>m=1">`. `markdown_to_html('![a](<S>/outside.txt)')` embedded the planted file's bytes in base64.
```

Re-run on 2026-12-10 under `uv run`, calling `markdown_to_html` only (no clipboard):

```
[x](" onmouseover="window.__m=1)            -> <a href="" onmouseover="window.__m=1">x</a><br>
[**PROJ-1**](https://example.com/a__b__c)   -> <a href="https://example.com/a<b>b</b>c"><b>PROJ-1</b></a><br>
Hello <script>alert(1)</script> & bye       -> Hello <script>alert(1)</script> & bye<br>
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_link_url_cannot_break_out_of_href_attribute`, `test_link_with_disallowed_scheme_renders_as_plain_text`, `test_link_with_allowed_scheme_keeps_url_verbatim`, `test_raw_html_in_markdown_text_is_escaped` and `test_image_alt_and_remote_src_are_attribute_escaped`; watch them fail - Acceptance: `uv run pytest skills/copy-rich-text/scripts/test_copy_rich.py -k "href_attribute or disallowed_scheme or allowed_scheme_keeps or raw_html_in_markdown or attribute_escaped"` fails on the unmodified code.
- [ ] Escape Markdown text, escape attribute values, and allowlist link schemes in `_inline_markdown` and `_render_image` (depends on: previous task) - Acceptance: the same command passes, and `uv run pytest skills/copy-rich-text/scripts/test_copy_rich.py` passes.
- [ ] Add `test_image_outside_input_directory_is_not_embedded`, `test_non_image_file_inside_input_directory_is_not_embedded`, `test_image_symlink_escaping_input_directory_is_not_embedded`, `test_image_under_input_directory_is_embedded`, `test_local_image_without_input_file_is_not_embedded`, `test_file_input_embeds_images_from_its_own_directory` and `test_argument_input_never_embeds_local_images`; watch them fail - Acceptance: `uv run pytest skills/copy-rich-text/scripts/test_copy_rich.py -k "embedded or embeds"` fails on the code from the previous task.
- [ ] Add the `image_root` keyword argument to `markdown_to_html`, pass it from `main` for `-f` input only, and apply the containment, file and MIME checks with the marker and stderr warning (depends on: previous task) - Acceptance: `uv run pytest skills/copy-rich-text/scripts/test_copy_rich.py` passes.
- [ ] Update `skills/copy-rich-text/SKILL.md` (link allowlist, image rule, HTML input copied as given, the `/tmp/test_payload.md` copy step) and add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n "image not embedded|mailto" skills/copy-rich-text/SKILL.md` and `rg -n "only http, https and mailto links stay clickable" CHANGELOG.md` both match, and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/copy-rich-text` exits 0.

## Success Criteria

- `uv run pytest skills/copy-rich-text/scripts/test_copy_rich.py` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
