# Decision Audit Log: 00200-brush-remote-and-integrity-facts-v1

PRD: `00200-brush-remote-and-integrity-facts-v1.md`
Started: 2026-12-18T07:40:35Z
Completed: 2026-12-18T07:40:35Z
Autonomous: 0  |  Deferred: 8  |  Doubts: 0

### [deferred] 2026-12-18T07:40:35Z

**Decision**: A tag named `origin/master` makes Brush list the default branch as merged.

**Choice**: deferred

**Rationale**: Reproduced after rework. Derive branch names from full refs and test that the default and HEAD stay hidden.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: Brush lists stale remote branches when no `origin` is configured.

**Choice**: deferred

**Rationale**: Reproduced with retained tracking refs. Check the configured remotes before listing branches.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: A pipe in a branch or tag name can make the entire fact null.

**Choice**: deferred

**Rationale**: Use a NUL separator and test both kinds of ref.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: The 200-branch limit applies after all ancestry checks.

**Choice**: deferred

**Rationale**: Stop after 200 eligible refs and test the number of probes.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: The integrity guard needs distinct guidance for fast mode and a timeout.

**Choice**: deferred

**Rationale**: Test the timeout and distinguish an absent key from a null result.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: Some Git and scanner paths lack tests.

**Choice**: deferred

**Rationale**: Cover base selection, tag lookup errors, peeled tags, output limits, report cleanup and `--exit-code 0`.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: The dependency lists omit optional gitleaks.

**Choice**: deferred

**Rationale**: Document the tool, check an empty report with gitleaks 8.19 or later and clarify the order of secret findings.

### [deferred] 2026-12-18T07:40:35Z

**Decision**: The Windows changes have only had code review.

**Choice**: deferred

**Rationale**: Run the Windows CI job and verify the intended skips.
