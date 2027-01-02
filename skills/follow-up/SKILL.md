---
name: follow-up
description: Use when writing, reviewing or revising a worktree plan, planning parallel work, or processing follow-ups from a report or call to action. Triggers on "worktree plan", "split the plan", "follow up", "process follow-ups", "handle the follow-ups".
argument-hint: "[worktree plan request | pasted report or item list] [drop <item numbers>]"
---

# Follow Up

For a plan request, use **Worktree planning** only. For a call from `close`, use **From close** only.

For a report, give every follow-up item one outcome: done now, tracked in the worktree plan, written as a backlog PRD, dropped with a reason, or handed back because it is outside the scope of the plan. No other item stays in the chat only.

Then make the plan true again. The session found things that the plan did not know. Test every open step against them, and leave the steps in the order in which they run.

The attention of the user is the scarce resource. Three tests keep the result small, and they are narrow on purpose:

- An item must be worth work, or it is dropped (step 1). Most follow-up items of a report are not: they name a failure that nobody saw, or they are an offer.
- A decision goes to the user only when it is irreversible or it changes direction (step 3). You make all other decisions, and you report them.
- A step waits for the user only when you cannot do it (step 3). Try it first.

A direct user invocation to process follow-ups is the user's approval for four things that other rules gate: to create the worktree plan when it is missing, to write its `Scope:` line when it has none, to change the open steps of other authors where step 4 gives a reason, and to continue from `elicit-requirements` into `create-prd` without the review stop.

## Dependencies

- Personal skills, invoked in step 8: `elicit-requirements`, then `create-prd`. When one is absent, do not write a PRD by hand: keep the item as an open plan step that names the missing skill.
- Personal skill, named and never invoked: `review-discovery-doc`. Step 8 skips it on purpose.
- Harness tool: `AskUserQuestion` for step 7. Without it, ask in plain text, one question per message.
- CLI: `git`, `rg`.
- Use `gh` for GitHub merge checks. Without it, use a verified merge commit on the target or leave the wait open.
- Optional: the plan command `~/.config/herdr-app/bin/plan.mjs` (needs `node`). Without it, add and move open steps by hand, and report each step that still needs to be marked done. Write the two parts of a wait by hand, and run each wait check yourself in the root of the checkout.
- Optional: the user's own rules for the plan format and for decisions (their instruction files, `~/.config/herdr-app/docs/worktree-plan.md`). Where they exist, they win over the short forms in "The plan" and in steps 5, 7 and 9. Two exceptions when processing follow-ups: a rule that keeps the steps of other authors as they are does not stop step 4, and a rule that asks the user for the scope of a plan does not stop step 5.

## Worktree planning

For a plan request, use this mode even without a report. Read "The plan" and
`~/.agents/skills/follow-up/references/worktree-planning.md`. Prefer independent
implementation branches in parallel worktrees. Give each branch its own plan
and leave one merge wait in the parent. Report the splits and the reasons for
serial work. An assessment alone is read-only. For edits, follow the requested
scope and plan permissions. Stop before the report workflow. Planning alone
never starts sessions or implements the steps.

## From close

When called by `close`, use only this section and the parts it names. The caller grants no extra permissions. In both modes, never split a plan or create a worktree. Take the supplied session findings and items even without a report. Use exactly one mode, **Inspect** or **Record**. Return to the caller without running the standalone workflow.

1. Apply the screening and duplicate checks in steps 1 and 2. Read the actual plan and linked records. Separate an obligation the caller must finish now from a future action a fresh session can perform with the saved information.
2. **Inspect** only reads. Never edit, run wait commands, start work or contact anyone. Skip to item 4.
3. **Record** uses "The plan" below to save each uncovered, worthwhile future action once in the existing plan. Respect scope, runner ownership and edit restrictions. Insert it before its first dependent step. Include the action, necessary context, any wait and how to verify completion. Link an existing PRD instead of duplicating it. Preserve unrelated steps and runner ticks. Validate with `plan.mjs check`, commit authorized plan changes last and read them back. Never create a plan, launch a session, write a new PRD or execute future work in this mode.
4. Return the open line numbers and titles, other verified records, drops and blockers. A plan step must give the action. Return every pending question as a blocker in both modes, even if recorded. In Record mode save the question, options and manual wait as in step 7 where permitted. Leave re-asking to the caller. Missing session evidence or an unsaved required record blocks closure.

## The plan

The plan is `docs/dev/project-management/plans/next-<branch>.md` below `git rev-parse --show-toplevel`. Write each `/` of the branch as `-`. Without a branch the file is `next.md`. When authorized to create a missing plan, give it a `# Plan for <branch>` title.

The user runs the plan from top to bottom and does not read ahead. Thus a step is a short line with its details below it, and the steps stand in the order in which they run.

### The line and the details of a step

The line names one action and its target, in the imperative: `Run PRD 00043 retry-budget`. It has at most 100 characters, marker included. All the rest goes in the details, on lines indented below the line.

Never put these in the line: a reason, a command, a list, a finding, evidence, a commit, a condition, a state, or the order ("before step 5", "after 00207"). The one exception is a short `(waiting for <who or what>)` at the end: see "A step that waits".

Write the details for a session that cannot see this conversation. Use these lines, and leave out a line that has nothing to say:

- `Wait check:` for a step that waits only: the command that tells if the wait is over, or the instructions for the person who can tell. It is the first line of the details.
- `Why:` the finding that makes the step necessary, with its source (the report, a review file, a commit)
- `Do:` the exact action: the command, the files, the proposed change
- `Check:` what proves that the step is done
- `Order:` why the step stands in its place, when that is not obvious: what it needs, or what needs it

A details line is plain text. A list line in the details (`- text`, `1. text`) is a sub-step: write one only for a part that is finished on its own.

```text
Wrong. The line holds everything, and the order is prose:

12. Operator check for 00042 (needs a token, so the user runs it): run upload.py <page id> <file> with API_TOKEN set and pgrep -fl curl during the upload, expect -H @- and no token. Do this before step 7.

Right. Inserted with: add "Check that the upload hides the token" --before 7
Then made to wait with: wait 7 "the user" --check "test -f docs/dev/tmp/00042-upload-check.txt"

7. Check that the upload hides the token (waiting for the user)
   Wait check: `test -f docs/dev/tmp/00042-upload-check.txt`
   Why: the fix of PRD 00042 ran against a fake curl only (reviews/00042-review-1.md, finding 3).
   Do: run `upload.py <page id> <file>` with `API_TOKEN` set. Run `pgrep -fl curl` during the upload. Save the curl line to `docs/dev/tmp/00042-upload-check.txt`.
   Check: the curl line shows `-H @-` and no token.
   Order: the pull request must not open while the token can show on the command line.
8. Open the pull request
```

### A step that waits

A step waits when it cannot go on until a person, another session, a job or a date gives something. A wait has two parts. `check` reports a wait that has only one of them:

- `(waiting for <who or what>)` at the end of the line. Name one thing that a reader can find: a person, a session, a PRD, a pull request, a job, a date.
- `Wait check: <command>` as the first line of the details. The command answers one question: is the wait over? Exit code 0 says yes. Each other result says that the step still waits.

Write both parts with `wait N "<who or what>" --check "<command>"`. Remove both with `wait N --end`. The command runs with `sh -c` in the root of the checkout, for 30 seconds at most, in the sandbox of the agents. It only reads: it changes no file and starts no job. Put it in single quotes when it holds `$` or a backtick: in double quotes your own shell expands it first, and the plan gets a wrong check. It is one line of at most 300 characters, in printable ASCII: put longer work in a script that the check calls. It gets a clean environment, with no login token in it.

Test the fact that ends the wait, not a sign that is near it:

| The step waits for | Wait check |
|---|---|
| a file that a person, a session or a job writes | `test -f docs/dev/project-management/reviews/00257-review-1.md` |
| the checks of a pull request | `gh pr checks 61` |
| the merge of a pull request | `test "$(gh pr view 61 --json state -q .state)" = MERGED` |
| a PRD that is done | `ls docs/dev/project-management/prds/done/00257-*` |
| a clean tree | `test -z "$(git status --porcelain)"` |
| a tool on this computer | `command -v <tool>` |
| a date | `test "$(date +%Y%m%d)" -ge 20270115` |
| an answer or an action that leaves no trace | `ask: Open the app on your phone. The list must show today's note.` |

`Wait check: ask: <instructions>` is a check that a person makes, when no command can see the end of the wait. Write it with `wait N "<who or what>" --ask "<instructions>"`. The Plan panel shows the instructions, and the person answers "Succeeded", which ends the wait, or "Not yet". Say what to do or look at, and what shows that the wait is over. The person reads only this line: name the page, the file or the button. It is one line, and it never runs. Prefer a command. Ask for a result that a command can see, such as a file, a commit, a label or a line in the plan, as the example above does. `Wait check: false` is the older form, with no instructions: `wait` refuses it.

`waits` runs the check of each open step that waits and prints what it says: `the wait is over`, `still waiting` with the reason, `ends by hand`, `no check`, or `not run` with the reason.

### The order of the steps

On every draft or revision outside **From close**, first apply the branch rules in
`~/.agents/skills/follow-up/references/worktree-planning.md`.
Keep existing branch assignments. Check the linked child plans for work already covered.
In each plan, also look for independent sessions that can start from the same commit.
Follow the parallel group rules in `~/.config/herdr-app/docs/worktree-plan.md` when available.
Give adjacent steps the same group name, for example `parallel: panels src/list tests/list` and
`parallel: panels src/tree tests/tree`. Each needs `run: session`, its own write paths and a
repeatable `check:` command. Include tests and required change logs in the paths. Keep work
serial if files, generated outputs, ports or other mutable resources overlap or a step needs a
sibling's result. Skip groups on older runners. Keep PRDs, waits and publishing out of runner groups.
Put prerequisites before the whole group and consumers after it. Never split a group with an
insertion. Recheck independence after a move. Run `plan.mjs check`. Only the runner launches a group.

Before any plan edit, inspect `node ~/.config/herdr-app/bin/plan-run.mjs status --json` in the
plan checkout when available. While `state.batch` exists, even after Stop, leave the plan and
worker trees to the runner. In a parallel worker, report follow-ups to the coordinator and
skip plan edits, starts, pushes and cleanup throughout this skill.

The place of a step says when it runs. Two questions give the place:

1. Which open step is the first that needs the result of this step? The step goes directly before it. The step that opens the pull request, or merges the branch, needs every step that changes the branch.
2. Which open steps does this step need or wait for? The step goes below all of them. A step that checks the result of the pull request (a CI job) goes below the pull request step.

When no step needs it, it goes last, or in the section that the plan keeps for such steps (for example "Later"). When the two answers contradict, an older step stands in the wrong place: move that step first.

- Insert a step with `add "text" --before N`. Plain `add "text"` puts the step last: use it only when last is its place.
- The labels of a plan read in order from top to bottom: 1, 2, 3. Never write a suffixed label such as `4a`, and never leave one. When the plan has one, or a number out of order, run `plan.mjs fix`, or put the numbers in order by hand when the command cannot.
- An insertion moves the later labels. Decide all places first. Then insert from the top of the plan to the bottom, and read the plan again before each insertion to get N. Correct each "step <old label>" in the plan: the command prints the labels that changed.
- The command cannot move a step. To move one, insert its line at the new place with `add`, move its details below the new line by hand, and delete the old line. Then run `plan.mjs fix` and correct each "step <old label>" in the plan. If it was the current step, run `point` on it.

### Changes to the file

- Read the file again immediately before each change. Other sessions and the user change it.
- Run `node ~/.config/herdr-app/bin/plan.mjs` inside the checkout of the plan. It has `add`, `done N`, `point N`, `wait N`, `waits`, `fix` and `check`. If it refuses N because N names several steps, repeat the command with the line of the intended step from its list, for example `done L52`.
- A finished step has `[x]` behind its marker, or `DONE <date>` on its line. All other steps are open.
- Never edit a mark by hand. Write and end a wait with `wait`, so that its two parts stay together. Edit the text of a line and the details by hand. Without the command, you can still add an open step in the style of its list (`- [ ] text`, or a free number) at its place.
- Change only the lines that you mean to change. Never write the whole file again: that drops what the user changed after you read it.
- Run `check` after each group of changes and make sure that it passes.

## Workflow

### 1. Collect the items and the findings

Start with the arguments or the last report's `Follow-up`, `Required` and `Waiting` lines. Always search the full session for questions asked in text and picker calls, even with no report or `Required: none`. Recover earlier turns after compaction. Check each question against the user's exact reply or an approved record. A default, silence, a tool acknowledgement or another session proceeding is no answer. Explicitly withdraw obsolete questions with reasons. Report missing history as a blocker.

Add each pending question once before screening. It is required work. If there is no report, list or pending question, say so and stop.

Number the items and keep the numbers to the end. `drop 2 4` in the arguments drops those items. An assumption that the report offers for change needs no action: drop it unless the arguments change it.

Then collect the findings: all that the session learned after the steps of the plan were written. Read the whole report, not only its list, and go through the session:

- what is done now, with its commit or its check
- what failed, was skipped, did not run, or was worked around
- what the user decided
- what proved false: an assumption, a cause, an estimate, a name, a path, a count
- what is new: a blocker, a risk, a dependency between two pieces of work

A finding that needs new work, and that no line of the list names, is an item too: give it a number and quote its source. A finding that only changes steps of the plan is not an item: step 4 uses it.

Then test each item that is beyond the requested work (a follow-up, a finding, an idea): is it worth work? A `Required` or `Waiting` line that is a part of the requested work is not tested. It is a part when the request, the PRD or the plan of the work names it. The test comes before the sorting of step 3: it applies also to an item that is a decision or a wait. An item stays only when all three are true:

1. **It is real.** It happened, or it is on a path that the user or a job runs today. These are not real: "could", "if it happens again", "one day", a failure that nobody saw, a capability that nobody asked for.
2. **Its harm is larger than its work.** Harm is lost data, a wrong result, a blocked run, a security hole that someone can reach today, or time that the user loses again and again. These are not harm: a cosmetic point, a matter of style, a low-severity review finding, more hardening on a path that already fails safely.
3. **Nobody decided against it.** An item that the user or a recorded decision rejected stays rejected.

Drop each other item with the reason `not worth the work` and the test that it failed. Give it no step and no PRD "for the record": its line in the report is its record. A drop does nothing: it never performs the action of the item. Three more rules:

- An offer ("say so if you want X") is not an item, but X is. Test X in the same way. When X passes, steps 2 and 3 take it: an X that is irreversible is a Decision.
- A check that the work requires (a test, a review lens, an acceptance check) and that did not run is not tested for worth. Run it now when you can. When only the user or a job can run it, it is a Waiting item. Another check that did not run is tested like each item.
- An item that the user wrote in their own words passes the test: it is a request.

When there are no items, do steps 4, 5 and 9 only.

### 2. Remove duplicates

For pending questions, merge duplicate records only. Reuse the open step and keep the question. An agent's plan or completed work cannot supply the user's answer.

Read the plan. Then search for each item, by its file names and key terms, with `rg` in:

- the open steps of the plan and the child plans linked from its merge waits
- `docs/dev/project-management/prds/` (`backlog`, `wip`, `hold`, `done`)
- `docs/dev/project-management/intake/new/` and `docs/dev/project-management/autopilot/deferred/`, when they exist

| Finding | Action |
|---|---|
| An open step, an open PRD or an intake item covers the item | Drop it. Cite what covers it. |
| The code or a done PRD shows that it is done | Drop it. Cite the evidence. |
| A backlog PRD covers a part of it | Add the rest to that PRD in step 8. Do not write a new PRD. |
| A PRD in `wip/` covers a part of it | Leave that PRD as it is. The rest stays an item. |
| Two items overlap | Merge them into one item under the lower number. The other number gets the outcome `dropped`, covered by that item. |

An open step covers the item when it asks for the same work. An open step that only notes the item does not cover it: it gives no action, no PRD and nobody that the item waits for. Keep the item, sort it in step 3, and use that step again in step 5. Do not add a second step.

### 3. Sort each item

Use the first row that fits.

| Kind | Test |
|---|---|
| Decision | The user must choose, for one of two reasons. The action is irreversible: you cannot undo it with your tools (a deletion with no copy, a destructive change to shared or production data, a force push, a release or other publication, a message or data to other people, a purchase, a change of access), and no decision that the user made or approved covers this exact action. A step or a PRD that an agent wrote is not such a decision. Or the choice changes direction: the goal, the scope that the user stated, a recorded decision (a PRD, an ADR, an approved design, the `Scope:` line of the plan), or a cost of a new kind. |
| Waiting | You cannot do it, also after the attempt below. A guard refuses it on purpose (an approval with a PIN, a credential, a login), it is in the physical world or in an account that only the user opens, or it needs the eyes of the user and no screenshot, test or measurement can stand in. Or it needs a fact that only the user has, and no safe default lets the work go on: the action of the step is to give that fact. Or it waits for another session or a job: you can check its state, but you cannot end the wait. |
| Now | It is in the scope of this worktree, and you can state now the exact change with the check that proves it, or the exact check to run. It is reversible, or a decision of the user on record covers the exact action: then verify the facts first, and say in the report what it deleted, sent or published. A choice that is not a Decision belongs here. |
| PRD | All other items: work that is too large or too unclear to state as one change. |

All choices that the Decision row does not name are yours, also a matter of taste and a choice between two designs. Test the action, not its topic: an edit to a file is reversible, also when the file is a requirement or a security design. One limit: fix the work, not the requirement that it fails. Take the option that the evidence supports best. When two are equal, take the more reversible one, then the simpler one. An option that keeps a recorded decision is not a change of direction: take it. When you can make an action reversible first (the trash in place of a deletion, a checked copy), do that: it is then not a Decision. Step 9 reports each choice.

Try an item before you sort it as Waiting:

- Run the command that it names, when the command only reads or the plan names it.
- Check the state of a job, a pull request or another session yourself. Ask the other session when the host lets sessions talk.
- Start the fresh session that the next step needs, when the host lets you. Use the launcher of the user's own sessions, and give the session only the command of the step. The step then waits for that session, not for the user.
- Drive the running app and read a screenshot, where the item asks the user to look.

Three limits. Do not try an action that the Decision row names. Do not test an approval, a credential or a login: such an item is Waiting without an attempt. Stop at the first refusal (a permission denial, an approval tool, a sandbox), and do not try another route.

Only what is left after the attempt waits for the user. The user is not a messenger: a step that waits for the user to say that a job finished waits for the job.

The scope of a worktree is the purpose of its branch: read the plan title, its steps, the PRDs that it names and the branch name. On the default branch the scope is the whole repository.

The scope of the plan can be narrower. It is the `Scope:` line of the plan, when the plan has one. Without that line it is the scope of the worktree: step 5 writes it into the plan as the `Scope:` line, without a question, and step 9 reports it. Step 5 uses the scope.

An item for another repository goes to that repository: run step 8 there when the user owns it. When this session cannot write there, the item is Waiting: it waits for a session in that repository. Put the evidence and the proposed change in the details of its step, so that the other session needs nothing from this conversation. When the item is outside the scope of the plan, step 5 gives it no step, and the report carries the same text. A report to other people (an issue in a repository that the user does not own) is a Decision.

### 4. Re-assess the plan

Use "The order of the steps" to identify independent implementations for step 5
even if no new items remain. Keep assigned work out of the parent's Now items.
Check the linked branch before treating its work as missing.

The steps of the plan are older than the findings. Do not trust a step because it stands in the plan. Read the whole plan and work in two directions. First take each finding and find the steps and the notes that it touches. Then take each open step and answer these questions, with the findings, the code and the PRD folders as evidence:

| Question | When the answer is no |
|---|---|
| Is its work still open? | Finish it with `done N`. Add a details line with the evidence: the commit, or the PRD in `done/`. A step that is done in part stays open: say in its details what is done and what is left. |
| Is its reason still true? | It is obsolete. End its wait, when it has one (`wait N --end`). Put `(obsolete)` at the end of its line. Then finish it and add the details line `Obsolete <date>: <the finding>`. |
| Are its line and its details still true: names, paths, commands, counts, states, what it waits for? | Correct them. |
| Can it run in its place, with the results of the steps above it only? | Note the move: step 5 makes it. If a step is missing above it, the missing step is a new item. |
| Is its line short, with the details below it? | Shorten the line and move the rest to the details. |
| Does it serve the scope of the plan? | Leave it as it is. Name it in the report, for the user to decide. When its details record that the user keeps it, do not name it again. |
| Can it go on without the user? (It is not a `Decide:` step, and it does not wait for the user.) | Test it as step 3 tests a new item. When it stays the user's, leave it. A choice that is yours: make it, write `Decided: <choice>. Why: <reason>. Undo: <how>.` into the details, and go on with the step as Now or PRD. An action that you can do: do it as a Now item in step 6. A state that you can check: check it, and correct what the step waits for. |

Test the notes of the plan (the lines that are not steps) in the same way, and correct a note that a finding made false. Never change a `Scope:` line.

Then revise the waits. A wait is a claim about the world outside the plan, so it goes stale without a change to the plan. Run `waits` and act on each result:

| Result | Action |
|---|---|
| `the wait is over` | End the wait with `wait N --end`. The step can go on: name it in the report, or sort it in step 3 when this run can do it. |
| `still waiting` | Read the wait again. Correct who or what it waits for. Correct a command that no longer tests the fact that ends the wait. |
| `ends by hand` | Check for the user's answer to this exact question. Carry unanswered decisions into step 7, even if only the plan mentions them. For other manual checks, look for the result without asking. Keep unresolved waits for step 9. Supply missing instructions with `wait N "<who or what>" --ask "<instructions>"`. |
| `no check` | Write the check: `wait N "<who or what>" --check "<command>"`, or `--ask "<instructions>"` only when no command can see the result. |
| `not run` | The line gives the reason. A check that is too long or holds a character that is not printable ASCII: write a short check with `wait N`. A shell outside the agent sandbox with no launcher: read the command, and run it yourself only if you would run it as your own command. |

A step that waits for something that its line does not name gets its wait in the same way.

Then read the open steps from top to bottom, as the user will run them:

- Does each step have what it needs when its turn comes?
- Do the open steps, done in this order, reach the purpose of the plan? A gap that a finding shows is a new item: give it a number and take it through steps 2 and 3. Do not add a step that no finding supports.

Limits:

- Each change needs evidence. Check a doubt before you act on it: read the code, run the check. A doubt that stays open changes nothing: name it in the report.
- Change only the lines that a reason names. Do not rewrite the plan.
- Never delete a step, and never change a finished step. A move is not a deletion.
- A move or a shorter line keeps what the step asks. Keep the words of its author where they are correct.
- Leave a step that another session works on now. Name in the report what you found about it.
- Keep a list of the changes, each with its reason, for the report of step 9.

### 5. Move and add the steps

Before work on any item, make the moves that step 4 noted, and add one open step for each Decision, Waiting and PRD item. A session that stops in the middle then loses nothing. Do both in one pass from the top of the plan to the bottom.

When the plan states no scope (no `Scope:` line and no scope-guard step), write a `Scope:` line below its title first: one line that states the scope of the worktree as step 3 defines it, from the title of the plan, the branch name and the PRDs that the plan names. On the default branch it is `Scope: the whole repository`. Do not ask for it, and do not write it wider or narrower to move an item in or out. The user corrects it when it is wrong.

Test each item against the scope of the plan before you add its step. An item outside the scope gets no step, because the user decides what enters the plan:

- A PRD item still gets its PRD in step 8. The PRD is its record.
- A Decision item is still asked in step 7 when the session is attended. Its answer makes it Now or PRD.
- Every other item gets the outcome `out of scope`. Write the line and the details that its step would have to `docs/dev/tmp/follow-up/out-of-scope-<slug>.md` now, so that a session that stops loses nothing.

Give each step its place, its line and its details as "The plan" says:

- Decision item: `Decide: <the subject in a few words>`. The details hold the question. Step 7 adds the options and the answer.
- Waiting item: add the step with its action as the line. Then make it wait: `wait N "<who or what>" --check "<command>"`. The line reads `<action> (waiting for <who or what>)`. The details say what that person or job must do, and what continues after it.
- PRD item: `Write PRD: <title>`, at the place where the PRD must run.

Transfer ready implementations as in "The order of the steps". Keep steps for
PRDs that still need writing here until step 8 has saved them.

Run `check`. Then read the open steps from top to bottom once more: each step stands below what it needs and above what needs it. Make sure that `>>>` is on the step in work, or else on the next step to do: `point N` moves it.

### 6. Do the Now items

Do them one at a time: make the change, run its check, commit. When an item is larger than it looked (the work is too large or too unclear to state as one change, or the check cannot pass), sort it again and add its plan step. A design choice that appears is yours unless the Decision row names it: make it and go on. New follow-up items that this work finds get a number and go through steps 2, 3 and 5.

### 7. Ask the decisions

Most runs ask nothing. Before the first question, test each Decision item against step 3 once more, and merge the questions that one answer settles. More than two questions is a sign of a wrong sort, not a limit: ask each one that still fits the Decision row. Never make an irreversible choice or a choice of direction yourself to lower the count.

Research each decision before you ask, so that the options are concrete. Ask one question per message, the most blocking first:

- Give the background first, in plain words: enough to decide without the session history.
- Give three or more real options when they exist, each a different approach. When fewer exist, give them and say so. "Do nothing", "skip" and "you specify" are not options.
- Give each option three lines and no other body. Each starts a new line and has a bold label: `**Good:**`, `**Bad:**`, `**Ugly:**` (the hidden cost or the long-term cost). One sentence each. Repeat the card as plain text, without `**`, in the question text of the picker, each line on its own line. An option description breaks on a newline: keep it to one short line.
- The recommended option is number 1, with its reason. Use the same numbers and the same order in the text and in the picker.
- Say how many decisions remain.

Before asking, save the question and options on its open step. Use `wait N "the user" --ask "Decide: <question>"` when the plan permits. Keep existing unrelated waits. Re-ask the first unanswered choice with the original options in an attended session. Do not duplicate a live prompt or approval. Keep the wait until the user answers or the question is explicitly withdrawn. Continue independent work only.

Record each answer and its source or each withdrawal and its reason before ending the wait. A withdrawal grants no permission. Sort answered items again as Now or PRD. Do a Now item as in step 6.

In an unattended session, do not ask. Keep the same manual wait. Put the background and the options in the details of the `Decide:` step, in the same form. Start each option, and each of its `**Good:**`, `**Bad:**` and `**Ugly:**` lines, on a plain line of its own (`Option 1 (recommended): ...`), not on a list line.

### 8. Write the PRDs

Group items that share a cause or a module into one PRD. Write the smallest PRD that removes the harm that step 1 found: no part for a case that did not happen. For each PRD:

1. Run `elicit-requirements` with the item text and what this session knows. Ask only for a fact that only the user has and that changes what gets built. Write each other gap into the Discovery Log as `Assumption (not asked): <text>`, and have `create-prd` mark each contract detail that rests on one with `(guess)`.
2. Run `create-prd` on its discovery document. Skip `review-discovery-doc`, and say so in the report. Have `create-prd` put a `Scope:` line below the title, beside `Source:`, with no backticks in it:
   - `Scope: worktree <branch>` when the PRD belongs to the purpose of this branch and this is not the default branch. Build it in the worktree of that branch only.
   - `Scope: repo` for all other PRDs. Such a PRD is not tied to a worktree: do not build it on a branch that has another purpose.
3. When the item has a plan step, change its line to `Run PRD <NNNNN> <slug>`. A PRD outside the scope of the plan has no step: the outcome line of the report names it.

For an overlap from step 2, edit the backlog PRD in place and commit it where `create-prd` commits PRDs. When one of the two skills stops the save (an autopilot run is active, the tree is dirty), leave the draft where the skill left it. Change the line of the step to `Save PRD draft: <title> (waiting for <blocker>)` and give the path of the draft in its details. When one of the two skills is absent, the line is `Write PRD: <title> (waiting for the <name> skill)`. Write each of these waits with `wait`, with a check that tests the blocker: `test -z "$(git status --porcelain)"` for a dirty tree, `--ask "<instructions>"` when no command can test it. The outcome of both is `waiting`.

### 9. Close

Repeat the worktree planning check after adding or changing PRD steps. Count each
moved step only in its child plan. Report each branch, its plan and its merge wait,
or the reason the implementation stays serial.

The work of steps 6 to 8 changed what is true. Answer the questions of step 4 once more for the open steps: the commits, the answers and the PRDs of this run are findings too. Make a move that they require at once. Finish the steps that are done. Run `waits` once more: end each wait that is over, and make sure that each step that this run left waiting has its wait. Make sure that `>>>` is on the step in work, or else on the next step to do: `point N` moves it.

Run `check`. Then search for step lines of about 100 characters and more:

```bash
rg -n '^\s*(>>> )?([0-9]+[a-z]*[.)]|[-*+]) .{97,}' docs/dev/project-management/plans/next-<branch>.md
```

Shorten each open step that it prints, and move the rest to its details. Leave the finished steps.

Commit the plan last. When the commit holds the plan only, its message is `docs(plan): update worktree plan`.

Report one line for each item number, with exactly one outcome:

- `done`, with the commit, or with the result of a check that changed no file
- `dropped`, with what covers it, or with `not worth the work` and the test of step 1 that it failed
- `waiting`, with who or what, the wait check, and the plan step
- `prd`, with the number and the scope
- `out of scope`, with the part of the scope that excludes it, and the path of the file that step 5 wrote. Do not print its text for a copy from the terminal: a long line breaks where the terminal wraps it. When a later run gets the same item, give the same file again.

The count of outcome lines equals the count of items. Then write one line for each choice that you made in place of a question to the user, whatever the outcome of its item: `Decided: <choice>. Why: <reason>. Undo: <how>.`

Then say what stays open, where the report says what the user must do (the call to action, when the rules of the user have one):

- Required of the user: recheck the session for pending questions, including those without a plan step. Give the first question with its options and the remaining count. Include open user actions that can run now, one at a time, with the `Do:` action and current wait result. Never write `Required: none` while a question or such an action remains.
- Waiting: each open step that waits for a session, a job or a date, with who or what, and where to check it.
- Follow-up: the `out of scope` items only. All other items have their outcome.

Then report the plan:

- one line for each change that steps 4 and 9 made to a step or a note that this run did not write: what changed, and the reason. When they changed nothing, say that the plan was re-assessed without a change.
- the `Scope:` line, when this run wrote it
- each doubt that stayed open, and each step outside the scope
- each open step that waits: who or what it waits for, its check, and what the check says now
- the current step as it is written, with its state: not started, in work, or waiting for <who or what>
