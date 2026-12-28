# Decision Audit Log: 00221-template-git-symlink-plants-hook-v1

PRD: `00221-template-git-symlink-plants-hook-v1.md`
Started: 2026-12-28T14:26:05Z
Completed: 2026-12-28T14:26:05Z
Autonomous: 11  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: R2 (overlay_oracle writes through a link inside a directory at the oracle path): Alice rated it medium

**Choice**: raised to high and sent to rework

**Rationale**: Reproduced by the coordinator on a fresh template with the link brought by a candidate patch: the hook was planted and ran, and the same shape overwrote a file outside the tree. gates.run_gate uses that order. A medium would be discarded as single-voice, and the fix would get no second review.

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: R1 (a full-case-folding spelling of a link reaches .git on APFS)

**Choice**: auto-fix in _fold: NFC over full case folding, not a special key in one walk

**Rationale**: Measured on this APFS disk over 40890 name pairs: NFC(casefold) misses 0 and over-merges 0, the present NFC + lower misses 385. _fold is the one definition of a merged name, so every user of it gets the correct rule. Cost: an archive that holds both strasse and straße is refused on every host, as case twins are today.

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: R3, R4, R5, R6, R7: single-voice medium or low findings

**Choice**: discarded, reasons in the ledger

**Rationale**: The gate discards a medium or low finding that one voice raised. None changes a refusal: R3 to R5 ask for test strength or style, R6 is inferred and not run on Windows, R7 counts the designated controls.

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: The git-hook attack still works on macOS APFS. With `alias -> .git` on disk, the oracle path `aliaſ/hooks/post-commit` (long s, U+017F) passes `_place`; `overlay_oracle` plus `commit_all` planted the hook and ran it. `contained` also wrote into `.git/hooks` through `ß` for a link `ss`, `ς` for `σ`, and `ﬁ` for `fi`. The cause is that `_fold` uses `str.lower()`, while this filesystem applies fuller case folding, so the folded walk misses the link. It is reachable with a freshly sealed template, not only a legacy one: a `canonical.patch` that adds `alias -> .git` is applied after archive vetting and before the overlay, and I reproduced that sequence (`alias/...` refused, `aliaſ/...` planted the hook). This breaks "refuses any landing in a git directory" and the CHANGELOG claim. Fix: match link slots in the git-landing walk on `NFC(casefold())` and add these spellings as regression rows. The `_fold` docstring claim that APFS keeps `straße` and `strasse` apart is contradicted by the `ß`/`ss` result.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: `overlay_oracle` still writes into `.git` when the oracle path is a directory in the clone. `_place` checks only the path `x`, then `shutil.copy2` writes to `x/x` and follows a link there. Probed at 9c864b85: with `x/x -> ../.git/hooks/post-commit`, nothing was refused, the hook was planted and `commit_all` ran it. A link pointing out of the tree overwrote an outside file the same way (this copy behavior predates the diff). A fresh `build_template` now refuses such a link, but a template sealed before the fix can still carry it, and the PRD says B "refuses every harness write and hash through it". A candidate patch adding `x/x` also survives `apply_patch(..., exclude=("x",))` into the gate clone before the overlay. Fix: raise `TreeError` in `overlay_oracle` when `destination.is_dir()`, and add a regression test for the link-inside-directory shape

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: cap pause at cycle 2 of 2 for 00221 with R1 (high) open

**Choice**: resumed with rework_cap 3

**Rationale**: The user chose resume with a limit of 3 on 2026-12-28, over moving R1 to 00222 and over abandoning the run

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: R1: _place returns the raw landing and no folded walk judges it, so an oracle overlay can still plant a git hook (APFS, freshly sealed template)

**Choice**: auto-fix as one D2 rework task

**Rationale**: Reproduced by the coordinator at 1d6cef9f. The fix only adds a refusal. PRD part B is not met without it.

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: R2, R3, R4, R5, R6: single-voice medium or low findings

**Choice**: discarded, reasons in the ledger

**Rationale**: The gate discards a medium or low finding that one voice raised.

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: `_place` still lets an oracle overlay plant a hook and run it. It judges the raw and folded walks of `relpath`, but returns the raw landing, which neither check walks again. A `..` after a link spelled in another case makes the two walks part. Run on macOS APFS on a freshly sealed template: the base tree holds `x -> d/e`, `entry -> X/../LINK` and `d/e/keep`, and archive vetting accepts it. `canonical.patch` adds `link -> .git`, and the oracle is `entry/hooks/post-commit`. The raw walk gives `LINK/hooks/post-commit` and the folded walk gives `d/LINK/hooks/post-commit`, so neither names git. The disk then opens `LINK` as `link`. `overlay_oracle` raised nothing, the hook was planted and `commit_all` ran it. The same shape with `out -> ..` overwrote a file outside the clone. The hole is also in 9c864b85 (run), so the rework did not cause it, but PRD part B ("refuses any landing in a git directory") is still not met. Fix: also judge the path that will be opened, `opened = _land(links, landing, fold=True)`, and refuse if `landing`, `folded` or `opened` names git. Run in a scratch copy, this refused both the hook and the outside write. Add the end-to-end shape as a regression test

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: The new test file copies `_refusal_of` line for line from `test_eval_tree_archive_git_dir.py:343`, although line 13 already imports `_hooked_clone` and `_marker_evidence` from that module. Add `_refusal_of` to that import and delete the local definition.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-28T14:26:05Z

**Decision**: The appended clause changes the exact changelog line required by the PRD. Restore that line and move the new explanation into the existing rework bullet below it.

**Choice**: auto-fixed

**Rationale**: fixed by review-close
