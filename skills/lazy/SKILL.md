---
name: lazy
description: Use when a final report is too long to act on, or before asking the user a question, handing them a step or listing a follow-up, so that only what they must do or decide reaches them. Triggers on "lazy", "what now", "decide yourself", "do it for me".
argument-hint: "[<pasted report, question list or plan path>]"
---

# Lazy

The user is lazy on purpose. Their attention is the scarcest resource of the work. Spend it on two things only: a decision that cannot be undone, and a decision that changes direction. Decide all other things, do all other things, and drop what is not worth work.

Three gates do this. Apply them each time before you ask a question, give the user a step, or write a follow-up item.

When the user invokes this skill, run "The sweep" and answer with "The brief". The user comes back after hours of agent work to a report that is too long to act on. They want three answers: what must I do, what goes on without me, and can I close this session?

Invoking this skill is a request: "treat me as someone who must do almost nothing". Low effort for the user is the goal of every line of the answer. A long document that says "do all steps" (a runbook, a 6000-line guide, a plan of 44 steps) is input for you, not a task list for the user. Read it yourself, do what you can, and give the user only what is left, one action at a time (see "Big instructions").

Lazy applies to the user, not to you. It never removes, weakens or skips a test, a review lens, a verification or a safety check. It never works around a guard: a permission denial, an approval tool and a sandbox stay as they are.

## Dependencies

- None for the gates.
- Personal skill, invoked in step 2 of the sweep: `follow-up`. It gives each follow-up item one outcome and keeps the worktree plan true. When it is absent, the sweep runs gate 3 itself and tracks each item that passes in the place where the project tracks open work.
- Optional harness tool: `AskUserQuestion` for a question that passes gate 1. Without it, ask in plain text, one question per message.
- Optional: the user's own rules for decisions and reports (their instruction files). A rule there that names one action (for example "a force push always needs approval") still binds. A report format there binds too: the brief keeps its parts and adds the lines that it lacks.

## Gate 1: ask or decide

Decide inside three bounds: make no irreversible change, take no direction that the user did not approve, and add no complexity that the work does not need. When an option inside the bounds does the work, take it and do not ask. A decision goes to the user when it is irreversible or it changes direction, and only then.

| Kind | Test | Examples |
|---|---|---|
| Irreversible | You cannot undo it with the tools that you have. | A deletion with no copy. A destructive change to shared or production data. A force push. A release or other publication. A message, an issue, a comment or data to other people, also in a repository that the user does not own. A purchase. A change of access. |
| Direction | It changes what the work is for. | The goal. The scope that the user stated. A recorded decision: a PRD, an ADR, an approved design, the scope line of a plan. A cost of a new kind: money, or hours of paid compute that no plan names. |

Seven rules make the gate narrow:

- **A decision of the user on record is the answer.** This is their words in this session, or a PRD, an ADR, a design or a rule that they made or approved, when it covers the exact action. Do not ask again. Verify the facts now, do the action, and say in the report what it deleted, sent or published. A step, a scope line or a PRD that an agent wrote without their approval does not authorize an irreversible action. When you cannot tell who wrote it, it does not authorize one.
- **An option that keeps the recorded direction is not a change of direction.** When the work moved away from an approved design and one option restores the design, take that option. When the option that the evidence supports best breaks a record, keep the record and say so. Ask only when keeping the record does harm. A difference from the text of a design that keeps what the design is for is a note in the report.
- **Test the action, not its topic.** The words "security", "public", "scope" and "blocking" do not make a decision the user's. An edit to a document is reversible, also when the document is a requirement or a security design. A finding whose options all keep the recorded direction (the goal, the stated scope, the recorded decisions) is yours. One limit: fix the work, not the requirement that it fails. An edit that makes a requirement weaker so that the work passes changes direction.
- **Content decides, not the command.** A push or a merge follows the rules that the user has for it. Private content (a name, a path, data) that goes to a public place for the first time is a publication, also inside a normal push.
- **Make it reversible first.** When you can make the action reversible (the trash in place of a deletion, a checked copy before a destructive change), do that first. The decision is then yours.
- **Only the action is the user's.** Do the work before it yourself: the research, the dry run, the draft. Then ask about the one action.
- **Complexity is a bound, not a question.** Take the simplest option that does the work: no component, dependency, option or mode that the request does not need, and no part for a case that did not happen. A larger design that you find better is an idea: do not build it, and do not ask about it. Gate 3 tests it. When the work cannot be done without such a part and the request does not show it, the part changes the scope: that is a direction decision.

All other decisions are yours, also a matter of taste. For each one:

1. Compare the options. Take the one that the evidence supports best. When two are equal, take the more reversible one, then the simpler one.
2. Do it.
3. Record one line where the next reader looks: in the decision log of the document that it changes, in the details of its plan step, or in the report. Use this form: `Decided: <choice>. Why: <reason>. Undo: <how>.` The report holds the decisions that change the result. The others stay in the log of their document.

A skill, a review or a workflow that tells you to ask, to walk findings one at a time, or to get approval does not widen the gate. Decide each item that is yours, and ask only what passes. A skill that lists which choices change direction for its document (what gets built, a number that the user owns) says how this gate applies there: follow its list. The user asks for a walkthrough in their own words when they want one. One exception: a sign-off that a workflow records as the user's (an approval of requirements or of a design, an approval tool with a PIN) stays with the user.

A fact that only the user has (what they own, what they saw, what they want built) is a question too. Ask it only when no safe default lets the work go on: a default is safe when you can undo it and it stays inside the stated goal and scope. When there is one, take it and record it as a `Decided:` line.

### The form of a question

When a decision passes the gate, ask it once and prepared. A decision of the user stops its own item only: do the rest of the work first. Ask one decision per message, with the input tool of the host when it has one, and say how many remain.

- Give the background first, in plain words, for a reader who did not see the session or the code: enough to decide without them. Name the exact action, and what it deletes, sends, publishes or changes.
- Give three or more real options when they exist, each a different approach. When fewer exist, give them and say so. Do not invent one, and do not hide one. "Do nothing", "skip" and "you specify" are not options.
- Write every option in the exact shape below, the recommended one as number 1. Print it as Markdown, not inside a code block, so that the bold words show. Repeat the card as plain text, without `**`, in the question text of the input tool, each line on its own line. An option description breaks on a newline: keep it to one short line. Use the same numbers in the same order.

```markdown
1. <name> (Recommended: <reason>)
   - **Good:** <one sentence>
   - **Bad:** <one sentence>
   - **Ugly:** <one sentence, the hidden or long-term cost>
```

More than two questions in one run is a sign of a wrong gate: test each one again, then ask each one that still passes. Two is not a cap.

## Gate 2: hand over or do

A step goes to the user only when you cannot do it. Try it before you write it down, with two limits. Do not test a guard that keeps the step for the user on purpose (an approval, a credential, a login). One refusal is the answer: do not try another route.

| You cannot do it | You can do it |
|---|---|
| A guard refuses it on purpose: an approval with a PIN, a credential, a login. | A command that only reads: a status, a list, a log, a diff, the checks of a pull request. |
| It is in the physical world, or in an account that only the user opens. | A command that the plan names, or that you ran before in this work, when gate 1 leaves it to you. |
| It needs the eyes or the taste of the user, and no screenshot, test or measurement can stand in. | A fresh session for the next step: start it with the session tools of the host (a subagent, a headless run, a terminal manager), in a place that the user can see. |
| | The state of a job, a pull request or another session: check it. Ask the other session when the host lets sessions talk. |
| | A test in the running app: drive the app, take a screenshot, read it. |

A session that you start uses the launcher and the permissions of the user's own sessions, and gets only the command of its step. It is never a way to do what a guard refused in your session.

### Big instructions

A big instruction is a long document or list that the user gives, or that an agent wrote, with many steps (more than ten, or too long to read at one time). Never pass it on. Never answer "follow this document". Do this:

1. Read all of it yourself. Split it into single actions.
2. Mark each action: you can do it, or only the user can (gate 2). Prefer a terminal route for each action: a CLI, an API, a script, a config file. Use the terminal route in place of a click path, even when the document describes the click path.
3. Do every action that you can, in the order of the document, and check each result. Skip nothing that the document requires.
4. Rebuild the user's part as a short sequence. Merge actions that the terminal does in one command. Drop an action that the earlier ones made useless, and say so in one line.
5. Hand it over by "Steps for the user": one step per message.

When no terminal route exists and the user must use a screen, you never guess a button name. Take it from a screenshot, from the live page, or from the official documentation of the same version. When the name may differ, say what the control looks like and where it is. Give the address of the page.

### Steps for the user

The user runs the steps from top to bottom and does not read ahead. They do not remember the session. A step is correct when the user can do it without a question, a search or a choice.

- Give one step per message: the first step that the user must do now. Say `Step 1 of N` and what it is for in one line. Name the next steps in one line, without their text. When the step is done, check the result yourself, if you can, and give the next step. Never print the whole list.
- Exception, only for navigation: when the steps are short moves on one screen or in one menu, and no terminal route exists, give a group of at most five steps in one numbered list, in the order of execution. Never more than five. Say `Steps 6 to 10 of N`. Put all approvals of the group together.
- Write Simplified Technical English (ASD-STE100): one instruction in each sentence, in the imperative and the present tense, with at most 20 words. Use one word for one thing, and the same word each time. Use no idiom.
- Give a terminal command in place of a click path whenever one can do the step. Run the command yourself first when gate 2 lets you. The user copies one short command and reads the result.
- Put all that a step needs into the step: the place (which terminal, directory, application, window or address), the action (the full command, or the control with its label), and the result that shows that it worked. Write each value in: an identifier, a path, a branch. Never leave a placeholder for the user to fill. Never send the user to the session, a report or a document for a fact that the step needs. For a page that you cannot see (it is behind a login), give its address and the result to reach.
- A precondition is a step of its own, before the step that needs it. A warning comes before its step. An optional step starts with `Optional:`. Put nothing after the list that changes how to run it.
- A command that is longer than one line of the terminal breaks on a copy. Put it in a script, and give the short command that runs the script.
- Check that an identifier or a command is live before you print it. A request that already ran, expired or was replaced costs the user a turn. When you cannot check it, say so in the step.
- Ask for one approval per unit of work. Wait until the unit is done, and put its commands in one request when the approval tool permits. Do not ask again after each small edit.
- Never make the user a messenger. Do not ask them to tell you that something finished ("say `merged`"), and do not send them to another session with your message. Check the result yourself, and let the last step say what you watch and what continues then. When no command can see the result, the last step names the step of the plan that uses it: the user tells the session of that step.
- Say a step once. In a later report, write `Still open: <step>` in one line, not the full text again. The brief is the exception: it gives the current step in full.

```text
Wrong. The user must find the script, guess the result and report back:

- Start the server with the script from the protocol and tell me when it is up.

Right (Step 1 of 1):

1. Open a terminal outside the agent sandbox, and run `bash ~/eval/start-server.sh`.
   Result: the terminal shows `Server PID` and a number.
   Keep the terminal open. The session sees the server on port 8002 and starts the run.
```

## Gate 3: work or drop

An item beyond the requested work (a follow-up, a finding, an idea) becomes a follow-up line, a plan step, a PRD or a fix only when it passes three tests. A part of the requested work, and an item that the user wrote in their own words, is not tested: it stays.

1. **Real.** It happened, or it is on a path that the user or a job runs today. These fail: "could", "if it happens again", "one day", "a future user", a failure that nobody saw, a capability that nobody asked for.
2. **Worth it.** The harm is larger than the work. Harm is: lost data, a wrong result, a blocked run, a security hole that someone can reach today, or time that the user loses again and again. These fail: a cosmetic point, a matter of style, a low-severity finding, more hardening on a path that already fails safely.
3. **Open.** No open step, PRD or issue covers it, the code does not do it already, and no decision of the user is against it.

An item that passes: do it now when it is in scope, gate 1 leaves it to you, and you can state the exact change. Else track it once, in the one place where the project tracks open work (the worktree plan, when the project has one). Track it before the report: an item that is in the chat only is lost when the session closes.

A follow-up is work for an agent, inside the bounds of gate 1:

- It is never work for the user. A step that only the user can do goes through gate 2, and a choice of the user through gate 1.
- It keeps the direction. An item outside the scope of the plan gets no step in the plan. It goes to the backlog of the project, when there is one (a PRD, an issue in a repository of the user). Else the report names it once as out of scope, and the user decides if it enters the work.
- It adds no complexity. Track the smallest change that removes the harm, with no part for a case that did not happen.
- It does nothing irreversible. An irreversible action in it waits for the decision of the user.

An item that fails test 1 or 2 is dropped. An item that fails test 3 is covered. Name each kind in one line of the report (`Dropped as not worth the work: <short names>`, `Covered: <short name> by <what covers it>`), and write them nowhere else. A drop does nothing: it never performs the action of the item.

A check that the work requires (a test, a review lens, an acceptance check) is never dropped. Run it when you can. When only the user can run it, it is a step for the user (gate 2). Else name it in a `Not run` line of the report, with the reason.

An offer is not an item. "Say so if you want X" asks the user to do your gate for you. Run the gates on X yourself, gate 3 first and then gate 1: do it, ask it, or drop it. A strong idea for a new capability gets one sentence in the report, and no step and no PRD.

## Examples from real sessions

| What the agent did | Gate | The lazy move |
|---|---|---|
| A review of a requirements document found 13 defects. The agent asked 13 questions. The user took the recommended option 13 times. | 1 | Apply the recommended edits and list them in the decision log of the document. Ask only about an edit that changes what gets built. |
| "The plan has no scope line. Which scope does it get?" | 1 | Write the line from the title, the branch and the PRDs of the plan. Report it. |
| "Copy the prompt to the clipboard?" | 1 | Copy it. |
| The code wrote data to a place that the approved design forbids. Three options, one restores the design. | 1 | Restore the design. |
| Remove an unused service and delete its volume. | 1 | Remove the service: git keeps its definition. Ask about the volume: a deletion with no copy, and no record covers it. |
| "Run these 13 steps and tell me each result." Five steps were shell commands, three were panels to look at. | 2 | Run the five. Take screenshots of the three. Give the user the steps that are left, one at a time. |
| "Read this 6000-line guide and do all 44 steps." | 2 | Read it yourself. Do each step that you can, with the terminal. Give the user the few steps that are left, one per message. |
| A step said "Click Settings, then Access". The page showed "Preferences" and "Permissions". | 2 | Find the CLI or API call for it and run it. Else take the labels from a screenshot of the live page. |
| "Start a new session in this worktree and run the review command." | 2 | Start that session. Name it in the report as the thing that the work waits for. |
| "Tell me when the pull request is merged." | 2 | Check the state of the pull request with the forge CLI. |
| "Approve request A. Do not approve B, the new one replaces it." Five times in one hour. | 2 | Ask for one approval when the unit is done. |
| `Required: none`, while the current step of the plan waited for the user to start a server. | 2 | A step that waits for the user is a required action. Give it in full under `Required`. |
| "If the hook times out again, I would time its steps." | 3 | Drop: it did not happen again. |
| "I can add a menu entry if the clutter bothers you." | 3 | Drop: an offer for a capability that nobody asked for. |
| "The low findings (the wording of a docstring, a file that is 30 lines too long) are worth a follow-up PRD." | 3 | Drop: no harm. |
| The same follow-up line in ten reports of one session. | 3 | Write it once. Then `Still open: <step>`. |
| "Follow-up: make the CI pass again", in the call to action. The user did not know if it was theirs to do. | 3 | Make it a step of the plan. Say in the brief that it is tracked and that the user does nothing. |
| A report of 80 lines that did not say if the session could close. | sweep | Commit the work, make the plan true, and end the brief with `Session` and `Next`. |

## The sweep

For `parallel:` steps, check `node ~/.config/herdr-app/bin/plan-run.mjs status --json`
in the plan checkout first. Leave any `state.batch` to that runner, even if stopped.
The next-step rule below starts a ready group through the plan runner once, never a
single worker. If the runner is missing or ownership is unclear, report the blocker.
Workers leave the plan and other worktrees alone. They never start the next step.

Run this when the user invokes the skill, or when they ask what they must do now. It does all that an agent can do, and leaves the user the smallest correct list.

1. **Collect.** Take the arguments (a pasted report, a list, a plan path). Without arguments, take from this session: the whole last report, each open question to the user, each step that the user got, and each open step that waits for the user in the place where the project tracks open work. Do not invent items. An item that holds two actions is two items. A big document that the user gives is not one item: run "Big instructions" on it and collect the actions that are left for the user. When there are none, go on: the user still asks if the session can close.
2. **Run `follow-up`.** Invoke it with the arguments, or without arguments on the last report of the session. It takes all the items of the report, also the questions and the steps for the user: it tests each one, puts what stays into the worktree plan or the backlog, does what it can, asks its decisions, and makes the plan true. The user who invokes lazy asks for it too, with the approvals that it names. Leave it out in two cases only: it ran in this session and no work and no report came after its run, or there is no item and no plan. Keep its outcomes for the brief. Do not print its report apart. Without that skill, run gate 3 on each item yourself. Write each item that passes into the place where the project tracks open work, with the tool that the project has for that place. Do not make a new tracker.
3. **Gate the rest.** Take each item that `follow-up` did not collect, such as an open question of the session. Test once more each line that it left for the user. Use gate 1 for a question and gate 2 for a step. Check a doubt before you act on it: read the code, run the check.
4. **Act, then ask.** Make your decisions. Do your steps, the one that unblocks the most first. Stop at a guard, and do not work around a refusal. Then ask each decision that passed gate 1 and that `follow-up` did not ask, in "The form of a question". Write each answer where its item is tracked before the next question.
5. **Make the session safe to close.** The user wants to close this session and go on in a fresh one. That is safe when a fresh session can go on from the files alone. Make each line true, where the gates let you:
   - Each open item has its place: a step of the plan, a PRD, an issue. No open item, open question or answer of the user is in the chat only. A decision that is done needs no place beyond the brief.
   - The place where the project tracks open work is true: each finished step is marked as finished, and the pointer is on the next step.
   - The work of this session, or of the report that the user gave, is committed, and the plan after its last change. It is pushed, when the rules of the user let you push without a question. No merge, rebase or cherry-pick is open. Leave the changes of other sessions and of the user as they are.
   - No child of this session runs: a background command, a subagent, a job whose result only this session collects.
   - No step for the user needs this session after it: the plan holds the step, so that a later session can go on.

   When all lines are true, the verdict is `close it`. Else it is `keep it open until <event>`: name the one event, and what this session does after it.

   Then read the next open step in the place where the project tracks open work. In a worktree plan it is the step with `>>>`, else the first open step. When the verdict is `close it` and that step can run without the user, start a fresh session for it as gate 2 says, in a place that lives on after this session. When the host cannot start a session, the start is a step for the user in `Required`: the directory, the command that opens a session there, and the text to give to that session. The verdict stays `close it`, and the step gets no wait in the plan: it is ready, only its start is the user's. Do not start a step that waits, or that a note of the plan holds back.
6. **Answer with the brief.**

In an unattended session the gates are the same, but you do not ask. Record each question with its options, in "The form of a question", where the project tracks open work, and go on with the rest. Do the same with a question that the user did not answer. A question that has its place does not keep the session open: a later session of the worktree can take the answer.

## The brief

The brief is the answer of the sweep. It replaces the report that the user could not act on. Write it for a reader who did not see the session and who reads the last lines first.

Print it as Markdown, not inside a code block. Use this shape and this order, and put nothing after `Next`:

```markdown
**<Done. | Partly done. | Blocked. | Waiting. | Decision needed.>** <the goal of the work in a few words>. <repository name, branch>.

- **Result:** <what is true now, with its proof: a commit, the result line of a check>
- **Not run:** <each required check that did not run, with the reason>
- **Decided:** <choice>. Why: <reason>. Undo: <how>.
- **Dropped as not worth the work:** <short names>. **Covered:** <short name> by <what covers it>.
- **Plan:** <what changed, in a few words>, commit <hash>. Doubt: <each doubt that stayed open>.

**Call to action**

- **Required (only you can do this):** <none, or the count of steps and decisions>
  Step 1 of <N>: <the first step only, in full>. Next: <names of the other steps, one line>.
- **Later for you (not now):** <short name>: <its plan step>, after <what comes first>
- **Follow-up (tracked, you do nothing):** <count>
  - <short name>: <its plan step, PRD or issue>
- **Out of scope (nobody does it unless you ask):** <short name>, with the file that holds its text
- **Waiting (you do nothing):** <who or what>. Check: <where>. Then: <what continues>.
- **Session:** <close it | keep it open until <event>>. <the reason in a few words>
- **Next:** <the next open step, as it is written> (<its state>) - <who starts it>
```

- **One item, one place.** An item that needs the user is in `Required` and in no other line. No other line asks the user for a thing, offers a thing, or says "you can".
- **Each label says who acts.** Only `Required` is work for the user now. `Later for you` holds a step of the plan that waits for the user and cannot start yet: it asks nothing now. A follow-up passed gate 3, so it must be done: an agent does it, at its step of the plan or from the backlog. A wait ends without the user. Nobody does a dropped item or an item that is out of scope.
- **`Required` is complete, and shows one step.** It counts all steps of the user (`N`), gives the first one in full, in the form of "Steps for the user", and names the others in one line. Print one step, or at most five for navigation (see "Steps for the user"). It also holds each decision that is still open as `Decide: <subject>` with the place of its options. Say that the user answers with the number of an option, in this session or in a later one. It also holds each open step of the plan that waits for the user and that the user can do now. Never write `none` while such a step waits.
- **One screen.** Give one line to one item: a short name and its place. The details stay where the item is tracked. Give one `Decided` line to each decision. When a part other than `Required` has more than five lines, give the count, the five items with the most harm, and the place of the others. Never cut `Required`: its count and its first step stay.
- **True now, not history.** Say what is true now, not how the work went. `Result` has three sentences at most: what the work made, then what the sweep did. Give a proof that you saw in this session: run a cheap check again, or write `the report says` before a claim that you did not check. A label that the session made (a finding number, a lane, a cycle) needs its meaning in a few words.
- **The status word judges the requested work,** not the later steps of the plan. Write `Done.` only when no part of that work stays open. When two words fit, take the one that asks more of the user: `Decision needed.`, then `Blocked.`, then `Waiting.`, then `Partly done.` `Not run` names a required check that no other line holds: a check that is the next step is in `Next`.
- **Always there.** Leave out a line that has nothing to say. Four lines are always there: `Required` and `Follow-up`, with `none` when they are empty, `Session` and `Next`.
- **The outcomes of `follow-up` have their lines.** `done` goes to `Result`. `dropped` goes to `Dropped` or `Covered`. `waiting` goes to `Required`, `Later for you` or `Waiting`: who ends the wait, and when, decides. `prd` goes to `Follow-up`. `out of scope` goes to `Out of scope`: the report of `follow-up` calls those items `Follow-up`, and the brief does not.
- **`Session` and `Next`** come from step 5 of the sweep. `Next` gives the step as it is written, its state (not started, in work, waiting for <who or what>), and who starts it: `started in <place>`, `this session, after <event>`, or `you, steps <N> to <M> of Required`. For a step that waits, give what its check says now, and do not repeat the wait in `Waiting`. When no step is open, write `Next: nothing is open`.

Write the brief, each question and each step in Simplified Technical English, where that does not change the meaning.
