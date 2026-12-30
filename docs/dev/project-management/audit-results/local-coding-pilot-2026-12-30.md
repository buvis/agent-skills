# Local coding pilot, 2026-12-30

Qwen4 was the fastest local model on three selected coding tasks. Qwen3.8
and Qwen4 passed the same extra checks. Gemma 4 31B passed all three
supplied suites but changed an existing filename. This small, selected
sample does not establish a general winner or qualify a model for
unattended work. No approval or default changed in this trial.

## The earlier timeout

The [December 29 qualification](qwen4-35b-qualification-2026-12-29.md)
required six completed tasks. The timeout alone prevented a pass.
The temporary-directory write did not affect the score. The agent
sandbox permits temporary writes. The earlier prompt restricted the
directory further. There is no evidence of a sandbox escape.

I reconstructed PRD 00212 task 2 from the recorded source snapshot and
verified all input checksums. Before dispatch, 11 tests failed and 337
passed. I used the original prompt with the new directory, loaded the
shared instructions from the start and allowed 1,200 seconds, the budget
of the [paired trial](qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md).
This was a separate diagnostic attempt.

- At 600 seconds the source was unchanged. The first successful edit
  came after 947 seconds. The session finished in 1,082 seconds.
- Independent verification passed all 348 tests and the 800-line limit
  (788 lines). All other files in the input checksum list stayed intact.
- The server sustained about 72 generated tokens per second during long
  responses. One response used 24,536 tokens. The system reported memory
  pressure, but the swap-out counter did not increase across 215 samples.
  The original server also sustained about 71 tokens per second on its
  last long response. The original run lacks memory samples.

These observations support a time budget problem. They cannot establish
the cause of the earlier timeout. One later success does not turn the
earlier six-task result into a pass.

## Three coding tasks

I selected three previously vetted tasks from PRD 00183. The original
review accepted both engines on task 4, only Sonnet on task 6 and only
Qwen4 on task 9. This selection deliberately covers disagreements.
The reference is the archived Sonnet 5.5 run. I verified the prompt
bytes against that run. There were no new paid calls.

Times are seconds in the engine, excluding independent verification.
The suite count is the original harness result.

| Model | 4. CLI exits | 6. Upload headers | 9. Diagram names | Total | Suites |
|---|---:|---:|---:|---:|---:|
| Qwen4 35B A3B | 89.0 | 59.0 | 248.8 | 396.9 | 2/3 |
| Qwen3.8 27B | 225.3 | 232.1 | 258.6 | 716.0 | 3/3 |
| Gemma 4 31B | 318.5 | 306.3 | 459.9 | 1084.6 | 3/3 |
| Sonnet 5.5, archived | 38.3 | 13.1 | 31.3 | 82.6 | 3/3 |

### Control checks

- **CLI exits.** The Qwen4 gate failed one of nine tests when the app
  updater tried to restart the program. Its patch had the same stable
  Git patch ID as the reference. The candidate's test log showed nine
  passes. With the built-in developer mode (`BUVIS_DEV_MODE=1`), the
  original code failed five tests and the unchanged patch passed nine.
  I kept the original failure and enabled developer mode for the two
  subsequent models. All three local models made the same fix.
- **Upload headers.** All solutions passed the 15 tests, including the
  file named `-`. In a separate check, `jump` pointed to `real/child`.
  Opening `jump/../payload` should read `real/payload`. Every model and
  the reference patch normalized the path before following the link and
  selected the other file, `payload`. The check intercepted curl locally.
  The original review flagged this on Qwen4 but missed it on Sonnet.
- **Diagram names.** All passed 26 tests and 22 subtests, plus an extra
  case with mixed case and reused suffixes. Qwen4 and Qwen3.8 preserved
  the old name `Flow.png` for `Flow!`. Gemma and the archived Sonnet
  patch produced `Flow_.png`.

The extra checks came from earlier review findings. They are targeted
probes, not a new blind review. The earlier 12-task comparison remains
inconclusive. Its published acceptance counts reflect its own review.

## Conditions and limits

- Apple M5 Max, 48 GiB unified memory. One local server at a time,
  llama.cpp `b12977-1579b0254`, 131072 context, flash attention,
  q8_0 key and value caches, text only. Pi 1.12.0 under `run-agent`.
- In order, `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` at high,
  `unsloth/gemma-4-31B-it-GGUF:UD-Q4_K_XL` at temperature 0.1 and
  `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` at medium. Both Qwen servers
  used temperature 0.6. The Gemma coding setup used a larger context
  than the 32768-token ingestion setup.
- The evaluation harness used the sealed TDD prompts, fresh clones,
  failing baselines, one attempt per task, 1,200 seconds per dispatch,
  1,800 seconds per gate and no retries. The two manual candidates
  used the command adapter with pinned provider and model, server
  identity checks and Pi session capture. Qwen3.8 used the approved
  Qwen adapter. All nine attempts were valid. Tests stayed intact,
  with no stray changes reported in the clones. Bundle verification
  passed. The private evidence includes the prompts, logs and patches.
- System-wide peak swap usage during the three runs was about 10.2,
  24.0 and 17.9 GiB respectively. The machine was shared and the order
  was fixed. These figures cannot isolate model memory use.
