#!/usr/bin/env python3
"""Diff the Herdr mod gallery index against a ledger of verdicts.

  new     write the mods that still need a verdict to a batch file
  record  append verdicts to the ledger
  status  count the verdicts and list the open ones

The index is third-party data. Every field is validated or cleaned here, and
the names and blurbs it carries stay untrusted text for whoever reads them.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import http.client
import json
import os
import re
import sys
import tempfile
import unicodedata
import urllib.request
from pathlib import Path
from typing import NoReturn

INDEX_URL = "https://assets.herdr.dev/mods/index.json"
SCHEMA_VERSION = 1
MAX_INDEX_BYTES = 64 * 1024 * 1024
VERDICTS = ("candidate", "installed", "declined", "skip", "defer")
# ponytail: one fixed rule brings back a skipped mod that got popular. Turn the
# two numbers into flags if it returns too many mods or too few.
RESURFACE_MIN_STARS = 25
RESURFACE_GROWTH = 4

# A key (owner/repo or owner/repo/path) ends up in shell commands and URLs, so
# each part must be plain: no leading dash, nothing a shell reads specially.
KEY_PART = re.compile(r"[A-Za-z0-9_.][A-Za-z0-9._-]*")
COMMIT = re.compile(r"[0-9a-f]{40}")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
# Text a reader cannot see: controls, format marks (zero-width, bidi, Unicode
# tags), surrogates, private use and unassigned code points.
HIDDEN_CATEGORIES = frozenset({"Cc", "Cf", "Cs", "Co", "Cn"})
# Invisible too, but in other categories: variation selectors, blank fillers.
HIDDEN_RANGES = (
    (0x034F, 0x034F),
    (0x115F, 0x1160),
    (0x3164, 0x3164),
    (0xFE00, 0xFE0F),
    (0xFFA0, 0xFFA0),
    (0xE0100, 0xE01EF),
)


def fail(message: str) -> NoReturn:
    raise SystemExit(f"error: {message}")


def is_hidden(char: str) -> bool:
    code = ord(char)
    return unicodedata.category(char) in HIDDEN_CATEGORIES or any(
        low <= code <= high for low, high in HIDDEN_RANGES
    )


def clean_text(value: object, limit: int) -> str:
    """One visible line: hidden characters and line breaks become spaces."""
    if not isinstance(value, str):
        return ""
    visible = "".join(" " if is_hidden(char) else char for char in value)
    return " ".join(visible.split())[:limit]


def is_safe_key(key: object) -> bool:
    if not isinstance(key, str):
        return False
    parts = key.split("/")
    return len(parts) >= 2 and all(
        KEY_PART.fullmatch(part) and set(part) != {"."} for part in parts
    )


def default_ledger() -> Path:
    home = os.environ.get("HERDR_APP_HOME") or "~/.config/herdr-app"
    return Path(home).expanduser() / "gallery-ledger.jsonl"


def load_index(source: str) -> object:
    if "://" in source and not source.startswith("https://"):
        fail(f"the index URL must be https: {source}")
    try:
        if source.startswith("https://"):
            request = urllib.request.Request(
                source, headers={"User-Agent": "catchup-herdr-gallery"}
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read(MAX_INDEX_BYTES + 1)
        else:
            raw = Path(source).read_bytes()
        if len(raw) > MAX_INDEX_BYTES:
            fail(f"the index is larger than {MAX_INDEX_BYTES} bytes: {source}")
        return json.loads(raw)
    except (OSError, ValueError, RecursionError, http.client.HTTPException) as error:
        fail(f"cannot read the index at {source}: {error!r}")


def clean_entry(raw: object) -> dict | None:
    """One index entry reduced to the fields triage needs, or None if unsafe."""
    if not isinstance(raw, dict):
        return None
    repo, path, commit = raw.get("fullName"), raw.get("path"), raw.get("headCommit")
    if not isinstance(repo, str) or repo.count("/") != 1 or not isinstance(path, str):
        return None
    key = f"{repo}/{path}" if path else repo
    if not is_safe_key(key) or not isinstance(commit, str) or not COMMIT.fullmatch(commit):
        return None
    stars, pushed = raw.get("stars"), raw.get("pushedAt")
    if not isinstance(stars, int) or isinstance(stars, bool) or stars < 0:
        stars = 0
    return {
        "key": key,
        "name": clean_text(raw.get("name"), 80),
        "stars": stars,
        "pushed": pushed[:10] if isinstance(pushed, str) and DAY.match(pushed) else "",
        "blurb": clean_text(raw.get("blurb"), 600),
        "commit": commit[:12],
    }


def parse_index(data: object) -> tuple[dict[str, dict], list[str]]:
    if not isinstance(data, dict) or data.get("schemaVersion") != SCHEMA_VERSION:
        fail(
            f"the index is not schemaVersion {SCHEMA_VERSION}: the gallery changed its "
            "format, so this script must be updated before it is trusted again"
        )
    mods = data.get("mods")
    if not isinstance(mods, list):
        fail("the index has no mods list")
    cleaned = [clean_entry(raw) for raw in mods]
    entries = {entry["key"]: entry for entry in cleaned if entry}
    if not entries:
        fail("the index holds no usable mod")
    warnings = []
    if len(entries) < len(mods):
        warnings.append(f"{len(mods) - len(entries)} malformed or duplicate entries left out")
    source = data.get("source")
    if isinstance(source, dict) and source.get("truncated"):
        warnings.append("the index says it is truncated: some mods are missing")
    return entries, warnings


def read_jsonl(path: Path, what: str) -> list[tuple[int, dict]]:
    try:
        # utf-8-sig: a file saved by a Windows editor may start with a BOM.
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, ValueError) as error:
        fail(f"cannot read the {what} {path}: {error}")
    rows = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            fail(f"{path}:{number}: not JSON")
        if not isinstance(row, dict):
            fail(f"{path}:{number}: not a JSON object")
        rows.append((number, row))
    return rows


def read_ledger(path: Path) -> dict[str, dict]:
    """Latest row per key. A row that is not a verdict stops the run."""
    if not path.exists():
        return {}
    ledger = {}
    for number, row in read_jsonl(path, "ledger"):
        if (
            not is_safe_key(row.get("key"))
            or row.get("verdict") not in VERDICTS
            or not isinstance(row.get("reason", ""), str)
        ):
            fail(f"{path}:{number}: not a ledger row (key, known verdict, text reason)")
        ledger[row["key"]] = row
    return ledger


def read_batch(path: Path) -> dict[str, dict]:
    batch = {}
    for number, row in read_jsonl(path, "batch"):
        if not is_safe_key(row.get("key")):
            fail(f"{path}:{number}: not a batch row (no usable key)")
        batch[row["key"]] = row
    return batch


def reason_to_triage(entry: dict, row: dict | None, today: str) -> str | None:
    """Why this mod needs a verdict now, or None when its last verdict stands."""
    if row is None:
        return "new"
    reason = clean_text(row.get("reason"), 300)
    if row["verdict"] == "defer" and str(row.get("revisit", "")) <= today:
        return f"deferred until {row.get('revisit')}: {reason}"
    if row["verdict"] == "skip":
        was = row["stars"] if isinstance(row.get("stars"), int) else 0
        now = entry["stars"] if isinstance(entry.get("stars"), int) else 0
        if now >= max(RESURFACE_MIN_STARS, RESURFACE_GROWTH * was):
            return f"skipped at {was} stars, now {now}: {reason}"
    return None


def cmd_new(args: argparse.Namespace) -> dict:
    entries, warnings = parse_index(load_index(args.index))
    ledger = read_ledger(args.ledger)
    today = dt.date.today().isoformat()
    todo = []
    for key, entry in entries.items():
        why = reason_to_triage(entry, ledger.get(key), today)
        if why:
            todo.append(entry if why == "new" else {**entry, "why": why})
    todo.sort(key=lambda entry: (-entry["stars"], entry["key"]))
    batch = todo[: args.limit] if args.limit > 0 else todo
    lines = "".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in batch)
    try:
        args.out.write_bytes(lines.encode("utf-8"))
    except OSError as error:
        fail(f"cannot write the batch {args.out}: {error}")
    return {
        "index_mods": len(entries),
        "to_triage": len(todo),
        "batch": len(batch),
        "remaining": len(todo) - len(batch),
        "open_candidates": sum(row["verdict"] == "candidate" for row in ledger.values()),
        "out": str(args.out),
        "warnings": warnings,
    }


def expand_verdicts(path: Path) -> list[dict]:
    """One verdict per key; a line carries one `key` or a list of `keys`."""
    verdicts = []
    for number, item in read_jsonl(path, "verdict file"):
        keys = item.get("keys", [item.get("key")])
        if ("key" in item) == ("keys" in item) or not isinstance(keys, list) or not keys:
            fail(f"{path}:{number}: give either key or a non-empty keys list")
        verdicts += [{**item, "key": key} for key in keys]
    return verdicts


def find_verdict_error(verdict: dict, known: set[str], today: str) -> str | None:
    key, kind, revisit = verdict["key"], verdict.get("verdict"), verdict.get("revisit")
    if not isinstance(key, str) or key not in known:
        return f"unknown key {key!r} (not in the batch or the ledger)"
    if kind not in VERDICTS:
        return f"{key}: verdict must be one of {', '.join(VERDICTS)}"
    if not clean_text(verdict.get("reason"), 300):
        return f"{key}: reason is missing"
    if kind != "defer":
        return f"{key}: only defer takes revisit" if revisit is not None else None
    if not isinstance(revisit, str) or not DAY.fullmatch(revisit) or revisit <= today:
        return f"{key}: defer needs revisit, a YYYY-MM-DD date after today"
    try:
        dt.date.fromisoformat(revisit)
    except ValueError:
        return f"{key}: revisit {revisit} is not a real date"
    return None


def append_rows(path: Path, rows: list[dict]) -> None:
    # ASCII JSON: a row can never fail to encode, whatever a reason holds.
    data = "".join(json.dumps(row) + "\n" for row in rows).encode("ascii")
    try:
        if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
            data = b"\n" + data
        # ponytail: one append per call and no lock. Old rows are never rewritten,
        # so a second writer can at worst add its rows between two of our calls.
        with path.open("ab") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as error:
        fail(f"cannot write the ledger {path}: {error}")


def cmd_record(args: argparse.Namespace) -> dict:
    ledger = read_ledger(args.ledger)
    batch = read_batch(args.batch) if args.batch else {}
    verdicts = expand_verdicts(args.verdicts)
    today = dt.date.today().isoformat()
    known = set(batch) | set(ledger)
    errors = [find_verdict_error(verdict, known, today) for verdict in verdicts]
    seen = collections.Counter(str(verdict["key"]) for verdict in verdicts)
    errors += [f"{key}: given {count} times" for key, count in seen.items() if count > 1]
    errors = [error for error in errors if error]
    if errors:
        more = f"\n... and {len(errors) - 20} more" if len(errors) > 20 else ""
        fail("nothing recorded:\n" + "\n".join(errors[:20]) + more)
    rows = []
    for verdict in verdicts:
        key, last = verdict["key"], ledger.get(verdict["key"], {})
        facts = batch.get(key, last)
        row = {
            "key": key,
            "verdict": verdict["verdict"],
            "reason": clean_text(verdict["reason"], 300),
            "date": today,
            "commit": facts.get("commit"),
            "stars": facts.get("stars"),
        }
        if "revisit" in verdict:
            row["revisit"] = verdict["revisit"]
        # The same verdict on the same facts is not a new decision.
        if any(row.get(f) != last.get(f) for f in ("verdict", "reason", "revisit", "commit", "stars")):
            rows.append(row)
            ledger[key] = row
    if rows:
        append_rows(args.ledger, rows)
    missing = [key for key, entry in batch.items() if reason_to_triage(entry, ledger.get(key), today)]
    return {
        "recorded": len(rows),
        "unchanged": len(verdicts) - len(rows),
        "missing": len(missing),
        "missing_keys": missing[:20],
        "ledger": str(args.ledger),
    }


def cmd_status(args: argparse.Namespace) -> dict:
    rows = list(read_ledger(args.ledger).values())
    reasons = collections.Counter(
        (row["verdict"], row.get("reason", ""))
        for row in rows
        if row["verdict"] in ("skip", "declined")
    )

    def pick(verdict: str, *fields: str) -> list[dict]:
        return [{f: row.get(f) for f in fields} for row in rows if row["verdict"] == verdict]

    return {
        "ledger": str(args.ledger),
        "counts": dict(collections.Counter(row["verdict"] for row in rows)),
        "open_candidates": pick("candidate", "key", "date", "reason"),
        "deferred": pick("defer", "key", "revisit", "reason"),
        # The reasons used so far are the standing rules: reuse their wording.
        "reasons": [
            {"verdict": verdict, "reason": reason, "mods": count}
            for (verdict, reason), count in reasons.most_common(60)
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--ledger", type=Path, default=default_ledger())
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="write the mods that need a verdict to a batch file")
    new.add_argument("--index", default=INDEX_URL, help="https URL or local file")
    new.add_argument("--limit", type=int, default=300, help="batch size, 0 for all")
    new.add_argument(
        "--out", type=Path, default=Path(tempfile.gettempdir()) / "herdr-gallery-batch.jsonl"
    )
    new.set_defaults(run=cmd_new)
    record = commands.add_parser("record", help="append verdicts to the ledger")
    record.add_argument("verdicts", type=Path, help="JSON lines: key or keys, verdict, reason")
    record.add_argument("--batch", type=Path, help="the batch these verdicts answer")
    record.set_defaults(run=cmd_record)
    status = commands.add_parser("status", help="count the verdicts and list the open ones")
    status.set_defaults(run=cmd_status)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.ledger.parent.is_dir():
        # Without this a mistyped home looks like a first run with an empty ledger.
        fail(f"{args.ledger.parent} is not a directory: set HERDR_APP_HOME or pass --ledger")
    # ASCII on stdout: a console that is not UTF-8 must not break the summary.
    json.dump(args.run(args), sys.stdout, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
