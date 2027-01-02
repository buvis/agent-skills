# Plan work in branches

Prefer separate worktrees for independent implementations that can merge
back into the current branch. Plan them in parallel, even when each needs
several sessions. Keep dependent steps together in order. A branch that
already owns the work keeps it.

## Choose the split

Read the plan, scope, decisions and referenced records. Check the actual
write paths, tests, shared services and prerequisites. Name the base commit,
target branch, owner and check for each candidate. Keep conflicting work
serial and give the reason. Two fixes that both change the same lockfile
need an order. An unrelated fix with its own tests can start alongside them.

Use a named local Git checkout. Outside Git, stay in the live folder unless
the user requests a worktree. On a detached HEAD, keep the work together.
Respect plan creation and edit permissions. On review only, report the split
without changing files, branches or sessions. If the branch lacks a prerequisite
or you cannot save its plan, keep the work in the parent and name the blocker.

Check `git worktree list --porcelain` and runner ownership in each checkout.
Leave active work and any saved `state.batch` to their owners, even after Stop.
The runner manages temporary `parallel:` groups within a plan. Keep each group
intact. Never create child plans or merge waits for its workers.

## Move one implementation at a time

1. Reuse the matching checkout or create a branch from the verified base with
   `git worktree add -b <branch> ~/git/src/worktrees/<repo>/<name> <base>`.
   Check its branch and starting commit. Never overwrite another plan.
2. In that checkout, copy only the assigned open steps and their full details
   into `docs/dev/project-management/plans/next-<branch>.md` (replace each
   `/` with `-`). Include relevant scope, decisions, dependencies, commands,
   PRD IDs, waits, checks and review requirements. Preserve substeps and order.
   Move checks that require a merge to the delivery step. Keep each PRD's
   fresh sessions and review gates.
   Leave the inherited parent file alone. Give the child owner the final task
   to test, merge back into the named target and verify delivery. Serialize
   integration, refresh the target and rerun checks on the combined changes.
3. Check labels, references and the current step in the child. Run
   `plan.mjs check`. Commit the child plan and read it back from the branch.
   Compare it with the source. If anything is missing or changed meanwhile,
   keep the parent steps and reconcile the copy before proceeding.
4. Reread the parent. Replace the transferred steps with **one merge wait per branch**
   before the first step that needs the result, after unrelated ready work. Link the checkout
   and child plan. Keep the parent scope and unrelated steps. Never mark moved
   work done or leave instructions to run it twice. Use `plan.mjs wait` for the
   wait. Correct step references, labels and pointers in both plans.
5. Run `plan.mjs check` and `plan.mjs waits` in both checkouts. Confirm the new
   wait holds, each action has one owner and every dependent step follows its
   prerequisite. Commit the parent plan last. On retry, reconcile the linked
   plan and wait in place. A wait starts no work. Record who runs each child
   and what starts it. When execution is requested, start each ready child in
   its own checkout before waiting.

## Check the merge

For example, the child plan on `feature/filter` adds a new file.

```text
Scope: implement the filter and merge it into master.

>>> 1. [ ] Run PRD 00043 to add filter.py
   run: prd 00043
2. [ ] Merge feature/filter into master
   Check: run the filter tests on the combined tree and verify filter.py on master.
```

The parent has only this step for that branch.

```text
3. [ ] Confirm the filter merge (waiting for feature/filter into master)
   Wait check: `git merge-base --is-ancestor refs/heads/feature/filter refs/heads/master && git cat-file -e refs/heads/master:filter.py`
   Plan: ~/git/src/worktrees/example/filter/docs/dev/project-management/plans/next-feature-filter.md
```

Use the real target and a result specific to the change. A new branch shares
the base, so ancestry alone can pass before work starts. Keep the child ref
until verification or pin its tested final commit before cleanup.

For a squash or rebase, check the exact pull request and its merge commit on
the target. Replace a provisional branch check before merging. For example,
with PR 61 in the current repository, use this read-only command.

```sh
oid=$(gh pr view 61 --json state,headRefName,baseRefName,mergeCommit -q 'select(.state=="MERGED" and .headRefName=="feature/filter" and .baseRefName=="master") | .mergeCommit.oid // empty') && test -n "$oid" && git merge-base --is-ancestor "$oid" refs/heads/master
```

Verify the expected content on the target before closing the wait. A closed
PR, a deleted branch or a finished child plan alone proves no merge.
