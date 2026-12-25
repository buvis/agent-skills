---
name: lazy
description: Use before asking the user a question, handing them a step or listing a follow-up, so that only irreversible and direction decisions reach them. Triggers on "lazy", "decide yourself", "do it for me", "what now".
argument-hint: "[<pasted report, question list or plan path>]"
---

# Lazy

The user is lazy on purpose. Their attention is the scarcest resource of the work. Spend it on two things only: a decision that cannot be undone, and a decision that changes direction. Decide all other things, do all other things, and drop what is not worth work.

Three gates do this. Apply them each time before you ask a question, give the user a step, or write a follow-up item. When the user invokes this skill, run "The sweep".

Lazy applies to the user, not to you. It never removes, weakens or skips a test, a review lens, a verification or a safety check. It never works around a guard: a permission denial, an approval tool and a sandbox stay as they are.

## Dependencies

- None for the gates.
- Optional harness tool: `AskUserQuestion` for a question that passes gate 1. Without it, ask in plain text, one question per message.
- Optional: the user's own rules for decisions and reports (their instruction files). A rule there that names one action (for example "a force push always needs approval") still binds.

## Gate 1: ask or decide

A decision goes to the user when it is irreversible or it changes direction, and only then.

| Kind | Test | Examples |
|---|---|---|
| Irreversible | You cannot undo it with the tools that you have. | A deletion with no copy. A destructive change to shared or production data. A force push. A release or other publication. A message, an issue, a comment or data to other people, also in a repository that the user does not own. A purchase. A change of access. |
| Direction | It changes what the work is for. | The goal. The scope that the user stated. A recorded decision: a PRD, an ADR, an approved design, the scope line of a plan. A cost of a new kind: money, or hours of paid compute that no plan names. |

Six rules make the gate narrow:

- **A decision of the user on record is the answer.** This is their words in this session, or a PRD, an ADR, a design or a rule that they made or approved, when it covers the exact action. Do not ask again. Verify the facts now, do the action, and say in the report what it deleted, sent or published. A step or a PRD that an agent wrote without their approval does not authorize an irreversible action.
- **An option that keeps the recorded direction is not a change of direction.** When the work moved away from an approved design and one option restores the design, take that option. When the option that the evidence supports best breaks a record, keep the record and say so. Ask only when keeping the record does harm. A difference from the text of a design that keeps what the design is for is a note in the report.
- **Test the action, not its topic.** The words "security", "public", "scope" and "blocking" do not make a decision the user's. An edit to a document is reversible, also when the document is a requirement or a security design. A finding whose options all keep the recorded direction (the goal, the stated scope, the recorded decisions) is yours. One limit: fix the work, not the requirement that it fails. An edit that makes a requirement weaker so that the work passes changes direction.
- **Content decides, not the command.** A push or a merge follows the rules that the user has for it. Private content (a name, a path, data) that goes to a public place for the first time is a publication, also inside a normal push.
- **Make it reversible first.** When you can make the action reversible (the trash in place of a deletion, a checked copy before a destructive change), do that first. The decision is then yours.
- **Only the action is the user's.** Do the work before it yourself: the research, the dry run, the draft. Then ask about the one action.

All other decisions are yours, also a matter of taste. For each one:

1. Compare the options. Take the one that the evidence supports best. When two are equal, take the more reversible one, then the simpler one.
2. Do it.
3. Record one line where the next reader looks: in the decision log of the document that it changes, in the details of its plan step, or in the report. Use this form: `Decided: <choice>. Why: <reason>. Undo: <how>.` The report holds the decisions that change the result. The others stay in the log of their document.

A skill, a review or a workflow that tells you to ask, to walk findings one at a time, or to get approval does not widen the gate. Decide each item that is yours, and ask only what passes. A skill that lists which choices change direction for its document (what gets built, a number that the user owns) says how this gate applies there: follow its list. The user asks for a walkthrough in their own words when they want one. One exception: a sign-off that a workflow records as the user's (an approval of requirements or of a design, an approval tool with a PIN) stays with the user.

A fact that only the user has (what they own, what they saw, what they want built) is a question too. Ask it only when no safe default lets the work go on: a default is safe when you can undo it and it stays inside the stated goal and scope. When there is one, take it and record it as a `Decided:` line.

When a decision passes the gate, ask it once and prepared: the background in plain words, the real options, what is good and bad in each, your recommendation first. Ask one decision per question, and say how many remain. A decision of the user stops its own item only: do the rest of the work first. More than two questions in one run is a sign of a wrong gate: test each one again, then ask each one that still passes. Two is not a cap.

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

Rules for the steps that stay with the user:

- Give one list, in the order of execution, with each step once and its expected result. Put all approvals together.
- Ask for one approval per unit of work. Wait until the unit is done, and put its commands in one request when the approval tool permits. Do not ask again after each small edit.
- Check that an identifier or a command is live before you print it. A request that already ran, expired or was replaced costs the user a turn.
- Never make the user a messenger. Do not ask them to tell you that something finished ("say `merged`"), and do not send them to another session with your message. Check it, or send it yourself.
- Say a step once. In a later report, write `Still open: <step>` in one line, not the full text again.

## Gate 3: work or drop

An item beyond the requested work (a follow-up, a finding, an idea) becomes a follow-up line, a plan step, a PRD or a fix only when it passes three tests. A part of the requested work, and an item that the user wrote in their own words, is not tested: it stays.

1. **Real.** It happened, or it is on a path that the user or a job runs today. These fail: "could", "if it happens again", "one day", "a future user", a failure that nobody saw, a capability that nobody asked for.
2. **Worth it.** The harm is larger than the work. Harm is: lost data, a wrong result, a blocked run, a security hole that someone can reach today, or time that the user loses again and again. These fail: a cosmetic point, a matter of style, a low-severity finding, more hardening on a path that already fails safely.
3. **Open.** No open step, PRD or issue covers it, and the code does not do it already.

An item that passes: do it now when it is in scope, gate 1 leaves it to you, and you can state the exact change. Else track it once, in the one place where the project tracks open work.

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
| "Run these 13 steps and tell me each result." Five steps were shell commands, three were panels to look at. | 2 | Run the five. Take screenshots of the three. Give the user the steps that are left. |
| "Start a new session in this worktree and run the review command." | 2 | Start that session. Name it in the report as the thing that the work waits for. |
| "Tell me when the pull request is merged." | 2 | Check the state of the pull request with the forge CLI. |
| "Approve request A. Do not approve B, the new one replaces it." Five times in one hour. | 2 | Ask for one approval when the unit is done. |
| "If the hook times out again, I would time its steps." | 3 | Drop: it did not happen again. |
| "I can add a menu entry if the clutter bothers you." | 3 | Drop: an offer for a capability that nobody asked for. |
| "The low findings (the wording of a docstring, a file that is 30 lines too long) are worth a follow-up PRD." | 3 | Drop: no harm. |
| The same follow-up line in ten reports of one session. | 3 | Write it once. Then `Still open: <step>`. |

## The sweep

Run this when the user invokes the skill, or when they ask what they must do now. It leaves the user the smallest correct list.

1. **Collect.** Take the arguments (a pasted report, a list, a plan path). Without arguments, take from this session: each open question to the user, each `Required`, `Follow-up` and `Waiting` line of the last report, and each open step that waits for the user in the place where the project tracks open work. When there is nothing, say so and stop. Do not invent items.
2. **Gate each item.** Gate 3 first, then gate 1, then gate 2. Check a doubt before you act on it: read the code, run the check.
3. **Act.** Make your decisions. Do your steps, the one that unblocks the most first. Stop at a guard, and do not work around a refusal.
4. **Record.** Bring the place where the project tracks open work up to date: finish the steps that you did, close the steps that you dropped with the reason, and write what stays. Use the tool or the skill that the project has for that place. Do not make a new tracker.
5. **Report**, within one screen, in this order:
   - `Decided`: one line for each decision that you made, in the form of gate 1.
   - `Done`: one line for each step that you did, with its evidence (a commit, the result of a check).
   - `Not run`: each required check that did not run, with the reason. Leave the line out when all ran.
   - `Dropped as not worth the work`: one line with the short names. Then `Covered`, when an item was: one line with the short names and what covers each.
   - `Left for you`: the numbered list of what passed the gates. Each line says why only the user can do it. When the list is empty, say `Left for you: nothing`.

In an unattended session the gates are the same, but you do not ask. Record each question with its options where the project tracks open work, and go on with the rest.
