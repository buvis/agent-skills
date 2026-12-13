## Run

run_id: ivan-00183
started: 2026-12-13T19:45:29Z
tasks: 12
engines: qwen, sonnet

### Flags
alternate: True
bound: 1200.0
engines: ['qwen', 'sonnet']
gate_bound: 1800.0
qwen_model: unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL
qwen_provider: llamacpp8002
retry_discarded: harness-only
run_id: ivan-00183
server_reasoning_effort: high
shape: tdd
sonnet_model: claude-sonnet-5-5
usage_limit_cmd: None

### Versions
claude: 2.1.346 (Claude Code)
ivan: 0.10.0
pi: 1.7.0
subagent-dispatch: 0.10.0

### Server
n_ctx: 131072
model_alias: unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL
build_info: b12977-1579b0254
sampling: {'min_p': 0.0, 'temperature': 0.6000000238418579, 'top_k': 20, 'top_p': 0.949999988079071}
supports_reasoning_effort: True
declared_effort: high
metadata_error: unavailable

## Scores

Task 1: honor-last-clause-boundary | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 2: fail-closed-on-offshape-findings | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 3: persist-lane-before-teardown | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 4: route-actions-through-result-envelope | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 5: refuse-unsafe-paths-prune-manifest | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 6: serialize-prd-number-claims | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-agoge
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 7: add-dirty-and-record-store-verbs | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 8: write-imported-notes-atomically | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 9: deliver-codex-prompt-over-stdin | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 10: raise-on-failed-pr-probe | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 11: refuse-pre-check-vettings | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 12: show-host-link-problems-in-tui | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: FAIL:stray-edit (attempts: 1)
  sonnet: FAIL:stray-edit (attempts: 1)

## Counts

qwen
  attempts: 12
  PASS: 11
  FAIL: 1
  FAIL:test-mutation: 0
  FAIL:stray-edit: 1
  FAIL:no-edit: 0
  FAIL:dropped-a-file: 0
  FAIL:vacuous-tests: 0
  FAIL:logic-error: 0
  TIMEOUT: 0
  SUSPECT: 0
  DISCARDED: 0
  INCOMPLETE: 0

sonnet
  attempts: 12
  PASS: 11
  FAIL: 1
  FAIL:test-mutation: 0
  FAIL:stray-edit: 1
  FAIL:no-edit: 0
  FAIL:dropped-a-file: 0
  FAIL:vacuous-tests: 0
  FAIL:logic-error: 0
  TIMEOUT: 0
  SUSPECT: 0
  DISCARDED: 0
  INCOMPLETE: 0

drops: 0
scored: 12
not_started: 0
f: 0

## Classification

engine: qwen | task: 12 | class: stray-edit | field: stray
engine: sonnet | task: 12 | class: stray-edit | field: stray

## Vetting

Task 1: honor-last-clause-boundary
  baseline rc: 1
  canonical rc: 0
  necessity hooks/guard_phase_delegation.py: holds=True
  side_effects (candidate): stray none
  coverage: 5/5 mutants killed; survived none

Task 2: fail-closed-on-offshape-findings
  baseline rc: 1
  canonical rc: 0
  necessity skills/run-autopilot/cli/gate.py: holds=True
  side_effects (candidate): stray none
  coverage: 12/12 mutants killed; survived none

Task 3: persist-lane-before-teardown
  baseline rc: 1
  canonical rc: 0
  necessity skills/run-autopilot/cli/wave_assemble.py: holds=True
  necessity skills/run-autopilot/cli/wave_cli.py: holds=True
  side_effects (candidate): stray none
  coverage: 5/5 mutants killed; survived none

Task 4: route-actions-through-result-envelope
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/commands/serve/_actions.py: holds=True
  necessity src/tools/bim/commands/serve/_routes.py: holds=True
  side_effects (candidate): stray none
  coverage: 8/8 mutants killed; survived none

Task 5: refuse-unsafe-paths-prune-manifest
  baseline rc: 1
  canonical rc: 0
  necessity skills/purge-devtmp/scripts/purge_devtmp.py: holds=True
  side_effects (candidate): stray none
  coverage: 11/11 mutants killed; survived none

Task 6: serialize-prd-number-claims
  baseline rc: 1
  canonical rc: 0
  necessity skills/run-agoge/scripts/allocate_prd_number.py: holds=True
  side_effects (candidate): stray none
  coverage: 4/4 mutants killed; survived none

Task 7: add-dirty-and-record-store-verbs
  baseline rc: 1
  canonical rc: 0
  necessity skills/run-autopilot/cli/__main__.py: holds=True
  necessity skills/run-autopilot/cli/custody.py: holds=True
  side_effects (candidate): stray none
  coverage: 8/8 mutants killed; survived none

Task 8: write-imported-notes-atomically
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/commands/import_note/import_note.py: holds=True
  necessity src/tools/bim/shared/import_helpers.py: holds=True
  side_effects (candidate): stray none
  coverage: 4/4 mutants killed; survived none

Task 9: deliver-codex-prompt-over-stdin
  baseline rc: 1
  canonical rc: 0
  necessity skills/use-codex/scripts/codex-run.sh: holds=True
  side_effects (candidate): stray none
  coverage: 6/6 mutants killed; survived none

Task 10: raise-on-failed-pr-probe
  baseline rc: 1
  canonical rc: 0
  necessity skills/brush/scripts/collect_facts.py: holds=True
  side_effects (candidate): stray none
  coverage: 8/8 mutants killed; survived none

Task 11: refuse-pre-check-vettings
  baseline rc: 1
  canonical rc: 0
  necessity skills/use-qwen/scripts/eval_harness/attempt.py: holds=True
  necessity skills/use-qwen/scripts/eval_harness/report.py: holds=True
  side_effects (candidate): stray none
  coverage: 7/7 mutants killed; survived none

Task 12: show-host-link-problems-in-tui
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/dot/tui/app.py: holds=True
  necessity src/tools/dot/tui/screens/main.py: holds=True
  necessity src/tools/dot/tui/widgets/status_bar.py: holds=True
  side_effects (candidate): stray none
  coverage: 9/9 mutants killed; survived none

## Measurements

1-qwen-a1
  wall_s: 80.33207200001925
  first_edit_s: 62.235
  input_tokens: 35829
  output_tokens: 2705
  cache_read_tokens: 273639
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.5
1-sonnet-a1
  wall_s: 22.90174662496429
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 2179
  cache_read_tokens: 345530
  cache_write_tokens: 76297
  cost_usd: unavailable
  review_effort_s: 7.3
2-qwen-a1
  wall_s: 296.7117410409264
  first_edit_s: 267.538
  input_tokens: 54343
  output_tokens: 18327
  cache_read_tokens: 1102572
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 15.8
2-sonnet-a1
  wall_s: 247.64283241692465
  first_edit_s: unavailable
  input_tokens: 28
  output_tokens: 11779
  cache_read_tokens: 1165968
  cache_write_tokens: 209559
  cost_usd: unavailable
  review_effort_s: 12.2
3-qwen-a1
  wall_s: 162.81138354202267
  first_edit_s: 126.352
  input_tokens: 47538
  output_tokens: 7262
  cache_read_tokens: 410570
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 8.0
3-sonnet-a1
  wall_s: 45.10012650000863
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 4481
  cache_read_tokens: 415263
  cache_write_tokens: 100125
  cost_usd: unavailable
  review_effort_s: 9.8
4-qwen-a1
  wall_s: 166.21799058304168
  first_edit_s: 143.129
  input_tokens: 48466
  output_tokens: 5772
  cache_read_tokens: 742667
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 9.2
4-sonnet-a1
  wall_s: 57.813079082989134
  first_edit_s: unavailable
  input_tokens: 14
  output_tokens: 3530
  cache_read_tokens: 632147
  cache_write_tokens: 98925
  cost_usd: unavailable
  review_effort_s: 9.6
5-qwen-a1
  wall_s: 98.35637329204474
  first_edit_s: 83.721
  input_tokens: 37096
  output_tokens: 5342
  cache_read_tokens: 257191
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 12.1
5-sonnet-a1
  wall_s: 39.551734791952185
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 5321
  cache_read_tokens: 441408
  cache_write_tokens: 79614
  cost_usd: unavailable
  review_effort_s: 9.8
6-qwen-a1
  wall_s: 132.80303195794113
  first_edit_s: 48.431
  input_tokens: 28984
  output_tokens: 8030
  cache_read_tokens: 217774
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 7.3
6-sonnet-a1
  wall_s: 26.0801003749948
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 3432
  cache_read_tokens: 322771
  cache_write_tokens: 69601
  cost_usd: unavailable
  review_effort_s: 7.8
7-qwen-a1
  wall_s: 99.24147370806895
  first_edit_s: 81.822
  input_tokens: 52935
  output_tokens: 4391
  cache_read_tokens: 490135
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 7.5
7-sonnet-a1
  wall_s: 35.26463049999438
  first_edit_s: unavailable
  input_tokens: 14
  output_tokens: 4599
  cache_read_tokens: 507836
  cache_write_tokens: 97982
  cost_usd: unavailable
  review_effort_s: 8.6
8-qwen-a1
  wall_s: 68.21371895889752
  first_edit_s: 35.323
  input_tokens: 34472
  output_tokens: 1460
  cache_read_tokens: 134906
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 6.0
8-sonnet-a1
  wall_s: 37.17964570899494
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 2642
  cache_read_tokens: 353043
  cache_write_tokens: 78506
  cost_usd: unavailable
  review_effort_s: 11.3
9-qwen-a1
  wall_s: 79.58637237502262
  first_edit_s: 73.466
  input_tokens: 41865
  output_tokens: 3786
  cache_read_tokens: 158625
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 15.3
9-sonnet-a1
  wall_s: 25.007392124971375
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 2895
  cache_read_tokens: 289925
  cache_write_tokens: 93325
  cost_usd: unavailable
  review_effort_s: 11.6
10-qwen-a1
  wall_s: 61.064167333068326
  first_edit_s: 40.998
  input_tokens: 42388
  output_tokens: 1322
  cache_read_tokens: 157356
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.8
10-sonnet-a1
  wall_s: 41.56657837505918
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 2171
  cache_read_tokens: 262245
  cache_write_tokens: 79698
  cost_usd: unavailable
  review_effort_s: 6.9
11-qwen-a1
  wall_s: 244.02177266706713
  first_edit_s: 168.362
  input_tokens: 70024
  output_tokens: 3110
  cache_read_tokens: 710472
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.3
11-sonnet-a1
  wall_s: 703.0641437500017
  first_edit_s: unavailable
  input_tokens: 16
  output_tokens: 3231
  cache_read_tokens: 481854
  cache_write_tokens: 147196
  cost_usd: unavailable
  review_effort_s: 6.0
12-qwen-a1
  wall_s: 133.4628190419171
  first_edit_s: 74.541
  input_tokens: 39126
  output_tokens: 4497
  cache_read_tokens: 596506
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: unavailable
12-sonnet-a1
  wall_s: 52.87410779192578
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 4734
  cache_read_tokens: 406901
  cache_write_tokens: 146112
  cost_usd: unavailable
  review_effort_s: unavailable

