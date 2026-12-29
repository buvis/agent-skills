"""Authored portability fixtures; none are captured SAP or Confluence responses.

Network calls are never permitted here.
"""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import PropertyMock, patch
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
HAS_DOCX_PDF = all(
    importlib.util.find_spec(m) for m in ("docx", "pymupdf", "yaml")
)
NEEDS_DEPS = unittest.skipUnless(
    HAS_DOCX_PDF,
    "SKIPPED, NOT PASSED: needs python-docx, pymupdf, pyyaml "
    "(run: uv run --project skills/publish-confluence-docs --python 3.12 --with pytest "
    "pytest skills/publish-confluence-docs/tests -rs)",
)
PUBLISHERS = ("confluence_attach.py", "confluence_embed_images.py")


def load_script(name):
    return runpy.run_path(str(SCRIPTS / name))


class PortabilityTests(unittest.TestCase):
    def test_mermaid_cli_is_pinned_to_an_exact_12_release(self):
        package = json.loads((SCRIPTS.parent / "package.json").read_text(encoding="utf-8"))
        pinned = package["dependencies"]["@mermaid-js/mermaid-cli"]
        self.assertRegex(
            pinned,
            r"\A12\.\d+\.\d+\Z",
            "mermaid_to_png.py passes --size, which only mermaid-cli 12 accepts; "
            "re-check the flags before moving off an exact 12.x pin",
        )

    def test_publishers_require_an_explicit_instance(self):
        with tempfile.TemporaryDirectory() as home:
            for name in PUBLISHERS:
                with self.subTest(script=name):
                    result = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS / name), "100", "diagram.png"],
                        env={"HOME": home},
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("Set CONFLUENCE_BASE_URL", result.stderr)

    def test_image_embedding_requires_an_explicit_space(self):
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / PUBLISHERS[1]), "100", "diagram.png"],
                env={"HOME": home, "CONFLUENCE_BASE_URL": "https://example.invalid"},
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Set CONFLUENCE_SPACE_KEY", result.stderr)

    def test_missing_tokens_never_read_agent_configuration(self):
        for name in PUBLISHERS:
            with self.subTest(script=name):
                module = load_script(name)
                with patch.dict(os.environ, {}, clear=True):
                    with patch("builtins.open", side_effect=AssertionError("Unexpected config read")) as opened:
                        self.assertIsNone(module["get_token"]())
                    opened.assert_not_called()
                sentinel = object()
                self.assertIs(module["get_token"](sentinel), sentinel)

    def test_mermaid_uses_the_skill_local_installed_cli(self):
        module = load_script("mermaid_to_png.py")
        refused = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr="Authored renderer refusal"
        )
        with tempfile.TemporaryDirectory() as output:
            with patch("subprocess.run", return_value=refused) as invoked:
                with contextlib.redirect_stderr(io.StringIO()):
                    module["render"]([("diagram", "graph TD; A-->B")], output, 800, 1)
        command = invoked.call_args.args[0]
        self.assertEqual(command[:5], [
            "npx", "--no-install", "--prefix", str(SCRIPTS.resolve().parent), "mmdc"
        ])

    def test_mermaid_passes_size_because_cli_12_dropped_width(self):
        module = load_script("mermaid_to_png.py")
        refused = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr="Authored renderer refusal"
        )
        with tempfile.TemporaryDirectory() as output:
            with patch("subprocess.run", return_value=refused) as invoked:
                with contextlib.redirect_stderr(io.StringIO()):
                    module["render"]([("diagram", "graph TD; A-->B")], output, 800, 1)
        command = invoked.call_args.args[0]
        self.assertNotIn("-w", command)
        self.assertNotIn("--width", command)
        self.assertEqual(command[command.index("--size") + 1], "800")

    @NEEDS_DEPS
    def test_word_output_uses_neutral_style_and_unclassified_metadata(self):
        module = load_script("md_to_docx.py")
        with tempfile.TemporaryDirectory() as output:
            source = Path(output) / "input.md"
            target = Path(output) / "output.docx"
            source.write_text("# Report\n\n| Label | Value |\n|---|---|\n| Count | 2 |\n")
            with contextlib.redirect_stdout(io.StringIO()):
                module["convert"](str(source), str(target))
            with zipfile.ZipFile(target) as archive:
                header = archive.read("word/header1.xml").decode()
                footer = archive.read("word/footer1.xml").decode()
                document = archive.read("word/document.xml").decode()
            self.assertIn('w:color="334155"', header)
            self.assertIn('w:color="334155"', footer)
            self.assertIn('w:fill="334155"', document)
            self.assertIn("Unclassified", footer)

    def test_confluence_output_uses_neutral_heading_and_table_styles(self):
        module = load_script("md_to_confluence.py")
        with tempfile.TemporaryDirectory() as output:
            source = Path(output) / "input.md"
            source.write_text("# Report\n\n| Label | Value |\n|---|---|\n| Count | 2 |\n")
            with contextlib.redirect_stdout(io.StringIO()):
                html = module["convert"](str(source))
        self.assertIn('color:#334155;', html)
        self.assertIn('background-color:#334155;', html)

    @NEEDS_DEPS
    def test_importers_do_not_assign_an_employer_classification(self):
        import pymupdf
        from docx import Document

        with tempfile.TemporaryDirectory() as output:
            directory = Path(output)
            html = directory / "input.html"
            html.write_text("<h1>Report</h1><p>Authored conversion input.</p>")
            word = directory / "input.docx"
            document = Document()
            document.add_paragraph("Authored conversion input.")
            document.save(word)
            pdf = directory / "input.pdf"
            with pymupdf.open() as document:
                page = document.new_page()
                page.insert_text((72, 72), "Authored conversion input.")
                document.save(pdf)
            for name, source in (
                ("confluence_to_md.py", html),
                ("docx_to_md.py", word),
                ("pdf_to_md.py", pdf),
            ):
                with self.subTest(script=name):
                    target = directory / f"{source.suffix[1:]}.md"
                    result = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS / name), str(source), str(target)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn('classification: "Unclassified"', target.read_text())


class ConverterCliTests(unittest.TestCase):
    def run_converter(self, name, *args, stdin=None):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / name), *map(str, args)],
            env={**os.environ, "PYTHON_COLORS": "0"},
            input=stdin, capture_output=True, text=True, check=False,
        )

    def assert_cli_error(self, result, name, source=None):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage:", result.stderr)
        self.assertIn(f"{name}: error:", result.stderr)
        if source is not None:
            expected = f"{name}: error: input file not found: {source}"
            self.assertIn(expected, result.stderr.splitlines())
        else:
            self.assertNotIn("input file not found", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)

    def assert_cli_help(self, name, output_help, input_help="Markdown file to convert"):
        result = self.run_converter(name, "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        help_text = " ".join(result.stdout.split())
        self.assertIn("usage:", help_text)
        self.assertIn(input_help, help_text)
        self.assertIn(output_help, help_text)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def check_importer(self, name, input_help):
        with self.subTest(script=name, option="--help"):
            help_text = self.assert_cli_help(name, "Markdown file to write", input_help)
            self.assertIn("\nUsage: python3", help_text)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "output.md"
            for source in (Path(directory) / "missing", Path(directory)):
                with self.subTest(script=name, source=source):
                    self.assert_cli_error(self.run_converter(name, source, target), name, source)
                    self.assertFalse(target.exists())
            with self.subTest(script=name, args=()):
                self.assert_cli_error(self.run_converter(name), name)

    def test_confluence_importer_help_and_input_errors(self):
        self.check_importer("confluence_to_md.py", "Confluence HTML file or - for stdin")

    @NEEDS_DEPS
    def test_word_importer_help_and_input_errors(self):
        self.check_importer("docx_to_md.py", "Word file to convert")

    @NEEDS_DEPS
    def test_pdf_importer_help_and_input_errors(self):
        self.check_importer("pdf_to_md.py", "PDF file to convert")

    def test_confluence_importer_reads_stdin_and_requires_a_value_for_title(self):
        name = "confluence_to_md.py"
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "page.md"
            result = self.run_converter(name, "-", target, "--title", stdin="")
            self.assert_cli_error(result, name)
            self.assertFalse(target.exists())
            result = self.run_converter(name, "-", target, "--title", "My page", stdin="<p>Body</p>")
            self.assertEqual(result.returncode, 0, result.stderr)
            text = target.read_text(encoding="utf-8")
            self.assertIn('title: "My page"', text)
            self.assertIn("Body", text)
            result = self.run_converter(name, "-", target, "--title=-x", stdin="<p>Body</p>")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('title: "-x"', target.read_text(encoding="utf-8"))

    @NEEDS_DEPS
    def test_pdf_importer_uses_parsed_filename_in_metadata(self):
        import pymupdf

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "report.pdf"
            target = Path(directory) / "report.md"
            with pymupdf.open() as document:
                document.new_page()
                document.save(source)
            result = self.run_converter("pdf_to_md.py", "--", source, target)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = target.read_text(encoding="utf-8")
            self.assertIn('title: "report"', text)
            self.assertIn('source_file: "report.pdf"', text)

    def assert_conversion_error(self, result, source):
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = [line for line in result.stderr.splitlines() if line.startswith("ERROR:")]
        self.assertEqual(len(lines), 1, result.stderr)
        prefix = f"ERROR: cannot convert {source}: "
        self.assertTrue(lines[0].startswith(prefix), result.stderr)
        self.assertTrue(lines[0][len(prefix):].strip(), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")
        return lines[0]

    def write_valid_input(self, directory, name):
        if name == "confluence_to_md.py":
            source = Path(directory) / "page.html"
            source.write_text("<p>Body</p>", encoding="utf-8")
        elif name == "docx_to_md.py":
            import docx

            source = Path(directory) / "letter.docx"
            document = docx.Document()
            document.add_paragraph("Body")
            document.save(source)
        else:
            import pymupdf

            source = Path(directory) / "scan.pdf"
            with pymupdf.open() as document:
                document.new_page().insert_text((72, 72), "Body")
                document.save(source)
        return source

    def check_corrupt_input(self, name, suffix):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / f"corrupt{suffix}"
            source.write_bytes(b"\xff\xfe\x00 not a document \x80\x81")
            target = Path(directory) / "output.md"
            self.assert_conversion_error(self.run_converter(name, source, target), source)
            self.assertFalse(target.exists())

    def test_confluence_importer_reports_corrupt_input_in_one_line(self):
        self.check_corrupt_input("confluence_to_md.py", ".html")

    @NEEDS_DEPS
    def test_word_importer_reports_corrupt_input_in_one_line(self):
        self.check_corrupt_input("docx_to_md.py", ".docx")

    @NEEDS_DEPS
    def test_pdf_importer_reports_corrupt_input_in_one_line(self):
        self.check_corrupt_input("pdf_to_md.py", ".pdf")

    def check_missing_output_folder(self, name):
        with tempfile.TemporaryDirectory() as directory:
            source = self.write_valid_input(directory, name)
            folder = Path(directory) / "absent"
            target = folder / "output.md"
            result = self.run_converter(name, source, target)
            line = self.assert_conversion_error(result, source)
            self.assertIn(repr(str(target)), line)
            self.assertFalse(folder.exists())

    def test_confluence_importer_does_not_create_a_missing_output_folder(self):
        self.check_missing_output_folder("confluence_to_md.py")

    @NEEDS_DEPS
    def test_word_importer_does_not_create_a_missing_output_folder(self):
        self.check_missing_output_folder("docx_to_md.py")

    @NEEDS_DEPS
    def test_pdf_importer_does_not_create_a_missing_output_folder(self):
        self.check_missing_output_folder("pdf_to_md.py")

    def run_main(self, main, source, target):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main([str(source), str(target)])
        return subprocess.CompletedProcess(
            args=[], returncode=code, stdout=stdout.getvalue(), stderr=stderr.getvalue()
        )

    def check_filesystem_errors(self, name):
        with tempfile.TemporaryDirectory() as directory:
            source = self.write_valid_input(directory, name)
            target = Path(directory) / "output.md"
            main = load_script(name)["main"]
            denied = PermissionError(13, "Permission denied", str(source))
            with patch("pathlib.Path.is_file", side_effect=denied):
                result = self.run_main(main, source, target)
            line = self.assert_conversion_error(result, source)
            self.assertIn("Permission denied", line)
            full = OSError(28, "No space left\non device")
            with patch("pathlib.Path.write_text", side_effect=full):
                result = self.run_main(main, source, target)
            line = self.assert_conversion_error(result, source)
            self.assertIn("No space left on device", line)
            self.assertIn(repr(str(target)), line)

    def test_confluence_importer_reports_denied_access_and_full_disk(self):
        self.check_filesystem_errors("confluence_to_md.py")

    @NEEDS_DEPS
    def test_word_and_pdf_importers_report_denied_access_and_full_disk(self):
        for name in ("docx_to_md.py", "pdf_to_md.py"):
            with self.subTest(script=name):
                self.check_filesystem_errors(name)

    def test_confluence_importer_reports_a_failed_stdin_read(self):
        class BrokenStdin(io.StringIO):
            def read(self, *args):
                raise OSError(5, "Input/output error")

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "output.md"
            main = load_script("confluence_to_md.py")["main"]
            with patch("sys.stdin", BrokenStdin()):
                result = self.run_main(main, "-", target)
            line = self.assert_conversion_error(result, "-")
            self.assertIn("Input/output error", line)
            self.assertFalse(target.exists())

    def assert_encoding_error_keeps_output(self, result, source, target, old_text):
        line = self.assert_conversion_error(result, source)
        self.assertIn("surrogates not allowed", line)
        self.assertEqual(target.read_text(encoding="utf-8"), old_text)

    def test_confluence_importer_keeps_old_output_when_title_is_not_utf8(self):
        name = "confluence_to_md.py"
        with tempfile.TemporaryDirectory() as directory:
            source = self.write_valid_input(directory, name)
            target = Path(directory) / "output.md"
            old_text = "Old page text\nsecond line\n"
            target.write_text(old_text, encoding="utf-8")
            result = self.run_converter(name, source, target, "--title=\udcff")
            self.assert_encoding_error_keeps_output(result, source, target, old_text)

    @NEEDS_DEPS
    def test_word_and_pdf_importers_keep_old_output_when_file_name_is_not_utf8(self):
        for name in ("docx_to_md.py", "pdf_to_md.py"):
            with self.subTest(script=name), tempfile.TemporaryDirectory() as directory:
                source = self.write_valid_input(directory, name)
                target = Path(directory) / "output.md"
                old_text = f"Old text for {name}\nsecond line\n"
                target.write_text(old_text, encoding="utf-8")
                bad_name = "caf\udce9" + source.suffix
                main = load_script(name)["main"]
                with patch("pathlib.Path.name", new_callable=PropertyMock, return_value=bad_name):
                    result = self.run_main(main, source, target)
                self.assert_encoding_error_keeps_output(result, source, target, old_text)

    def test_md_to_confluence_help_prints_usage(self):
        self.assert_cli_help(
            "md_to_confluence.py", "Write the storage markup to this file instead of stdout",
        )

    def test_md_to_confluence_missing_input_is_clean_error(self):
        name = "md_to_confluence.py"
        with tempfile.TemporaryDirectory() as directory:
            for source in (Path(directory) / "missing.md", Path(directory)):
                with self.subTest(source=source):
                    result = self.run_converter(name, source)
                    self.assert_cli_error(result, name, source)

    def test_md_to_confluence_rejects_missing_arguments(self):
        name = "md_to_confluence.py"
        for args in ((), ("input.md", "--output")):
            with self.subTest(args=args):
                self.assert_cli_error(self.run_converter(name, *args), name)

    def test_md_to_confluence_cli_writes_output_file(self):
        name = "md_to_confluence.py"
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.md"
            target = Path(directory) / "output.html"
            source.write_text("# Report\n", encoding="utf-8")
            result = self.run_converter(name, source, "--output", target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(target.is_file())
            html = target.read_text(encoding="utf-8")
            self.assertIn("<h1", html)
            self.assertIn("Report</h1>", html)

            result = self.run_converter(name, source)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, html + "\n")

    @NEEDS_DEPS
    def test_md_to_docx_help_prints_usage(self):
        self.assert_cli_help("md_to_docx.py", "Word file to write")

    @NEEDS_DEPS
    def test_md_to_docx_missing_input_is_clean_error(self):
        name = "md_to_docx.py"
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "output.docx"
            for source in (Path(directory) / "missing.md", Path(directory)):
                with self.subTest(source=source):
                    result = self.run_converter(name, source, target)
                    self.assert_cli_error(result, name, source)

    @NEEDS_DEPS
    def test_md_to_docx_rejects_wrong_argument_count(self):
        name = "md_to_docx.py"
        for args in ((), ("input.md",), ("input.md", "output.docx", "extra")):
            with self.subTest(args=args):
                self.assert_cli_error(self.run_converter(name, *args), name)

    @NEEDS_DEPS
    def test_md_to_docx_cli_writes_output_file(self):
        from docx import Document

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.md"
            target = Path(directory) / "output.docx"
            source.write_text("# Report\n", encoding="utf-8")
            result = self.run_converter("md_to_docx.py", source, target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(target.is_file())
            document = Document(target)
            self.assertIn("Report", [paragraph.text for paragraph in document.paragraphs])


if __name__ == "__main__":
    unittest.main()
