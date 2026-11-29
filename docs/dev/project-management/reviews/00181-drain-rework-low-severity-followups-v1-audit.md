# Decision Audit Log: 00181-drain-rework-low-severity-followups-v1

PRD: `00181-drain-rework-low-severity-followups-v1.md`
Started: 2026-11-29T09:44:19Z
Completed: 2026-11-29T09:44:19Z
Autonomous: 13  |  Deferred: 2  |  Doubts: 0

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: design approach for PRD 00181

**Choice**: smallest local fix per finding; R19 _links/_place split; R18 raises only under core.filemode=false on normpath keys; R13 suffix rule plus split-form PRD example

**Rationale**: design review 3 dispatches, 2 blockers fixed; dispatches 2-3 Claude fallback because codex-run.sh refused nested dispatch (exit 3)

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: Eve reported the missing os.waitid on macOS before Python 3.13 (R14) as MEDIUM

**Choice**: elevated R14 to high and classified it as a rework fix

**Rationale**: the test ends in AttributeError on 3.10.22 and 3.12.16, which requires-python >=3.10 and the CI job test (3.10) both cover, so it is a reproduced CI break rather than a style nit; elevating it also keeps it out of the single-voice Medium discard rule

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: Seven mechanical fail-first replay blocks (R26-R32) report touched tests passing against the pre-change code

**Choice**: discarded all seven, recorded in the settled-decisions ledger

**Rationale**: Eve justified each block individually and Alice re-verified: the public-doc block is a replay artifact (the scanner under test lives inside the test file, so the overlay carried the fix), and the rest are controls or PRD-declared baselines whose sibling cases do fail against base

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: Cycle 1 raised 32 consolidated findings, of which 18 are single-voice Medium or Low

**Choice**: discarded every single-voice Medium and Low row per the decision gate rule, keeping 5 fix rows and 2 deferrals

**Rationale**: the rework batch stays well under the 10-follow-up scope alarm, and each discard is in the settled-decisions ledger so a re-raise is auto-dismissed next cycle

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: The assumptions ledger line 16 says the docket store warnings "stay OUTSIDE the (WriteError, OSError) handler" and flags this as an open gap. Task 7 moved them inside the handler (`_unpublished_verb`), so the line is stale and contradicts the code. The same rewrite also replaced the earlier PRDs' ledger entries (00131, 00160, 00162, 00164) with this PRD's ledger.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: R22: `_kill_tree` skips `killpg` once `proc.poll()` reports an exit. A leader that exited, and so was reaped, no longer triggers a group kill, so a surviving grandchild that holds the pipe is not killed. The PRD and the design log both accept this. If `poll()` raises `OSError`, the swallow handler also skips `killpg`, though `proc.kill()` still runs. This is a residual risk, not a defect against the PRD.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: `test_main_unpublished_opens_the_queue_file_exactly_once` fails on Python 3.10 in all 4 cases (`assert 0 == 1` at line 187): pathlib 3.10 binds `io.open` at import, so patching `builtins.open`/`io.open` sees no read. CI job `test (3.10)` runs this file. Fix: delete `_count_queue_opens` and this test; `test_main_unpublished_loads_the_given_queue_exactly_once` already pins R11 and fails against base.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: The new R18 test will fail on the Windows CI lane (predicted, simulated locally): Win32 drops the trailing dot of directory `v1.`, so `v1./run` lands at `v1/run`; with `core.filemode=false` the new check raises `TreeError: v1./run: no exact match among git's tracked names`. Fix: add the `v1.` directory, the `v1./run` member and its expected entry only when `os.name != "nt"`.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: `os.waitid` does not exist on macOS before Python 3.13, so `test_kill_tree_does_not_signal_an_exited_but_unreaped_process` ends in AttributeError (reproduced on 3.10.22 and 3.12.16). `requires-python` is >=3.10. Fix: add `pytest.mark.skipif(not hasattr(os, "waitid"), ...)`.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: The design contract for R19 still defines `contained(root, relpath) = _place(Path(root), relpath, _links(Path(root)))`. That order walks the tree before the absolute-path check, which task 12 reversed. The code now calls `_place(Path(root), relpath)` with an optional `links`, and `_place` rejects an absolute path before it walks. Update line 67 and the `_place` signature at line 64.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: The new R3 deferred entry still waits for a PRD R12 wording decision at batch end because the requirement is ambiguous. The same diff already settled it: PRD R12 now says "An explicit `null` is invalid", and review-1 "Rework verification" records that. The settled-deferral row in the review ledger JSON gives the same reason, which no longer applies. At batch end, the user will be asked to decide something that is already decided. Close the entry or reword it.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: `assumptions.md` still describes tests that the rework deleted or replaced. Line 7 says R19 `hash_paths(root, [])` allows at most one walk, but the test now requires zero walks. Line 8 says R17 follows the contract formula and R21 forbids `os`/`shutil`/`stat`/`sys` imports, but tasks 9 and 12 replaced the copied-rule check and deleted the AST import check. Line 14 says queue reads are also counted by opens of the queue file, but task 9 deleted that test. No ledger section records the reasons for tasks 8–12.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-11-29T09:44:19Z

**Decision**: Cycle 2 review: 15 findings, no CRITICAL/HIGH; constraint gate exit 0

**Choice**: converged; 12 single-voice rows ledger-discarded; R1, R2, R4 (multi-voice low) swept as tasks 13-14

**Rationale**: Medium/Low never block convergence; single-voice rows are discarded per Phase 5; Alice and Eve lenses ran on the verified Copilot claude-opus-5.5 xhigh fallback after native 429

### [deferred] 2026-11-29T09:44:19Z

**Decision**: Glean R12 now rejects a present `sha256: null` even when `count_mtime` is set. Before this diff such entries were accepted. The design review log decided "`sha256: null` reads as absent; pin with one test case". Task 7 then reversed that, and the design doc, CHANGELOG and tests were rewritten to match. PRD R12 ("when present") fits both readings. The gap: hand-written ledgers with an explicit null now exit with an error, and the PRD does not name that effect.

**Choice**: deferred

**Rationale**: deferred by review-close

### [deferred] 2026-11-29T09:44:19Z

**Decision**: No CI lane ran this head: `git branch -r --contains 4189f74` is empty and the branch has no upstream; the local gate ran on Python 3.15.2 on macOS only. Check: push the branch, dispatch `ci.yml`, read jobs `test (3.10)`, `test (3.13)` and `windows`. (not queued: command shape — pushing and dispatching CI are state changes, not project verification commands)

**Choice**: deferred

**Rationale**: deferred by review-close
