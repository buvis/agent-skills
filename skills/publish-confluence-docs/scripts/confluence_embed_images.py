#!/usr/bin/env python3
"""Embed attached images into a Confluence page by replacing placeholder macros.

Usage:
    python3 confluence_embed_images.py PAGE_ID image1.png [image2.png ...] [--token TOKEN] [--width WIDTH]

For each image, finds a Confluence 'note' macro whose body mentions the image
filename (without extension) and replaces it with an ac:image tag referencing
the attachment. If no matching note macro is found, appends the image at the
end of the page.

Set CONFLUENCE_BASE_URL and CONFLUENCE_SPACE_KEY explicitly.
Token resolution: --token arg > CONFLUENCE_TOKEN environment variable.
"""
import argparse, html, http.client, json, os, re, sys, urllib.error, urllib.parse, urllib.request

BASE_URL = os.environ.get("CONFLUENCE_BASE_URL", "").strip().rstrip("/")
SPACE_KEY = os.environ.get("CONFLUENCE_SPACE_KEY", "")

def origin(url):
    parts = urllib.parse.urlsplit(url)
    return parts.scheme, parts.hostname, parts.port or {"http": 80, "https": 443}.get(parts.scheme)

class SameOriginRedirect(urllib.request.HTTPRedirectHandler):
    """urllib copies Authorization to a redirect target, so refuse another origin."""

    # Python 3.10 has no handler for 308, so the origin check would not run.
    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        netloc = urllib.parse.urlsplit(newurl).netloc
        # Userinfo passes the origin check but breaks http.client, so refuse it too.
        if "@" in netloc or origin(newurl) != origin(req.full_url):
            target = f"{urllib.parse.urlsplit(newurl).scheme}://{netloc.rpartition('@')[2]}"
            raise urllib.error.URLError(
                f"redirect to {target} refused; check CONFLUENCE_BASE_URL")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def get_token(explicit=None):
    if explicit:
        return explicit
    return os.environ.get("CONFLUENCE_TOKEN")

TIMEOUT = 30  # seconds without an answer, for every urlopen call

def fetch_json(req):
    """Return the decoded answer. A failed exchange is a one-line OSError, a bad body a ValueError."""
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
    except (OSError, ValueError) as exc:
        # A redirect loop has a three-line text. str, because the repr can hold the token.
        raise OSError(" ".join(str(exc).split())) from exc
    except http.client.HTTPException as exc:
        # IncompleteRead and BadStatusLine. repr names the type and escapes line breaks.
        raise OSError(f"HTTP exchange failed: {exc!r}") from exc
    try:
        return json.loads(body)
    except RecursionError as exc:
        raise ValueError("the answer is nested too deeply") from exc

def get_page(page_id, token):
    req = urllib.request.Request(
        f"{BASE_URL}/rest/api/content/{page_id}?expand=body.storage,version",
        headers={"Authorization": f"Bearer {token}"}
    )
    page = fetch_json(req)
    try:
        valid = (isinstance(page["body"]["storage"]["value"], str)
                 and isinstance(page["version"]["number"], int)
                 and isinstance(page["title"], str))
    except (KeyError, TypeError):
        valid = False
    if not valid:
        raise ValueError("expected a page object with body.storage.value and version.number, "
                         "and a string title")
    return page

def update_page(page_id, title, content, version, token):
    payload = json.dumps({
        "id": page_id, "type": "page", "title": title,
        "space": {"key": SPACE_KEY},
        "body": {"storage": {"value": content, "representation": "storage"}},
        "version": {"number": version}
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}/rest/api/content/{page_id}", data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="PUT"
    )
    result = fetch_json(req)
    try:
        valid = isinstance(result["version"]["number"], int)
    except (KeyError, TypeError):
        valid = False
    if not valid:
        raise ValueError("expected a page object with version.number")
    return result

def image_tag(filename, width):
    return f'<p><ac:image ac:width="{width}"><ri:attachment ri:filename="{html.escape(filename, quote=True)}" /></ac:image></p>'

def place_image(content, img, width):
    """Return the page content with img in place of its note macro, or at the end."""
    tag = image_tag(img, width)
    stem = os.path.splitext(img)[0]
    # Bound each candidate to one leaf macro; nested notes are preserved.
    pattern = (r'<ac:structured-macro\b(?=[^>]*\bac:name=[\'"]note[\'"])[^>]*>'
               r'(?P<body>(?:(?!</?ac:structured-macro\b).)*)</ac:structured-macro>')
    match = next((m for m in re.finditer(pattern, content, re.DOTALL)
                  if re.search(rf'(?<!\w){re.escape(stem)}(?!\w)',
                               html.unescape(re.sub(r'<[^>]*>', '', m.group("body"))))), None)
    if match:
        content = content[:match.start()] + tag + content[match.end():]
        print(f"Replaced placeholder for {img}")
    else:
        content += f"\n{tag}"
        print(f"Appended {img} at end of page")
    return content

def input_error(token):
    """Return the text for a bad base URL or token, or None. It never quotes either value."""
    if not BASE_URL.lower().startswith(("http://", "https://")):
        return "CONFLUENCE_BASE_URL must start with http:// or https://."
    if not token:
        return "No token."
    if "\r" in token or "\n" in token:
        return "the token contains a line break."
    return None

def main(argv=None):
    """Return 0 only when the page was read and updated."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("page_id", help="Confluence page ID (digits only)")
    p.add_argument("images", nargs="+", help="Image filenames (must be already attached)")
    p.add_argument("--token", default=None)
    p.add_argument("--width", type=int, default=900, help="Display width (default: 900)")
    args = p.parse_args(argv)

    if not (args.page_id.isascii() and args.page_id.isdigit()):
        p.error(f"PAGE_ID must be digits only (0-9), got {args.page_id!r}")
    if not BASE_URL:
        p.error("Set CONFLUENCE_BASE_URL to the selected Confluence instance.")
    if not SPACE_KEY:
        p.error("Set CONFLUENCE_SPACE_KEY to the page's existing space.")

    token = (get_token(args.token) or "").strip()
    problem = input_error(token)
    if problem:
        print(f"ERROR: {problem}", file=sys.stderr)
        return 1

    urllib.request.install_opener(urllib.request.build_opener(SameOriginRedirect))
    try:
        page = get_page(args.page_id, token)
    except (OSError, ValueError) as exc:  # URLError and HTTPError are OSError subclasses
        print(f"ERROR: could not read page: {exc}", file=sys.stderr)
        return 1
    content = page["body"]["storage"]["value"]
    ver = page["version"]["number"]

    for img in args.images:
        content = place_image(content, img, args.width)

    try:
        result = update_page(args.page_id, page["title"], content, ver + 1, token)
    except (OSError, ValueError) as exc:
        print(f"ERROR: page update failed: {exc}; the update may have been applied, "
              "check the page before you run this again", file=sys.stderr)
        return 1
    print(f"Updated to version {result['version']['number']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
