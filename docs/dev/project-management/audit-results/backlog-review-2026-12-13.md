# Backlog review of PRD 00207

**Verdict for 00207: READY.** No open blocking findings. The review covers the amended PRD and its dependencies in the Confluence batch.

## Map

| PRD | Template | Subsystem | Depends on | Verdict |
|---|---|---|---|---|
| 00207 | Standard | Confluence attachment command, tests, and release note | 00205 done, 00206 queued ahead | READY |

## Findings

| Lens | Result |
|---|---|
| A. Compliance | The standard headings are in order. The three features have distinct names. All six tasks have dependencies and an Acceptance clause. The `00207` prefix is unique in the current inventory with the original filename retained. |
| B. Executability | The new tests use fakes or curl against the existing loopback recorder. The docstring check has an explicit premise and command. The real filename case containing a quote and a backslash runs on POSIX. Both working-directory cases run on both platforms. |
| C. Coherence | The path, page ID, and docstring contracts each map to tasks. All three files are in the tree and module locations. Phase 0 proves failures, Phase 1 fixes them, and Phase 2 verifies the documentation and full gate. |
| D. Grounding | The branch still has `os.path.abspath` in `upload`, the stale docstring, the existing curl recorder, and the dash-path regression. Grounding and link checks found zero issues for 00207. |
| E. Collisions | 00206 edits the listing error handler before 00207 adds input validation and fixes the form argument. 00208 and 00228 add tests in separate classes. The plan requires 00205 and 00207 to reach master together. |
| F. Sizing | 170 lines, one subsystem, three phases, and six tasks. Using the installed planner's formula with the entire PRD and all three touched files gives an estimated peak under 110K tokens, including a 3 KB task body and 20K headroom. The planning limit is 150K. |
| G. Gaps | The argv test covers loss of `..`. The two cwd subtests cover commas and semicolons even when the file has an ordinary basename. The existing dash-path test needs to compare the quoted argument because raw Windows separators are escaped. |
| H. Goal alignment | The amendment preserves the token-on-stdin behavior from 00205. When both PRDs are in master, curl gets the intended attachment path and the command validates the page ID before requests. |

## Evidence and limits

- A local curl 8.7.1 probe gave exit 26 for each unquoted cwd case and exit 0 with the correct filename and bytes for both quoted cases. A second probe uploaded the decoy file after lexical normalization and the target file with `link/../a.png` preserved. This exercised curl's form parser on macOS. The new project regression tests and their Windows cases run during 00207.
- The mechanical citation scan returned seven findings outside 00207, in 00183, 00203, and 00223. Resolve the citations when those PRDs are reviewed. Grounding returned zero blocking or unverified rows across backlog and WIP. The verdict applies to 00207 only.

## Decisions applied

- Keep the three follow-ups in 00207 so the path construction and quoting change can pass review together. Keep 00207 in backlog until 00206 is done.
- Update the dash-path assertion and retain quote and backslash coverage in the fake on Windows. The POSIX curl test checks file bytes without pinning curl's version-specific multipart encoding.
- Keep `design: skip` and the `opus` task floor. The form change has to preserve the existing upload and stdin header behavior.
