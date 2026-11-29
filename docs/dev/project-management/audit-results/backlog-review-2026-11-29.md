# Backlog review - agent-skills - 2026-11-29

Verdict: GO (0 Blocking open). Caveat: 00050 is not pickable until the operator writes the calibration record; the `eligibility:` guard skips it by design.

## Map
| # | PRD | template | lines | subsystems | depends on | verdict |
|---|-----|----------|-------|------------|------------|---------|
| 00050 | qwen-ivan-capability-eval-v1 | standard (RPG) | 273 | use-qwen eval harness, audit-results | 00049, 00051, 00052 (all in done/) | READY |

Inventory: backlog/ holds one PRD file, no stray files. wip/ and hold/ do not exist. Sequence 00050 is unique. No discovery/ directory, so lens H traceability has no source doc.

## Findings
### Blocking
None.

### Non-blocking
- [00050] Citation resolution: `check_links.py` flagged four lines. Lines 6, 113 and 208 cite `audit-results/qwen-ivan-calibration/protocol.md`. That file is an operator-written precondition, and the PRD's `eligibility:` guard keeps the PRD unpicked until it exists. Line 156 is the `qwen-ivan-<run-id>/` template path (false positive). Waived: no stall mechanism, since Phase 0 never starts without the record. Fix (optional): add `link-ok:` to the three citing lines to silence future gate runs.
- [00050] Grounding (lens D): `ground_prd.py` returned 0 blocking and 0 unverified rows. `--sonnet-model claude-sonnet-5-5` appears nowhere in the repo outside this PRD; `skills/use-sonnet` documents `claude-sonnet-5`. `--qwen-provider llamacpp8002` also has no repo match (a local provider name, so not checkable here). A wrong model id fails the run at preflight. Fix: confirm the id with `claude --model` before the operator step, or reference a variable resolved at run time.
- [00050] Sizing (lens F): 273 lines against the ~200 split guideline. The PRD is one subsystem with three phases, and the prose repeats the 00051/00052 harness behavior in the Behavior blocks. This adds prose tax to every task's context estimate. Fix (optional): trim the "Isolated single-attempt runs" Behavior block to the command, the effort rule and the success rule.
- [00050] Frontmatter: all keys recognized (`catchup`, `design`, `default_model`, `model_tier_rationale`, `eligibility`). No tuning needed.

### Questions
None.

## Reshapes
None. A split would separate phases that share one sealed bundle.

## Gaps
- Backlog holds one PRD, so nothing else can pick up if 00050 stays parked. `/run-autopilot` will report an empty drain until the calibration record exists.
- Production adoption of local Qwen as Ivan is out of scope here and owned by autopilot 00174 (outside this repo).

## End state after this batch
If the operator runs calibration and 00050 completes, the repo gains a six-task Qwen-vs-Sonnet Ivan-role evidence bundle and a comparison report built on the 00051/00052 harness. No code changes, no deprecations left open. The result may be inconclusive by design.

## Frontmatter tuning
| PRD | suggestion | why |
|-----|-----------|-----|
| 00050 | none | opus and `design: run` fit the experiment |

## Lens coverage
All eight lenses applied inline (single PRD, no subagent dispatch). `autopilot:plan-tasks` budget rules were not re-read; the plugin is installed (0.10.0) but task sizing was judged from the PRD's three task lines, each a multi-step harness run. Unverified: harness flag compatibility was checked against `run_eval_harness.py --help` parser (`--engines`, `--shape`, `--bound`, `--gate-bound`, `--alternate`, `--retry-discarded`, `--server-reasoning-effort`, `--qwen-provider`, `--qwen-model`, `--sonnet-model` all exist).

## Decisions applied
None; no edits made to the PRD.
