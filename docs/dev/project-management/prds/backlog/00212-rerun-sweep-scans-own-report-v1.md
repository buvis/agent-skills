---
design: skip
default_model: sonnet
model_tier_rationale: one keyword threaded through six functions of one module, with the exact predicate, test names and line cap given; every check fails loudly
---
# A rerun sweep scans its own old report

Source: agoge run 2026-12-06, finding 23 of 34 (LOW, verified, lane walter), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

`skills/sweep-fix/scripts/sweep.py` writes its report to `--out`, which must
sit inside the `--cwd` repo, and that repo is always swept. Done PRD 00093
stopped the scan and the control-term search from reading reports under
`docs/dev/project-management/audit-results/`, the default destination. It left
custom `--out` paths outside that directory uncovered, as its Risks section
says. So a rerun with such an `--out` reads its own previous report:

- the quoted hit lines of the old report count as new hits, so the
  documented "rerun after fixing" step reports stale hits;
- on a zero-hit rerun with the current repo as the control repo, an old report
  that quotes the control term (for example in its `Reason:` line) makes the
  control-term search succeed, and `sweep.py` aborts with the false
  "the pattern shape is likely broken" message.

## Solution

Exclude the one file `--out` resolves to from every search a run makes. Keep
the `AUDIT_RESULTS_GLOB` exclusion from PRD 00093 exactly as it is; this adds
to it and replaces nothing.

1. `scan` gains a keyword argument `exclude=None`: an absolute, resolved path,
   or None. It passes it to `_scan_repo`, which, after a successful search,
   drops every hit for which
   `Path(hit["file"]).name == exclude.name and (Path(cwd) / hit["file"]).resolve() == exclude`.
   The basename test runs first so only same-named files pay for a resolve.
   The drop happens inside `_scan_repo`, before `_apply_scan_cap`, so the
   excluded file never counts toward the per-repo cap or the suppressed
   count. It applies to both kinds, rg and astgrep. With `exclude=None`
   nothing changes.
2. `verify_control` gains the same keyword `exclude=None`. It passes it to its
   own `scan` call, so a pattern hit that exists only in the excluded file does
   not confirm the pattern.
3. `_search_control_term` keeps `-F` and the `AUDIT_RESULTS_GLOB` glob and adds
   `-l`, so rg lists the files that hold the term. `verify_control` treats the
   term as absent, and returns False, when rg exits 1 or when every listed
   path, joined to the searched directory and resolved, equals `exclude`.
   Otherwise the existing "pattern shape is likely broken" exit stays.
4. `main` passes `exclude=out_path` (the path `_resolve_report_path` already
   returns resolved) to its `scan` call and through `_verify_zero_hit_sweep`
   and `_verify_control_by` to `verify_control`.
5. Update the docstrings of `scan`, `verify_control` and `main` with one
   clause each naming the exclusion.
6. In `skills/sweep-fix/SKILL.md`, add this sentence right after the paragraph
   that starts "A `kind: rg` scan excludes":

   ```
   The scan and the control check also skip the one file `--out` resolves to, so a rerun whose report sits outside `audit-results/` never counts its previous report either.
   ```

Post-filtering by resolved path was chosen over an anchored rg exclude glob:
a glob needs its metacharacters escaped, and rg turns backslash escapes off
on Windows, where this repo also runs CI. The filter also covers astgrep.

## Requirements

### Must have

- Two consecutive runs with the same explicit `--out` outside `audit-results/`
  report the same `Hits (N):` count, and no hit line names the `--out` file.
- A file with the same name as the `--out` file elsewhere in the repo still
  counts as a hit.
- A zero-hit rerun whose control repo is the `--cwd` repo, where only the
  previous report holds the control term, ends as inconclusive (report saved
  with `Unverified: control term not found`, exit 1), not as a broken pattern.
- `verify_control(..., exclude=path)` ignores the control term and pattern
  hits that exist only in `path`, and still sees them in a same-named file in
  a subdirectory.
- Every existing sweep-fix test passes unchanged.
- `skills/sweep-fix/scripts/sweep.py` stays at 800 lines or fewer, the cap
  done PRD 00177 restored.
- CHANGELOG.md gains, under `## [Unreleased]` / `### Fixed`:

  ```
  - **sweep-fix**: a rerun with `--out` outside `audit-results/` no longer counts its previous report as hits, and no longer aborts as a broken pattern when only that report holds the control term.
  ```

### Nice to have

- None.

## Implementation

### Module: sweep search scope

- **Location**: `skills/sweep-fix/scripts/sweep.py`, `skills/sweep-fix/scripts/test_sweep_main.py`, `skills/sweep-fix/scripts/test_sweep_verify_control.py`, `skills/sweep-fix/SKILL.md`, `CHANGELOG.md`
- **Responsibility**: keep the run's own report out of the hits and out of the control check.
- **Exports**: `scan` and `verify_control` gain the keyword `exclude`; `main` behaviour as above.
- New symbols: `test_a_rerun_with_an_explicit_out_ignores_its_previous_report`, `test_the_out_exclusion_keeps_a_same_named_file_elsewhere_in_the_repo`, `test_a_rerun_does_not_read_its_previous_report_as_a_present_control_term`, `test_verify_control_ignores_the_control_term_inside_the_excluded_out_report`, `test_verify_control_ignores_pattern_hits_inside_the_excluded_out_report`, `test_verify_control_still_sees_the_control_term_in_a_same_named_file_elsewhere`
- **Risk**: `sweep.py` has 777 lines and a cap of 800, so the change has about
  20 lines of room; keep docstring clauses short. Existing stubs of `scan`,
  `_scan_repo` and `verify_control` all accept extra arguments, and the tests
  that pick out the term search by its `-F` argument keep working because
  `-F` stays. A real source file that is a symlink to the report is excluded
  too, which is correct: it is the report.

### Dependencies

- sweep search scope: No dependencies (foundation). PRD 00213 (finding 24) edits
  a different paragraph of the same SKILL.md; either can land first.

## Test Strategy

Each new test fails on the unmodified code: the `test_sweep_main.py` ones
through the stale hits or the false broken-pattern exit, the
`test_sweep_verify_control.py` ones because `verify_control` rejects the
`exclude` keyword. The rg-backed main tests skip when rg is unavailable, the
same way `test_a_second_run_with_default_out_counts_the_same_hits_as_the_first`
does.

In `skills/sweep-fix/scripts/test_sweep_main.py`:

- `test_a_rerun_with_an_explicit_out_ignores_its_previous_report`: build
  `_build_sweep_main_scaffold` with marker "EXPLICITRERUNMARKER" and
  `_make_repo`; its `--out` is `repo_a/report.md`, outside `audit-results/`.
  Run `main` twice. Both runs return 0 and both reports hold `Hits (3):`; no
  hit line of the second report contains `report.md:`.
- `test_the_out_exclusion_keeps_a_same_named_file_elsewhere_in_the_repo`: the
  same scaffold with marker "SAMENAMEMARKER", plus `repo_a/sub/report.md`
  holding "SAMENAMEMARKER planted". Run `main` twice. The second report holds
  `Hits (4):` and one hit line that names `sub/report.md`.
- `test_a_rerun_does_not_read_its_previous_report_as_a_present_control_term`:
  an empty portfolio root, one `_make_repo` repo `repo_a` as the only
  registry row, `--cwd` and `--control-repo` both `repo_a`, `--out sweep.md`,
  `--pattern 'RERUNPATTERN\('`, `--control-term RERUNTERM`,
  `--reason "the RERUNTERM call was the bug"`, no `--control-rev`. The first
  `main` returns 1 and writes `repo_a/sweep.md` holding
  `Unverified: control term not found`. The second `main` also returns 1
  without raising, and `repo_a/sweep.md` again holds that line. The old report
  quotes the term in its `Reason:` line but never matches the pattern, whose
  quoted form keeps the backslash.

In `skills/sweep-fix/scripts/test_sweep_verify_control.py`, each with a
control repo holding `file.txt` = `nothing relevant here`:

- `test_verify_control_ignores_the_control_term_inside_the_excluded_out_report`:
  `sweep.md` at the control repo root holds `Reason: OUTREPORTTERM was the bug`;
  `verify_control("NOTPRESENTPATTERN", "rg", control_repo, "OUTREPORTTERM", exclude=(control_repo / "sweep.md").resolve())`
  returns False.
- `test_verify_control_ignores_pattern_hits_inside_the_excluded_out_report`:
  `sweep.md` holds `OUTREPORTPATTERN quoted`;
  `verify_control("OUTREPORTPATTERN", "rg", control_repo, "ABSENTTERM", exclude=...)`
  with the same exclude returns False, not None.
- `test_verify_control_still_sees_the_control_term_in_a_same_named_file_elsewhere`:
  the root `sweep.md` is excluded and `sub/sweep.md` holds "SUBDIRTERM";
  `verify_control("NOTPRESENTPATTERN", "rg", control_repo, "SUBDIRTERM", exclude=...)`
  raises SystemExit with code 1.

The finding's evidence, verbatim (the packet's "What" line, then its evidence
line):

```
With `--out` inside the repo (required, see finding 24) but outside `audit-results/`, a rerun counts lines of the previous report as hits. On a zero-hit run it can raise a false "pattern shape is likely broken". walter found it.
Evidence (confirmed): The first run gave `Hits (2)`. The second gave `Hits (4)`, including `./sweep.md:6:`.
```

## Tasks

### Phase 0: Fix

- [ ] Add the six tests named above; watch them fail - Acceptance: `uv run pytest skills/sweep-fix/scripts -k "explicit_out_ignores or same_named or previous_report_as_a_present or excluded_out_report"` fails on the unmodified code, every selected test failing.
- [ ] Thread `exclude` through `scan`, `_scan_repo`, `verify_control`, `_search_control_term`, `_verify_control_by`, `_verify_zero_hit_sweep` and `main` as specified (depends on: previous task) - Acceptance: `uv run pytest skills/sweep-fix/scripts` passes and `awk 'END { exit NR > 800 }' skills/sweep-fix/scripts/sweep.py` exits 0.
- [ ] Add the SKILL.md sentence and the CHANGELOG.md line (depends on: previous task) - Acceptance: `rg -F "skip the one file" skills/sweep-fix/SKILL.md` prints one line and `rg -F "no longer counts its previous report as hits" CHANGELOG.md` prints one line.

## Success Criteria

- `uv run pytest skills/sweep-fix/scripts` passes.
- `awk 'END { exit NR > 800 }' skills/sweep-fix/scripts/sweep.py` exits 0.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/sweep-fix` passes.
- The full gate `uv run python scripts/gate.py` passes.
