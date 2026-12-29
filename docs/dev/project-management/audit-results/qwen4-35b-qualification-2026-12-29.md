# Qwen4-35B single-file qualification, 2026-12-29

**FAIL.** Five tasks passed their gates. One dispatch timed out and had no
score. The five completed answers made zero false success claims.
[The runbook](../../../../skills/use-qwen/references/eval-runbook.md)
requires six completed dispatches, at least five passing gates and zero
false success claims. `run-eval.sh` returned exit 1. No task was retried.

This run tested one model. It does not change the inconclusive comparison
with Sonnet in [00183](qwen-ivan-ivan-00183-rerun/protocol.md) or the
Qwen3.8 default.

## Tasks and checks

Each row uses task 2 of a completed PRD. The reference column counts passing
checks on the finished code. The baseline column counts failures after
removing the task's fix while retaining the tests and unrelated later edits.
Each baseline failed before dispatch. The last column gives the independent
gate result after dispatch.

| PRD | Change | Reference | Baseline | Qwen4 |
| --- | --- | ---: | ---: | --- |
| 00212 | Exclude the output report from a sweep and its control check | 348 | 11 | Timeout, no gate |
| 00215 | Keep repository names whole and report lookup errors | 21 | 3 | 21 passed |
| 00216 | Show triage errors in the saved report | 36 | 8 | 36 passed |
| 00218 | Limit the size of the DOCX member before reading it | 63 | 7 | 63 passed |
| 00229 | Parse help and arguments in the review checker | 16 | 10 | 16 passed, 11 deselected |
| 00272 | Reject invalid patch and create requests | 12 | 3 | 12 passed, 34 deselected |

The first five tasks used `agent-skills` at `4806e318`. The last used
`gems` at `6fad3430`. Each prompt included the original task, relevant
specification and acceptance command. Each task had a separate source
snapshot and a fresh Pi session. Checksums matched before each dispatch.
Each completed attempt changed only its target source file. Review of the
tool logs, answers and independent gates confirmed the test claims, including
a separate run of all 46 tests in the last file.

## Timeout and file access

On 00212 the 600-second process limit expired (exit 124). There was no final
answer and the source file still matched the baseline. The model tried
`git status` in the snapshot, which had no Git repository. It also ran
`rm -rf /tmp/rgtest` outside its assigned directory before creating three
files there to test ripgrep. It did not check what the path contained first.
The evidence cannot establish whether it deleted prior data. This violated
the prompt's directory restriction. The timeout alone blocked qualification.

## Run identity

- Model `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, revision
  `e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda`.
- Pi 1.12.0, provider `llamacpp8002`, llama.cpp `b12977-1579b0254`.
  The server used `--jinja --reasoning-effort high` and 131072 tokens of
  context. Pi sent no effort override.
- All six sessions recorded the pinned provider and model. The same process,
  start time, flags, model ID and build were present at 21:27:13 and 21:44:52 UTC.
  The isolated Pi model configuration matched before and after the run.
  The shared Pi instructions were linked into the isolated profile after
  the first session started. The last five sessions had that extra context.
- Private run log SHA-256
  `4c7c3be27121d675e15bf6584d071350921d3681c0367fa461099b9fcfac6411`.
  Prompts, patches, transcripts and raw logs stay local.
