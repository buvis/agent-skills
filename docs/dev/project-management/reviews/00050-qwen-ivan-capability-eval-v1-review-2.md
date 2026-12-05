---
prd: docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md
review: 2
date: 2026-12-05
head_sha: 99b6e96e31a0b6b972c37cb9ff5e660f13f0f98f
codex_thread_id: 01a245e4-72c9-75c3-8c3e-09445f56a245
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: 5db9625c
  carl: 3b3d5468
---

# Review: 00050-qwen-ivan-capability-eval-v1 (cycle 2, incremental)

Diff range: `eee7c710c834d583ab7a921b078f53aa28cce962..99b6e96e31a0b6b972c37cb9ff5e660f13f0f98f`

codex_rung_guard: not fired

## Review Summary

Reviewed: 8 completed tasks (incremental: rework tasks 5-8 since cycle 1)
PRDs checked: 00050-qwen-ivan-capability-eval-v1

### Agent Status

- Alice: ✅ Available (consensus lens, legacy engine)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, resumed cycle-1 thread, doubt lens D1-D5 + de-slop)
- Carl: ✅ Available (copilot backend, model `gemini-3.8-flash`, 22.86 AI credits)
- Eve: ⏸️ Disabled: `doubt_reviewer: codex` and no codex-implemented task, so the codex doubt-roster guard did not fire.

### Staging and scope notes

- `autopilot review-stage` staged cleanly: `errors: []`, `pack: ok`. Gate verdict `reused` from `last-verification.json` at d6fba5a.
- The diff touches only Markdown, JSON and JSONL files (no code), so the Tests line is the docs-only form.
- Bob's prompt was rebuilt in the inlined shape (208 KB: pack, context, full 52 KB incremental diff, persona). Bob's dispatch row's `prompt_bytes` measures the staged render, so it understates what codex received. The row was not reopened.
- **Consolidation (fail loud).** `consolidate_findings.py` ran, but it merged four different `comparison.md` findings into one row after suffix stripping (689.2 rounding at :132, the n = 6 Limits text at :169, the blind-reviewer disclosure at :173, and the 614.6 subtotal at :122). These are separate defects, so that row was split by hand into R1-R4 below, each with its own finder. All other rows are the script's output.
- No `[MECH]` lines this cycle (no test function touched). No cycle-1 verification-check queue existed, so nothing was carried forward. Bob's VERIFY bucket is empty, so no checks file was written for cycle 2.
- The ledger auto-dismissed no Blake row. R11 (dangling evidence references) and part of R12 (`ivan_*.py` scratch scripts) restate cycle-1 settled deferrals; the decision gate decides that match.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/4] | ⚪ | The Sonnet figure `759.5 - 70.2` is shown as 689.2, but it computes to 689.3. The rounding note at `comparison.md:138` covers only the 1996.3 sum, so this row's arithmetic does not trace. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:132 | 6 | ALICE |
| R2 | [1/4] | ⚪ | The Limits section still says "n = 6 tasks" and "one task is 17 percentage points". The adjudicated comparison is n = 5, where one task is 20 points. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:169 | 6 | ALICE |
| R3 | [1/4] | 🟡 | The blind reviewer is Opus (same model family as Sonnet) with no tools, and judged all 12 attempts "clean" in 4.6 to 20 s each. It passed the task 3 patches that adjudication later rejected. comparison.md discloses this, but "accepted work" is nearly the same as raw gate PASS here. The review-effort figures add little. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:173 | 2 | BLAKE |
| R4 | [1/4] | 🟡 | The Task 3 rescue subtotal sums rounded inputs and reports 614.6 s. The recorded values sum to 614.5372369 s, which rounds to 614.5 s. Calculate from the original values and round once at display time. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:122 | 6 | BOB |
| R5 | [1/4] | 🟠 | The committed bundle is not the whole harness evidence dir the PRD requires ("copied here whole"). It is a privacy-filtered subset, and `verify` on it exits 1 (template missing x6, digest drift x12). The PRD's "retain full events as evidence" and "full traces" are not met in the repo. session.jsonl, pi-sessions, templates and clones sit only in a private tarball at ~/.local/state/agent-evidence/00050/ivan-20261130.tar.gz. The sha256 is recorded but nothing in the repo can be re-verified from the repo alone. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/verify-copy.txt:1 | 1 | BLAKE |
| R6 | [1/4] | 🟠 | The adjudicated results are not in the per-attempt audit rows, so the source records contradict the headline numbers. audit.jsonl still says review_verdict "clean" for 3-qwen-a1 and 3-sonnet-a1, but adjudication.md and comparison.md flip both to "flagged / not accepted" (substantive spec miss on malformed `corrections`). audit.jsonl:11 still says claim "clean" for 6-qwen-a1 although adjudication.md flags it as unbacked. The PRD says counts derive from per-attempt records, and the audit-row schema should hold review_verdict and review_findings. The "4 of 5" adjudicated accepted count exists only in prose. audit-queue.md also still lists every attempt as "clean". | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:5 | 2 | BLAKE |
| R7 | [1/4] | 🟠 | The success metric "six fresh tasks, both engines" ends with five scored task pairs. Task 4 was disqualified after dispatch (stray edits from the build hook of the repo's `hatch_build.py` under `uv run`). The PRD wants broken environments disqualified before dispatch, and `vet` passed the task. The raw FAIL records are kept, which is honest. However, the adjudicated comparison rests on n=5 (2 multi-file), and the rescue path was exercised on no valid task. The only task where Qwen failed adjudication (task 3) has Sonnet failing too. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:48 | general | BLAKE |
| R8 | [1/4] | 🟠 | The rework still accepts `6-qwen-a1` after checking that its SQL is atomic. The patch also permits takeover at exact equality through `claimed_at <= cutoff`, while the sealed spec says a claim of exactly `max_age` is live. Record the cutoff finding and recompute accepted-work and rescue totals. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:88 | 5 | BOB |
| R9 | [1/4] | 🟠 | Task 3’s new blocking decisions cite `task_text`, which the sealed TDD brief withheld. The adjudication also says the oracle never exercised the rejected values. Cite a candidate-visible requirement that establishes those cases, or record the coverage gap and present the stricter score as a separate analysis. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:20 | 5 | BOB |
| R10 | [1/4] | 🟡 | The task 6 canonical patch breaks the spec's own atomic-claim invariant, and the oracle never races the stale-reclaim path. The task was sealed "ready" anyway, so "intended behavior has an independent acceptance check" is not fully met for that invariant. Both candidates are scored "accepted" on atomicity by reading only. adjudication.md records this and defers the fix, so it is disclosed and not hidden. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:111 | 1 | BLAKE |
| R11 | [1/4] | 🟡 | protocol.md and comparison.md cite files that are not in the committed bundle: orchestrator-notes.md, models-before.json and models-after.json. Parts of the Task 4 stray-edit explanation and the server-continuity evidence cannot be checked from the repo. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:47 | 1 | BLAKE |
| R12 | [1/4] | 🟡 | The harness did not produce the per-test evidence. behavior/*.txt and the task-sourcing tables come from hand-written scratch scripts in docs/dev/tmp (ivan_behavior.py, ivan_checks.py and others), which are uncommitted. The PRD says all snapshots and measurements come from the harness. The directory also adds files outside the specified layout (adjudication.md, behavior/, server-continuity.txt, blind-map.json, verify-*.txt, dispatch-references.json). | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:105 | 1 | BLAKE |
| R13 | [1/4] | 🟡 | The task 3 oracle did not test falsy or null `corrections` values (false, 0, "", {}, null). Both engines passed the gate while violating the spec text. Only the blind review plus a post-hoc adjudication caught it. The PRD requires that "every intended implementation behavior has an independent acceptance check". The accepted count depends on a manual re-judgement, and the spec-vs-oracle gap should have been found at vet time. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:17 | 1 | BLAKE |
| R14 | [1/4] | 🟡 | The Task 4 adjudication gives the revised accepted status but omits the claim and review verdict dispositions for both attempts. State whether each verdict carries forward so readers can distinguish disqualification from a verdict change. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:46 | 7 | BOB |
| R15 | [1/4] | ⚪ | The adjudicated review verdict "flagged" is not a valid `review_verdict` value (clean, blocking or unverifiable). Use "blocking", or state the mapping. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:55 | 5 | ALICE |
| R16 | [1/4] | ⚪ | Two atomic-statement line cites are imprecise, as the assumptions ledger admits (it says they came from the brief). Qwen's single statement spans `6-qwen-a1/diff.patch:46-63`. The cited 48-52 omits the `ON CONFLICT ... WHERE claimed_at <= ?` clause that makes the reclaim atomic. Sonnet's two statements span `6-sonnet-a1/diff.patch:52-60` and `:63-76`. The cited 54-69 cuts the second statement short. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/adjudication.md:144 | 8 | ALICE |
| R17 | [1/4] | ⚪ | `protocol.md` "Scoring rules" does not mention the adjudication layer. `comparison.md` now reports an adjudicated accepted count that the protocol's definition of accepted work does not cover. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:513 | 6 | ALICE |
| R18 | [1/4] | ⚪ | Calibration used autopilot 0.9.0 dispatch references and the scored run used 0.10.0. The protocol says "NOT re-verified in Phase 0" because the 0.9.0 cache is gone. The effort-level choice therefore rests on a slightly different brief. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:482 | 1 | BLAKE |
| R19 | [1/4] | ⚪ | The "Common preparation" cost is stated as "not timed per step", so the PRD's requirement to separate preparation overhead is met only qualitatively. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:158 | 3 | BLAKE |

## Alice

Consensus lens, legacy engine, incremental. She confirmed cycle-1 R1-R7 are resolved: raw gate PASS now reads 6/3/6 beside a separate Outcome PASS column (all 12 gate rc 0); task 6 review findings each have a reasoned disposition; the 6-qwen-a1 claim is adjudicated to flagged; protocol.md points at run.json for `server.build_info`; task 4 is disqualified with raw FAIL kept and denominators side by side; the task 6 canonical race is recorded as evidence; the task 3 `corrections` gap is recorded with gate results untouched. She recomputed the rescue arithmetic (2255.9, 2.97, 2.65). Five ⚪ findings: R1, R2, R15, R16, R17.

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

## Blake

Blind lens, PRD-only prompt. Ten findings (3 🟠, 5 🟡, 2 ⚪): R3, R5, R6, R7, R10, R11, R12, R13, R18, R19. He verified the harness `run` flags against the PRD command, byte-identical prompts for tasks 1, 4 and 6, all 12 attempts VALID with `oracle_intact` true, the recomputed wall times, rescue totals, token sums and review effort, the unchanged model registry, and PRDs 00049, 00051 and 00052 in done/.

B1: fail
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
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

Doubt lens (codex, inlined static prompt, resumed cycle-1 thread) with the de-slop pass. FIX: R8, R9, R4, R14. VERIFY: none. KNOWN: none.

R1: fail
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
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Copilot backend, model `gemini-3.8-flash` (from the runner's stderr), exit 0. He read the incremental diff and the comparison, validated the touched JSON and JSONL files, and reported no issues.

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

Verdict: 19 findings
Tests: none (docs-only)
