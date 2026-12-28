# Design: home-path test checks what is in the working tree (00232)

## Architecture fit

One repository-level test, `scripts/test_public_doc_paths.py`, collected by `uv run pytest`. No skill, host link or runtime code changes.

## Module placement

- Edit `scripts/test_public_doc_paths.py`: change `_tracked_documents()`, add one test.
- No new files. No `CHANGELOG.md` line: the change is test-only, with no user-visible effect.

## Interfaces & contracts

`def _tracked_documents() -> list[str]` keeps its name and signature. It reads the module global `ROOT` at call time.

Body contract:

- git arguments: `["git", "-C", str(ROOT), "ls-files", "-z", "-co", "--exclude-standard", "--", SCOPE]`, with `capture_output=True, check=True`.
- return: every non-empty NUL-separated path `p` of the output (decoded as UTF-8) for which `(ROOT / p).is_file()` is true, in git's order.

New test, in the same file, with this exact name:

`def test_listing_keeps_only_documents_present_in_the_working_tree(tmp_path, monkeypatch):`

- Delete `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` with `monkeypatch.delenv(name, raising=False)`, and set `GIT_CONFIG_GLOBAL` to `os.devnull`, before the first git call. Without the first step, a run from a git hook would act on the real repository.
- `git init -q` in `tmp_path`.
- Under `tmp_path / SCOPE`: write `deleted.md`, `git add` it, then unlink it; write `untracked.md`; write `ignored.md`.
- Write `tmp_path / ".gitignore"` with the line `ignored.md`.
- `monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)`.
- `assert _tracked_documents() == [f"{SCOPE}/untracked.md"]`.

No commit is needed: `ls-files -c` lists index entries, so no git identity is required.

## Data flow

git index plus untracked non-ignored files under `SCOPE` -> `is_file()` filter -> `test_tracked_project_management_documents_carry_no_personal_home_prefix` reads each path -> `find_home_prefixes`.

## Reuse inventory

- `tests/test_retire_bundled_braid.py:188-206`: the same `ls-files -z -co --exclude-standard` plus `is_file()` pattern. Copy the idiom. Do not import across test modules.
- `skills/glean/scripts/test_glean.py:34`: `monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)` for git isolation.
- Temporary git repository fixture in the root `conftest.py`: nothing found (read the whole file; it has none).

## Alternatives considered

1. Skip missing files only (`is_file()` on the current listing). Smallest diff. Rejected: a moved, unstaged document stays unchecked, which the PRD forbids.
2. Add `-co --exclude-standard` and filter with `is_file()`. Chosen. Two flags more than option 1, and they buy the check at the new path.
3. Walk the directory with `Path.rglob` and ask `git check-ignore`. Rejected: more code, and it repeats what `ls-files` does.

## Risks & edge cases

- The test now reads untracked drafts under `SCOPE`, so a draft with a home path fails the gate before it is staged. This is intended: the file is a candidate for a commit.
- A document that is deleted from the tree but still staged in the index is not checked. Its index content can still be committed. The PRD accepts this: it asks that a missing file does not fail the test.
- During a merge conflict git lists a path once per stage. The only effect is a repeated offender line.
- The function name says "tracked" and it now also returns untracked files. The PRD names the function, so the name stays.
- Likely next changes: a wider `SCOPE` (works unchanged) and reading index content instead of the tree (would replace the `is_file()` filter).

## Test strategy outline

- The new test fails on the old function (it returns `deleted.md` and not `untracked.md`).
- `uv run pytest scripts/test_public_doc_paths.py` passes.
- The existing `assert documents` guard still catches an empty listing.

## Review log

- non-blocker (1): the design does not name the new imports `os` and `sys`.
- non-blocker (1): the module docstring and the test name still say "tracked".
- non-blocker (1): in the shared checkout, an untracked draft of another session can turn the gate red.
dispatch 1 (claude): cardinal-sin 0, blocker 0, non-blocker 3, question 0
- non-blocker (2): the new test keeps no tracked document that stays present, so a listing without `-c` would pass it. The PRD fixes the three-document fixture; the live test's `assert documents` fails on a clean tree without `-c`.
- non-blocker (2): a document moved between `is_file()` and `read_bytes()` can still raise `FileNotFoundError`.
- question (2): an empty listing still fails through `assert documents`. That guard is intended: it catches a wrong `SCOPE`.
- the first Codex attempt could not read files (sandbox start failure); this result is from a retry with both files inlined.
dispatch 2 (codex): cardinal-sin 0, blocker 0, non-blocker 2, question 1
