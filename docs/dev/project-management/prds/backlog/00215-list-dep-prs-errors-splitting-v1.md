---
design: skip
default_model: sonnet
model_tier_rationale: one shell loop rewritten to a given form, with every stub knob, label and assertion spelled out; the bash suite fails loudly
---
# list-dep-prs drops the gh failure reason and word-splits repo names

Source: agoge run 2026-12-06, finding 32 of 34 (LOW, mocked, lane walter) and finding 33 of 34 (LOW, mocked, lane trudy), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A for both on 2026-12-10 and approved them as one cluster.

## Problem

Both findings sit in the per-repo loop of
`skills/review-deps-prs/scripts/list-dep-prs.sh`.

- Finding 32: when `gh pr list` fails for one repo, its stderr goes to
  `/dev/null` and the script prints only `gh pr list failed for <repo>`. The
  exit code (2) says the result is incomplete, but not why. The user must rerun
  `gh pr list` by hand to learn whether it was a rate limit, a permission
  problem or a server error.
- Finding 33: the loop is `for REPO in $REPOS`, which splits each name on
  whitespace and expands glob characters against the current directory. A name
  `own/has space` becomes two queries and `o/*` becomes a local file name.
  GitHub names cannot hold these characters today, so the impact is
  negligible, but the loop is wrong by construction.

## Solution

Rewrite the loop in `skills/review-deps-prs/scripts/list-dep-prs.sh`:

1. Before the loop, create one temp file for gh's stderr and remove it on exit:
   `GH_ERR=$(mktemp)` and `trap 'rm -f "$GH_ERR"' EXIT`.
2. Read the repo list one line at a time in the current shell, never in a
   pipe, so `FAILED_REPOS` keeps its value after the loop:
   `while IFS= read -r REPO; do ... done <<< "$REPOS"`. Skip an empty line
   with `[ -n "$REPO" ] || continue`.
3. Run `gh pr list` with its stderr in the temp file and its stdin from
   `/dev/null`, so gh can never consume the rest of the repo list: replace
   `2>/dev/null` with `2>"$GH_ERR" </dev/null`. The `--json` fields and the
   `--jq` filter do not change.
4. On failure, print the existing line `gh pr list failed for <repo>` to
   stderr unchanged, then gh's captured stderr verbatim to stderr
   (`cat "$GH_ERR" >&2`). When gh wrote nothing, only the existing line
   appears. On success the captured stderr is ignored, as today.

Everything else stays: the `gh api user/repos` enumeration and its failure
message, the `=== Dependency Update PRs ===` header, the per-repo
`--- <repo> ---` blocks on stdout, and exit 2 when any lookup failed.

## Requirements

### Must have

- In the one-failed-repo case, the stderr line right after
  `gh pr list failed for acme/org-repo` is gh's own message
  `gh: rate limited (HTTP 403) for acme/org-repo`.
- In the all-failed case, gh's message appears once for each failed repo.
- With repo names `own/has space` and `o/*`, and a file `o/planted` in the
  working directory, gh is queried exactly twice, with `--repo own/has space`
  and `--repo o/*`.
- A gh that reads stdin does not stop the loop: every repo is still listed.
- Every existing case in `skills/review-deps-prs/scripts/test_list_dep_prs.sh`
  still passes, including exit 2 on a partial or total failure.
- CHANGELOG.md gains, under `## [Unreleased]` / `### Fixed`:

  ```
  - **review-deps-prs**: when one repo's `gh pr list` fails, `list-dep-prs.sh` prints gh's own error on the line after "gh pr list failed for <repo>", and it reads repo names one per line, so a name is never split on spaces or expanded as a glob.
  ```

### Nice to have

- None.

## Implementation

### Module: dependency PR lister

- **Location**: `skills/review-deps-prs/scripts/list-dep-prs.sh`, `skills/review-deps-prs/scripts/test_list_dep_prs.sh`, `CHANGELOG.md`
- **Responsibility**: query every reachable repo once and say why a query failed.
- **Exports**: none; stdout format and exit codes unchanged.
- New symbols: `GH_ERR`, `STUB_PR_LOG`, `STUB_ODD_NAMES`, `STUB_PR_READS_STDIN`
- **Risk**: a `while read` loop fed by a pipe would run in a subshell and lose
  `FAILED_REPOS`, so exit 2 would never fire; the here-string form and the
  existing exit-2 cases guard that. gh can print multi-line errors; they pass
  through verbatim. This repo's copy is a standalone compatibility copy of the
  git-ferry plugin skill (see its `compatibility:` line); the plugin's own
  script is not changed by this PRD.

### Dependencies

- dependency PR lister: No dependencies (foundation).

## Test Strategy

All new checks go in the existing bash suite
`skills/review-deps-prs/scripts/test_list_dep_prs.sh`, which stubs `gh` on
PATH and runs under CI with every other `skills/*/scripts/test_*.sh` suite.
Extend its `gh` stub with three knobs:

- `STUB_PR_LOG`: when set, the `pr` branch appends the `--repo` value, one per
  line, to that file (`printf '%s\n' "$REPO" >> "$STUB_PR_LOG"`).
- `STUB_ODD_NAMES`: when set, `api user/repos` returns
  `[{"full_name":"own/has space"},{"full_name":"o/*"}]`.
- `STUB_PR_READS_STDIN`: when set, the `pr` branch runs `cat > /dev/null`
  before it answers.

Add these cases before the summary, with these exact PASS/FAIL labels:

- "prints gh's own error on the line after the failure message": using the
  section 7 run's stderr, `grep -A1 -F "gh pr list failed for acme/org-repo"`
  must show `gh: rate limited (HTTP 403) for acme/org-repo` on the next line.
  Fails on the unmodified script.
- "prints gh's own error for every failed repository": in the section 8 run's
  stderr, `grep -c -F "gh: rate limited (HTTP 403)"` prints 2. Fails on the
  unmodified script.
- "queries each repository name whole, without word splitting or glob
  expansion": make a temp directory holding `o/planted`, run the script from
  it (`cd` in a subshell) with `STUB_ODD_NAMES=1` and `STUB_PR_LOG` set and
  stdin from `/dev/null`; the log must equal exactly the two lines
  `own/has space` and `o/*`. Fails on the unmodified script.
- "keeps listing every repository when gh reads stdin": run with
  `STUB_PR_READS_STDIN=1` and stdin from `/dev/null`; stdout must hold both
  `--- me/personal ---` and `--- acme/org-repo ---`. It passes on the
  unmodified script and guards the new loop against gh eating the repo list.

The evidence is mocked. Both findings were reproduced only through a `gh` shim.
No live reproduction exists: GitHub repo names cannot hold spaces or `*`, and a
`gh pr list` failure for one repo after a successful `gh api user/repos` (a rate
limit or a 5xx mid-run) cannot be forced on demand. The shim suite is the only
check. The evidence, verbatim:

```
Finding 32 - Evidence (mocked): The shim's `HTTP 502` was lost. rc 2, and the other repo was still listed.
Finding 33 - Evidence (mocked): `o/*` expanded to a planted file name, and `own/has space` became two values. No command ran.
```

## Tasks

### Phase 0: Fix

- [ ] Add the three stub knobs and the four cases to `skills/review-deps-prs/scripts/test_list_dep_prs.sh`; watch three of them fail - Acceptance: `bash skills/review-deps-prs/scripts/test_list_dep_prs.sh` exits non-zero on the unmodified script, with FAIL lines for the first three new labels and PASS for "keeps listing every repository when gh reads stdin".
- [ ] Rewrite the loop in `skills/review-deps-prs/scripts/list-dep-prs.sh` as specified (depends on: previous task) - Acceptance: `bash skills/review-deps-prs/scripts/test_list_dep_prs.sh` exits 0 and its last line reads `SUMMARY: N passed, 0 failed`.
- [ ] Add the CHANGELOG.md line under `## [Unreleased]` / `### Fixed` (depends on: previous task) - Acceptance: `rg -F "prints gh's own error on the line after" CHANGELOG.md` prints one line.

## Success Criteria

- `bash skills/review-deps-prs/scripts/test_list_dep_prs.sh` exits 0.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/review-deps-prs` passes.
- The full gate `uv run python scripts/gate.py` passes.
