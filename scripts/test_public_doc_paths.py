"""Project-management documents in the tree, tracked or not yet added, name no personal home.

This repository is public. A path such as `/Users/<someone>/...`,
`/home/<someone>/...` or `C:\\Users\\<someone>\\...` names a person and a
machine, so documents write `~/...` or a repository-relative path instead.
Generic placeholders (`/Users/you/...`, `/Users/.../`, `<name>` forms) and the
CI runner account stay allowed.

The same prefix also hides in directory names that encode a path by turning
each separator into `-`, such as `~/.claude/projects/-Users-<someone>-git-...`.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCOPE = "docs/dev/project-management"

HOME_PREFIX = re.compile(
    r"(?<![\w.~-])(?:/Users/|/home/|[A-Za-z]:\\{1,2}Users\\{1,2})"
    r"(?P<name>[^/\\\s\"'`)\]]+)"
)
# A home path with every separator written as `-`. The name ends at the next
# `-`, so a name that itself holds one is still caught by its first part.
ENCODED_HOME_PREFIX = re.compile(r"(?<![\w.~])-(?:Users|home)-(?P<name>\w+)")
GENERIC_NAMES = frozenset({"you", "...", "runneradmin", "RUNNER~1"})


def _is_personal(name: str) -> bool:
    return name not in GENERIC_NAMES and not name.startswith(("<", "."))


def _is_personal_encoded(match: re.Match[str], line: str) -> bool:
    # The generic token ends after `you` or continues with the `-git-` segment.
    if match.group("name") != "you":
        return _is_personal(match.group("name"))
    rest = line[match.end() :]
    generic = rest.startswith("-git-") or not re.match(r"[\w-]", rest)
    return not generic


def find_home_prefixes(text: str) -> list[int]:
    """Line numbers in `text` that carry a personal home prefix."""
    hits = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if any(_is_personal(match.group("name")) for match in HOME_PREFIX.finditer(line)) or any(
            _is_personal_encoded(match, line) for match in ENCODED_HOME_PREFIX.finditer(line)
        ):
            hits.append(line_no)
    return hits


def _tracked_documents() -> list[str]:
    listing = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "-co", "--exclude-standard", "--", SCOPE],
        capture_output=True,
        check=True,
    )
    return [p for p in listing.stdout.decode("utf-8").split("\0") if p and (ROOT / p).is_file()]


def test_tracked_project_management_documents_carry_no_personal_home_prefix():
    documents = _tracked_documents()
    assert documents, f"git ls-files found nothing under {SCOPE}"
    offenders = []
    for relative in documents:
        text = (ROOT / relative).read_bytes().decode("utf-8", errors="replace")
        offenders.extend(f"{relative}:{line_no}" for line_no in find_home_prefixes(text))
    # Only the relative path and line are reported, never the matching text.
    assert offenders == []


def test_listing_keeps_only_documents_present_in_the_working_tree(tmp_path, monkeypatch):
    # A run from a git hook would otherwise act on the real repository.
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True)
    scope = tmp_path / SCOPE
    scope.mkdir(parents=True)
    (scope / "deleted.md").write_text("x\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", f"{SCOPE}/deleted.md"], check=True)
    (scope / "deleted.md").unlink()
    (scope / "untracked.md").write_text("x\n")
    (scope / "ignored.md").write_text("x\n")
    (tmp_path / ".gitignore").write_text("ignored.md\n")
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)

    assert _tracked_documents() == [f"{SCOPE}/untracked.md"]


@pytest.mark.parametrize(
    "text",
    [
        "see /Users/janedoe/notes.md",
        "cwd='/home/jdoe/project'",
        "file:///Users/jdoe/x",
        "C:\\Users\\jdoe\\AppData",
        '{"path": "C:\\\\Users\\\\jdoe\\\\x"}',
        "~/.claude/projects/-Users-jdoe-git-src-example/session.jsonl",
        "/private/tmp/claude-501/-Users-jdoe/scratchpad/x.txt",
        "`-home-jdoe-project`",
        "projects/C--Users-jdoe-project",
        "autocodex_alice_openai_receipt: /Users/jdoe/receipt.json",
    ],
)
def test_find_home_prefixes_flags_a_personal_prefix_from_any_platform(text):
    assert find_home_prefixes(text) == [1]


@pytest.mark.parametrize(
    "text",
    [
        "write examples as /Users/you/project",
        "a path such as /Users/.../x",
        "the 8.3 form C:\\Users\\RUNNER~1\\AppData",
        "`<S>/home/.config/gita/repos.csv`",
        "repo github.com/buvis/home/.config/x",
        "~/git/src/github.com/example/repo",
        "~/.claude/projects/-Users-you-git-src-example/session.jsonl",
        "`~/.claude/projects/-Users-<name>-git-...`",
        "a stay-at-home-office day, and the take-home-jdoe exam",
    ],
)
def test_find_home_prefixes_allows_generic_placeholders(text):
    assert find_home_prefixes(text) == []


def test_encoded_you_followed_by_a_personal_name_is_flagged():
    # Built from parts so this file never holds the joined token.
    text = "~/.claude/projects/" + "-Users-you" + "-alice-git-src" + "/session.jsonl"
    assert find_home_prefixes(text) == [1]


@pytest.mark.parametrize("suffix", ["--claude/x", "-..."])
def test_encoded_you_only_allows_the_documented_continuation(suffix):
    assert find_home_prefixes("-Users-you" + suffix) == [1]


@pytest.mark.parametrize(
    "text",
    [
        "~/.claude/projects/-Users-you-git-src-example/session.jsonl",
        "the encoded home is -Users-you",
    ],
)
def test_encoded_you_stays_generic_before_git_or_end(text):
    assert find_home_prefixes(text) == []
