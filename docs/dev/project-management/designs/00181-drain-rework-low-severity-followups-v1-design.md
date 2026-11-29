# Design: 00181 close the deferred low-severity drain rework findings

## Architecture fit

Five independent leaf modules, each owned by one skill's `scripts/` (capsule
§ Component Boundaries: each skill owns its scripts and tests). No new module,
no cross-skill import is added. The only cross-file move is R21:
`eval_harness/evidence.py` already imports from `eval_harness/trees.py`, so it
imports one more name from it.

## Module placement

All edits to existing files; no new files.

- `skills/use-qwen/scripts/eval_harness/trees.py` - R3, R17, R18, R19, R20.
- `skills/use-qwen/scripts/eval_harness/evidence.py` - R21 (delete local helper).
- `skills/use-qwen/scripts/test_eval_tree_archive_staging.py` - tests R3, R18, R20.
- `skills/use-qwen/scripts/test_eval_tree_archive_safety_modes.py` - tests R17, R19.
- `skills/distil-memory/scripts/docket.py` + `test_docket_unpublished.py` - R7, R10, R11.
- `skills/glean/scripts/glean.py` + `test_glean_ledger.py` - R12, R14, R15.
- `scripts/test_public_doc_paths.py` - R13 (regex logic and its own tests);
  plus `docs/dev/project-management/prds/wip/00181-drain-rework-low-severity-followups-v1.md`
  R13 line (split example, restated rule).
- `skills/sweep-fix/scripts/sweep.py` + `test_sweep_scan.py` - R16, R22.
- `CHANGELOG.md`, `docs/dev/project-management/reviews/drain-rework-completion-review-20261125.md` - Phase 1 bookkeeping.

## Interfaces & contracts

### trees.py

- **R3** `_discard_build(staging: Path, created_ancestor: Path | None) -> None`.
  In the ancestor loop, `parent.rmdir()` raising `FileNotFoundError` is treated
  as "already gone": do not return or raise, fall through to the
  `parent == created_ancestor` check and keep walking up. `ENOTEMPTY`/`EEXIST`
  still stop the walk; any other `OSError` still raises. Signature unchanged.
- **R17** `_safe_mode(mode: int) -> int` returns
  `mode & ~(S_ISUID|S_ISGID|S_ISVTX|S_IWGRP|S_IWOTH)`, and additionally
  `if not mode & stat.S_IXUSR: mode &= ~(stat.S_IXGRP | stat.S_IXOTH)` (the
  `tarfile.data_filter` rule). Member mode `0o655` lands as disk mode `0o644` on both the
  `filter="data"` path and `_extract_without_filter`.
- **R18** `_set_index_modes(staging, members)`: compute
  `tracked` (existing `ls-files -z`) and
  `ignored = set of names from git ls-files -z --others --ignored --exclude-standard`.
  Both listings decode with `utf-8`/`surrogateescape`. Every lookup and every
  `update-index` path uses `key = posixpath.normpath(member.name)` (the
  validator accepts `./pkg/a` and `pkg//a`; git tracks `pkg/a`). A member
  "needs a mode change" when `member.isfile()`, `member.mode & S_IXUSR`, and
  `git config --bool core.filemode` in staging reads `false` (with
  filemode true, `git add -A` already records the exec bit R17 put on disk;
  with false, git indexes every added file 100644). An ignored member is not
  in the index, so it has no mode to set and never needs a change. For a
  member that needs a change with `key not in tracked` and `key not in
  ignored`, raise `TreeError("%s: no exact match among git's tracked names" %
  member.name)`. The ignored listing runs only when such an untracked key
  exists. Test: under `core.filemode=false`, monkeypatch only the
  `ls-files -z` call without `--others` to omit the exec member; every other
  `_git_bytes` call passes through. Second case: exec member `./bin/run`
  seals as 100755, also under `core.filemode=false` set through the
  `GIT_CONFIG_COUNT` env vars (as test_eval_tree_archive_safety_modes.py:493-495). `_seal_template` already lets
  `TreeError` propagate (it catches only `OSError`/`SubprocessError`), and
  `build_template` discards staging on any exception.
- **R19** new private `_links(root: Path) -> dict[str, str]` =
  `{name: _read_link(path) for name, path in _walk(root) if path.is_symlink()}`
  and private `_place(root: Path, relpath: str, links: dict[str, str]) -> Path`
  holding today's body of `contained` after the walk (abs check, `_land`,
  folded `_land`, `root / landing`). Public signatures unchanged:
  `contained(root, relpath)` = `_place(Path(root), relpath, _links(Path(root)))`;
  `hash_paths(root, paths)` computes `links = _links(root)` once and calls
  `_place` per path; `overlay_oracle(evidence_dir, clone, oracle)` computes
  `links = _links(clone)` once before its loop. Each makes at most one `_walk`
  call per call. (Overlay writes regular files only through `shutil.copy2`,
  never links, so a links map taken before the loop stays valid.)
- **R20** `_extract_bundle(bundle, staging)`: wrap the whole
  `with tarfile.open(...)` block (open, `getmembers`, `extractall`,
  `_extract_without_filter`) in `except tarfile.TarError as cause: raise
  TreeError("archive unreadable: %s" % cause) from cause`. The existing
  `(tarfile.FilterError, OSError)` handler stays inside and keeps its message.
  `TreeError` raised inside the block is not a `TarError` and passes through.
  Staging removal is `build_template`'s existing cleanup.
- `_remove_tree(path: Path) -> None` unchanged; now also used by evidence.py.

### evidence.py

- **R21** delete `evidence._remove_tree`; extend the existing import line to
  `from eval_harness.trees import _git_bytes, _remove_tree, build_manifest, build_template, contained, hash_paths`.
  `_write_seal` keeps calling `_remove_tree(...)`. Remove the imports this
  orphans: `os`, `shutil`, `stat`, `sys`. Keep `Callable` (used by `_load`).

### docket.py

- `unpublished(store, path=None, data=None) -> list[str]`: when `data` is
  `None` it calls `load(path=path)` as today; otherwise uses `data`.
- `_has_kept_entries_for_store(store, data) -> bool | None` now takes the
  loaded queue dict, not a path. Returns `None` when the queue has no kept
  entries at all, `True` when a kept entry resolves to `store`, `False`
  otherwise.
- `main` `unpublished` branch, inside the existing
  `try/except (write.WriteError, OSError)` handler (**R10**, **R11**):
  `data = load(path=args.queue)`; `ids = unpublished(args.store, data=data)`;
  then `store = Path(args.store)`; if `not store.exists()` print
  `warning: store {args.store} does not exist`; elif `not store.is_dir()` print
  `warning: store {args.store} is not a directory`; elif `not ids and
  _has_kept_entries_for_store(args.store, data) is False` print the existing
  `warning: no kept queue entries belong to store {args.store}` (**R7**). The
  queue is loaded exactly once per `unpublished` command.

### glean.py

- **R12** in `validate_entries`, for a VOLATILE entry, AFTER the existing
  sha256/count_mtime presence check (so `{"sha256": ""}` alone keeps the
  pinned `needs sha256 or count_mtime` message in `test_glean.py:677-691`):
  if `"sha256" in e and e["sha256"] is not
  None and not (isinstance(e["sha256"], str) and e["sha256"])`, exit with
  `glean: volatile entry {path} in {ledger path} has a non-string or empty sha256: {value!r}`.

### test_public_doc_paths.py

- **R13** `ENCODED_HOME_PREFIX` keeps its pattern
  `(?<![\w.~])-(?:Users|home)-(?P<name>\w+)`. `find_home_prefixes` treats an
  encoded match whose name is `you` as generic only when
  `rest = line[match.end():]` starts with `-git-`, `--` (an encoded
  dot-directory such as `/Users/you/.claude`) or `-...`, or is empty, or its
  first character is not in `[\w-]`; otherwise that match counts as personal.
  `HOME_PREFIX` handling unchanged.
- **R13 tracked-doc rewrite.** The PRD's own R13 line (wip PRD line 30) holds
  the personal-looking example token, which the new rule flags. The R13 task
  rewrites that example as two backtick spans, `` `-Users-you` `` followed by
  `` `-alice-git-src` ``, which the rule reads as generic, and re-runs the
  tracked-docs test over every tracked file. Verified by replay (dispatch 1):
  with the `--` and `-...` cases the only other hits were this PRD line and
  this design doc, which now uses the split form too. The test file gains
  generic cases `-Users-you--claude/x` and `-Users-you-...`. The same task
  restates PRD R13's rule to list all generic cases (`-git-`, `--`, `-...`,
  end of token, next character outside `[\w-]`). Any later doc (review
  file, reports) that cites the example uses the split two-span form.

### sweep.py

- **R22** `_kill_tree(proc)`: on POSIX call `os.killpg(proc.pid, SIGKILL)`
  only when `proc.poll() is None`. Windows branch and the `proc.kill()`
  fallback unchanged (`Popen.kill` on a reaped child is a no-op).
- **R16** `test_kill_all_kills_every_process_at_once_so_stalled_kills_do_not_add_up`:
  `threading.Barrier(len(procs), timeout=1)`.

## Data flow

Unchanged except: docket `main` loads the queue once and hands the dict to
both `unpublished` and `_has_kept_entries_for_store`; `hash_paths` and
`overlay_oracle` build one links map and reuse it per path.

## Reuse inventory

- `trees._remove_tree` (`eval_harness/trees.py:552`): R21 calls it from
  evidence.py instead of the duplicate.
- `trees._walk`, `_read_link`, `_land`: reused by `_links`/`_place`.
- `trees._git_bytes`: reused for the R18 ignored listing.
- `docket.load`: the one loader, now called once.
- `tarfile.TarError` (stdlib): base of `ReadError`, `FilterError`, truncated
  reads; one handler covers R20.
- nothing found for a shared "encoded home" helper outside
  `test_public_doc_paths.py`; greps tried: `ENCODED_HOME`, `-Users-`, `encoded`.

## Alternatives considered

1. **Smallest diff per finding (chosen).** Each fix stays local to its
   function; `contained` split into `_links`/`_place` is the only new helper,
   and it is what R19 requires.
2. Cache `_walk` results with `functools.lru_cache` keyed on root. Rejected:
   trees mutate between calls (overlay, commits), so a cache returns stale
   links.
3. R13 via a single regex alternation. Rejected: `\w+` backtracks to `you`
   for `-Users-you` + `-alice`, so an alternation still yields a generic name;
   a suffix check after the match is clearer and correct.

## Risks & edge cases

- R18: the ignored listing may differ under `core.ignorecase`; an exec member
  hidden by `.gitignore` stays skipped as today. Unicode-normalized names
  (APFS) are exactly the case R18 makes loud; that is intended.
- R20: `tarfile.open` on empty bytes raises `ReadError`; covered by the same
  handler.
- R10: a store that is a dangling symlink reports "does not exist"
  (`Path.exists` follows links); acceptable.
- Likely next changes: Windows taskkill parity for R22; folding the docket
  warnings into one store probe; a tracked-name normalization pass for R18.
  Nothing here boxes them in.

## Test strategy outline

Each new test is written first and run against the unchanged code; the
failing run is recorded in the task commit message (bug fix fail-first).
R14/R15/R16 add checks for existing behavior and record an honest baseline
pass instead. R21 is a refactor guarded by existing evidence tests.

- R3: patch `Path.mkdir` so the deepest level fails after ancestors exist;
  delete one created ancestor out from under it so `rmdir` sees
  `FileNotFoundError`; assert no created directory remains.
- R17: parametrize over both extraction paths (existing data-filter toggle);
  member `0o655` -> disk mode `0o644`.
- R18: monkeypatch `_git_bytes` ls-files output to omit an exec member's
  exact name; assert `TreeError` names it.
- R19: patch `trees._walk` with a counter; multi-path `hash_paths`,
  `overlay_oracle` and one `contained` each call it once.
- R20: monkeypatch `_git_bytes` to return a truncated tar; assert `TreeError`
  and no `*.staging-*` sibling remains.
- R7: queue with no kept entries -> no "no kept queue entries" warning.
- R10: regular file at `--store` -> `warning: store <path> is not a directory`.
- R11: patch `docket.load` with a counter; zero-result path loads once.
- R12: `sha256: 123` with valid `decided` -> exit message names ledger file.
- R13: the token `-Users-you` + `-alice-git-src` (joined, built in the test
  from parts) is flagged; `-Users-you-git-src-example` passes.
- R14/R15: assertions added to glean ledger tests.
- R22: a reaped `Popen` (waited) passed to `_kill_tree` with `os.killpg`
  patched; assert not called. `skipif(os.name == "nt")`.
- R3 direct repro: put `dest.parent` at least 2 missing levels deep; patch
  `Path.mkdir` to fail only when `self == dest.parent and not parents` (the
  call made after its ancestors exist); assert the created ancestor is gone
  and that the cleanup raised nothing (old code raises ENOENT, hidden as the
  original's `__context__`; assert `__context__` is not a FileNotFoundError).

## Review log

- [fixed blocker] R13 rule flagged tracked docs (PRD line 30, design doc, `--`/`-...` forms); contract extended and tracked-doc rewrite added.
- [non-blocker] R20: a truncation at a header boundary reads as a short archive with no error; the R20 test cuts inside member data; residual risk low (bundle comes from `git archive`).
- [non-blocker] R22: the poll() gate skips killpg for group members that outlive the leader, and narrows but does not close the race; rg/ast-grep spawn no children.
- [non-blocker, fixed inline] R21 orphaned-import list corrected (`os`, `shutil`, `stat`, `sys`).
- [non-blocker] R18: decode the ignored listing like `tracked` (utf-8, surrogateescape); run it only when an exec member is untracked.
- [question] R18: an ignored member is not in the index, so it has no mode to set; it does not "need a mode change".
- [question] R12: `sha256: null` reads as absent; pin with one test case.
- [non-blocker] R7: tri-state return invites misuse; keep `is False` check or compute inline.
- [non-blocker] R7: stale comment at test_docket_exit_codes.py:797-799 should be updated.
- [non-blocker] Fail-first: the R17 data-filter case and the R19 `contained` case pass on current code; record them as baseline passes.
- [non-blocker] R19 `_links` duplicates the comprehension in `_refuse_escaping_links`; left alone.
- [non-blocker] R7 changes visible stderr; PRD CHANGELOG list omits it.
- [question] R18 test: patch only the ls-files call without `--others`; pass others through.
dispatch 1 (claude): cardinal-sin 0, blocker 1, non-blocker 9, question 3
dispatch 2: codex unavailable, Claude fallback (codex-run.sh exit 3, "refusing nested dispatch (already inside a CLI agent)")
- [fixed blocker] R12 check ordered after the presence check, keeping test_glean.py:677-691 green.
- [non-blocker, fixed inline] R17 contract precedence (`mode & S_IXUSR == 0`) rewritten as `if not mode & stat.S_IXUSR`.
- [non-blocker, fixed inline] R18 keys on `posixpath.normpath(member.name)`; `./bin/run` case added.
- [question, resolved] R18 raises only under `core.filemode=false`, where a mode change is needed; recorded in the contract.
- [non-blocker, fixed inline] R22 test skipped on Windows.
- [non-blocker, fixed inline] PRD R13 text restated in the R13 task.
- [non-blocker, fixed inline] Later docs cite the R13 example in split form.
- [non-blocker, fixed inline] R3 direct intermediate-level repro added.
- [non-blocker] evidence._write_seal calls `contained` per oracle path; out of R19 scope, record as deferred.
dispatch 2 (claude-fallback): cardinal-sin 0, blocker 1, non-blocker 7, question 1
dispatch 3: codex unavailable, Claude fallback (same nested-dispatch guard)
- [non-blocker, fixed inline] R3 repro could pass on old code; now fails only the post-ancestor mkdir call and checks `__context__`.
- [non-blocker, fixed inline] R18 `./bin/run` case runs under `core.filemode=false`.
- [non-blocker, fixed inline] R13 PRD edit added to Module placement.
- [non-blocker] R13 rule flags a bare trailing dash after `-Users-you`, or a `-git` suffix with no closing dash; no tracked hit today; accepted.
- [question] R18 normpath on climbing names: `_ancestor_crossing` refuses link hops; likely moot.
dispatch 3 (claude-fallback): cardinal-sin 0, blocker 0, non-blocker 4, question 1
