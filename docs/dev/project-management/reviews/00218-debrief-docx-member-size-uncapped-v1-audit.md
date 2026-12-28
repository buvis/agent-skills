# Decision Audit Log: 00218-debrief-docx-member-size-uncapped-v1

PRD: `00218-debrief-docx-member-size-uncapped-v1.md`
Started: 2026-12-27T10:47:50Z
Completed: 2026-12-27T10:47:50Z
Autonomous: 3  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-27T10:47:50Z

**Decision**: The DOCX size cap was bypassed by an understated zip directory size, and the PRD said it could not be

**Choice**: Fixed in the one rework round and corrected the PRD text

**Rationale**: Three lenses and the verifier measured it; the read is now bounded by the checked size

### [autonomous] 2026-12-27T10:47:50Z

**Decision**: An understated bzip2 or LZMA member still inflates in full on a Python whose zipfile does not bound those methods

**Choice**: Left as a known limit, written in the PRD

**Rationale**: The lane allows one rework; a DOCX uses stored or deflate, and Python 3.15.3 is bounded

### [autonomous] 2026-12-27T10:47:50Z

**Decision**: A corrupt deflate stream raises an uncaught zlib.error with a traceback

**Choice**: Not changed

**Rationale**: It was there before this PRD and is outside its scope
