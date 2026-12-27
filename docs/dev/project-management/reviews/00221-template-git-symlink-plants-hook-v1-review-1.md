---
prd: docs/dev/project-management/prds/wip/00221-template-git-symlink-plants-hook-v1.md
review: 1
date: 2026-12-27
head_sha: 9c864b85a3a8e08a2e3f1e11071a998fb51622ef
codex_thread_id: 01a2b80f-e5a6-7840-ba8b-cad114bef2c5
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: failed
dispatch_rows:
  bob: 5b4c068d
  carl: 11f38d90
---

# Review: 00221-template-git-symlink-plants-hook-v1

Diff range: `9198bb8deea45638426c793f21fce4a49b74c844..9c864b85a3a8e08a2e3f1e11071a998fb51622ef`

codex_rung_guard: not fired

## Review Summary

Reviewed: 2 completed tasks (part A, archive vetting; part B, the write point).
PRDs checked: 00221-template-git-symlink-plants-hook-v1

Full review, cycle 1. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors. The PRD has `design: skip`, so there is no design doc.

The change does what the PRD's Must-have list says, case by case. Two routes that the list does not name still plant a hook. Both were reproduced after the review, so the cycle does not converge.

Carl failed: `gemini-run.sh` exited 1 (backend=copilot model=gemini-4-neon, monthly quota used up). It is a runtime failure, not exit 4, so Carl is not latched. No retry ran, because the quota stays used up until its reset. The cycle has three voices.

Consolidation: `consolidate_findings.py`, no ledger (cycle 1), with three manual changes:

- R6 is restored. The script merged Blake's low finding into his R1, because both cite the same line.
- R7 is the one `[MECH]` line of the context.
- R2 is raised from medium (Alice's rating) to high. The coordinator reproduced it on a fresh template, with the link brought by a candidate patch.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt of 69,515 bytes)
- Carl: ❌ Failed (exit 1, backend=copilot model=gemini-4-neon, monthly quota used up; one-off, not latched)

### Coordinator check of the high rows

Both rows were reproduced at `9c864b85` on macOS (APFS), in scratch repositories.

- R1 holds. With `alias -> .git`, the oracle path `aliaſ/hooks/post-commit` gave no error, planted the hook, and `commit_all` ran it. The disk merges `s` with `ſ`, `ss` with `ß`, `σ` with `ς`, `fi` with `ﬁ`, and `μ` with `µ`. `_fold` merges none of these pairs. NFC over `str.casefold` merges all of them. So the `_fold` docstring is wrong about APFS.
- No such spelling exists for `.git` itself: the disk keeps `.gıt`, `.GİT` and `.g` + U+200C + `it` apart from `.git`. The gap is in the link slots, not in the name rule.
- R2 holds. A candidate patch that adds `tests/test_x.py/test_x.py -> ../../.git/hooks/post-commit` applies with exit 0 although `tests/test_x.py` is excluded. `overlay_oracle` then gave no error, planted the hook, and `commit_all` ran it. The same shape with an outside target overwrote a file outside the tree. `gates.run_gate` uses this order: replay, then overlay.
- The other caller that writes to a contained path, `evidence._write_seal`, uses `write_bytes`. That call fails on a directory, so it does not have the R2 defect.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟠 | The git-hook attack still works on macOS APFS. With `alias -> .git` on disk, the oracle path `aliaſ/hooks/post-commit` (long s, U+017F) passes `_place`; `overlay_oracle` plus `commit_all` planted the hook and ran it. `contained` also wrote into `.git/hooks` through `ß` for a link `ss`, `ς` for `σ`, and `ﬁ` for `fi`. The cause is that `_fold` uses `str.lower()`, while this filesystem applies fuller case folding, so the folded walk misses the link. It is reachable with a freshly sealed template, not only a legacy one: a `canonical.patch` that adds `alias -> .git` is applied after archive vetting and before the overlay, and I reproduced that sequence (`alias/...` refused, `aliaſ/...` planted the hook). This breaks "refuses any landing in a git directory" and the CHANGELOG claim. Fix: match link slots in the git-landing walk on `NFC(casefold())` and add these spellings as regression rows. The `_fold` docstring claim that APFS keeps `straße` and `strasse` apart is contradicted by the `ß`/`ss` result. | skills/use-qwen/scripts/eval_harness/trees.py:683 | general | BLAKE |
| R2 | [1/3] | 🟠 | `overlay_oracle` still writes into `.git` when the oracle path is a directory in the clone. `_place` checks only the path `x`, then `shutil.copy2` writes to `x/x` and follows a link there. Probed at 9c864b85: with `x/x -> ../.git/hooks/post-commit`, nothing was refused, the hook was planted and `commit_all` ran it. A link pointing out of the tree overwrote an outside file the same way (this copy behavior predates the diff). A fresh `build_template` now refuses such a link, but a template sealed before the fix can still carry it, and the PRD says B "refuses every harness write and hash through it". A candidate patch adding `x/x` also survives `apply_patch(..., exclude=("x",))` into the gate clone before the overlay. Fix: raise `TreeError` in `overlay_oracle` when `destination.is_dir()`, and add a regression test for the link-inside-directory shape | skills/use-qwen/scripts/eval_harness/trees.py:701 | 2 | ALICE |
| R3 | [1/3] | 🟡 | The archive chain test accepts either link's name, so checking literal targets alone would pass. Add `outer -> INNER`, `inner -> .git` and require `outer` in the refusal for both chain cases. This pins raw and folded traversal. | skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py:121 | 1 | BOB |
| R4 | [1/3] | 🟡 | The sealing control checks committed names and working-tree symlinks separately. Assert mode `120000` for the committed links using `git ls-tree` so the test proves the sealed commit preserves them as symlinks. | skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py:173 | 1 | BOB |
| R5 | [1/3] | 🟡 | The direct and symlink containment tests repeat the same refusal and hash assertions. Extract `_assert_git_path_refused(root, relpath)` and retain each test's setup and platform markers. | skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py:194 | 2 | BOB |
| R6 | [1/3] | ⚪ | Inferred from Windows path rules, not run: the folded walk does not strip trailing dots or spaces (or resolve 8.3 names) when matching a link slot. `alias./hooks/post-commit` would therefore pass `_place`, while NTFS opens the `alias` link into `.git`. This needs a link already in the clone (legacy template or `canonical.patch`). On this macOS host the spelling does not follow the link. | skills/use-qwen/scripts/eval_harness/trees.py:683 | general | BLAKE |
| R7 | [1/3] | 🟡 | [MECH] 21 touched test(s) pass against the pre-change code: test_archive_vetting_refuses_a_member_under_any_spelling_of_git +15 more | skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py | general | mech-check |

## Alice

One finding (R2, rated medium by Alice).

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Two findings (R1 high, R6 low). Checks run: `test_eval_tree_archive_git_dir.py` gave 109 passed, and `validate_skill.py skills/use-qwen` passed. The PRD has only a Phase 0, so B15 to B17 are judged on its current-code acceptance criteria.

B1: fail
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
B7: pass
B8: pass
B9: pass
B10: fail
B11: pass
B12: pass
B13: pass
B14: pass
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Three findings (R3, R4, R5), all in his FIX bucket. VERIFY and KNOWN are empty, so no check is queued.

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Failed. `gemini-run.sh` exited 1 with "You have exceeded your monthly quota" (backend=copilot model=gemini-4-neon). No output was produced and no retry ran.

Verdict: 7 findings
Tests: 6351 passed, 0 failed, 19 skipped (reused from last-verification.json at ef9483f)
