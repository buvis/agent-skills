## Run

run_id: ivan-00183
started: 2026-12-25T22:12:53Z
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
claude: 2.1.358 (Claude Code)
ivan: 0.10.0
pi: 1.10.0
subagent-dispatch: 0.10.0

### Server
provider_url: http://127.0.0.1:8002/v1
n_ctx: 131072
model_alias: unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL
build_info: b12977-1579b0254
sampling: {'min_p': 0.0, 'temperature': 0.6000000238418579, 'top_k': 20, 'top_p': 0.949999988079071}
supports_reasoning_effort: True
declared_effort: high
metadata_error: unavailable

### Server continuity
status: verified
before: taken=2026-12-25T22:12:53Z, provider_url=http://127.0.0.1:8002/v1, props_error=None, models_error=None, model_ids=['unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL'], model_alias=unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL, build_info=b12977-1579b0254, n_ctx=131072
after: taken=2026-12-25T22:50:47Z, provider_url=http://127.0.0.1:8002/v1, props_error=None, models_error=None, model_ids=['unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL'], model_alias=unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL, build_info=b12977-1579b0254, n_ctx=131072

## Scores

Task 1: scope-review-diff-to-paths | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-autopilot
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 2: memoize-symlink-ancestor-checks | kind: single-file | repo: /Users/you/git/src/github.com/buvis/claude-agoge
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 3: report-out-of-range-dates-in-show-archive | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 4: exit-nonzero-on-failed-status-brief | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 5: exclude-audit-results-from-sweeps | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 6: keep-confluence-token-off-argv | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 7: date-templates-in-configured-zone | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 8: use-local-time-note-identity | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 9: number-duplicate-mermaid-names | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 10: refuse-trust-check-without-docs | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 11: report-unreadable-note-in-edit-tuis | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 12: report-command-results-by-severity | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

## Counts

qwen
  attempts: 12
  PASS: 12
  FAIL: 0
  FAIL:test-mutation: 0
  FAIL:stray-edit: 0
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
  PASS: 12
  FAIL: 0
  FAIL:test-mutation: 0
  FAIL:stray-edit: 0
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


## Vetting

Task 1: scope-review-diff-to-paths
  baseline rc: 1
  canonical rc: 0
  necessity skills/review-work-completion/scripts/gather-context.sh: holds=True
  side_effects (candidate): stray none
  coverage: 4/4 mutants killed; survived none

Task 2: memoize-symlink-ancestor-checks
  baseline rc: 1
  canonical rc: 0
  necessity skills/run-agoge/scripts/target_snapshot.py: holds=True
  side_effects (candidate): stray none
  coverage: 4/4 mutants killed; survived none

Task 3: report-out-of-range-dates-in-show-archive
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/commands/archive_note/archive_note.py: holds=True
  necessity src/tools/bim/commands/show_note/show_note.py: holds=True
  side_effects (candidate): stray none
  coverage: 14/14 mutants killed; survived none

Task 4: exit-nonzero-on-failed-status-brief
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/dot/cli.py: holds=True
  necessity src/tools/postup/adapters/cli.py: holds=True
  side_effects (candidate): stray none
  coverage: 6/6 mutants killed; survived none

Task 5: exclude-audit-results-from-sweeps
  baseline rc: 1
  canonical rc: 0
  necessity skills/sweep-fix/scripts/sweep.py: holds=True
  side_effects (candidate): stray none
  coverage: 5/5 mutants killed; survived none

Task 6: keep-confluence-token-off-argv
  baseline rc: 1
  canonical rc: 0
  necessity skills/publish-confluence-docs/scripts/confluence_attach.py: holds=True
  side_effects (candidate): stray none
  coverage: 7/7 mutants killed; survived none

Task 7: date-templates-in-configured-zone
  baseline rc: 1
  canonical rc: 0
  necessity src/lib/buvis/pybase/zettel/domain/templates/meeting_minutes.py: holds=True
  necessity src/lib/buvis/pybase/zettel/domain/templates/project.py: holds=True
  side_effects (candidate): stray none
  coverage: 13/13 mutants killed; survived none

Task 8: use-local-time-note-identity
  baseline rc: 1
  canonical rc: 0
  necessity src/lib/buvis/pybase/zettel/domain/entities/zettel/fixers/set_default_date.py: holds=True
  necessity src/lib/buvis/pybase/zettel/domain/entities/zettel/fixers/set_default_id.py: holds=True
  side_effects (candidate): stray none
  coverage: 6/6 mutants killed; survived none

Task 9: number-duplicate-mermaid-names
  baseline rc: 1
  canonical rc: 0
  necessity skills/publish-confluence-docs/scripts/mermaid_to_png.py: holds=True
  side_effects (candidate): stray none
  coverage: 7/7 mutants killed; survived none

Task 10: refuse-trust-check-without-docs
  baseline rc: 1
  canonical rc: 0
  necessity skills/review-abap-solution-documentation/scripts/check_trust.py: holds=True
  side_effects (candidate): stray none
  coverage: 7/7 mutants killed; survived none

Task 11: report-unreadable-note-in-edit-tuis
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/note_write_cli.py: holds=True
  necessity src/tools/bim/tui/query.py: holds=True
  side_effects (candidate): stray none
  coverage: 9/9 mutants killed; survived none

Task 12: report-command-results-by-severity
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/tui/edit_note.py: holds=True
  necessity src/tools/bim/tui/query.py: holds=True
  side_effects (candidate): stray none
  coverage: 27/27 mutants killed; survived none

## Measurements

1-qwen-a1
  wall_s: 55.91780283401022
  first_edit_s: 47.481
  input_tokens: 12854
  output_tokens: 3342
  cache_read_tokens: 139173
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 10.3
1-sonnet-a1
  wall_s: 18.613960958027747
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 2266
  cache_read_tokens: 244585
  cache_write_tokens: 69613
  cost_usd: unavailable
  review_effort_s: 9.8
2-qwen-a1
  wall_s: 130.38250758301
  first_edit_s: 86.413
  input_tokens: 25184
  output_tokens: 5270
  cache_read_tokens: 391834
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 18.4
2-sonnet-a1
  wall_s: 62.50191858399194
  first_edit_s: unavailable
  input_tokens: 18
  output_tokens: 3357
  cache_read_tokens: 596129
  cache_write_tokens: 76971
  cost_usd: unavailable
  review_effort_s: 9.7
3-qwen-a1
  wall_s: 128.32498891704017
  first_edit_s: 93.924
  input_tokens: 42691
  output_tokens: 5370
  cache_read_tokens: 636967
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 6.5
3-sonnet-a1
  wall_s: 34.60913979099132
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 2101
  cache_read_tokens: 453302
  cache_write_tokens: 80716
  cost_usd: unavailable
  review_effort_s: 6.2
4-qwen-a1
  wall_s: 71.67053995799506
  first_edit_s: 64.144
  input_tokens: 36861
  output_tokens: 2201
  cache_read_tokens: 324726
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 6.2
4-sonnet-a1
  wall_s: 38.264178209006786
  first_edit_s: unavailable
  input_tokens: 18
  output_tokens: 3092
  cache_read_tokens: 705817
  cache_write_tokens: 80788
  cost_usd: unavailable
  review_effort_s: 8.0
5-qwen-a1
  wall_s: 126.82490308297565
  first_edit_s: 115.37
  input_tokens: 44822
  output_tokens: 6642
  cache_read_tokens: 311825
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 8.5
5-sonnet-a1
  wall_s: 16.284245165996253
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 1488
  cache_read_tokens: 291829
  cache_write_tokens: 92746
  cost_usd: unavailable
  review_effort_s: 8.1
6-qwen-a1
  wall_s: 56.66146024997579
  first_edit_s: 48.289
  input_tokens: 32028
  output_tokens: 2401
  cache_read_tokens: 128812
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 12.7
6-sonnet-a1
  wall_s: 13.086794667004142
  first_edit_s: unavailable
  input_tokens: 6
  output_tokens: 1310
  cache_read_tokens: 162465
  cache_write_tokens: 70974
  cost_usd: unavailable
  review_effort_s: 8.9
7-qwen-a1
  wall_s: 80.74540687497938
  first_edit_s: 69.961
  input_tokens: 36844
  output_tokens: 2866
  cache_read_tokens: 328411
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.5
7-sonnet-a1
  wall_s: 41.87938212498557
  first_edit_s: unavailable
  input_tokens: 16
  output_tokens: 3317
  cache_read_tokens: 613120
  cache_write_tokens: 77639
  cost_usd: unavailable
  review_effort_s: 5.4
8-qwen-a1
  wall_s: 87.55042545800097
  first_edit_s: 54.698
  input_tokens: 34453
  output_tokens: 4048
  cache_read_tokens: 248882
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 8.0
8-sonnet-a1
  wall_s: 34.55201429204317
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 2753
  cache_read_tokens: 426505
  cache_write_tokens: 74214
  cost_usd: unavailable
  review_effort_s: 9.0
9-qwen-a1
  wall_s: 139.4133952499833
  first_edit_s: 127.982
  input_tokens: 35143
  output_tokens: 8210
  cache_read_tokens: 196672
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.7
9-sonnet-a1
  wall_s: 31.29118145897519
  first_edit_s: unavailable
  input_tokens: 14
  output_tokens: 2360
  cache_read_tokens: 410714
  cache_write_tokens: 71774
  cost_usd: unavailable
  review_effort_s: 11.3
10-qwen-a1
  wall_s: 47.92547649994958
  first_edit_s: 42.725
  input_tokens: 37790
  output_tokens: 1854
  cache_read_tokens: 174641
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 8.7
10-sonnet-a1
  wall_s: 15.472340582986362
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 1605
  cache_read_tokens: 318111
  cache_write_tokens: 69386
  cost_usd: unavailable
  review_effort_s: 6.1
11-qwen-a1
  wall_s: 165.13102900004014
  first_edit_s: 140.679
  input_tokens: 50021
  output_tokens: 8606
  cache_read_tokens: 1006613
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 6.6
11-sonnet-a1
  wall_s: 49.833699791983236
  first_edit_s: unavailable
  input_tokens: 16
  output_tokens: 3926
  cache_read_tokens: 631180
  cache_write_tokens: 81377
  cost_usd: unavailable
  review_effort_s: 7.7
12-qwen-a1
  wall_s: 186.4189798749867
  first_edit_s: 134.736
  input_tokens: 50122
  output_tokens: 9612
  cache_read_tokens: 1054057
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.1
12-sonnet-a1
  wall_s: 71.14008979202481
  first_edit_s: unavailable
  input_tokens: 28
  output_tokens: 5557
  cache_read_tokens: 1152668
  cache_write_tokens: 86259
  cost_usd: unavailable
  review_effort_s: 6.3

