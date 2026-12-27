---
design: skip
model_tier_rationale: docs-only backfill of CHANGELOG.md; every bullet's exact text is given below and each check is an rg match.
---
# About 20 user-visible fixes and one feature lack CHANGELOG entries

Source: agoge run 2026-12-06, finding 7 of 34 (MEDIUM, verified, lane wendy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

## Problem

Of the feat and fix commits since v0.2.0, about 20 production fixes and one feature have no bullet under `[Unreleased]` in CHANGELOG.md. Several come from autopilot rework cycles, which skipped the entry. The 0.3.0 release notes (PRD 00203) would understate what changed, and the gap grows with every rework cycle that skips the entry.

## Solution

Backfill the missing bullets now. The set below was re-measured on 2026-12-10 at 7f7e126: every commit from `git log v0.2.0..HEAD -E "--grep=^(feat|fix)"` was compared with the `[Unreleased]` section of CHANGELOG.md, and each commit was read for its user-visible effect. Sixteen Fixed bullets and one Added bullet cover 22 commits.

Append this bullet at the end of `### Added` under `[Unreleased]`. It covers b037a0d (feat(cli): provide help for survey and design review scripts):

```markdown
- **survey**, **review-design-doc**: `run.py` and the `adversarial_signal_scan.py`, `claim_ladder_scan.py` and `section_weight_audit.py` scans print a one-line usage and exit 0 on `-h` or `--help`, instead of running the survey or failing with `error: not a file: --help`.
```

Append these bullets, in this order, at the end of `### Fixed` under `[Unreleased]` (directly above `### Changed`). The commit each one covers is listed after the block.

```markdown
- **glean**: a configured `public_ledger` that does not exist stops the run with `glean: public_ledger <path> does not exist`, instead of loading as an empty ledger and dropping its verdicts without a word.
- **glean**: `check-staged` reads the staged list NUL-separated, so a staged file with a non-ASCII name, which git quotes in plain output, or a renamed file is checked under its real path.
- **glean**: `scan` no longer crashes when a file inside an untracked directory with more than 1 MB of other files disappears between the listing and its `stat`.
- **brush**: `trash_untracked.py` refuses a directory that holds a documentation file (`.md`, `.rst`, `.txt`, `.adoc`), a protected path or a protected name, as it already refused each such file on its own.
- **brush**: when `gh pr list` fails or returns anything but a list, `collect_facts.py` records `open_prs` as `null` with a warning naming the cause, and the hygiene rules treat unknown open PRs as blocking every branch deletion, instead of reading the failure as no open PRs.
- **debrief-meeting**: `parse.py` merges two speaker labels only when every word matches or is the initial of the other (`A. Rivera` and `Alex Rivera`), so similar names such as `Jon Smith` and `John Smith`, and numbered speakers such as `Speaker 1` and `Speaker 10`, stay apart.
- **debrief-meeting**: a speaker label that ends in a role in parentheses, such as `Jane Doe (host)`, is read as a speaker instead of as part of the spoken text.
- **debrief-meeting**: `parse.py` reports a damaged `.docx` as `<path> is not a readable .docx file: <reason>` before it creates the output directory, and `build.py` stops with a one-line message for a `transcript.json` that is not valid JSON or has no `turns`, an `extract.json` that is not an object, or a malformed `corrections` list, instead of a traceback.
- **distil-memory**: `docket.py` refuses a review queue with an entry that lacks `id` or `decision`, or with a `cursor` or `session_decided` that is not an integer, with exit 2 and a message naming the queue file, instead of crashing or writing the damaged queue back.
- **distil-memory**: `docket.py start`, `next` and `unpublished` print `warning: queue file <path> does not exist` on stderr when the queue file is missing.
- **use-qwen**: when `mise env` fails, `qwen-run.sh` prints `WARNING: mise env failed; falling back to the original PATH.` on stderr and runs with the original PATH.
- **sweep-fix**: the report's `Gaps:` section also lists registered repos that could not be scanned, each as `<path>: <reason>`, so a path no longer on disk reads apart from a path without `.git`.
- **sweep-fix**: a `kind: rg` scan skips `docs/dev/project-management/audit-results/` in every repo, so a sweep no longer counts an earlier report as a source hit.
- **audit-qwen**: when `gita freeze` returns no usable repo paths, the report card notes that it scanned the working directory instead, and `--output` creates missing parent directories.
- **purge-devtmp**: when a repo's `docs/dev/tmp` is a symlink, live PRD numbers come from that repo, not from the directories around the link target, so files named for the repo's live PRDs are kept.
- **review-deps-prs**: the discovery script fetches repositories 100 per page, so a large account needs fewer `gh api` calls.
```

Amended 2026-12-27 after the review: the first text of two bullets misstated its fix. The glean fix 05e711d guards only the `stat` calls. A directory with 1 MB or less of files still crashes when it is hashed (probe against 05e711d^ and a0b18158). The brush bullet named tracked files, which 0.2.0 already refused, and left out the documentation files that 924456e added.

Commits behind each Fixed bullet, in the same order:

1. 1fd407b fix(glean): require a configured public ledger to exist
2. 03712e4 fix(glean): parse NUL-separated numstat to handle non-ASCII staged filenames
3. 05e711d fix(glean): fingerprint large directories and tolerate vanished files (its count_mtime half already has a bullet; this one covers the vanished-file half)
4. 924456e fix(brush): refuse directories containing vetoed files
5. c604d5f fix(brush): propagate pull-request probe failures instead of hiding them, and its rework a3dfcc7
6. 80a821c fix(debrief-meeting): keep similarly-spelled and numbered speakers distinct
7. 03d65fb fix(debrief-meeting): strip trailing role suffix before speaker plausibility check, and its rework f600d6d
8. 832d2a9 fix(debrief-meeting): reject malformed Word archives and transcript/extraction structures, and its rework 381f454
9. 512f73e fix(distil-memory): reject damaged review queue entries and counters, and its rework 37e1f99
10. 53524cb fix(distil-memory): warn when queue reads target missing files
11. e46451d fix(use-qwen): fall back to original PATH when mise env setup fails
12. 237dab9 fix(sweep-fix): retain stale registry entries as coverage gaps, and its rework ca4dea9
13. 1ba6e75 fix(sweep-fix): exclude audit-results reports from source sweeps
14. 2396578 fix(audit-qwen): report discovery fallback and create output parents
15. 0d03721 fix(purge-devtmp): preserve repository context for linked stores
16. 62874a2 fix(review-deps-prs): paginate repository enumeration with GET

Commits reviewed and left without a new bullet, with the reason:

- Dependency bumps, which the changelog rule exempts: a234335, c8992c1, 3b09cad, 17382fe, 2e19809, 9bba11c, c158db2, 34c1fe2, 645f7e8, 1e92808.
- Test-only or comment-only: c22749b, 7e8d83a, 8b776c5, 02dfe96.
- No behavior change: 0637412 (the removed local regex copy was identical to the shared helper).
- Already covered by an existing `[Unreleased]` bullet, as part of the same change or its rework: 8c67a51, 520d5b5, 678ad0e, 66ee177, f39f06e, e46f79a, 50d863e, 7b40577, 93cd985, 9c0b214, 980e491, 95c11c7, 8f2d1dc, c22f701, b524756, 147d146, b38d993, 3946459 (use-qwen); b207d51, d3a6b66, 492b778, 3809cb6 (glean); 26960be (use-sonnet); ea9c233, 1117b95, ac18d34, 14474c2 (distil-memory); caea851, bbd0623 (sweep-fix); 08dc1aa, 8170659, 6a905c0 (review-prd-backlog); 7d432d1, d51d30c (purge-devtmp); 31d1aaa (brush); 8b2546f (review-deps-prs).
- A skill added or removed inside this release, so its own entry (or its absence) covers it: 7901387 (manage-bim), 565cfdf (explain-bim-system).
- The retired braid package: d535891.
- A merge commit: f90d5fa.

## Requirements

### Must have

- The one Added bullet and the sixteen Fixed bullets above appear under `[Unreleased]`, with the exact text given.
- No other line of CHANGELOG.md changes.
- `python3 scripts/check_changelog_skills.py` still exits 0.

### Nice to have

- Option C, autopilot rework commits that obey the changelog rule: out of scope, tracked in the audit report minutes.

## Implementation

### Module: changelog backfill
- **Location**: `CHANGELOG.md`
- **Responsibility**: record every user-visible change since v0.2.0 before 0.3.0 is cut.
- **Exports**: none
- **Risk**: a bullet can misstate a fix. Each bullet was written from the commit's production diff, and each names behavior a reader can check. Commits that land after 7f7e126 are outside this set; the last task reports any that lack an entry.

### Dependencies
- changelog backfill: No dependencies (foundation)

## Test Strategy

The regression check is one `rg -F` per new bullet. Each distinctive phrase below matched nothing in CHANGELOG.md on 2026-12-10 at 7f7e126, while the control phrase "install braid from buvis-gems" matched its line. `rg -c "^- \*\*" CHANGELOG.md` printed 279 then.

The finding's evidence, verbatim:

```
`git log v0.2.0..HEAD -E --grep='^(feat|fix)...'` plus a per-commit keyword `rg` over CHANGELOG.md found no match for these. `run.py --help` prints usage, so the feature shipped. Several of the commits come from autopilot rework cycles.
```

## Tasks

### Phase 0: Fix
- [ ] Record N0, the output of `rg -c "^- \*\*" CHANGELOG.md` (279 on 2026-12-10), in the task notes, then append the survey and review-design-doc bullet at the end of `### Added` under `[Unreleased]` (no deps) - Acceptance: `rg -n -F "print a one-line usage and exit 0 on" CHANGELOG.md` matches one line.
- [ ] Append the three glean bullets at the end of `### Fixed` under `[Unreleased]` (depends on: previous task) - Acceptance: `rg -n -F "public_ledger <path> does not exist" CHANGELOG.md`, `rg -n -F "reads the staged list NUL-separated" CHANGELOG.md` and `rg -n -F "disappears between the listing and its" CHANGELOG.md` each match one line.
- [ ] Append the two brush bullets after them (depends on: previous task) - Acceptance: `rg -n -F "refuses a directory that holds a documentation file" CHANGELOG.md` (amended 2026-12-27 with the bullet) and `rg -n -F "treat unknown open PRs as blocking" CHANGELOG.md` each match one line.
- [ ] Append the three debrief-meeting bullets after them (depends on: previous task) - Acceptance: `rg -n -F "numbered speakers such as" CHANGELOG.md`, `rg -n -F "ends in a role in parentheses" CHANGELOG.md` and `rg -n -F "is not a readable .docx file" CHANGELOG.md` each match one line.
- [ ] Append the two distil-memory bullets after them (depends on: previous task) - Acceptance: `rg -n -F "is not an integer, with exit 2" CHANGELOG.md` and `rg -n -F "warning: queue file <path> does not exist" CHANGELOG.md` each match one line.
- [ ] Append the use-qwen, both sweep-fix, the audit-qwen, the purge-devtmp and the review-deps-prs bullets after them, in the order of the Solution block (depends on: previous task) - Acceptance: `rg -n -F "mise env failed; falling back to the original PATH" CHANGELOG.md`, `rg -n -F "registered repos that could not be scanned" CHANGELOG.md`, `rg -n -F "counts an earlier report as a source hit" CHANGELOG.md`, `rg -n -F "notes that it scanned the working directory" CHANGELOG.md`, `rg -n -F "not from the directories around the link target" CHANGELOG.md` and `rg -n -F "100 per page" CHANGELOG.md` each match one line.
- [ ] Check placement and count, then re-run the detection for commits newer than 7f7e126 and report any user-visible feat or fix commit without a bullet in the task notes (depends on: previous task) - Acceptance: `rg -c "^- \*\*" CHANGELOG.md` prints N0 + 17; every line number the sixteen Fixed phrases above print is smaller than the line `rg -n "^### Changed" CHANGELOG.md` prints first, and the Added phrase's line number is smaller than the line `rg -n "^### Fixed" CHANGELOG.md` prints first; `python3 scripts/check_changelog_skills.py` exits 0.

## Success Criteria

- Every acceptance command above holds on the finished tree.
- The full gate passes: `uv run python scripts/gate.py` ends with `FAIL 0`.
