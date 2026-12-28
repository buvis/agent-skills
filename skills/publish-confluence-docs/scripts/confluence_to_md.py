#!/usr/bin/env python3
"""Convert Confluence storage format (XHTML) to Markdown.

Usage: python3 confluence_to_md.py input.html output.md
       echo '<html>...</html>' | python3 confluence_to_md.py - output.md
"""
import argparse
import sys
import re
from pathlib import Path
from datetime import date
from html.parser import HTMLParser
from itertools import groupby


PANELS = ("info", "note", "warning", "tip")
BLOCK_START = re.compile(r"```|- |1\. |#{1,6} |\| |---|> ")  # needs a line of its own


class Verbatim(str):
    """Markdown that the blank-line cleanup leaves as it is."""


def join_markdown(chunks):
    return "".join(
        "".join(group) if verbatim else re.sub(r"\n{3,}", "\n\n", "".join(group))
        for verbatim, group in groupby(chunks, lambda chunk: isinstance(chunk, Verbatim))
    )


class ConfluenceToMd(HTMLParser):
    def __init__(self):
        super().__init__()
        self.md = []
        self.tag_stack = []
        self.in_code_macro = False
        self.code_lang = ""
        self.code_body = []
        self.in_table = False
        self.table_rows = []
        self.current_row = []
        self.current_cell = []
        self.is_header_row = False
        self.list_stack = []  # track nested ul/ol
        self.inline_buf = []
        self.href_stack = []  # one entry per open <a>; "" when it has no href
        self.macros = []  # open macros, innermost last: [name, start in md, title]
        self.parameter = None  # ac:name of the open ac:parameter, which may be empty

    def handle_starttag(self, tag, attrs):
        attrs_d = dict(attrs)
        tag = tag.lower()
        self.tag_stack.append(tag)

        # Confluence macros
        if tag == "ac:structured-macro":
            self._flush_inline()
            name = attrs_d.get("ac:name", "")
            self.macros.append([name, len(self.md), ""])
            if name == "code":
                self.in_code_macro = True
                self.code_lang = ""
                self.code_body = []
            return

        if tag == "ac:parameter":
            self.parameter = attrs_d.get("ac:name", "")
            return
        if tag == "ac:plain-text-body" and self.in_code_macro:
            return
        if tag in ("ri:attachment", "ri:url") and "ac:image" in self.tag_stack:
            source = attrs_d.get("ri:filename" if tag == "ri:attachment" else "ri:value", "")
            self._emit(f"[Image: {source}]")
            return

        self._flush_inline()  # pending inline text precedes any block markup

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(tag[1])
            self.md.append(f"\n{'#' * level} ")
        elif tag == "p":
            pass
        elif tag == "strong" or tag == "b":
            self._emit("**")
        elif tag == "em" or tag == "i":
            self._emit("*")
        elif tag == "code":
            self._emit("`")
        elif tag == "a":
            href = attrs_d.get("href", "")
            self.href_stack.append(href)
            if href:
                self._emit("[")
        elif tag == "ul":
            self.list_stack.append("ul")
        elif tag == "ol":
            self.list_stack.append("ol")
        elif tag == "li":
            indent = "  " * max(0, len(self.list_stack) - 1)
            if self.list_stack and self.list_stack[-1] == "ol":
                self.md.append(f"\n{indent}1. ")
            else:
                self.md.append(f"\n{indent}- ")
        elif tag == "table":
            self.in_table = True
            self.table_rows = []
        elif tag == "tr":
            self.current_row = []
            self.is_header_row = False
        elif tag in ("th", "td"):
            self.current_cell = []
            if tag == "th":
                self.is_header_row = True
        elif tag == "br":
            self.md.append("  \n")
        elif tag == "hr":
            self.md.append("\n---\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self.tag_stack:
            self.tag_stack.pop()

        if tag == "ac:structured-macro":
            self._end_macro()
            return
        if tag == "ac:parameter":
            self.parameter = None
            return

        self._flush_inline()  # close inline markers before block separators

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.md.append("\n")
        elif tag == "p":
            self.md.append("\n\n")
        elif tag == "strong" or tag == "b":
            self._emit("**")
        elif tag == "em" or tag == "i":
            self._emit("*")
        elif tag == "code" and not self.in_code_macro:
            self._emit("`")
        elif tag == "a":
            href = self.href_stack.pop() if self.href_stack else ""
            if href:
                self._emit(f"]({href})")
        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self.md.append("\n")
        elif tag in ("th", "td"):
            cell = "".join(self.current_cell).strip()
            self.current_row.append(cell.replace("|", "\\|"))
            self.current_cell = []
        elif tag == "tr":
            self.table_rows.append((self.is_header_row, self.current_row))
        elif tag == "table":
            self.in_table = False
            self._flush_table()

    def _end_macro(self):
        self._flush_inline()
        name, start, title = self.macros.pop()
        if name == "code":
            self.in_code_macro = False
            code = "".join(self.code_body)  # "]]>" is stored as two CDATA sections
            if self.in_table:  # a fence would break the row
                self._emit(" ".join(code.splitlines()))
            else:
                self.md.extend([f"\n```{self.code_lang}\n", Verbatim(code), "\n```\n\n"])
        elif name == "status":
            self._emit(title)
            self._flush_inline()
        elif name in PANELS and not self.in_table:  # in a cell, the text stays as it is
            body = join_markdown(self.md[start:]).strip()
            del self.md[start:]
            if body or title:
                label = f"**{name.title()}:** " + (f"**{title}** " if title else "")
                if BLOCK_START.match(body):
                    label = label.rstrip() + "\n\n"
                lines = (label + body).rstrip().split("\n")
                quoted = "\n".join(f"> {line}" if line else ">" for line in lines)
                self.md.extend(["\n\n", Verbatim(quoted), "\n\n"])

    def unknown_decl(self, data):
        # Confluence keeps code and link text in <![CDATA[...]]>
        if data.startswith("CDATA["):
            self.handle_data(data[len("CDATA["):])

    def handle_data(self, data):
        if self.parameter is not None:
            if self.parameter == "language" and self.in_code_macro:
                self.code_lang = data.strip()
            elif self.parameter == "title":
                self.macros[-1][2] += data
            return
        if self.in_code_macro and self.tag_stack and "ac:plain-text-body" in self.tag_stack[-1:]:
            self.code_body.append(data)
            return
        if self.in_code_macro:
            if "ac:plain-text-body" in str(self.tag_stack):
                self.code_body.append(data)
            return
        self._emit(data)
        self._flush_inline()

    def _emit(self, text):
        """Route inline text to the open table cell, else to the inline buffer."""
        if self.in_table:
            self.current_cell.append(text)
        else:
            self.inline_buf.append(text)

    def _flush_inline(self):
        if self.inline_buf:
            self.md.append("".join(self.inline_buf))
            self.inline_buf = []

    def _flush_table(self):
        if not self.table_rows:
            return
        # Find header row
        header = None
        data_rows = []
        for is_hdr, row in self.table_rows:
            if is_hdr and header is None:
                header = row
            else:
                data_rows.append(row)
        if header is None and data_rows:
            header = data_rows.pop(0)
        if not header:
            return
        cols = len(header)
        self.md.append("\n| " + " | ".join(header) + " |\n")
        self.md.append("| " + " | ".join(["---"] * cols) + " |\n")
        for row in data_rows:
            padded = (row + [""] * cols)[:cols]
            self.md.append("| " + " | ".join(padded) + " |\n")
        self.md.append("\n")

    def get_markdown(self) -> str:
        self._flush_inline()
        return join_markdown(self.md).strip()


def convert(input_text: str, output_path: str, title: str = ""):
    parser = ConfluenceToMd()
    parser.feed(input_text)
    md = parser.get_markdown()

    front_matter = "\n".join([
        "---",
        f'title: "{title or "Confluence Page"}"',
        f'date: "{date.today().isoformat()}"',
        'classification: "Unclassified"',
        'source: "confluence"',
        "---",
        "",
    ])
    text = front_matter + md + "\n"
    text.encode("utf-8")  # fails before the write can empty an existing output file
    try:
        Path(output_path).write_text(text, encoding="utf-8")
    except OSError as exc:
        exc.filename = output_path  # an error after the open, such as a full disk, has no path
        raise
    print(f"Created: {output_path}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="Confluence HTML file or - for stdin")
    parser.add_argument("output", help="Markdown file to write")
    parser.add_argument(
        "--title", default="",
        help="Page title for the Markdown front matter. Use --title=-x for a title starting with -.",
    )
    args = parser.parse_args(argv)
    from_stdin = args.input == "-"
    try:
        if from_stdin or Path(args.input).is_file():
            text = sys.stdin.read() if from_stdin else Path(args.input).read_text(encoding="utf-8")
            convert(text, args.output, args.title)
            return 0
    except Exception as exc:
        message = f"ERROR: cannot convert {args.input}: {exc}"
        print(" ".join(message.splitlines()), file=sys.stderr)
        return 1
    parser.error(f"input file not found: {args.input}")


if __name__ == "__main__":
    sys.exit(main())
