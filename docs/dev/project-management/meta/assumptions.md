# Assumptions: PRD 00221 (template git symlink plants a hook)

## 1: Refuse an archive symlink that lands in a git directory (part A)

- Tess: for a chain, the message may name either link, because both end in `.git`.
- Tess: the message names the member as the archive spells it (`pkg/alias`, slash form); quoting is not pinned.
- Tess: "in the sealed commit" means exactly the listed non-directory paths and no others, read with `git ls-tree -r HEAD`.
- Tess (strengthen): repeated or mixed trailing characters are tested as bare link targets (`.git..`); the form with a path below it is covered by `.git./hooks` and `.git /hooks`.
- Tess (strengthen): `legit~1`, `repo.git` and a link to nothing are legal and must seal.
- Orchestrator: Devon broke the first test commit with eight wrong checks; Tess strengthened once. The first Devon dispatch hung and was stopped with nothing on disk.
- Orchestrator: Ivan and Pat (LOW) note that no test needs the folded walk of `_refuse_links_into_git`. It is redundant there: a folded walk ends in `.git` only through a link whose own raw walk is refused already, so no test can tell the versions apart by the refusal. The PRD asks for both walks, so both stay.
- Orchestrator: the split-hygiene finding on `bare_ci` is a false positive; without that import pytest reports `fixture 'bare_ci' not found`.

## 2: Refuse any harness path that lands in a git directory (part B)

- Tess: `hash_paths` raises exactly the message of `contained` for the same path.
- Tess: `overlay_oracle` may wrap the message, so its test checks only that it contains "lands in a git directory".
- Tess: `_place` names the path as given at the start of its message, as `contained` does.
- Tess (strengthen): the spelling, last-component, chain and nested cases run through `_place` with a ready link map, so every host runs them; links on disk stay covered by the `contained` test.
- Tess (strengthen): `README.md`, `ci.yml` and `calc.py` are not created on disk, because a path that the tree does not hold yet stays legal.
- Orchestrator: Devon broke the first test commit with eight wrong checks; Tess strengthened once.
- Orchestrator: Pat (LOW) asks for one helper for the assertion block that two tests share. Not done: it is style in a test file, seven lines, two uses.
- Orchestrator: the split-hygiene finding on `bare_ci` is the same false positive as in task 1.

## 3: [D1] Refuse merged link names and oracle paths that are directories (review cycle 1 rework)

- Tess: a refused archive with two members under one merged name keeps the message "differs from another member only in case"; the tests do not pin which member it names.
- Tess: the member that climbs out through a merged spelling is a link, not a file. As a file it makes a directory that collides with the link on APFS, and that accident refuses the archive before the fix too.
- Tess: with several oracle paths, the tests do not pin whether a path listed before the refused directory is written.
- Orchestrator: the fold key is NFC(NFD(name).casefold()), not the NFC(casefold(name)) that the finding suggests. The first normalization keeps the order of combining marks right. Over 40,890 name pairs on an APFS disk it missed no merge and merged no name too many.
- Orchestrator: an archive that holds both `straße` and `strasse` is now refused on every host, also on one that keeps them apart.
- Orchestrator: Pat (LOW) asks the merged-spelling overlay test to reuse `_refusal_of` and `_assert_no_hook`. Not done: it is style in a test file.
- Orchestrator: the split-hygiene finding on `bare_ci` is the same false positive as in task 1, now in two test files.

# Assumptions: PRD 00234 (importers, conversion errors)

## 1: Report conversion errors of the three Markdown importers in one ERROR line

- Tess: `{input}` in the message is the string that was passed on the command line or to `main()`.
- Tess: the corrupt-input tests of all three importers also check that no output file exists afterwards.
- Tess: the stdin test replaces `sys.stdin` with an object whose `read()` raises, so it expects the importer to read stdin through `sys.stdin.read()`.
- Tess: not tested: a line break in the input name. The code joins the whole message, so it becomes one space too.
- Ivan: none.
- Orchestrator: no design reviewer saw the last two design fixes (the output path in a full-disk error, and the join of line breaks). The tests cover both.

## 2: Tail sweep: keep an existing output file when the text cannot be encoded as UTF-8

- Orchestrator: the review names `confluence_to_md.py` only. The Word and PDF importers had the same defect (measured with a patched file name), so the fix goes into all three.
- Orchestrator: macOS refuses to create a file with an invalid byte in its name, so the Word and PDF tests patch `pathlib.Path.name`. No real file with such a name was tested.
- Tess: a fix that never overwrites an existing output passes the new tests. An existing stdin test covers an overwrite for the Confluence importer; no test covers it for Word and PDF.
- Tess: no case for empty input and no separate accept case, because the task asked for two small tests.
- Ivan: none.
