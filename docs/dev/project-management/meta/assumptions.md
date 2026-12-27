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
