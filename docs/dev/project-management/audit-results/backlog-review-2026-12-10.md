# Backlog review - agent-skills - 2026-12-10

Verdict: NO-GO (2 Blocking open)

Mode: report-only (steps 1-7). No PRD was edited, moved or committed. Measured on `master` at `a234335`, 2026-12-10.

Minimal action list to reach GO:

1. Finish PRD 00182 where it is already being built (worktree `qwen-eval-vet-checks`, branch `feature/qwen-eval-vet-checks`, state `phase: review`) and merge it. Do not drain it from `master`.
2. In 00183, pin the run id so the Repository Structure names the real bundle directory.
3. In 00200, change the `hygiene-rules.md` acceptance count from 5 to 4.
4. (Only if 00182 stays in `backlog/` on master) add `mutant`, `mutant_sha256` to a `New symbols:` line and unquote `max_age`.

## Map

| # | PRD | template | lines | subsystems | depends on | verdict |
|---|-----|----------|-------|------------|------------|---------|
| 00182 | qwen-eval-vet-side-effects-v1 | standard | 263 | `skills/use-qwen/scripts/eval_harness/`, runbook | 00050 evidence (done) | HOLD |
| 00183 | qwen-ivan-capability-eval-v2 | standard | 189 | `audit-results/` evidence bundle, use-qwen harness (run only), autopilot `codex-run.sh` (run only) | 00182, 00050, Qwen server on 8002 | FIX |
| 00200 | brush-remote-and-integrity-facts-v1 | standard | 165 | `skills/brush/`, `CHANGELOG.md` | none | FIX |

Inventory: `backlog/` holds three well-named PRD files and no stray file. `wip/` is empty on master. `hold/` and `discovery/` do not exist. `intake/new/` holds `00176-skills-adopt-repository-memory` (idea only). Sequences 00182, 00183, 00200 are unique across `prds/**`, `intake/*/` and all git refs.

Mechanical checks:

- `check_links.py`: 454 findings repo-wide, 2 under `prds/backlog/`, both in 00183 (line 6 and line 106). Line 106 is the bundle directory the PRD itself creates (forward reference, not a finding). Line 6 is listed under Non-blocking.
- `ground_prd.py`: 321 rows, 7 `unresolved` (all 00182), 0 `missing`, 0 `unverified`.

## Findings

### Blocking

- [00182] D grounding (in flight): the PRD is already built on another ref. `git log --all` shows `0039fa7` moving it to `prds/wip/` on `feature/qwen-eval-vet-checks` (25 commits ahead of master, worktree `~/git/src/worktrees/agent-skills/qwen-eval-vet-checks`, autopilot state `phase: review`, `lane: full`). All six tasks have commits there. On master the file still sits in `backlog/` as the lowest number -> fails as: selection break (Phase 0 on master picks 00182 and builds it a second time; the two builds then conflict on merge). Fix: do not drain master until that branch is reviewed and merged; the merge carries the lifecycle move. Needs the user.
- [00182] Step 1 grounding resolution: `ground_prd.py` reports `unresolved` for `max_age` (line 28), `mutant` (lines 97, 98, 168) and `mutant_sha256` (lines 110, 118, 135) -> fails as: wrong-TDD lock-in (the create-prd gate blocks a save on these rows; the names are not declared new). Fix: in `### Module: Spec` add `mutant` to the `New symbols:` line; in `### Module: Vetting` change the line to `New symbols: side_effects, coverage, mutant_sha256`; on line 28 write max_age without backticks (it is a symbol of the gems repo). Moot once the in-flight branch merges.
- [00183] B/F executability (plan-expansion gate): the Repository Structure names `docs/dev/project-management/audit-results/qwen-ivan-<run-id>/`, a placeholder. PRD 00050 used the same tree and its plan tripped `check-plan` with `reasons=module_drift` (`autopilot/split-notes/00050-qwen-ivan-capability-eval-v1.md`: unlisted modules `audit-results/qwen-ivan-ivan-20261130` and `prds/wip`) -> fails as: stall (in loop mode `check-plan` exit 3 parks the PRD with `--site plan_expansion`). Fix: replace `<run-id>` and `--run-id <id>` with one fixed id, for example `ivan-00183`, in the Feature "Run with the 00050 settings", the Repository Structure tree (`docs/dev/project-management/audit-results/qwen-ivan-ivan-00183/`, `runs/ivan-00183/`) and the Module exports. Alternative: add `plan_expansion: allow` and `rework_cap: 3` to the frontmatter.
- [00200] C coherence: Phase 1 task 1 gives four bullets as exact single-line text, and its Acceptance says `rg -c "remote_branches|tags.local_only|tags.differs|history_secrets|integrity.ok" skills/brush/references/hygiene-rules.md` "prints 5 or more". `rg -c` counts lines. The file has 0 matching lines today (measured), and the four bullets add 4 -> fails as: rework thrash (the verbatim text and the acceptance cannot both hold; the implementer must reflow the text or the reviewer rejects the count). Fix: change "prints 5 or more" to "prints 4 or more".

### Non-blocking

- [00182] C path rule: the task lines name 8 files, but the build must also change shared fixtures and existing tests, because "no `behaviors` -> `coverage` fails" turns every existing vetted fixture not-ready. The in-flight branch confirms it: it changed `skills/use-qwen/scripts/eval_harness_run_helpers.py`, `test_run_eval_vet.py` (`VET_CHECKS`, `VETTED_TASK_ENTRIES`), `test_run_eval_harness.py`, `test_report_content.py` and `CHANGELOG.md`, none of them in the Repository Structure. The full lane survived it. Fix: list those five files in the tree and in a task line.
- [00182] H standing rule: a `feat` in `use-qwen` with no CHANGELOG task (harness changes carry `**use-qwen**` entries, 39 today). The branch added one anyway. Fix: add a `CHANGELOG.md` task with the entry text.
- [00182] C phase order: adding the two keys to `VETTING_KEYS` in Phase 0 makes the existing `test_runbook_lists_every_vetting_key` red until the Phase 2 runbook edit. Fix: say so in the Phase 0 task, or move the runbook key list into Phase 0.
- [00182] C: `mutant_sha256` is recorded "so a later edit shows", but mutants are not in `inputs_sha256` and nothing compares the digest at `run` or `verify`. Fix: state that the digest is audit-only, or add the check.
- [00182] C: Success Metric "bundles vetted before this PRD still pass `verify` and `render`" has no named test; only `test_legacy_vetting_record_still_validates` covers the record.
- [00182] A/F: 263 lines (over the ~200 guide). One subsystem, three phases, and the two checks share one record migration, so a split is not proposed. `### Module: Spec` maps only to Side-Effect Vetting but also owns `behaviors`; `### Module: Tests` has no Responsibility or Exports line.
- [00183] Step 1 citation: line 6 (`eligibility:`) cites `prds/done/00182-...md`, which does not exist yet. No stall mechanism: the guard keeps the PRD unpicked until the file exists. Fix: append ` # link-ok: exists after PRD 00182 completes` to the `eligibility:` line, as 00050 did.
- [00183] B: the reviewer is checked only after all engine time is spent. `codex-run.sh` refused in this repo before (`reviews/00050-...-review-5.md`: exit 3, "refusing nested dispatch"). A refusal ends in "record the shortfall and stop" after 24 attempts. Fix: add to the Phase 0 Acceptance: one `codex-run.sh` probe call succeeds and reports a non-Anthropic, non-Qwen model; else stop before `run`.
- [00183] B: eligibility checks only `/health`. Nothing checks that the server on 8002 runs the Q6 model at effort `medium`; `declared_effort` only repeats the flag. 00050 had an operator attestation for this. Fix: add to Phase 0 Acceptance: the recorded launch flags name `medium` and the Q6 model; else stop.
- [00183] B: "every figure in `comparison.md` matches the records" is judged, not a command. 00050 ran five review cycles on this class of claim and closed under a waiver. Fix: set `rework_cap: 3`, and bind the criterion to `report.md` (each count in `comparison.md` appears in `report.md` or names the record it comes from).
- [00183] F: Phase 0 is one task for twelve sealed tasks with mutants, vet runs and replacements. 00050 planned the same shape for six. Fix: split it into two task lines (tasks 1-6, tasks 7-12 plus `protocol.md`).
- [00183] B: the archive goes to `~/.local/state/agent-evidence/00183/`, outside the unattended write fence. 00050 wrote there, so it works today; it stops working when the Bash half of the fence goes live. Fix: add that root to `_AUTOPILOT_WRITE_SCOPE_EXTRA` for the batch.
- [00183] A: the file is `-v2` but no `00183-*-v1` exists on any ref. The law says a re-spec of a done PRD keeps its number (`00050-...-v2`), and a new unit starts at `-v1`. Tooling keys on the number, so nothing breaks.
- [00183] D: `### Module: Sealed Task Inputs` lists `side_effects`, `candidate_cmd`, `coverage`, `behaviors` as `New symbols:`. PRD 00182 creates them; the line only silences the grounding gate. It resolves by itself after 00182 lands.
- [00183] C path rule: the tree uses `<n>-<slug>` and `<n>-<engine>-a<k>` patterns and the Module blocks have no `Location`. Non-blocking in the full lane (`design: run`).
- [00200] D: the task says `## Guards` and `## MANUAL`; the real headings are `## Guards (apply to every candidate)` and `## MANUAL - report section 3, never executed by apply`. Fix: quote the full headings.
- [00200] B contract: the "exact" doc text sits in inline code with `\`` escapes. Markdown keeps a backslash in inline code, so a literal transcription writes backslashes into the docs. Fix: put each exact line in a fenced block.
- [00200] C: the existing MANUAL bullet "Remote branch deletion (`git push origin --delete ...`)" stays beside the new fact-driven bullet. Fix: say "replace" for that bullet.
- [00200] B: the history-secret tests need "a fake `gitleaks` script on `PATH`". CI runs `pytest -ra` on `windows-latest`, where a script without an extension does not run. The existing `gh` tests patch `cf.subprocess.run` and `cf.shutil.which` (`_fake_gh_run`). Fix: use the same seam and let the fake write the report file.
- [00200] D: the gitleaks flags and report keys come "from the gitleaks 8 docs, not from a local install". Fix: add `(unverified library claim)` to that line.
- [00200] B cost: full mode runs `collect_facts.py` in preflight and again in Phase-2 step 2, so `git fsck` and `gitleaks` (300 s cap each) run twice per full brush.
- [00200] C: the `--fast` help-text task has an Acceptance that does not look at the help text. Phase 1 has four one-line doc tasks; two tasks (rules + template, SKILL + CHANGELOG) cost less ceremony.

### Questions

- [00200] Feature "hygiene rules for the new facts": `integrity.ok == false` blocks deletions. What does a `null` `integrity` (fsck timeout) or an absent key (`quick` mode) mean? `open_prs` treats unknown as blocking; the PRD does not say for `integrity`.
- [00182] Feature "The side_effects check": "the command's exit code does not decide it". If `candidate_cmd` fails early on a tool error, `stray` is empty and the check passes without proof. Should a `failure_kind: tool` result fail the check?
- [00183] Feature "Cross-family blind review": if `codex-run.sh` falls back to the copilot default model and that model is an Anthropic one, the Acceptance fails and the PRD stops. Is that the intended end, or should the PRD name an allowed model list?

## Reshapes

- 00182: HOLD on master. It is in flight on `feature/qwen-eval-vet-checks`. Finish the review there and merge.
- No merge, split or renumber is proposed. 00182 and 00183 are adjacent and ordered correctly (00183 depends on the lower number, and its `eligibility:` guard enforces it). 00200 is independent.

## Gaps

- 00183 cannot be picked until `prds/done/00182-...md` exists on the checkout that drains. Today that needs the feature branch merged.
- `intake/new/00176-skills-adopt-repository-memory` has an idea file and no PRD.
- 00200 reports remote branches and tags, but no PRD gives `brush apply` a path for them. That is by design (MANUAL only).
- Production use of local Qwen as Ivan stays outside this repo (autopilot 00174).
- The capsule records several hundred unreleased commits since v0.2.0 and no release PRD. Run `/assess-evolution` for that; no PRD is invented here.

## End state after this batch

With all three done, `vet` refuses tasks whose test run edits the tree or whose oracle misses a listed behavior, and old vettings must be re-vetted. The repo holds a twelve-task, cross-family-reviewed Qwen-vs-Sonnet evidence bundle, possibly inconclusive by design. `brush` reports repo corruption, merged remote branches, tag drift and gitleaks history findings as MANUAL items, and a failed fsck blocks deletions. Still open afterwards: the adoption decision for Qwen, the intake item 00176, and a release.

## Frontmatter tuning

| PRD | suggestion | why |
|-----|-----------|-----|
| 00182 | `design: run` | the fixture migration was not in the PRD; a design pass would have named it |
| 00183 | `rework_cap: 3` | 00050 needed five cycles and a waiver on the same procedure |
| 00183 | append `# link-ok: ...` to `eligibility:` | silences the mechanical citation check, as in 00050 |
| 00183 | `session_model: opus` | the orchestrator itself runs the experiment; `default_model` only floors tasks |
| 00200 | none | all keys valid; `design: skip` and `sonnet` fit |

## Lens coverage and skipped checks

- Lenses A-H ran inline for all three PRDs (three PRDs, so no sub-agent dispatch for lens D).
- Budget and tier rules were read from the installed plugin (`autopilot` 0.10.0, `plan-tasks/SKILL.md`). `cli/lane.py` and `check-plan` were not run; lane and gate outcomes are inferred from the skill text and the 00050 split note.
- Not verified: gitleaks CLI flags and report keys; the `codex-run.sh` path, flags and which model it reports; that `claude-sonnet-5-5` is still a valid id (seen only in the 00050 `run.json`); the Qwen server state on port 8002; the supply of twelve fresh tasks in three repositories; how the lane classifier reads the nested tree in 00200; the Windows behavior of the gitleaks fake (reasoned, not run); the content of intake item 00176 and of `scripts/check_changelog_skills.py`.
- The 452 `check_links.py` findings outside `prds/backlog/` and `prds/wip/` are out of scope for this gate.

## Decisions applied

Applied 2026-12-10 on `master`. Scope: Blocking findings that do not need the user. Two Blocking stay open, both on 00182.

- [00183] B/F run-id placeholder: applied. `<run-id>` and `--run-id <id>` are now `ivan-00183` in the Feature "Run with the 00050 settings" (Outputs and command), the Repository Structure (`audit-results/qwen-ivan-ivan-00183/`, `runs/ivan-00183/`) and the Comparative Evidence exports. Checked first: the 00050 split note records `reasons=module_drift` with the bundle dir UNLISTED, and `admission.check_run_id` accepts the id. `check_links.py` still lists line 106 (the bundle directory the PRD creates, a forward reference) and line 6 (Non-blocking, not in scope).
- [00200] C acceptance count: applied. "prints 5 or more" is now "prints 4 or more". Checked first: `rg -c` on `hygiene-rules.md` finds 0 matching lines today, and the four bullets add 4.
- [00182] Step 1 grounding resolution: deferred. The PRD is HOLD and in flight on `feature/qwen-eval-vet-checks`, which moves the file to `prds/wip/`; an edit on master would conflict with that move. `ground_prd.py` still reports the 7 `unresolved` rows. Moot when the branch merges.
- [00182] D grounding (in flight): deferred. Needs the user: review and merge `feature/qwen-eval-vet-checks`.

Decision walk 2026-12-10 (user decision):

- [00182] D grounding (in flight): user chose "leave it, merge first". Master's copy stays in `backlog/` unchanged; no eligibility gate, no move to `hold/`. The finding closes when `feature/qwen-eval-vet-checks` is reviewed and merged, which carries the backlog -> wip -> done move and makes the grounding finding moot. Until then, do not drain this repo from master.
