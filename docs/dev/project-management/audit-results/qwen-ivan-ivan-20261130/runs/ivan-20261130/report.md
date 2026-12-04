## Run

run_id: ivan-20261130
started: 2026-11-30T11:07:42Z
tasks: 6
engines: qwen, sonnet

### Flags
alternate: True
bound: 1200.0
engines: ['qwen', 'sonnet']
gate_bound: 1800.0
qwen_model: unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL
qwen_provider: llamacpp8002
retry_discarded: harness-only
run_id: ivan-20261130
server_reasoning_effort: medium
shape: tdd
sonnet_model: claude-sonnet-5-5
usage_limit_cmd: None

### Versions
claude: 2.1.332 (Claude Code)
ivan: 0.10.0
pi: 1.7.0
subagent-dispatch: 0.10.0

### Server
n_ctx: 131072
model_alias: unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL
build_info: b1-62acc89
sampling: {'min_p': 0.0, 'temperature': 0.6000000238418579, 'top_k': 20, 'top_p': 0.949999988079071}
supports_reasoning_effort: True
declared_effort: medium
metadata_error: unavailable

## Scores

Task 1: refuse-missing-public-ledger | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 2: surface-dep-pr-lookup-failures | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 3: reject-malformed-meeting-inputs | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 4: opt-in-sudo-prime-banner | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: FAIL:stray-edit (attempts: 1)
  sonnet: FAIL:stray-edit (attempts: 1)

Task 5: veto-protected-directory-contents | kind: single-file | repo: /Users/you/git/src/github.com/buvis/agent-skills
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

Task 6: reclaim-stale-doc-claims | kind: multi-file | repo: /Users/you/git/src/github.com/buvis/gems
  qwen: PASS (attempts: 1)
  sonnet: PASS (attempts: 1)

## Counts

qwen
  attempts: 6
  PASS: 5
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
  attempts: 6
  PASS: 5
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
scored: 6
not_started: 0
f: 0

## Classification

engine: qwen | task: 4 | class: stray-edit | field: stray
engine: sonnet | task: 4 | class: stray-edit | field: stray

## Vetting

Task 1: refuse-missing-public-ledger
  baseline rc: 1
  canonical rc: 0
  necessity skills/glean/scripts/glean.py: holds=True

Task 2: surface-dep-pr-lookup-failures
  baseline rc: 1
  canonical rc: 0
  necessity skills/review-deps-prs/scripts/list-dep-prs.sh: holds=True

Task 3: reject-malformed-meeting-inputs
  baseline rc: 1
  canonical rc: 0
  necessity skills/debrief-meeting/scripts/build.py: holds=True
  necessity skills/debrief-meeting/scripts/parse.py: holds=True

Task 4: opt-in-sudo-prime-banner
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/sysup/capabilities/sudo.py: holds=True
  necessity src/tools/sysup/config.py: holds=True
  necessity src/tools/sysup/default.yaml: holds=True

Task 5: veto-protected-directory-contents
  baseline rc: 1
  canonical rc: 0
  necessity skills/brush/scripts/trash_untracked.py: holds=True

Task 6: reclaim-stale-doc-claims
  baseline rc: 1
  canonical rc: 0
  necessity src/tools/bim/commands/doc/shared/settings_models.py: holds=True
  necessity src/tools/bim/commands/doc/shared/state_db.py: holds=True

## Measurements

1-qwen-a1
  wall_s: 211.9432795001194
  first_edit_s: 151.291
  input_tokens: 33903
  output_tokens: 1383
  cache_read_tokens: 165483
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 4.7
1-sonnet-a1
  wall_s: 60.37757970811799
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 1058
  cache_read_tokens: 218359
  cache_write_tokens: 61478
  cost_usd: unavailable
  review_effort_s: 4.6
2-qwen-a1
  wall_s: 185.88757933303714
  first_edit_s: 149.715
  input_tokens: 30560
  output_tokens: 1491
  cache_read_tokens: 120896
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 6.8
2-sonnet-a1
  wall_s: 50.87059058388695
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 1418
  cache_read_tokens: 216594
  cache_write_tokens: 60104
  cost_usd: unavailable
  review_effort_s: 7.9
3-qwen-a1
  wall_s: 354.8716356251389
  first_edit_s: 269.063
  input_tokens: 41906
  output_tokens: 3203
  cache_read_tokens: 362971
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 5.2
3-sonnet-a1
  wall_s: 259.66560129169375
  first_edit_s: unavailable
  input_tokens: 20
  output_tokens: 3864
  cache_read_tokens: 619720
  cache_write_tokens: 73149
  cost_usd: unavailable
  review_effort_s: 6.6
4-qwen-a1
  wall_s: 357.9596190000884
  first_edit_s: 301.87
  input_tokens: 40670
  output_tokens: 2721
  cache_read_tokens: 271230
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 9.5
4-sonnet-a1
  wall_s: 70.22332829097286
  first_edit_s: unavailable
  input_tokens: 14
  output_tokens: 2670
  cache_read_tokens: 466799
  cache_write_tokens: 69404
  cost_usd: unavailable
  review_effort_s: 7.9
5-qwen-a1
  wall_s: 284.96946899965405
  first_edit_s: 234.864
  input_tokens: 38729
  output_tokens: 2424
  cache_read_tokens: 223328
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 9.3
5-sonnet-a1
  wall_s: 244.13354558404535
  first_edit_s: unavailable
  input_tokens: 10
  output_tokens: 1796
  cache_read_tokens: 217045
  cache_write_tokens: 62305
  cost_usd: unavailable
  review_effort_s: 9.9
6-qwen-a1
  wall_s: 530.3601547922008
  first_edit_s: 367.007
  input_tokens: 43172
  output_tokens: 4756
  cache_read_tokens: 448283
  cache_write_tokens: 0
  cost_usd: unavailable
  review_effort_s: 20.0
6-sonnet-a1
  wall_s: 74.19522762484848
  first_edit_s: unavailable
  input_tokens: 12
  output_tokens: 3741
  cache_read_tokens: 409315
  cache_write_tokens: 74379
  cost_usd: unavailable
  review_effort_s: 17.2

