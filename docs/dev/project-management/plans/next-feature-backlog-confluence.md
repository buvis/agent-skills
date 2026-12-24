# Plan for branch feature/backlog-confluence

Run these PRDs in this order, one at a time, with `/autopilot:run-autopilot <prd-filename>`. 00204 through 00209 are in `prds/done/`. 00183 stays in `prds/wip/` for a different batch. 00228 is in `prds/backlog/`. Complete step 18 before publishing this work.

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
>>> 10. Create a PRD for `scripts/test_public_doc_paths.py`: it raises `FileNotFoundError` on a tracked file missing from the tree, so a gate run between a PRD move and its commit is red and checks nothing. The defect predates 00205 and sits outside its files.
11a. Create a PRD for the 00228 review deferrals (redirect sends the Confluence token)
   Items are in `reviews/00228-embed-images-crashes-and-unvalidated-page-id-v1-review-1.md`.
   Redirect to another host gets the bearer token (embed and attach). Token with CR/LF is printed.
   `IncompleteRead` traceback, no timeout, title error message, no binary-body test.
11. After the next push, confirm the `windows-latest` CI jobs (`skill-integrations` and `windows`) pass and do not skip `test_real_curl_reads_authorization_from_stdin` (`gh run view <run-id> --repo buvis/agent-skills --log`, look at the `-rs` skip summary).
12. Operator check for 00205 (needs credentials and a test page, so the user runs it): run `confluence_attach.py <test page id> <large file>` with `CONFLUENCE_TOKEN` set, and run `pgrep -fl curl` during the upload. Expect `-H @-` and no token on the line. The agent sandbox denies `ps`.
13. After the branch reaches master, check that the `mermaid` job of the latest CI run succeeded (`gh run list --repo buvis/agent-skills --workflow ci.yml --branch master --limit 1`). If the render failed because Chromium's sandbox did not start, report it (do not add a no-sandbox flag). If mermaid-cli rejected `--size` or `--width` did not bound the PNG, file the product fix as its own PRD. 00204 names this check in its Success Criteria.
14. Create a PRD for the 00206 review deferrals in reviews/00206-attach-crashes-on-non-json-v1-review-1.md: test the OSError listing message and a {"results": null} body; stop the listing ValueError clause from calling pre-response errors (schemeless base URL, CR in token, which echoes the token) 'not Confluence JSON'; nested shapes and IncompleteRead still give a traceback. Start after 00207, which edits the same main().
15. Verify 00208 with Chromium where its sandbox can start. Render two Mermaid blocks under one Flow heading and check Flow.png and Flow_2.png. Locally both .mmd files had the right sources, but the browser closed before creating PNGs.
16. Update the optional converter tests in skills/publish-confluence-docs/tests/test_confluence_portability.py to use pymupdf, as pdf_to_md.py already does. The Python 3.13 run warned that fitz will be removed. Recheck the upstream SWIG warnings on the next dependency update.
17. Save PRD draft ~/.claude/docs/dev/tmp/autocodex-relative-metrics-prd.md (waiting for the user to approve the home repo fetch through warrant).
   Resume from ~/.claude/docs/dev/tmp/autocodex-relative-metrics-discovery.md. Use the home repo's legacy discovery directory. Refresh master before numbering the discovery and PRD. Update the source link to the saved discovery. File the PRD with repo scope.
   The 00208 review found an absolute home path in autocodex-metrics.jsonl. Change CodexLoop._append_metrics in ~/.config/autocodex/adapter.py and verify that the raw path resolves from the project root in test_adapter.py.
18. Prepare clean Confluence history before publishing. DONE 2026-12-20.
   Commit `348fd75` combines the branch changes on `133ca99`. It preserves both dispatch logs and the changelog.
   The earlier commits in steps 1 to 8 remain under `refs/private/backlog-confluence/02e2099`. Keep that ref private.
19. Fix help and missing inputs in the three Markdown importers. DONE 2026-12-20.
   Commit `159194d` covers Confluence, Word and PDF. It preserves stdin and title handling. Use `--title=-x` for a leading dash.
   Claude Code reviewed the patch with `claude-sonnet-5-5` at high effort. The help examples now keep line breaks.
   The Python 3.12 and 3.13 skill runs each passed 51 tests with no skips. Step 16 tracks the six warnings.
   Separate assessment for the 00209 review found that unreadable input and missing output directories still cause tracebacks.
   Input failed with PermissionError, PackageNotFoundError and FileDataError respectively. Output failed with FileNotFoundError.
   Handle conversion errors separately from argument errors. Preserve exit 1 for failed conversions.
