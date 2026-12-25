---
design: skip
default_model: opus
model_tier_rationale: a new store-containment predicate shared by two tools as a cross-module contract (one env var, one refusal token), guarding a permanent rmtree
---
# brush and purge-devtmp act outside the repo through an outward docs/dev/tmp link

Source: agoge run 2026-12-06, finding 5 of 34 (MEDIUM, verified, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option B on 2026-12-06.

## Problem

When `docs/dev/tmp` is a symlink that points out of the repo, both tools follow it:

- brush: `relocate` and `note_manifest` in `skills/brush/scripts/trash_untracked.py` write the trash and the manifest into the outside directory.
- purge-devtmp: `find_stores` and `resolve_store` in `skills/purge-devtmp/scripts/purge_devtmp.py` take the store's real path. `process_store` moves files there, and `empty_old_trash` deletes old trash batches there with rmtree.

If unchanged: `purge_devtmp.py --all` walks every clone under the Go-style checkout tree. A third-party clone that commits `docs/dev/tmp` as a symlink can aim the 30-day rmtree at any directory the user owns. That is unlikely, but the delete is permanent. The purge tests treat a symlinked store as supported, so this layout is intended for the operator's own repos.

## Solution

One rule for both tools, in every mode.

**Outward store.** A store is outward when the real path of `<repo root>/docs/dev/tmp` is neither the repo root's real path nor below it. A store linked to a directory inside the repo is not outward. A `docs/dev/tmp` that does not exist yet is not outward. A dangling link that points outside is outward.

**Allowlist.** The operator allowlists outward stores in the env var `DEVTMP_OUTWARD_STORES`:

- The value is a list of directories separated by the OS path separator (`:` on POSIX, `;` on Windows).
- Each non-empty entry is `~`-expanded and resolved to its real path. An entry that is not absolute after expansion is ignored.
- An outward store is allowed when its real path equals an entry or sits below one. Compare path components (Path.is_relative_to), never string prefixes, so an entry `/x/linked` does not allow `/x/linked-store`.
- Unset or empty means that no outward store is allowed.

Why an env var: neither skill has a config file, and skills in this repo already take operator settings from env vars (`CONFLUENCE_BASE_URL`, `HERDR_APP_HOME`, `JIRA_BASE_URL`). An env var also reaches an unattended drain-time purge with no new flag at every call site.

**Shared helpers.** Each script gets its own copy of the same constant and two functions. The skills ship independently, and brush does not import purge-devtmp at run time.

- `OUTWARD_STORES_ENV = "DEVTMP_OUTWARD_STORES"`
- `allowed_outward_roots() -> list[Path]`: parses the env var as above.
- `is_refused_outward_store(store: Path, repo_root: Path) -> bool`: True when the store is outward and no allowed root contains its real path.

**purge-devtmp.** In `main`, in the loop over `stores`, check each store before `process_store`, under `--all` and `--repo` alike. When `is_refused_outward_store(store, repo_root)` is True:

- print `<label>: refused-outward-store <store real path>` to stdout;
- skip the store: no walk, no move, no prune, no `empty_old_trash`;
- continue with the next store.

The final summary line and the exit code (0) stay as they are. For `--repo` given a `docs/dev/tmp` path, the repo root is the one `resolve_repo_root` returns today.

**brush.** In `main`, after `root` is known and before the path loop, check `root / "docs/dev/tmp"`. When `is_refused_outward_store(store, root)` is True:

- every path argument goes to `refused` as `{"path": <the argument as typed>, "reason": "refused-outward-store (docs/dev/tmp resolves outside the repo; allow it in DEVTMP_OUTWARD_STORES)"}`;
- nothing moves and no manifest is written, in preview and under `--apply` alike;
- the exit code stays 0.

**Docs.** Add this paragraph to `skills/purge-devtmp/SKILL.md` after the paragraph that starts "`--all` scans Go-style checkouts":

```text
A `docs/dev/tmp` that is a symlink leading out of its repo is an outward
store. This skill and brush skip an outward store and report
`refused-outward-store`, in `--all` and `--repo` runs alike, because a cloned
repo could otherwise aim the trash moves and the 30-day trash delete at any
directory you own. To use your own linked stores, list their real target
directories, or a parent of them, in `DEVTMP_OUTWARD_STORES`, separated by
`:` (`;` on Windows):
```

Follow it with a bash block that holds this one line:

```text
export DEVTMP_OUTWARD_STORES="$HOME/scratch-stores"
```

Add this sentence to `skills/brush/README.md` at the end of the paragraph that starts "Untracked never means disposable":

```text
If `docs/dev/tmp` is a symlink that leads out of the repo, every trash move is refused with `refused-outward-store` unless `DEVTMP_OUTWARD_STORES` names its target (see purge-devtmp).
```

## Requirements

### Must have

- `purge_devtmp.py --all --apply` with an outward, not-allowlisted store prints `<label>: refused-outward-store <path>`, exits 0, moves nothing there, and leaves an expired `.trash/2000-01-01/` batch there in place. Checked by `test_all_refuses_an_outward_store_that_is_not_allowlisted`.
- The same refusal happens under `--repo`. Checked by `test_repo_refuses_an_outward_store_that_is_not_allowlisted`.
- An outward store under an allowlisted directory is purged as today. Checked by `test_allowlisted_outward_store_is_purged`.
- An allowlist entry allows only its own directory tree, never a sibling that shares a string prefix. Checked by `test_outward_allowlist_compares_path_components_not_string_prefixes`.
- A store linked to a directory inside the repo needs no allowlist. Checked by `test_store_linked_inside_the_repo_needs_no_allowlist`.
- `allowed_outward_roots` drops empty and relative entries. Checked by `test_allowed_outward_roots_ignores_empty_and_relative_entries`.
- brush refuses every path with the exact reason above, in preview and under `--apply`, when `docs/dev/tmp` leads out of the repo and is not allowlisted. No `.trash` appears in the outside directory. Checked by `test_main_refuses_every_path_when_the_store_leaves_the_repo`.
- brush trashes into an allowlisted outward store, and the manifest lands there. Checked by `test_main_trashes_into_an_allowlisted_outward_store`.
- brush trashes through a store linked inside the repo without an allowlist. Checked by `test_main_trashes_through_a_store_linked_inside_the_repo`.
- The six existing linked-store tests in `skills/purge-devtmp/scripts/test_purge_devtmp.py` pass with the allowlist set and no assertion changed: `test_linked_store_dry_run_reports_live_linked_per_bucket`, `test_linked_store_distinguishes_live_numbers_from_near_miss_and_fresh`, `test_linked_store_with_no_prds_treats_everything_by_age_only`, `test_linked_store_dry_run_works_via_explicit_store_path_input`, `test_all_discovery_reports_live_linked_for_symlinked_store`, `test_apply_keeps_live_linked_note_but_trashes_ordinary_stale_file`.
- `CHANGELOG.md` carries these two lines under `## [Unreleased]`, `### Changed`:

```text
- **purge-devtmp**: a `docs/dev/tmp` symlink that leads out of its repo is skipped and reported as `refused-outward-store`, in `--all` and `--repo` runs alike, unless `DEVTMP_OUTWARD_STORES` names its target; before, a cloned repo could aim the 30-day trash delete at any directory you own.
- **brush**: `trash_untracked.py` refuses every path with `refused-outward-store` when `docs/dev/tmp` leads out of the repo, unless `DEVTMP_OUTWARD_STORES` names its target.
```

### Nice to have
- None.

## Implementation

### Module: purge-devtmp outward-store gate
- **Location**: `skills/purge-devtmp/scripts/purge_devtmp.py`, `skills/purge-devtmp/scripts/test_purge_devtmp.py`, `skills/purge-devtmp/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: Skip and report an outward store that the operator has not allowlisted.
- **Exports**: `OUTWARD_STORES_ENV`, `allowed_outward_roots`, `is_refused_outward_store`. `main` and `process_store` keep their signatures.
- New symbols: `DEVTMP_OUTWARD_STORES`, `OUTWARD_STORES_ENV`, `allowed_outward_roots`, `is_refused_outward_store`, `allow_linked_stores`, `test_all_refuses_an_outward_store_that_is_not_allowlisted`, `test_repo_refuses_an_outward_store_that_is_not_allowlisted`, `test_allowlisted_outward_store_is_purged`, `test_outward_allowlist_compares_path_components_not_string_prefixes`, `test_store_linked_inside_the_repo_needs_no_allowlist`, `test_allowed_outward_roots_ignores_empty_and_relative_entries`
- **Risk**: This changes behaviour for anyone who links a store on purpose. Until `DEVTMP_OUTWARD_STORES` names the target, both tools skip that store, and the drain-time purge stops cleaning it. The skip is reported per store and the run still exits 0, so an unattended purge does not fail. A caller that parses each store line must accept the new line shape. The allowlist is trusted as given: an entry as broad as the home directory re-opens the hole. Links inside a store (not the store itself) are out of scope; purge-devtmp already moves them as links.

### Module: brush outward-store gate
- **Location**: `skills/brush/scripts/trash_untracked.py`, `skills/brush/scripts/test_brush_scripts.py`, `skills/brush/README.md`
- **Responsibility**: Refuse every trash move when `docs/dev/tmp` leads out of the repo and is not allowlisted.
- **Exports**: `OUTWARD_STORES_ENV`, `allowed_outward_roots`, `is_refused_outward_store` (own copies). `main` keeps its signature.
- New symbols: `test_main_refuses_every_path_when_the_store_leaves_the_repo`, `test_main_trashes_into_an_allowlisted_outward_store`, `test_main_trashes_through_a_store_linked_inside_the_repo`
- **Risk**: The two copies of the helpers can drift. Each test file pins the same env var name and the same `refused-outward-store` token, so a drift fails a test.

### Dependencies
- purge-devtmp outward-store gate: No dependencies (foundation) within this PRD.
- brush outward-store gate: depends on PRD 00224. Both change `main` in `skills/brush/scripts/trash_untracked.py` and add tests and CHANGELOG lines. Build PRD 00223, then PRD 00224, then this one. PRD 00226 builds on this one, because both edit `skills/purge-devtmp/SKILL.md` and `skills/purge-devtmp/scripts/test_purge_devtmp.py`.

## Test Strategy

Build each outward store the way `linked_repo_store` does: a real directory under `tmp_path`, outside the repo, with the repo's `docs/dev/tmp` symlinked to it. Every refusal test calls `monkeypatch.delenv("DEVTMP_OUTWARD_STORES", raising=False)` first, so an operator's shell setting cannot hide a regression. Every allowlist test sets the variable with `monkeypatch.setenv`.

The six existing linked-store tests get a new fixture, `allow_linked_stores`. It sets `DEVTMP_OUTWARD_STORES` to `tmp_path / "linked-store"` and `tmp_path / "outside"`, joined by the OS path separator. Add it to their parameters and change nothing else in them. The operator chose this: the linked-store layout stays supported, and the tests now state the allowlist that keeps it supported.

The finding's evidence, verbatim:

```
brush put `.trash/2026-12-06/junk.bin` and `manifest.tsv` in the outside directory. purge `--apply` moved 3 items there and permanently removed an outside `.trash/2000-01-01/` (`trash-batches-emptied=1`).
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_all_refuses_an_outward_store_that_is_not_allowlisted`. Under a scratch home, as in `test_all_discovery_reports_live_linked_for_symlinked_store`, link the repo's `docs/dev/tmp` to an outside directory. Put three files aged 60 days there, and an expired batch `.trash/2000-01-01/old.txt`. Run `main` with `--all --apply`. Assert exit 0, a stdout line that starts with "an-org/a-repo: refused-outward-store", all three files still in place, and `.trash/2000-01-01/old.txt` still there. Watch it fail - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k all_refuses_an_outward_store` fails on the unmodified code.
- [ ] Add `test_repo_refuses_an_outward_store_that_is_not_allowlisted`: the same layout through `linked_repo_store` and `main` with `--repo <repo> --apply`, and the same assertions with the label equal to the repo argument. Watch it fail - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k repo_refuses_an_outward_store` fails on the unmodified code.
- [ ] Add `test_outward_allowlist_compares_path_components_not_string_prefixes`: `linked_repo_store` (real store under `tmp_path / "linked-store"`), `DEVTMP_OUTWARD_STORES` set to `tmp_path / "linked"`, and an old stale file. Run `main` with `--repo <repo> --apply`. Assert that the output holds "refused-outward-store" and that the file is still in place. Watch it fail - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k string_prefixes` fails on the unmodified code.
- [ ] Add `test_allowed_outward_roots_ignores_empty_and_relative_entries`: set the env var to an empty entry, the relative entry "relative/dir" and one absolute directory, joined by the OS path separator. Assert that `allowed_outward_roots` returns only the real path of the absolute directory. Watch it fail - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k allowed_outward_roots_ignores` fails on the unmodified code.
- [ ] Add `test_allowlisted_outward_store_is_purged` (env var names `tmp_path / "linked-store"`; `--repo <repo> --apply` trashes an old stale file into the outside store's `.trash/<batch>/`) and `test_store_linked_inside_the_repo_needs_no_allowlist` (env var unset; `docs/dev/tmp` links to `<repo>/.scratch`; `--repo <repo> --apply` trashes an old stale file, and the output has no "refused-outward-store"). Both are controls - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k "allowlisted_outward_store_is_purged or linked_inside_the_repo_needs_no_allowlist"` passes.
- [ ] Add the fixture `allow_linked_stores` and add it to the parameters of the six existing linked-store tests named in Requirements. Change nothing else in them - Acceptance: `uv run pytest skills/purge-devtmp/scripts/test_purge_devtmp.py -k "linked_store or symlinked_store or keeps_live_linked_note"` passes on the unmodified code.
- [ ] Add `OUTWARD_STORES_ENV`, `allowed_outward_roots` and `is_refused_outward_store` to `skills/purge-devtmp/scripts/purge_devtmp.py`, and the check in `main`, as the Solution states (depends on: previous tasks) - Acceptance: `uv run pytest skills/purge-devtmp/scripts` passes.
- [ ] Add the purge-devtmp paragraph and bash block from the Solution to `skills/purge-devtmp/SKILL.md` (depends on: previous task) - Acceptance: `rg -q "DEVTMP_OUTWARD_STORES" skills/purge-devtmp/SKILL.md` and `rg -q "refused-outward-store" skills/purge-devtmp/SKILL.md` both exit 0.
- [ ] Add `test_main_refuses_every_path_when_the_store_leaves_the_repo`, parametrized over preview and `--apply`. Unset the env var. Link the repo's `docs/dev/tmp` to a directory beside the repo, and create an old `junk.bin`. Run `_run_main` with "junk.bin". Assert that `moved` is empty, and that `refused` is exactly one entry with path "junk.bin" and the reason "refused-outward-store (docs/dev/tmp resolves outside the repo; allow it in DEVTMP_OUTWARD_STORES)". Assert that `junk.bin` is still in place and that the outside directory has no `.trash`. Watch it fail - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k store_leaves_the_repo` fails on the unmodified code.
- [ ] Add `test_main_trashes_into_an_allowlisted_outward_store`: the same layout, with `DEVTMP_OUTWARD_STORES` naming the outside directory. Run `--apply junk.bin`. Assert that "junk.bin" is moved, and that the outside directory holds `.trash/<FROZEN_DATE>/junk.bin` and `.trash/manifest.tsv` - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k allowlisted_outward_store` passes.
- [ ] Add `test_main_trashes_through_a_store_linked_inside_the_repo`: env var unset, `docs/dev/tmp` linked to `<repo>/.scratch`, and `--apply junk.bin`. Assert that "junk.bin" is moved into `.scratch/.trash/<FROZEN_DATE>/` - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py -k store_linked_inside_the_repo` passes.
- [ ] Add the brush copies of `OUTWARD_STORES_ENV`, `allowed_outward_roots` and `is_refused_outward_store` to `skills/brush/scripts/trash_untracked.py`, and the check in `main`, as the Solution states (depends on: previous tasks) - Acceptance: `uv run pytest skills/brush/scripts/test_brush_scripts.py` passes.
- [ ] Add the README sentence from the Solution to `skills/brush/README.md` (depends on: previous task) - Acceptance: `rg -q "refused-outward-store" skills/brush/README.md` exits 0.
- [ ] Add the two CHANGELOG lines from Requirements under `## [Unreleased]`, `### Changed` (depends on: previous task) - Acceptance: `rg -c "refused-outward-store" CHANGELOG.md` prints 2.

## Success Criteria

- `uv run pytest skills/purge-devtmp/scripts skills/brush/scripts/test_brush_scripts.py` passes.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/purge-devtmp` and `uv run python3 skills/create-skill/scripts/validate_skill.py skills/brush` exit 0.
- `uv run python scripts/gate.py` passes.
