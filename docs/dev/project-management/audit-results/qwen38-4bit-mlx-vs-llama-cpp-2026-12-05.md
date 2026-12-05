# Qwen3.8 4-bit MLX and llama.cpp tool-calling benchmark

Both backends passed all three trials on one CSV bug fix. llama.cpp with MTP took a median of **13.209 s** and made zero tool-call errors. mlx-lm took a median of **27.140 s** and recovered from one rejected file read in each trial. The result supports retaining llama.cpp for this workload.

## What ran

On an Apple M5 Max with 48 GB unified memory, each backend used the same prompt and tool schema to fix a historical CSV reader bug. The reader had to reject a missing trailing description field and accept an explicitly empty field. The independent test gate failed the target check on the baseline and passed all five checks on the historical fix. Each trial started from the same scratch copy. All six trial edits were byte-identical and passed the independent gate. [Reference fix](https://github.com/buvis/gems/commit/670de3da4a47fc6be2e0e69ec54f247b9347cf0c).

- llama.cpp 1.1.0, build 12774, commit `171527522`, ran on port 8082 with a 32,768-token allocation and a Q4_0 MTP head. The server accepted 525 of 621 draft tokens. [Pinned GGUF Q4_K_M weights and MTP head](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF/tree/04022f64f79dd60cc01a1916a0021683f6bf5a06).
- mlx-lm 0.32.2 with MLX and MLX Metal 0.32.5 ran on port 8081. The weight index has no MTP tensors. [Pinned MLX 4-bit weights](https://huggingface.co/mlx-community/Qwen3.8-27B-4bit/tree/b935172e4bb5dcd0543774a34748fb92422e3027).
- Both servers used greedy decoding, thinking off, prompt caching off, and a 1,024-token limit per reply. Wall time includes the API calls, tool calls, and final gate. Startup is outside the trial timing.

## Scored trials

| Backend | Trial | Gate | API turns | Wall time | Peak process footprint | Tool-call errors |
|---|---:|---|---:|---:|---:|---:|
| llama.cpp Q4_K_M + MTP | 1 | 5/5 | 4 | 12.818 s | 3.221 GiB | 0 |
| llama.cpp Q4_K_M + MTP | 2 | 5/5 | 4 | 13.209 s | 3.223 GiB | 0 |
| llama.cpp Q4_K_M + MTP | 3 | 5/5 | 4 | 14.144 s | 3.223 GiB | 0 |
| mlx-lm 4-bit | 1 | 5/5 | 6 | 25.118 s | 17.467 GiB | 1 |
| mlx-lm 4-bit | 2 | 5/5 | 6 | 27.140 s | 17.430 GiB | 1 |
| mlx-lm 4-bit | 3 | 5/5 | 6 | 27.325 s | 17.392 GiB | 1 |

MLX ran the failing test before the edit and tried to read the test script outside the allowed file list. The structured tool call parsed correctly. The harness rejected the path, and the model recovered. Rapid-MLX was unnecessary because mlx-lm completed all three scored trials through structured calls.

An earlier MLX batch selected a cached Qwen reranker from the model list and was discarded. The corrected harness selected the pinned 27B snapshot and verified the model ID in every scored response. Metal warmup required a scoped Seatbelt compiler grant. Both servers stopped after their runs. The raw transcripts, gates, and server logs are in `~/.claude/docs/dev/tmp/local-model-test/` on the benchmark host.

The three trials repeat one greedy task in one warm session per backend on different days. The two configurations differ in quantization, MTP, and the number of turns and generated tokens. These results measure end-to-end task time. macOS process footprint can exclude file-backed mappings, so the memory column has limited value as a measure of total unified memory.

## Port 8002 dependency

PRD 00183 requires a healthy llama.cpp server on port 8002 with the qualified `unsloth/Qwen3.8-27B-GGUF:UD-Q6_K_XL` model. Its eligibility check also requires PRDs 00050 and 00182 in `done/`. At 12:39 CET on 2026-12-05, port 8002 had no listener. This 4-bit benchmark leaves the port 8002 gate and the 12-task Qwen versus Sonnet evaluation open. The benchmark request cited a Dec 1 briefing. The PRD establishes the runtime dependency, and the available records do not establish that it commissioned this benchmark. [PRD 00183](../prds/backlog/00183-qwen-ivan-capability-eval-v2.md).
