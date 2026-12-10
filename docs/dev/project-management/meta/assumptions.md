# Assumptions: PRD 00182 (qwen eval vet side effects)

## 1: Add the optional candidate_cmd key to spec.json

- Tess: a present `candidate_cmd: null` is malformed and raises `SpecError`; it is not treated as an absent key.
- Tess: the `SpecError` message for a bad `candidate_cmd` must not name `raw_test_cmd` or `warmup` (the sample tests' `_assert_blames_only` convention).
- Tess: "placed after `declared_kind`" means `candidate_cmd` is the last dataclass field.
- Tess: whitespace-only segments such as `" "` are untested; the contract does not say whether they count as empty.
- Tess (strengthen): a tdd-shape spec with `writable` and `kind="single-file"` loads cleanly (checked against `spec.py`, which bends Tess's spec-only rule).
- Ivan: `candidate_cmd` follows the `warmup` rules: absent means `()`, present must be a non-empty list of non-empty strings.

## 2: Add side_effects and coverage to the vetting record contract

- Tess: `side_effects.result` and a coverage entry's `result` may not be null (the contract gives no null allowance, unlike `necessity[].result`).
- Tess: an empty `coverage` dict `{}` is valid; the record contract constrains only its values (task 5 writes `{}` when no behaviors are listed).
- Tess: coverage map keys are behavior ids and are not validated by the record contract.
- Tess: `stray` "sorted" means Python's default `sorted()` order; duplicates are not pinned.
- Tess: a timed-out result (rc None) must carry `killed: false`, from `killed is is_valid_baseline(result)`.
- Ivan: a record is legacy exactly when its key set equals the first nine `VETTING_KEYS`.

## 3: Add Behavior and Spec.behaviors to the eval harness spec parser

- Tess: `Behavior.mutant` keeps the task-relative string exactly as written in spec.json.
- Tess and Ivan: the loader does not check that the mutant file exists; the coverage vet check hashes and applies it later.
- Ivan: nested mutants such as `mutants/sub/x.patch` are accepted (only the first part must be `mutants`); untested.
- Tess: one-word ids (`retry`), whitespace-only `text`, and a `text` absent from `task_text` are not tested either way.
- Orchestrator: an explicit `"behaviors": null` is malformed, as with `candidate_cmd`; a backslash in `mutant` is refused.
- Orchestrator: the task-1 test that pinned `candidate_cmd` as the last `Spec` field was loosened to "right after `declared_kind`", the contract wording, because `behaviors` now follows it.

## 4: Add the side_effects vet check to run_checks

- Tess: the test command runs with the clone as its working directory; `true` and `exit 3` work as shell segments.
- Tess: the fixture's test command must write no bytecode (`-B` added to `PYTEST_SEGMENT`), because fixture repos have no `.gitignore`.
- Ivan: the side_effects clone does not check `apply_patch`'s return code; `canonical` already applied the same patch successfully.
- Ivan: the gate bound `bound_s` is the side_effects command's deadline.

## 5: Add the coverage vet check to run_checks

- Tess: the default fixture behavior's `text` is the whole default `task_text`.
- Tess: mutant diffs are taken against the task commit, which equals template plus `canonical.patch` in these fixtures.
- Ivan: a `canonical.patch` that fails to apply in a coverage clone is recorded as that behavior's result, with `killed: false`.
- Orchestrator: `coverage` key order is not part of the contract; `vetting.json` is written with sorted keys, so tests compare ids as sets.

## 6: Refuse pre-check vettings, report both checks, document them

- Tess: the report-line tests call `report._vetting_lines` directly, because the shared vetted bundles cannot carry chosen strays or mutants.
- Tess and Ivan: survivor ids in the `coverage:` report line are listed in sorted order, joined by `, `, like stray paths.
- Ivan: `_vetting_lines` reads the new keys with `.get`, so an absent key and a null key render the same (no line).

## 7: [D1] skills/use-qwen/scripts/test_run_eval_vet_coverage.py (review cycle 1 rework)

- Orchestrator: the `accept-null-corrections` mutant returns `[]` for `None` (`list(corrections or ())`), so it no longer raises the `TypeError` the oracle never checks.

## 8: [D1] skills/use-qwen/scripts/eval_harness/vetting.py (review cycle 1 rework)

- Orchestrator: a mutant file that is missing (or is not a regular file) hashes as the SHA-256 of zero bytes, because the record contract requires 64 hex characters and the file has no bytes.
- Tess: a "middle" position was added to the first and last positions the brief named, against first-or-last shortcuts.
- Tess: the failed apply's `result` is pinned only as an int `rc` that is not 0.
