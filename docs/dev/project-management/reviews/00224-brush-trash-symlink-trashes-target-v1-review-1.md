---
head_sha: 407f25be9c516f899ee1df17cd65440497f71a5a
reviewers: alice, blake, eve, carl
---

## Alice

**00224-brush-trash-symlink-trashes-target-v1-c1**
- ⚪ The `joined.name in ("", "..")` branch in `main` had no main-level test (fixed in rework: `test_main_refuses_a_path_that_ends_in_dotdot`).
- ⚪ `test_brush_scripts.py` is over the 800-line limit (1349 lines before this change; not changed here, split is a separate follow-up).
- R1-R12 pass, R13 fail (file size, pre-existing).

## Blake

**00224-brush-trash-symlink-trashes-target-v1-c1**
No issues found. B1-B19 pass.

## Eve

**00224-brush-trash-symlink-trashes-target-v1-c1**
Round 1 confirmed three findings, all fixed in commit 407f25b and verified resolved by the delta review:
- 🟠 A symlink named exactly `.git`, `docs` or `doc` passed every veto (regression from skipping the directory walk for links). Fixed: `(folded + "/").startswith(PROTECT_PREFIXES)`.
- 🟠 A trashed link became a parent of a later trash destination and the move followed it. Fixed: `trash_dest` suffixes a parent part that is a link or not a directory.
- 🟡 The `..` branch was unpinned. Fixed with a test.

Delta review residuals (all LOW, left open, see Verdict):
- ⚪ A parent `.dup<ts>` and a leaf `.dup<ts>` can collide in one run, so the manifest row for the leaf is wrong (suggested: `while` instead of `if` on the leaf lexists).
- ⚪ `trash_dest` raises `ValueError` when rel is `.` (repo root was never refused; old code printed a would-move row).
- ⚪ The `not dest.is_dir()` half of the parent check has no test.
- ⚪ CHANGELOG line does not mention the `.git`/`docs` exact-name refusal or the nested-trash fix.
- ⚪ `trash_dest` docstring says it reads only `os.path.lexists`; it now also calls `is_symlink`/`is_dir`.

## Carl

**00224-brush-trash-symlink-trashes-target-v1-c1**
No issues found. R1-R13 pass.

## Bob (codex)

Missing lens: `codex-run.sh` exited 0 twice, but the sandbox failed to start before any file was read, so Bob reviewed nothing (one retry spent). Not counted as a pass.

Verdict: 5 findings
Tests: 5410 passed, 1 failed, 12 skipped (full `scripts/gate.py` after rework; the one failure, `test_a_later_warmup_segment_gets_what_the_earlier_ones_left_of_the_bound` in use-qwen, is unrelated to brush and passes alone: 17 passed; brush file alone: 145 passed)
codex_rung_guard: not fired
