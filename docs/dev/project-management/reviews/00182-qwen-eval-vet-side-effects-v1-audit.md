# Decision Audit Log: 00182-qwen-eval-vet-side-effects-v1

PRD: `00182-qwen-eval-vet-side-effects-v1.md`
Started: 2026-12-10T21:20:13Z
Completed: 2026-12-10T21:20:13Z
Autonomous: 19  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: A mutant file missing from `mutants/` crashes `vet` with an uncaught FileNotFoundError at `mutant.read_bytes()`. The spec says the check must record a mutant that cannot be applied as `killed: false` with the failed apply result. `git apply` of a missing file would give exactly that, but the hash read runs before the record is built, so no `vetting.json` is written. The run loses the per-behavior record and the stderr `coverage check failed` line.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: The `accept-null-corrections` mutant still rejects `None` because it falls through to `list(None)` and raises `TypeError`. The test passes without exercising the oracle gap from PRD 00050.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R3: missing mutant file crashes vet (Alice wording)

**Choice**: merged into the R1 fix task

**Rationale**: same defect and line as R1; review-close refuses a task from a one-voice row; kept out of the ledger so a re-raise is not auto-dismissed if the fix fails

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R4: coverage hashes the patch file after apply and oracle run

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R5: side_effects check ignores the canonical patch apply result

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R6: mutants/ prefix check is lexical, symlinks can escape

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R7: stray-path test edits no oracle file and skips the rename-source rule

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R8: absent-or-null report test passes at base; legacy verify/render untested

**Choice**: discarded

**Rationale**: the test pins the PRD clause 'and nothing otherwise' and passes at base by design; sibling tests pin the positive cases and fail at base; recorded in the ledger; the verify/render half is single-voice and beyond the PRD test strategy

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R9: new test modules duplicate the spec payload fixtures

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R10: PRD 00182 assumptions replace the accumulated ledger

**Choice**: discarded

**Rationale**: by design: the work skill replaces meta/assumptions.md per plan; single-voice; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R11: test_vetting_lines_render_neither_new_line_without_the_keys passes at base

**Choice**: discarded

**Rationale**: the test pins the PRD clause 'and nothing otherwise' and passes at base by design; sibling tests pin the positive cases and fail at base; recorded in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R12: records.py requires coverage killed to equal is_valid_baseline(result)

**Choice**: discarded

**Rationale**: single-voice Medium or Low; recorded in the settled-decisions ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R1 (cycle 2): null mutant also accepts 0 and False

**Choice**: discarded

**Rationale**: single-voice Medium; confirmed but a test-fixture fidelity nit; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R2 (cycle 2): unreadable mutant patch raises PermissionError while hashing

**Choice**: discarded

**Rationale**: single-voice Medium; maintainer-owned bundle input, fails loud; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R3 (cycle 2): null-mutant fixture test passes at base

**Choice**: discarded

**Rationale**: single-voice plus mech-check; by design, the test checks a fixture; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R4 (cycle 2): PRD-named test symbols exist under longer names

**Choice**: discarded

**Rationale**: single-voice Low; every acceptance -k filter selects its test; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R5 (cycle 2): missing mutant file hashes as empty bytes

**Choice**: discarded

**Rationale**: single-voice Low; deliberate cycle-1 rework choice; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R6 (cycle 2): records.py killed must equal is_valid_baseline

**Choice**: discarded

**Rationale**: settled re-raise of cycle-1 R12; in the ledger

### [autonomous] 2026-12-10T21:20:13Z

**Decision**: R7 (cycle 2): dispatch log holds duplicate completions

**Choice**: discarded

**Rationale**: single-voice Low; autopilot telemetry, outside PRD scope; in the ledger
