"""Exit codes, attachment pagination, and curl uploads to a local test server."""

import contextlib
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch
import urllib.error

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
ENV = {"CONFLUENCE_BASE_URL": "https://example.invalid", "CONFLUENCE_SPACE_KEY": "EX",
       "CONFLUENCE_TOKEN": "t"}


def load(name):
    with patch.dict(os.environ, ENV, clear=True):
        return runpy.run_path(str(SCRIPTS / name))


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)


def response(payload):
    resp = MagicMock()
    resp.__enter__.return_value = io.BytesIO(json.dumps(payload).encode())
    return resp


def curl(code):
    return subprocess.CompletedProcess([], 0, stdout=code, stderr="")


@contextlib.contextmanager
def recording_server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            seen.append({"headers": dict(self.headers), "body": self.rfile.read(length)})
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            return None

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", seen
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class AttachTests(unittest.TestCase):
    def setUp(self):
        self.mod = load("confluence_attach.py")
        self.main = self.mod["main"]

    def test_exit_zero_when_every_upload_succeeds(self):
        with patch.dict(self.mod["main"].__globals__, {"get_existing_attachments": lambda *a: {}}):
            with patch("subprocess.run", return_value=curl("200")):
                self.assertEqual(quiet(self.main, ["1", "a.png", "b.png", "--token", "t"]), 0)

    def test_exit_nonzero_when_any_upload_fails(self):
        with patch.dict(self.mod["main"].__globals__, {"get_existing_attachments": lambda *a: {}}):
            with patch("subprocess.run", side_effect=[curl("200"), curl("500")]):
                self.assertEqual(quiet(self.main, ["1", "a.png", "b.png", "--token", "t"]), 1)

    def test_exit_nonzero_when_listing_fails(self):
        err = urllib.error.URLError("down")
        with patch("urllib.request.urlopen", side_effect=err):
            self.assertEqual(quiet(self.main, ["1", "a.png", "--token", "t"]), 1)

    def run_listing_body(self, body):
        resp = MagicMock()
        resp.__enter__.return_value = io.BytesIO(body)
        err = io.StringIO()
        with patch("urllib.request.urlopen", return_value=resp), \
                patch("subprocess.run", return_value=curl("200")) as invoked, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = self.main(["1", "a.png", "--token", "t"])
        self.assertEqual(code, 1)
        self.assertIn("ERROR: could not list attachments: response is not Confluence JSON "
                      "(a login or proxy page?): ", err.getvalue())
        invoked.assert_not_called()
        return err.getvalue()

    def test_listing_html_page_is_clean_error(self):
        self.run_listing_body(b"<html><body>Sign in</body></html>")

    def test_listing_wrong_json_shape_is_clean_error(self):
        for body in (b"[]", b'{"results": "x"}'):
            with self.subTest(body=body):
                stderr = self.run_listing_body(body)
                self.assertIn("expected a JSON object with a results list", stderr)

    def test_listing_without_results_key_means_no_attachments(self):
        resp = MagicMock()
        resp.__enter__.return_value = io.BytesIO(b"{}")
        err = io.StringIO()
        with patch("urllib.request.urlopen", return_value=resp), \
                patch("subprocess.run", return_value=curl("200")) as invoked, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = self.main(["1", "a.png", "--token", "t"])
        self.assertEqual(code, 0)
        invoked.assert_called_once()
        self.assertNotIn("response is not Confluence JSON", err.getvalue())

    def test_transfer_failure_with_success_status_is_failure(self):
        result = subprocess.CompletedProcess([], 23, stdout="200", stderr="write failed")
        with patch("subprocess.run", return_value=result) as invoked:
            self.assertFalse(quiet(self.mod["upload"], "1", "a.png", "t", {}))
        command = invoked.call_args.args[0]
        self.assertEqual(command[command.index("-o") + 1], os.devnull)

    def test_listing_follows_pagination(self):
        pages = [
            {"results": [{"title": "a.png", "id": "1"}], "_links": {"next": "/x"}},
            {"results": [{"title": "b.png", "id": "2"}], "_links": {}},
        ]
        with patch("urllib.request.urlopen", side_effect=[response(p) for p in pages]) as opened:
            found = self.mod["get_existing_attachments"]("9", "t")
        self.assertEqual(found, {"a.png": "1", "b.png": "2"})
        urls = [c.args[0].full_url for c in opened.call_args_list]
        self.assertIn("start=0", urls[0])
        self.assertIn("start=1", urls[1])

    def test_upload_keeps_token_off_curl_argv(self):
        with patch("subprocess.run", return_value=curl("200")) as invoked:
            self.assertTrue(quiet(self.mod["upload"], "1", "a.png", "tok-marker", {}))
        command = invoked.call_args.args[0]
        for element in command:
            self.assertNotIn("tok-marker", element)
            self.assertNotIn("Authorization", element)
        self.assertEqual(command.count("-H"), 1)
        self.assertEqual(command[command.index("-H") + 1], "@-")
        self.assertEqual(
            invoked.call_args.kwargs["input"],
            "Authorization: Bearer tok-marker\nX-Atlassian-Token: nocheck\n",
        )

    def test_upload_file_named_dash_never_reads_stdin(self):
        if os.name == "nt":
            cwd, expected = "C:/work/", 'file=@"C:/work/-"'
        else:
            cwd, expected = "/work/", 'file=@"/work/-"'
        with patch("subprocess.run", return_value=curl("200")) as invoked, \
                patch("os.getcwd", return_value=cwd):
            quiet(self.mod["upload"], "1", "-", "t", {})
        command = invoked.call_args.args[0]
        value = command[command.index("-F") + 1]
        self.assertEqual(value, expected)
        self.assertNotEqual(value, "file=@-")

    @unittest.skipUnless(shutil.which("curl"), "SKIPPED, NOT PASSED: needs curl on PATH")
    def test_real_curl_reads_authorization_from_stdin(self):
        env = {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
        with recording_server() as (base, seen), tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "a.png"
            png.write_bytes(b"PNGDATA")
            with patch.dict(os.environ, env), \
                    patch.dict(self.mod["upload"].__globals__, {"BASE_URL": base}):
                self.assertTrue(quiet(self.mod["upload"], "1", str(png), "tok-marker", {}))
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0]["headers"]["Authorization"], "Bearer tok-marker")
        self.assertEqual(seen[0]["headers"]["X-Atlassian-Token"], "nocheck")
        self.assertIn(b"PNGDATA", seen[0]["body"])

    def test_page_id_must_be_ascii_digits(self):
        for page_id in ("../../x", "12a", "", " 12", "١٢٣", "12\n"):
            with self.subTest(page_id=page_id):
                err = io.StringIO()
                with patch("urllib.request.urlopen",
                           return_value=response({"results": []})) as opened, \
                        patch("subprocess.run", return_value=curl("200")) as invoked, \
                        contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(err):
                    with self.assertRaises(SystemExit) as raised:
                        self.main([page_id, "a.png", "--token", "t"])
                self.assertEqual(raised.exception.code, 2)
                self.assertIn("PAGE_ID must be digits only", err.getvalue())
                self.assertIn(f"got {page_id!r}", err.getvalue())
                self.assertIn("usage:", err.getvalue())
                opened.assert_not_called()
                invoked.assert_not_called()
        # The check runs before the BASE_URL and token checks.
        err = io.StringIO()
        with patch.dict(self.main.__globals__, {"BASE_URL": ""}), \
                patch.dict(os.environ, {}, clear=True), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                self.main(["12a", "a.png"])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("PAGE_ID must be digits only", err.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            self.main(["--help"])
        self.assertIn("Confluence page ID (digits only)", out.getvalue())

    def test_upload_quotes_form_path(self):
        prefix = "C:/work/" if os.name == "nt" else "/work/"
        cases = [
            (prefix + "d;type=text.png", 'file=@"' + prefix + 'd;type=text.png"'),
            (prefix + "a,b.png", 'file=@"' + prefix + 'a,b.png"'),
            (prefix + 'q"b\\s.png', 'file=@"' + prefix + 'q\\"b\\\\s.png"'),
        ]
        for filepath, expected in cases:
            with self.subTest(filepath=filepath):
                with patch("subprocess.run", return_value=curl("200")) as invoked:
                    quiet(self.mod["upload"], "1", filepath, "t", {})
                command = invoked.call_args.args[0]
                self.assertEqual(command[command.index("-F") + 1], expected)

    def test_upload_preserves_parent_path_component(self):
        if os.name == "nt":
            cwd, expected = "C:/work/", 'file=@"C:/work/link/../a.png"'
        else:
            cwd, expected = "/work/", 'file=@"/work/link/../a.png"'
        with patch("subprocess.run", return_value=curl("200")) as invoked, \
                patch("os.getcwd", return_value=cwd):
            quiet(self.mod["upload"], "1", "link/../a.png", "t", {})
        command = invoked.call_args.args[0]
        self.assertEqual(command[command.index("-F") + 1], expected)
        # A quote or backslash in the working directory is escaped too.
        if os.name != "nt":
            with patch("subprocess.run", return_value=curl("200")) as invoked, \
                    patch("os.getcwd", return_value='/w"o\\rk/'):
                quiet(self.mod["upload"], "1", "a.png", "t", {})
            command = invoked.call_args.args[0]
            self.assertEqual(command[command.index("-F") + 1], 'file=@"/w\\"o\\\\rk/a.png"')

    def upload_with_real_curl(self, filepath):
        """Upload one file through real curl; return its Content-Disposition line."""
        env = {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
        with recording_server() as (base, seen), patch.dict(os.environ, env), \
                patch.dict(self.mod["upload"].__globals__, {"BASE_URL": base}):
            self.assertTrue(quiet(self.mod["upload"], "1", filepath, "t", {}))
        self.assertEqual(len(seen), 1)
        self.assertIn(b"PNGDATA", seen[0]["body"])
        return next(line.decode(errors="replace") for line in seen[0]["body"].split(b"\r\n")
                    if line.lower().startswith(b"content-disposition"))

    @unittest.skipUnless(shutil.which("curl"), "SKIPPED, NOT PASSED: needs curl on PATH")
    def test_real_curl_uploads_special_names_intact(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("r;filename=renamed.png", "a,b.png"):
                with self.subTest(name=name):
                    path = Path(tmp) / name
                    path.write_bytes(b"PNGDATA")
                    self.assertIn(name, self.upload_with_real_curl(str(path)))
            if os.name != "nt":
                with self.subTest(name='q"b\\s.png'):
                    path = Path(tmp) / 'q"b\\s.png'
                    path.write_bytes(b"PNGDATA")
                    self.upload_with_real_curl(str(path))

    @unittest.skipUnless(shutil.which("curl"), "SKIPPED, NOT PASSED: needs curl on PATH")
    def test_real_curl_uploads_from_delimited_working_directory(self):
        for dirname in ("with,comma", "with;semicolon"):
            with self.subTest(dirname=dirname), tempfile.TemporaryDirectory() as tmp:
                workdir = Path(tmp) / dirname
                workdir.mkdir()
                (workdir / "a.png").write_bytes(b"PNGDATA")
                original = os.getcwd()
                os.chdir(workdir)
                try:
                    self.assertIn("a.png", self.upload_with_real_curl("a.png"))
                finally:
                    os.chdir(original)


class MermaidTests(unittest.TestCase):
    def run_main(self, returncode):
        mod = runpy.run_path(str(SCRIPTS / "mermaid_to_png.py"))
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "in.md"
            md.write_text("# One\n\n```mermaid\ngraph TD; A-->B\n```\n")

            def fake(cmd, **kw):
                if returncode == 0:
                    Path(cmd[cmd.index("-o") + 1]).write_bytes(b"png")
                return subprocess.CompletedProcess(cmd, returncode, "", "boom")

            with patch("subprocess.run", side_effect=fake):
                return quiet(mod["main"], [str(md), "--output-dir", tmp])

    def test_exit_zero_when_all_render(self):
        self.assertEqual(self.run_main(0), 0)

    def test_exit_nonzero_when_a_render_fails(self):
        self.assertEqual(self.run_main(1), 1)

    def test_two_blocks_under_one_heading_render_two_files(self) -> None:
        mod = runpy.run_path(str(SCRIPTS / "mermaid_to_png.py"))
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "in.md"
            md.write_text("## Flow\n\n```mermaid\ngraph TD; A-->B\n```\n\n"
                          "```mermaid\ngraph TD; C-->D\n```\n")
            out = Path(tmp) / "out"

            def fake(cmd, **kw):
                Path(cmd[cmd.index("-o") + 1]).write_bytes(b"png")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with patch("subprocess.run", side_effect=fake):
                code = quiet(mod["main"], [str(md), "--output-dir", str(out)])
            self.assertEqual(code, 0)
            self.assertTrue((out / "Flow.png").is_file())
            self.assertTrue((out / "Flow_2.png").is_file())
            self.assertEqual((out / "Flow.mmd").read_text(), "graph TD; A-->B")
            self.assertEqual((out / "Flow_2.mmd").read_text(), "graph TD; C-->D")

    def assert_names(self, headings: list[str], expected: list[str]) -> None:
        mod = runpy.run_path(str(SCRIPTS / "mermaid_to_png.py"))
        with self.subTest(headings=headings), tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "in.md"
            block = "```mermaid\ngraph TD; A-->B\n```\n"
            md.write_text("".join(heading + block for heading in headings))
            names = [name for name, _ in mod["extract_mermaid_blocks"](md)]
            self.assertEqual(names, expected)

    def test_duplicate_names_get_numbered_suffixes(self) -> None:
        self.assert_names(["## Flow\n", "", ""], ["Flow", "Flow_2", "Flow_3"])
        self.assert_names(["## Flow\n", "## Flow\n", "## Flow 2\n"], ["Flow", "Flow_2", "Flow_2_2"])
        self.assert_names(["## One\n", "## Two\n"], ["One", "Two"])
        self.assert_names(["", ""], ["diagram_1", "diagram_2"])

    def test_case_variant_names_count_as_duplicates(self) -> None:
        self.assert_names(["## Flow\n", "## flow\n"], ["Flow", "flow_2"])
        self.assert_names(["## Flow\n", "## Flow 2\n", "## FLOW\n"], ["Flow", "Flow_2", "FLOW_3"])


class EmbedTests(unittest.TestCase):
    def setUp(self):
        self.mod = load("confluence_embed_images.py")
        self.page = {"title": "T", "body": {"storage": {"value": "<p>x</p>"}},
                     "version": {"number": 1}}

    def run_main(self, update):
        g = self.mod["main"].__globals__
        with patch.dict(g, {"get_page": lambda *a: self.page, "update_page": update}):
            return quiet(self.mod["main"], ["1", "d.png", "--token", "t"])

    def test_exit_zero_when_update_succeeds(self):
        self.assertEqual(self.run_main(lambda *a: {"version": {"number": 2}}), 0)

    def test_exit_nonzero_when_update_fails(self):
        def boom(*a):
            raise urllib.error.URLError("down")
        self.assertEqual(self.run_main(boom), 1)

    def test_replacement_preserves_prior_notes_and_intervening_content(self):
        first = ('<ac:structured-macro ac:name="note"><ac:rich-text-body>'
                 '<p>Keep this</p></ac:rich-text-body></ac:structured-macro>')
        between = '<h2>Keep this heading too</h2>'
        placeholder = '<ac:structured-macro ac:name="note"><p>d.png</p></ac:structured-macro>'
        self.page["body"]["storage"]["value"] = first + between + placeholder
        saved = []

        def update(*args):
            saved.append(args[2])
            return {"version": {"number": 2}}

        self.assertEqual(self.run_main(update), 0)
        self.assertEqual(saved, [first + between + self.mod["image_tag"]("d.png", 900)])

    def test_nested_notes_are_preserved_when_appending_an_image(self):
        content = ('<ac:structured-macro ac:name="note"><p>d.png</p>'
                   '<ac:structured-macro ac:name="info"><p>Keep</p></ac:structured-macro>'
                   '</ac:structured-macro>')
        self.page["body"]["storage"]["value"] = content
        saved = []

        def update(*args):
            saved.append(args[2])
            return {"version": {"number": 2}}

        self.assertEqual(self.run_main(update), 0)
        self.assertEqual(saved, [content + "\n" + self.mod["image_tag"]("d.png", 900)])

    def test_image_filename_is_xml_escaped(self):
        from xml.etree import ElementTree

        filename = 'diagram "A&B".png'
        fragment = self.mod["image_tag"](filename, 900)
        root = ElementTree.fromstring(
            '<root xmlns:ac="urn:ac" xmlns:ri="urn:ri">' + fragment + '</root>'
        )
        self.assertEqual(root.find('.//{urn:ri}attachment').attrib['{urn:ri}filename'], filename)

    def run_with_answers(self, *answers, page_id="1"):
        """Run main against raw HTTP bodies (or errors); return (code, stdout, stderr, mock)."""
        effects = []
        for answer in answers:
            if isinstance(answer, bytes):
                resp = MagicMock()
                resp.__enter__.return_value = io.BytesIO(answer)
                effects.append(resp)
            else:
                effects.append(answer)
        out, err = io.StringIO(), io.StringIO()
        with patch("urllib.request.urlopen", side_effect=effects) as opened, \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.mod["main"]([page_id, "d.png", "--token", "t"])
        return code, out.getvalue(), err.getvalue(), opened

    def test_embed_page_id_must_be_ascii_digits(self):
        for page_id in ("../../x", "12a", "", " 12", "١٢٣", "12\n", "²"):
            with self.subTest(page_id=page_id):
                err = io.StringIO()
                with patch("urllib.request.urlopen") as opened, \
                        contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(err):
                    with self.assertRaises(SystemExit) as raised:
                        self.mod["main"]([page_id, "d.png", "--token", "t"])
                self.assertEqual(raised.exception.code, 2)
                self.assertIn(f"PAGE_ID must be digits only (0-9), got {page_id!r}",
                              err.getvalue())
                self.assertIn("usage:", err.getvalue())
                opened.assert_not_called()
        # The check runs before the BASE_URL, SPACE_KEY and token checks.
        err = io.StringIO()
        with patch.dict(self.mod["main"].__globals__, {"BASE_URL": "", "SPACE_KEY": ""}), \
                patch.dict(os.environ, {}, clear=True), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            self.mod["main"](["12a", "d.png"])
        self.assertIn("PAGE_ID must be digits only", err.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            self.mod["main"](["--help"])
        self.assertIn("Confluence page ID (digits only)", out.getvalue())

    def test_embed_digit_page_id_reaches_read_and_update(self):
        for page_id, version in (("1234567890", 1), ("007", 41)):
            with self.subTest(page_id=page_id):
                self.page["version"]["number"] = version
                code, out, _, opened = self.run_with_answers(
                    json.dumps(self.page).encode(),
                    json.dumps({"version": {"number": version + 1}}).encode(),
                    page_id=page_id)
                self.assertEqual(code, 0)
                self.assertIn(f"Updated to version {version + 1}", out)
                read, update = [c.args[0] for c in opened.call_args_list]
                base = f"https://example.invalid/rest/api/content/{page_id}"
                self.assertEqual(read.full_url, base + "?expand=body.storage,version")
                self.assertEqual(update.full_url, base)
                self.assertEqual(json.loads(update.data)["version"], {"number": version + 1})

    def assert_clean_failure(self, answers, prefix, detail):
        code, out, err, opened = self.run_with_answers(*answers)
        self.assertEqual(code, 1)
        self.assertIn(prefix, err)
        self.assertIn(detail, err)
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertNotIn("Updated to version", out)
        self.assertEqual(opened.call_count, len(answers))

    def test_embed_read_html_page_is_clean_error(self):
        prefix = "ERROR: could not read page: "
        for body in (b"<html>Sign in</html>", b""):
            with self.subTest(body=body):
                self.assert_clean_failure([body], prefix, "Expecting value")
        shape = "expected a page object with body.storage.value and version.number"
        body_ok = {"storage": {"value": "<p>x</p>"}}
        version_ok = {"number": 1}
        for payload in (
            [], [self.page], None, "page", {},
            {"version": version_ok},
            {"body": "x", "version": version_ok},
            {"body": {"storage": []}, "version": version_ok},
            {"body": {"storage": {"value": 5}}, "version": version_ok},
            {"body": {"view": {"value": "x"}}, "version": version_ok},
            {"body": body_ok},
            {"body": body_ok, "version": 1},
            {"body": body_ok, "version": {"number": "1"}},
            {"body": body_ok, "version": {"number": 1.5}},
            {"body": body_ok, "version": version_ok},
            {"title": 5, "body": body_ok, "version": version_ok},
        ):
            with self.subTest(payload=payload):
                self.assert_clean_failure([json.dumps(payload).encode()], prefix, shape)
        with self.subTest("network error"):
            self.assert_clean_failure([urllib.error.URLError("read-down")], prefix, "read-down")

    def test_embed_update_wrong_shape_is_clean_error(self):
        read = json.dumps(self.page).encode()
        prefix = "ERROR: page update failed: "
        shape = "expected a page object with version.number"
        for body in (b"{}", b"[]", b"null", b'"ok"', b'{"version": 2}',
                     b'{"version": {}}', b'{"version": {"number": "2"}}',
                     b'{"versions": {"number": 2}}'):
            with self.subTest(body=body):
                self.assert_clean_failure([read, body], prefix, shape)
        for body in (b"<html>Sign in</html>", b""):
            with self.subTest(body=body):
                self.assert_clean_failure([read, body], prefix, "Expecting value")
        with self.subTest("network error"):
            self.assert_clean_failure([read, urllib.error.URLError("put-down")], prefix,
                                      "put-down")


@contextlib.contextmanager
def redirect_server(location, status=302):
    """Redirect the first GET to `location`; answer later GETs with an empty listing."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.headers.get("Authorization"))
            body = b"" if len(seen) == 1 and location else b'{"results": []}'
            self.send_response(status if not body else 200)
            if not body:
                self.send_header("Location", location)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            return None

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", seen
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class RedirectTests(unittest.TestCase):
    def run_main(self, script, args, base):
        main = load(script)["main"]
        err = io.StringIO()
        with patch.dict(os.environ, {"no_proxy": "127.0.0.1"}), \
                patch.dict(main.__globals__, {"BASE_URL": base}), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            return main(args), err.getvalue()

    def test_token_never_follows_a_redirect_to_another_origin(self):
        for script, args in (("confluence_attach.py", ["1", "a.png", "--token", "tok"]),
                             ("confluence_embed_images.py", ["1", "a.png", "--token", "tok"])):
            for status in (301, 302, 303, 307, 308):
                with self.subTest(script=script, status=status), \
                        redirect_server(None) as (other, leaked), \
                        redirect_server(f"{other}/login", status) as (base, _):
                    code, err = self.run_main(script, args, base)
                    self.assertEqual(leaked, [])
                    self.assertEqual(code, 1)
                    self.assertIn(f"redirect to {other} refused", err)
                    self.assertEqual(len(err.strip().splitlines()), 1)

    def test_redirect_with_credentials_is_refused_without_a_traceback(self):
        with redirect_server(None) as (other, leaked):
            location = other.replace("//", "//user:secret@") + "/x"
            with redirect_server(location) as (base, _):
                code, err = self.run_main(
                    "confluence_attach.py", ["1", "a.png", "--token", "tok"], base)
        self.assertEqual((code, leaked), (1, []))
        self.assertIn(f"redirect to {other} refused", err)
        self.assertNotIn("secret", err)

    def test_redirect_within_the_same_origin_is_followed(self):
        with redirect_server("/moved") as (base, seen), \
                patch("subprocess.run", return_value=curl("200")):
            code, _ = self.run_main("confluence_attach.py", ["1", "a.png", "--token", "tok"], base)
        self.assertEqual(code, 0)
        self.assertEqual(seen, ["Bearer tok", "Bearer tok"])


class InputCheckTests(unittest.TestCase):
    NO_TOKEN = {
        "confluence_attach.py": "ERROR: No token found. Set CONFLUENCE_TOKEN or pass --token.",
        "confluence_embed_images.py": "ERROR: No token.",
    }
    LINE_BREAK = "ERROR: the token contains a line break."
    BAD_BASE = "ERROR: CONFLUENCE_BASE_URL must start with http:// or https://."

    def run_main(self, script, token, via, base="https://example.invalid"):
        """Run main on two files; return (code, stdout, stderr, urlopen mock, curl mock).

        `via` is "flag", "env", "absent", or "both" (the flag, with "envtok" in the environment).
        """
        with patch.dict(ENV, {"CONFLUENCE_BASE_URL": base}):
            main = load(script)["main"]
        answer = {"results": [], "title": "T", "body": {"storage": {"value": "<p>x</p>"}},
                  "version": {"number": 1}}
        args = ["1", "a.png", "b.png"] + (["--token", token] if via in ("flag", "both") else [])
        env = {"env": {"CONFLUENCE_TOKEN": token},
               "both": {"CONFLUENCE_TOKEN": "envtok"}}.get(via, {})
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, env, clear=True), \
                patch("urllib.request.urlopen",
                      side_effect=lambda *a, **kw: response(answer)) as opened, \
                patch("subprocess.run", return_value=curl("200")) as invoked, \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(args)
        return code, out.getvalue(), err.getvalue(), opened, invoked

    def assert_refused(self, result, line):
        code, out, err, opened, invoked = result
        self.assertEqual(err, line + "\n")
        self.assertEqual(out, "")
        self.assertEqual(code, 1)
        opened.assert_not_called()
        invoked.assert_not_called()

    def assert_sent(self, script, token, via, sent):
        """Run main; every request and curl input holds `sent`, and no output line does."""
        code, out, err, opened, invoked = self.run_main(script, token, via)
        self.assertEqual(code, 0)
        attach = script == "confluence_attach.py"
        self.assertEqual([c.args[0].get_header("Authorization") for c in opened.call_args_list],
                         [f"Bearer {sent}"] * (1 if attach else 2))
        self.assertEqual([c.kwargs["input"] for c in invoked.call_args_list],
                         [f"Authorization: Bearer {sent}\nX-Atlassian-Token: nocheck\n"]
                         * (2 if attach else 0))
        for part in (sent[:4], sent[-4:]):
            self.assertNotIn(part, out + err)

    def test_token_with_line_break_is_refused(self):
        for script in self.NO_TOKEN:
            for token in ("headmark\ntailmark", "headmark\rtailmark", "headmark\r\ntailmark",
                          "headmark\n tailmark", "Tok1\nX-Evil: 1", "a\nb\nc", "a.b\n\n\tc-d"):
                for via in ("flag", "env"):
                    with self.subTest(script=script, token=token, via=via):
                        self.assert_refused(self.run_main(script, token, via), self.LINE_BREAK)

    def test_schemeless_base_url_is_named(self):
        for script in self.NO_TOKEN:
            for base in ("example.invalid", "localhost:8080", "ftp://example.invalid",
                         "httpx://example.invalid", "https:/example.invalid",
                         "http:example.invalid", "//example.invalid",
                         "example.invalid/https://example.invalid"):
                with self.subTest(script=script, base=base):
                    result = self.run_main(script, "tok", "flag", base)
                    self.assertNotIn("not Confluence JSON", result[2])
                    self.assert_refused(result, self.BAD_BASE)

    def test_whitespace_around_token_is_not_sent(self):
        # The second token holds a backslash and an "n", which is not a line break.
        for script in self.NO_TOKEN:
            for token, sent in ((" tokmark\n", "tokmark"), ("\r\n\tkey\\n2 \r", "key\\n2"),
                                (" AbC123+/xyzLONG== \n", "AbC123+/xyzLONG=="),
                                ("a b\tc", "a b\tc")):
                for via in ("flag", "env"):
                    with self.subTest(script=script, token=token, via=via):
                        self.assert_sent(script, token, via, sent)

    def test_token_flag_wins_over_the_environment_token(self):
        for script in self.NO_TOKEN:
            with self.subTest(script=script):
                self.assert_sent(script, "flagtok", "both", "flagtok")

    def test_blank_or_missing_token_gives_the_no_token_line(self):
        for script, line in self.NO_TOKEN.items():
            for token, via in ((" \t\n", "flag"), ("\r\n ", "env"), ("", "flag"), ("", "env"),
                               (None, "absent")):
                with self.subTest(script=script, token=token, via=via):
                    self.assert_refused(self.run_main(script, token, via), line)

    def test_base_url_is_trimmed_and_its_scheme_may_be_upper_case(self):
        for script in self.NO_TOKEN:
            for base, trimmed in (("HTTPS://example.invalid", "HTTPS://example.invalid"),
                                  (" https://example.invalid/ ", "https://example.invalid"),
                                  ("\thttp://other.invalid//\n", "http://other.invalid"),
                                  (" https://example.invalid:8443/wiki/ ",
                                   "https://example.invalid:8443/wiki")):
                with self.subTest(script=script, base=base):
                    code, _, _, opened, invoked = self.run_main(script, "tok", "flag", base)
                    self.assertEqual(code, 0)
                    for call in opened.call_args_list:
                        url = call.args[0].full_url
                        self.assertTrue(url.startswith(trimmed + "/rest/api/content/1"), url)
                    opened.assert_called()
                    uploads = 2 if script == "confluence_attach.py" else 0
                    self.assertEqual([c.args[0][-1] for c in invoked.call_args_list],
                                     [trimmed + "/rest/api/content/1/child/attachment"] * uploads)

    def test_bad_base_url_is_reported_before_a_bad_token(self):
        for script in self.NO_TOKEN:
            for token in ("headmark\ntailmark", " \n"):
                for via in ("flag", "env"):
                    with self.subTest(script=script, token=token, via=via):
                        result = self.run_main(script, token, via, "example.invalid")
                        self.assert_refused(result, self.BAD_BASE)


class EmbedMessageTests(unittest.TestCase):
    MAYBE = "; the update may have been applied, check the page before you run this again\n"
    APPENDED = "Appended d.png at end of page\n"
    setUp, run_with_answers = EmbedTests.setUp, EmbedTests.run_with_answers

    def failures(self):
        """Return fresh (answer, text) pairs."""
        not_json = "Expecting value: line 1 column 1 (char 0)"
        codes = ((409, "Conflict"), (500, "Broken"), (502, "Bad"))
        cut, slow = MagicMock(), MagicMock()
        cut.__enter__.return_value.read.side_effect = http.client.IncompleteRead(b"ab", 5)
        slow.__enter__.return_value.read.side_effect = TimeoutError("timed out")
        refused = [(urllib.error.HTTPError("https://x.invalid", code, why, {}, io.BytesIO()),
                    f"HTTP Error {code}: {why}") for code, why in codes]
        return [*refused, (urllib.error.URLError("down"), "<urlopen error down>"),
                (TimeoutError("timed out"), "timed out"), (slow, "timed out"),
                (cut, "HTTP exchange failed: IncompleteRead(2 bytes read, 5 more expected)"),
                (b"[" * 200000, "the answer is nested too deeply"),
                (b"<html>login</html>", not_json), (b"", not_json)]

    def fail_with(self, answers, methods):
        """Run main, check the failure and the requests made, and return the one stderr line."""
        code, out, err, opened = self.run_with_answers(*answers, page_id="42")
        self.assertEqual([c.args[0].get_method() for c in opened.call_args_list], methods)
        self.assertIn("/rest/api/content/42", opened.call_args.args[0].full_url)
        self.assertEqual((code, len(err.splitlines())), (1, 1), err)
        self.assertEqual(out, self.APPENDED if "PUT" in methods else "")
        return err

    def test_page_without_a_usable_title_body_or_version_names_all_three(self):
        pages = [{k: v for k, v in self.page.items() if k != gone} for gone in self.page]
        pages += [{**self.page, "title": title} for title in (None, 5, 0, 1.5, [], ["T"], {})]
        pages += [{**self.page, "body": {"storage": {"value": None}}},
                  {**self.page, "version": {"number": None}}]
        pages += [{**pages[0], "titles": "T"}, {}, [], [self.page]]
        for page in pages:
            with self.subTest(page=page):
                err = self.fail_with([json.dumps(page).encode(), b'{"version": {"number": 2}}'],
                                     ["GET"])
                self.assertEqual(err, "ERROR: could not read page: expected a page object with "
                                 "body.storage.value and version.number, and a string title\n")

    def test_failed_update_says_that_it_may_have_been_applied(self):
        shapes = (b"{}", b"[]", b'{"version": {}}', b'{"version": {"number": "2"}}')
        shape = "expected a page object with version.number"
        for answer, text in self.failures() + [(body, shape) for body in shapes]:
            with self.subTest(answer=str(answer)[:60], text=text):
                err = self.fail_with([json.dumps(self.page).encode(), answer], ["GET", "PUT"])
                self.assertEqual(err, f"ERROR: page update failed: {text}{self.MAYBE}")

    def test_failed_update_with_two_images_gives_the_same_warning(self):
        answers, err = [response(self.page), urllib.error.URLError("down")], io.StringIO()
        with patch("urllib.request.urlopen", side_effect=answers) as opened, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = self.mod["main"](["1", "a.png", "b.png", "--token", "t"])
        self.assertEqual((code, opened.call_count), (1, 2))
        self.assertEqual(err.getvalue(),
                         f"ERROR: page update failed: <urlopen error down>{self.MAYBE}")

    def test_failed_read_does_not_say_that_an_update_was_applied(self):
        for answer, text in self.failures():
            with self.subTest(answer=str(answer)[:60], text=text):
                err = self.fail_with([answer, b'{"version": {"number": 2}}'], ["GET"])
                self.assertEqual(err, f"ERROR: could not read page: {text}\n")

    def test_run_that_works_gives_no_warning(self):
        for title, number in (("T", 2), ("5", 42)):
            page = {**self.page, "title": title, "version": {"number": number - 1}}
            code, out, err, _ = self.run_with_answers(
                json.dumps(page).encode(), json.dumps({"version": {"number": number}}).encode())
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(out, f"{self.APPENDED}Updated to version {number}\n")


if __name__ == "__main__":
    unittest.main()
