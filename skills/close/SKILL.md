---
name: close
description: Use when someone asks "can I close?", "can we end this session?", "anything left before I exit?", whether a finished worktree can be removed, or for Herdr's automatic session check.
---

# Close

Decide whether this session can end without losing work. The user's standalone close command and eligible plan sessions can request a Herdr review. Never exit, kill a process or close a tab.

## Dependencies

- Invoke the personal `follow-up` skill from `~/.agents/skills/follow-up/SKILL.md` in its **From close** mode. If unavailable, keep open when follow-ups need review or recording.
- Python 3 for the final check. Use Git in checkouts. Missing required evidence, a failed check or an unresolved failure of a requested action means **KEEP OPEN**.
- Use Node and `~/.config/herdr-app/bin/plan.mjs` for plans. Checking follow-ups uses its parser at `~/.config/herdr-app/lib/plan-runner/plan.mjs`. Keep open if validation is unavailable.
- Herdr requests and automatic checks require `hc` and the current terminal. An unavailable request leaves the manual verdict. An automatic check without this evidence must refuse closure.
- Kiro requests require a local V3 conversation that Herdr can match to its running process. Use the same checker flags as other agents.

## What would be lost if this session ended now?

Judge the user's request and this session's assigned step or phase. **SAFE TO CLOSE** means this session can end. Report project delivery and worktree cleanup separately. An open step, a plan pointer or a successor's existence alone never blocks closure or proves a handoff.

- **Owed here.** Keep open for unfinished work, unsaved changes, missing checks, pending decisions or approvals, a job that needs this terminal or a result this session must collect. A later step cannot excuse a push or delivery requested here, including a failed attempt.
- **Assigned for later.** Verify the owner, the open step, its inputs and completion check in the saved plan. The owner must be able to finish without this chat. For a runner handoff, verify runner ownership and the required saved state, including the next phase when applicable. The runner can tick and start the next step after this report. Do not start it or wait for it.
- **Promised start.** If this session must start a successor, verify it actually started, survives this session and took the right work with the required state and evidence. Nothing may depend on a reply or action here. A plan entry, an idle tab or a launch request alone is insufficient. Keep open for any unverified handoff.

For example, the build passed and the runner committed the plan tick. A verified later runner step delivers the branch including that tick. With nothing due here, report **SAFE TO CLOSE** and delivery pending. A step that only checks CI after a push leaves the push unassigned.

## Review

For a `parallel:` group, check `node ~/.config/herdr-app/bin/plan-run.mjs status --json`
in the plan checkout. While `state.batch` exists, even after Stop, leave the plan and
worktrees to the runner. Verify the combined commit and plan ticks if this session owns integration.

For an automatic Herdr question, inspect only. Do not start work, change files, run wait commands or contact anyone. Only the checker may set its receipt label. Report any needed repair as a blocker.

As a parallel plan worker, stay in the assigned tree. Verify the signed local commit and tests. Match your job in `state.batch` or, after integration, verify the commit and tick on the plan branch. Use `--retain` for runner-owned trees. Report follow-ups to the runner and verify required records. Leave plan edits, integration and cleanup to the runner. Never push or remove a worker branch or tree.

1. **What did we forget?** Read every user turn, including corrections after work started. Recover earlier turns from this session's history after compaction. Match each request, decision, promise and started action to evidence of completion, explicit cancellation, a verified handoff or a blocker. Look for an untested path, skipped check, unshipped change or missing hand-off. Recheck the original failure and the reviews, CI and delivery due in this phase. Missing context means keep open.
2. **What could we optimize?** Did we fix the cause everywhere? Compare the simplest viable alternative. Check for duplicate work, slow steps and unnecessary complexity. On manual review, fix proven gaps within scope and verify again. Drop speculative improvements.
3. Check every affected checkout, branch, staged and untracked change, commit and push. Account for other writers without touching their work. Check jobs, monitors, wake-ups, agents, approvals and results still due.
   Read the assistant's questions too. Check the full session, including picker calls, replies and plain text, even after a handoff or a report with `Required: none`. Account for each question separately. Cite the user's answer to that exact choice or explicitly withdraw it with the reason it no longer applies. Silence, a default, a tool acknowledgement or another agent proceeding cannot settle it.
   A pending question blocks closure even when saved in a plan. On manual review, re-ask the first pending question with its options under `Required` and give the remaining count. On automatic review, return `HERDR-CLOSE: no, <pending question>` without prompting. Never repeat a live approval request.
4. Invoke `follow-up` in **From close** mode with the findings and outstanding items from the entire session, even before a final report exists. Use **record** for a normal end-of-step or manual review. Use **inspect** for automatic Herdr questions, parallel workers and any session that cannot edit the plan. Leave runner ticks to the runner.
5. Read back the saved actions and checks in the actual branch plan. Verify waits, required commits, linked PRDs and other durable records. A note under a finished step is easy to miss. In record mode, put the remaining action in an open step. Keep open if essential information is unsent or only in chat, the record is missing or ownership is uncertain.

## Is each worktree done, delivered and safe to purge?

Inspect `git worktree list --porcelain` and each checkout used for this task. For purge, verify the destination, merge, CI and any release the user requested. A push to a topic branch alone does not prove delivery. Keep the primary checkout. For each linked tree, give the checker one of these:

- `--retain "who still needs it and why"` for verified shared or continuing work. A later plan step can own delivery and cleanup. Cite it. Never use this to excuse work still owed here.
- `--exclusive "ownership and usage evidence"` only for a temporary tree this task owns. Check other sessions, processes, jobs, plans, submodules and local files. Confirm no one needs the tree after this check. Use `--target remote/branch` for an agreed destination other than `origin/master`. The checker verifies live remote ancestry, locks, branch plans and local changes including ignored files. Keep the tree if any evidence is uncertain.

On a manual review, finish cleanup due here. Preserve local data. Clear only verified disposable artifacts you made. After all checks pass, recheck each eligible tree from a safe checkout, outside the tree being removed. Run `git worktree remove <path>` without force, then `git branch -d <branch>` only for your own delivered temporary branch. Verify both lists. Never remove an active session's directory. If cleanup must wait, verify an independent owner and durable record or keep open. Automatic Herdr checks never remove anything.

## Verdict

Run `python3 ~/.agents/skills/close/scripts/check_close.py` in each affected checkout, session directory last. Supply short evidence for `--result`, `--checks`, `--missed` (first answer) and `--quality` (second answer).

- Repeat `--decision` for every question, using `"answered: subject | user reply and source"`, `"withdrawn: subject | reason"` or `"pending: subject"`. Use short, non-sensitive references. Use `--decision none` only if no question was asked. Missing history blocks closure.
- `--pending none` means nothing still needs **this session**. Put any current obligation or unverified handoff in `--pending`. Cite the verified owner and handoff evidence in `--checks`. Never list verified future work as pending here.
- Use `--follow-ups L12` for a relevant open action on line 12. Repeat for other findings, or use `--follow-ups none` if there are none. Do not list unrelated steps.
- For a branch awaiting push, inspect all unpushed commits, including runner ticks. Keep open if this session owes the push or any commit lacks a verified later owner and delivery step. Otherwise cite that committed open step with `--planned-push L18`, even for a tick alone. Verify the push or delivery action in its title or `Do:` covers these commits and the agreed target. Cite a separate CI check with `--follow-ups`. Keep the checkout.
- Use `--other-work` only for verified unrelated uncommitted changes. Match printed titles to findings. Recheck after changes.

For manual and end-of-step reviews, put the verdict on a separate line in the same turn's report. Use **SAFE TO CLOSE** only if every check succeeds, otherwise **KEEP OPEN**. Answer both review questions even if nothing warrants action. For each tree, state completion, delivery evidence and **REMOVED**, **PURGE ELIGIBLE**, **KEEP** with reason, or **N/A**. Say what you checked. Name each blocker, owner, location and exit condition.

When a plan step asks for an end-of-step close review, add `--request-close` to the final checker call in the session directory. Report an unavailable request if the checker prints one. Herdr starts its own read-only review when the tab is out of view and the runner no longer owns it.

When the user enters exactly `$close` or `/close` on its own, use `--request-tab-close` instead in that turn's final checker call. Herdr verifies that the user entered the command, then runs its read-only review even if the current tab is in view. For conversational questions about closing, give the manual verdict.

For Herdr only, append `--herdr` and its ticket to the final command after all other checks pass. Write the checker path and ticket literally in one shell call so Herdr can verify it. Reply with exactly the checker's successful receipt line, or `HERDR-CLOSE: no, <reason>`. Never reuse a receipt.
