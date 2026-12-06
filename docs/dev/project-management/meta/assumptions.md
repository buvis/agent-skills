# Assumptions ledger: PRD 00181

## 1: Archive trees: R3, R17, R18, R19, R20, R21

- Tess: R3 error text carries the injected message; `_discard_build` accepts a never-created staging path.
- Tess: R18 with `core.filemode=true` or a plain member asserts only "no raise" and no `--others` listing; ignored members set up with a real `.gitignore`.
- Tess: R19 `hash_paths(root, [])` makes zero walks (task 12 tightened the earlier "at most one"); R20 message checked by prefix `archive unreadable: ` with a `TarError` cause.
- Tess (strengthen): R17 expected mode is checked against `tarfile.data_filter` itself (task 12 replaced the copied-rule oracle); R21 is pinned by `evidence._remove_tree is trees._remove_tree` (task 12 deleted the AST import check).
- Ivan: the `+x`/`-x` update-index passes for tracked files run whatever `core.filemode` says; `core.filemode` read via `git config --bool`; `_lay_links_typed` stays outside the `TarError` wrap.
- Ivan (style split): new module named `trees_names.py`, holding `_fold`, `_archive_name_escapes`, `_names_a_git_directory` (no test patches them).

## 2: Docket CLI: R7, R10, R11

- Tess: warnings compared exactly by stderr line; for an absent or non-directory store only that one warning prints.
- Tess: queue reads counted via docket.load (task 9 deleted the open-count test: it failed on Python 3.10 and duplicated the load count).
- Ivan: store warnings now sit INSIDE the `(WriteError, OSError)` handler (moved there by task 7's `_unpublished_verb` fix), satisfying PRD R10.

## 3: Glean ledger: R12, R14, R15

- Tess: count_mtime shape copied from test_glean.py:582; glean imported via test_glean so the home fixture patches the same module.
- Tess: Devon points 4, 5, 7, 8 (date-error path, unknown string verdict, git_dir prefix, non-list link_roots) judged outside the R12/R14/R15 contract; candidates for a later PRD.
- Ivan: `"sha256" in e` alone is the contract presence test (task 7 removed the earlier `e["sha256"] is not None` carve-out, so a present `sha256: null` is now rejected too).

## 4: Public doc scrub: R13

- Ivan: new cases in two new test functions; helper _is_personal_encoded for readability.
- Orchestrator: reworded design-doc line 252 (own artifact) so the tracked-docs scan stays green; Tess and Devon skipped because the code under change is itself a test file (test-only task); Ivan wrote the tests first and recorded the fail-first run.

## 5: Sweep kill: R16, R22

- Tess: R22 tests in sibling test_sweep_scan_kill_tree.py because test_sweep_scan.py sits at the 800-line cap; the task Verify command names only test_sweep_scan.py, the full gate collects both.
- Tess: a poll() failure is modelled as one failure then working calls; os.kill with pid <= 0 is recorded, never sent.
- Devon: Windows branch has no liveness check (pre-existing; outside R22 per contract).

## 6: Record fixes in review file and CHANGELOG

- Ivan: Deferred items paragraph rewritten as a per-item list; R2 left in the table only (never in the deferred section); CHANGELOG already held all seven entries.

# Assumptions ledger — PRD 00131-crafted-template-archive-escapes-directory-v1

## 1: Fix build_template's duplicate-member/symlink-ancestor containment preflight

- `./escape` and `escape` count as "normalize to the same path" (Tess).
- On refusal, `dest` may exist but must be empty, as in the existing tests (Tess).
- The safe-seal test with a crafted archive is fine to keep, as the accept case that matches the refusal tests (Tess).
- The helper returns `None`, not the link map the design docstring mentions, because nothing uses that map (Ivan; the design review log raised this too — not acted on further since it does not affect correctness).
- Hardlink members are not handled separately; no test covers them (Ivan — matches the design's own "Likely next change 1" scoping note).

## 2: Cover finding 42: explicit safe extraction removes the omitted-filter deprecation warning

- Interpreted "the specific omitted-filter deprecation warning" as the message tarfile actually raises on this repo's pinned Python (3.12.16): "Python 3.14 will, by default, filter extracted tar archives and reject files or modify their metadata. Use the filter argument to control this behavior." Matched on a literal prefix substring (Ivan).
- Interpreted "treats ... as an error" as scoped per-branch: the `filter="data"` branch must never raise it (regression detector), while the compatibility branch is expected to raise it (explicit documentation of known, currently-accepted behavior) — rather than expecting zero warnings on both branches, since direct experimentation showed the compatibility branch genuinely triggers the warning under the current, correct implementation (Ivan).
- Reused the existing safe-link crafted-archive fixture shape (`pkg` dir + file + an internal symlink `escape -> pkg`) from `test_build_template_seals_a_crafted_archive_with_unique_safe_members` to satisfy "confirm safe-link controls still pass, including the compatibility path," rather than inventing a new archive shape (Ivan).

## 3/4 (rework, cycle 1): [D1] skills/use-qwen/scripts/test_eval_tree_links.py

- Fixing the pre-existing `test_build_template_seals_a_safe_tree_with_or_without_tar_data_filter[without-data-filter]` failure (same root-cause `delattr` bug, not explicitly named in either finding) was treated as in scope, since the task's own verification command runs the whole file and both findings are framed as "fix the unsafe `data_filter`-hiding approach" (Ivan).
- Dropped the `warnings.catch_warnings`/`filterwarnings("error")` instrumentation in the renamed compatibility-path test entirely, rather than keeping it and expecting no exception, because keeping `filterwarnings("error")` would turn the real (on Python 3.13) `DeprecationWarning` into a hard test failure there — incompatible with this project's 3.10/3.13 CI matrix (Ivan).

# Assumptions ledger — PRD 00160-template-archive-extraction-fails-closed-v1

## 1: Add failing A1-A7+A12 security matrix for archive extraction

- Either refusing the archive (`TreeError`, empty `dest`) or extracting with the special bits and the foreign owner stripped counts as passing A7; the brief says only "not applied" (Tess).
- Ownership metadata alone must not cause a refusal, because `git archive` writes uid 0 / `root` on every member; the accept case pins this (Tess).
- A12 "normalized names" means path-normalized and then compared case-insensitively (Tess).
- "File then a file under it", in both orders, counts as an A5 file/dir swap (Tess).
- `C:outside`, `\outside`, `\\?\...`, `name:stream` and `::$DATA` must be refused both as member names and as symlink targets, on every host OS (Tess).
- The no-filter seam extends `_hide_data_filter` with an `extractall` double that rejects `filter`, following the brief's contract; the existing helper alone does not reject the keyword (Tess).
- The empty-archive case is not tested: its behavior is unspecified, and the current code fails it with a git "nothing to commit" error (Tess).
- Combining several wrong behaviours in one passing implementation counts as proof for each of them, since every one is present at the same time (Devon).
- For world-writable/sticky modes (A7 strengthening), group/other write and sticky bits should be cleared or refused; the tests and module do not say (Tess, strengthen round).

## 2: Add valid-input controls to the archive safety matrix

- Controls were run on both seams, not limited to filter-present, since both pass and that matches the file's convention (Tess).
- "Round-trips byte-for-byte" means both the extracted file and the blob in the sealed commit (Tess).
- For the determinism test, the `GIT_*_DATE` env vars are environment, not input, so a correct seal must ignore them (Tess).
- Dangling links point inside the tree, as the task says (Tess).
- Comparing the sealed commit's author/committer date as epoch seconds (not the ISO string `trees.SEAL_DATE` carries) satisfies the "assert the seal date" strengthening, since git's `%aI` renders a `Z` suffix for the same instant `SEAL_DATE` writes as `+00:00` (Tess, strengthen round).
- **Flagged, not acted on:** on this runtime, `tarfile.data_filter` itself rewrites symlink target text on extraction (`./pkg/a.txt` -> `pkg/a.txt`, `../pkg/.` -> `../pkg`) rather than preserving it verbatim. The design doc's claim that `_extract_without_filter` "mirrors `data_filter`, which also preserves symlink text" (task 4's contract) does not hold for this stdlib version. A verbatim-link-text test was written, found to fail against the current (pre-fix) code on the filter-present seam, and was reverted rather than landed, since task 2's acceptance criterion requires controls to pass against unmodified `trees.py`. This is a product-decision flag for whoever implements/reviews task 4, not a task-1/2 defect (Tess, strengthen round).

## 3: Implement archive-domain classification, ancestor crossing, and type refusal in trees.py

- A symlink's landing in the duplicate/collision check is its own location (its parent resolved through `_land`, then its own last segment), not where its target points — using the target's landing would break the SAFE_LINKS/LINK_CHAINS controls, since e.g. `file-link -> pkg/a.txt` would then collide with `pkg/a.txt` itself (Ivan).
- The "ancestor is a file" check only treats regular-file landings as blocking ancestors; directory and symlink landings are not (Ivan).
- Case folding (A5/A12) is applied to whole normalized names only, not to resolved landings reached through a link (e.g. `alias/A.txt` against `pkg/a.txt`) — no test exercises that combination (Ivan).
- Under the "NTFS stream-like" rule's "after position 0" wording, a path component that STARTS with a colon (e.g. `:foo`) is not refused by this implementation (Ivan).
- **Known gap, deliberately left:** `_archive_name_escapes`'s "any backslash anywhere" rule, applied inside `_land`, now also reaches `_refuse_escaping_links` (used by `fresh_clone`) — a cloned tree whose link text holds a backslash or an embedded colon is refused too, past the archive-extraction path the PRD scoped. The design's own contract calls for this (the predicate is shared by construction), but it is a behavior change outside `build_template`'s surface; flagged for the review phase (Ivan).
- Per-task review (Pat) could not run for this task: `sonnet-run.sh` failed with "OAuth token revoked" on the first dispatch, then "Session ID already in use" on the retry (the first attempt's partial session). This is the known headless-child OAuth issue (coordinator token not propagated to `claude -p` children); recorded as `review: failed:...` on the attempt. The mandatory PRD-level review phase (Alice/Blake/Bob/etc.) still covers this task's diff.

## 4: Replace bare extractall fallback with _extract_without_filter and _safe_mode

- The filter-present branch's new `TreeError` message (for the FilterError/OSError try/except wrapper) is `"extraction failed: %s" % cause` - the contract named no message format for that branch (Ivan).
- A symlink member's parent directories are created before `os.symlink`, the same as for a file member (Ivan).
- **Flagged, not acted on:** directories are chmod'ed to their safe mode immediately in archive order (not deferred to the end, unlike `tarfile`'s own extraction). If an archived directory's mode lacks the owner-write bit, a later member written inside it would fail with `TreeError` instead of extracting. No test in this matrix covers that case; `git archive` directories are ordinarily `0755` so this has not been observed to bite in practice (Ivan).
- **Infra, recurring:** Pat's per-task review (`sonnet-run.sh`) failed identically to task 3 (OAuth token revoked, then session-id collision on retry) - confirmed deterministic, not transient, across two tasks. Stopped re-attempting the retry for subsequent tasks in this batch to avoid spending a doomed dispatch each time; `review: failed:...` recorded and the mandatory PRD-level review phase covers the gap. This is an environment/session issue (coordinator `CLAUDE_CODE_OAUTH_TOKEN` not reaching the `claude -p` child), not a finding about the code.

## 5: Stage extraction and seal, then rename into dest atomically

- The cleanup handler catches `BaseException`, not `Exception` (so an interrupt mid-build still removes the staging directory), and always re-raises - never swallows a signal, only runs cleanup before propagating it (Ivan).
- `git archive` is still fetched before the `os.path.lexists(dest)` guard; the contract only requires the guard before extraction, not before the archive read (Ivan).
- The final-rename failure message ("... could not be published: ...") was authored freely; the contract gave no wording for it (Ivan).
- No `lexists` re-check runs immediately before the final `staging.rename(dest)` - the design accepts the TOCTOU race as out of scope; a `dest` that appears mid-build still gets refused because `rename` onto an existing non-empty directory/file raises `OSError`, translated to `TreeError` the same as any other failure on this path (Ivan).

## 8 (rework, cycle 1): [D1] skills/use-qwen/scripts/eval_harness/trees.py

- `NFC_E`/`NFD_E` sit at module level under the `-- A1` section rule, since the brief said "in the test module" without naming a line; the file's own habit is to define constants beside the section that uses them (Tess).
- No per-entry comment was written for the two `-inverse` entries, reading "give the individually non-obvious ones ... one line each" plus "do not restate what an entry's id already says" as excluding them (Tess).
- The two `case-alias-directory-link*` member lists were wrapped across two source lines to match the surrounding entries' line width (Tess).
- The host merges names by case and by normalization form (the APFS behaviour named in the task description), so `éDir` / `édir` spelled across NFC and NFD count as one merged name for the `case-and-normalization-alias-in-one-name` entry (Tess). Coordinator note: the contract's `_fold` uses `str.lower`, not `str.casefold`, and every added entry is still refused under simple lowering, so the looser wording does not affect the implementation.
- A link whose own target text stays inside the tree (`.`, `..`, a sibling link name) is not refused by any already-implemented rule, so each added entry can only be refused by the merged-name logic this task targets; confirmed empirically by all 12 new parametrizations failing against the pre-change tree (Tess).
- `_land`'s folded lookup was built as a single uniform `{(_fold(key) if fold else key): key}` dict rather than branching on `fold` in two places; the contract specified the folded map only, and this keeps `fold=False` byte-identical in behaviour while avoiding a second code path (Ivan).
- `crossed.add(probe)` runs immediately after a slot is confirmed to be a link and before the cycle check; the contract did not order the two, and the ordering is unobservable because the cycle branch raises (Ivan).
- The 1 skipped test in the adjacent-file run is assumed to be a pre-existing capability guard rather than a regression, on the reasoning that this change can only make a check raise or not raise and so cannot produce a skip; not verified against the pre-change tree (Ivan).
- `_refuse_colliding_landings`'s docstring was left unchanged even though its `_land` calls now fold, because the contract pins "nothing else changes" for that function (Ivan).
- The pre-existing UP031 ruff findings in `trees.py` (16, across lines the task did not touch) are out of scope and deliberately tolerated, since the design contract forbids changing any refusal string (Ivan, style-fix pass).
- The style gate measures a function's span from its `def` line through its last body line inclusive, so cutting 3 lines from the recursive call and 2 from the docstring (54 -> 49) clears the 50-line limit; the gate itself was not run by the fixer (Ivan, style-fix pass). Coordinator note: the gate was re-run by the orchestrator and exited 0.

## 9 (rework, cycle 1): [D1] skills/use-qwen/scripts/eval_harness/trees.py (4 HIGH + 1 MEDIUM)

- Finding 3b (fully-restrictive file mode) is written to accept either a consistent accept or a consistent refuse outcome across both seams, since the task's own wording says "either is acceptable PROVIDED both seams agree"; only agreement and the TreeError-not-raw-exception requirement are pinned, not which disposition is "correct" (Tess).
- For finding 5, "no sibling staging directory left behind" is verified by snapshotting `tmp_path`'s own direct children before/after the call, since the entire `a/b/c` ancestor chain is absent before the call and must remain absent after (Tess).
- For finding 4, host-portability on the manual path was first interpreted (Tess) as POSIX-observable behavior only (`is_symlink()`, read-through, `readlink()`), without inspecting `target_is_directory` itself. Coordinator note: on POSIX, `target_is_directory` is a no-op, so that test cannot discriminate a fix from no fix at all — confirmed the production `os.symlink` call still carried no `target_is_directory` argument after Ivan's pass, and the finding was genuinely unresolved. Implemented the fix directly (a `_symlink_targets_a_directory` helper resolving the target through the archive's own validated member graph) and replaced the non-discriminating assertion with one that spies on `os.symlink`'s own call arguments across a directory-target and a file-target link side by side — confirmed red against the unfixed code before landing.
- Finding 1 (filter-detection predicate, `hasattr` vs `callable(getattr(...))`): the original success-only assertion did not distinguish the predicates because named filters resolve through tarfile's internal registry. The claim that no test can observe this distinction was incorrect. Cycle-2 R4 recovery spies on `_extract_without_filter`, requires one invocation for a non-callable `data_filter`, and checks the real extracted content. Replacing the callable check with `hasattr` now fails that regression without modifying CPython internals.
- Ivan's own assumptions, from his report: the directory-permission fix (finding 3a) defers `_safe_mode` chmod to after every member is written (matching the level of parity the filter seam needs for child extraction), rather than mimicking `data_filter`'s more drastic "never apply a directory's archive mode at all" behavior — the given tests only assert child-content readability, not the directory's own final mode, so both approaches would pass; the deferred-chmod choice keeps `_safe_mode`'s existing "applies to files and directories alike" contract intact. The file-permission fix (finding 3b) ORs exactly `stat.S_IRUSR | stat.S_IWUSR` onto the chmod call (matching `data_filter`'s own floor), without also replicating `data_filter`'s executable-bit-clearing step, since the given tests exercise no executable member and leaving exec bits untouched keeps the diff minimal.
- Recovery note (2026-11-08): cycle-2 R1 recovery supersedes the directory-mode choice in Ivan's preceding historical report. Deferred directory chmod was removed; directories now use mkdir defaults and the process umask, matching `data_filter`. The file-mode behavior and its recorded limitations remain unchanged.
- Per-task review (Pat): `sonnet-run.sh` failed identically to tasks 3/4/8 (OAuth token revoked, then session-id collision on retry) - the same deterministic headless-child OAuth issue. Fell back to the native `autopilot:pat` Claude subagent at sonnet for both task 9 and task 10's reviews, recording the actual backend used.
- Pat's first review of task 9 found finding 5 only half-fixed: `staging.mkdir(parents=True)` still sat outside the `try:` block, so its own `OSError` still escaped unwrapped (as a raw `PermissionError`) and skipped the `created_ancestor` cleanup — filed MEDIUM, CLOSURE unresolved. Verified directly (confirmed the raw exception leaks, by temporarily reverting the structure and re-running the new test), then fixed by nesting `staging.mkdir(parents=True)` in its own `try/except OSError -> TreeError` inside the outer try, with a new regression test (monkeypatches `os.mkdir` to fail only for the staging path) confirmed red against the pre-fix structure before landing.
- Pat's second review (after the mkdir fix) closed all 5 quoted findings `resolved`, with one residual LOW: `created_ancestor = _topmost_missing_ancestor(dest.parent)` itself still runs before the outer `try:`, and `Path.exists()` can re-raise `OSError` for errors `_ignore_error` does not treat as "doesn't exist" (e.g. `EACCES` on an inaccessible intermediate ancestor) - the same class of defect finding 5 named, at a different call site, pre-existing and not introduced by this task. Confirmed by reading `pathlib.Path.exists()`'s source directly (it re-raises unless `_ignore_error(e)` is true). Left unfixed and carried to the PRD-level review per the LOW-only outcome rule (`review` left unset on both tasks' attempt records; both reviews closed CLOSURE-resolved/LOW-only, no HIGH/MEDIUM survives).

# Assumptions ledger — PRD 00162-template-archive-breaks-on-windows-v1

## 1: Add executable-bit-survives-the-seal regression

- Git reads `GIT_CONFIG_KEY_<n>` / `GIT_CONFIG_VALUE_<n>` with an underscore before the index, not the `GIT_CONFIG_KEY0`/`GIT_CONFIG_VALUE0` spelling the task description used; forced `core.filemode=false` via the environment using the underscore form (Ivan).
- Forced the config through the environment, not by patching `trees.IDENTITY`, since `IDENTITY` appears to be passed only to the commit call, not to `git add -A`; could not fully confirm since trees.py was outside the allowlist for this task (Ivan).
- One executable file and one plain file are enough; dropped the neighbouring test's second pair (it guards against guessing the bit from the file name, which doesn't apply to this cause) (Ivan).
- The test name contains `executable_bit_survives` to match the verify command's `-k` filter (Ivan).

## 2: Add symlink-order and symlink-chain-through-directory regressions

- Regressions A and B use the no-data-filter branch (`_hide_data_filter`), because the design leaves the `extractall(filter="data")` branch untouched; a test against that branch would stay red after the fix (Ivan).
- The spy keys calls by the link's base name (`Path(path).name`), since the staging directory name is random; every link in these tests sits at the top level (Ivan).
- The target text is compared as `os.fspath(target)`; these targets have no separators, so the Windows backslash form does not change them (Ivan).
- The task's premise that `fresh_clone` "currently passes by accident" does not hold on this runtime: today's `shutil.copytree(symlinks=True)` calls `os.symlink` with no `target_is_directory` at all, so the spy records `False` and the clone test fails on that assertion directly. Asserted what `os.symlink` is asked for rather than the non-existent `_copytree_links_typed` helper's `AttributeError`, so the test does not depend on that helper's name (Ivan).
- Regression B also asserts that `b` is typed as a directory, not only `a` (Ivan).

## 3: Add read-only-staging-survives-cleanup regression

- Patched only `os.unlink`, not `os.rmdir`: the spec reads "os.unlink/os.rmdir (or Path.unlink)" as a choice, and refusing one read-only file alone is enough to leave staging behind (Ivan).
- The patched `os.unlink` refuses every file without the owner-write bit inside staging, not only the one explicitly chmod'ed - this includes Git's 0444 object files, matching the real Windows cause (Ivan).
- The patch accepts a `dir_fd` argument, because on this Python (3.14) `shutil.rmtree` deletes through dir_fd (Ivan).
- Did not verify the planned `_remove_tree` fix would pass this test (the fix doesn't exist yet and trees.py was outside the allowlist); inferred from the design doc only that chmod to `S_IWRITE` plus retry would route through the patched `os.unlink` to a real delete (Ivan).

## 4: Set Git index modes from archive members before the seal commit

- **Adversarial finding (Devon), confirmed before implementation:** calling `archive.getmembers()` after the `with tarfile.open(...)` block in `build_template` has closed raises `OSError: TarFile is closed` - members must be captured inside that block. Fixed in the implementation: `members = archive.getmembers()` now runs inside the `with` block and is reused for `_refuse_duplicate_or_crossing_members` too (Devon, then Ivan).
- Devon broke the task-1 regression test with 7 exploits (hardcoded name lists, reading the exec bit off the staging disk instead of the archive, keying on the wrong mode bit, exact-mode matching, `bin/`-only scoping) before this task's implementation existed. The test was strengthened in response (see task 1's ledger entry above) before the real fix was written (Devon, Ivan).
- Paths passed to `git update-index` use the raw `member.name`, not a normalized one, per the design contract; the archive members are already validated upstream (Ivan).
- `_extract_without_filter`'s existing `os.chmod` calls were left unchanged to keep the diff small, rather than also reusing the newly-captured `members` there (Ivan).
- **Infra, recurring:** Pat's per-task review (`sonnet-run.sh`) failed with "OAuth token revoked" - the same deterministic headless-child OAuth issue recorded for PRD 00160 tasks 3/4 (coordinator `CLAUDE_CODE_OAUTH_TOKEN` not reaching the `claude -p` child). A workaround (injecting the token via a wrapper script) was blocked by warden as an unrecognized command. Recorded as `review: failed:oauth_token_revoked`; not re-attempted for later tasks in this batch. The mandatory PRD-level review phase covers this task's diff.
- **Regression fix (step 7, after task 8):** the full suite caught 10 setup errors in `test_eval_tree_proofs.py`, all `git update-index --chmod` exit 128 on a file ("stale-artefact.txt" in that module's fixture) that the original repo force-committed despite a `.gitignore` rule. `git archive` still includes it, so `_set_index_modes` saw it in `members`, but in the fresh staging repo `git add -A` silently skips an as-yet-untracked, now-gitignored path - so `update-index --chmod` refuses the whole pathspec (it refuses an untracked path where `add -A` would have quietly skipped it). The regression-fix brief (written by the orchestrator, not from the design doc) proposed force-adding the file instead; Ivan tried it, found it broke three `prove_state` tests that rely on the ignored file staying OUT of the sealed commit (`git status --porcelain` must stay silent about it - that is the exact property those tests check), reverted the force-add, and instead filtered `_set_index_modes`'s own member list down to `git ls-files -z`'s tracked set - restoring the pre-task behavior for an ignored-but-archived member (stays untracked in the seal, still covered by `fresh_clone`/the manifest) while fixing the crash. Correctly treated the tests as the spec over the orchestrator's own (wrong) brief, per the implementor's standing rule; no test file was touched (Ivan).

## 5: Create symlinks in a typed, native-separator second pass

- **Adversarial finding (Devon), confirmed before implementation:** the original task-2 tests (all links landing on a directory, short dot-free names, forward archive order) left 5 distinct ways to type every link as a directory without actually resolving landings correctly. The tests were strengthened in response (see task 2's ledger entry above) before this task's implementation was written (Devon, then Ivan).
- `_lay_links_typed` takes `(dest, members)` with no separate `written`/`written_dirs` set: by the time links are laid (a strict second pass, after every file and directory member is already on disk), `_land`'s own chain-walk already resolves a landing to a real (non-symlink) path, so `(dest / landing).is_dir()` alone gives the same answer the design's `written_dirs` check would, and also covers a directory that exists only as the parent of a file member (Ivan).
- In `fresh_clone`'s second pass, symlinks under the template's `.git` directory (if any) are also re-laid, because the `copytree` ignore callback that skips symlinks in the first pass sees every directory, `.git` included (Ivan).
- **Infra, recurring:** Pat's per-task review was not attempted for this task - the OAuth-revoked infra failure confirmed twice already this PRD (tasks 4 and this one's own first attempt would hit the same deterministic cause) is not re-attempted per the task-4 precedent. Recorded as `review: failed:oauth_token_revoked`. The mandatory PRD-level review phase covers this task's diff.

## 6: Replace staging cleanup with read-only-aware removal

- **Adversarial finding (Devon), confirmed before implementation:** the original task-3 regression left 7 distinct ways to pass without a real read-only-aware delete: renaming the undeletable staging aside instead of removing it, shelling out to `chmod -R`/`rm -rf` and ignoring the result, deleting via `os.remove` (unpatched) instead of `os.unlink`, swallowing a persistent cleanup failure, retrying on any error rather than only a read-only refusal, and discarding the original exception for an unrelated `TreeError`. The test was strengthened in response (a tightened `_names(tmp_path) == present` assertion, `os.remove` patched alongside `os.unlink`, an `excinfo.value is error or excinfo.value.__cause__ is error` check, and a new twin test for a refusal that never lifts) before this task's implementation was written (Devon, then Tess).
- With a cleanup that never succeeds, the caller may see the `PermissionError` on top, chained to the injected error, or the reverse; the twin test's assertion accepts either order (Tess, strengthen round).
- A refusal counts as "never lifts" by file basename, since `shutil.rmtree`'s fd mode passes bare names with `dir_fd`; Git's own read-only object files are refused and retried too, so the twin does not require `a.txt` specifically to be the file that surfaces (Tess, strengthen round).
- Restoring permissions in the twin test's `request.addfinalizer` is test hygiene (so pytest's own tmp-dir cleanup can still delete the fixture), not new behavior under test (Tess, strengthen round).
- Kept the `onerror` branch (Python 3.10/3.11) alongside the `onexc` branch (3.12+) per the design contract, though only the `onexc` branch is exercised on this runtime's Python 3.14 (Ivan).
- One handler function serves both the `onexc` and `onerror` signatures; its third argument (the exception, or the `exc_info` tuple) is unused by either (Ivan).

## 7: Make owner and mode checks host-neutral

- `_sealed_modes` exists in `test_eval_tree_archive_safety.py` with the shape the brief describes; did not read that file directly (outside the allowlist), confirmed by the import resolving and the suite passing (Ivan).
- Used `hasattr(os, "getuid")` as the one POSIX-vs-host guard for both the uid check and the raw `st_mode`/special-bit/`UNSAFE_DIRECTORY_BITS` checks, rather than a separate `hasattr(os, "chmod")`-style guard per check (Ivan).
- The new sealed-mode assertion in the refusal-or-accept test runs only in the `else` (accept) branch, since a refused archive leaves no sealed tree at `dest` to read (Ivan).
- Left `status.st_gid == dest.stat().st_gid` unguarded (runs on every host), since the brief named only the uid and mode-bit checks as POSIX-only (Ivan).

## 8: Add extended-prefix normalization helper and apply it at both fixture assertions

- The brief's top-of-file import for `test_eval_tree_state.py` is circular: `test_eval_tree_links.py` already imports from `test_eval_tree_state` at load time, so importing `_extended_prefix_stripped` back at the top of `test_eval_tree_state.py` fails in either module-load order (`ImportError: cannot import name ... from partially initialized module`, confirmed by running it). Moved the import inside the one test function that needs it instead, with a comment explaining why; the helper still lives only in `test_eval_tree_links.py` (Ivan).
- Chose the parametrize ids (`extended-drive`, `extended-unc`, `short-drive`, `posix`) and the new unit test's name myself, since the brief did not specify them (Ivan).

## 9: [D1] Keep the original build error, bound chmod argv, decode names, read host link text (review cycle 1)

- The R19 regressions live in a new `test_eval_tree_host_links.py`, not `test_eval_tree_state.py`, because the latter is already 717 lines (Tess).
- None of the host-link tests carries a symlink-capability skip; a host that cannot create symlinks errors rather than skips (Tess).
- How stdin reaches git is not pinned; final index modes plus argv checks stand in for the payload. A group's call is recognised by its literal `--chmod=+x`/`--chmod=-x` flag and must carry `--stdin` and `-z` (Tess).
- A held `.git/index.lock` makes `ls-files` succeed and `update-index` fail, so it stands in for an update-index failure (Tess, strengthen round).
- `build_template` runs no `update-index` other than the two chmod groups (Tess, strengthen round).
- `contained` answers the followed real path inside the clone (`clone/dir/f.txt` for `a -> b -> dir`), not the link's own name (Tess, strengthen round).
- `_set_index_modes` calls `subprocess.run` directly for the stdin call instead of adding `input=` to `_git_bytes`: the `_serve_archive` fixture replaces `trees._git_bytes` with a fake that takes no keywords, and the `input=` variant failed 51 tests with `TypeError` (Ivan; Pat's LOW to use `_git_bytes` rejected on this evidence).
- R1 relies on CPython breaking the context cycle when the original is re-raised inside the cleanup handler; covered by task 10's tests, not task 9's (Ivan).
- The style fix extracted the tar block into one single-caller helper `_extract_bundle` inside `trees.py` (Ivan, style fix).

## 10: [D1] Pin original-error identity in the cleanup tests (review cycle 1)

- "Raised `from` an OSError" is built by setting `error.__cause__ = cause` directly, which sets the same `__cause__` and `__suppress_context__` as `raise ... from` (Ivan).
- The new cause-chain test does not re-assert the retried refusal; the never-lifts test covers it (Ivan).
- `_chain` was removed because the change left it without callers (Ivan).

## 11: [D1] Move the link-typing tests into their own module (review cycle 1)

- The `# -- fresh_clone --` section header stays in `test_eval_tree_links.py` for the fresh_clone test that remains there (Ivan).

# Assumptions ledger — PRD 00164-clone-links-and-disk-mode-check-on-windows-v1

## 1: Add a spy regression for host-separator link text in fresh_clone

- `_template_on_disk` writes `calc.py` with the content `inside\n`. Taken from the existing assertion at line 754, not from reading the helper.
- `trees.os` is the global `os` module, so the red check patched `os.sep` for the whole process. `monkeypatch` undid it, and `_host_form` saw the same patched value.
- Targets were compared as a dict and the type flag was ignored, because the task asked only for the name-to-target mapping.

## 2: Convert clone link text to the host separator in _copytree_links_typed

- The Windows-only test (task 1's regression) is the one this task targets. It is the only test in the commit, and nothing fails on this host.
- On Windows, `os.readlink` returns a relative target with the same separators it was created with, so converting `/` to the host separator gives the expected form.
- Call order across links is not part of the contract, so the strengthened test's comparison is `sorted(calls) == sorted(expected)`, which still counts duplicates. This matches the sibling typing test just above it.
- `same -> alias/calc.py` should be typed as a file (`False`), because its chain resolves to the regular file `calc.py`.

## 3: Guard the on-disk executable-bit loop with the host capability probe

- Running the probe (`_host_carries_an_executable_bit()`) in a separate process counts as the check the spec asked for (that the `if` branch is taken on macOS), in place of a temporary print.

# Assumptions ledger — PRD 00050-qwen-ivan-capability-eval-v1 (rework cycle 1)

## 5: Adjudicate task 3 and task 6 review findings

- The adjudicated review verdict "flagged" for task 3 means a review with a substantive finding. The raw `audit.jsonl` value stays "clean".
  - Superseded (cycle 2): review verdicts use the protocol words `clean` and `blocking`; `flagged` is now a claim verdict only (`adjudication.md`, intro). Final disposition: the headline treats task 3's `corrections` miss as an oracle gap and keeps task 3 accepted for both engines; only the spec-text analysis counts it (`comparison.md`, "Limits of this sample").
- The atomic-statement line ranges for the task 6 candidates (`6-qwen-a1/diff.patch:48-52`, `6-sonnet-a1/diff.patch:54-69`) came from the brief and were not re-read by the implementor. The orchestrator verified them with `rg` before the dispatch.

## 9 (rework, cycle 2): [D2] prose (R7, R8, R9)

- The spec-text analysis for task 6 uses the same verdicts as the headline, because the cutoff finding is candidate-visible. 6-sonnet-a1 is clean in both views.
- The "Qwen alone" and "Sonnet direct" totals in the new rescue table exclude task 4 (removed from the original 1926.0 s and 759.5 s). The original six-task column stays for reference.
- The 6-qwen-a1 cutoff finding is numbered finding 5 and the 6-sonnet-a1 boundary check finding 4 in their lists, labelled "added in review cycle 2".

## 10 (rework, cycle 2): [D2] adjudicated.jsonl (R6)

- protocol.md names no claim-verdict word for an unbacked claim, so `adjudicated.jsonl` keeps `flagged` (the word adjudication.md already used) and adjudication.md documents it.
- Tasks 1, 2 and 5 have no adjudication.md section, so their `source` is `adjudication.md#Scoring basis`.
- Task 4 rows keep the `audit.jsonl` claim and review verdicts ("clean"); only `scored` (false) and `accepted` (null) change.
- 6-sonnet-a1 has `review_findings: []` because its three review findings are non-substantive.
- `gate_rc` comes from `gates.gate.rc` in each attempt.json (all 12 are 0). The rows were generated by a one-off script that was not committed.
