---
name: close
description: Use when someone asks "can I close?", "can we end this session?", "anything left before I exit?", whether a finished worktree can be removed, or for Herdr's automatic session check.
---

# Close

Decide whether this session can end without losing work. Never exit, kill a process or close a tab.

## Dependencies

- Python 3 for the final check. Use Git in checkouts. Missing evidence or a failed command means **KEEP OPEN**.
- Use Node and `~/.config/herdr-app/bin/plan.mjs` for plans. Checking follow-ups uses its parser at `~/.config/herdr-app/lib/plan-runner/plan.mjs`. Keep open if validation is unavailable.
- Only automatic checks require Herdr's `hc` and the current terminal. Without them, refuse automatic closure.

## Review

For a `parallel:` group, check `node ~/.config/herdr-app/bin/plan-run.mjs status --json`
in the plan checkout. While `state.batch` exists, even after Stop, leave the plan and
worktrees to the runner. Keep open until you verify the combined commit and plan ticks.

For an automatic Herdr question, inspect only. Do not start work, change files, run wait commands or contact anyone. Only the checker may set its receipt label. Report any needed repair as a blocker.

As a parallel plan worker, stay in the assigned tree. Verify the signed local commit and tests. The runner owns plan edits, integration and cleanup. Use `--retain` with that ownership. Report follow-ups to the runner. Keep open pending integration and confirmed records. Never push or remove a runner-owned tree.

1. **What did we forget?** Read every user turn, including corrections after work started. Recover earlier turns from this session's history after compaction. Match each request, decision, promise and started action to evidence of completion, explicit cancellation or a blocker. Look for an untested path, skipped check, unshipped change or missing hand-off. Recheck the original failure, reviews, CI and delivery. Missing context means keep open.
2. **What could we optimize?** Did we fix the cause everywhere? Compare the simplest viable alternative. Check for duplicate work, slow steps and unnecessary complexity. Fix proven gaps within scope and verify again. Drop speculative improvements.
3. Check every affected checkout, branch, staged and untracked change, commit and push. Account for other writers without touching their work. Check jobs, monitors, wake-ups, agents, approvals, unanswered questions and results still due. Verify a successor started independently, owns the remaining work and needs nothing back.
4. Reconcile all findings and follow-ups with each worktree plan, including items outside the last report. Read `docs/dev/project-management/plans/next-<branch>.md` (replace slashes with hyphens, use `next.md` without a branch). Finish authorized work. Record real, worthwhile, uncovered future work once in scope, before its first dependent step. Link existing issues or PRDs. Respect plan scope and creation rules. Use `show`, `add`, `done`, `point`, `wait`, `waits` and `check` as applicable. Leave runner ticks to the runner. Read back each saved item, owner and completion check. Verify waits and required commits. If no plan exists, follow local creation rules. Keep open if anything still lives only in chat.

## Is each worktree done, delivered and safe to purge?

Inspect `git worktree list --porcelain` and each checkout used for this task. Verify the destination, merge, CI and any release the user requested. A push to a topic branch alone does not prove delivery. Keep the primary checkout. For each linked tree, give the checker one of these:

- `--retain "who still needs it and why"` for verified shared or continuing work. Report what remains and who owns it. Never use this to excuse unfinished delivery, an unknown owner or cleanup still owed here.
- `--exclusive "ownership and usage evidence"` only for a temporary tree this task owns. Check other sessions, processes, jobs, plans, submodules and local files. Confirm no one needs the tree after this check. Use `--target remote/branch` for an agreed destination other than `origin/master`. The checker verifies live remote ancestry, locks, branch plans and local changes including ignored files. Keep the tree if any evidence is uncertain.

On a manual review, finish cleanup yourself. Preserve local data. Clear only verified disposable artifacts you made. After all checks pass, recheck each eligible tree from a safe checkout, outside the tree being removed. Run `git worktree remove <path>` without force, then `git branch -d <branch>` only for your own delivered temporary branch. Verify both lists. Never remove an active session's directory. If cleanup must wait, verify an independent owner and durable record or keep open. Automatic Herdr checks never remove anything.

## Verdict

A recorded action still owed here blocks closure. Independent future work with a verified durable home does not. Any doubt, missing record or unsent essential information blocks closure.

Run `python3 ~/.agents/skills/close/scripts/check_close.py` in each affected checkout, session directory last. Supply short evidence strings for `--result`, `--checks`, `--missed` (first answer), `--quality` (second answer), `--follow-ups` (repeat per open step, e.g. `L12` for line 12, or use `none`) and `--pending` (blocker or `none`). Use `--other-work` only to identify verified unrelated Git changes. Match printed titles to findings. Recheck after changes.

Lead the report with **SAFE TO CLOSE** only on success, otherwise **KEEP OPEN**. Answer both review questions even if nothing warrants action. For each tree, state completion, delivery evidence and **REMOVED**, **PURGE ELIGIBLE**, **KEEP** with reason, or **N/A**. Say what you checked. Name each blocker, owner, location and exit condition.

For Herdr only, append `--herdr` and its ticket to the final command after all other checks pass. Write the checker path and ticket literally in one shell call so Herdr can verify it. Reply with exactly the checker's successful receipt line, or `HERDR-CLOSE: no, <reason>`. Never reuse a receipt.
