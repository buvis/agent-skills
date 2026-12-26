#!/usr/bin/env python3

"""Tests for copy_rich.py. Run from the skill folder: python3 -m unittest discover -s scripts -v"""

import base64
import io
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copy_rich  # noqa: E402


class MarkdownCodeBlockTests(unittest.TestCase):
    def test_fenced_code_pastes_with_immediate_teams_syntax_colors(self):
        rendered = copy_rich.markdown_to_html(
            'Before\n\n```python\nif value < 2:\n    print("ok")\n```\n\nAfter'
        )

        self.assertTrue(rendered.startswith('<span data-teams="true">'))
        self.assertTrue(rendered.endswith("</span>"))
        self.assertRegex(
            rendered,
            (
                r'<p>&nbsp;</p><p itemtype="http://schema\.skype\.com/'
                r'CodeBlockEditor" id="x_x_[0-9a-f]{32}">&nbsp;</p>'
            ),
        )
        self.assertRegex(
            rendered,
            (
                r'<pre class="language-python skipProofing" '
                r'itemid="codeBlockEditor-[0-9a-f-]{36}" '
                r'corrected="true" spellcheck="false">'
            ),
        )
        self.assertIn(
            '<span class="hljs-keyword">if</span>&nbsp;value&nbsp;&lt;&nbsp;2:',
            rendered,
        )
        self.assertIn(
            '<span class="hljs-function">print</span>'
            '(<span class="hljs-string">&quot;ok&quot;</span>)',
            rendered,
        )
        self.assertIn("</code></pre><p>&nbsp;</p>", rendered)
        self.assertNotIn("pasteSource", rendered)
        self.assertNotIn("```", rendered)

    def test_fenced_code_without_language_uses_plaintext(self):
        rendered = copy_rich.markdown_to_html("```\na = 1\n```")

        self.assertIn(
            '<pre class="language-plaintext skipProofing"',
            rendered,
        )

    def test_language_alias_uses_teams_supported_class(self):
        rendered = copy_rich.markdown_to_html(
            "```c++\nint main() { return 0; }\n```"
        )

        self.assertIn('class="language-cpp skipProofing"', rendered)
        self.assertIn('<span class="hljs-keyword">int</span>', rendered)

    def test_multiple_code_blocks_share_one_teams_clipboard_wrapper(self):
        rendered = copy_rich.markdown_to_html(
            "```python\npass\n```\n\n```sql\nselect 1\n```"
        )

        self.assertEqual(rendered.count('<span data-teams="true">'), 1)
        block_ids = re.findall(r'itemid="(codeBlockEditor-[0-9a-f-]+)"', rendered)
        self.assertEqual(len(block_ids), 2)
        self.assertEqual(len(set(block_ids)), 2)

    def test_colored_code_requires_pygments(self):
        with (
            patch.object(copy_rich, "lex", None),
            patch.object(copy_rich, "get_lexer_by_name", None),
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "Pygments is required.*immediate Teams syntax highlighting",
            ):
                copy_rich.markdown_to_html("```python\npass\n```")

    def test_cli_reports_missing_pygments_without_traceback(self):
        stderr = io.StringIO()

        with (
            patch.object(
                copy_rich.sys,
                "argv",
                ["copy_rich.py", "```python\npass\n```"],
            ),
            patch.object(copy_rich, "lex", None),
            patch.object(copy_rich, "get_lexer_by_name", None),
            redirect_stderr(stderr),
        ):
            with self.assertRaises(SystemExit) as exit_context:
                copy_rich.main()

        self.assertEqual(exit_context.exception.code, 1)
        self.assertIn("Error: Pygments is required", stderr.getvalue())

    def test_help_flag_prints_usage_without_touching_clipboard(self):
        for flag in ("-h", "--help"):
            stdout = io.StringIO()
            with (
                patch.object(copy_rich.sys, "argv", ["copy_rich.py", flag]),
                patch.object(copy_rich, "copy_html_as_rich_text") as copy,
                redirect_stdout(stdout),
            ):
                with self.assertRaises(SystemExit) as exit_context:
                    copy_rich.main()
            self.assertEqual(exit_context.exception.code, 0)
            self.assertIn("Usage:", stdout.getvalue())
            copy.assert_not_called()

    def test_unknown_fence_language_fails_instead_of_claiming_highlighting(self):
        with self.assertRaisesRegex(
            RuntimeError, "No Pygments lexer is available.*madeuplang"
        ):
            copy_rich.markdown_to_html("```madeuplang\nvalue\n```")

    def test_html_inside_fence_is_detected_as_markdown(self):
        content = "```html\n<div>Hello</div>\n```"

        self.assertFalse(copy_rich.is_html(content))
        rendered = copy_rich.markdown_to_html(content)
        self.assertIn('class="language-html skipProofing"', rendered)
        self.assertIn("&lt;<span class=\"hljs-keyword\">div</span>&gt;", rendered)

    def test_jira_keys_stay_plain_text_without_base_url(self):
        rendered = copy_rich.markdown_to_html("Issue PROJ-1234 is open")

        with patch.object(copy_rich, "JIRA_BASE_URL", ""):
            linked = copy_rich.auto_link_jira_keys(rendered)

        self.assertEqual(linked, rendered)
        self.assertNotIn("<a ", linked)

    def test_jira_auto_linker_does_not_rewrite_code(self):
        rendered = copy_rich.markdown_to_html(
            "Issue PROJ-1234\n\n```text\nPROJ-5678\n```"
        )
        with patch.object(
            copy_rich, "JIRA_BASE_URL", "https://jira.example.com/browse"
        ):
            linked = copy_rich.auto_link_jira_keys(rendered)

        self.assertIn(
            '<a href="https://jira.example.com/browse/PROJ-1234">'
            "PROJ-1234</a>",
            linked,
        )
        self.assertNotIn(
            'href="https://jira.example.com/browse/PROJ-5678"',
            linked,
        )

    def test_jira_auto_linker_does_not_rewrite_attributes(self):
        sources = [
            "![PROJ-1 shot](https://example.com/PROJ-1/a.png) for PROJ-2",
            '<img alt="PROJ-1 > x" src="PROJ-1.png"> for PROJ-2',
        ]
        for source in sources:
            with self.subTest(source=source):
                html = (
                    source
                    if copy_rich.is_html(source)
                    else copy_rich.markdown_to_html(source)
                )
                before = _RenderedHtml(html).attrs_of("img")
                with patch.object(
                    copy_rich, "JIRA_BASE_URL", "https://jira.example.com/browse"
                ):
                    linked = _RenderedHtml(copy_rich.auto_link_jira_keys(html))

                self.assertEqual(linked.attrs_of("img"), before)
                self.assertEqual(
                    linked.attrs_of("a"),
                    [[("href", "https://jira.example.com/browse/PROJ-2")]],
                )

    def test_html_tag_named_in_inline_code_is_markdown(self):
        self.assertFalse(copy_rich.is_html("Use `<br>` and `</p>` here"))
        self.assertTrue(copy_rich.is_html("Use `<br>` <b>here</b>"))

    def test_code_block_requires_html_clipboard_support(self):
        rendered = copy_rich.markdown_to_html("```python\nprint('ok')\n```")

        with patch.object(copy_rich, "_HAS_APPKIT", False):
            with self.assertRaisesRegex(
                RuntimeError, "PyObjC/AppKit is required.*Teams-native code blocks"
            ):
                copy_rich.copy_html_as_rich_text(rendered)


class _RenderedHtml(HTMLParser):
    """Collect start tags, their decoded attributes and the visible text."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = ""
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, attrs))

    def handle_data(self, data):
        self.text += data

    def attrs_of(self, name):
        return [attrs for tag, attrs in self.tags if tag == name]


class MarkdownEscapingTests(unittest.TestCase):
    def test_link_url_cannot_break_out_of_href_attribute(self):
        urls = [
            'https://example.com/"onmouseover="alert',
            'http://example.org/"><script>alert</script>',
        ]
        rendered = _RenderedHtml(
            copy_rich.markdown_to_html(
                " and ".join(f"[link]({url})" for url in urls)
            )
        )

        self.assertEqual(
            rendered.attrs_of("a"), [[("href", url)] for url in urls]
        )
        self.assertEqual(rendered.attrs_of("script"), [])

    def test_link_with_disallowed_scheme_renders_as_plain_text(self):
        for url in (
            "javascript:alert",
            "JavaScript:alert",
            " javascript:alert",
            "java\tscript:alert",
            "data:text/html,hello",
            "file:///etc/hosts",
            "httpsx://example.com",
            "xhttp://example.com",
            "mailtox:me@example.com",
            "javascript:https://example.com",
            "docs/page.html",
        ):
            with self.subTest(url=url):
                rendered = _RenderedHtml(
                    copy_rich.markdown_to_html(
                        f"see [label]({url}) or [ok](https://example.com/ok)"
                    )
                )

                self.assertEqual(
                    rendered.attrs_of("a"),
                    [[("href", "https://example.com/ok")]],
                )
                self.assertIn("label", rendered.text)

    def test_link_with_allowed_scheme_keeps_url_verbatim(self):
        urls = [
            "https://example.com/a__b__c?x=1&y=2",
            "http://example.org/*one*/~~two~~/_three_",
            "mailto:first__last__@example.com?subject=hi",
        ]
        markdown = " then ".join(
            f"[site {index}]({url})" for index, url in enumerate(urls)
        )
        rendered = _RenderedHtml(copy_rich.markdown_to_html(markdown))

        self.assertEqual(
            rendered.attrs_of("a"), [[("href", url)] for url in urls]
        )
        self.assertEqual(
            rendered.text.strip(), "site 0 then site 1 then site 2"
        )

    def test_url_keeps_balanced_parentheses(self):
        url = "https://example.com/wiki/Foo_(bar)"
        rendered = _RenderedHtml(
            copy_rich.markdown_to_html(
                f"([wiki]({url})) ![pic]({url}.png) [odd](https://example.com/a(b)"
            )
        )

        self.assertEqual(
            rendered.attrs_of("a"),
            [[("href", url)], [("href", "https://example.com/a(b")]],
        )
        self.assertEqual(
            rendered.attrs_of("img"), [[("src", f"{url}.png"), ("alt", "pic")]]
        )
        self.assertEqual(rendered.text.split(), ["(wiki)", "odd"])

    def test_pipe_makes_a_table_only_above_a_separator(self):
        html = copy_rich.markdown_to_html(
            "## Use a | b\n- run `ps | grep x` now\nyes | no\n\n"
            "| h | i |\n|---|---|\n| c | d |"
        )

        self.assertIn("<li>run <code>ps | grep x</code> now", html)
        self.assertIn(">Use a | b</span></b>", html)
        self.assertIn("yes | no<br>", html)
        self.assertEqual(html.count("<table"), 1)
        self.assertIn("<th>h</th><th>i</th></tr><tr><td>c</td><td>d</td>", html)

    def test_raw_html_in_markdown_text_is_escaped(self):
        script = "<script>alert(1)</script>"
        iframe = '<iframe src="https://example.com"></iframe>'
        for raw in (script, iframe):
            for markdown in (
                raw,
                f"# {raw}",
                f"- {raw}",
                f"1. {raw}",
                f"> {raw}",
                f"| {raw} | b |\n|---|---|\n| c | {raw} |",
                f"[{raw}](https://example.com)",
                f"**bold** {raw} & more",
            ):
                with self.subTest(markdown=markdown):
                    rendered = _RenderedHtml(
                        copy_rich.markdown_to_html(markdown)
                    )
                    names = [tag for tag, _ in rendered.tags]
                    self.assertNotIn("script", names)
                    self.assertNotIn("iframe", names)
                    self.assertIn(raw, rendered.text)

        mixed = copy_rich.markdown_to_html("**bold** a < b & c `x < y`")
        self.assertIn("<b>bold</b> a &lt; b &amp; c", mixed)
        self.assertIn("<code>x &lt; y</code>", mixed)
        self.assertEqual(copy_rich.markdown_to_html(""), "")

    def test_image_alt_and_remote_src_are_attribute_escaped(self):
        images = [
            ('a"onerror="alert', 'https://example.com/a__b__.png?x="y&z=1'),
            ("<b>two</b>", 'http://example.org/b.png"onload="alert'),
        ]
        rendered = _RenderedHtml(
            copy_rich.markdown_to_html(
                " ".join(f"![{alt}]({src})" for alt, src in images)
            )
        )

        self.assertEqual(
            [sorted(attrs) for attrs in rendered.attrs_of("img")],
            [[("alt", alt), ("src", src)] for alt, src in images],
        )
        self.assertEqual(rendered.attrs_of("b"), [])


class LocalImageEmbeddingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "input"
        self.root.mkdir()

    def write(self, relative, data):
        path = self.base / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def render(self, *paths, **kwargs):
        """Render one image per path; return (html, stderr text)."""
        stderr = io.StringIO()
        markdown = "\n".join(f"![pic]({Path(p).as_posix()})" for p in paths)
        with redirect_stderr(stderr):
            html = copy_rich.markdown_to_html(markdown, **kwargs)
        return html, stderr.getvalue()

    def run_main(self, *argv, stdin=""):
        """Run the CLI; return (html sent to the clipboard, stderr text)."""
        stderr = io.StringIO()
        with (
            patch.object(copy_rich.sys, "argv", ["copy_rich.py", *argv]),
            patch.object(copy_rich.sys, "stdin", io.StringIO(stdin)),
            patch.object(copy_rich, "copy_html_as_rich_text") as copy,
            redirect_stdout(io.StringIO()),
            redirect_stderr(stderr),
        ):
            copy_rich.main()
        return copy.call_args.args[0], stderr.getvalue()

    def assert_not_embedded(self, html, stderr, count=1):
        self.assertEqual(_RenderedHtml(html).attrs_of("img"), [])
        self.assertNotIn("base64", html)
        self.assertEqual(html.count("image not embedded"), count)
        self.assertNotEqual(stderr.strip(), "")

    def assert_embedded(self, html, *expected):
        self.assertEqual(
            [dict(attrs)["src"] for attrs in _RenderedHtml(html).attrs_of("img")],
            [
                f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
                for mime, data in expected
            ],
        )

    def test_image_outside_input_directory_is_not_embedded(self):
        outside = self.write("outside.png", b"outside")
        # Shares the root's name as a prefix, so a string prefix check fails.
        sibling = self.write("input-other/pic.png", b"sibling")
        traversal = self.root / ".." / "outside.png"

        for path in (outside, sibling, traversal):
            with self.subTest(path=path):
                self.assert_not_embedded(
                    *self.render(path, image_root=self.root)
                )

    def test_non_image_file_inside_input_directory_is_not_embedded(self):
        for name in ("notes.txt", "secret", "pic.png.txt", "png", "page.html"):
            with self.subTest(name=name):
                path = self.write(f"input/{name}", b"secret")
                self.assert_not_embedded(
                    *self.render(path, image_root=self.root)
                )

    def test_image_symlink_escaping_input_directory_is_not_embedded(self):
        outside = self.write("outside/pic.png", b"outside")
        file_link = self.root / "link.png"
        file_link.symlink_to(outside)
        directory_link = self.root / "linked"
        directory_link.symlink_to(outside.parent, target_is_directory=True)

        for path in (file_link, directory_link / "pic.png"):
            with self.subTest(path=path):
                self.assert_not_embedded(
                    *self.render(path, image_root=self.root)
                )

    def test_image_under_input_directory_is_embedded(self):
        png = self.write("input/one.png", b"first image")
        jpeg = self.write("input/nested/deep/two.jpg", b"second image")

        html, stderr = self.render(png, jpeg, image_root=self.root)

        self.assert_embedded(
            html, ("image/png", b"first image"), ("image/jpeg", b"second image")
        )
        self.assertNotIn("image not embedded", html)
        self.assertEqual(stderr, "")

    def test_local_image_without_input_file_is_not_embedded(self):
        one = self.write("input/one.png", b"one")
        two = self.write("input/two.jpg", b"two")

        self.assert_not_embedded(*self.render(one, two), count=2)

    def test_file_input_embeds_images_from_its_own_directory(self):
        images = {
            name: self.write(f"{name}/pic.png", name.encode())
            for name in ("first", "second")
        }
        markdown = "\n".join(f"![pic]({p.as_posix()})" for p in images.values())

        for name in images:
            with self.subTest(input_directory=name):
                source = self.write(f"{name}/content.md", markdown.encode())
                html, stderr = self.run_main("-f", str(source))

                self.assert_embedded(html, ("image/png", name.encode()))
                self.assertEqual(html.count("image not embedded"), 1)
                self.assertNotEqual(stderr.strip(), "")

    def test_argument_input_never_embeds_local_images(self):
        image = self.write("input/pic.png", b"local")
        # The image sits in the cwd, so a cwd fallback as image root fails.
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)

        for src in (image.as_posix(), "pic.png"):
            markdown = f"![pic]({src})"
            with self.subTest(src=src, source="argument"):
                self.assert_not_embedded(*self.run_main(markdown))
            with self.subTest(src=src, source="stdin"):
                self.assert_not_embedded(*self.run_main("-", stdin=markdown))


if __name__ == "__main__":
    unittest.main()
