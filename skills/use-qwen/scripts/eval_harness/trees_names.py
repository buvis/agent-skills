"""The name rules of the tree archive: pure text tests on member names and link
targets, judged for every host the archive may land on, never against a disk.
"""
import unicodedata


def _fold(name: str) -> str:
    """`name` as a name-merging host would key it, for comparison only.

    A tar validated on one host is extracted on another, so the archive rules
    have to judge for the host that merges names. Two mergings matter: case, so
    that `A` and `a` are one place on macOS and Windows, and normalization form,
    so that the composed and decomposed spellings of `é` are one place on APFS.

    The rule judges for the host that merges the most, APFS: measured there, it
    does full Unicode case folding on canonically equivalent names, so `straße`
    and `strasse` are one file. NTFS keeps them apart; the cost is that an
    archive holding both names is refused. The key is Unicode's canonical
    caseless match. NFD comes first because `casefold` turns U+0345 into a
    letter, which would fix the order of the marks around it too early.

    Comparison only: no separator handling and no `.`/`..` walking. Never write
    or store the result.
    """
    decomposed = unicodedata.normalize("NFD", name)
    return unicodedata.normalize("NFC", decomposed.casefold())


def _archive_name_escapes(text: str) -> bool:
    """True iff `text` (a member name or a symlink target, archive-domain
    text - never a host path) names or reaches outside a tree root under
    either the POSIX or the Windows path-reading rules.

    Refuses, independent of the host OS:
      - POSIX-absolute: starts with "/".
      - Drive-absolute: matches `^[A-Za-z]:[/\\]`  (e.g. "C:\\x", "C:/x").
      - Drive-relative: matches `^[A-Za-z]:[^/\\]` (e.g. "C:x") - no
        leading separator after the drive letter.
      - Rooted backslash: starts with "\\" but is not a UNC/extended prefix
        below.
      - UNC: starts with "\\\\" followed by a non-"?"/"." component
        (`\\\\host\\share`).
      - Extended-length prefixes: starts with "\\\\?\\" or "\\\\.\\".
      - NTFS stream-like: a path component containing ":" after position 0
        that is not the drive-letter colon already matched above (catches
        `name:stream`) - checked on EVERY path component, not only the last.
      - Any backslash at all, anywhere in the text: `"\\" in text`. `_land`
        splits only on `/`, so a name like `sub\\..\\..\\outside\\file` is
        one opaque component to it - no `/` means no `..`-climb is ever
        seen - yet on an actual Windows filesystem `\\` IS a separator, so
        the OS-level write this member eventually causes would climb for
        real. Refusing any embedded backslash outright closes this.
    Does not itself walk `..` segments - that stays `_land`'s job.
    """
    # Any backslash covers the rooted, UNC and extended-length forms; a colon
    # past the first character of a component covers both drive forms (`C:`
    # and `C:x` are components holding one) as well as an NTFS stream.
    if text.startswith("/") or "\\" in text:
        return True
    return any(":" in component[1:] for component in text.split("/"))


def _names_a_git_directory(text: str) -> bool:
    """True iff a component of archive member name `text` is `.git` as some
    host reads it: in any case, with trailing dots or spaces, or as the NTFS
    short name `git~1`.

    Git refuses to track such a path, so `git archive` never emits one. One
    crafted into the archive would be extracted before `git init` and survive
    it: a `.git/config` or hook in the sealed template runs in every clone.
    """
    return any(_fold(part).rstrip(". ") in (".git", "git~1") for part in text.split("/"))
