# Project Capsule: agent-skills

Generated: 2026-12-16 (catchup on feature/backlog-confluence for 00207; Key Invariants and Architecture unchanged)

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

## Active Work

### Batch 202612220001
- [x] 00228-embed-images-crashes-and-unvalidated-page-id-v1 (1 cycle,
  fast-track lane). `confluence_embed_images` rejects a bad page id and a
  non-Confluence answer. Local only, not pushed, not merged.
- [ ] 00183 (wip, separate batch); 00200-00203, 00210-00227, 00229 (backlog)

Observations: `autopilot enter` on a `phase: done` state repoints it to the
lowest PRD in `wip/`; run the done gate instead. 00228 review deferrals
(redirect forwards the bearer token) still need a PRD (plan step 11a).

### Batch 202612131021
- [x] 00204-mermaid-cli-fix-never-rendered-v1 (1 cycle, full lane). Adds a
  `mermaid` CI job that renders a fixture at two widths with the pinned
  mermaid-cli 12, plus a pin test for the exact 12 release. Branch
  `feature/backlog-confluence`.
- [x] 00205-confluence-token-on-curl-argv-v1 (1 cycle, fast-track lane).
  Passes the Confluence token to curl on stdin, off argv.
- [x] 00206-attach-crashes-on-non-json-v1 (1 cycle, fast-track lane). A
  non-Confluence attachment listing now exits 1 with a clean error. Local only,
  not pushed, not merged.
- [x] 00207-attach-misreads-semicolon-file-names-v1 (1 cycle, full lane).
  Quotes the curl `-F` path, keeps `..`, validates PAGE_ID as ASCII digits.
  Local only, not pushed, not merged.
- [x] 00208-two-mermaid-diagrams-lose-first-v1 (1 cycle, fast-track lane).
  Keeps every diagram under repeated headings with unique image names.
  Local only, not pushed, not merged.
- [ ] 00183 (wip), 00209-00228 (backlog)

Observations: `codex-run.sh` and `gemini-run.sh` refuse to start when the
session inherits Codex host markers; unset them for that launch. Give Carl
(Gemini) inline evidence with no tools, or it reads other reviewers' outputs.

### Batch 202612102227
- [ ] 00183-qwen-ivan-capability-eval-v2 (wip, full lane, design run). An
  experiment PRD: twelve sealed tasks, 24 attempts (qwen vs sonnet), blind
  review by a non-Anthropic, non-Qwen reviewer via `codex-run.sh`. Output is
  an evidence bundle under `audit-results/qwen-ivan-ivan-00183/`, no code.

### Batch 202612080004 (prior)
- [x] 00182-qwen-eval-vet-side-effects-v1 (2 cycles, full lane, design
  skipped by frontmatter). Merged to master in `a172a23` (2026-12-10). Adds
  `side_effects` and `coverage` vet checks plus `candidate_cmd`/`behaviors`
  spec keys to `skills/use-qwen/scripts/eval_harness/`.
- [ ] 00200-brush-remote-and-integrity-facts-v1 (backlog)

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

- 2026-12-16, topic "backlog confluence attachment paths page ID
  validation" (repo scope only; portfolio query and index refresh skipped):
  PRD 00207 itself (0.016); PRD 00228 `:6-9`, `:55-61` (0.016, the same
  page-id trust gap in `confluence_embed_images`); `confluence_attach.py`
  `get_existing_attachments` and `upload` (0.016). Staleness not measured.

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

- Measured 2026-12-16: 1 open issue (#54 sweep-fix skips hidden files);
  4 open Renovate PRs (#55, #57, #58, #59). 654 commits on master since
  v0.2.0. Master CI red since 2026-12-13: `scripts/test_public_doc_paths.py`
  flags a home path in a 00183 audit-results oracle file
  (`.../11-refuse-pre-check-vettings/oracle/.../test_run_eval_vet_side_effects.py:223`).
  No failures on `feature/backlog-confluence`.

- Measured 2026-12-10: 0 open issues; 1 open Renovate PR (#44
  debrief-meeting svelte/vite, CI failed 2026-12-08, rerun in progress; #53
  merged). Releases v0.1.0 and v0.2.0 (2026-11-10); 582 commits on master
  since v0.2.0. Master CI green 2026-12-10.
- Master CI: 2026-12-01 failures were the vtracer 1.0 API break in
  `convert-to-icon` (since pinned below 1.0); 2026-12-06 run green; run for
  `c715fa1` in progress at catchup.

## Project Health

- CI green on master as of 2026-12-06; Windows green since 2026-11-16.
- Release cadence lags: 579 unreleased commits.
