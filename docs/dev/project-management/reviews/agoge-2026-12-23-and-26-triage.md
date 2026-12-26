# Triage of the agoge reports of 2026-12-23 and 2026-12-26

Decided 2026-12-26 on branch `feature/backlog-small`, step 13 of the lane plan.

Sources:

- `docs/dev/project-management/audit-results/agoge-2026-12-23.md`: 26 findings, named A1 to A26 here.
- `docs/dev/project-management/audit-results/agoge-2026-12-26.md`: 29 findings, named B1 to B29 here.
- `docs/dev/project-management/autopilot/deferred/202612261007-deferred.json`: one item, named D1 here.

Rule: an item gets work only when it is real (it happened, or it is on a path in use today), its harm is larger than its work, and nothing covers it. No finding needed a decision of the user. No finding was large enough for a PRD.

"Checked" says how the claim was tested in this triage. "Test" means that a new regression test failed on the old code and passes on the new code. "Read" means that the code was read and agrees with the claim. "Report" means that the evidence of the report was accepted and not run again.

## Merged

- A14 and B20: the same duplicate changelog bullet.
- A11 and the correction in B: `vet` and `run` tracebacks on a bad task file.
- A21 and B27: writes that the side-effect check cannot see.
- A26 and the slow-test note in B: the use-qwen suite time.
- A6 and A22: what the triage error of distil-memory holds. Fixed together, so that the fallback adds no leak.

## Fixed

| Finding | Fix | Checked |
|---|---|---|
| A1 | `backup` writes the list with the unreadable project as `no: the project cannot be read`, then exits 2 | Test |
| A2 | Inline code no longer makes a Markdown text count as HTML | Test |
| A3 | The Jira linker leaves the inside of every tag alone | Test |
| A4 | `compare` prints that shapes are not compared; the skill no longer says that a pass means the project is the file | Test for the output |
| A5 | A distil stage whose every call failed is a stage error, exit 1. A partial failure stays a named discard | Test |
| A6 | A silent failure of the CLI is reported with its exit code, never with stdout | Test |
| A8 | Link and image addresses may hold one level of balanced parentheses | Test |
| A9 | Only a header line above a separator opens a table. A pipe elsewhere is text | Test |
| A10 | Every run without a result exits 2; a zero width is refused | Test |
| A14, B20 | The older of the two bullets is removed; the merge step of the plan says which form to keep | Read |
| A16 | The list names each hidden layer | Test |
| A17 | `Changed` shows date and time (UTC) | Test |
| B2 | The skill names `autopilot stall` for a PRD that the user gives up at the cap. The real command accepts the state, and the next PRD starts | Test with the installed runtime 0.10. It passed at once: the command existed, only the skill text was missing |
| B3 | The harness commits without commit signing, and a failed seal shows git's error text | Test |
| B4 | The tests name the fake `uv` with forward slashes. The fake starts through a shell wrapper and waits for its child, because `exec` on Windows ends the process early | Cause read in the log of CI run 51931764210. The fix passes on macOS. **Not proved on Windows**: that needs the CI run after the push of step 14 |
| B9 | The changelog line says what is refused, and no longer claims more | Read |
| B21 | The changelog entry names no tool versions | Read |
| D1 | `load_ledgers` catches `OSError` from `resolve()`, so the Windows error can no longer become a traceback | Test with a simulated error |

## Covered elsewhere

| Finding | Where |
|---|---|
| B6 | `master` commit 90fb20c5: the skill writes each wait with `wait N ... --check` |
| B24 | The changelog of `master` has entries for `handoff-session` and `sync-plan-issue` |
| A26 | PRD 00227 (slow use-qwen tests) |

## Dropped

| Finding | Reason | Checked |
|---|---|---|
| A7 | One person writes eval tasks, and sealed tasks exist to copy | Read |
| A11 | The run stops and the traceback names the cause. Only the form is poor | Report |
| A12 | The detail is in `vetting.json`, and the message says so | Report |
| A13 | Needs a retyped report name in another case | Report |
| A15, B22 | Release notes for tools that no release contained. Fold them at release time | Read |
| A18 | Needs a link planted in the data folder of the app | Read |
| A19 | Needs a newline in a project name. No false `yes` results | Read |
| A20 | The field shapes are invented. No real project showed them | Report |
| A21, B27 | The operator writes the command. The check is not a sandbox | Read |
| A22 | No CLI output with a secret was seen. The home path is already redacted | Read |
| A23, A24, A25 | Not noticeable at real sizes. The reports also recommend to accept them | Report |
| B1 | Nobody saw such a pause. The refusal names the cause | Read |
| B5, B18, B19 | No real model server behaves this way | Report |
| B7, B25 | The server address is local and holds no secret | Report |
| B8 | Only the reason text is wrong. The refusal is right, and the runbook names the rule | Read |
| B10 | The report already blocks the qualification. No wasted round was seen | Report |
| B11, B12, B13, B15 | Rare states with a message that stops the user. No wrong result was seen | Read |
| B14 | The skill states Python 3.11 or newer | Read |
| B16 | The suite runs these tests on this machine before each push, and the helper refuses an untested release line | Read |
| B17 | The message is unclear, but the user made the extra folder and can remove it | Report |
| B23 | One changelog line under a heading that does not fit. No harm | Read |
| B26 | Needs a planted file or a wrong own setting | Read |
| B28 | Needs a relative path in a variable that only the user sets | Read |
| B29 | Nobody saw it, and the usual protection changes correct cells | Report |

## Notes of the reports

- The merge of `master` 1e4fa1f that lost PRD 00230 was repaired (`f52f191a`, and the "Shared checkout" rules in `AGENTS.md`).
- `master` CI has a second red job, `test (3.10)`: two Confluence redirect tests expect the text `redirect to ... refused` for status 308 and get `HTTP Error 308: Permanent Redirect`. The code is on `master` only, so it cannot be fixed on this branch before the rebase. Step 14 of the plan holds it.
- The browser lane (judy) did not run in either report. That is a gap in coverage, not a finding.
