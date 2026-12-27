# Decision Audit Log: 00220-debrief-build-unchecked-turn-shapes-v1

PRD: `00220-debrief-build-unchecked-turn-shapes-v1.md`
Started: 2026-12-27T11:59:35Z
Completed: 2026-12-27T11:59:35Z
Autonomous: 2  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-27T11:59:35Z

**Decision**: The JSON read block stood twice, and two shape rules were not pinned by a test

**Choice**: fixed in 2649da80: one read_json helper and stricter tests

**Rationale**: found by the consensus, Eve and Bob lenses; small and inside the PRD's files

### [autonomous] 2026-12-27T11:59:35Z

**Decision**: parse.py writes transcript.json in the locale encoding, which build.py now refuses when it is not UTF-8

**Choice**: deferred as 00220-c1-1

**Rationale**: older than this PRD, and parse.py is not in its file list
