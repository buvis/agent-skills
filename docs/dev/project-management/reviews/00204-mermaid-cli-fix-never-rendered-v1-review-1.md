---
prd: docs/dev/project-management/prds/wip/00204-mermaid-cli-fix-never-rendered-v1.md
review: 1
date: 2026-12-13
head_sha: e9b8eccd94ed893abb6bf5518481bab32fbfdd4f
codex_thread_id: 01a26ed5-c2b8-7511-920c-2fd7ef957120
reviewers: alice,blake,bob,carl
agents:
  alice: available
  blake: available
  bob: available
  carl: available
dispatch_rows:
  bob: f094983a
  carl: cfab7911
---

# Review: 00204-mermaid-cli-fix-never-rendered-v1

Diff range: `28e75023e8eb63d20dea5e24c822e5825519a803..e9b8eccd94ed893abb6bf5518481bab32fbfdd4f`

codex_rung_guard: not fired

## Review Summary

Reviewed: 3 completed tasks
PRDs checked: 00204-mermaid-cli-fix-never-rendered-v1

Cycle 1 is a full review of the PRD work range. The whole roster ran in one dispatch. Consensus engine: legacy. Engram pack: ok. `review-stage` reported no errors. Carl ran on backend copilot, model gemini-3.8-flash.

Retry note: the coordinator sent Alice one verdict retry for `R5`. That was a coordinator error, because the consensus rubric defines no `R5` (it goes from R4 to R6). Her second answer added `R5: fail` and a finding about the missing rule. Both are artifacts of the bad retry, so this review uses her first, complete output. No reviewer failed.

Mechanical blocks: the fail-first replay found that 1 touched test passes against the pre-change code, `test_mermaid_cli_is_pinned_to_an_exact_12_release`. That `[MECH]` line is absorbed into row R3 (same test file and test). It is expected: the test guards a pin that already exists, as the PRD intends.

Consolidation: `consolidate_findings.py`, no ledger flags (cycle 1, no ledger file). It merged Alice's and Bob's simplification finding into R1 (`tests/test_ci_workflow.py:174` and `:369` cite one loop). R3 and R4 describe the same replay fact from two sides (Bob calls it a rubric miss, Alice calls it by design).

Verification-check queue: none written. Bob's VERIFY item (`gh run view ... --json jobs` after merge) is not queued, for two reasons: `bob` is not a queue source, and the command needs a run id that exists only after merge (not queued: command shape). It is the same check as row R7 and as worktree plan step 9.

### Agent Status

- Alice: ✅ Available
- Blake: ✅ Available
- Bob: ✅ Available (codex, first attempt)
- Carl: ✅ Available (copilot, gemini-3.8-flash)

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/4] | 🟡 | Simplification: `wanted = f"{render} "` and `lines = [...]` do not depend on `width`, but they are rebuilt on each pass of the `for width` loop. Compute `lines` once before the loop, then filter by `--width {width} --scale 1` inside it. Behavior is unchanged. | tests/test_ci_workflow.py:174 | 1 | ALICE, BOB |
| R2 | [1/4] | 🟡 | The worktree plan directs every Mermaid CI failure to a product-fix PRD. The PRD calls for reporting Chromium sandbox failures separately and filing a product fix when the CLI rejects the flag or produces incorrect PNG dimensions. | docs/dev/project-management/plans/next-feature-backlog-confluence.md:13 | general | BOB |
| R3 | [1/4] | 🟡 | The exact-version test passed against the base revision. It guards an existing pin, so the result is expected and fails the rubric's literal fail-first rule. | skills/publish-confluence-docs/tests/test_confluence_portability.py:37 | 3 | BOB, mech-check |
| R4 | [1/4] | ⚪ | The [MECH] fail-first replay flags `test_mermaid_cli_is_pinned_to_an_exact_12_release` because it passes against the pre-change code. That is by design. package.json already pins 12.2.0, and the PRD asks for a guard against a future major bump, so I do not treat it as tautological. The test can fail if the pin changes. | skills/publish-confluence-docs/tests/test_confluence_portability.py:37 | 3 | ALICE |
| R5 | [1/4] | ⚪ | The CI job test checks only that the `run:` text contains the render commands and the two output paths. It never checks that the "Check that --width bounds the PNG" step exists or that it can fail. Deleting that step would leave the test green. The PRD's test contract does not require this, so it is only a hardening idea. The first real CI run is the actual verification, and the PRD's Success Criteria and the plan's step 9 already track it. | tests/test_ci_workflow.py:165 | 1 | ALICE |
| R6 | [1/4] | ⚪ | The exact-version test claims that only Mermaid CLI 12 accepts `--size`. The PRD establishes an exact 12.x pin and leaves CLI behavior to the render job. Limit the message to the pin and the need to re-check flags before changing majors. | skills/publish-confluence-docs/tests/test_confluence_portability.py:43 | 3 | BOB |
| R7 | [1/4] | ⚪ | Cannot statically verify: the latest `ci.yml` run on `master` after merge reports `success` for `mermaid`. The supplied Python gate reports 5,393 passed, 0 failed, and 12 skipped. | N/A | 2 | BOB |

## Alice

Three findings (R1, R4, R5). Verdicts from her first output:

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

[BLAKE] ✅ No issues found. Every spec item matches: the job text, the fixture byte for byte, both tests, the script flags, and the scope (four files, no CHANGELOG entry, no no-sandbox flag). B1-B19: all pass.

## Bob

Findings R1, R2, R3, R6, R7. Consensus verdicts: R2 fail (fail-first rule, see R3), every other rule pass.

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

FIX: filter the render lines once (R1); separate runner failures from product regressions in the plan (R2); narrow the pin test's message (R6).
VERIFY: after merge, confirm the `mermaid` job concluded `success` (R7).
KNOWN: the pin test passes against base by design (R3).

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Carl

[CARL] ✅ No issues found. Backend copilot, model gemini-3.8-flash. R1-R4 and R6-R13: all pass.

Verdict: 7 findings
Tests: 5393 passed, 0 failed, 12 skipped (suite run this cycle)
