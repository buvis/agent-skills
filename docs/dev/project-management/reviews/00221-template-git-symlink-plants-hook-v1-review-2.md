---
prd: docs/dev/project-management/prds/wip/00221-template-git-symlink-plants-hook-v1.md
review: 2
date: 2026-12-28
head_sha: 1d6cef9f7dd9112a617ce1cbd89b9c5d0bd098ed
codex_thread_id: 01a2b80f-e5a6-7840-ba8b-cad114bef2c5
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: disabled
dispatch_rows:
  bob: 4b76e43d
---

# Review: 00221-template-git-symlink-plants-hook-v1

Diff range: `9c864b85a3a8e08a2e3f1e11071a998fb51622ef..1d6cef9f7dd9112a617ce1cbd89b9c5d0bd098ed`

codex_rung_guard: not fired

## Review Summary

Reviewed: 3 completed tasks (parts A and B, and the rework of cycle 1).
PRDs checked: 00221-template-git-symlink-plants-hook-v1

Incremental review, cycle 2. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors. No check was queued by cycle 1.

Both high findings of cycle 1 are resolved: no reviewer raised either of them again. One new high finding (R1) is open. It is a third route to the same attack, and it was already in the code at `9c864b85`, so the rework did not cause it. The cycle does not converge.

Carl was not dispatched. His only working backend, Copilot, has used up its monthly quota until 2027-01-01 (cycle 1 failed on it), and a used-up route is not retried before its reset. The cycle has three voices, as cycle 1 had. The diff has no user interface.

Consolidation: `consolidate_findings.py` with the cycle 1 ledger, with two manual changes:

- R3 is restored. The script dismissed it against the cycle 1 entry on trailing dots. That entry is a different defect: it needs a link in the clone, and R3 needs none.
- R5 and R6 are the two `[MECH]` lines of the context.

### Agent Status

- Alice: ✅ Available (native subagent, consensus engine `legacy`)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop; inlined prompt of 90,539 bytes, resumed thread)
- Carl: ⏸️ Disabled (Copilot quota used up until 2027-01-01)

### Coordinator check of the rows

R1 was reproduced at `1d6cef9f` on macOS (APFS), in scratch repositories, with a template that `build_template` sealed.

- The base tree holds `x -> d/e` and `entry -> X/../LINK`. The candidate patch adds `link -> .git` and applies with exit 0. The oracle path is `entry/hooks/post-commit`. The raw walk gives `LINK/hooks/post-commit`, and the folded walk gives `d/LINK/hooks/post-commit`. `overlay_oracle` gave no error, planted the hook, and `commit_all` ran it.
- The same shape with `link -> ..` overwrote a file outside the clone.
- The control `LINK/hooks/post-commit` was refused, so the hole needs the two walks to part.
- The cause: `_place` returns the raw landing, and a host that merges names walks that landing once more. No check judges that walk.
- The proposed fix was run on a scratch copy: `opened = _land(links, landing, fold=True)`, refused when it names a git directory. It refused the hook and the outside write. `trees.py` has 794 lines with it.
- Tree tests on that copy: 801 passed, 1 skipped, 2 setup errors. Neither error comes from the fix. One test needs a fixture that a copy outside the repository does not have, and it fails the same way on an unmodified copy. The other has a bound of 4 seconds, failed in the 9 minute run, and passed when it ran alone on the fixed copy.

R2 was reproduced in memory. The order of the two links decides the result, because the last one with the key wins. `{"alias": ".git", "ALIAS": "pkg"}` has the same effect, so the limit existed before the rework for names that differ in case. The rework extends it to names that full folding merges. It needs a host that opens `STRASSE` as `strasse` and still holds `straße` beside it. No such host was tested.

R3 was not run on Windows. Git guards against that spelling itself, so the spelling is real. The PRD says "No new name rule".

R5 and R6: the 29 tests were counted by name. 28 are controls that must pass before and after. The other one is the cycle 1 overlay test, whose fix is already in the base of this range.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟠 | `_place` still lets an oracle overlay plant a hook and run it. It judges the raw and folded walks of `relpath`, but returns the raw landing, which neither check walks again. A `..` after a link spelled in another case makes the two walks part. Run on macOS APFS on a freshly sealed template: the base tree holds `x -> d/e`, `entry -> X/../LINK` and `d/e/keep`, and archive vetting accepts it. `canonical.patch` adds `link -> .git`, and the oracle is `entry/hooks/post-commit`. The raw walk gives `LINK/hooks/post-commit` and the folded walk gives `d/LINK/hooks/post-commit`, so neither names git. The disk then opens `LINK` as `link`. `overlay_oracle` raised nothing, the hook was planted and `commit_all` ran it. The same shape with `out -> ..` overwrote a file outside the clone. The hole is also in 9c864b85 (run), so the rework did not cause it, but PRD part B ("refuses any landing in a git directory") is still not met. Fix: also judge the path that will be opened, `opened = _land(links, landing, fold=True)`, and refuse if `landing`, `folded` or `opened` names git. Run in a scratch copy, this refused both the hook and the outside write. Add the end-to-end shape as a regression test | skills/use-qwen/scripts/eval_harness/trees.py:686 | 2 | ALICE |
| R2 | [1/3] | 🟡 | Regression from the new fold key: `keyed` in `_land` holds one link per folded name, and the last one wins. Two links that now share a key can therefore hide the one into `.git`. Run in memory: `_place` with links `{"strasse": ".git", "straße": "pkg"}` accepts `STRASSE/hooks/post-commit`, and with `{"σ": ".git", "ς": "pkg"}` it accepts `Σ/hooks/post-commit`. The 9c864b85 code refused both. Inferred, not run: this matters on a host that folds case but keeps `ss` and `ß` apart (NTFS), where `canonical.patch` or a candidate patch can add both links and the disk follows `STRASSE` into `.git`. APFS cannot hold the pair. Fix: in `_land` with `fold=True`, raise `TreeError` when two link names share a key (`len(keyed) != len(links)`). Archive vetting already refuses such a pair. Add the two link maps above as rows | skills/use-qwen/scripts/eval_harness/trees.py:120 | 3 | ALICE |
| R3 | [1/3] | 🟡 | On NTFS, `.git::$INDEX_ALLOCATION/hooks/post-commit` names the real hooks directory, but `_place` accepts it. Archive member names are protected by the colon rule in `_archive_name_escapes`, which oracle and relpath input never passes (spec.py:250 only requires non-empty strings). Ran on macOS: `contained()` accepted the path. Inferred, not run: on Windows `overlay_oracle` writes the hook into `.git/hooks`, with no link needed and a fresh template. The PRD's "No new name rule" did not foresee this, and the CHANGELOG claim "refuses any path that lands there" is false there. Fix: `_place` refuses a colon-bearing component. | skills/use-qwen/scripts/eval_harness/trees.py:684 | general | BLAKE |
| R4 | [1/3] | ⚪ | Behaviour beyond the PRD: `overlay_oracle` refuses any oracle destination that is a directory, with about 170 lines of tests for it in the PRD's test file, while the PRD specifies two refusals only. The CHANGELOG also announces it, together with full case folding of merged names (CHANGELOG.md:14), which the PRD does not list either. By reading the code, the directory refusal closes a real hole that `_place` alone leaves (`copy2` into a directory follows a link inside it), so record it in the PRD rather than remove it. | skills/use-qwen/scripts/eval_harness/trees.py:702 | general | BLAKE |
| R5 | [1/3] | 🟡 | [MECH] 4 touched test(s) pass against the pre-change code: test_overlay_oracle_refuses_an_oracle_path_through_a_link_to_git, test_overlay_oracle_still_writes_beside_directories_with_similar_names, test_overlay_oracle_with_no_oracle_paths_leaves_the_clone_alone | skills/use-qwen/scripts/test_eval_tree_archive_git_dir.py | general | mech-check |
| R6 | [1/3] | 🟡 | [MECH] 25 touched test(s) pass against the pre-change code: test_place_refuses_a_link_to_git_reached_under_a_merged_spelling, test_place_keeps_names_that_full_folding_holds_apart +19 more | skills/use-qwen/scripts/test_eval_tree_full_case_folding.py | general | mech-check |

### Auto-dismissed (ledger)

- [BLAKE] ⚪ Link matching in `_land` does not strip trailing dots, so with `alias -> .git` on disk (pre-fix template or candidate-made link) `alias./hooks/post-commit` passes `_place`. Ran on macOS: `contained()` accepted it. Inferred, not run: Win32 drops the single trailing dot of a path segment and opens `alias`, so the write lands in `.git/hooks`, against "B refuses every harness write and hash through it". File: skills/use-qwen/scripts/eval_harness/trees.py:131. Settled in cycle 1: single-voice; inferred from Windows path rules and not run on any Windows host.

## Alice

Two findings (R1 high, R2 medium). Both high findings of cycle 1 are resolved.

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: fail
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Three findings: R3, R4, and the low one that the ledger dismissed.

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass
B6: fail
B7: pass
B8: pass
B9: pass
B10: pass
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

No issues found. FIX, VERIFY and KNOWN are empty, so no check is queued.

R1: pass
R2: pass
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

Verdict: 6 findings
Tests: 6424 passed, 0 failed, 19 skipped (reused from last-verification.json at e5e9b20)
