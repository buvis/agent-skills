---
prd: docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md
review: 5
date: 2026-12-06
head_sha: 930db9434c51db8712f0b4b1bc31fe3f39a9408c
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
---

# Review: 00050-qwen-ivan-capability-eval-v1 (cycle 5, incremental, standalone)

Diff range: `b10fe12258010981e4f53428bdc747a84be05ceb..930db9434c51db8712f0b4b1bc31fe3f39a9408c`

codex_rung_guard: not fired

## Review Summary

Reviewed: standalone run, no `state.json`, so no task store (`--tasks-json []`).
PRDs checked: 00050-qwen-ivan-capability-eval-v1

### Agent Status

- Alice: ✅ Available. Native Claude Code Task subagent `autopilot:alice`, model `claude-sonnet-5-5`, effort high, legacy consensus engine.
- Blake: ✅ Available. Native Claude Code Task subagent `autopilot:blake`, model `claude-sonnet-5-5`, effort high, blind lens, PRD-only.
- Bob: ✅ Available through the Claude fallback. `codex-run.sh` exited 3 (`refusing nested dispatch (already inside a CLI agent)`: this shell carries `CODEX_SESSION_ID` or `COPILOT_CLI`). The guard was kept. Fallback backend: native Task subagent `autopilot:worker-opus`, model `opus` (Opus 5.5), effort high, same assembled doubt prompt with a Read-tool instruction. No codex thread this cycle, so `codex_thread_id` is omitted. Model-family diversity for the doubt lens was NOT preserved this cycle (no OpenAI voice).
- Carl: ❌ Not run. `gemini-run.sh` exited 3 (same nested-dispatch guard refusal). A dispatch-guard refusal, not exit 4, so no permanent-unavailability latch. No Gemini voice this cycle.
- Eve: ⏸️ Disabled: `doubt_reviewer` absent (codex default) and no `state.json`, so the codex doubt-roster guard cannot fire.

### Staging and scope notes

- `review-stage` (standalone) staged cleanly: `errors: []`, `pack: ok`, gate verdict `stale`, suite ran this cycle (495 s).
- Dispatch rows: none opened. Both CLI runners refused the launch before invoking a model.
- The range includes non-00050 commits (copy-rich-text help fix, purge-devtmp regex fix, a vite-plugin-svelte bump, autopilot state chores).
- Consolidation: `consolidate_findings.py` with `--ledger ... --ledger-dismiss BLAKE`.
- Mechanical checks: no tautological-test findings. Fail-first replay ran ten changed cases. Four failed at base (three purge-devtmp regressions and the copy-rich-text help test). Six passed at base and preserve existing purge-devtmp behavior. R8 records the replay finding.

### Raw evidence paths

- Context: `docs/dev/tmp/review-context-00050c5.md`
- Diff: `docs/dev/tmp/review-diff-00050c5.diff`
- PRD + design: `docs/dev/tmp/review-prd-00050c5.md`
- Tasks: `docs/dev/tmp/review-tasks-00050c5.json`, `docs/dev/tmp/review-tasks-00050c5.md`
- Pack: `docs/dev/tmp/engram-pack-00050c5.md`
- Gate log: `docs/dev/tmp/gate-00050c5.log`
- Prompts: `docs/dev/tmp/{alice,blake,bob,carl}-prompt-00050c5.md` (Bob's is the inlined build)
- Outputs: `docs/dev/tmp/{alice,blake,bob}-output-00050c5.txt`

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [1/3] | 🟠 | Phase 0 requires six valid tasks and explicitly bars completion if the run falls short. Task 4 had a broken environment, tasks 3 and 6 had gate gaps, and the run scored five pairs. The PRD still marks all four tasks complete. | docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md:218 | 1 | BLAKE |
| R2 | [1/3] | 🟡 | Bundle adds layers the PRD did not specify (adjudication, spec-text analysis, behavior/ from scratch scripts, extra sidecars); PRD says counted results come from the harness | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/behavior/6-reclaim-stale-doc-claims-canonical.txt | general | BLAKE |
| R3 | [1/3] | 🟡 | Four of six task specs have empty `read_anchors`; anchor requirement thinly met | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/spec.json:21 | 1 | BLAKE |
| R4 | [1/3] | 🟡 | Sealed task-6 canonical patch breaks the "check-and-insert stays atomic" invariant; vet passed it (disclosed) | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/canonical.patch:78 | 1 | BLAKE |
| R5 | [1/3] | 🟡 | New next step claims task_text-to-oracle mapping "would have caught" the task 3/6 gate gaps; that mapping already ran and passed. Gaps were value classes, an entry point, and a concurrency invariant | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:256 | general | BOB |
| R6 | [1/3] | 🟡 | 58c6b4a deleted triage stubs 00195-00199; ledger still names 00197-00199 as owners of the R2-R4 deferrals; no backlog PRD tracks the vet hardening or rerun | docs/dev/project-management/reviews/00050-qwen-ivan-capability-eval-v1-ledger.json:328 | general | BOB |
| R7 | [1/3] | ⚪ | `PRD_NUM` left boundary misses NFD accents (`café00123` with a combining mark still matches) | skills/purge-devtmp/scripts/purge_devtmp.py:18 | general | ALICE |
| R8 | [1/3] | 🟡 | Six purge-devtmp cases already pass at base. Four cover existing live-linked names and two cover existing stale paths within the group labelled "Regression". The three new purge-devtmp cases fail at base. | skills/purge-devtmp/scripts/test_purge_devtmp.py:91 | general | ALICE, mech-check |
| R9 | [1/3] | ⚪ | Verified and fine: calibration record, effort, bounds, twelve attempts, PRD figures, unchanged registry, honest verdict | docs/dev/project-management/audit-results/qwen-ivan-calibration/protocol.md:1 | general | BLAKE |
| R10 | [1/3] | ⚪ | Superseded note does not state task 3's actual disposition (clean in headline, blocking only in spec-text analysis) | docs/dev/project-management/meta/assumptions.md:239 | 5 | BOB |
| R11 | [1/3] | ⚪ | PRD stalled at rework_cap 4, was reworked outside the loop and moved back to wip/; no recorded human authorization to lift the stall | docs/dev/project-management/autopilot/deferred/202610271200-deferred.json:1463 | general | BOB |
| R12 | [1/3] | ⚪ | Range includes non-00050 changes (copy-rich-text help fix, vite-plugin-svelte bump) | skills/copy-rich-text/scripts/copy_rich.py:666 | general | BOB |

### Auto-dismissed (ledger)

- [BLAKE] 🟠 Gate-gap tasks 3 and 6 sealed and scored (comparison.md:30): single-voice; already disclosed in comparison.md Limits of this sample; same call as cycle-1 R11
- [BLAKE] 🟠 Task 4 broken environment, five scored pairs (adjudication.md:82): single-voice
- [BLAKE] 🟠 audit.jsonl row 11 stays clean while headline is 4/5 (audit.jsonl:11): single-voice; audit.jsonl is a harness record this PRD must not edit (cycle-2 decision), and R8's fix discloses the same gap in prose
- [BLAKE] 🟡 Blind review on opus did not separate engines (comparison.md:226): single-voice; already disclosed in comparison.md Limits of this sample; same call as cycle-1 R11

### Prior-cycle findings

Alice and Bob both report cycle-4 R1, R5-R8 and R10 resolved (R10 partly, see R10 above); R2-R4 and R9 stay settled deferrals.

### Closeout decision

- R1 remains open. The cycle-4 decisions settle how the report discloses the failed qualification. The Phase 0 clause separately governs whether the PRD can move to done. At the rework cap, that move requires an explicit waiver of the completion criterion or new qualifying evidence.
- R6 has a follow-up on `feature/qwen-eval-followup-prds` at `8032782`. PRD 00182 covers vetting changes and PRD 00183 covers the rerun. The references to deleted stubs in the historical ledger still stand as written.
- R11 concerns the prior loop stall. The handoff authorized this standalone review, which created no loop state or tasks.

### Dispositions (closeout session, 2026-12-06)

- R1: waived. The operator explicitly waived the Phase 0 completion rule for an archival closure. The PRD records the closure as inconclusive with Phase 0 unmet and moves to `done/`.
- R2-R4: no change. They concern the sealed bundle and task specs, which stay intact by the settled decision. R4 repeats a disclosed cycle-4 deferral. PRD 00183 owns the qualifying rerun with fresh specs.
- R5: fixed in `fd58f69`. The next step now says the `task_text`-to-oracle mapping ran and passed, and names the three gap kinds (value class, entry point, concurrency invariant) that PRD 00182 must check.
- R6: no change. The historical ledger keeps its references to the deleted stubs. PRDs 00182 (vetting) and 00183 (rerun) on `feature/qwen-eval-followup-prds` at `8032782` own the work.
- R7: fixed in `fd58f69`. `classify()` normalizes the path to NFC before matching. A decomposed-accent case failed before the fix and passes after it.
- R8: fixed in `fd58f69`. The two cases that already passed at base moved to a separate compatibility test.
- R9: no action (all-clear).
- R10: fixed in `fd58f69`. The superseded note states task 3's final disposition.
- R11: resolved by the operator's R1 waiver, which authorizes this closure outside the loop.
- R12: no action. The out-of-scope commits are reviewed and stay in the range.

## Alice

See `docs/dev/tmp/alice-output-00050c5.txt`. Two ⚪ findings (R7, R8). R1-R4, R6-R13: pass.

## Blake

See `docs/dev/tmp/blake-output-00050c5.txt`. Eight findings plus one all-clear line; four auto-dismissed by the ledger. B1: fail, B6: fail, B15: fail; all other B rules pass.

## Bob

Claude fallback (Opus 5.5). See `docs/dev/tmp/bob-output-00050c5.txt`. Five findings (R5, R6, R10, R11, R12). R9: fail; all other R rules pass.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Standalone run: no findings were written as tasks. They are reported here and to the user only.

Verdict: 12 findings
Tests: 5078 passed, 0 failed, 12 skipped (suite run this cycle)
