#!/usr/bin/env python3
"""Deterministic half of the glean skill.

  glean.py scan          untracked candidates in $HOME minus settled ledger verdicts
  glean.py check-staged  safety gate over what is staged in the dotfiles repo

Both read the local ledger (default ~/.local/state/glean/ledger.local.json),
whose "config" block names the bare repo and the public ledger. Output is JSON
on stdout. Secret prescreen hits carry keyword and line number, never values.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

HOME = Path.home()
DEFAULT_LEDGER = HOME / ".local/state/glean/ledger.local.json"
VOLATILE = {"skip", "machine"}
STABLE = {"never", "noise", "link", "encrypted"}
RESURFACE_AFTER = timedelta(days=180)
MAX_FILE = 1_000_000
MAX_DIR_FILES = 200
# ~/.local holds per-host data and state, and <repo>/.local is agent scratch:
# neither may reach the dotfiles repo, whatever the ledgers say.
BUILTIN = [
    {"path": ".local/", "verdict": "never", "decided": "2026-10-12"},
    {"path": "*/.local/*", "verdict": "never", "decided": "2026-10-12"},
]

SOFT = re.compile(
    r"api[_-]?key|secret|token|passw|bearer|private[_-]?key|oauth|client_id|credential",
    re.I,
)
# Each alternative is a named category; a hit's label is built from the group
# name alone, so it never carries characters of the matched secret.
HARD = re.compile(
    r"(?P<private_key>BEGIN [A-Z ]*PRIVATE KEY)|(?P<github_token>gh[pousr]_[A-Za-z0-9]{20,})"
    r"|(?P<sk_key>(?<![A-Za-z0-9-])sk-[A-Za-z0-9_-]{20,})"
    r"|(?P<aws_access_key>AKIA[0-9A-Z]{16})|(?P<slack_token>xox[abpr]-[A-Za-z0-9-]{10,})"
)
NOISE_HINT = re.compile(
    r"cache|log|histor|session|state|\.lock$|\.sock$|tmp|backup|\.bak|\.db(-wal|-shm)?$|__pycache__",
    re.I,
)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        sys.exit(f"glean: {path} is not valid JSON: {e}")


def validate_entries(data: dict, path: Path) -> list[dict]:
    entries = data.get("entries", [])
    if not isinstance(entries, list):
        sys.exit(f"glean: {path} has a non-list 'entries'")
    for e in entries:
        if not isinstance(e, dict):
            sys.exit(f"glean: {path} has a non-object entry: {e!r}")
        if not isinstance(e.get("path"), str):
            sys.exit(f"glean: entry in {path} has a missing or non-string 'path': {e!r}")
        v = e.get("verdict")
        if not isinstance(v, str) or v not in VOLATILE | STABLE:
            sys.exit(f"glean: unknown verdict {v!r} for {e.get('path')} in {path}")
        if v in VOLATILE:
            if not (e.get("sha256") or e.get("count_mtime")):
                sys.exit(f"glean: volatile entry {e.get('path')} in {path} needs sha256 or count_mtime")
            sha = e.get("sha256")
            if "sha256" in e and not (isinstance(sha, str) and sha):
                sys.exit(f"glean: volatile entry {e.get('path')} in {path} has a non-string or empty sha256: {sha!r}")
            decided = e.get("decided")
            try:
                date.fromisoformat(decided)
            except (TypeError, ValueError):
                sys.exit(f"glean: volatile entry {e.get('path')} in {path} has invalid decided date {decided!r}")
    return entries


def load_ledgers(local_path: Path) -> tuple[dict, list[dict]]:
    local = load_json(local_path)
    if not isinstance(local, dict):
        sys.exit(f"glean: {local_path} must be a JSON object, not {type(local).__name__}")
    cfg = local.get("config")
    if not isinstance(cfg, dict) or "git_dir" not in cfg:
        sys.exit(
            f"glean: no config in {local_path}. First run: create it with "
            '{"config": {"git_dir": "~/<bare-repo>", "public_ledger": "~/<path>.json"}, "entries": []}'
        )
    if not isinstance(cfg["git_dir"], str):
        sys.exit(f"glean: {local_path} has a non-string 'git_dir': {cfg['git_dir']!r}")
    if "public_ledger" in cfg and not isinstance(cfg["public_ledger"], str):
        sys.exit(f"glean: {local_path} has a non-string 'public_ledger': {cfg['public_ledger']!r}")
    if "link_roots" in cfg and not isinstance(cfg["link_roots"], list):
        sys.exit(f"glean: {local_path} has a non-list 'link_roots': {cfg['link_roots']!r}")
    for r in cfg.get("link_roots", []):
        if not isinstance(r, str):
            sys.exit(f"glean: {local_path} has a non-string 'link_roots' element: {r!r}")
    try:
        configured = git_dir(cfg)
    except RuntimeError:  # expanduser(): no such user
        sys.exit(f"glean: {local_path} has a 'git_dir' with an unknown user: {cfg['git_dir']!r}")
    try:
        resolved = configured.resolve()
        # Python 3.13 resolves a symlink loop without raising, so a link left over is refused too
        supported = resolved.is_relative_to(HOME.resolve()) and not os.path.islink(resolved)
    except (OSError, ValueError, RuntimeError):  # OSError: Windows refuses an over-long path
        supported = False
    if not supported:
        sys.exit(f"glean: git_dir {configured} is outside the supported home layout ({HOME})")
    entries = BUILTIN + validate_entries(local, local_path)
    if cfg.get("public_ledger"):
        public_path = Path(cfg["public_ledger"]).expanduser()
        if not public_path.exists():
            sys.exit(f"glean: public_ledger {public_path} does not exist")
        public = load_json(public_path)
        if not isinstance(public, dict):
            sys.exit(f"glean: {public_path} must be a JSON object, not {type(public).__name__}")
        entries += validate_entries(public, public_path)
    return cfg, entries


def git_dir(cfg: dict) -> Path:
    p = Path(cfg["git_dir"]).expanduser()
    return p if p.is_absolute() else HOME / p


def git(cfg: dict, *args: str) -> str:
    cmd = ["git", f"--git-dir={git_dir(cfg)}", f"--work-tree={HOME}", *args]
    res = subprocess.run(cmd, cwd=HOME, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"glean: git {' '.join(args[:2])} failed: {res.stderr.strip()}")
    return res.stdout


def matches(path: str, pattern: str) -> bool:
    if any(c in pattern for c in "*?["):
        pattern = pattern.rstrip("/")
        # git collapses an untracked dir to `x/.local/`; that kept slash is what `*/.local/*` needs
        return fnmatch.fnmatch(path.rstrip("/"), pattern) or fnmatch.fnmatch(path, pattern)
    if pattern.endswith("/"):
        return path.startswith(pattern) or path + "/" == pattern
    return path.rstrip("/") == pattern


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def is_text(p: Path) -> bool:
    with p.open("rb") as f:
        return b"\0" not in f.read(8192)


def _total_size(files: list[Path]) -> int:
    """Sum of st_size, skipping a file that vanishes between rglob() and stat()."""
    total = 0
    for f in files:
        try:
            total += f.stat().st_size
        except OSError:
            pass
    return total


def scan_lines(text: str) -> list[tuple[int, str]]:
    """(line, keyword) per hit. Never returns the matched value."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        if m := HARD.search(line):
            hits.append((n, "HARD:" + m.lastgroup.replace("_", "-")))
        elif m := SOFT.search(line):
            hits.append((n, m.group(0).lower()))
    return hits


def prescreen(p: Path, rel: str) -> list[dict]:
    try:
        if p.stat().st_size > MAX_FILE or not is_text(p):
            return []
        return [{"file": rel, "line": n, "keyword": k} for n, k in scan_lines(p.read_text(errors="replace"))]
    except OSError as e:
        return [{"file": rel, "line": 0, "keyword": f"unreadable: {e.strerror}"}]


def describe(rel: str) -> dict:
    p = HOME / rel.rstrip("/")
    c: dict = {"path": rel, "hints": [], "secret_hits": []}
    if NOISE_HINT.search(rel):
        c["hints"].append("noise?")
    try:
        link = p.is_symlink()
    except OSError as e:  # a host sandbox can deny lstat on a dotfile: report it, keep scanning
        c.update(kind="file")
        c["hints"].append(f"unreadable: {e.strerror}")
        return c
    if link:
        c.update(kind="symlink", target=str(p.readlink()))
        c["hints"].append("link?")
        return c
    if p.is_dir():
        files = [f for f in sorted(p.rglob("*")) if f.is_file() and not f.is_symlink()]
        c.update(kind="dir", files=len(files), soft_hits=0)
        for f in files[:MAX_DIR_FILES]:
            for hit in prescreen(f, f.relative_to(HOME).as_posix()):
                if hit["keyword"].startswith("HARD:"):
                    c["secret_hits"].append(hit)
                else:
                    c["soft_hits"] += 1
        if len(files) > MAX_DIR_FILES:
            c["hints"].append(f"prescreen capped at {MAX_DIR_FILES} files")
            # too many files to hash: count plus newest whole-second mtime still notices edits and additions
            # a file can vanish between rglob() and stat() (same race prescreen() guards against)
            mtimes = []
            for f in files:
                try:
                    mtimes.append(int(f.stat().st_mtime))
                except OSError:
                    pass
            if mtimes:
                c["count_mtime"] = f"{len(files)}:{max(mtimes)}"
        elif _total_size(files) <= MAX_FILE:
            # ponytail: dir fingerprint = hash of (relpath, file hash); lets skip/machine cover a whole new dir
            c["sha256"] = hashlib.sha256(
                "".join(f"{f.relative_to(p)}\0{sha256(f)}\n" for f in files).encode()
            ).hexdigest()
        return c
    try:
        size = p.stat().st_size
    except OSError as e:  # a host sandbox can deny stat on a dotfile: report it, keep scanning
        c.update(kind="file")
        c["hints"].append(f"unreadable: {e.strerror}")
        return c
    c.update(kind="file", size=size)
    if c["size"] <= MAX_FILE:
        c["sha256"] = sha256(p)
    c["secret_hits"] = prescreen(p, rel)
    return c


def mapped_secrets() -> set[str]:
    mapping = HOME / ".gitsecret/paths/mapping.cfg"
    if not mapping.exists():
        return set()
    return {ln.split(":", 1)[0] for ln in mapping.read_text().splitlines() if ln.strip()}


def secret_gaps(cfg: dict, untracked: list[str]) -> dict:
    mapped = mapped_secrets()
    tracked = git(cfg, "ls-files", ":(top,glob)**/*.secret", ":(top,glob)*.secret").splitlines()
    blobs = set(tracked) | {p for p in untracked if p.endswith(".secret")}
    return {
        "unmapped_blobs": sorted(p for p in blobs if p[: -len(".secret")] not in mapped),
        "mapped_without_tracked_blob": sorted(m for m in mapped if m + ".secret" not in tracked),
    }


def cmd_scan(cfg: dict, entries: list[dict]) -> dict:
    out = git(
        cfg, "ls-files", "-o", "--exclude-standard", "--directory", "--no-empty-directory", "--",
        ":(top,glob).*", ":(top,glob).*/**", ":(top,glob)bin/**",
        ":(top,exclude).Trash/**",
        f":(top,exclude){git_dir(cfg).resolve().relative_to(HOME.resolve())}/**",
    )
    paths = sorted(set(out.splitlines()))
    link_roots = [Path(r).expanduser().resolve() for r in cfg.get("link_roots", [])]
    today = date.today()
    candidates, resurfaced, settled = [], [], 0
    for rel in paths:
        entry = next((e for e in entries if matches(rel, e["path"])), None)
        p = HOME / rel.rstrip("/")
        try:
            linked = p.is_symlink() and any(p.resolve().is_relative_to(r) for r in link_roots)
        except OSError:  # a host sandbox can deny lstat on a dotfile: describe() reports it
            linked = False
        if (entry and entry["verdict"] in STABLE) or linked:
            settled += 1
            continue
        c = describe(rel)
        if entry:  # volatile: quiet only while unchanged and recent
            changed = not any(c.get(k) and c[k] == entry.get(k) for k in ("sha256", "count_mtime"))
            stale = today - date.fromisoformat(entry["decided"]) > RESURFACE_AFTER
            if not changed and not stale:
                settled += 1
                continue
            c["previous"] = {
                "verdict": entry["verdict"],
                "decided": entry["decided"],
                "reason": "content changed" if changed else "decision older than 180 days",
            }
            resurfaced.append(c)
            continue
        candidates.append(c)
    return {
        "candidates": candidates,
        "resurfaced": resurfaced,
        "secret_gaps": secret_gaps(cfg, paths),
        "counts": {"new": len(candidates), "resurfaced": len(resurfaced), "settled": settled},
    }


def cmd_check_staged(cfg: dict, entries: list[dict]) -> dict:
    """Hard fail on anything that must never be pushed; report soft keyword hits."""
    hard, soft = [], []
    raw = git(cfg, "diff", "--cached", "--numstat", "-z", "--diff-filter=ACMR")
    fields = raw.split("\0")
    rows = []
    i = 0
    while i < len(fields) and fields[i]:
        added, _, rest = fields[i].split("\t", 2)
        if rest == "":  # renamed/copied: numstat left the path empty, real path(s) follow as NUL fields
            i += 1
            rows.append((added, fields[i + 1]))
            i += 2
        else:
            rows.append((added, rest))
            i += 1
    mapped = mapped_secrets()
    for added, path in rows:
        if path in mapped:
            hard.append({"path": path, "why": "plaintext of a git-secret file"})
        if any(e["verdict"] == "never" and matches(path, e["path"]) for e in entries):
            hard.append({"path": path, "why": "ledger verdict never"})
        if path.endswith(".secret"):
            if added != "-":
                hard.append({"path": path, "why": ".secret blob is text, not encrypted"})
            continue
        blob = subprocess.run(
            ["git", f"--git-dir={git_dir(cfg)}", "show", f":{path}"], capture_output=True, check=True
        ).stdout
        if b"\0" in blob[:8192]:
            continue
        for n, k in scan_lines(blob.decode(errors="replace")):
            if k.startswith("HARD:"):
                hard.append({"path": path, "line": n, "why": "credential pattern " + k[5:]})
            else:
                soft.append({"path": path, "line": n, "keyword": k})
    return {"ok": not hard, "hard": hard, "soft": soft, "staged": len(rows)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["scan", "check-staged"])
    ap.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = ap.parse_args(argv)
    cfg, entries = load_ledgers(args.ledger.expanduser())
    result = cmd_scan(cfg, entries) if args.command == "scan" else cmd_check_staged(cfg, entries)
    json.dump(result, sys.stdout, indent=1)
    print()
    return 1 if args.command == "check-staged" and not result["ok"] else 0


if __name__ == "__main__":
    sys.exit(main())
