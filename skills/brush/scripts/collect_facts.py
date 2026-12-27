#!/usr/bin/env python3
"""Collect read-only git hygiene facts for the brush skill; prints JSON.

Only mutation: the squash-merge probe writes a dangling commit object
(git commit-tree, the git-delete-squashed trick); gc removes it later.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIMEOUT = 30
FSCK_TIMEOUT = 300
GREP_CAP = 30
SQUASH_CAP = 20

OS_JUNK = (".DS_Store", "Thumbs.db", "desktop.ini")
JUNK_FILES = (
    "*.log", "*.tmp", "*.temp", "*.swp", "*.swo", "*~", "*.orig", "*.rej",
    "*.bak", "*.pyc", "*.pyo", "nohup.out", "npm-debug.log*",
    "yarn-error.log*", "core", "core.[0-9]*", "*.pid", ".coverage",
    "coverage.xml", "=", "-", "*.stackdump",
)
JUNK_DIRS = (
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox",
    "htmlcov", ".ipynb_checkpoints",
)
IGNORE_GAP_DIRS = ("node_modules", "target", "dist", "build", ".venv", "venv")
SCRATCH = ("debug_*", "scratch*", "tmp_*", "test.py", "test.sh", "out.txt")
DOC_SUFFIXES = (".md", ".rst", ".txt", ".adoc")
DOC_NAMES = ("license", "readme", "changelog", "notice", "authors", "todo")
SECRETS = (".env*", "*.pem", "*.key", "id_rsa*", "id_ed25519*", "*.p12",
           "*.keystore")


def git_out(root: Path, *args: str, ok_rc: tuple = (0,)) -> str:
    p = subprocess.run(["git", "-C", str(root), *args],
                       capture_output=True, text=True, timeout=TIMEOUT)
    if p.returncode not in ok_rc:
        raise RuntimeError(
            f"git {' '.join(args)} rc={p.returncode}: {p.stderr.strip()[:200]}")
    return p.stdout


def git_rc(root: Path, *args: str) -> int:
    p = subprocess.run(["git", "-C", str(root), *args],
                       capture_output=True, text=True, timeout=TIMEOUT)
    return p.returncode


def gather_repo_ctx(start: Path) -> dict:
    ctx: dict = {"refusals": []}
    try:
        top = git_out(start, "rev-parse", "--show-toplevel").strip()
    except (RuntimeError, subprocess.SubprocessError) as e:
        return {"refusals": [f"not a git work-tree: {e}"]}
    root = Path(top)
    git_dir = git_out(start, "rev-parse", "--absolute-git-dir").strip()
    if root == Path.home():
        ctx["refusals"].append(
            "home work-tree (dotfiles bare repo): brush refuses to run here")
    ctx.update(root=str(root), git_dir=git_dir,
               head=git_out(root, "rev-parse", "HEAD").strip()[:12],
               branch=git_out(root, "branch", "--show-current").strip() or None)
    try:
        ctx["autopilot_live"] = subprocess.run(
            ["pgrep", "-f", "autoclaude"], capture_output=True).returncode == 0
    except OSError:  # no pgrep here; the batch guard is the human's then
        ctx["autopilot_live"] = False
    ops = [m for m in ("rebase-merge", "rebase-apply", "MERGE_HEAD",
                       "CHERRY_PICK_HEAD", "BISECT_LOG", "REVERT_HEAD")
           if (Path(git_dir) / m).exists()]
    ctx["in_progress_op"] = ops or None
    return ctx


def detect_default_branch(root: Path) -> str:
    if git_rc(root, "show-ref", "--verify", "-q", "refs/heads/master") == 0:
        return "master"
    if "origin" in git_out(root, "remote").splitlines():
        head = git_out(root, "symbolic-ref", "refs/remotes/origin/HEAD",
                       ok_rc=(0, 1, 128)).strip()
        if head.startswith("refs/remotes/origin/"):
            return head.removeprefix("refs/remotes/origin/")
    if git_rc(root, "show-ref", "--verify", "-q", "refs/heads/main") == 0:
        return "main"
    return git_out(root, "branch", "--show-current").strip()


def classify_path(rel: str) -> str:
    """Order matters: protective classes win before junk classes."""
    parts = rel.split("/")
    name = parts[-1]
    if rel.startswith("docs/dev/"):
        return "development"  # managed by project-management/tmp policy
    if any(fnmatch.fnmatch(name, g) for g in SECRETS):
        return "secret"
    if any(seg in JUNK_DIRS for seg in parts[:-1]) or name in JUNK_DIRS:
        return "junk-dir"
    if name in OS_JUNK:
        return "os-junk"
    if parts[0] in ("docs", "doc") or name.lower().startswith(DOC_NAMES) \
            or Path(name).suffix in DOC_SUFFIXES:
        return "doc"
    if parts[0] in IGNORE_GAP_DIRS:
        return "heavy"
    if any(fnmatch.fnmatch(name, g) for g in JUNK_FILES):
        return "junk"
    if any(fnmatch.fnmatch(name.lower(), g) for g in SCRATCH) \
            and len(parts) <= 2:
        return "scratch"
    return "other"  # untracked is not disposable: kept, only counted


def is_referenced(root: Path, name: str) -> bool | None:
    """True if any tracked file mentions this basename (git grep)."""
    rc = git_rc(root, "grep", "-l", "-F", "--", name)
    return rc == 0 if rc in (0, 1) else None


def stat_entry(root: Path, rel: str, cls: str) -> dict:
    p = root / rel
    try:
        st = p.stat()
        age = int((time.time() - st.st_mtime) // 86400)
        size = st.st_size if p.is_file() else None
    except OSError:
        age, size = None, None
    return {"path": rel, "class": cls, "age_days": age, "size": size}


def gather_untracked(root: Path, fast: bool) -> dict:
    raw = git_out(root, "ls-files", "--others", "--exclude-standard", "-z")
    items: list[dict] = []
    counts: dict = {}
    heavy: set = set()
    junk_dir_seen: set = set()
    greps = 0
    for rel in filter(None, raw.split("\0")):
        cls = classify_path(rel)
        counts[cls] = counts.get(cls, 0) + 1
        if cls == "heavy":
            heavy.add(rel.split("/")[0])
            continue
        if cls in ("development", "doc", "other"):
            continue  # keep by default; never candidates
        if cls == "junk-dir":  # collapse to the topmost junk dir
            parts = rel.split("/")
            idx = next(i for i, s in enumerate(parts) if s in JUNK_DIRS)
            rel = "/".join(parts[:idx + 1])
            if rel in junk_dir_seen:
                continue
            junk_dir_seen.add(rel)
        entry = stat_entry(root, rel, cls)
        wants_grep = cls == "scratch" or Path(rel).suffix in (
            ".py", ".sh", ".js", ".ts")
        if not fast and wants_grep and greps < GREP_CAP:
            greps += 1
            entry["referenced"] = is_referenced(root, Path(rel).name)
        items.append(entry)
    return {"counts": counts, "candidates": items[:200],
            "heavy_dirs": sorted(heavy)}


def probe_squash(root: Path, default: str, branch: str) -> bool | None:
    try:
        mb = git_out(root, "merge-base", default, branch).strip()
        tree = git_out(root, "rev-parse", f"{branch}^{{tree}}").strip()
        tmp = git_out(root, "commit-tree", tree, "-p", mb, "-m",
                      "brush-squash-probe").strip()
        return git_out(root, "cherry", default, tmp).startswith("-")
    except (RuntimeError, subprocess.SubprocessError):
        return None


def gather_branches(root: Path, default: str, fast: bool) -> list[dict]:
    fmt = ("%(refname:lstrip=2)%00%(objectname:short)%00%(upstream:track)%00"
           "%(committerdate:unix)")
    current = git_out(root, "branch", "--show-current").strip()
    base = f"refs/heads/{default}"
    out: list[dict] = []
    probes = 0
    refs = git_out(root, "for-each-ref", "refs/heads", f"--format={fmt}")
    for line in filter(None, refs.split("\n")):
        name, sha, track, cdate = line.split("\0")
        if name in (current, default):
            continue
        branch_ref = f"refs/heads/{name}"
        b = {"name": name, "sha": sha, "gone": track == "[gone]",
             "no_upstream": track == "",
             "age_days": int((time.time() - int(cdate)) // 86400),
             "merged": git_rc(root, "merge-base", "--is-ancestor",
                              branch_ref, base) == 0}
        try:
            lr = git_out(root, "rev-list", "--left-right", "--count",
                         f"{base}...{branch_ref}").split()
            b["behind"], b["ahead"] = int(lr[0]), int(lr[1])
        except (RuntimeError, subprocess.SubprocessError, ValueError):
            b["behind"] = b["ahead"] = None
        if not fast and not b["merged"] and b["gone"] and probes < SQUASH_CAP:
            probes += 1
            b["squash_merged"] = probe_squash(root, base, branch_ref)
        out.append(b)
    return out


def gather_prs(root: Path) -> list[dict]:
    if not shutil.which("gh"):
        raise RuntimeError("gh: command not found")
    try:
        p = subprocess.run(["gh", "pr", "list", "--json",
                            "number,headRefName,state", "--limit", "100"],
                           capture_output=True, text=True, timeout=15,
                           cwd=root)
    except subprocess.SubprocessError as e:
        raise RuntimeError(f"gh pr list failed: {e}") from e
    if p.returncode != 0:
        raise RuntimeError(
            f"gh pr list rc={p.returncode}: {p.stderr.strip()[:200]}")
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError as e:
        raise ValueError(f"gh pr list returned malformed JSON: {e}") from e
    if not isinstance(data, list):
        raise RuntimeError(f"gh pr list returned a non-list reply: {data!r}")
    return data


def gather_integrity(root: Path) -> dict:
    p = subprocess.run(
        ["git", "-C", str(root), "fsck", "--no-dangling", "--no-progress"],
        capture_output=True, text=True, timeout=FSCK_TIMEOUT)
    lines = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
    return {"ok": p.returncode == 0, "errors": lines[:20]}


def gather_remote_branches(root: Path, default: str) -> list[dict]:
    if "origin" not in git_out(root, "remote").splitlines():
        return []
    prefix = "refs/remotes/origin/"
    head = git_out(root, "symbolic-ref", "-q", f"{prefix}HEAD",
                   ok_rc=(0, 1, 128)).strip()
    remote_default = head.removeprefix(prefix) if head.startswith(prefix) else default
    remote_ref = f"{prefix}{default}"
    base = (remote_ref if git_rc(root, "show-ref", "--verify", "-q",
                                 remote_ref) == 0
            else f"refs/heads/{default}")
    out: list[dict] = []
    refs = git_out(
        root, "for-each-ref", "refs/remotes/origin",
        "--format=%(refname:lstrip=3)%00%(objectname:short)%00"
        "%(committerdate:unix)%00%(objectname)")
    for line in filter(None, refs.split("\n")):
        branch, sha, cdate, full = line.split("\0")
        if branch in ("", "HEAD", default, remote_default):
            continue
        out.append({"name": f"origin/{branch}", "branch": branch,
                    "sha": sha,
                    "age_days": int((time.time() - int(cdate)) // 86400),
                    "merged": git_rc(root, "merge-base", "--is-ancestor",
                                     full, base) == 0})
        if len(out) == 200:
            break
    return out


def gather_tags(root: Path) -> dict:
    if "origin" not in git_out(root, "remote").split():
        return {"remote": None, "local_only": [], "differs": []}
    refs = git_out(root, "for-each-ref", "refs/tags",
                   "--format=%(refname:lstrip=2)%00%(objectname)")
    local = dict(line.split("\0") for line in refs.split("\n") if line)
    remote: dict = {}
    for line in filter(None, git_out(root, "ls-remote", "--tags", "origin").split("\n")):
        sha, _, ref = line.partition("\t")
        if not ref.endswith("^{}"):
            remote[ref.removeprefix("refs/tags/")] = sha
    return {"remote": "origin",
            "local_only": sorted(t for t in local if t not in remote),
            "differs": sorted(t for t in local
                              if t in remote and local[t] != remote[t])}


def gather_history_secrets(root: Path) -> dict:
    if not shutil.which("gitleaks"):
        return {"tool": None, "count": None, "findings": []}
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        p = subprocess.run(
            ["gitleaks", "git", "--no-banner", "--redact", "--exit-code", "0",
             "--report-format", "json", "--report-path", tmp, str(root)],
            capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            raise RuntimeError(
                f"gitleaks rc={p.returncode}: {p.stderr[:200]}")
        report = json.loads(Path(tmp).read_text())
    finally:
        os.unlink(tmp)
    if not isinstance(report, list):
        raise ValueError("gitleaks report: not a list")
    try:
        findings = [{"rule": e["RuleID"], "file": e["File"],
                     "commit": e["Commit"][:12], "line": e["StartLine"]}
                    for e in report[:50]]
    except (KeyError, TypeError) as e:
        raise ValueError(f"gitleaks report: bad entry ({e!r})") from e
    return {"tool": "gitleaks", "count": len(report), "findings": findings}


def gather_worktrees(root: Path, default: str, fast: bool) -> list[dict]:
    blocks = git_out(root, "worktree", "list", "--porcelain").split("\n\n")
    out = []
    for block in filter(None, blocks):
        wt: dict = {"prunable": False, "locked": False}
        # Not splitlines(): a branch name may hold U+2028 or U+0085.
        for line in block.split("\n"):
            key, _, val = line.partition(" ")
            if key == "worktree":
                wt["path"] = val
            elif key == "branch":
                wt["branch"] = val.removeprefix("refs/heads/")
            elif key == "prunable":
                wt["prunable"] = True
            elif key == "locked":
                wt["locked"] = True
        # As paths, not text: git prints forward slashes on Windows.
        if Path(wt.get("path", "")) == root:
            continue
        wtp = Path(wt.get("path", ""))
        if not fast and wtp.is_dir():
            wt["dirty"] = bool(git_out(wtp, "status", "--porcelain").strip())
        if "branch" in wt:
            wt["merged"] = git_rc(root, "merge-base", "--is-ancestor",
                                  f"refs/heads/{wt['branch']}",
                                  f"refs/heads/{default}") == 0
        out.append(wt)
    return out


def gather_stashes(root: Path) -> list[dict]:
    out = []
    for line in git_out(root, "stash", "list",
                        "--format=%gd|%ct|%gs").splitlines():
        ref, ct, msg = line.split("|", 2)
        out.append({"ref": ref,
                    "age_days": int((time.time() - int(ct)) // 86400),
                    "msg": msg[:80]})
    return out


def gather_sizes(root: Path, fast: bool) -> dict:
    stats = {}
    for line in git_out(root, "count-objects", "-vH").splitlines():
        k, _, v = line.partition(": ")
        stats[k] = v.strip()
    big = []
    if not fast:
        for rel in filter(None, git_out(root, "ls-files", "-z").split("\0")):
            try:
                size = (root / rel).stat().st_size
            except OSError:
                continue
            if size > 5 * 1024 * 1024:
                big.append({"path": rel, "mb": round(size / 1048576, 1)})
        big.sort(key=lambda x: -x["mb"])
    return {"count_objects": stats, "big_tracked": big[:10]}


def probe_gitignore(root: Path) -> list[str]:
    probes = [".DS_Store"]
    if git_out(root, "ls-files", "--", "*.py")[:1]:
        probes += ["__pycache__/x.pyc", "x.pyc", ".pytest_cache/x"]
    if (root / "package.json").exists():
        probes.append("node_modules/x")
    if (root / "Cargo.toml").exists():
        probes.append("target/debug/x")
    if (root / "docs/dev/tmp").is_dir():
        probes.append("docs/dev/tmp/x")
    return [p for p in probes if git_rc(root, "check-ignore", "-q", p) != 0]


def build_sections(root: Path, default: str, fast: bool) -> dict:
    sections = {
        "dirty": lambda: [l for l in git_out(
            root, "status", "--porcelain").splitlines()
            if not l.startswith("??")][:50],
        "untracked": lambda: gather_untracked(root, fast),
        "tracked_junk": lambda: list(filter(None, git_out(
            root, "ls-files", "-z", "--", ".DS_Store", "**/.DS_Store",
            "Thumbs.db", "**/Thumbs.db", "*.pyc").split("\0")))[:50],
        "branches": lambda: gather_branches(root, default, fast),
        "open_prs": lambda: gather_prs(root),
        "worktrees": lambda: gather_worktrees(root, default, fast),
        "stashes": lambda: gather_stashes(root),
        "sizes": lambda: gather_sizes(root, fast),
        "gitignore_missing": lambda: probe_gitignore(root),
        "submodules": lambda: git_out(root, "submodule",
                                      "status").splitlines(),
        "maintenance_registered": lambda: str(root) in git_out(
            root, "config", "--global", "--get-all", "maintenance.repo",
            ok_rc=(0, 1)),
        "remote_branches": lambda: gather_remote_branches(root, default),
        "tags": lambda: gather_tags(root),
    }
    if not fast:
        sections["integrity"] = lambda: gather_integrity(root)
        sections["history_secrets"] = lambda: gather_history_secrets(root)
    return sections


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--fast", action="store_true",
                    help="skip squash probes, greps, size, dirty, fsck and "
                         "history-secret scans")
    args = ap.parse_args()

    facts = gather_repo_ctx(Path(args.repo).resolve())
    if facts["refusals"]:
        print(json.dumps(facts, indent=2))
        return 1
    root = Path(facts["root"])
    facts["generated_unix"] = int(time.time())
    warnings: list[str] = []
    default = detect_default_branch(root)
    facts["default_branch"] = default

    for key, fn in build_sections(root, default, args.fast).items():
        try:
            facts[key] = fn()
        except (RuntimeError, subprocess.SubprocessError, ValueError) as e:
            warnings.append(f"{key}: {e}")
            facts[key] = None
    facts["warnings"] = warnings
    print(json.dumps(facts, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
