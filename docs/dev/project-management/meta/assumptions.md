# Assumptions ledger: PRD 00181

## 1: Archive trees: R3, R17, R18, R19, R20, R21

- Tess: R3 error text carries the injected message; `_discard_build` accepts a never-created staging path.
- Tess: R18 with `core.filemode=true` or a plain member asserts only "no raise" and no `--others` listing; ignored members set up with a real `.gitignore`.
- Tess: R19 `hash_paths(root, [])` allows at most one walk; R20 message checked by prefix `archive unreadable: ` with a `TarError` cause.
- Tess (strengthen): R17 expected mode follows the contract formula; R21 means no import of `os`, `shutil`, `stat`, `sys` anywhere in evidence.py.
- Ivan: the `+x`/`-x` update-index passes for tracked files run whatever `core.filemode` says; `core.filemode` read via `git config --bool`; `_lay_links_typed` stays outside the `TarError` wrap.
- Ivan (style split): new module named `trees_names.py`, holding `_fold`, `_archive_name_escapes`, `_names_a_git_directory` (no test patches them).

## 2: Docket CLI: R7, R10, R11

- Tess: warnings compared exactly by stderr line; for an absent or non-directory store only that one warning prints.
- Tess: queue reads counted via docket.load and via open of the queue file.
- Ivan: store warnings stay OUTSIDE the (WriteError, OSError) handler. PRD R10 says to move the probe inside it; orchestrator flags this as an open gap for the review phase.

## 3: Glean ledger: R12, R14, R15

- Tess: count_mtime shape copied from test_glean.py:582; glean imported via test_glean so the home fixture patches the same module.
- Tess: Devon points 4, 5, 7, 8 (date-error path, unknown string verdict, git_dir prefix, non-list link_roots) judged outside the R12/R14/R15 contract; candidates for a later PRD.
- Ivan: e.get(sha256) is not None equals the contract presence test.

## 4: Public doc scrub: R13

- Ivan: new cases in two new test functions; helper _is_personal_encoded for readability.
- Orchestrator: reworded design-doc line 252 (own artifact) so the tracked-docs scan stays green; Tess and Devon skipped because the code under change is itself a test file (test-only task); Ivan wrote the tests first and recorded the fail-first run.

## 5: Sweep kill: R16, R22

- Tess: R22 tests in sibling test_sweep_scan_kill_tree.py because test_sweep_scan.py sits at the 800-line cap; the task Verify command names only test_sweep_scan.py, the full gate collects both.
- Tess: a poll() failure is modelled as one failure then working calls; os.kill with pid <= 0 is recorded, never sent.
- Devon: Windows branch has no liveness check (pre-existing; outside R22 per contract).

## 6: Record fixes in review file and CHANGELOG

- Ivan: Deferred items paragraph rewritten as a per-item list; R2 left in the table only (never in the deferred section); CHANGELOG already held all seven entries.
