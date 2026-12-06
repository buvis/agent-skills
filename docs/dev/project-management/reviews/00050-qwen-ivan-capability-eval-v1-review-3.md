---
prd: docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md
review: 3
date: 2026-12-05
head_sha: 8b9ee521c34d58597d6a12f83d64953bed6f44a5
codex_thread_id: 01a245e4-72c9-75c3-8c3e-09445f56a245
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: f6d17964
  carl: a26faa48
---

# Review: 00050-qwen-ivan-capability-eval-v1 (cycle 3, incremental)

Diff range: `99b6e96e31a0b6b972c37cb9ff5e660f13f0f98f..8b9ee521c34d58597d6a12f83d64953bed6f44a5`

codex_rung_guard: not fired

## Review Summary

Reviewed: 10 completed tasks (incremental: rework tasks 9-10 since cycle 2)
PRDs checked: 00050-qwen-ivan-capability-eval-v1

### Agent Status

- Alice: ✅ Available (consensus lens, legacy engine)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, resumed cycle-2 thread, doubt lens D1-D5 + de-slop)
- Carl: ✅ Available (copilot backend, model `gemini-3.8-flash`)
- Eve: ⏸️ Disabled: `doubt_reviewer: codex` and no codex-implemented task, so the codex doubt-roster guard did not fire.

### Staging and scope notes

- `autopilot review-stage` staged cleanly: `errors: []`, `pack: ok`. Gate verdict `reused` from `last-verification.json` at a5fb498.
- The diff touches only Markdown, JSON and JSONL files (no code), so the Tests line is the docs-only form.
- Bob's prompt was rebuilt in the inlined shape (227 KB). His dispatch row's `prompt_bytes` measures the staged render, so it understates what codex received. The row was not reopened.
- **Consolidation (fail loud).** `consolidate_findings.py` ran, but suffix stripping merged three pairs of different findings: comparison.md:9 with :11, adjudication.md:3 with :148, adjudicated.jsonl:11 with :1. These rows were split by hand. R1 (comparison.md:9) stays a true Alice+Bob match; R2, R4 and R6 are the split-off Bob findings. All other rows are the script's output.
- No `[MECH]` lines (no test function touched; replay skipped). No cycle-2 checks file existed, so nothing was carried forward.
- **Bob's VERIFY bucket** names `sqlite3 :memory: "SELECT julianday(...) >= julianday(...)"`. This is an ad hoc query, not a project verification command. Not queued: command shape. It stays an ordinary finding (R4). No checks file was written for cycle 3.
- Carl ran `uv run pytest` and `braid --check` inside his lane; neither changed tracked files.
- The ledger auto-dismissed four Blake rows (listed below).

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/4] | 🟠 | The verdict line still reads "Qwen matched Sonnet on accepted work". This contradicts the new headline directly below it (Qwen 4 of 5, Sonnet 5 of 5) and the spec-text analysis (3 of 5 vs 4 of 5). Only the unadjudicated original counts (5 of 6 each) support "matched". Label the 5/6 tie as the original result and put the adjudicated counts in the lead. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:9 | 9 | ALICE, BOB |
| R2 | [1/4] | 🟡 | The report defines original acceptance as a passing gate plus a clean blind review. Both task 4 attempts meet that definition, which would give each engine 6/6. Use the protocol's `outcome == PASS` plus a clean review wherever the report defines acceptance. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:11 | 9 | BOB |
| R3 | [1/4] | ⚪ | The adjudication.md intro still calls the file an adjudication of "cycle-1 review findings", but it now holds cycle-2 entries. The cycle-2 cutoff finding (item 5 for 6-qwen-a1) sits below the "Atomic invariant" bullet and outside the numbered list, so it reads as part of that bullet. Fix: reword line 3 and move item 5 up under item 4. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:3 | 9 | ALICE |
| R4 | [1/4] | 🟠 | Sonnet's `julianday()` guard can treat a claim just older than the cutoff as live when both timestamps round to the same millisecond. Check the quoted predicate with `sqlite3 :memory: "SELECT julianday('2026-11-30T12:00:00.000100Z') >= julianday('2026-11-30T12:00:00.000200Z');"`. A result of `1` blocks a claim already stale by 100 µs. Check the timestamp precision written and bound in `6-sonnet-a1/diff.patch` before counting task 6 as a successful rescue. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:148 | 9 | BOB |
| R5 | [1/4] | 🟠 | The headline is not the PRD's definition. The PRD defines accepted work as outcome PASS and `review_verdict` clean, with counts derived from per-attempt records. The headline instead uses a driver post-hoc adjudication: Qwen 4 of 5, Sonnet 5 of 5. It re-labels 6-qwen-a1 from clean to blocking and drops task 4 from the denominator. `audit.jsonl` still shows 5 of 6 accepted for each engine. The Qwen task-6 finding is real (I confirmed the diff takes over a claim at exactly `max_age`). But the blind reviewer found nothing wrong and the finding came in after the run, so the per-attempt records and the headline disagree. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudicated.jsonl:11 | 2 | BLAKE |
| R6 | [1/4] | ⚪ | Eight `source` references use literal heading text as a Markdown fragment. Use `#scoring-basis` for tasks 1, 2 and 5, and `#4-qwen-a1-and-4-sonnet-a1` for task 4 so readers can follow each row to its disposition. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudicated.jsonl:1 | 10 | BOB |
| R7 | [1/4] | 🟠 | PRD task 4 (opt-in-sudo-prime-banner) was vetted `ready`, then both engines hit `FAIL:stray-edit` and the task was disqualified after dispatch. Their `uv run` triggered `hatch_build.py`, which rewrote tracked frontend build files. The PRD requires disqualifying broken environments before dispatch ("Gate gap" and baseline-side-effect scenarios), and the success metric is six scored task pairs. The scored sample is five pairs, two of them multi-file. Comparison.md discloses this; it is still a spec miss. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:22 | 1 | BLAKE |
| R8 | [1/4] | 🟠 | `audit.jsonl` row 6-qwen-a1 keeps `verdict: "clean"` although its own evidence states the claimed 72 + 6 per-file split "is not shown by any tool result". The Phase 1 acceptance says claims must cite tool results or be marked unverified. Only the later `adjudicated.jsonl` flags it. The primary audit record therefore fails the acceptance rule. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:11 | 2 | BLAKE |
| R9 | [1/4] | 🟡 | Scope creep: an adjudication layer (`adjudication.md`, `adjudicated.jsonl`), a second "spec-text analysis" scoring against withheld `task_text`, a `behavior/` tree, `blind-map.json`, `server-continuity.txt` and `dispatch-references.json` are all outside the PRD's bundle layout and scoring definition. The extra analysis is honest, but the PRD did not specify it. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:1 | general | BLAKE |
| R10 | [1/4] | 🟡 | Preflight records are thin for the "effective context/output limits and sampling/thinking settings" requirement. `run.json` has n_ctx and sampling only for Qwen, with no output limit. Nothing records Sonnet's effort. The `sonnet-run.sh` default is medium, but the harness argv passes no `--effort` and no record states it. `metadata_error` is `null` in `run.json` but "unavailable" in `report.md`. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/run.json:31 | 2 | BLAKE |
| R11 | [1/4] | 🟡 | The new scoring rule requires a candidate-visible requirement for every substantive finding. The frozen rubric also permits blocking an unsafe change or dead code a maintainer would reject. Limit the visibility rule to findings that impose a task behavior. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:516 | 9 | BOB |
| R12 | [1/4] | 🟡 | Both dispatch logs record two successful completions per cycle-2 reviewer. Bob's durations are 154 and 1037 seconds, and Carl's are 155 and 1038. Counting terminal rows doubles completions. Correcting the telemetry writer belongs to the autopilot plugin, outside this evidence-only PRD. | docs/dev/project-management/autopilot/ledger/dispatch-metrics.jsonl:3341 | general | BOB |
| R13 | [1/4] | ⚪ | The older assumptions entry for task 5 still says the adjudicated task 3 review verdict is "flagged". The headline now keeps task 3 `clean`, so that entry is stale. Fix: append a "superseded in cycle 2" note. | docs/dev/project-management/meta/assumptions.md:237 | 5 | ALICE |
| R14 | [1/4] | ⚪ | `read_anchors` is empty for tasks 1, 3, 5 and 6, so the briefs carry no symbol or line anchors ("Read-only anchors:" is blank) despite the PRD's "narrow tests and symbol/line anchors". Protocol.md records this as intentional. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/prompts/tdd.txt:20 | 1 | BLAKE |
| R15 | [1/4] | ⚪ | Several `review_findings` rows hold parser artifacts. Row 11 includes "No defect against the stated invariants:" as a finding. The row 6-sonnet verdict is clean even though three findings are listed, with no disposition in `audit.jsonl`. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:11 | 2 | BLAKE |
| R16 | [1/4] | ⚪ | Both dispatch logs already exceeded the 800-line limit before this append. Changing how the logs are split requires checking their consumers outside this PRD. | docs/dev/project-management/autopilot/dispatch-metrics.jsonl:3336 | general | BOB |

### Auto-dismissed (ledger)

- [BLAKE] 🟡 The tracked bundle is a sanitized subset, not the "copied here whole" evidence dir the PRD describes. (verify-copy.txt:1) - design decision: design doc 'Module placement' (allowlist export + private archive carries the whole bundle; verify exit 1 on the export is expected) and cycle-1 settled deferral of the same evidence-export point
- [BLAKE] 🟡 Task 6 qualification is weak; the oracle never races a stale reclaim or tests exact equality. (adjudication.md:157) - single-voice; already disclosed in adjudication.md
- [BLAKE] 🟡 The task-3 oracle does not test falsy or null `corrections` values. (comparison.md:215) - single-voice; already disclosed in comparison.md Limits of this sample; same call as cycle-1 R11
- [BLAKE] ⚪ Common preparation time was "not timed per step"; dispatch references from an uncommitted script; 0.9.0 to 0.10.0 not re-verified. (protocol.md:482) - single-voice; already disclosed in protocol.md

## Alice

Prior cycle-2 findings R2, R6, R7, R8, R9 and R15 verified fixed (comparison.md:199-206; adjudicated.jsonl 12 rows, counts match tables; 6-qwen-a1/diff.patch:55,58 vs 6-sonnet-a1/diff.patch:71; adjudication.md:7-11). Arithmetic recomputed from unrounded `engine_run.wall_s`: 1568.0 s, 689.2 s, 1642.2 s, 1901.9 s, ratios 2.28/2.38/2.76, all match. Ledger parses (28 entries).

- R1 (🟡 as filed) comparison.md:9 verdict line still says "matched"
- R3 (⚪) adjudication.md:3 intro and item-5 placement
- R13 (⚪) assumptions.md:237 stale "flagged" entry

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

Verified sound: calibration record, run.json against the spec command, identical per-task prompt hashes, all 12 attempts VALID, comparison.md totals against per-attempt records, registry and harness unchanged.

- R7 (🟠) task 4 disqualified after dispatch; five scored pairs
- R8 (🟠) audit.jsonl 6-qwen-a1 claim still `clean`
- R5 (🟠) headline uses post-hoc adjudication, not the PRD definition
- R9, R10 (🟡) scope creep; thin preflight records
- R14, R15 (⚪) empty read_anchors; parser artifacts in review_findings
- 4 rows auto-dismissed by the ledger (above)

B1: fail
B2: fail
B3: pass
B4: pass
B5: pass
B6: fail
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: fail
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

FIX: R1 (🟠 lead), R2, R11, R6. VERIFY: R4 (julianday ms precision; not queued, command shape). KNOWN: R12, R16 (out of PRD scope).

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: fail
R10: pass
R11: pass
R12: pass
R13: fail
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Backend copilot, model `gemini-3.8-flash`. Recomputed wall times and ratios, cross-checked audit.jsonl against adjudicated.jsonl (12 rows match), read both task-6 patches and the task-3/6 specs.

[CARL] ✅ No issues found

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

Verdict: 16 findings
Tests: none (docs-only)
