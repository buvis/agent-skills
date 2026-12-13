---
name: follow-up
description: Use when the follow-up items of a final report or call to action need processing, so that none is forgotten or duplicated. Triggers on "follow up", "process follow-ups", "handle the follow-ups".
argument-hint: "[<pasted report or item list>] [drop <item numbers>]"
---

# Follow Up

Give every follow-up item of a report one outcome: done now, tracked in the worktree plan, written as a backlog PRD, or dropped with a reason. No item stays in the chat only.

This invocation is the user's approval for two things that other rules gate: to create the worktree plan when it is missing, and to continue from `elicit-requirements` into `create-prd` without the review stop.

## Dependencies

- Personal skills, invoked in step 7: `elicit-requirements`, then `create-prd`. When one is absent, do not write a PRD by hand: keep the item as an open plan step that names the missing skill.
- Personal skill, named and never invoked: `review-discovery-doc`. Step 7 skips it on purpose.
- Harness tool: `AskUserQuestion` for step 6. Without it, ask in plain text, one question per message.
- CLI: `git`, `rg`.
- Optional: the plan command `~/.config/herdr-app/bin/plan.mjs` (needs `node`). Without it, step 4 writes the plan by hand.
- Optional: the user's own rules for the plan format and for decisions (their instruction files, `~/.config/herdr-app/docs/worktree-plan.md`). Where they exist, they win over the short forms in steps 4, 6 and 8.

## Workflow

### 1. Collect the items

Take the items from the arguments (a pasted report or a list). Without arguments, take the `Follow-up`, `Required` and `Waiting` lines of the last report in this conversation. When there is no list, stop and say so. Do not invent items.

Number the items and keep the numbers to the end. `drop 2 4` in the arguments drops those items. An assumption that the report offers for change needs no action: drop it unless the arguments change it.

### 2. Remove duplicates

Read the plan (step 4 gives its path). Then search for each item, by its file names and key terms, with `rg` in:

- the open steps of the plan
- `docs/dev/project-management/prds/` (`backlog`, `wip`, `hold`, `done`)
- `docs/dev/project-management/intake/new/` and `docs/dev/project-management/autopilot/deferred/`, when they exist

| Finding | Action |
|---|---|
| An open step, an open PRD or an intake item covers the item | Drop it. Cite what covers it. |
| The code or a done PRD shows that it is done | Drop it. Cite the evidence. |
| A backlog PRD covers a part of it | Add the rest to that PRD in step 7. Do not write a new PRD. |
| A PRD in `wip/` covers a part of it | Leave that PRD as it is. The rest stays an item. |
| Two items overlap | Merge them into one item. |

An open step that only notes the item does not cover it: it names no PRD and nobody that the item waits for. Keep the item, sort it in step 3, and use that step again in step 4. Do not add a second step.

### 3. Sort each item

Use the first row that fits.

| Kind | Test |
|---|---|
| Decision | The user must choose: the action is irreversible, it commits the user to other people (publish, send, buy, change access), or no evidence settles a preference. A reversible choice is yours: choose, and say so in the report. |
| Waiting | It needs an action by the user, another agent or a job: an approval, a credential, a manual step, a CI run. |
| Now | It is reversible, it is in the scope of this worktree, and you can state now the exact change with the check that proves it, or the exact check to run. |
| PRD | All other items. |

The scope of a worktree is the purpose of its branch: read the plan title, its steps, the PRDs that it names and the branch name. On the default branch the scope is the whole repository.

An item for another repository goes to that repository: run step 7 there when the user owns it. When this session cannot write there, the item is Waiting: it waits for a session in that repository. Put the evidence and the proposed change in the details of its step, so that the other session needs nothing from this conversation. A report to other people (an issue in a repository that the user does not own) is a Decision.

### 4. Write the plan first

Before work on any item, add one open step for each Decision, Waiting and PRD item. A session that stops in the middle then loses nothing.

The plan is `docs/dev/project-management/plans/next-<branch>.md` below `git rev-parse --show-toplevel`. Write each `/` of the branch as `-`. Without a branch the file is `next.md`. When the file is missing, create it with a `# Plan for <branch>` title.

- Read the file again immediately before each change. Other sessions and the user change it.
- When `~/.config/herdr-app/bin/plan.mjs` exists, change steps with `node ~/.config/herdr-app/bin/plan.mjs`: `add "text"` for a new step, `done N` to finish one. Run it inside the checkout of the plan. `done N` takes the first step in the file that has the number N, and a bullet counts from 1 below each heading: when another step has the same number, write `[x]` by hand. `check` must pass. Edit by hand only what the command cannot do: that case, the details, and the text of your own step.
- Without the command, write the steps by hand. A step is one list line in the style of its list (`- [ ] text`, or the next number), at the end of the list that it belongs to or below the step that it follows. A finished step has `[x]`.
- Change only your own steps. Do not reorder, renumber or reword other steps. Do not move `>>>`.
- Put details on lines indented below the step.
- Decision item: `- [ ] Decide: <question>`
- Waiting item: `- [ ] <action> (waiting for <who or what>)`
- PRD item: `- [ ] Write PRD: <title>`

### 5. Do the Now items

Do them one at a time: make the change, run its check, commit. When an item is larger than it looked (a design choice appears, or the check cannot pass), sort it again and add its plan step. New follow-up items that this work finds get a number and go through steps 2 to 4.

### 6. Ask the decisions

Research each decision before you ask, so that the options are concrete. Ask one question per message, the most blocking first:

- Give the background first, in plain words: enough to decide without the session history.
- Give three or more real options when they exist, each a different approach. When fewer exist, give them and say so. "Do nothing", "skip" and "you specify" are not options.
- For each option: three sentences at most, then what is good, what is bad, and what is ugly (the hidden cost or the long-term cost).
- The recommended option is number 1, with its reason. Use the same numbers and the same order in the text and in the picker.
- Say how many decisions remain.

Write each answer into its plan step before the next question. Then sort the item again as Now or PRD. Do a Now item as in step 5.

In an unattended session, do not ask. Put the options in the details of the `Decide:` step and add `(waiting for the user)` to it.

### 7. Write the PRDs

Group items that share a cause or a module into one PRD. For each PRD:

1. Run `elicit-requirements` with the item text and what this session knows. Ask only what the context cannot answer.
2. Run `create-prd` on its discovery document. Skip `review-discovery-doc`, and say so in the report. Have `create-prd` put a `Scope:` line below the title, beside `Source:`, with no backticks in it:
   - `Scope: worktree <branch>` when the PRD belongs to the purpose of this branch and this is not the default branch. Build it in the worktree of that branch only.
   - `Scope: repo` for all other PRDs. Such a PRD is not tied to a worktree: do not build it on a branch that has another purpose.
3. Change the plan step. For `Scope: worktree`, and for all PRDs on the default branch: `- [ ] Run PRD <NNNNN> <slug>`. For `Scope: repo` on another branch, change its text to `Filed PRD <NNNNN> (scope: repo)` and finish the step. A finished step does not keep the plan of the branch open.

For an overlap from step 2, edit the backlog PRD in place and commit it where `create-prd` commits PRDs. When one of the two skills stops the save (an autopilot run is active, the tree is dirty), leave the draft where the skill left it and change the step to `- [ ] Save PRD draft <path> (waiting for <blocker>)`.

### 8. Close

Read the plan again and finish the steps that are done. Commit the plan last. When the commit holds the plan only, its message is `docs(plan): update worktree plan`.

Report one line for each item number, with exactly one outcome:

- `done`, with the commit
- `dropped`, with what covers it
- `waiting`, with who or what, and the plan step
- `prd`, with the number and the scope

The count of outcome lines equals the count of items. The follow-up list of this report holds `waiting` items only.
