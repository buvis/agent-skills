#!/usr/bin/env python3
"""Inject transcript.json (+ optional extract.json) into the SPA template.

Applies the model's text corrections to the turns first, keeping the original
wording in `raw` so the page can show what was changed.

Usage: build.py DIR [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets/template.html"
PLACEHOLDER = "__MEETING_PAYLOAD__"
KNOWN_KEYS = {
    "meta",
    "tldr",
    "summary",
    "agenda",
    "topics",
    "decisions",
    "actions",
    "questions",
    "risks",
    "blockers",
    "assumptions",
    "disagreements",
    "entities",
    "glossary",
    "quotes",
    "sentiment",
    "followups",
    "quality",
    "dynamics",
    "email",
    "corrections",
}


def warn(transcript: dict, message: str) -> None:
    print(f"WARN: {message}", file=sys.stderr)
    transcript.setdefault("warnings", []).append(message)


def build_pattern(needle: str) -> re.Pattern[str]:
    """Word-bounded where the edges are word characters, literal otherwise."""
    head = r"\b" if needle[:1].isalnum() else ""
    tail = r"\b" if needle[-1:].isalnum() else ""
    return re.compile(head + re.escape(needle) + tail, re.IGNORECASE)


def apply_corrections(turns: list[dict], corrections: list[dict]) -> list[dict]:
    log: list[dict] = []
    for fix in corrections:
        old, new = fix.get("from"), fix.get("to")
        if not old or new is None:
            continue
        pattern = build_pattern(old)
        only = fix.get("turn")
        hits = 0
        for turn in turns:
            if only is not None and turn["i"] != only:
                continue
            text, count = pattern.subn(lambda _m: new, turn["text"])
            if count:
                turn.setdefault("raw", turn["text"])
                turn["text"] = text
                hits += count
        log.append(
            {
                "kind": "text",
                "from": old,
                "to": new,
                "reason": fix.get("reason"),
                "applied": hits,
            }
        )
    return log


def load_extract(extract_file: Path, transcript: dict) -> tuple[dict, bool]:
    """Read extract.json when present; warn into the payload when it is not."""
    extract_ran = extract_file.is_file()
    if extract_ran:
        try:
            extract = json.loads(extract_file.read_text(encoding="utf-8"))
        except UnicodeDecodeError as exc:
            sys.exit(f"{extract_file} is not UTF-8 text: {exc}")
        except json.JSONDecodeError as exc:
            sys.exit(f"{extract_file} is not valid JSON: {exc}")
        if not isinstance(extract, dict):
            sys.exit(f"{extract_file} must contain a JSON object")
    else:
        warn(
            transcript,
            "the extraction step (extract.json) hasn't run — building the transcript view only",
        )
        extract = {}

    for key in extract:
        if key not in KNOWN_KEYS:
            warn(
                transcript,
                f"extract.json has unknown key '{key}' — the page will ignore it",
            )
    return extract, extract_ran


def check_turns(turns: object, source: Path) -> None:
    if not isinstance(turns, list):
        sys.exit(
            f"{source} has a malformed 'turns' value: expected a list of turn objects"
        )
    for position, turn in enumerate(turns):
        # type() rather than isinstance(): a boolean is not a turn index
        if (
            not isinstance(turn, dict)
            or type(turn.get("i")) is not int
            or not isinstance(turn.get("text"), str)
        ):
            sys.exit(
                f"{source} has a malformed turn at position {position}: "
                "each turn needs an integer 'i' and a string 'text'"
            )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir", help="debrief dir holding transcript.json and extract.json")
    ap.add_argument("--out", help="output html (default: <dir>/debrief.html)")
    args = ap.parse_args()

    workdir = Path(args.dir).expanduser().resolve()
    source = workdir / "transcript.json"
    if not source.is_file():
        sys.exit(f"missing {source} — run parse.py first")
    try:
        transcript = json.loads(source.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        sys.exit(f"{source} is not UTF-8 text: {exc}")
    except json.JSONDecodeError as exc:
        sys.exit(f"{source} is not valid JSON: {exc}")
    if not isinstance(transcript, dict) or "turns" not in transcript:
        sys.exit(f"{source} is missing a 'turns' key")
    check_turns(transcript["turns"], source)

    extract, extract_ran = load_extract(workdir / "extract.json", transcript)

    corrections = extract.get("corrections") or []
    if not isinstance(corrections, list) or any(
        not isinstance(c, dict)
        or ("from" in c and not isinstance(c["from"], str))
        or ("to" in c and not isinstance(c["to"], str))
        for c in corrections
    ):
        sys.exit(f"{workdir / 'extract.json'} has a malformed 'corrections' value")

    fixes = apply_corrections(transcript["turns"], corrections)
    for fix in fixes:
        if not fix["applied"]:
            warn(
                transcript,
                f"correction '{fix['from']}' -> '{fix['to']}' matched nothing",
            )
    transcript["corrections"] = (transcript.get("corrections") or []) + fixes

    template = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in template:
        sys.exit(f"template {TEMPLATE} has no {PLACEHOLDER} marker")
    # < keeps any transcript turn from moving the tokenizer into script-data-double-escaped state
    payload = json.dumps(
        {"transcript": transcript, "extract": extract, "extract_ran": extract_ran},
        ensure_ascii=False,
    ).replace("<", "\\u003c")

    out = Path(args.out).expanduser() if args.out else workdir / "debrief.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace(PLACEHOLDER, payload), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
