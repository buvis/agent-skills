# Decision Audit Log: 00230-harden-eval-evidence-v1

PRD: `00230-harden-eval-evidence-v1.md`
Started: 2026-12-20T22:46:13Z
Completed: 2026-12-20T22:46:13Z
Autonomous: 9  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: design approach for PRD 00230

**Choice**: run.json schema 2 adds provider_url; separate server-samples.json (before/after) judged by pure records.server_continuity, rendered in report.md, shape-checked by verify; vet side_effects detects uv projects, refuses bypassing or missing candidate_cmd, runs uv sync before the candidate on the same clone, refuses failed setup

**Rationale**: keeps run.json write-once and old records valid; 2 design blockers fixed; 16 non-blockers/questions recorded in the design Review log; codex refused nested dispatch so dispatch 2 used the Claude fallback

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: sonnet-run.sh (Pat per-task review lane) exits 1: OAuth token refresh cannot save to the Keychain from a tool shell

**Choice**: ran Pat as a native Agent (autopilot:worker-opus wrapper, model sonnet) with the same rendered prompt; same for later tasks

**Rationale**: known setup-token limit of headless children; native wrapper keeps the Sonnet model and full Pat persona

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: task 3 adds an _admit refusal of three-key side_effects vettings, but vetting.py writes that form until task 5, so every run test would refuse its freshly vetted fixture between tasks 3 and 5

**Choice**: moved the _admit refusal and its test from task 3 to task 5 (task-set-body on both, attempt.py added to task 5 files)

**Rationale**: smallest reversible fix; the refusal lands in the same commit range that starts writing the five-key block

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: `_load_samples` catches only `ValueError`. An unreadable `server-samples.json` (for example `PermissionError` after `is_file()` passes) escapes as a traceback. The `report.py` docstring and the design both say a bad samples file must render `unverified`, never fail the render. Add `OSError` to the except clause.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: `render` marks a run with no qwen engine `unverified` when an invalid `server-samples.json` sits in its dir. Rule 1 of `server_continuity` says such a run is `not-applicable`. Only a hand-placed file triggers this, because the harness never writes one for a non-qwen run. Applying the invalid-file override only when a qwen engine is present would keep the two paths consistent.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: `_check_run_shape` checks that `started` exists but not that it is a string. `server_continuity` compares `before["taken"] < started`, so a hand-edited `run.json` with a non-string `started` makes the `render` of a schema 2 qwen run raise `TypeError`. Add a string check beside the other shape checks, or guard the comparison with `isinstance(started, str)`.

**Choice**: auto-fixed

**Rationale**: fixed by review-close

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: cycle 1: codex-run.sh and gemini-run.sh both exit 3 (nested-dispatch guard: session inherits CODEX_SESSION_ID)

**Choice**: Bob's exact doubt prompt ran as the Claude fallback (autopilot:worker-opus, model opus); Carl recorded unavailable, not latched; guard not bypassed

**Rationale**: skill step 5 routes exit 3 to the Claude fallback; unsetting the guard variable would defeat a recursion control; OpenAI and Gemini voices did not run this cycle

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: cycle 1 decision gate: R4 (2/3 low, candidate_refusal token scan)

**Choice**: discarded and ledgered; R5-R16 single-voice discarded and ledgered; R1-R3 swept as tasks 7-8

**Rationale**: R4 describes fail-closed behavior, not a defect; its merged project-level uv config note is Bob's KNOWN item; single-voice medium/low rows never become tasks (phase-review Classification)

### [autonomous] 2026-12-20T22:46:13Z

**Decision**: cycle 1 tail sweep tasks 7-8 ran in the micro lane

**Choice**: orchestrator wrote fail-first regression tests (seen failing) before each fix; Pat ran as native sonnet worker; no CHANGELOG edit; review-close added a phantom fable: lost lens

**Rationale**: user standing rule requires fail-first tests even where the micro lane skips Tess; fixes land in unreleased code already covered by the PRD's [Unreleased] entry; sonnet-run.sh cannot authenticate from a tool shell; fable lens is the known 0.10.0 review-close gotcha (Eve was never on the roster)
