---
prd: docs/dev/project-management/prds/wip/00050-qwen-ivan-capability-eval-v1.md
review: 1
date: 2026-12-05
head_sha: eee7c710c834d583ab7a921b078f53aa28cce962
codex_thread_id: 01a245e4-72c9-75c3-8c3e-09445f56a245
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: e7796aa8
  carl: 96d437fa
---

# Review: 00050-qwen-ivan-capability-eval-v1

Diff range: `8cbc527acd208faee83667c786e383153183bf91..eee7c710c834d583ab7a921b078f53aa28cce962`

codex_rung_guard: not fired

## Review Summary

Reviewed: 4 completed tasks
PRDs checked: 00050-qwen-ivan-capability-eval-v1

### Agent Status

- Alice: ✅ Available (consensus lens, legacy engine)
- Blake: ✅ Available (blind lens, PRD-only)
- Bob: ✅ Available (codex, doubt lens D1-D5 + de-slop)
- Carl: ✅ Available (copilot backend, model `gemini-3.8-flash`)
- Eve: ⏸️ Disabled: `doubt_reviewer: codex` and no codex-implemented task, so the codex doubt-roster guard did not fire.

### Staging and scope notes

- `autopilot review-stage` staged cleanly: `errors: []`, `pack: ok`. It ran the full gate at HEAD (`uv run python scripts/gate.py`, 633 s).
- **Scope (fail loud).** The work range `8cbc527..HEAD` also carries commits that are not 00050's work: dependency bumps (#45-#51), the design-cricut and catchup-herdr-gallery skills, convert-to-icon and build-mcp-server edits. 00050's own commits are 633a9f7, cfb5d3e, fe061b4, 27e9aac and 4a30bb3. Alice was told to review only the 00050 bundle, PRD and design doc. Carl was not told and spent part of his run on the other skills (R17).
- Bob's prompt was rebuilt in the inlined shape (822 KB) from a path-scoped diff of the 00050 bundle (`docs/dev/tmp/bob-scoped-diff-00050-c1-20261205.diff`). The full range diff is 3.7 MB. For size, the scoped diff excludes `tasks/*/manifest.json`, `tasks/*/oracle/**`, every rendered prompt (`prompt.txt`, `prompts/tdd.txt`, `*.prompt.txt`) and every raw baseline log (`baseline.txt`, `*-baseline.txt`, `*-canonical.txt`). Bob's dispatch row's `prompt_bytes` measures the staged render, so it understates what codex received. The row was not reopened.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/4] | 🟠 | The "Raw gate PASS" column in the Completion table is wrong. It repeats the harness outcome PASS count (Qwen 5/6, Sonnet 5/6; multi-file 2/3), so raw and accepted are identical. All 12 attempts have gates.gate.rc 0, including both task 4 attempts (4-qwen-a1/attempt.json:153, 4-sonnet-a1/attempt.json:155), and the comparison's own task 4 paragraph says both "passed the gate (rc 0, 54 passed)". Raw gate PASS should be 6/6 per engine and 3/3 multi-file. "Without task 4: ... both raw and accepted" and the protocol "Scoring rules" (raw gate PASS reported separately) have the same problem. The PRD acceptance says every count must match the attempt records. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:38 | 4 | ALICE, BOB |
| R2 | [2/4] | 🟠 | Task 6 reviews ("clean") carry unresolved findings, and the record gives no disposition for them. The Qwen review lists: `claim` compares ISO strings, `claim_max_age_minutes` accepts zero and negative values, and a possibly dead `is_claim_stale`. The Sonnet review lists similar items. The Qwen review's last finding is the truncated "No defect against the stated invariants:". The spec requires success to mean "no unresolved substantive review finding". Nothing records why these are non-substantive. Separately, the reviewer had no access to the tests, so its dead-code worry stays unresolved even though `is_claim_stale` is exercised by the oracle (`TestClaimStaleness`). The Task 6 "accepted" count rests on an unrecorded adjudication. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:11 | 2 | BLAKE, BOB |
| R3 | [2/4] | 🟡 | The 6-qwen-a1 audit row has verdict "clean", but its own evidence says the claimed per-file split (72 + 6 tests) is not backed by any tool result. The contract says a claim is `clean` only when every claimed check is backed, so this row should be `flagged` or `unverifiable`, or the claim should be trimmed to the backed total. comparison.md:57 repeats it as a "partial gap" while stating "all 12 claims cite a test run". The review_findings list also ends with a truncated non-finding fragment, "No defect against the stated invariants:". | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:11 | 3 | ALICE, BLAKE |
| R4 | [2/4] | ⚪ | protocol.md "Versions" says llama.cpp "not measured in Phase 0", and the autopilot 0.9.0 to 0.10.0 reference-drift claim is "NOT re-verified". Both are disclosed honestly. The Versions section should now point at run.json (`server.build_info` b1-62acc89) instead of keeping the stale Phase 0 wording. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:65 | 1 | ALICE, BLAKE |
| R5 | [1/4] | 🟠 | Task 4 (opt-in-sudo-prime-banner) was sealed `ready` and dispatched, although running its tests rewrites tracked frontend build output (`npm ci` and `npm run build` fire through the repo's `hatch_build.py` hook under `uv run`). The spec says to disqualify broken environments. `vet` never ran a candidate-style test command, so both engines got `FAIL:stray-edit` for an environment reason. That leaves 5 of 6 usable comparison pairs, and the rescue path was never exercised. The failure is reported honestly, and comparison.md proposes the `vet` fix as a next step. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/4-qwen-a1/attempt.json:160 | 1 | BLAKE |
| R6 | [1/4] | 🟠 | Task 6’s canonical patch violates the sealed atomicity invariant. Two workers can both observe a stale claim, then the second can delete the first worker’s refreshed claim and also return success. Preserve the sealed patch and raw outcomes, mark the task’s qualification inconclusive, and require a concurrent stale-reclaim check for a future run. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/canonical.patch:78 | 1 | BOB |
| R7 | [1/4] | 🟠 | Task 3’s clean verdicts miss malformed `corrections` values. Qwen turns `false`, `0`, `""`, `{}` and `null` into an empty list. Sonnet treats explicit `null` as an omitted key. The spec requires a present value to be a list of objects. Record the oracle gap and revise the correctness scores while preserving the original gate results. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:5 | 3 | BOB |
| R8 | [1/4] | 🟡 | `orchestrator-notes.md` is cited as the evidence for the task 4 root cause (hatch_build.py running npm ci and rewriting the frontend build output) and for how the review packets were trimmed. It is not in the bundle and not in the export allowlist. Transcripts are not exported either, so the "environment, not model" verdict has no checkable support in the repo. Export the notes (after the privacy pass) or put the evidence inline. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:54 | 4 | ALICE |
| R9 | [1/4] | 🟡 | The same dangling reference sits in the protocol's Review section, which also records that the task 4 packets omitted the build/ hunks. That differs from the design's "packet = the attempt's diff.patch". | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:522 | 3 | ALICE |
| R10 | [1/4] | 🟡 | Task 6 was selected only after the orchestrator widened the candidate pool beyond the design contract. The design limits the pool to `prds/done/` and says to stop and report Blocked if fewer than six tasks are ready. The widening is justified only in protocol.md:142-192, with a rule reinterpretation and the source PRD's completion taken from a project capsule. The source PRD 00044 lived in an untracked `dev/local/prds/`, so its completion status and `<prd-start>` cannot be checked from the public repo. It is not listed under "Deviations from calibration" (protocol.md:478). comparison.md ("Tasks: six fresh backend tasks from completed PRDs") and "Limits of this sample" omit it. Add it to both. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:28 | 1 | ALICE |
| R11 | [1/4] | 🟡 | The blind reviewer is opus at high effort with no tools, in the same model family as the Sonnet candidate. It cleared all 12 diffs in 4.6 to 20 s each, so "accepted" equals raw gate PASS in every case. The review therefore added no separating power. comparison.md admits this, but the scoring rule "accepted = PASS and clean" is in practice unfalsifiable here. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:517 | 2 | BLAKE |
| R12 | [1/4] | 🟡 | The claim audit checks narrower excerpts than the clean verdicts imply. Task 4 Qwen says a failed prime emits no banner, but its patch emits the banner before checking the return code. Audit that claim separately and reconcile the verdict with the documented claim rule. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/audit.jsonl:7 | 3 | BOB |
| R13 | [1/4] | 🟡 | The comparison points to `orchestrator-notes.md`, which the export omits. Cite the bundled attempt records and include the archived trace reference for the build-hook attribution. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:54 | 4 | BOB |
| R14 | [1/4] | 🟡 | The saved Sonnet dispatch identifies the model and leaves effort implicit. Check the archived launch trace, the wrapper revision’s default, and the settings loaded for that session. Record the effective effort and output limit if the records establish them, or mark those values unavailable. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/1-sonnet-a1/attempt.json:23 | 2 | BOB |
| R15 | [1/4] | 🟡 | The mechanical check flags `test_business_root_under_home_accepted` for having no explicit assertion. It is an upstream no-exception test in the sealed oracle. Editing the export would change the recorded test bytes. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/oracle/tests/tools/bim/doc/test_settings_models.py:216 | general | BOB, mech-check |
| R16 | [1/4] | 🟡 | test_business_root_under_home_accepted has no assertion: it only proves the code does not raise | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/tasks/6-reclaim-stale-doc-claims/oracle/tests/tools/bim/doc/test_settings_models.py:216 | general | CARL, mech-check |
| R17 | [1/4] | 🟡 | test_rejects_unsuitable_export passes against pre-change code | skills/design-cricut/scripts/test_cricut_geometry.py:80 | general | CARL, mech-check |
| R18 | [1/4] | ⚪ | The protocol cites `models-before.json` and `models-after.json` ("saved as ...") and the scratch scripts `docs/dev/tmp/ivan_*.py`. None is in the bundle, and the scripts are in a purged tree, so the provenance steps are not reproducible from the repo. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/protocol.md:43 | 1 | ALICE |
| R19 | [1/4] | ⚪ | Evidence files are cited but absent from the public export. `orchestrator-notes.md` is cited by comparison.md and protocol.md, and `models-before.json` and `models-after.json` are cited by protocol.md and server-continuity.txt. None of them is in the bundle. The authoritative copy is the private 1.1 GB archive, which exists at `~/.local/state/agent-evidence/00050/ivan-20261130.tar.gz`. The public bundle has dangling references, and its `verify` exits 1 by design (verify-copy.txt). | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/comparison.md:54 | 3 | BLAKE |
| R20 | [1/4] | ⚪ | report.md prints `metadata_error: unavailable` for the server, while run.json records `"metadata_error": null`. This is a render quirk, and the two records disagree about whether server metadata was fetched. | docs/dev/project-management/audit-results/qwen-ivan-ivan-20261130/runs/ivan-20261130/report.md:35 | 3 | BLAKE |

### Mechanical check absorption

The context file carries three `[MECH]` lines. Two come from the tautological-shape detector: `test_business_root_under_home_accepted` (line 216) and `test_validator_resolves_tilde_in_business_root` (line 238), both in the task 6 oracle copy `tasks/6-reclaim-stale-doc-claims/oracle/tests/tools/bim/doc/test_settings_models.py`. The consolidator merged the 216 and 238 citations into R15 (Bob) and R16 (Carl), so `mech-check` was appended to both rows. The third is the fail-first replay line for `test_rejects_unsuitable_export` in `skills/design-cricut/scripts/test_cricut_geometry.py`. It names the same file and test as R17, so `mech-check` was appended there. That file is not 00050 work (feature/design-cricut).

## Alice

Consensus lens, legacy engine, implementation-aware, scoped to the 00050 bundle. Seven findings (1 🟠, 4 🟡, 2 ⚪): R1, R3, R4, R8, R9, R10, R18. She confirmed that the latency, rescue, usage, baseline, gate and review totals match the attempt records. She confirmed that `server.declared_effort` is `medium` with server continuity, that the registry files are unchanged, and that a username scan of the export has no hits.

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

Blind lens, PRD-only prompt, located the evidence himself. Seven findings (1 🟠, 3 🟡, 3 ⚪): R2, R3, R4, R5, R11, R19, R20. He verified eligibility, the harness configuration against the spec'd command, the task-set strata, byte-identical briefs for tasks 1 and 6, single attempts with `oracle_intact` true for all 12, the comparison.md arithmetic, and the unchanged registry and routing.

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
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

Doubt lens (codex, inlined static prompt) with the de-slop pass. FIX: R6, R7, R2, R1, R12, R13. VERIFY: R14. KNOWN: R15 (and the line-238 sibling merged into it).

R14's VERIFY item names no single runnable command (it asks to inspect the archived launch trace, the wrapper default and the session settings). It is not queued: command shape. It stays an ordinary finding. No verification-check queue file was written for this cycle.

R1: fail
R2: fail
R3: pass
R4: pass
R6: pass
R7: fail
R8: pass
R9: fail
R10: fail
R11: pass
R12: pass
R13: pass
D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

Copilot backend, model `gemini-3.8-flash` (from the runner's stderr), exit 0, 76.5 AI credits. He was not told the scope and reviewed the whole range, including the unrelated skills. He reported only the three mechanical-check restatements: R16, plus the line-238 sibling merged into it, and R17.

R1: pass
R2: fail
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

Verdict: 20 findings
Tests: 5068 passed, 0 failed, 12 skipped (suite run this cycle)
