---
name: sweep-fix
description: Use when a fix just landed in this repo and the same bug pattern may exist elsewhere in the portfolio. Sweeps every gita-registered repo for a pattern derived from the fix's diff and reports hits; fixes land only in this repo, after approval.
---

# Sweep Fix

Take a fix that just landed in the current repo, derive a pattern that
captures the underlying bug class, and sweep every gita-registered repo for
the same pattern. Every other repo's hits stay report-only. This skill never
edits outside the current repo, and never runs a git write anywhere.

## Workflow

### 1. Derive (model judgment)

Read the fix commit's diff (`git show <sha>` or `git diff <range>`; an
omitted sha or range defaults to `HEAD`) and decide:

- `kind`: `astgrep` (structural code pattern) or `rg` (text/regex pattern)
- `pattern`: the search pattern for that kind
- `reason`: one line on why this pattern indicates the same bug class
- `control_term`: a term on the removed side of the diff, so it is present in
  the code before the fix, used to prove the sweep actually works before
  trusting an empty result anywhere else
- `control_rev`: the fix commit itself (its sha, or `HEAD` when the fix is
  the last commit)

None of this is computed by `sweep.py`. These are judgment calls made here,
from reading the diff, not by any function in the script.

### 2. Sweep (deterministic)

```bash
python3 ~/.agents/skills/sweep-fix/scripts/sweep.py \
  --kind {astgrep,rg} \
  --pattern TEXT \
  --reason TEXT \
  --control-term TEXT \
  --control-repo PATH \
  --control-rev REV \
  [--registry PATH] [--cwd PATH] [--cap N] [--deadline N] [--out PATH]
```

`--out PATH` must resolve inside the `--cwd` directory (a relative path is read from `--cwd`); any other path makes `sweep.py` exit 1 with an `outside the --cwd repo` line on stderr before it scans anything, and no report is written.

`--deadline N` is a wall-clock budget in seconds for the whole sweep (default
300), not per repo. A repo whose search has not finished when the budget runs
out is reported, not waited for: it lands in the report's `Failed:` block and
is counted in a `Partial: N repos not scanned (sweep deadline expired)` line
above it. A `Partial:` line therefore means the sweep is incomplete - the
pattern may have hits in those repos. The same budget also bounds the control
check below: when a zero-hit sweep runs out of budget before the control check
can confirm it, `sweep.py` exits 1 with a `sweep unverified: ...` stderr line
and writes no report, the same refusal a broken pattern gets.

`--control-repo` is the current repo, where the fix commit lives, and
`--control-rev` names the fix commit. `main()` resolves the scan tool,
enumerates every repo in the gita registry, and scans every registered repo
plus the current one. Only when the whole sweep found zero hits does it run
the control check. It renders the report and writes it under
`docs/dev/project-management/audit-results/`.

The control check runs on the fix's pre-image: the files `--control-rev`
changed, as they were in its first parent (for a merge, the branch it was
merged into). `sweep.py` exports them with read-only git commands
(`rev-parse`, `diff-tree`, `cat-file`) into a temporary directory outside
every swept repo, and removes that directory on every exit. Files the fix
added have no pre-image and are left out. The export counts against
`--deadline`. The pre-image still holds the bug, so a working pattern matches
there: that proves the pattern, and the zero-hit sweep exits 0 with no
`Unverified:` line. If the pattern misses the pre-image but the fixed-string
control term is present there, the pattern is broken: `sweep.py` exits 1 with
one `sweep unverified: ...` stderr line and writes no report. A
`--control-rev` that does not resolve, or has no parent, also exits 1 with
one `sweep unverified: ...` line naming the revision and the repo, and writes
no report.

If neither the pattern nor the control term matches, the empty sweep is
inconclusive. The script saves the report with `Unverified: control term not
found`, prints its path, and exits 1. Do not treat that sweep as clean. Pick a
control term from the removed side of the diff and run again.

Without `--control-rev`, the control check runs on the live tree of
`--control-repo` instead. The current repo is swept too, so with the current
repo as the control a zero-hit sweep can only end unverified or as a broken
pattern. Use that form only with a `--control-repo` outside the swept set
that still holds the bug shape.

The control-term search skips `docs/dev/project-management/audit-results/`,
so a saved report that quotes the term never makes it look present.

The report's `Gaps:` section covers two different things: repos found on disk
under the portfolio root that are missing from the registry (printed as a
bare path), and registered rows that could not be scanned at all, a path no
longer on disk or a path that exists but has no `.git` (printed as
`"{path}: {reason}"`). The reason distinguishes a missing path from a
registered-but-not-a-repo path, so the two unresolved-registry cases read as
distinct rather than one undifferentiated gap.

A `kind: rg` scan excludes `docs/dev/project-management/audit-results/**` from
every repo it searches.

The scan and the control check also skip the one file `--out` resolves to.
Reuse that destination on a rerun to skip the previous report outside
`audit-results/`.

When the scan tool cannot be resolved, the registry is missing or unreadable,
or the control repo cannot be scanned or searched, `main()` exits 1 with one
line on stderr naming the cause and writes no report. Report that line to the
user and stop; do not treat it as an empty sweep.

### 3. Report

Read the report file `main()` wrote back (its path is printed on exit).

### 4. Walk (current repo only)

Walk the **current repo's** hit rows with the user, one at a time, for
approval. Apply approved fixes only in the current repo, via `Edit`.

**Read-only outside the current repo:** every other repo's rows stay
report-only. `sweep.py` never edits any file outside the current repo, and
never runs a git write in any repo. Fixes land only in the invoking repo,
and only after the user approves each one.

## Dependencies

- gita registry: `enumerate_repos()` parses `~/.config/gita/repos.csv`
  itself, with no skill or script dependency.
- Claude Code's cartographer-echo hook (a host-local hook, not shipped with
  this skill, so it is not present on every host): its `_resolve_rg()`
  algorithm (cached PATH-then-execpath fallback, for the case where `rg` is
  a shell function rather than a binary) was ported into `resolve_rg()`.
  `sweep.py` never reads, imports, or runs the hook itself, so nothing
  breaks when the hook is absent.
- loupe (a Claude Code plugin) and its ast-grep rule-pack files, which live
  at a plugin-cache path that includes loupe's version number: only the
  shape of a rule block (`id`/`language`/`severity`/`message`/
  `rule: {pattern: ...}`) is reused, by `render_report()` for `astgrep`
  findings. `render_report()` emits that shape itself rather than reading
  loupe's files, so nothing breaks when loupe is absent or on a different
  version.
