#!/usr/bin/env python3
"""Upload or update file attachments on a Confluence page.

Usage:
    python3 confluence_attach.py PAGE_ID file1.png [file2.png ...] [--token TOKEN]

Uploads files as attachments. If an attachment with the same filename already
exists, it updates the existing attachment data.

Set CONFLUENCE_BASE_URL explicitly. Token comes from --token or CONFLUENCE_TOKEN.
No agent configuration files are read.
"""
import argparse, http.client, json, os, subprocess, sys, urllib.error, urllib.parse, urllib.request

BASE_URL = os.environ.get("CONFLUENCE_BASE_URL", "").strip().rstrip("/")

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

PAGE_SIZE = 100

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

def get_existing_attachments(page_id, token):
    """Map attachment title to id, following every page of the listing."""
    existing = {}
    start = 0
    while True:
        req = urllib.request.Request(
            f"{BASE_URL}/rest/api/content/{page_id}/child/attachment"
            f"?start={start}&limit={PAGE_SIZE}",
            headers={"Authorization": f"Bearer {token}"}
        )
        data = fetch_json(req)
        results = data.get("results", []) if isinstance(data, dict) else None
        if not isinstance(results, list):
            raise ValueError("expected a JSON object with a results list")
        if not all(isinstance(a, dict) and isinstance(a.get("title"), str)
                   and isinstance(a.get("id"), (str, int)) for a in results):
            raise ValueError("expected a title and an id in every listing item")
        links = data.get("_links", {})
        if not isinstance(links, dict):
            raise ValueError("expected _links to be a JSON object")
        known = len(existing)
        existing.update({a["title"]: a["id"] for a in results})
        if not results or "next" not in links:
            return existing
        if len(existing) == known:
            raise ValueError("a listing page repeats earlier attachments")
        start += len(results)

def upload(page_id, filepath, token, existing):
    filename = os.path.basename(filepath)
    att_id = existing.get(filename)
    if att_id:
        url = f"{BASE_URL}/rest/api/content/{page_id}/child/attachment/{att_id}/data"
        action = "Updated"
    else:
        url = f"{BASE_URL}/rest/api/content/{page_id}/child/attachment"
        action = "Uploaded"

    path = os.path.join(os.getcwd(), filepath)
    escaped_path = path.replace("\\", "\\\\").replace('"', '\\"')
    form_value = f'file=@"{escaped_path}"'
    r = subprocess.run([
        "curl", "-s", "-o", os.devnull, "-w", "%{http_code}",
        "-H", "@-",
        "-X", "POST", "-F", form_value, url
    ], input=f"Authorization: Bearer {token}\nX-Atlassian-Token: nocheck\n",
        capture_output=True, text=True)

    code = r.stdout.strip()
    ok = r.returncode == 0 and code.startswith("2")
    print(f"{'OK' if ok else 'FAIL'}: {action} {filename} (HTTP {code})")
    return ok

def input_error(token):
    """Return the text for a bad base URL or token, or None. It never quotes either value."""
    if not BASE_URL.lower().startswith(("http://", "https://")):
        return "CONFLUENCE_BASE_URL must start with http:// or https://."
    if not token:
        return "No token found. Set CONFLUENCE_TOKEN or pass --token."
    if "\r" in token or "\n" in token:
        return "the token contains a line break."
    return None

def main(argv=None):
    """Return 0 only when every file was uploaded or updated."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("page_id", help="Confluence page ID (digits only)")
    p.add_argument("files", nargs="+", help="Files to attach")
    p.add_argument("--token", default=None, help="Bearer token")
    args = p.parse_args(argv)
    if not (args.page_id.isascii() and args.page_id.isdigit()):
        p.error(f"PAGE_ID must be digits only (0-9), got {args.page_id!r}")

    if not BASE_URL:
        p.error("Set CONFLUENCE_BASE_URL to the selected Confluence instance.")

    token = (get_token(args.token) or "").strip()
    problem = input_error(token)
    if problem:
        print(f"ERROR: {problem}", file=sys.stderr)
        return 1

    urllib.request.install_opener(urllib.request.build_opener(SameOriginRedirect))
    try:
        existing = get_existing_attachments(args.page_id, token)
    except OSError as exc:  # URLError and HTTPError are OSError subclasses
        print(f"ERROR: could not list attachments: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:  # JSON and decode errors are ValueError subclasses
        print("ERROR: could not list attachments: response is not Confluence JSON "
              f"(a login or proxy page?): {exc}", file=sys.stderr)
        return 1
    failed = [f for f in args.files if not upload(args.page_id, f, token, existing)]
    if failed:
        print(f"ERROR: {len(failed)} of {len(args.files)} attachment(s) failed: "
              + ", ".join(failed), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
