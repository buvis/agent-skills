# Project Capsule: agent-skills

Generated: 2026-12-28 (catchup on `master` for 00232; Key Invariants and Architecture unchanged)

## Key Invariants

- `skills/` is the only directory `braid` scans and projects to other hosts
  (`~/.agents/skills`, `~/.claude/skills`). A `SKILL.md` placed there is
  advertised as runnable on Claude Code, Codex, and Copilot alike — a
  half-implemented skill (prose without the code it describes) must live
  under `docs/plugin-skills/<name>/` instead, or it gets routed to and fails
  on hosts without the backing plugin.
- Every path inside a `SKILL.md` must resolve on all hosts: same-skill files
  use `~/.agents/skills/<name>/...`, never `${CLAUDE_SKILL_DIR}` (Claude-only)
  and never a bare `/Users/<name>/...` (single-machine). `${CLAUDE_SKILL_DIR}`
  is expanded by Claude Code before the model even reads the file, so a
  session that writes rendered text back to disk destroys the placeholder and
  bakes in an absolute path — this already happened to `create-skill`
  (fixed 2026-08-26).
- This repo is public: no personal paths, usernames, hostnames, employer
  names, or private project names, including in examples.
- Working documents moved from `dev/local/` to `docs/dev/project-management/`
  (temporary assets to `docs/dev/tmp/`) in cdcb888; any `dev/local/` path in
  older notes is pre-move. `docs/dev/project-management/meta/` is the only
  home for the capsule/decisions/keeper files
  (root went directories-only 2026-08-27 per `~/.claude` PRD 00139); an
  unmigrated store may still carry a root copy, so code that reads keepers
  checks `meta/` first and falls back to root.

## Architecture Decisions

- Skills are portable-first: the repo is the canonical source, `~/.agents/skills`
  is a generated symlink farm (`braid`), and Claude gets a second-hop link via
  `~/.claude/skills`. Compatibility classes (`compatibility:` frontmatter) say
  whether a skill runs everywhere, is a compat copy of a Claude plugin skill
  (skipped by `braid` on the way to Claude), or is a documentation-only copy.
- `docs/plugin-skills/` is deliberately outside `skills/` so no host discovers
  it — that's the only way to keep a "spec, not runnable procedure" from being
  routed to and failing on Codex/Copilot.

## Component Boundaries

- `src/agent_skills_braid/cli.py` owns source composition and managed host links.
  `bin/braid.py` and the installed entry point reach that implementation.
- Each skill owns its scripts and tests. Pytest collects `tests/`, `skills/`,
  and `scripts/`; the shell CI job additionally runs the Bash suites.
- Ruff excludes the skill and documentation trees intentionally. Validate
  changed skills with `skills/create-skill/scripts/validate_skill.py`.
- The memory funnel's judge is the model invocation boundary. PRD 00133
  (restrict its tools and inherited MCP config) is done.
- Qwen evaluation templates are extracted from Git archives
  (`use-qwen/scripts/eval_harness/trees.py`). PRDs 00156/00158 on its
  containment risk are no longer in the store; status unverified this pass.
  Two seams guard it: archive vetting (`_refuse_duplicate_or_crossing_members`)
  and the write point (`_place`, behind `contained`, `hash_paths` and
  `overlay_oracle`). Both walk links with `_land`, raw and folded, because a
  tree vetted on one host can be opened on a host that merges names.

## Active Work

### Batch 202612271335 (worktree `backlog-confluence`)
- [x] 00233-confluence-scripts-crash-or-hang-on-bad-answers-v1 (1 cycle, full
  lane)
- [x] 00234-importers-traceback-on-conversion-errors-v1 (1 cycle, full lane).
  The importers have no code consumers: `write-abap-specs` names two of them in
  prose, and only their own tests import them

Observations: the fail-first replay counts a test whose `subTest` failed as
passed. Compare its numbers with a `unittest` run on the old scripts. The full
gate skips the Word and PDF tests: run them with the skill dependencies.

### Batch 202612102227 (main checkout, `master`)
- [x] 00183-qwen-ivan-capability-eval-v2 (3 cycles, full lane). Closed
  inconclusive 2026-12-27: the rerun accepted Qwen4 on 7 of 12 tasks and Sonnet
  on 5 of 12 (p = 0.625). The user waived the coverage metric. It qualifies no
  model, and the default model does not change. Verdict:
  `audit-results/qwen-ivan-ivan-00183-rerun/runs/ivan-00183/comparison.md`.
- [x] 00201-upgrading-020-leaves-braid-broken-v1 (1 cycle, solo lane). The
  review found a defect in the text that the PRD prescribed: a plain `sources:`
  in the machine-only braid file replaces the shared list. The note and the PRD
  text now name `sources+:` and `policies+:`.
- [x] 00202-fixes-lack-changelog-entries-v1 (1 cycle, solo lane). Added 17
  missing changelog bullets. The review corrected two of them (glean, brush),
  and `b4c0c442` restored nine more lines outside the PRD.
- [x] 00203-breaking-change-unreleased-under-020-v1 (1 cycle, solo lane).
  Released 0.3.0 on 2026-12-27: tag `v0.3.0` at `83615d2e`, GitHub release
  marked Latest. The review recorded four LOW text defects in the notes.

- [x] 00221-template-git-symlink-plants-hook-v1 (3 cycles, full lane, design
  skipped by frontmatter). Closed 2026-12-28. Template extraction and
  `contained()` now refuse a path that lands in `.git`.
- [x] 00222-template-build-grows-with-symlinks-v1 (1 cycle, full lane). The
  template build now walks a link index, so its work no longer grows with the
  number of symlinks.
- [x] 00227-use-qwen-tests-dominate-suite-v1 (1 cycle, full lane, design
  skipped by frontmatter). Closed 2026-12-28. The real-clock hang and timeout
  cases are marked `slow`; CI passes `--run-slow`.
- [x] 00232-path-test-crashes-on-missing-file-v1 (1 cycle, full lane). The
  home-path test checks the documents present in the working tree.
- [x] 00237-confluence-import-loses-content-v1 (1 cycle, fast-track lane).
  The importer keeps code, link text and text after panels. Panels become
  quotes and images become placeholders. All 17 regression tests failed on
  the old importer and passed on Python 3.12 through 3.15.

Open PRDs on 2027-01-01
- [ ] 00238-word-and-markdown-converters-lose-content-v1
- [ ] 00239-embed-images-path-and-repeat-v1
- [ ] 00240-brush-fsck-reads-stale-commit-graph-v1
- [ ] 00241-brush-trashes-key-backups-v1
- [ ] 00242-purge-devtmp-hides-failures-v1

On 2027-01-01 the full converter tests ran on Python 3.12 through 3.14.
Python 3.15 lacked an `onnxruntime` wheel for PyMuPDF 2.2.
`autopilot select` takes the lowest number and does not see lane
ownership. Start each run on `master` with an explicit PRD file name.

### Batch 202612271040 (branch bugfix/debrief-backlog)
- [x] 00218-debrief-docx-member-size-uncapped-v1 (1 cycle, fast-track lane)
- [x] 00219-debrief-full-name-shown-initial-v1 (1 cycle, fast-track lane)
- [x] 00220-debrief-build-unchecked-turn-shapes-v1 (1 cycle, fast-track lane)

Observations: known limit in 00218 - an understated bzip2 or LZMA member still
inflates in full on a Python whose `zipfile` does not bound those methods.
The two deferred items (00220-c1-1, 00219-c1-1) and the debrief findings of the
agoge report of 2026-12-27 are fixed on the same branch. Dispositions:
`docs/dev/project-management/reviews/agoge-2026-12-27-triage.md`.

### Batch 202612222100 (branch feature/backlog-brush)
- [x] 00231-devtmp-store-containment-v1 (1 cycle, fast-track lane)

Observations: review residuals are in
`intake/devtmp-containment-review-residuals.md` (plan step 22e).

### Batch 202612132010 (branch feature/backlog-brush)
- [x] 00225-outward-devtmp-link-leaves-repo-v1 (1 cycle, fast-track lane)
- [x] 00226-trash-manifest-mixes-path-bases-v1 (1 cycle, fast-track lane)
- [x] 00200-brush-remote-and-integrity-facts-v1 (1 cycle, fast-track lane)

The [batch report](../autopilot/reports/202612132010-report.md) lists the
00200 follow-ups for step 17. Check the branch name and configured remote
before using a manual deletion suggestion.

### Batch 202612131200 (branch feature/backlog-brush)
- [x] 00223-brush-trash-path-case-differs-v1 (1 cycle, fast-track lane)
- [x] 00224-brush-trash-symlink-trashes-target-v1 (1 cycle, fast-track lane)

Observations: Bob (codex) failed twice with "sandbox failed to start" in the
00223 review; counted as a failed lens.

### Batch 202612261007 (worktree `backlog-small`)
- [x] 00217-glean-git-dir-escapes-home-v1 (1 cycle, fast-track lane).
  `glean` refuses a `git_dir` that escapes `$HOME`, without a traceback.
- [x] 00229-check-review-treats-help-directory-v1 (1 cycle, fast-track lane).
  `check_review.py` answers `-h`/`--help` and refuses a non-directory.

Observations: one LOW deferred - confirm the over-long `git_dir` test in the
Windows CI job after the push.

### Batch 202612131945
- [x] 00210-trust-check-passes-empty-directory-v1 (1 cycle, fast-track lane).
  `review-abap-solution-documentation` trust check now refuses a directory
  with no documentation files.
- [x] 00211-abap-checkers-treat-help-directory-v1 (1 cycle, fast-track lane).
  ABAP checkers answer `-h`/`--help` with usage instead of treating it as a
  directory.
- [x] 00213-sweep-out-limit-undocumented-v1 (1 cycle, solo lane). `sweep-fix`
  now documents that `--out` must stay inside `--cwd`.
- [x] 00212-rerun-sweep-scans-own-report-v1 (1 cycle, fast-track lane).
  `sweep-fix` excludes its own report file from the sweep so a rerun does not
  scan its own prior output.
- [x] 00214-rich-copy-unescaped-html-files-v1 (1 cycle, fast-track lane).
  `copy-rich-text` escapes markdown output and contains embedded images.
- [x] 00215-list-dep-prs-errors-splitting-v1 (1 cycle, fast-track lane).
  `list-dep-prs.sh` now surfaces gh's own error on `gh pr list` failure and
  reads repo names one per line, never word-split or glob-expanded.
- [x] 00216-failed-triage-report-looks-successful-v1 (1 cycle, fast-track
  lane). `distil-memory`'s funnel report now marks a triage error as failed
  instead of saving a report that looks successful.
- [x] 00217-glean-git-dir-escapes-home-v1 (closed in batch 202612261007)

Observations: Carl (gemini via copilot, gemini-3.8-flash) was unavailable
this cycle after one retry. codex-run.sh is still sandbox-denied on every
`cat` read in this environment; the general-purpose/Read-tool substitute
keeps working. PRD 00215's backlog→wip move had been left uncommitted by a
prior session; committing it before `scripts/gate.py` was required to clear
a stale tracked-path test failure unrelated to this PRD's own diff.

### Batch 202612201200 (worktree `qwen-eval-evidence`)
- [x] 00230-harden-eval-evidence-v1 (1 cycle, full lane, done). Prerequisite
  for an 00183 rerun: run.json schema 2 records a credential-free
  `provider_url`; `server-samples.json` holds `/props` and `/v1/models`
  samples before dispatch and after the final attempt; report.md shows
  server continuity; vet refuses uv-project candidates that bypass the
  project and catches tracked writes from `uv sync`.

Observations: codex and gemini wrappers refused nested dispatch (inherited
`CODEX_SESSION_ID`), so cycle 1 ran Bob as the Claude fallback and Carl was
unavailable. A supplemental OpenAI review (`reviews/<prd>-supplement.md`)
drove the follow-up fixes in `eb6a321`; gate PASS 5842 FAIL 0 SKIP 12. Commits
are local on `bugfix/qwen-eval-evidence`, not pushed.

### Batch 202612080004 (prior)
- [x] 00182-qwen-eval-vet-side-effects-v1 (2 cycles, full lane, design
  skipped by frontmatter). Merged to master in `a172a23` (2026-12-10). Adds
  `side_effects` and `coverage` vet checks plus `candidate_cmd`/`behaviors`
  spec keys to `skills/use-qwen/scripts/eval_harness/`.

Observations: 00182 converged at cycle 2 with no CRITICAL/HIGH left; 16
single-voice Medium/Low findings went to the settled-decisions ledger, none
deferred. The Fable doubt lens was lost in review; codex (Bob) carried doubt.

### Batch 202611291200 (prior)
- [x] 00180-qwen-restart-keeps-stale-answer-v1 (1 cycle, fast-track lane)
- [x] 00181-drain-rework-low-severity-followups-v1 (2 cycles, full lane)
- [x] 00050-qwen-ivan-capability-eval-v1: closed inconclusive 2026-12-06
  under an explicit operator waiver of its Phase 0 rule (five scored task
  pairs, not six). Verdict in its bundle's `comparison.md`.

Observations: 00180 fixed qwen-run.sh dropping a restarted run's stale
answer (COMPLETION_JQ now clears `.last` on `agent_start`); tail-sweep task 3
recorded the resulting reason-order deviation (truncated vs no-assistant-message)
rather than reverting it, since T51b needs the new order. One low-severity
deferred item remains (test_qwen_run.sh exceeds the 800-line file-size cap).
00181 converged at cycle 2 (15 findings, no CRITICAL/HIGH); both prior
deferred decisions (R12 null-hash wording, CI lane confirmation) were
resolved before batch close. Branch `bugfix/closeout-verified`, commits
local, not pushed.

### Batch 202611271200 (prior)
- [x] 00159-retire-bundled-braid-v1 (1 cycle, fast-track lane)

Observations: 00159 lives on `feature/retire-braid` in worktree
`~/git/src/worktrees/agent-skills/retire-braid`, open as PR #43 with all CI
jobs green (Windows included), not yet merged to master.

- Recent focus: PRDs 00177-00179 done (sweep-fix pre-image verification,
  distil-memory prompt framing); Renovate onboarding merged a dozen dep PRs
  on 2026-11-16 (Node 26, jsdom 31, pymupdf 2, mermaid-cli 12, python-docx 1.2).
- The 2026-10-30 closeout plans in `plans/` are NOT finished. PRs #15-#17
  are settled and archive PRDs 00155-00158 closed as fixed in `ff6e8af`, but
  lane PRD 00163 (Windows residue, CI `-ra`) exists only on
  `origin/ci/closeout-stage-1-*` and never reached master, and Session 4
  verification never ran. 00161 reached master inside the #17 squash merge.
  2026-11-17: 00163 tasks 2 and 4 (plus a `scripts/gate.py` subtest-parsing
  fix) reviewed, merged and closed after a green hosted Windows run (`4ddcc5a`);
  tasks 1 and 3 were superseded on master. `origin/ci/closeout-stage-1-*`
  deleted. Only the plan's Session 4 verification remains.
  2026-11-18: Session 4 returned FAIL. Archive checks pass, but history and
  PRD 00133 preservation differ from the plan, the Stage 3 record is missing,
  and two local shell suites hit nested-dispatch guards. Exact-tip Windows
  CI was still running at the polling cap. 2026-11-18: reconciled in the
  execution record (V1-V5; CI run 44299821325 green, shell suites pass outside
  the guards). Awaiting fresh Session 4 verification; plan stays open.
  Follow-up at 17:01 UTC: all eight exact-tip CI jobs passed; Windows had
  4,905 passed and 46 skipped. V5 is resolved for `5be3433`; V1-V4 remain.
- 00111 has no branch of its own: PRD 00159 (task 3) closes it, since
  deleting the bundled braid deletes the defect.
- 00050's operator calibration record exists (2026-11-29); eligibility passes.
- Autocodex is retired here (2026-11-15); Claude autopilot stays.
- Branches as of 2026-11-18: origin holds `master` only. Local-only, kept on
  purpose: `custody/00111-*` (defective 00111 attempt; delete once 00159
  lands) and `custody/00135-*` (raw reviewer evidence with home paths; never
  push). `docs/structure-ignore-standard` merged; `docs/agoge-0.3.0`
  superseded by the 0.3.1 sync (`a030f93`); `agoge/authored-tests` deleted
  (its 12 strict-xfail bug markers all pass on master).

## Related context

- 2026-12-28, topic "home path test crashes on a tracked file missing from the
  tree" (00232): repo scope returns PRD 00232 itself and unrelated test hits
  (0.015-0.016). Portfolio not queried. `_tracked_documents()` in
  `scripts/test_public_doc_paths.py` has one caller, in the same file.
- 2026-12-28, topic "use-qwen tests slow marker" (00227): repo scope returns
  PRD 00227 itself,
  `done/00086-use-qwen-budgets-survive-load-v1.md:60-68` (0.016, test time
  budgets that survive a loaded machine) and
  `test_eval_record_domains.py:473-486` (0.016, weak). Portfolio not queried.
- 2026-12-28, topic "template build folds grow with symlinks link index"
  (00222): portfolio returns PRD 00222 itself (0.015-0.016) and an unrelated
  gems PRD. `engram status --scope portfolio` exits 1: stale rows in memory
  (21), transcripts (1), prd (5), code (180).
- 2026-12-27, topic "template git symlink plants hook" (00221): repo and
  portfolio both return only PRD 00221 itself (0.015-0.016) and
  `test_eval_tree_state.py:122-132` (`_commit_symlink`, 0.016, a fixture
  helper). `engram status --scope portfolio` exits 1: stale rows in memory
  (19), prd (12), code (166), decision (1).
- 2026-12-27, topic "backlog confluence Markdown importers traceback on
  unreadable input or a missing output folder": engram skipped (the catchup
  probe reported it unavailable). Direct context: review of 00209 and commit
  `159194d` (argument errors of the same importers).
- 2026-12-27, topic "backlog confluence Confluence scripts crash, hang or
  mislead on bad input and answers": engram skipped (the catchup probe reported
  it unavailable). Direct context: reviews of 00206 and 00228, PRD 00235.
- 2026-12-20, topic "qwen eval evidence Harden evaluation evidence before
  rerunning 00183": repo hits are weak (0.015-0.016) reviews of 00086 and
  00051 (the harness core). The direct context is the 00183 review 1 ledger
  on this branch (R5, R7, R8). Portfolio scope not queried this pass.
- 2026-12-10, topic "Qwen in the Ivan Role: Larger Sample, Cross-Family
  Review": repo hits are the 00183 PRD itself (0.033, 0.016), PRD 00050
  `done/00050-qwen-ivan-capability-eval-v1.md:9-17` and `:76-85` (0.016,
  0.015; the procedure 00183 copies), and review
  `00086-use-qwen-budgets-survive-load-v1-review-1.md:18` (0.016, weak).
  Portfolio adds only unrelated transcript turns. `engram status --scope
  portfolio` exits 1: stale rows in memory (13), transcripts (8), prd (87),
  code (108).
- 2026-12-08, topic "qwen eval vet side effects coverage mutant": repo and
  portfolio both return only PRD 00182 itself (five sections, 0.016-0.033),
  indexed at its old `backlog/` path. Nothing prior beyond the PRD and the
  00050 bundle it cites. `engram status --scope portfolio` exits 1: stale rows
  in memory (10), transcripts (8), prd (1), code (8).

## GitHub State

- Measured 2026-12-28: 1 open issue (#54); 5 open Renovate PRs (#55, #57, #60,
  #62 lock merged, #64). Master CI green on the latest run; the Windows path
  separator failure of `a5c4d4f2` is fixed in `9ccfd390`. 106 commits since
  v0.3.0.
- Measured 2026-12-27: 1 open issue (#54 sweep-fix skips hidden files); 4 open
  Renovate PRs (#55, #57, #60, #62). Release v0.3.0 is out (2026-12-27), 7
  commits on master since. The last completed master CI failure is
  `5bc865cf` (2026-12-26, the Python 3.10 status 308 subtests, since fixed);
  run 52068558258 (`5a483a99`) passed all 9 jobs, and a newer run was in
  progress at catchup.
- Measured 2026-12-27, later pass: v0.3.0 is published, 7 commits on master
  since. The last finished master CI run is green. The 00233 and 00234
  changelog lines are under `[Unreleased]` since the merge of this day.
- Measured 2026-12-27: 1 open issue (#54); 4 open Renovate PRs (#55, #57, #60,
  #62). Master CI is green on its last two finished runs of the day. The last
  failure (`5bc865cf`, 2026-12-26) was the 308 redirect test on Python 3.10,
  fixed in `1a5d97e4`. 961 commits since v0.2.0.
- Measured 2026-12-20: 1 open issue (#54 sweep-fix skips hidden files);
  5 open Renovate PRs (#55, #57-#60), CI failing on all their branches.
  Master CI failed at `8a38a19` (2026-12-14) only on
  `test_public_doc_paths` (the 00183 task 11 oracle placeholder home path,
  fixed locally in `71fcaf4`, not yet on origin). 654 commits since v0.2.0.
  Re-run the test before exporting the 00183 bundle.
- Measured 2026-12-10: 0 open issues; 1 open Renovate PR (#44
  debrief-meeting svelte/vite, CI failed 2026-12-08, rerun in progress; #53
  merged). Releases v0.1.0 and v0.2.0 (2026-11-10); 582 commits on master
  since v0.2.0. Master CI green 2026-12-10.
- Master CI: 2026-12-01 failures were the vtracer 1.0 API break in
  `convert-to-icon` (since pinned below 1.0); 2026-12-06 run green; run for
  `c715fa1` in progress at catchup.

## Project Health

- CI green on master as of 2026-12-27 (run 52068558258, Windows and Python 3.10
  included).
