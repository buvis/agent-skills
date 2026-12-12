# Plan for PRD 00183 and the Agoge follow-up

Status checked 2026-12-13 on `agent-skills` `master`.

## Done

- [x] **00050 closed after cycle 5.** The operator waived the unmet Phase 0 criterion in `7bc190a`. The archive records an inconclusive result. The adjudicated headline stays Qwen 4/5, Sonnet 5/5. The stricter scores (3/5 and 4/5) use requirements withheld from the candidates.
- [x] **Follow-up branch merged and removed.** `c715fa1` brought in 00182, 00183, and the 4-bit benchmark note. The old branch and worktree are gone. The matching 00050 scratch files are in `.trash` except for the calibration directory.
- [x] **00182 shipped.** `a172a23` is on `origin/master` with the `side_effects` and `coverage` vet checks. The cycle-5 gate for 00050 recorded 5,078 passed, 0 failed, and 12 skipped at `930db94`.
- [x] **00183 design and planning are in place.** Batch `202612102227` is in build. Work item 1 of 5 is done.
- [x] **Twelve tasks sealed and vetted** (4 repos, Python and Bash, kind order single, single, multi, multi, three times). Evidence is in `~/.local/state/agent-evidence/00183/ivan-run/`.
- [x] **Qwen4-35B approved** in `approved-models.txt` (`367d33f`, user decision 2026-12-13). The PRD and design use `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.

## Resume 00183

1. [x] Continue batch `202612102227` from its saved build state.
2. [x] Seal and vet 12 fresh tasks.
3. >>> Verify the server on port 8002 before dispatch. It now serves Qwen4-35B (PID 57349, 2026-12-13). Warrant request `4a4f2c595e15d91fa5c0b55daf90c841` for `ps` is waiting for the user. Check `--reasoning-effort medium`, then record the listener PID, start time, and launch flags in `protocol.md` and `server-continuity.txt`. Keep `docs/dev/tmp/00050-qwen-ivan-calibration/start-qwen.sh` through 00183 closeout.
4. Run the planned Qwen and Sonnet comparison. Record the server identity again after the run. Stop if continuity fails.
5. Review the diffs blind with `codex-run.sh`. Record the backend and model per review. Use the approved OpenAI-family fallback route if needed. Record a shortfall if neither route qualifies.
6. Render the report, verify the private archive and restored copy, and commit the sanitized evidence bundle. Hand off to a fresh session for the full Autopilot completion review.

## Independent follow-up

- Resume `/run-agoge --resume docs/dev/project-management/audit-results/agoge-2026-12-06.md` at finding 26 of 34. The local minutes cover findings 1–25. File the accepted items still marked pending and track the agent-plugins issue for finding 7 separately.
- Backlog now holds PRDs 00200-00228 (all from the agoge 2026-12-06 walkthrough). `wip/` holds 00183 only. `hold/` is empty.
- Qualify Qwen4-35B with its own eval, since its registry line has no eval behind it. PRD 00183 is the first evidence.
- For a later batch, optionally set `_AUTOPILOT_COORDINATOR_EFFORT=high` when launching `autoclaude`.
