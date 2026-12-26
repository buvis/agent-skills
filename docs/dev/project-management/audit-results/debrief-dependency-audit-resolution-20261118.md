# Debrief dependency advisory resolution

Executed November 23, 2026, from the November 18 handoff. The filename retains
the handoff date. Scope: GHSA-fc5q-39xc-vjpf and the existing meeting template.

## Finding and decision

The reported advisory is withdrawn. On November 23, the unchanged handoff
baseline's `npm audit --json` returned exit 0 with zero vulnerabilities in
every severity category, both before and after a clean install. This closes
the dependency follow-up through current evidence, not through a package fix.
It does not establish that picomatch accepts arbitrary untrusted globs safely.

Primary evidence:

- [GitHub advisory](https://github.com/advisories/GHSA-fc5q-39xc-vjpf): withdrawn
  because it is not a security issue; originally listed picomatch <=4.0.7,
  with no patched version.
- `gh api /advisories/GHSA-fc5q-39xc-vjpf` returned
  `withdrawn_at: 2026-11-18T15:38:56Z` and
  `updated_at: 2026-11-19T16:07:41Z`.
- `npm view picomatch@4.0.7 version engines dist.integrity --json` confirmed
  version 4.0.7, Node >=12, and integrity matching the lockfile.

Options considered before edits:

1. **Recommended: record withdrawal and verify the locked build.** This follows
   the current advisory evidence and preserves the tested dependency graph.
   It supplies no package hardening beyond that graph. Its lasting cost is
   that later advisories still require a new audit.
2. Refresh compatible dependency versions. This can incorporate unrelated
   upstream fixes. It changes the graph without a fix target for this withdrawn
   advisory. Its cost is extra regression review and overlap with later master
   lockfile maintenance.
3. Override or replace the glob dependency. This could constrain a confirmed
   dependency defect. No current advisory evidence supports that intervention.
   Its cost is maintaining an exception to upstream dependency ranges.

Selected option 1. Plan: inspect current advisory and registry evidence; run
the locked install, audit, build, template comparison, app tests and repository
checks; review the evidence independently; commit records and stop before
integration. No unresolved implementation questions remain.

## Ownership and tested input

At 2026-11-23T22:27:45Z, the isolated branch was
`bugfix/debrief-dependency-audit` at
`261c8fbd8f39449dabe851275b6e1f2f1638ec50`, with a clean tracked tree.
The worktree is `~/git/src/worktrees/agent-skills/debrief-dependency-audit`.
The shared checkout was clean at `60f740c`; `feature/retire-braid` remained at
`92ee7f9`, and no stashes were listed. These are timed observations, not claims
about later live state.

All installs and tests ran in the isolated worktree. No closeout record,
capsule, custody branch, integration branch, or automation state was changed.
Later master has lockfile maintenance; this report does not verify that graph
or the combined published tip. Corrective owns integration and final checks.

Tested runtime: Node 26.13.1, npm 11.20.0. Direct dependencies remain
@sveltejs/vite-plugin-svelte 7.3.1, jsdom 31.0.1, svelte 5.57.3, vite 8.3.8,
and vite-plugin-singlefile 2.3.4. `npm ls` confirms picomatch 4.0.7,
tinyglobby 0.2.17, and fdir 6.5.0, without invalid dependency reports.

## Verification

| Check | Observed result |
|---|---|
| `npm --prefix skills/debrief-meeting/app ci` | Exit 0; 69 packages installed, 70 audited, zero vulnerabilities |
| `npm --prefix skills/debrief-meeting/app audit --json`, before and after install | Exit 0; total 0; metadata lists 100 dependencies including 34 optional |
| `npm --prefix skills/debrief-meeting/app run build` | Exit 0; 126 modules transformed; 82.82 kB single HTML file |
| `cmp skills/debrief-meeting/app/dist/index.html skills/debrief-meeting/assets/template.html` | Exit 0; byte-identical |
| `npm --prefix skills/debrief-meeting/app test` | 62 passed, 0 failed, 0 skipped, 0 cancelled |
| Debrief skill validator | Exit 0; skill valid |
| `~/.agents/bin/braid --check` | 161 current, 20 ignored, 0 drift; all mutation counters zero |
| `uv run ruff check`; `uv run ruff format --check` | Exit 0; 19 files already formatted |
| `uv run pytest -ra`, Python 3.15.2 / pytest 9.1.1 / uv 0.13.8 | Exit 0; 4,939 passed, 0 failed, 12 skipped; 426.48 seconds |
| `uv run pytest scripts/test_public_doc_paths.py -q` | Exit 0; 20 passed, 0 skipped |
| `git diff --check` | Exit 0 |

The 12 skips are one optional MCP module, two optional document-conversion
cases, eight optional tree-sitter cases, and one Windows-only job-object
case. No xfails were reported. This run used the local default Python 3.15.2,
which satisfies the project's >=3.10 requirement; it is not a rerun of the
hosted Python 3.10/3.13 matrix.

Built and tracked template SHA-256:
`db0e4b2a71cdc151ad7ed548aa92fe4360f7be79ad69405d4cdba56a814f5960`.
No template copy is needed because the bytes match. Package manifests,
lockfile, sources, template, runtime selection, and script policy stay unchanged.
There is no new behavior or bug fix requiring a new regression test; existing
derive and rendered-template smoke tests cover the unchanged meeting behavior.

## Warning dispositions

- **fsevents:** clean install still warns that fsevents 2.3.3 has an install
  script not covered by allowScripts. Vite declares it optional. The installed
  package manifest has no install lifecycle entry, and `npm install-scripts ls`
  in the app reports no unreviewed scripts. This discrepancy does not prove
  script approval or justify it. No approval or configuration change was made;
  the one-shot build and tests pass under the existing policy. Watch mode was
  not tested because this skill distributes a prebuilt HTML template.
- **Svelte config:** Vite reports default configuration because no Svelte
  config exists. `vite.config.js` explicitly loads Svelte and the single-file
  plugin; build and byte comparison pass. No extra config is needed for this
  advisory disposition.
- **SWIG/fitz:** the earlier warning evidence belongs to optional Python
  document-conversion integration, outside this dependency graph. The PDF
  converter already imports `pymupdf`; its portability test still imports
  `fitz`. Those optional integrations were not rerun here. Keep this item with
  the document-conversion owner for a separate warning reproduction and fix;
  do not suppress it or change Python dependencies in this follow-up.

## Review and coordinator handoff

Corrective alone integrates reviewed commits and schedules final combined-tip
verification. Preserve this worktree until integration is confirmed.

Independent reviewer: native Claude CLI, model `claude-sonnet-4-6`, high
effort, fresh session `d411d216-7469-4fba-b9f3-b26c836871aa`, tools disabled,
normal permissions. The model was confirmed in the session transcript.
The reviewer received the proposed report, changelog diff, task constraints,
and observed command summaries. This is independent reasoning over supplied
evidence, not independent execution of the checks. Prompt and raw response
remain in this worktree's ignored `docs/dev/tmp/debrief-review-{prompt,output}.txt`.

Verdict: conditional PASS; both conditions are now satisfied by the full-suite
result above and replacement of the pending-results text. The reviewer
accepted the advisory reasoning, options, script policy,
ownership, changelog, and template checks. Findings and dispositions:

- **HIGH, closed:** add the full pytest result. This was already running when
  review began; the completed result is now in the verification table, with
  all 12 skips stated separately.
- **LOW, fixed:** replace pending review-results text with actual findings.
- **Rejected incidental claim:** the reviewer called the npm tests Vitest;
  `package.json` runs Node's built-in `node --test`, not Vitest. No product
  or test change follows from that reviewer error.

### Skeptical self-review

Six doubts checked, zero repairs, four dismissed, two retained limitations:

1. **VERIFY, dismissed:** could zero findings reflect a package edit or wrong
   registry? The app and CI diff against `261c8fb` is empty; npm uses
   `https://registry.npmjs.org/`; both audits returned zero and the independent
   GitHub advisory record confirms withdrawal.
2. **VERIFY, dismissed:** could leaving the template unchanged miss a build
   change? Clean install, fresh build, byte comparison, matching hashes, and
   62 app tests pass. No content needs copying.
3. **VERIFY, dismissed:** could installation alter policy? No approval command
   ran and no tracked app file changed. The warning remains explicit; the
   conflicting script-list output is not treated as approval evidence.
4. **KNOWN:** does this prove current master or final closeout? No. The later
   lockfile differs; only corrective may integrate and schedule combined-tip
   verification. This is the required boundary, not omitted repair work.
5. **VERIFY, dismissed:** would upgrading be better? No current advisory names
   a patched release, while the unchanged graph passes the relevant checks.
   This review did not find another tracked npm lockfile containing picomatch.
6. **KNOWN:** are all environments covered? No. Local app checks use Node 26;
   hosted Windows/Linux, optional Python integrations, external-host wrapper
   checks, and watch mode are not part of this isolated documentation result.
   Their prior evidence is not relabelled as a new pass.

R1-R5 slop checks: two candidates were examined: the decision-options prose
and the repeated command/result evidence. Both remain because the handoff
requires an independently reviewable decision and an exact coordinator ledger.
The change adds no runtime guard, abstraction, code comment, or framework test.
No fixes were needed, so no second self-review pass was triggered.
