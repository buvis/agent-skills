# Plan for master

Status checked 2027-01-02 on `agent-skills` `master` (open pull requests, open issues, Runway `prds/` and `intake/`, and all four worktrees polled).

Scope: drain the `agent-skills` backlog to zero across `prds/backlog/`, open pull requests, open issues, Runway intake, and merged worktrees on `master` (decided by the user 2027-01-01; supersedes the completed 2026-12-23 00183 and 0.3.0 scope).

## Backlog to zero

Steps 1-11 run straight through inside `agent-skills` in dependency order with no external blockers. Headings are prose notes only: `plan-runner` reads every list item in both sections as an open step, and `(waiting for ...)` plus `Wait check:` (not the heading) holds execution.

>>> 1. [ ] Fix and merge Renovate pull request 60
   run: session
   profile: standard
   check: test "$(gh pr view 60 --json state -q .state)" = MERGED && git diff 415908db -- skills/publish-confluence-docs/pyproject.toml | grep -Eq '^\+.*pymupdf=='
   Why: PR #60 (`renovate/all-non-major-dependencies`, `mcp` 2.4.1 and `pymupdf` 2.3) fails `test_doc_pins.py` because `skills/build-mcp-server/tests/test_examples_smoke.py` still pins `mcp==2.3.0` (the shared Renovate preset skips `tests/`).
   Do: in a worktree on `renovate/all-non-major-dependencies`, bump the two `mcp==2.4.1` pins in `test_examples_smoke.py`, add `"ignoreTests": false` to the `build-mcp-server` `customManagers` rule in `renovate.json`, run `uv run pytest skills/build-mcp-server` and `uv run --with mcp==2.4.1 --with pytest pytest skills/build-mcp-server/tests`, push, wait for green CI, squash-merge `#60`, and fast-forward `master`.
   Order: land `pymupdf==2.3` before steps 5-7 edit and recheck `skills/publish-confluence-docs/`.
2. [ ] Rebuild template and merge Renovate pull requests 57 and 55
   run: session
   profile: standard
   check: test "$(gh pr view 57 --json state -q .state)" = MERGED && test "$(gh pr view 55 --json state -q .state)" != OPEN && grep -q '"separateMinorPatch": false' renovate.json
   Why: PR #57 (`svelte` 5.63.1, `@sveltejs/vite-plugin-svelte` 7.4.0, `jsdom` 31.3.0) and PR #55 (`vite` 8.4.6) both fail the `node` CI job because `skills/debrief-meeting/assets/template.html` must be rebuilt, and Renovate split `#55` from `#57` without `"separateMinorPatch": false`.
   Do: in a worktree on `renovate/debrief-meeting-app` (`#57`), fold in `vite` 8.4.6 from `#55`, add `"separateMinorPatch": false` to the `debrief-meeting app` rule in `renovate.json`, rebuild `assets/template.html` per `skills/debrief-meeting/SKILL.md` (inspecting any Svelte 5.63 build warnings), run `npm --prefix skills/debrief-meeting/app test` and `uv run pytest skills/debrief-meeting/scripts`, push, wait for green CI, squash-merge `#57`, close `#55` if Renovate has not closed it, and fast-forward `master`.
3. [ ] Fix issue 54 in sweep-fix hidden file scanning
   run: session
   profile: standard
   check: uv run pytest skills/sweep-fix && rg -q -- '--hidden' skills/sweep-fix/scripts/sweep.py && test "$(gh issue view 54 --json state -q .state)" = CLOSED
   Why: `_scan_rg` (`skills/sweep-fix/scripts/sweep.py:364`) and `_search_control_term` (`sweep.py:557`) omit `--hidden` and `--glob '!.git/'`, so sweeps miss `.github/`, `.claude/` and dotfiles (issue `#54`).
   Do: write fail-first tests in `skills/sweep-fix/scripts/test_sweep.py` for dotfile matches and `.git/` exclusion in both functions, pass `"--hidden", "--glob", "!.git/"` to both `rg` invocations, update `CHANGELOG.md`, run `uv run python3 skills/create-skill/scripts/validate_skill.py skills/sweep-fix` and `uv run python scripts/gate.py`, commit with `Fixes #54` (checking `MERGE_HEAD` and custody first), and push `master`.
4. [ ] Remove merged lane worktrees and executed lane plans
   run: session
   profile: light
   check: test ! -d ~/git/src/worktrees/agent-skills/backlog-small && test ! -d ~/git/src/worktrees/agent-skills/backlog-confluence && test ! -f docs/dev/project-management/plans/next-feature-backlog-brush.md && test ! -f docs/dev/project-management/plans/next-feature-backlog-small.md
   Why: Runway still polls `backlog-small` and `backlog-confluence` (both have zero unmerged commits), and `plans/` still holds two executed plans with zero open steps.
   Do: verify no session uses either worktree and both `git status --porcelain` outputs are empty. Copy `docs/dev/tmp/` from each worktree into `docs/dev/tmp/worktree-backlog-small/` and `docs/dev/tmp/worktree-backlog-confluence/` in the main checkout, then run `git worktree remove` on both, `git branch -d feature/backlog-small feature/backlog-confluence`, and `git push origin --delete feature/backlog-confluence` (keep `refs/private/backlog-confluence/02e2099` and `custody/00135-raw-reviewer-evidence` untouched, and do not touch active `agent-dispatch`). Remove `docs/dev/project-management/plans/next-feature-backlog-brush.md` and `next-feature-backlog-small.md`, commit on `master`, and push.
5. [ ] Run PRD 00238 word-and-markdown-converters-lose-content
   run: prd 00238
   Do: run `/autopilot:run-autopilot 00238-word-and-markdown-converters-lose-content-v1.md` in a fresh session. Prerequisite PRD 00234 is in `prds/done/`.
   Order: after step 1 lands `pymupdf==2.3`, and before PRD 00239 so `skills/publish-confluence-docs/` and `CHANGELOG.md` stay serial.
6. [ ] Run PRD 00239 embed-images-path-and-repeat
   run: prd 00239
   Do: run `/autopilot:run-autopilot 00239-embed-images-path-and-repeat-v1.md` in a fresh session. Prerequisite PRD 00234 is in `prds/done/`.
7. [ ] Recheck the seven SWIG warnings on Python 3.13
   run: session
   profile: light
   Why: at `415908db` (PyMuPDF 2.2) and on 2027-01-01 (50 portability tests on Python 3.13 with python-docx 1.2.0, PyMuPDF 2.2, PyYAML 6.0.5), seven SWIG warnings remained (`SwigPyPacked`, `SwigPyObject`, `swigvarlink`). Step 1 bumps `pymupdf` to 2.3 and steps 5-6 finish the `publish-confluence-docs` backlog changes, unblocking this recheck inside this run.
   Do: run `uv run --python 3.13 --project skills/publish-confluence-docs --with pytest pytest -ra skills/publish-confluence-docs/tests/test_confluence_portability.py` from the repo root. Require zero skips. Record which warnings remain and the converter versions.
   Order: after step 1 (`pymupdf==2.3`) and steps 5-6 (PRDs 00238 and 00239).
8. [ ] Run PRD 00240 brush-fsck-reads-stale-commit-graph
   run: prd 00240
   Do: run `/autopilot:run-autopilot 00240-brush-fsck-reads-stale-commit-graph-v1.md` in a fresh session.
   Order: before PRD 00241, which also edits `skills/brush/scripts/collect_facts.py`.
9. [ ] Run PRD 00241 brush-trashes-key-backups
   run: prd 00241
   Do: run `/autopilot:run-autopilot 00241-brush-trashes-key-backups-v1.md` in a fresh session.
10. [ ] Run PRD 00242 purge-devtmp-hides-failures
   run: prd 00242
   Do: run `/autopilot:run-autopilot 00242-purge-devtmp-hides-failures-v1.md` in a fresh session. Finishes the five current `prds/backlog/` items.
11. [ ] Promote intake 00236 follow-up repeatable trial to a PRD
   run: session
   profile: standard
   check: test -d docs/dev/project-management/intake/processed/00236-follow-up-required-action-and-trial
   Why: Runway `intake/new/00236-follow-up-required-action-and-trial` has three parts: part 1 (`Required` user-wait rule) shipped 2026-12-25, part 2 (repeatable `/follow-up` fixture, prompt and checker script with unit tests) is ready now, and part 3 (`plan.mjs move`) waits under Later.
   Do: run `elicit-requirements` and `create-prd` for part 2 only, move `00236-follow-up-required-action-and-trial` from `intake/new/` to `intake/processed/`, and insert `Run PRD <NNNNN>` (`run: prd <NNNNN>`) directly after this step, then commit and push.

## Later

Steps that nothing in `Backlog to zero` needs and that wait on a condition outside this straight-through run. Each stays held by its `Wait check:` until that condition lands: three wait on other repositories (`buvis/agent-plugins` and `herdr-app`), and one stays here by the 2026-12-25 user scope exception until a report writes a `/follow-up` PRD.

- [ ] Check the first `/follow-up` run that writes a PRD (waiting for a PRD from a report)
  Wait check: `rg -qi '^Source:.*[^[:alnum:]_./-][/$]follow-up\b' docs/dev/project-management/prds`
  Check the first PRD that `/follow-up` writes from a report. The wait check looks for the command on the PRD's `Source:` line. A run that shows the saved PRD also counts.
  Check the source, scope, step order, line lengths and reported plan changes against the PRD and plan diff.
  Decided by the user 2026-12-25: this step stays in "Later" as an exception to the scope of the plan. Do not report it as outside the scope again.
  State 2027-01-01: the decision path passed on 2026-12-25; the PRD-from-report path has not run yet (last skill change `72999fd5`).
- [ ] Promote and run intake 00176 repository memory (waiting for agent-plugins 00065)
  Wait check: `grep -q '"memory"' ~/.claude/hooks/enforce_prd_location.py`
  run: session
  profile: standard
  Why: Runway `intake/new/00176-skills-adopt-repository-memory` updates `catchup`, `distil-memory`, `manage-agents-md`, `structure-git-repo` and `brush` for `docs/dev/project-management/memory/`. Engram PRDs 00010 and 00011 are in `done/` and `engram memory check` is installed, so only the `memory/` layout hook allowlist (`buvis/agent-plugins` intake `00065`) blocks writes.
  Do: run `elicit-requirements` and `create-prd` on `00176`, move `00176-skills-adopt-repository-memory` from `intake/new/` to `intake/processed/`, and add `Run PRD <NNNNN>` above Later so Runway `intake/new/` reaches zero.
- [ ] Trim hand-move and line-length steps in follow-up (waiting for plan.mjs move)
  Wait check: `grep -q '"move"' ~/.config/herdr-app/bin/plan.mjs`
  run: session
  profile: light
  Why: part 3 of `00236-follow-up-required-action-and-trial` (handed over to `herdr-app` on 2026-12-25). Once `plan.mjs` supports `move`, append-below-heading and the >100-char lint check, `skills/follow-up/SKILL.md` can drop its manual move and `rg` line-length instructions.
  Do: update `skills/follow-up/SKILL.md`, run `uv run python3 skills/create-skill/scripts/validate_skill.py skills/follow-up` and `uv run pytest`, commit on `master`, and push.
- [ ] Clean up worktree agent-dispatch after PRD 00024 (waiting for herdr-app PRD 00024)
  Wait check: `test -f ~/.config/herdr-app/docs/dev/project-management/prds/done/00024-agent-dispatch-v1.md && git merge-base --is-ancestor feature/agent-dispatch master`
  run: session
  profile: light
  Why: `~/git/src/worktrees/agent-skills/agent-dispatch` (`feature/agent-dispatch`, 7 commits) is active under `~/.config/herdr-app` plan step 23 (PRD 00024, review cycle 6 on 2027-01-01).
  Do: verify no session uses the worktree and `git status --porcelain` is empty, copy `docs/dev/tmp/` to `docs/dev/tmp/worktree-agent-dispatch/` in the main checkout, then run `git worktree remove ~/git/src/worktrees/agent-skills/agent-dispatch` and `git branch -d feature/agent-dispatch`.
