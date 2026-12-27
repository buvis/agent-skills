"""Timeouts, broken exchanges and unusable answers in both Confluence scripts."""

from collections import namedtuple
import contextlib
import email.message
import http.client
import io
import json
import os
import socket
import threading
import unittest
from unittest.mock import MagicMock, patch
import urllib.error
from urllib.parse import parse_qs, urlsplit

from test_confluence_exit_codes import curl, load, response

ATTACH, EMBED = "confluence_attach.py", "confluence_embed_images.py"
LIST_PREFIX = "ERROR: could not list attachments: "
LIST_BODY_PREFIX = LIST_PREFIX + "response is not Confluence JSON (a login or proxy page?): "
READ_PREFIX = "ERROR: could not read page: "
PUT_PREFIX = "ERROR: page update failed: "
PUT_END = "; the update may have been applied, check the page before you run this again"
MARKER = "zqx-marker"  # Made-up text, sent as the token to see where it ends up.
PAGE = {"title": "T", "body": {"storage": {"value": "<p>x</p>"}}, "version": {"number": 1}}

Run = namedtuple("Run", "code err uploads")


def item(title):
    return {"title": title, "id": "id-" + title}


def listing(*titles, more=False):
    links = {"next": "/x"} if more else {}
    return {"results": [item(title) for title in titles], "_links": links}


# Stage name: script, good answers before the broken one, exchange prefix, body prefix.
STAGES = {
    "listing": (ATTACH, [], LIST_PREFIX, LIST_BODY_PREFIX),
    "second listing page": (ATTACH, [listing("b.png", "c.png", more=True)],
                            LIST_PREFIX, LIST_BODY_PREFIX),
    "page read": (EMBED, [], READ_PREFIX, READ_PREFIX),
    "page update": (EMBED, [PAGE], PUT_PREFIX, PUT_PREFIX),
}


def answer_with(**read):
    """An answer whose read() gives `return_value` or raises `side_effect`."""
    resp = MagicMock()
    resp.__enter__.return_value.read = MagicMock(**read)
    return resp


def fake_urlopen(answers):
    """Give each answer once: a JSON payload, a response, or an error to raise."""
    effects = [response(a) if isinstance(a, dict) else a for a in answers]
    # The hard end: a script that asks for more fails here instead of looping.
    effects.append(AssertionError("the script made an unexpected extra request"))
    return patch("urllib.request.urlopen", side_effect=effects)


def call_main(script, base="https://example.invalid", marker=MARKER):
    main, err = load(script)["main"], io.StringIO()
    with patch.dict(os.environ, {"no_proxy": "127.0.0.1"}), \
            patch.dict(main.__globals__, {"BASE_URL": base}), \
            patch("subprocess.run", return_value=curl("200")) as uploads, \
            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        code = main(["1", "a.png", "--token", marker])
    return Run(code, err.getvalue(), uploads)


class TransportCase(unittest.TestCase):
    def assert_one_error_line(self, run, start):
        self.assertEqual(run.code, 1, run.err)
        self.assertEqual(len(run.err.splitlines()), 1, run.err)
        self.assertEqual(run.err[:len(start)], start)
        self.assertNotIn(MARKER, run.err)
        run.uploads.assert_not_called()

    def assert_stage_fails(self, stage, answer, text, body_failure=False):
        script, before, exchange_prefix, body_prefix = STAGES[stage]
        line = (body_prefix if body_failure else exchange_prefix) + text
        if stage == "page update":
            line += PUT_END
        with fake_urlopen([*before, answer]) as opened:
            run = call_main(script)
        self.assert_one_error_line(run, line)
        self.assertEqual(run.err, line + "\n")
        self.assertEqual(opened.call_count, len(before) + 1)


class TimeoutArgumentTests(TransportCase):
    def test_every_request_has_a_thirty_second_timeout(self):
        cases = {
            "one listing page": (ATTACH, [listing("b.png")]),
            "three listing pages": (ATTACH, [listing("b.png", more=True),
                                             listing("c.png", more=True), listing("d.png")]),
            "page read and update": (EMBED, [PAGE, {"version": {"number": 2}}]),
        }
        for name, (script, answers) in cases.items():
            with self.subTest(name), fake_urlopen(answers) as opened:
                run = call_main(script)
                self.assertEqual(run.code, 0, run.err)
                sent = [(call.kwargs.get("timeout"), call.args[0].get_header("Authorization"))
                        for call in opened.call_args_list]
                self.assertEqual(sent, [(30, f"Bearer {MARKER}")] * len(answers))


class PageUpdateTests(TransportCase):
    def test_update_keeps_the_page_text_and_adds_the_image(self):
        with fake_urlopen([PAGE, {"version": {"number": 2}}]) as opened:
            run = call_main(EMBED)
        self.assertEqual(run.code, 0, run.err)
        sent = json.loads(opened.call_args_list[1].args[0].data)
        self.assertEqual((sent["title"], sent["space"]["key"], sent["version"]["number"]),
                         ("T", "EX", 2))
        storage = sent["body"]["storage"]["value"]
        self.assertEqual(storage[:len("<p>x</p>")], "<p>x</p>")
        self.assertIn('ri:filename="a.png"', storage)


class ExchangeFailureTests(TransportCase):
    def test_timeout_while_connecting_or_reading_is_one_error_line(self):
        error = TimeoutError("timed out")
        for stage in STAGES:
            for source, answer in (("urlopen", error), ("read", answer_with(side_effect=error))):
                with self.subTest(stage=stage, raised_by=source):
                    self.assert_stage_fails(stage, answer, "timed out")

    def test_request_error_text_is_one_line(self):
        cases = [
            (urllib.error.URLError("down"), "<urlopen error down>"),
            (urllib.error.URLError("down \r\n\t again"), "<urlopen error down again>"),
            (urllib.error.URLError("down\x0b\x0c\x85\u2028again"), "<urlopen error down again>"),
            (urllib.error.HTTPError("https://example.invalid", 503, "Try\n  later",
                                    email.message.Message(), io.BytesIO()),
             "HTTP Error 503: Try later"),
            (ValueError("bad\n\nheader\tvalue"), "bad header value"),
        ]
        for stage in STAGES:
            for error, text in cases:
                with self.subTest(stage=stage, text=text):
                    self.assert_stage_fails(stage, error, text)

    def test_http_protocol_error_is_named_by_its_type(self):
        cases = [
            (http.client.IncompleteRead(b"ab", 5),
             "HTTP exchange failed: IncompleteRead(2 bytes read, 5 more expected)"),
            (http.client.BadStatusLine("nonsense"),
             "HTTP exchange failed: BadStatusLine('nonsense')"),
            (http.client.InvalidURL("bad port"), "HTTP exchange failed: InvalidURL('bad port')"),
            (http.client.LineTooLong("header line"),
             "HTTP exchange failed: "
             "LineTooLong('got more than 65536 bytes when reading header line')"),
            # An HTTPException that is also an OSError keeps the plain OSError text.
            (http.client.RemoteDisconnected("peer left"), "peer left"),
        ]
        for stage in STAGES:
            for error, text in cases:
                for source, answer in (("urlopen", error),
                                       ("read", answer_with(side_effect=error))):
                    with self.subTest(stage=stage, text=text, raised_by=source):
                        self.assert_stage_fails(stage, answer, text)


class UnusableBodyTests(TransportCase):
    def test_binary_body_is_one_error_line(self):
        for stage, (script, before, _, body_prefix) in STAGES.items():
            binary = answer_with(return_value=b"\x89PNG\r\n\x1a\n")
            with self.subTest(stage=stage), fake_urlopen([*before, binary]) as opened:
                run = call_main(script)
                self.assert_one_error_line(run, body_prefix)
                self.assertIn("can't decode byte", run.err)
                if stage == "page update":
                    self.assertEqual(run.err[-len(PUT_END) - 1:], PUT_END + "\n")
                else:
                    self.assertNotIn("may have been applied", run.err)
                self.assertEqual(opened.call_count, len(before) + 1)

    def test_deeply_nested_body_is_one_error_line(self):
        for stage in STAGES:
            with self.subTest(stage=stage):
                self.assert_stage_fails(stage, answer_with(return_value=b"[" * 200000),
                                        "the answer is nested too deeply", body_failure=True)


class ListingShapeTests(TransportCase):
    def assert_accepted(self, pages, expected):
        """Check the returned map, then a whole run; return the start value of each request."""
        with fake_urlopen(pages) as opened:
            found = load(ATTACH)["get_existing_attachments"]("1", MARKER)
        self.assertEqual({title: str(id_) for title, id_ in found.items()}, expected)
        self.assertEqual(opened.call_count, len(pages))
        with fake_urlopen(pages):
            run = call_main(ATTACH)
        self.assertEqual(run.code, 0, run.err)
        run.uploads.assert_called_once()
        urls = [call.args[0].full_url for call in opened.call_args_list]
        return [parse_qs(urlsplit(url).query)["start"] for url in urls]

    def test_null_results_is_refused(self):
        for stage in ("listing", "second listing page"):
            with self.subTest(stage=stage):
                self.assert_stage_fails(stage, {"results": None},
                                        "expected a JSON object with a results list",
                                        body_failure=True)

    def test_item_without_usable_title_and_id_is_refused(self):
        bad_items = [
            {"title": "a.png"}, {"id": "1"}, {}, {"title": 5, "id": "1"},
            {"title": None, "id": "1"}, {"title": "a.png", "id": None},
            {"title": "a.png", "id": ["1"]}, "a.png", None, ["a.png", "1"],
            {"title": ["x"], "id": "1"}, {"title": {}, "id": "1"},
            {"title": "a.png", "id": {}}, {"title": "a.png", "id": 1.5},
        ]
        for stage in ("listing", "second listing page"):
            for bad in bad_items:
                for results in ([bad], [item("b.png"), bad]):
                    with self.subTest(stage=stage, results=results):
                        self.assert_stage_fails(
                            stage, {"results": results},
                            "expected a title and an id in every listing item",
                            body_failure=True)

    def test_links_that_are_not_an_object_are_refused(self):
        for stage in ("listing", "second listing page"):
            for links in (None, [], ["next"], "next", 5, False):
                with self.subTest(stage=stage, links=links):
                    self.assert_stage_fails(
                        stage, {"results": [item("b.png")], "_links": links},
                        "expected _links to be a JSON object", body_failure=True)

    def test_page_without_a_new_title_stops_the_listing(self):
        # Each page follows a first page with b.png and c.png: all of it, a part, another id.
        new_id = {"results": [{"title": "b.png", "id": "other"}], "_links": {"next": "/x"}}
        for page in (listing("b.png", "c.png", more=True), listing("c.png", more=True), new_id):
            with self.subTest(page=page):
                self.assert_stage_fails("second listing page", page,
                                        "a listing page repeats earlier attachments",
                                        body_failure=True)

    def test_page_that_repeats_an_older_page_stops_the_listing(self):
        pages = [listing(title, more=True) for title in ("b.png", "c.png", "b.png")]
        with fake_urlopen(pages) as opened:
            run = call_main(ATTACH)
        line = LIST_BODY_PREFIX + "a listing page repeats earlier attachments"
        self.assert_one_error_line(run, line)
        self.assertEqual(run.err, line + "\n")
        self.assertEqual(opened.call_count, 3)

    def test_listed_attachment_is_updated_under_its_id(self):
        for id_ in (7, "08"):
            results = [{"title": "a.png", "id": id_}]
            with self.subTest(id=id_), fake_urlopen([{"results": results}]):
                run = call_main(ATTACH)
                self.assertEqual(run.code, 0, run.err)
                run.uploads.assert_called_once()
                end = f"/rest/api/content/1/child/attachment/{id_}/data"
                self.assertEqual(run.uploads.call_args.args[0][-1][-len(end):], end)

    def test_integer_and_string_ids_are_accepted(self):
        results = [{"title": "b.png", "id": 7}, {"title": "c.png", "id": "08"}]
        self.assert_accepted([{"results": results}], {"b.png": "7", "c.png": "08"})

    def test_last_page_may_repeat_earlier_titles(self):
        pages = [listing("b.png", "c.png", more=True), listing("b.png")]
        self.assert_accepted(pages, {"b.png": "id-b.png", "c.png": "id-c.png"})

    def test_empty_page_ends_the_listing(self):
        for more in (False, True):
            with self.subTest(more=more):
                self.assert_accepted([listing(more=more)], {})
                self.assert_accepted([listing("b.png", more=True), listing(more=more)],
                                     {"b.png": "id-b.png"})

    def test_page_with_one_new_title_continues_the_listing(self):
        pages = [listing("b.png", more=True), listing("b.png", "c.png", more=True),
                 listing("d.png")]
        starts = self.assert_accepted(
            pages, {"b.png": "id-b.png", "c.png": "id-c.png", "d.png": "id-d.png"})
        self.assertEqual(starts, [["0"], ["1"], ["3"]])


def http_answer(body, length=None):
    size = len(body) if length is None else length
    return b"HTTP/1.1 200 OK\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % size + body


def read_request(stream):
    """Read the head and the body: a close with unread bytes can reset the connection."""
    lines = []
    for line in stream:
        if line == b"\r\n":
            break
        lines.append(line.decode("latin-1").strip())
    sizes = [line.split(":")[1] for line in lines if line.lower().startswith("content-length:")]
    stream.read(int(sizes[0]) if sizes else 0)
    return lines


@contextlib.contextmanager
def raw_server(*answers):
    """Send fixed bytes, one answer per connection; the last answer repeats."""
    seen, stop = [], threading.Event()
    default_timeout = socket.getdefaulttimeout()
    listener = socket.create_server(("127.0.0.1", 0))
    listener.settimeout(0.1)

    def serve():
        while not stop.is_set():
            try:
                conn = listener.accept()[0]
                with conn:
                    conn.settimeout(5)
                    with conn.makefile("rb") as stream:
                        seen.append(read_request(stream))
                    conn.sendall(answers[min(len(seen), len(answers)) - 1])
            except OSError:  # No connection yet, or the client went away: look at `stop` again.
                continue

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    socket.setdefaulttimeout(10)  # A script without its own timeout must not hang the suite.
    try:
        yield f"http://127.0.0.1:{listener.getsockname()[1]}", seen
    finally:
        socket.setdefaulttimeout(default_timeout)
        stop.set()
        thread.join(10)
        listener.close()


class RealSocketTests(TransportCase):
    CUT = http_answer(b'{"results"', length=50)
    GARBAGE = b"garbage\r\n\r\n"
    LOOP = (b"HTTP/1.1 302 Found\r\nLocation: /loop\r\nContent-Length: 0\r\n"
            b"Connection: close\r\n\r\n")

    def run_on_server(self, script, prefix, *answers):
        with raw_server(*answers) as (base, seen):
            run = call_main(script, base)
        self.assert_one_error_line(run, prefix)
        self.assertNotIn("not Confluence JSON", run.err)
        self.assertIn(f"Authorization: Bearer {MARKER}", seen[0])
        return run.err, [lines[0].split()[0] for lines in seen]

    def test_broken_first_answer_is_one_error_line(self):
        for script, prefix in ((ATTACH, LIST_PREFIX), (EMBED, READ_PREFIX)):
            for answer, name in ((self.CUT, "IncompleteRead"), (self.GARBAGE, "BadStatusLine")):
                with self.subTest(script=script, name=name):
                    err, methods = self.run_on_server(script, prefix, answer)
                    self.assertIn(f"HTTP exchange failed: {name}(", err)
                    self.assertEqual(methods, ["GET"])

    def test_redirect_loop_in_the_same_origin_is_one_error_line(self):
        for script, prefix in ((ATTACH, LIST_PREFIX), (EMBED, READ_PREFIX)):
            with self.subTest(script=script):
                err, methods = self.run_on_server(script, prefix, self.LOOP)
                self.assertIn("HTTP Error 302", err)
                self.assertGreater(len(methods), 1)
                self.assertEqual(set(methods), {"GET"})

    def test_short_answer_to_the_update_is_one_error_line(self):
        page = http_answer(json.dumps(PAGE).encode())
        err, methods = self.run_on_server(EMBED, PUT_PREFIX, page, self.CUT)
        self.assertIn("HTTP exchange failed: IncompleteRead(", err)
        self.assertEqual(err[-len(PUT_END) - 1:], PUT_END + "\n")
        self.assertEqual(methods, ["GET", "PUT"])

    def test_token_outside_latin_1_stays_out_of_the_error_line(self):
        for script, prefix in ((ATTACH, LIST_PREFIX), (EMBED, READ_PREFIX)):
            with self.subTest(script=script), raw_server(self.GARBAGE) as (base, seen):
                run = call_main(script, base, "zqx\u2019wvj")
                self.assert_one_error_line(run, prefix)
                self.assertIn("can't encode character", run.err)
                for part in ("zqx", "wvj", "\u2019", "not Confluence JSON"):
                    self.assertNotIn(part, run.err)
                self.assertEqual(seen, [])
