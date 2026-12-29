---
name: close
description: Use when someone asks "can I close?", "can we end this session?", "anything left before I exit?", or requests a final check before leaving an agent session. Also use for Herdr's automatic session check.
---

# Close

Decide whether this session can end without losing work. Never exit, kill a process or close a tab.

## Dependencies

- Python 3 for the final check. Use Git in checkouts. Missing evidence or a failed command means **KEEP OPEN**.
- Use Node and `~/.config/herdr-app/bin/plan.mjs` for plans. Checking follow-ups uses its parser at `~/.config/herdr-app/lib/plan-runner/plan.mjs`. Keep open if validation is unavailable.
- Only automatic checks require Herdr's `hc` and the current terminal. Without them, refuse automatic closure.

## Review

For an automatic Herdr question, inspect only. Do not start work, change files, run wait commands or contact anyone. Only the checker may set its receipt label. Report any needed repair as a blocker.

1. **What did we forget?** Compare the whole request, corrections, decisions and promises in earlier turns against the result. Look for an untested path, skipped check, unshipped change or missing hand-off. Recheck the original failure, reviews, CI and delivery. Recover missing context or keep open.
2. **What could we optimize?** Did we fix the cause everywhere? Compare the simplest viable alternative. Check for duplicate work, slow steps and unnecessary complexity. Fix proven gaps within scope and verify again. Drop speculative improvements.
3. Check every affected checkout, branch, staged and untracked change, commit and push. Account for other writers without touching their work. Check jobs, monitors, wake-ups, agents, approvals, unanswered questions and results still due. Verify a successor started independently, owns the remaining work and needs nothing back.
4. Reconcile all findings and follow-ups with each worktree plan, including items outside the last report. Read `docs/dev/project-management/plans/next-<branch>.md` (replace slashes with hyphens, use `next.md` without a branch). Finish authorized work. Record real, worthwhile, uncovered future work once in scope, before its first dependent step. Link existing issues or PRDs. Respect plan scope and creation rules. Use `show`, `add`, `done`, `point`, `wait`, `waits` and `check` as applicable. Leave runner ticks to the runner. Read back each saved item, owner and completion check. Verify waits and required commits. If no plan exists, follow local creation rules. Keep open if anything still lives only in chat.

## Verdict

A recorded action still owed here blocks closure. Independent future work with a verified durable home does not. Any doubt, missing record or unsent essential information blocks closure.

Run `python3 ~/.agents/skills/close/scripts/check_close.py` in each affected checkout, session directory last. Supply short evidence strings for `--result`, `--checks`, `--missed` (first answer), `--quality` (second answer), `--follow-ups` (repeat per open step, e.g. `L12` for line 12, or use `none`) and `--pending` (blocker or `none`). Use `--other-work` only to identify verified unrelated Git changes. Match printed titles to findings. Recheck after changes.

Lead the report with **SAFE TO CLOSE** only on success, otherwise **KEEP OPEN**. Include both review questions with your answers, even if nothing warrants action. Say what you checked. Name each blocker, owner, location and exit condition.

For Herdr only, append `--herdr` and its ticket to the final command after all other checks pass. Reply with exactly the checker's successful receipt line, or `HERDR-CLOSE: no, <reason>`. Never reuse a receipt.
