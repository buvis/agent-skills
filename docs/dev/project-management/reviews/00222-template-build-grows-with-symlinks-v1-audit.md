# Decision Audit Log: 00222-template-build-grows-with-symlinks-v1

PRD: `00222-template-build-grows-with-symlinks-v1.md`
Started: 2026-12-28T16:56:35Z
Completed: 2026-12-28T16:56:35Z
Autonomous: 2  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-28T16:56:35Z

**Decision**: Cycle 1: R1 (fold counter also patches trees_names._fold) and R5 (chained links still walked hop by hop)

**Choice**: discarded

**Rationale**: R1: counting both names is deliberate and the 40 folds-per-member cap bounds dilution. R5: outside the PRD scope, predates this PRD, fails closed.

### [autonomous] 2026-12-28T16:56:35Z

**Decision**: The step-growth assertion accepts three zero counts. If the tracer matches no `eval_harness` frame, the step check passes on 0, 0, 0. Assert that each step count is positive before comparing growth.

**Choice**: auto-fixed

**Rationale**: fixed by review-close
