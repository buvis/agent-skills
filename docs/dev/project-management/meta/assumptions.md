# Assumptions: PRD 00227 (slow use-qwen tests deselected by default)

## 2: Mark the remaining hang and timeout cases slow

- Orchestrator: the split-hygiene UNUSED findings are fixture imports and older bindings; none was added by this task, none was changed.

## 3: Pass --run-slow in both CI suite steps and pin it

- Tess: a flag inside a shell comment does not count; each step named `Run the suite` in a job must carry the flag.
- Ivan: `--run-slow` goes after `-ra` on the Windows command.
- Orchestrator: the per-task review ran as a native agent, because the CLI runner cannot authenticate inside the sandbox. One LOW finding (needless f prefix in an assert message) is not fixed.

## 4: Document --run-slow in AGENTS.md

- Orchestrator: the local model server was down and codex cannot nest inside the sandbox, so Claude Sonnet implemented it.
