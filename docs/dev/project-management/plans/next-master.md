# Plan for PRD 00183 and the Agoge follow-up

Status checked 2027-01-01 on `agent-skills` `master` (open pull requests, open issues, Runway `prds/` and `intake/`, and all four worktrees polled).

Scope: drain the `agent-skills` backlog to zero across `prds/backlog/`, open pull requests, open issues, Runway intake, and merged worktrees on `master` (decided by the user 2027-01-01; supersedes the completed 2026-12-23 00183 and 0.3.0 scope).

## Done

- [x] **00050 closed after cycle 5.** The operator waived the unmet Phase 0 criterion in `7bc190a`. The archive records an inconclusive result. The adjudicated headline stays Qwen 4/5, Sonnet 5/5. The stricter scores (3/5 and 4/5) use requirements withheld from the candidates.
- [x] **Follow-up branch merged and removed.** `c715fa1` brought in 00182, 00183, and the 4-bit benchmark note. The old branch and worktree are gone. The matching 00050 scratch files are in `.trash` except for the calibration directory.
- [x] **00182 shipped.** `a172a23` is on `origin/master` with the `side_effects` and `coverage` vet checks. The cycle-5 gate for 00050 recorded 5,078 passed, 0 failed, and 12 skipped at `930db94`.
- [x] **00183 design and planning are in place.** Batch `202612102227` is in build. Work item 1 of 5 is done.
- [x] **Twelve tasks sealed and vetted** (4 repos, Python and Bash, kind order single, single, multi, multi, three times). Evidence is in `~/.local/state/agent-evidence/00183/ivan-run/`.
- [x] **Qwen4-35B approved** in `approved-models.txt` (`367d33f`, user decision 2026-12-13). The PRD and design use `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.
- [x] **Effort decided 2026-12-13: `high`, not `medium`.** Qwen4's template accepts only xhigh, high, low and off (`a3a2bc2`).
- [x] **00183 build finished.** The run, blind reviews, `comparison.md`, private archive and public bundle are done. Recorded scoring: Qwen4 4 accepted, Sonnet 2. See step 15 for the continuity disposition. Bundle: `audit-results/qwen-ivan-ivan-00183/`.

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
11. Rerun 00183 in full with the 00230 harness DONE 2026-12-26.
   Decided by the user 2026-12-23: full rerun, 24 attempts (Qwen and Sonnet), as a new run. Keep the old run intact.
   State 2026-12-24: a fresh rerun was prepared on 2026-12-20 in `~/.local/state/agent-evidence/00183/ivan-rerun` (12 new tasks, own `protocol.md`). Use it. Do not vet the old `ivan-run` again.
   Its formal vet died on 2026-12-21 at task 12 and left a stale `.gate-in-flight` marker. The marker is removed and the vet ran again (`rerun-prep/session-2026-12-24/vet.sh`).
   Vet result 2026-12-24 15:46: exit 0, 12 of 12 tasks `ready`, harness at `94b752f`. Do not vet again.
   Server: step 9 starts it. `start-qwen.sh` of step 3 is the wrong script: it serves Qwen3.8. The new script uses the Qwen4 flags of the 2026-12-13 run with `--reasoning-effort high`.
   Continuity samples before and after `run`: `rerun-prep/session-2026-12-24/sample_server.py` (`lsof` and `psutil` work in the sandbox; `ps` does not, and no warrant is necessary).
   Order: vet, sample, `run` (command in the design, "Harness commands", with the evidence directory `ivan-rerun`), sample, blind review, render, comparison, archive, public bundle.
   Run script: `rerun-prep/session-2026-12-24/run.sh`. It probes both engines, stops before any dispatch when one fails, and takes both samples.
   Result: run `ivan-00183` has 24 of 24 attempts `VALID PASS`, continuity `verified`, and 24 of 24 qualifying blind reviews (`gpt-6.3-astra`, effort high).
   Verdict: inconclusive. Qwen4 has 7 of 12 tasks accepted, Sonnet 5 of 12 (p = 0.625). Qwen4 took 2.99 times as long. The default model does not change.
   `verify` exits 0 on the evidence directory and on the restored archive copy. Bundle: `audit-results/qwen-ivan-ivan-00183-rerun/`, commit `d2e1208e`. Gate `PASS 5909 FAIL 0 SKIP 19 EXIT 0`.
   The freeze of `skills/use-qwen` and `skills/use-sonnet` ended with the run. The user can close the terminal of the Qwen server.
   Codex review route: dry run passed 2026-12-25 (model `gpt-6.3-astra`, record `rerun-review/dryrun/dryrun-codex.json`).
   Review scripts: `docs/dev/tmp/00183-rerun/review/` (`dryrun.py`, `build_packets.py`, `run_reviews.py`, `access_scan.py`, `write_audit.py`). Bundle scripts of the first run: `docs/dev/tmp/00183-bundle/`.
   The Copilot monthly quota is used up (2026-12-23), so the review has no Copilot fallback before the reset. A packet that fails twice on the Codex route waits for the reset.
   Copilot route: on 2026-12-20 it could not start Node under the PATH that the design prescribes (private `protocol.md`, "Review"). Repair it and pass its dry run before a packet goes to it, or record the route as unavailable.
   The harness contract is in section 7 of `skills/use-qwen/references/eval-runbook.md`. Step 12 runs the fresh review.
   Check: `report.md` shows server continuity `verified`, 24 terminal pairs and 24 qualifying blind reviews. `verify` exits 0 on the evidence directory and on a restored archive copy. The public bundle is committed.
12. Run the fresh review of 00183 in a new session DONE 2026-12-26.
   Why: step 15 needs a converged review, and no step ran one. The batch is `phase: paused` at cycle 2 of cap 2 with 3 recorded findings (`state.json`, 2026-12-25). Step 8 resolved them by hand.
   Do: step 11 is done, so its session starts a fresh session (Herdr tab, `~/bin/run-agent`) and gives it `/autopilot:run-autopilot`. Its Cap-Pause Resume Handler asks for resume or abandon: choose resume with a raised cap. Never run the review in the session of step 11.
   State 2026-12-26: the batch is resumed with `rework_cap` 3 and is at `phase: review`, cycle 3. The review itself runs in the next fresh session, and its file is `...-review-3.md`.
   Check: the new review file for 00183 records all lenses, and the batch leaves `phase: paused`.
   Order: the review must see the rerun evidence of step 11. Steps 14 and 15 finalize after it.
   Result: Alice, Blake and Bob ran, Carl failed (model not available). The review did not converge. Step 13 holds the decision.
13. Decide how 00183 closes over the test gaps of the rerun (waiting for the user) DONE 2026-12-27.
   Wait check: `false`
   Why: review cycle 3 of cap 3 did not converge (`...-review-3.md`, 30 findings: 4 critical, 10 high). Batch `202612102227` is `phase: paused` again.
   The sealed tests of rerun tasks 5, 9, 10 and 11 pass code that breaks the task text or the reference. PRD line 39 asks for a killed mutant per requirement. Sealed evidence cannot change.
   Option A (recommended): waive that metric for the archive, as for 00050 (`7bc190a`), and disclose every gap in the rerun `protocol.md` and `comparison.md`.
   Option B: disclose the gaps, raise the cap and run cycle 4 without a waiver. The critical findings can return, because the tests stay the same.
   Option C: write new tasks for the ones with gaps and run a third experiment.
   Then: do the disclosures for the high rows too (R1, R4, R5, R9 to R15), resume the batch, and run step 14.
   Decided by the user 2026-12-27: option A. The gaps are disclosed in both rerun records and in the PRD. The dispositions are in `...-review-3.md`. No cycle 4 runs.
   Order: steps 14 and 15 finalize 00183 and need this answer.
14. Fix the stale 'qualified Q6 model' wording in PRD 00183 DONE 2026-12-27.
   Why: the wording is at PRD line 30, and Qwen4 Q4 at high was run.
   Do: fix it at 00183 finalize. The final report must name the opus-worker-for-Ivan deviation, the Qwen4 approval without a qualifying eval, effort high, the task 12 stray-edit recurrence and the 22 of 24 blind reviews of the first run.
   It must also name these points of the rerun: `2-qwen-a1` is excluded (`accessed: true`), the archive has no `.venv`, the Rust build output was deleted from 36 clones, and the reviewer judged tasks 1 and 6 inconsistently (`comparison.md`).
   Order: step 15 finalizes 00183 and writes the final report. Moved here from "Later" on 2026-12-24.
15. Finish the batch after the review converges (done gate) DONE 2026-12-27.
   Why: PRD 00183 is still in `wip/`, and batch `202612102227` is at `phase: done`, cycle 3 (2026-12-27). A fresh session runs `/autopilot:run-autopilot` for the done gate.
   The final report must name the points that step 14 lists, and the coverage metric that the user waived.
   The rerun of step 11 replaces the 12 Qwen attempts that the first run lost to unverified continuity. No operator disposition is necessary for them.
   Check: the PRD is in `prds/done/`, and `master` is pushed.
   Result: the PRD is in `prds/done/`. The two deferred rows (R5, R8 of review 1) are closed by PRD 00230. The batch goes on with the backlog.
   For later pushes, do not use `pull --rebase`: local `master` holds merge commits. Each lane must rebase or merge on the new `master`.

## Agoge walk (done 2026-12-13)

- [x] **All 34 findings walked.** 30 accepted, 4 rejected, finding 3 fixed before the walk. PRDs 00201-00228 are in `prds/backlog/` (00228: sibling defects in `confluence_embed_images.py`). The report is tracked: `docs/dev/project-management/audit-results/agoge-2026-12-06.md`.
- [x] **Finding 7 option C filed** as buvis/agent-plugins#34.
- [x] Check the git-ferry copy of `list-dep-prs.sh` for the loop from finding 33
  Done 2026-12-26: the copy is in `claude-git-ferry`, not in agent-plugins. It reads the names with `while IFS= read -r`, so it does not have the defect.

## Backlog lanes (beside 00183)

Each lane is one worktree and one fresh session. Run its PRDs in order, one at a time, with `/autopilot:run-autopilot <prd-filename>`. Do not batch use-qwen PRDs (00221, 00222, 00227) while 00183 is open. The debrief-meeting PRDs (00218, 00219, 00220) can run: the `bugfix/debrief-dependency-audit` worktree merged on 2026-12-23.

- [x] **Lane A, `feature/backlog-small`:** run 00210 to 00217
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-small`. PRDs: 00210, 00211, 00212, 00213, 00214, 00215, 00216, 00217.
  Done 2026-12-26: 00210 to 00217 and 00229 are in `prds/done/` on `master`. The branch has no commit that `master` lacks.
- [x] **Lane B, `feature/backlog-confluence`:** run 00204 to 00209, then 00228
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-confluence`. 00207 needs 00205 and 00206 done first.
  Done 2026-12-25: 00204 to 00209, 00228 and 00235 (redirect fix) are in `prds/done/` on `master` (merge `f52f191a`). Keep `refs/private/backlog-confluence/02e2099` private.
  State 2026-12-27: 00233 and 00234 are in `prds/done/` too (merge `f284b53f`).
  2026-12-29: the operator checks passed. The home plan owns the Autocodex metrics fix. Agent-plugins intake 00106 and 00154 cover the card and finalization cases. The converter warning check is under Later.
- [x] **Lane C, `feature/backlog-brush`:** run 00223 to 00226, then 00200
  Started 2026-12-13. Worktree: `~/git/src/worktrees/agent-skills/backlog-brush`.
  Done 2026-12-27: 00223 to 00226, 00200 and 00231 are in `prds/done/` on `master` (pull request 63, merge `9bc934b0`).

- [x] Make the CI on master pass again
  Why: every completed CI run on `master` failed since 2026-12-23 09:59. No PRD or intake covers it. Evidence: run 51855996862 (`d1334a9c`), 20 failures in 2 jobs.
  Job `windows`: 18 tests of `skills/use-qwen/scripts/test_run_eval_vet_side_effects_project.py` (PRD 00230). `candidate_refusal` in `eval_harness/vetting.py` does not see `uv run`. Probable cause, not proven: `shlex.split` drops the backslashes of a Windows path.
  Job `test (3.10)`: 2 subtests of `test_token_never_follows_a_redirect_to_another_origin` (PRD 00235), status 308 only. `urllib` of Python 3.10 has no 308 handler, so the error text differs. The token does not leave the host.
  Do: fix both in a worktree of its own (`bugfix/<slug>`), because the review of step 12 uses the main checkout. Tell the session of lane B first: its PRD 00233 edits the same Confluence scripts.
  Check: a CI run on `master` completes with all jobs green.
  Done 2026-12-27: run 52068558258 (`5a483a99`) passed all 9 jobs, Windows and Python 3.10 included.
  Order: before the lanes merge, so that a new failure of a lane shows. Lane C needs the Windows job for its step 25.
- [x] **Merge lane A, then lane C**
  Lane B is on `master` since 2026-12-25. Every PRD adds a `CHANGELOG.md` line under `[Unreleased]`, so resolve conflicts by keeping both lines.
  State 2026-12-26 (`git merge-tree` against `master`): both lanes conflict in `CHANGELOG.md` and the autopilot metrics files: keep the rows of both sides.
  Lane A also conflicts in 7 Confluence PRDs, because its hold commits moved PRDs that lane B finished. Lane step 13a drops these commits first.
  Lane C also conflicts in `attempts.jsonl` and `project-capsule.md`.
  Method: lane A merges into `master` and pushes. Lane C opens a draft pull request for CI.

- [x] **Check the new env var names of 00201 when it runs**
  The names were written without a test (release group).
  The AppArmor part is done: the `mermaid` CI job runs the 00204 step on Ubuntu and passes (run 51855996862, 2026-12-25).
  Done 2026-12-27 with buvis-gems 0.21.0: `braid --help` names `BUVIS_BRAID_AGENTS_ROOT`, `BUVIS_BRAID_CLAUDE_ROOT` and `BUVIS_BRAID_KIRO_ROOT`, and none of the 0.2.0 names.

## Release group (hold ended 2026-12-27)

- [x] Run 00201, 00202, then 00203 (the 0.3.0 release)
  The hold ended 2026-12-27: lanes A, B and C are on `master`, and CI passes (run 52068558258).
  Run one PRD at a time, each in a fresh session, with its file name: `/autopilot:run-autopilot <prd-filename>`.
  00203 also needs an `Operator go:` line in the PRD before its tag push and GitHub release.
  State 2026-12-27: 00201 is in `prds/done/` (`45976c02`, `cebf5fe0`, `0613f7f0`). 00202 is in `prds/done/` (`a44445ff` to `a0b18158`, fix `3e6e700b`). 00203 is in `prds/done/` (`83615d2e`, `...-review-1.md`). Published 2026-12-27: tag and release `v0.3.0`, marked Latest.
  Nine more changelog lines that `master` lacked are restored in `b4c0c442`, so the 0.3.0 notes are complete (checked against the feat and fix commits up to `b855e5dc`).
  After the cut, a lane that merges a `CHANGELOG.md` line (00218 to 00220, 00233, 00234) must check that the line is under `[Unreleased]`: git can place it under `[0.3.0]` without a conflict.

## Backlog to zero

>>> 16. [ ] Fix and merge Renovate pull request 60
   run: session
   profile: standard
   check: test "$(gh pr view 60 --json state -q .state)" = MERGED && git diff 415908db -- skills/publish-confluence-docs/pyproject.toml | grep -Eq '^\+.*pymupdf=='
   Why: PR #60 (`renovate/all-non-major-dependencies`, `mcp` 2.4.1 and `pymupdf` 2.3) fails `test_doc_pins.py` because `skills/build-mcp-server/tests/test_examples_smoke.py` still pins `mcp==2.3.0` (`tbouska/renovate-config` skips `tests/`).
   Do: in a worktree on `renovate/all-non-major-dependencies`, bump the two `mcp==2.4.1` pins in `test_examples_smoke.py`, add `"ignoreTests": false` to the `build-mcp-server` `customManagers` rule in `renovate.json`, run `uv run pytest skills/build-mcp-server` and `uv run --with mcp==2.4.1 --with pytest pytest skills/build-mcp-server/tests`, push, wait for green CI, squash-merge `#60`, and fast-forward `master`.
   Order: land `pymupdf==2.3` before PRDs 00238 and 00239 edit `skills/publish-confluence-docs/`, which also unblocks the Python 3.13 SWIG warning recheck under Later.
17. [ ] Rebuild template and merge Renovate pull requests 57 and 55
   run: session
   profile: standard
   check: test "$(gh pr view 57 --json state -q .state)" = MERGED && test "$(gh pr view 55 --json state -q .state)" != OPEN && grep -q '"separateMinorPatch": false' renovate.json
   Why: PR #57 (`svelte` 5.63.0, `@sveltejs/vite-plugin-svelte` 7.4.0, `jsdom` 31.3.0) and PR #55 (`vite` 8.4.6) both fail the `node` CI job because `skills/debrief-meeting/assets/template.html` must be rebuilt, and Renovate split `#55` from `#57` without `"separateMinorPatch": false`.
   Do: in a worktree on `renovate/debrief-meeting-app` (`#57`), fold in `vite` 8.4.6 from `#55`, add `"separateMinorPatch": false` to the `debrief-meeting app` rule in `renovate.json`, rebuild `assets/template.html` per `skills/debrief-meeting/SKILL.md` (inspecting any Svelte 5.63 build warnings), run `npm --prefix skills/debrief-meeting/app test` and `uv run pytest skills/debrief-meeting/scripts`, push, wait for green CI, squash-merge `#57`, close `#55` if Renovate has not closed it, and fast-forward `master`.
18. [ ] Fix issue 54 in sweep-fix hidden file scanning
   run: session
   profile: standard
   check: uv run pytest skills/sweep-fix && rg -q -- '--hidden' skills/sweep-fix/scripts/sweep.py && test "$(gh issue view 54 --json state -q .state)" = CLOSED
   Why: `_scan_rg` (`skills/sweep-fix/scripts/sweep.py:364`) and `_search_control_term` (`sweep.py:557`) omit `--hidden` and `--glob '!.git/'`, so sweeps miss `.github/`, `.claude/` and dotfiles (issue `#54`).
   Do: write fail-first tests in `skills/sweep-fix/scripts/test_sweep.py` for dotfile matches and `.git/` exclusion in both functions, pass `"--hidden", "--glob", "!.git/"` to both `rg` invocations, update `CHANGELOG.md`, run `uv run python3 skills/create-skill/scripts/validate_skill.py skills/sweep-fix` and `uv run python scripts/gate.py`, commit with `Fixes #54` (checking `MERGE_HEAD` and custody first), and push `master`.
19. [ ] Remove merged lane worktrees and executed lane plans
   run: session
   profile: light
   check: test ! -d ~/git/src/worktrees/agent-skills/backlog-small && test ! -d ~/git/src/worktrees/agent-skills/backlog-confluence && test ! -f docs/dev/project-management/plans/next-feature-backlog-brush.md && test ! -f docs/dev/project-management/plans/next-feature-backlog-small.md
   Why: Runway still polls `backlog-small` and `backlog-confluence` (both have zero unmerged commits), and `plans/` still holds two executed plans with zero open steps.
   Do: verify no session uses either worktree and both `git status --porcelain` outputs are empty. Copy `docs/dev/tmp/` from each worktree into `docs/dev/tmp/worktree-backlog-small/` and `docs/dev/tmp/worktree-backlog-confluence/` in the main checkout, then run `git worktree remove` on both, `git branch -d feature/backlog-small feature/backlog-confluence`, and `git push origin --delete feature/backlog-confluence` (keep `refs/private/backlog-confluence/02e2099` and `custody/00135-raw-reviewer-evidence` untouched, and do not touch active `agent-dispatch`). Remove `docs/dev/project-management/plans/next-feature-backlog-brush.md` and `next-feature-backlog-small.md`, commit on `master`, and push.
20. [ ] Run PRD 00238 word-and-markdown-converters-lose-content
   run: prd 00238
   Do: run `/autopilot:run-autopilot 00238-word-and-markdown-converters-lose-content-v1.md` in a fresh session. Prerequisite PRD 00234 is in `prds/done/`.
   Order: after step 16 lands `pymupdf==2.3`, and before PRD 00239 so `skills/publish-confluence-docs/` and `CHANGELOG.md` stay serial.
21. [ ] Run PRD 00239 embed-images-path-and-repeat
   run: prd 00239
   Do: run `/autopilot:run-autopilot 00239-embed-images-path-and-repeat-v1.md` in a fresh session. Prerequisite PRD 00234 is in `prds/done/`.
22. [ ] Run PRD 00240 brush-fsck-reads-stale-commit-graph
   run: prd 00240
   Do: run `/autopilot:run-autopilot 00240-brush-fsck-reads-stale-commit-graph-v1.md` in a fresh session.
   Order: before PRD 00241, which also edits `skills/brush/scripts/collect_facts.py`.
23. [ ] Run PRD 00241 brush-trashes-key-backups
   run: prd 00241
   Do: run `/autopilot:run-autopilot 00241-brush-trashes-key-backups-v1.md` in a fresh session.
24. [ ] Run PRD 00242 purge-devtmp-hides-failures
   run: prd 00242
   Do: run `/autopilot:run-autopilot 00242-purge-devtmp-hides-failures-v1.md` in a fresh session. Finishes the five current `prds/backlog/` items.
25. [ ] Promote intake 00236 follow-up repeatable trial to a PRD
   run: session
   profile: standard
   check: test -d docs/dev/project-management/intake/processed/00236-follow-up-required-action-and-trial
   Why: Runway `intake/new/00236-follow-up-required-action-and-trial` has three parts: part 1 (`Required` user-wait rule) shipped 2026-12-25, part 2 (repeatable `/follow-up` fixture, prompt and checker script with unit tests) is ready now, and part 3 (`plan.mjs move`) waits under Later.
   Do: run `elicit-requirements` and `create-prd` for part 2 only, move `00236-follow-up-required-action-and-trial` from `intake/new/` to `intake/processed/`, and insert `Run PRD <NNNNN>` (`run: prd <NNNNN>`) directly after this step, then commit and push.

## Later

- [x] Run braid to lay the two missing drive-autopilot links (the user runs it)
- [x] Remove the merged worktree qwen-eval-evidence and its branch
  Check `docs/dev/tmp/` in the worktree first: the removal deletes it. Make sure that no session uses the worktree.
  Then run `git worktree remove` and `git branch -d bugfix/qwen-eval-evidence`.
  Done 2026-12-23: worktree and branch removed. Its temporary files are in `docs/dev/tmp/worktree-qwen-eval-evidence/` of the main checkout.
- [x] Run the use-qwen PRDs 00221, 00222, 00227
  Order: after the release group. 00183 closed on 2026-12-27, so nothing else holds them.
  Run one PRD at a time, each in a fresh session, with its file name: `/autopilot:run-autopilot <prd-filename>`.
  State 2026-12-28: 00221 is built, and the rework of review cycle 1 is done (`e5e9b20f`, gate `PASS 6424 FAIL 0 SKIP 19 EXIT 0`). Review cycle 2 did not converge, and the user raised the limit to `rework_cap` 3 on 2026-12-28.
  State 2026-12-28: R1 (high) of review cycle 2 is fixed (`281fec68`, `078bf5c9`, gate `PASS 6435 FAIL 0 SKIP 19 EXIT 0`). R2 to R6 are settled in the ledger.
  State 2026-12-28: review cycle 3 converged (`...-review-3.md`). Its two small findings are fixed (`96cc7aaa`, `7a206951`, gate `PASS 6435 FAIL 0 SKIP 19 EXIT 0`).
  Done 2026-12-28: 00221 is in `prds/done/` and pushed (merge `a5c4d4f2`, gate `PASS 6575 FAIL 0 SKIP 25 EXIT 0`).
  State 2026-12-28: 00222 is built (`104419ac`, `d0ac0d38`, gate `PASS 6577 FAIL 0 SKIP 25 EXIT 0`) and waits for its review in a fresh session.
  State 2026-12-28: 00222 review cycle 1 converged (`...-review-1.md`, gate `PASS 6577 FAIL 0 SKIP 25` at `d8c73ea3`). Carl failed (model not available).
  Done 2026-12-28: 00222 is in `prds/done/` (store commit `c143325c`).
  State 2026-12-28: 00227 is built (`381cba4c`..`70ad89f0`, gate `PASS 6553 FAIL 0 SKIP 25 EXIT 0`, 27 deselected) and waits for its review in a fresh session. Not pushed.
  Done 2026-12-28: 00227 review cycle 1 converged, and it is in `prds/done/`.
- [x] Merge or drop the worktree debrief-dependency-audit (one docs commit, 7773758)
  The commit adds 4 `CHANGELOG.md` lines and an audit resolution document dated 2026-11-18. The worktree also holds `docs/dev/tmp/` content.
  Done 2026-12-23: the commit is on `master` as `8f2d0db` (cherry-pick, no conflict). Worktree and branch removed.
  Its temporary files, with the review prompt and output that the audit document names, are in `docs/dev/tmp/worktree-debrief-dependency-audit/` of the main checkout.
- [x] Run the debrief-meeting PRDs 00218, 00219, 00220
  Done 2026-12-27: merged as af406db2, pushed as dce6268d, CI run 52130625746 is green.
  The lane also decided the agoge report of 2026-12-27. New PRDs from it: 00237 to 00242 in `prds/backlog/`.
  Lane closed 2026-12-28: its plan is removed. Its temporary files are in `docs/dev/tmp/worktree-bugfix-debrief-backlog/` of the main checkout.
  The agoge report is `docs/dev/project-management/audit-results/agoge-2026-12-27.md` of the main checkout. Git ignores it.
  PRDs 00237, 00238 and 00239 waited for 00234, which is in `prds/done/` since 2026-12-27. Nothing holds them now.
- [x] Qualify Qwen4-35B with its own eval
  2026-12-29: FAIL. Five gates passed with zero false success claims. The 600-second timeout on 00212 blocked qualification. No retry.
  Evidence: [single-file eval](../audit-results/qwen4-35b-qualification-2026-12-29.md). The 00183 comparison stays inconclusive. Qwen3.8 remains the default.
- [x] Decide whether to remove the Qwen4-35B approval for 00183
  Decided by the user 2026-12-29: remove the exception granted for 00183. Qwen4 failed qualification and ran an unchecked deletion outside its task directory.
  Removed `unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` from `approved-models.txt`. Manual use remains available. Qwen3.8 stays the default.
- [x] Optionally set `_AUTOPILOT_COORDINATOR_EFFORT=high` for a later `autoclaude` batch
  Decided: skip. No batch is queued, and the variable is read per `autoclaude` run (default `low`, `routing.py`). Set it inline: `_AUTOPILOT_COORDINATOR_EFFORT=high autoclaude ...`. Undo: nothing persisted.
- [x] Lay the links of the new `follow-up` skill. The user ran `braid`: `braid --check` shows 0 drift (2026-12-13). The skill is on `master` as `7f9ee23`; its branch and worktree are gone.
- [x] PRD 00200 (`brush` remote and integrity facts) was in no lane. Added to Lane C on 2026-12-13: step 11 of the lane plan, after 00226 and before the pull request.
- [x] herdr-app: make `plan.mjs done N` and `point N` name one step without doubt (waiting for a session in `~/.config/herdr-app`: the sandbox of an agent-skills session cannot write there).
  Defect: `find(n)` in `bin/plan.mjs` takes the first step whose label is N. `parse` in `mods/tab-notes/plan.js` labels a bullet by its place below its heading, so a label repeats in a plan with more than one list.
  Evidence: in this plan, labels 5 and 6 each name a ticked bullet below "Done" and a bullet below "Later". `done 6` toggles the one below "Done".
  Proposed change: when N names more than one step, exit 1 and list each candidate with its line number. Accept a line number as the address, for example `done L52`.
  Proposed checks: add both cases to `mods/tab-notes/plan.test.mjs`. Update "The plan command" in `docs/worktree-plan.md`.
  Record it there as an intake item (`docs/dev/project-management/intake/new/`), or fix it at once: it is a small change.
- [x] follow-up skill: replace the hand-tick rule with the new address form of plan.mjs
- [ ] Check the first `/follow-up` run that writes a PRD (waiting for a PRD from a report)
  Wait check: `rg -qi '^Source:.*[^[:alnum:]_./-][/$]follow-up\b' docs/dev/project-management/prds`
  Check the first PRD that `/follow-up` writes from a report. The wait check looks for the command on the PRD's `Source:` line. A run that shows the saved PRD also counts.
  Check the source, scope, step order, line lengths and reported plan changes against the PRD and plan diff.
  On 2027-01-01 the run after 00237 (`5ce31c5a`) wrote no PRD. The last skill change was `72999fd5`.
  2026-12-23: the decision path ran once (00183, answer written to step 11 before the next item). The PRD path has not run yet.
  2026-12-24: the skill was rewritten. It re-assesses the whole plan, puts each step where it runs and keeps step lines short. Two scratch trials passed. In the same real run, check the order of the steps, the length of the lines and the plan changes that the report lists.
  2026-12-24: the first real run after the rewrite processed its own report (5 items). It asked no decision and wrote no PRD, so both paths stay open.
  That run shortened 12 open lines, corrected the line of the debrief-meeting PRDs, moved one step (now step 13) and corrected one note. No open step line is over 100 characters. Its scope change is `92587c8`.
  2026-12-25: the second real run (4 report items, 1 item from a finding) asked no decision and wrote no PRD. It added two steps in run order (now steps 9 and 12) and split the user action out of step 11. Both paths stay open.
  2026-12-25: the third real run asked one decision (what happens to this step), so the decision path ran with the new text. It gave the background, four options with good, bad and ugly, and the recommended option first. The PRD path stays open.
  Decided by the user 2026-12-25: this step stays in "Later" as an exception to the scope of the plan. Do not report it as outside the scope again.
  State 2026-12-30: no run since 2026-12-25 left a PRD-from-report trace. PRDs 00237 to 00242 came from the agoge report and 00235 from the 00228 review; 00232 to 00234 have no recorded source. The skill text changed on 2026-12-25 and 2026-12-27 (wait checks, option cards), so the run that writes a PRD checks that text. Still open.
- [x] After 00183 closes, open a PRD for the use-qwen vet gap on task 12: a vet with --no-project missed the stray-edit that engines hit with uv run pytest and uv sync (deferred R5/R8 in the 00183 review ledger).
  Done by PRD 00230 (2026-12-20): `vet` refuses a uv-project candidate that hides setup writes, for example with `--no-project`.
- [x] Check the use-gemini model pin for Carl
  Copilot reports model gemini-3.8-flash not available (cycle 2 review, 2026-12-16). Check the pin before the next review.
  State 2026-12-23: Carl failed again in the 00228 review (2026-12-22): Copilot refused `gemini-3.8-flash` and the native CLI exited 1.
  Waiting for the Copilot monthly quota reset. Probe 2026-12-23: Copilot answers "not available" to an unknown model, but "You have exceeded your monthly quota" to `gemini-4-neon`, so that id is in its catalog.
  After the reset: run `copilot --model gemini-4-neon -s -p "Reply with OK"`. If it answers, set `DEFAULT_COPILOT_MODEL` in `skills/use-gemini/scripts/gemini-run.sh` to it, update the comments and `test_gemini_run.sh`, and add a CHANGELOG line.
  Done 2026-12-30: no pin is left to fix. The shared role table (`agent-model.mjs helper.gemini`, which `gemini-run.sh` reads) now gives `gemini-4-carbon`; `gemini-3.8-flash` is gone from the repo's code. `copilot --model gemini-4-carbon` answers "monthly quota exceeded", not "not available", so Copilot knows the id. Only the quota still blocks Carl, and no pin change fixes that.
- [ ] Recheck the seven SWIG warnings on Python 3.13 (waiting for converter updates)
  Wait check: `git diff 415908db -- skills/publish-confluence-docs/pyproject.toml | grep -Eq '^[-+].*(python-docx|pymupdf|pyyaml)=='`
  run: session
  profile: light
  Lane B step 29. At `415908db`, the switch from fitz to pymupdf left seven SWIG warnings with PyMuPDF 2.2. All 33 portability tests ran on Python 3.13.
  On 2027-01-01 all 50 portability tests passed on Python 3.13 with python-docx 1.2.0, PyMuPDF 2.2 and PyYAML 6.0.5. The seven warnings remain (SwigPyPacked, SwigPyObject and swigvarlink). The pins have not changed.
  Step 16 (PR #60, `pymupdf==2.3`) ends this wait; run after step 20 (PRD 00238) updates `test_confluence_portability.py`.
  Run `uv run --python 3.13 --project skills/publish-confluence-docs --with pytest pytest -ra skills/publish-confluence-docs/tests/test_confluence_portability.py` from the repo root. Require zero skips. Record which warnings remain and the converter versions.
- [x] Merge origin/master into local master and push
  Why: local `master` is 21 ahead and 23 behind `origin/master` (2026-12-30). 17 local commits are not on origin, among them 00232 and the 00237 fixes. The rest repeat origin commits.
  Do: merge `origin/master` in a worktree, not in the main checkout. Keep both sides in `CHANGELOG.md` and in this plan (the only conflicts of `git merge-tree`). Run `uv run python scripts/gate.py`, then push fast-forward. Do not use `pull --rebase`.
  Check: `git status -sb` in the main checkout shows no ahead and no behind count.
  Done 2026-12-30: merged in worktree `merge-origin-master` (`547162e7`, gate `PASS 6619 FAIL 0 SKIP 25 EXIT 0`). The user confirmed that no session works on 00237. The uncommitted 00237 move and the `purge-devtmp` edits in the main checkout are not mine and stay.
- [x] Fast-forward the main checkout to origin/master
  Why: local `master` is 30 commits behind `origin/master` (2026-12-30, after the merge `cbe9af2e`). `git merge --ff-only` stops, because uncommitted edits of `skills/purge-devtmp/` overlap with the commit `2c4c6104`. A commit on the stale `master` would diverge it again.
  Do: the owner of the `purge-devtmp` edits commits or stashes them (they date from 2026-12-30 10:26 and are not from this plan). Then run `git merge --ff-only origin/master` in the main checkout.
  Check: `git status -sb` in the main checkout shows no behind count.
  Done 2026-12-30: the `purge-devtmp` edits were committed elsewhere, and the main checkout matches `origin/master`.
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
