# Plan for branch feature/backlog-confluence

Run these PRDs in this order, one at a time, with `/autopilot:run-autopilot <prd-filename>`. 00204 through 00209, 00228 and 00233 through 00235 are in `prds/done/`. Complete step 24 before publishing this work.

Scope: fix the `publish-confluence-docs` skill, handle what its PRD reviews found, and bring the branch to `master`.

1. Finish 00204 (mermaid CLI fix never rendered). Build and review are done: review cycle 1 converged, and tail-sweep task 4 is commit `d815e48`. State is `next_phase: done`. Run `/autopilot:run-autopilot` in a fresh session to finalize. DONE 2026-12-13.
2. [x] Run the full gate (`uv run python scripts/gate.py`) after the 00204 review. Result: `PASS 5393 FAIL 0 SKIP 12` at `d815e48`. DONE 2026-12-13
3. Finish 00205 (confluence token on curl argv). Build and review are done: fast-track card committed (`c7ec3a0` tests, `ffdb8df` fix, `a20b03a` move to `wip/`); full gate `PASS 5396 FAIL 0 SKIP 12`. State is `next_phase: done`. Run `/autopilot:run-autopilot` in a fresh session to finalize. Deferred review items are in `reviews/00205-confluence-token-on-curl-argv-v1-review-1.md`. DONE 2026-12-13.
4. Amend 00205 and 00207 before 00207 starts. 00205 puts the absolute path in the `-F` value with `os.path.abspath`, which has two defects (measured by the 00205 doubt review with real curl). First, `abspath` collapses `..` as text, so a path through a symlinked directory names a different file: use `os.path.join(os.getcwd(), path)` and add a faked-subprocess test that the `-F` value keeps `link/../a.png`. Second, a cwd directory name with `,` or `;` makes a relative upload fail: 00207 must quote the value so both cases pass. Also reword the stale module docstring in `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py` ("All HTTP and renderer calls are faked"). 00205 must not reach master without 00207. DONE 2026-12-13.
5. Run 00206 (attach crashes on non-JSON). DONE 2026-12-13.
6. Run 00207 (attach misreads semicolon file names). Start only after steps 3, 4 and 5 are done. DONE 2026-12-16.
7. Run 00208 (two mermaid diagrams lose the first). DONE 2026-12-18.
   Tests `1565606` reproduced the overwrite. Fix `6ecadea` passed the full gate (`PASS 5407 FAIL 0 SKIP 12 EXIT 0`). All 38 skill tests passed with converter dependencies.
   Resume `/autopilot:run-autopilot` in a fresh session for the full fast-track review roster. Use the PRD in `wip/` and the range from `547e314`. Keep 00183 separate.
8. Run 00209 (converters traceback on help). DONE 2026-12-20.
   Direct implementation and independent reviews without Autopilot. Fix `52ba327`. See `reviews/00209-converters-traceback-on-help-v1-review-1.md`.
9. Run 00228 (embed-images crashes and unvalidated page id). DONE 2026-12-24.
   Build and review done 2026-12-22: `82396a5` tests, `5c73bc4` fix, `e8373f4` rework.
   Full gate `PASS 5418 FAIL 0 SKIP 19 EXIT 0`. State is `next_phase: done`.
   Run `/autopilot:run-autopilot` in a fresh session to finalize.
10. Decide: close the leftover autopilot batch DONE 2026-12-25.
   Why: `autopilot/state.json` from batch 202612220001 makes the PRD skills refuse to save the drafts in steps 11 to 14.
   Question: move that file to `autopilot/reports/202612220001-state-final.json`?
   Option 1 (recommended): move it, then save the drafts. One `mv` undoes it. Saving pushes to `master`, so the redirect draft is public before its fix.
   Option 2: leave it, and fix the redirect leak directly on this branch with a test and an independent review.
   Option 3: leave the drafts until the batch is closed some other way. `docs/dev/tmp/` is untracked.
   Decided 2026-12-25 by the user: fix the redirect leak first and publish its PRD with the fix. Save the other three PRDs now.
   The state file is archived in `autopilot/reports/202612220001-state-final.json` (commit `d8a41e2e`).
11. Save PRD 00232 home-path test, repo scope DONE 2026-12-25.
   PRD 00232 is on `master` (`710cf7f2`). Its scope is the repo: do not build it on this branch.
12. Fix: Confluence redirect sends the token DONE 2026-12-25.
   Why: the scripts send the bearer token to another host on a redirect (00228 review).
   Do: refuse a redirect to another origin in both scripts, test first. Requirements: `docs/dev/tmp/discovery-confluence-redirect-token.md`.
   Check: the redirect tests pass, and an independent review finds no open leak.
   Done in commit `17bc1bab`. The review found no leak; its three low points are fixed. Gate: `PASS 5908 FAIL 0 SKIP 19 EXIT 0`.
   Order: before the next push, so the fix ships with the branch.
13. Run PRD 00233 confluence-scripts-crash-or-hang-on-bad-answers DONE 2026-12-27.
   Order: after step 12, which edits the same request code.
   Started 2026-12-27: batch 202612271335, full lane. Design: `designs/00233-confluence-scripts-crash-or-hang-on-bad-answers-v1-design.md`.
   Done: 1 review cycle, no critical or high finding. Full gate at `1527e713`: 6297 passed, 0 failed, 19 skipped. Step 28 holds the merge check.
14. Run PRD 00234 importers-traceback-on-conversion-errors DONE 2026-12-27.
   PRD 00234 covers the converter tracebacks noted in step 25.
   Started 2026-12-27: batch 202612271335, full lane, one task. Design: `designs/00234-importers-traceback-on-conversion-errors-v1-design.md`.
   Done: 1 review cycle, no critical or high finding; the tail sweep fixed the one finding that all reviewers raised.
   Full gate at `14c6c9e2`: 6302 passed, 0 failed, 25 skipped. The skipped Word and PDF tests ran separately: 33 passed.
15. Write the redirect fix PRD (waiting for the branch to reach master) DONE 2026-12-25.
   Done: PRD 00235 is in `prds/done/`; the branch reached `master` at `f52f191a`.
   Why: the user's decision of 2026-12-25: publish the PRD with the fix, not before it.
   Do: run `create-prd` on `docs/dev/tmp/discovery-confluence-redirect-token.md` and file it straight into `prds/done/`. The draft is untracked: keep this worktree until then.
   Check: the PRD is in `prds/done/` on `master`.
16. Check the Windows CI jobs after the next push DONE 2026-12-25.
   Done: run 51836703922, `skill-integrations (windows-latest)` passed 66 tests with no skips.
   The full `windows` job was cancelled by a newer push. It failed before the merge (run 51782212376):
   18 tests in `skills/use-qwen/scripts/test_run_eval_vet_side_effects_project.py`. Not tracked elsewhere.
   Do: confirm the `windows-latest` jobs (`skill-integrations` and `windows`) pass.
   Check: they do not skip `test_real_curl_reads_authorization_from_stdin` (`gh run view <run-id> --repo buvis/agent-skills --log`, look at the `-rs` skip summary).
17. Check that the attach upload hides the token (waiting for the user) DONE 2026-12-29.
   Wait check: ask: Run "confluence_attach.py <test page id> <large file>" with CONFLUENCE_TOKEN set. During the upload, run "pgrep -fl curl" in a second terminal. The curl line must show "-H @-" and no token.
   Why: operator check for 00205. It needs credentials and a test page. The agent sandbox denies `ps`.
   Do: run `confluence_attach.py <test page id> <large file>` with `CONFLUENCE_TOKEN` set, and run `pgrep -fl curl` during the upload.
   Check: the curl line shows `-H @-` and no token.
18. Check embed images on an SSO Confluence (waiting for the user) DONE 2026-12-29.
   Wait check: ask: Run "confluence_embed_images.py <test page id> <attached image>" with a valid token: the page must change. Then run it with an expired token: it must print one "ERROR:" line and no traceback.
   Why: the 00228 fix ran against fakes only (00228 review, Eve).
   Do: run `confluence_embed_images.py <test page id> <attached image>` once with a valid token, then once with an expired one.
   Check: the first run updates the page. The second prints one `ERROR:` line and no traceback.
   Order: after the redirect fix, so the expired-token run cannot send a token to the login host.
19. Check the `mermaid` CI job after the branch reaches master DONE 2026-12-25.
   Done: the `mermaid` job passed in run 51836703922.
   Do: `gh run list --repo buvis/agent-skills --workflow ci.yml --branch master --limit 1`.
   If the render failed because Chromium's sandbox did not start, report it (do not add a no-sandbox flag).
   If mermaid-cli rejected `--size` or `--width` did not bound the PNG, file the product fix as its own PRD. 00204 names this check in its Success Criteria.
20. PRD for the 00206 review deferrals (obsolete) DONE 2026-12-24.
   Why: from `reviews/00206-attach-crashes-on-non-json-v1-review-1.md`: test the OSError listing message and a `{"results": null}` body; stop the listing ValueError clause from calling pre-response errors (schemeless base URL, CR in token, which echoes the token) "not Confluence JSON"; nested shapes and `IncompleteRead` still give a traceback.
   Obsolete 2026-12-24: the 00228 leftovers share these causes; all are in one draft, step 13.
21. Verify 00208 with Chromium where its sandbox can start DONE 2026-12-29.
   Do: render two Mermaid blocks under one Flow heading and check `Flow.png` and `Flow_2.png`.
   Locally both `.mmd` files had the right sources, but the browser closed before creating PNGs.
   Result: [Mermaid CI run 52508513502](https://github.com/buvis/agent-skills/actions/runs/52508513502/job/162448031013) passed at `737186bb` with Chromium's sandbox enabled.
   Both sources matched in order. The PNGs differed: `Flow.png` (A to B, 45,550 bytes) and `Flow_2.png` (C to D, 44,122 bytes). Both measured 3200 by 2782 pixels.
22. Move the converter tests from `fitz` to `pymupdf` DONE 2026-12-29.
   Why: the Python 3.13 run warned that `fitz` will be removed. `pdf_to_md.py` already uses `pymupdf`.
   Commit `415908db` switched the dependency check and PDF fixture in `test_confluence_portability.py` to `pymupdf`.
   Result 2026-12-29: test file on Python 3.13: 33 passed, 0 skipped. Full gate: 6405 passed, 25 skipped, 0 failed.
>>> 23. Save PRD draft: autocodex relative metrics path (waiting for home PRD 00193)
   Wait check: `test ! -e ~/.claude/docs/dev/project-management/autopilot/state.json`
   At 13:22 CET on 2026-12-29, home PRD 00193 was in review. The create-prd skill stops the save while that state file exists.
   Home master matched the remote at `6acebb9d` on 2026-12-29. The old fetch receipt was unavailable.
   Tested `~/.claude/docs/dev/tmp/autocodex-relative-metrics.patch` on a copy. Four pause cases failed before the fix. All seven metrics cases passed after it.
   Full autocodex suite: 188 passed, two stall tests failed because the sandbox denied `ps`. Both also failed on unchanged code.
   Draft: `~/.claude/docs/dev/tmp/autocodex-relative-metrics-prd.md`.
   Resume from `~/.claude/docs/dev/tmp/autocodex-relative-metrics-discovery.md`. Use the home repo's legacy discovery directory. Refresh master through warrant before numbering the discovery and PRD. Update the source link to the saved discovery. File the PRD with repo scope.
   The 00208 review found an absolute home path in autocodex-metrics.jsonl. Change CodexLoop._append_metrics in ~/.config/autocodex/adapter.py and verify that the raw path resolves from the project root in test_adapter.py.
24. Prepare clean Confluence history before publishing. DONE 2026-12-20.
   Commit `348fd75` combines the branch changes on `133ca99`. It preserves both dispatch logs and the changelog.
   The earlier commits in steps 1 to 8 remain under `refs/private/backlog-confluence/02e2099`. Keep that ref private.
25. Fix help and missing inputs in the three Markdown importers. DONE 2026-12-20.
   Commit `159194d` covers Confluence, Word and PDF. It preserves stdin and title handling. Use `--title=-x` for a leading dash.
   Claude Code reviewed the patch with `claude-sonnet-5-5` at high effort. The help examples now keep line breaks.
   The Python 3.12 and 3.13 skill runs each passed 51 tests with no skips. Step 22 tracks the six warnings.
   Separate assessment for the 00209 review found that unreadable input and missing output directories still cause tracebacks.
   Input failed with PermissionError, PackageNotFoundError and FileDataError respectively. Output failed with FileNotFoundError.
   Handle conversion errors separately from argument errors. Preserve exit 1 for failed conversions.
26. Keep the PRD Solution text in fast-track cards (waiting for an agent-plugins session)
   Wait check: `grep -Eiq '00228|exactly as in Solution' ~/git/src/github.com/*/agent-plugins/docs/dev/project-management/intake/*/00106-*/idea.md`
   Why: on 00228 the card goal held the Problem and the tasks only. The tasks say "exactly as in Solution", so the exact error message was missing until added by hand.
   Evidence: autopilot 0.10.0 builds the goal from `plan.goal_lines` (`skills/fast-track/scripts/cards_from_prd.py`); intake 00106 there covers fenced blocks only.
   Do: in `buvis/agent-plugins`, add this case to intake 00106: a card must carry, or point to, the PRD text that its tasks cite.
   Its checkout was on another session's branch, so nothing was written there.
27. Add the done-gate case to agent-plugins intake 00122 (waiting for an agent-plugins session)
   Wait check: `grep -Eiq '00228|done.gate|pending finalize' ~/git/src/github.com/*/agent-plugins/docs/dev/project-management/intake/*/00122-*/idea.md`
   Why: on 2026-12-24 a bare `autopilot enter` over state at the done gate of 00228 selected 00183 and reset four fields (autopilot 0.10.0). The fields were restored by hand with `statectl`.
   Do: in `buvis/agent-plugins`, add to `intake/new/00122-enter-prd-skips-per-prd-reset/idea.md`: while `phase` is `done` and the PRD is still in `wip/`, `enter` must not select or reset anything. The proposed per-PRD reset would drop the pending finalize.
   Check: the intake names this case.
28. Merge this branch to master and check the 00233 changelog line DONE 2026-12-27.
   Why: master cuts release 0.3.0 (PRD 00203) while this branch is open.
   Order: after step 14. The steps that wait do not block it.
   Check: after the merge, the 00233 and 00234 changelog lines are under `[Unreleased]`, not `[0.3.0]`.
   Result: merge `f284b53f`. The five changelog lines are under `[Unreleased]`, and `[0.3.0]` is the same as on `master`.
   Gate on the merge: 6405 passed, 0 failed, 25 skipped. The Confluence tests with the converter packages: 102 passed, 0 skipped.
29. Recheck the seven SWIG warnings on Python 3.13 (waiting for a converter dependency update)
    Wait check: `git diff 415908db -- skills/publish-confluence-docs/pyproject.toml | grep -Eq '^[-+].*(python-docx|pymupdf|pyyaml)=='`
    Rerun `skills/publish-confluence-docs/tests/test_confluence_portability.py` with the updated converter packages and no skips.
    Compare the upstream SWIG warnings with step 22 (PyMuPDF 2.2, seven warnings). Record which remain.
