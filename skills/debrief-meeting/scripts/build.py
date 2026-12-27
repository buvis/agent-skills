#!/usr/bin/env python3
"""Inject transcript.json (+ optional extract.json) into the SPA template.

Applies the model's text corrections to the turns first, keeping the original
wording in `raw` so the page can show what was changed.

Usage: build.py DIR [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets/template.html"
PLACEHOLDER = "__MEETING_PAYLOAD__"
TEXT, STRING = "text", "a string"
NUMBER, FLAG, TURN = "a number", "true or false", "a turn number"
CHECKS = {
    TEXT: lambda v: isinstance(v, str) or is_number(v),
    STRING: lambda v: isinstance(v, str),
    NUMBER: lambda v: is_number(v),
    FLAG: lambda v: isinstance(v, bool),
    TURN: lambda v: type(v) is int,
}
ANY_KEY = "*"
# What extract.json may hold, as SKILL.md documents it and the page reads it.
# [x] is a list of x; (x, {...}) is x or an object; null always means "no data".
SCHEMA = {
    "meta": {
        "title": TEXT,
        "date": TEXT,
        "platform": TEXT,
        "type": TEXT,
        "purpose": TEXT,
        "attendees_not_speaking": [TEXT],
    },
    "tldr": [TEXT],
    "summary": STRING,
    "agenda": [
        {"title": TEXT, "planned": FLAG, "t": NUMBER, "end": NUMBER, "coverage": TEXT, "note": TEXT}
    ],
    "topics": [
        {"id": TEXT, "title": TEXT, "t": NUMBER, "end": NUMBER, "summary": TEXT, "notes": [TEXT]}
    ],
    "decisions": [
        {
            "id": TEXT,
            "title": TEXT,
            "t": NUMBER,
            "status": TEXT,
            "decision": TEXT,
            "decider": TEXT,
            "context": TEXT,
            "alternatives": [{"option": TEXT, "why_not": TEXT}],
            "consequences": [TEXT],
            "confidence": TEXT,
            "quote": TEXT,
        }
    ],
    "actions": [
        {
            "id": TEXT,
            "action": TEXT,
            "assignee": TEXT,
            "assignee_confidence": TEXT,
            "due": TEXT,
            "due_raw": TEXT,
            "t": NUMBER,
            "priority": TEXT,
            "status": TEXT,
            "blocked_by": TEXT,
            "quote": TEXT,
            "confidence": TEXT,
        }
    ],
    "questions": [
        {
            "q": TEXT,
            "asked_by": TEXT,
            "t": NUMBER,
            "answered": FLAG,
            "answer": TEXT,
            "owner": TEXT,
        }
    ],
    "risks": [
        {
            "risk": TEXT,
            "raised_by": TEXT,
            "t": NUMBER,
            "severity": TEXT,
            "mitigation": TEXT,
            "addressed": FLAG,
        }
    ],
    "blockers": [{"what": TEXT, "owner": TEXT, "t": NUMBER, "depends_on": TEXT}],
    "assumptions": [{"assumption": TEXT, "by": TEXT, "t": NUMBER, "validated": FLAG}],
    "disagreements": [
        {
            "topic": TEXT,
            "positions": [{"who": TEXT, "stance": TEXT}],
            "t": NUMBER,
            "resolved": FLAG,
            "resolution": TEXT,
        }
    ],
    # The page shows every group it finds here, whatever its name.
    "entities": {
        "metrics": [{"label": TEXT, "value": TEXT, "t": NUMBER}],
        ANY_KEY: [(TEXT, {"name": TEXT, "role": TEXT, "org": TEXT})],
    },
    "glossary": [{"term": TEXT, "expansion": TEXT, "definition": TEXT, "t": NUMBER}],
    "quotes": [{"text": TEXT, "who": TEXT, "t": NUMBER, "why": TEXT}],
    "followups": [{"what": TEXT, "when": TEXT, "who": TEXT}],
    "quality": {
        "on_topic_ratio": NUMBER,
        "tangents": [{"t": NUMBER, "what": TEXT}],
        "notes": [TEXT],
    },
    "dynamics": [TEXT],
    "email": STRING,
    "corrections": [{"from": STRING, "to": STRING, "reason": TEXT, "turn": TURN}],
}


def is_number(value: object) -> bool:
    # type() rather than isinstance(): a boolean is not a number
    return type(value) in (int, float) and math.isfinite(value)


def check_shape(value: object, shape: object, where: str, source: Path) -> list[str]:
    """Stop the build at a value the page cannot show. Return the keys it will ignore."""
    if isinstance(shape, tuple):
        shape = shape[1] if isinstance(value, dict) else shape[0]
    if isinstance(shape, list):
        fits, expected = isinstance(value, list), "a list"
    elif isinstance(shape, dict):
        fits, expected = isinstance(value, dict), "an object"
    else:
        fits, expected = CHECKS[shape](value), shape
    if not fits:
        sys.exit(f"{source} has a malformed '{where}' value: expected {expected}")

    if isinstance(shape, list):
        found = [check_shape(v, shape[0], f"{where}[{n}]", source) for n, v in enumerate(value)]
        return [key for keys in found for key in keys]
    ignored: list[str] = []
    if isinstance(shape, dict):
        for key, item in value.items():
            path = f"{where}.{key}" if where else key
            inner = shape.get(key, shape.get(ANY_KEY))
            if inner is None:
                ignored.append(path)
            elif item is not None:
                ignored += check_shape(item, inner, path, source)
    return ignored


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


def refuse_constant(name: str) -> None:
    """Python reads NaN and Infinity; the browser fails on them and shows no page."""
    raise ValueError(f"{name} is not a JSON number")


def read_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"), parse_constant=refuse_constant)
    except UnicodeDecodeError as exc:
        sys.exit(f"{path} is not UTF-8 text: {exc}")
    except ValueError as exc:
        sys.exit(f"{path} is not valid JSON: {exc}")


def load_extract(extract_file: Path, transcript: dict) -> tuple[dict, bool]:
    """Read extract.json when present; warn into the payload when it is not."""
    extract_ran = extract_file.is_file()
    if extract_ran:
        extract = read_json(extract_file)
        if not isinstance(extract, dict):
            sys.exit(f"{extract_file} must contain a JSON object")
    else:
        warn(
            transcript,
            "the extraction step (extract.json) hasn't run — building the transcript view only",
        )
        extract = {}

    ignored = check_shape(extract, SCHEMA, "", extract_file)
    for key in dict.fromkeys(re.sub(r"\[\d+\]", "[]", path) for path in ignored):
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
    transcript = read_json(source)
    if not isinstance(transcript, dict) or "turns" not in transcript:
        sys.exit(f"{source} is missing a 'turns' key")
    check_turns(transcript["turns"], source)

    extract, extract_ran = load_extract(workdir / "extract.json", transcript)

    fixes = apply_corrections(transcript["turns"], extract.get("corrections") or [])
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

    # Encode before the file is opened, so a failure leaves the last page in place.
    try:
        page = template.replace(PLACEHOLDER, payload).encode("utf-8")
    except UnicodeEncodeError as exc:
        sys.exit(f"{workdir} holds text that is not valid Unicode: {exc}")

    out = Path(args.out).expanduser() if args.out else workdir / "debrief.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(page)
    print(f"wrote {out} ({out.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
