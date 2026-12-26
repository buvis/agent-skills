---
design: skip
default_model: sonnet
model_tier_rationale: Test-infrastructure change with exact hook, marker, flag and CI text; every check is a named test or a collect-only command that fails loudly.
---
# use-qwen tests take 348 s of the 457 s full suite

Source: agoge run 2026-12-06, finding 29 of 34 (LOW, verified, lane peggy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option B on 2026-12-10.

## Problem

One skill's tests take 76% of the suite's time, and the slowest single cases
are real-clock hang and timeout cases: an engine that hangs until its bound
kills it, a command that sleeps past its bound, or a child held for an
escalation window. Every local `uv run pytest` and every autopilot gate run
(`uv run python scripts/gate.py`) waits for them, about 6 minutes per run, and
the wait grows as tests are added.

Not every second of it is a hang. The re-measure under Test Strategy shows the
largest single costs are module-scoped fixture setups that vet a bundle once per
module (9 to 32 s each, attributed to a module's first test). Option B does not
touch those. It removes the real-clock waits only: about 80 s of call time in a
636 s use-qwen run on a loaded machine, roughly 13%.

## Solution

A `slow` marker, deselected by default, and an explicit flag that CI passes.

1. **Register the marker.** `pyproject.toml` `[tool.pytest.ini_options]` gains
   `markers = ["slow: real-clock hang or timeout case; deselected unless --run-slow is given (CI passes it)"]`.
   `--strict-markers` stays in `addopts`, so a misspelt marker still fails
   collection. `addopts` gains nothing else.
2. **Deselect by default.** The repository-root `conftest.py` gains two hooks:
   - `pytest_addoption` registers `--run-slow` (`action="store_true"`, help
     "also run tests marked slow (real-clock hang and timeout cases); CI always
     passes it").
   - `pytest_collection_modifyitems` returns at once when `--run-slow` is set.
     Otherwise it moves every item whose `get_closest_marker("slow")` is set out
     of `items` and reports them through pytest's own pytest_deselected hook
     (called on config.hook), so pytest's summary line says "N deselected".
3. **Mark the cases** listed under Test Strategy, with `@pytest.mark.slow` on a
   function or `pytest.param(..., marks=pytest.mark.slow)` on one parametrize
   value. Every test that reads the `hang`, `gatetimeout` or `basetimeout`
   round is marked, the non-parametrized ones included: the module-scoped
   `rounds` fixture builds a round on its first use, so one unmarked reader
   would still pay for the whole round. In `test_run_eval_harness.py` the three
   `run_id` parametrizations build their value list from `ROUNDS`, wrapping
   those three ids in pytest.param with the marker.
4. **CI runs them.** Both `Run the suite` steps in `.github/workflows/ci.yml`
   pass the flag: `uv run --python ${{ matrix.python-version }} pytest --run-slow`
   in the `test` job and `uv run --python 3.13 pytest -ra --run-slow` in the
   `windows` job. The other jobs run named paths that hold no slow test.
5. **The autopilot gate excludes them.** `scripts/gate.py` is not changed. It
   hands its own arguments to pytest, so `uv run python scripts/gate.py`
   deselects the slow cases and `uv run python scripts/gate.py --run-slow` runs
   them. Why exclude: the gate runs after every autopilot task, which is where
   the 6-minute wait repeats, and CI runs the slow cases on every push to master
   and every pull request, on three lanes (ubuntu 3.10, ubuntu 3.13, Windows).
   The gate's `PASS n FAIL n SKIP n EXIT n` line does not count deselected
   tests; pytest's own summary line, which the gate echoes above it, does.
6. **Say so where agents look.** The `Before committing` section of `AGENTS.md`
   gains: "Tests marked `slow` (real-clock hang and timeout cases) are
   deselected unless you pass `--run-slow`; CI passes it on every lane. Add
   `--run-slow` to `uv run pytest` or `scripts/gate.py` when a change touches
   process bounds, kills or timeouts under `skills/use-qwen/scripts/eval_harness/`."

Why a flag and not `addopts = "--strict-markers -m 'not slow'"`:
`tests/test_ci_workflow.py` refuses any `-m` on the Windows suite command
(`test_windows_job_runs_the_whole_python_suite`, through `FILTER_FLAGS`), so CI
could not opt back in with `-m` without weakening that pin. `--run-slow` widens
the run, and the pin accepts it unchanged (checked below).

## Requirements

### Must have
- `uv run pytest skills/use-qwen/scripts/test_run_eval_harness_outcomes.py --collect-only -q` lists no slow case and its summary says "deselected"; with `--run-slow` it lists `test_two_hanging_engines_share_one_bound_and_leave_no_survivors` and deselects nothing.
- `uv run pytest skills/use-qwen --collect-only -q --run-slow -m slow` lists exactly the node ids named under Test Strategy, and without `--run-slow` the same command collects none of them.
- Both `Run the suite` steps in `.github/workflows/ci.yml` carry `--run-slow`, and `tests/test_ci_workflow.py` fails if either loses it.
- Every existing test in `tests/test_ci_workflow.py` passes unchanged: the Windows command still carries no filter flag.
- `scripts/gate.py` is unchanged; `uv run python scripts/gate.py` ends with `EXIT 0`, and pytest's summary line above it names the deselected count.
- `AGENTS.md` carries the `--run-slow` sentence in its `Before committing` section.
- No `CHANGELOG.md` line: this is test infrastructure, not a user-visible change.

### Nice to have
- None.

## Implementation

### Module: slow marker and flag
- **Location**: `pyproject.toml`, `conftest.py`, `.github/workflows/ci.yml`, `AGENTS.md`, `tests/test_ci_workflow.py`, `tests/test_conftest_fixtures.py`, `skills/use-qwen/scripts/test_run_eval_harness_outcomes.py`, `skills/use-qwen/scripts/test_run_eval_harness.py`, `skills/use-qwen/scripts/test_report.py`, `skills/use-qwen/scripts/test_report_audit.py`, `skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`, `skills/use-qwen/scripts/test_run_eval_vet.py`, `skills/use-qwen/scripts/test_eval_engines.py`, `skills/use-qwen/scripts/test_eval_tree_containment.py`, `skills/use-qwen/scripts/test_eval_trees.py`, `skills/use-qwen/scripts/test_eval_harness_fake_engine.py`
- **Responsibility**: keep real-clock hang and timeout cases out of local runs and the autopilot gate, and in every CI suite run.
- **Exports**: the pytest option `--run-slow` and the marker `slow`.
- New symbols: `pytest_addoption`, `pytest_collection_modifyitems`, `test_ci_suite_steps_pass_run_slow`, `test_slow_marked_tests_are_deselected_without_run_slow`, `test_run_slow_collects_the_slow_marked_tests`
- **Risk**: a local blind spot for hang regressions. A change that breaks the runner's kill, escalation or timeout path, or the report's zero-valid-attempt rendering that only the `hang` round exercises, passes `uv run pytest` and the autopilot gate, and fails only in CI, after the push to master. The `AGENTS.md` sentence is the only local guard, and it works only if the agent reads it. A new real-clock test added without the marker grows the suite again, and nothing catches that.

### Dependencies
- slow marker and flag: No dependencies (foundation).

## Test Strategy

Three new tests bind the mechanism, not the timings:

- `test_ci_suite_steps_pass_run_slow` in `tests/test_ci_workflow.py`: the step
  named `Run the suite` in the `test` job and in the `windows` job each carry
  `--run-slow` among the shell tokens of their `run:` block.
- `test_slow_marked_tests_are_deselected_without_run_slow` and
  `test_run_slow_collects_the_slow_marked_tests` in
  `tests/test_conftest_fixtures.py`: each runs
  `[sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "skills/use-qwen/scripts/test_run_eval_harness_outcomes.py"]`
  from the repository root, the second with `--run-slow` appended. Without the
  flag, stdout must not contain `test_two_hanging_engines_share_one_bound_and_leave_no_survivors`
  and must contain "deselected". With it, stdout must contain that test and
  must not contain "deselected". Before the change the first fails (nothing is
  deselected) and the second fails (pytest exits 4 on the unknown option).

The cases to mark. Rule: the case waits for a real-clock bound to expire, an
escalation window, or a hanging engine, and its call took at least 1.5 s on
2026-12-10; or it reads the `hang`, `gatetimeout` or `basetimeout` round.

- `skills/use-qwen/scripts/test_run_eval_harness_outcomes.py`: `test_two_hanging_engines_share_one_bound_and_leave_no_survivors`, `test_every_stamp_is_read_from_the_clock_at_its_own_step`, `test_baseline_and_gate_timeouts_are_suspect`.
- `skills/use-qwen/scripts/test_run_eval_harness.py`: the `hang`, `gatetimeout` and `basetimeout` values of `test_every_record_of_a_completed_round_matches_its_contract`, `test_every_stamp_of_a_completed_round_is_a_live_clock_reading` and `test_every_round_probes_versions_once_and_never_the_server_without_qwen`.
- `skills/use-qwen/scripts/test_report.py`: the `hang` value of `test_render_writes_only_the_three_files_under_runs_run_id` and of `test_report_md_counts_match_an_independent_recount_of_the_attempt_records`, and `test_f_is_zero_with_no_audit_file_when_there_are_zero_valid_attempts`.
- `skills/use-qwen/scripts/test_report_audit.py`: the `hang` value of `test_count_tallies_every_engine_from_the_records_in_engine_order`, and `test_count_reports_f_as_zero_of_zero_when_no_attempt_is_valid`.
- `skills/use-qwen/scripts/test_run_eval_vet_side_effects.py`: `test_vet_fails_the_side_effects_check_when_the_command_times_out`.
- `skills/use-qwen/scripts/test_run_eval_vet.py`: `test_one_deadline_covers_the_ordered_warmup_list`.
- `skills/use-qwen/scripts/test_eval_engines.py`: `test_stops_a_hung_fake_run_at_the_bound_and_reaps_what_it_spawned`.
- `skills/use-qwen/scripts/test_eval_tree_containment.py`: `test_a_child_that_outlives_the_bound_is_killed_with_the_tree_on_every_platform`.
- `skills/use-qwen/scripts/test_eval_trees.py`: `test_the_group_kill_is_what_stops_the_heartbeat_a_parent_only_kill_does_not`, `test_a_sigterm_ignoring_child_is_killed_only_after_the_escalation_window`, `test_the_escalation_window_is_the_one_the_caller_asked_for`, `test_run_segments_bounds_the_whole_list_with_one_deadline`, `test_a_child_that_dies_on_sigterm_is_not_held_for_the_escalation_window`.
- `skills/use-qwen/scripts/test_eval_harness_fake_engine.py`: `test_hang_mode_keeps_its_child_beating_until_the_process_group_is_killed`.

Left unmarked on purpose: the warmup cases in `test_run_eval_vet.py` that pass
under their bound (they sleep but never time out), and cases under 1.5 s.

Finding evidence, verbatim:

```
`2767 passed, 1 skipped in 347.84s`. The top test took 9.49 s.
```

Re-measured on 2026-12-10 on a machine shared with other agent sessions, so the
totals run high. Full skill, `uv run pytest skills/use-qwen --durations=40 -q`:

```
3032 passed, 1 skipped in 635.61s (0:10:35)
16.23s setup    test_run_eval_harness_outcomes.py::test_tdd_pass_keeps_the_oracle_overlay_out_of_the_candidate_changes
15.08s setup    test_run_eval_cli.py::test_every_attempt_runs_its_baseline_then_the_shape_s_gates_in_order_and_no_other[description]
14.74s setup    test_report_audit.py::test_render_rejects_an_audit_row_naming_an_attempt_dir_that_does_not_exist
13.19s setup    test_report.py::test_render_writes_only_the_three_files_under_runs_run_id[hang]
11.32s call     test_run_eval_harness_outcomes.py::test_baseline_and_gate_timeouts_are_suspect
 9.87s call     test_run_eval_harness_outcomes.py::test_two_hanging_engines_share_one_bound_and_leave_no_survivors
 7.78s call     test_run_eval_harness.py::test_every_record_of_a_completed_round_matches_its_contract[hang]
 7.65s call     test_report.py::test_render_writes_only_the_three_files_under_runs_run_id[hang]
 7.24s call     test_report_audit.py::test_count_tallies_every_engine_from_the_records_in_engine_order[hang]
 7.14s call     test_run_eval_harness.py::test_every_record_of_a_completed_round_matches_its_contract[gatetimeout]
 4.70s call     test_run_eval_vet_side_effects.py::test_vet_fails_the_side_effects_check_when_the_command_times_out
```

The direct hang and bound cases, from a run filtered to them with
`--durations=0` (call times only):

```
4.17s  test_run_eval_harness.py::test_every_record_of_a_completed_round_matches_its_contract[basetimeout]
3.86s  test_eval_engines.py::test_stops_a_hung_fake_run_at_the_bound_and_reaps_what_it_spawned
3.85s  test_eval_tree_containment.py::test_a_child_that_outlives_the_bound_is_killed_with_the_tree_on_every_platform
3.58s  test_eval_trees.py::test_the_group_kill_is_what_stops_the_heartbeat_a_parent_only_kill_does_not
2.53s  test_eval_trees.py::test_a_sigterm_ignoring_child_is_killed_only_after_the_escalation_window
2.31s  test_run_eval_vet.py::test_one_deadline_covers_the_ordered_warmup_list
2.02s  test_eval_harness_fake_engine.py::test_hang_mode_keeps_its_child_beating_until_the_process_group_is_killed
1.77s  test_eval_trees.py::test_the_escalation_window_is_the_one_the_caller_asked_for
1.55s  test_eval_trees.py::test_run_segments_bounds_the_whole_list_with_one_deadline
1.53s  test_eval_trees.py::test_a_child_that_dies_on_sigterm_is_not_held_for_the_escalation_window
```

The CI pin accepts the flag and refuses a marker filter, checked against the
current `tests/test_ci_workflow.py`:

```
collection_narrowing('uv run --python 3.13 pytest -ra --run-slow')            -> []
collection_narrowing('uv run --python 3.13 pytest -ra -m "slow or not slow"')  -> ['-m', 'slow or not slow']
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_slow_marked_tests_are_deselected_without_run_slow` and `test_run_slow_collects_the_slow_marked_tests` to `tests/test_conftest_fixtures.py`; watch them fail - Acceptance: `uv run pytest tests/test_conftest_fixtures.py -k "run_slow"` fails on the unmodified code.
- [ ] Add `test_ci_suite_steps_pass_run_slow` to `tests/test_ci_workflow.py`; watch it fail - Acceptance: `uv run pytest tests/test_ci_workflow.py -k ci_suite_steps_pass_run_slow` fails on the unmodified code.
- [ ] Register the `slow` marker in `pyproject.toml` and add `pytest_addoption` and `pytest_collection_modifyitems` to the root `conftest.py` (depends on: the first task) - Acceptance: `uv run pytest scripts/test_gate.py --collect-only -q --run-slow` exits 0.
- [ ] Mark every case listed under Test Strategy (depends on: previous task) - Acceptance: `uv run pytest tests/test_conftest_fixtures.py -k "run_slow"` passes, and `uv run pytest skills/use-qwen --collect-only -q --run-slow -m slow` prints exactly the node ids listed under Test Strategy.
- [ ] Add `--run-slow` to both `Run the suite` steps in `.github/workflows/ci.yml` (depends on: the second task) - Acceptance: `uv run pytest tests/test_ci_workflow.py` passes.
- [ ] Add the `--run-slow` sentence to the `Before committing` section of `AGENTS.md` - Acceptance: `rg -n "run-slow" AGENTS.md` prints the sentence.

## Success Criteria

- `uv run pytest tests/test_ci_workflow.py tests/test_conftest_fixtures.py` passes.
- `uv run pytest skills/use-qwen --run-slow` passes, so every marked case still holds.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/use-qwen` passes.
- The project's full test gate, `uv run python scripts/gate.py`, ends with `EXIT 0`, and pytest's summary line above it reports the slow cases as deselected.
