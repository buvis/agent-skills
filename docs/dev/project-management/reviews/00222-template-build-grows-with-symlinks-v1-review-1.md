---
prd: docs/dev/project-management/prds/wip/00222-template-build-grows-with-symlinks-v1.md
review: 1
date: 2026-12-28
head_sha: 199d47e454619aa2cd6bf1d0312e2c7bcf9502aa
codex_thread_id: 01a2bd81-0dc9-7393-9d4f-7400d2b3da6a
reviewers: alice,blake,bob
agents:
  alice: available
  blake: available
  bob: available
  carl: unavailable
dispatch_rows:
  bob: b3df0c5a
  carl: 9a8f6b36
---

# Review: 00222-template-build-grows-with-symlinks-v1

Diff range: `5c82a9a6f117c9423497063eaa332bd4541374f1..199d47e454619aa2cd6bf1d0312e2c7bcf9502aa`

codex_rung_guard: not fired

Carl: unavailable. Backend copilot, model gemini-3.8-flash. Both attempts exited 1: `Model "gemini-3.8-flash" is not available.`

Consolidation: `consolidate_findings.py` emitted 8 rows. Three pairs of rows state one defect, so they were merged by the model (steps floor: Bob and Alice; chained links: Blake and Bob; second name of `_fold`: Bob and part of Blake's scope finding). Denominator 3: Carl did not run.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [2/3] | 🟡 | The fold counter patches both `trees._fold` and `trees_names._fold`. The PRD says folds inside `trees_names.py` stay uncounted, and extra per-name folds can dilute the growth ratio. | skills/use-qwen/scripts/test_eval_tree_links_typed.py:275 | 1 | BOB, BLAKE |
| R2 | [1/3] | 🟡 | Neither new test exercises `_refuse_escaping_links`. Rebuilding its raw index for every link would pass both tests. | skills/use-qwen/scripts/eval_harness/trees.py:181 | 1 | BOB |
| R3 | [1/3] | 🟡 | `_lay_links_typed` builds the directory set even when the archive has no symlinks. | skills/use-qwen/scripts/eval_harness/trees.py:407 | 1 | BOB |
| R4 | [2/3] | 🟡 | The step-growth assertion accepts three zero counts. If the tracer matches no `eval_harness` frame, the step check passes on 0, 0, 0. Assert that each step count is positive before comparing growth. | skills/use-qwen/scripts/test_eval_tree_links_typed.py:402 | 1 | BOB, ALICE |
| R5 | [2/3] | ⚪ | Chained links are still walked hop by hop, so their cost grows faster than members plus links, and a 1,000-link chain raises RecursionError instead of TreeError. Outside the PRD's scope. | skills/use-qwen/scripts/eval_harness/trees.py:122 | general | BLAKE, BOB |
| R6 | [1/3] | ⚪ | A second test with a line counter and a refusal check is in neither Test Strategy nor New symbols. It adds no production behaviour. | skills/use-qwen/scripts/test_eval_tree_links_typed.py:364 | 1 | BLAKE |

## Alice

R4 (low). All consensus rules pass.

## Blake

R1 (part), R5, R6. All blind rules B1-B19 pass. Blake ran `pytest skills/use-qwen/scripts -k tree` (816 passed, 1 skipped, Windows only) and `validate_skill.py skills/use-qwen`. Blake did not check that no existing test was edited, or that the new test fails on old code. The mechanical replay covers the second: 2 touched tests ran, both failed against the base.

## Bob

R1, R2, R3, R4, R5.

R1: fail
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

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

Verdict: 6 findings
Tests: 6577 passed, 0 failed, 25 skipped (reused from last-verification.json at 6abf36d)
