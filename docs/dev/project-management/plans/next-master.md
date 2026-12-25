# Plan for PRD 00183 and the Agoge follow-up

Status checked 2026-12-23 09:11 on `agent-skills` `master` (all six worktrees polled; the lines marked "State 2026-12-23" hold the results).

Scope: close PRD 00183 and its use-qwen follow-ups, land the agoge lanes A to C and the 0.3.0 release, and keep `master` and its worktrees in a state that allows this (decided by the user 2026-12-23).

## Done

- [x] **00050 closed after cycle 5.** The operator waived the unmet Phase 0 criterion in `7bc190a`. The archive records an inconclusive result. The adjudicated headline stays Qwen 4/5, Sonnet 5/5. The stricter scores (3/5 and 4/5) use requirements withheld from the candidates.
- [x] **Follow-up branch merged and removed.** `c715fa1` brought in 00182, 00183, and the 4-bit benchmark note. The old branch and worktree are gone. The matching 00050 scratch files are in `.trash` except for the calibration directory.
- [x] **00182 shipped.** `a172a23` is on `origin/master` with the `side_effects` and `coverage` vet checks. The cycle-5 gate for 00050 recorded 5,078 passed, 0 failed, and 12 skipped at `930db94`.
- [x] **00183 design and planning are in place.** Batch `202612102227` is in build. Work item 1 of 5 is done.
- [x] **Twelve tasks sealed and vetted** (4 repos, Python and Bash, kind order single, single, multi, multi, three times). Evidence is in `~/.local/state/agent-evidence/00183/ivan-run/`.
- [x] **Qwen4-35B approved** in `approved-models.txt` (`367d33f`, user decision 2026-12-13). The PRD and design use `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.
- [x] **Effort decided 2026-12-13: `high`, not `medium`.** Qwen4's template accepts only xhigh, high, low and off (`a3a2bc2`).
- [x] **00183 build finished.** The run, blind reviews, `comparison.md`, private archive and public bundle are done. Recorded scoring: Qwen4 4 accepted, Sonnet 2. See step 14 for the continuity disposition. Bundle: `audit-results/qwen-ivan-ivan-00183/`.

## Resume 00183

1. [x] Continue batch `202612102227` from its saved build state.
2. [x] Seal and vet 12 fresh tasks.
3. Verify the server on port 8002 before dispatch. Verified Qwen4-35B with high effort and an HTTP 200 chat probe. The private protocol and continuity record contain the warrant-backed process check. Keep `docs/dev/tmp/00050-qwen-ivan-calibration/start-qwen.sh` through 00183 closeout. DONE 2026-12-13.
4. Run the planned Qwen and Sonnet comparison. Record the server identity again after the run. Stop if continuity fails. DONE 2026-12-13 (24 of 24 terminal; PID 90494 unchanged).
5. Review the diffs blind with `codex-run.sh`. Record the backend and model per review. Use the approved OpenAI-family fallback route if needed. Record a shortfall if neither route qualifies. DONE 2026-12-13 (22 reviews by `gpt-6.2-sol`; task 12 has no call).
6. Render the report, verify the private archive and restored copy, and commit the sanitized evidence bundle. DONE 2026-12-13 (`52b342a`; gate `PASS 5392 FAIL 0 SKIP 12`).
7. Run `/autopilot:review-work-completion` cycle 2 for 00183 in a fresh session (state `phase: review`, `cycle: 2`). Never run it in the work session. Cycle 1 is done (`docs/dev/project-management/reviews/00183-qwen-ivan-capability-eval-v2-review-1.md`, 25 findings, rework tasks 6-9 committed, gate `PASS 5392 FAIL 0 SKIP 12` at `71fcaf4`). `rework_cap` is 2, so cycle 2 converges or defers. DONE 2026-12-16 (did not converge: cap pause, state `phase: paused`; review file `...-review-2.md`, 9 findings; Carl failed, model gemini-3.8-flash unavailable).
8. Resolve the three cycle 2 cap-pause findings for PRD 00183 by hand and rerun `uv run python scripts/gate.py`. DONE 2026-12-17.
   R1: remove the two rejected home path literals from review 1. R2: distinguish the task 3 pre-vet omission from the task 4 coverage gap. R3: apply the design's unverified continuity rule without a waiver.
   Gate: `PASS 5392 FAIL 0 SKIP 12 EXIT 0`. No new review cycle ran, and batch `202612102227` stays paused.
9. Start the Qwen server for the 00183 rerun (waiting for the user) DONE 2026-12-25.
   Wait check: `curl -sf -o /dev/null http://127.0.0.1:8002/health`
   Why: a server that the agent started on 2026-12-24 got a stop signal after 80 minutes (cause not found). A server loss in the run spends the 12 tasks, because no pair is replayed.
   Do: in a terminal outside the agent sandbox, run `bash ~/.local/state/agent-evidence/00183/start-server.sh`. Keep the terminal open until the run of step 11 is complete. Then tell the session of step 11.
   Check: the script prints `Server PID <number>` and writes `ivan-rerun/server-start.txt`. `curl http://127.0.0.1:8002/health` answers 200 after the model loads.
   Order: step 11 cannot dispatch without the server.
   Done 2026-12-25: PID 77669, started 22:42:19, `/health` 200, model and effort as in the script (sample at 22:51).
10. Renew the Claude login for the Sonnet engine (waiting for the user) DONE 2026-12-25.
   Wait check: `false`
   Why: the Sonnet probe failed three times on 2026-12-25 ("Failed to refresh OAuth token: can't save to the Keychain"). The Qwen probe passed.
   The sandbox blocks the setup-token file on purpose, so `sonnet-run.sh` uses the Keychain login. Its access token is expired, and the sandbox cannot save a new one.
   Do: in a terminal outside the agent sandbox, run `RUN_AGENT_CLAUDE_LOGIN=1 claude-unbound`, then `/login`, then `/exit`. Then tell the session of step 11.
   Check: that session repeats the Sonnet probe (`sonnet-run.sh` with the arguments of the harness, `-S` included) and gets `OK`.
   Order: a failed login in the run of step 11 spends the 12 Sonnet attempts, because no pair is replayed.
>>> 11. Rerun 00183 in full with the 00230 harness
   Decided by the user 2026-12-23: full rerun, 24 attempts (Qwen and Sonnet), as a new run. Keep the old run intact.
   State 2026-12-24: a fresh rerun was prepared on 2026-12-20 in `~/.local/state/agent-evidence/00183/ivan-rerun` (12 new tasks, own `protocol.md`). Use it. Do not vet the old `ivan-run` again.
   Its formal vet died on 2026-12-21 at task 12 and left a stale `.gate-in-flight` marker. The marker is removed and the vet ran again (`rerun-prep/session-2026-12-24/vet.sh`).
   Vet result 2026-12-24 15:46: exit 0, 12 of 12 tasks `ready`, harness at `94b752f`. Do not vet again.
   Server: step 9 starts it. `start-qwen.sh` of step 3 is the wrong script: it serves Qwen3.8. The new script uses the Qwen4 flags of the 2026-12-13 run with `--reasoning-effort high`.
   Continuity samples before and after `run`: `rerun-prep/session-2026-12-24/sample_server.py` (`lsof` and `psutil` work in the sandbox; `ps` does not, and no warrant is necessary).
   Order: vet, sample, `run` (command in the design, "Harness commands", with the evidence directory `ivan-rerun`), sample, blind review, render, comparison, archive, public bundle.
   Run script: `rerun-prep/session-2026-12-24/run.sh`. It probes both engines, stops before any dispatch when one fails, and takes both samples.
   State: `run` started 2026-12-25 23:12:53 as run `ivan-00183` in `ivan-rerun/runs/` (harness at `6c5cbe3b`, both probes OK). Do not start it again.
   Do not change `skills/use-qwen` or `skills/use-sonnet` in the main checkout until the run ends: the run uses these files live.
   Codex review route: dry run passed 2026-12-25 (model `gpt-6.3-astra`, record `rerun-review/dryrun/dryrun-codex.json`).
   Review scripts: `docs/dev/tmp/00183-rerun/review/` (`dryrun.py`, `build_packets.py`, `run_reviews.py`, `access_scan.py`, `write_audit.py`). Bundle scripts of the first run: `docs/dev/tmp/00183-bundle/`.
   The Copilot monthly quota is used up (2026-12-23), so the review has no Copilot fallback before the reset. A packet that fails twice on the Codex route waits for the reset.
   Copilot route: on 2026-12-20 it could not start Node under the PATH that the design prescribes (private `protocol.md`, "Review"). Repair it and pass its dry run before a packet goes to it, or record the route as unavailable.
   The harness contract is in section 7 of `skills/use-qwen/references/eval-runbook.md`. Step 12 runs the fresh review.
   Check: `report.md` shows server continuity `verified`, 24 terminal pairs and 24 qualifying blind reviews. `verify` exits 0 on the evidence directory and on a restored archive copy. The public bundle is committed.
12. Run the fresh review of 00183 in a new session
   Why: step 14 needs a converged review, and no step ran one. The batch is `phase: paused` at cycle 2 of cap 2 with 3 recorded findings (`state.json`, 2026-12-25). Step 8 resolved them by hand.
   Do: after step 11 commits the new bundle, the session of step 11 starts a fresh session (Herdr tab, `~/bin/run-agent`) and gives it `/autopilot:run-autopilot`. Its Cap-Pause Resume Handler asks for resume or abandon: choose resume with a raised cap. Never run the review in the session of step 11.
   Check: the new review file for 00183 records all lenses, and the batch leaves `phase: paused`.
   Order: the review must see the rerun evidence of step 11. Steps 13 and 14 finalize after it.
13. Fix the stale 'qualified Q6 model' wording in PRD 00183
   Why: the wording is at PRD line 30, and Qwen4 Q4 at high was run.
   Do: fix it at 00183 finalize. The final report must name the opus-worker-for-Ivan deviation, the Qwen4 approval without a qualifying eval, effort high, the task 12 stray-edit recurrence and 22 of 24 blind reviews.
   Order: step 14 finalizes 00183 and writes the final report. Moved here from "Later" on 2026-12-24.
14. Finish the batch after the review converges (done gate)
   Then push local `master` if it is ahead of `origin`. State 2026-12-24: `master` is in sync with `origin`.
   PRD 00183 remains in `wip`. The design invalidates the 12 Qwen attempts because continuity is unverified. Blind review covered 22 of 24 attempts. Before closeout, obtain qualifying evidence or an explicit operator disposition for the unmet criteria, then complete a fresh review.
   State 2026-12-23: batch `202612102227` is still `phase: paused`, cycle 2. No review ran after 2026-12-16.
   PRD 00230 (harden evaluation evidence before the 00183 rerun) is done and on `master`. It records the provider URL and the server samples, and it vets uv projects. A 00183 rerun with it can give the qualifying evidence.
   Merge `1e4fa1f` named the 00230 branch as a parent but left its changes out of the tree. `e1eecfd` restores them (gate `PASS 5842 FAIL 0 SKIP 12 EXIT 0`).
   `master` was pushed on 2026-12-23 (user decision): merge `c58ae67` brought in `origin/master` (PR #61 `drive-autopilot`), gate `PASS 5879 FAIL 0 SKIP 12 EXIT 0`. The push no longer waits for 00183.
   For later pushes, do not use `pull --rebase`: local `master` holds merge commits. Each lane must rebase or merge on the new `master`.
   The worktree `qwen-eval-evidence` and its branch `bugfix/qwen-eval-evidence` were removed on 2026-12-23 (step 2 below "Later").

## Agoge walk (done 2026-12-13)

- [x] **All 34 findings walked.** 30 accepted, 4 rejected, finding 3 fixed before the walk. PRDs 00201-00228 are in `prds/backlog/` (00228: sibling defects in `confluence_embed_images.py`). The report is tracked: `docs/dev/project-management/audit-results/agoge-2026-12-06.md`.
- [x] **Finding 7 option C filed** as buvis/agent-plugins#34.
- [ ] Check the git-ferry copy of `list-dep-prs.sh` for the loop from finding 33
  Unchecked in the walk. The copy is in the agent-plugins repo, and no issue exists for it.

## Backlog lanes (beside 00183)

Each lane is one worktree and one fresh session. Run its PRDs in order, one at a time, with `/autopilot:run-autopilot <prd-filename>`. Do not batch use-qwen PRDs (00221, 00222, 00227) while 00183 is open. The debrief-meeting PRDs (00218, 00219, 00220) can run: the `bugfix/debrief-dependency-audit` worktree merged on 2026-12-23.

- [ ] **Lane A, `feature/backlog-small`:** run 00210 to 00217
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-small`. PRDs: 00210, 00211, 00212, 00213, 00214, 00215, 00216, 00217.
  State 2026-12-23 09:11: 00210 to 00216 are in `prds/done/` on the branch. 00217 is in `prds/hold/` (stalled; its work is on branch `fast-track/00217-glean-git-dir-escapes-home-v1-c1`, 3 commits, not in the lane).
  The lane plan adds 00229 (step 10, not run; the PRD is on `master` only). A session rebased the lane at 09:08 to return the held PRDs. The branch is clean, not pushed, 69 ahead of `master` and 66 behind.
  State 2026-12-25 02:20: the lane is still on its step 9 (00217 in `prds/hold/`), and 00229 has not run. Its plan has a new step 11b (walk the agoge QA packets, waiting for the user). The branch is 70 ahead of `master` and 83 behind.
- [ ] **Lane B, `feature/backlog-confluence`:** run 00204 to 00209, then 00228
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-confluence`. 00207 needs 00205 and 00206 done first.
  State 2026-12-23 09:11: 00204 to 00209 are in `prds/done/` on the branch (one combined commit, `348fd75`). 00228 is built and reviewed; only the finalize session is left (lane step 9).
  Lane steps 10 to 17 are open (follow-up PRDs, CI checks, one operator check). The branch is clean, not pushed, 8 ahead of `master` and 32 behind. Keep `refs/private/backlog-confluence/02e2099` private.
  State 2026-12-25 20:37: the lane is on `origin/master` (`4066436`, 21 commits, with PRD 00235). Local `master` of the main checkout does not have it yet.
- [ ] **Lane C, `feature/backlog-brush`:** run 00223 to 00226, then 00200
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-brush`. Export `DEVTMP_OUTWARD_STORES` before 00225 runs, or linked stores stop being purged.
  State 2026-12-23 09:11: 00223 to 00226 and 00200 are in `prds/done/` on the branch. The lane added PRD 00231 (devtmp store containment): built and reviewed, finalize session left (lane step 22f).
  Open before the draft pull request (lane step 22): 22a (test follow-ups), 22d (decide on 4 critical Codex findings), 22e (00231 review residuals). Then the Linux and Windows CI checks.
  The branch is clean and on `origin` (3 commits not pushed), 63 ahead of `master` and 41 behind.

- [ ] **Merge the lanes one at a time: A, then B, then C.**
  Rebase each on `master` first. Every PRD adds a `CHANGELOG.md` line under `[Unreleased]`, so resolve conflicts by keeping both lines.
  State 2026-12-23: the `feature/follow-up-skill` worktree is gone (merged, see "Later"). Each lane also conflicts in both `dispatch-metrics.jsonl` files: keep the rows of both sides.
  The lane plans disagree on the method: lane A merges into `master` and pushes, lane C opens a draft pull request for CI. Lane A is not ready while 00217 is on hold and 00229 has not run.

- [ ] **Check the AppArmor step of 00204 and the new env var names of 00201**
  The AppArmor step of 00204 was written without a test on a real AppArmor host. Confirm the step in the review.
  The same applies to the new env var names in 00201 (release group): check them when 00201 runs.
  State 2026-12-23: 00204 is done in lane B. Lane B step 13 checks the `mermaid` CI job after the branch reaches `master`. The 00201 part stays open.

## HOLD: release group (do not start)

- [ ] Run 00201, 00202, then 00203 (the 0.3.0 release)
  Hold until lanes A to C have merged, so the changelog backfill (00202) sees every fix.
  00203 also needs an `Operator go:` line in the PRD before its tag push and GitHub release.

## Later

- [x] Run braid to lay the two missing drive-autopilot links (the user runs it)
- [x] Remove the merged worktree qwen-eval-evidence and its branch
  Check `docs/dev/tmp/` in the worktree first: the removal deletes it. Make sure that no session uses the worktree.
  Then run `git worktree remove` and `git branch -d bugfix/qwen-eval-evidence`.
  Done 2026-12-23: worktree and branch removed. Its temporary files are in `docs/dev/tmp/worktree-qwen-eval-evidence/` of the main checkout.
- [ ] Run the use-qwen PRDs 00221, 00222, 00227
  Order: after 00183 closes (step 14). Do not batch them while 00183 is open.
- [x] Merge or drop the worktree debrief-dependency-audit (one docs commit, 7773758)
  The commit adds 4 `CHANGELOG.md` lines and an audit resolution document dated 2026-11-18. The worktree also holds `docs/dev/tmp/` content.
  Done 2026-12-23: the commit is on `master` as `8f2d0db` (cherry-pick, no conflict). Worktree and branch removed.
  Its temporary files, with the review prompt and output that the audit document names, are in `docs/dev/tmp/worktree-debrief-dependency-audit/` of the main checkout.
- [ ] Run the debrief-meeting PRDs 00218, 00219, 00220
  State 2026-12-23: the debrief audit worktree merged (step 4). These PRDs can run now. No lane holds them.
- [ ] Qualify Qwen4-35B with its own eval
  Its registry line has no eval behind it. PRD 00183 is the first evidence.
- [ ] Optionally set `_AUTOPILOT_COORDINATOR_EFFORT=high` for a later `autoclaude` batch
- [x] Lay the links of the new `follow-up` skill. The user ran `braid`: `braid --check` shows 0 drift (2026-12-13). The skill is on `master` as `7f9ee23`; its branch and worktree are gone.
- [x] PRD 00200 (`brush` remote and integrity facts) was in no lane. Added to Lane C on 2026-12-13: step 11 of the lane plan, after 00226 and before the pull request.
- [x] herdr-app: make `plan.mjs done N` and `point N` name one step without doubt (waiting for a session in `~/.config/herdr-app`: the sandbox of an agent-skills session cannot write there).
  Defect: `find(n)` in `bin/plan.mjs` takes the first step whose label is N. `parse` in `mods/tab-notes/plan.js` labels a bullet by its place below its heading, so a label repeats in a plan with more than one list.
  Evidence: in this plan, labels 5 and 6 each name a ticked bullet below "Done" and a bullet below "Later". `done 6` toggles the one below "Done".
  Proposed change: when N names more than one step, exit 1 and list each candidate with its line number. Accept a line number as the address, for example `done L52`.
  Proposed checks: add both cases to `mods/tab-notes/plan.test.mjs`. Update "The plan command" in `docs/worktree-plan.md`.
  Record it there as an intake item (`docs/dev/project-management/intake/new/`), or fix it at once: it is a small change.
- [x] follow-up skill: replace the hand-tick rule with the new address form of plan.mjs
- [ ] Check the first `/follow-up` run that writes a PRD
  The PRD path has not run with the skill text of 2026-12-24. The step waits for a report with such an item.
  2026-12-23: the decision path ran once (00183, answer written to step 11 before the next item). The PRD path has not run yet.
  2026-12-24: the skill was rewritten. It re-assesses the whole plan, puts each step where it runs and keeps step lines short. Two scratch trials passed. In the same real run, check the order of the steps, the length of the lines and the plan changes that the report lists.
  2026-12-24: the first real run after the rewrite processed its own report (5 items). It asked no decision and wrote no PRD, so both paths stay open.
  That run shortened 12 open lines, corrected the line of the debrief-meeting PRDs, moved one step (now step 13) and corrected one note. No open step line is over 100 characters. Its scope change is `92587c8`.
  2026-12-25: the second real run (4 report items, 1 item from a finding) asked no decision and wrote no PRD. It added two steps in run order (now steps 9 and 12) and split the user action out of step 11. Both paths stay open.
  2026-12-25: the third real run asked one decision (what happens to this step), so the decision path ran with the new text. It gave the background, four options with good, bad and ugly, and the recommended option first. The PRD path stays open.
  Decided by the user 2026-12-25: this step stays in "Later" as an exception to the scope of the plan. Do not report it as outside the scope again.
- [x] After 00183 closes, open a PRD for the use-qwen vet gap on task 12: a vet with --no-project missed the stray-edit that engines hit with uv run pytest and uv sync (deferred R5/R8 in the 00183 review ledger).
  Done by PRD 00230 (2026-12-20): `vet` refuses a uv-project candidate that hides setup writes, for example with `--no-project`.
- [ ] Check the use-gemini model pin for Carl (waiting for the Copilot quota reset)
  Wait check: `test "$(date +%Y%m%d)" -ge 20270101`
  Copilot reports model gemini-3.8-flash not available (cycle 2 review, 2026-12-16). Check the pin before the next review.
  State 2026-12-23: Carl failed again in the 00228 review (2026-12-22): Copilot refused `gemini-3.8-flash` and the native CLI exited 1.
  Waiting for the Copilot monthly quota reset. Probe 2026-12-23: Copilot answers "not available" to an unknown model, but "You have exceeded your monthly quota" to `gemini-4-neon`, so that id is in its catalog.
  After the reset: run `copilot --model gemini-4-neon -s -p "Reply with OK"`. If it answers, set `DEFAULT_COPILOT_MODEL` in `skills/use-gemini/scripts/gemini-run.sh` to it, update the comments and `test_gemini_run.sh`, and add a CHANGELOG line.
