---
name: purge-devtmp
description: Use when purging stale temporary development assets from docs/dev/tmp across repos with recoverable trash-first cleanup. Triggers on "purge dev tmp", "clean dev tmp", "gc dev tmp", "empty dev tmp trash".
compatibility: "Portable; requires Python 3.11+. The cleanup script is stdlib-only."
---

# Purge docs/dev/tmp

`docs/dev/tmp/` is globally gitignored and contains temporary development
assets only. Durable PRDs, plans, reviews, decisions, discovery, audits, and
automation state belong in tracked `docs/dev/project-management/`, which this
skill does not touch as long as `docs/dev/tmp` is a directory of its own. The
script follows a `docs/dev/tmp` link that stays inside the repo and treats
everything in the target as temporary, tracked files included. Never link
`docs/dev/tmp` to `docs/` or to a source directory. In a cloned repo, check
where such a link leads before you apply.

## Run

Dry-run first:

```bash
python3 ~/.agents/skills/purge-devtmp/scripts/purge_devtmp.py --all
```

`--all` scans Go-style checkouts under `~/git/src/` plus `~/.claude`.
Use `--repo <repo-root>` for explicit roots; a `docs/dev/tmp` path is also
accepted. The script refuses every other path.

A `docs/dev/tmp` that is a symlink leading out of its repo is an outward
store. This skill and brush skip an outward store and report
`refused-outward-store`, in `--all` and `--repo` runs alike, because a cloned
repo could otherwise aim the trash moves and the 30-day trash delete at any
directory you own. To use your own linked stores, list their exact real store
directories in `DEVTMP_OUTWARD_STORES`, separated by `:` (`;` on Windows). A
parent directory widens what any clone may link into:

```bash
export DEVTMP_OUTWARD_STORES="$HOME/scratch-stores/my-repo"
```

Only the user sets this variable. An agent that gets `refused-outward-store`
reports it and does not set the variable.

The store, its trash directories and its manifest must stay inside the store.
Three more refusals skip the whole store. `DEVTMP_OUTWARD_STORES` does not lift
them, and brush applies them too:

- `refused-repo-root-store`: `docs/dev/tmp` resolves to the repo root, to a
  directory that holds the repo, or into the repo's `.git`.
- `refused-outward-trash`: `.trash`, today's batch directory, `manifest.tsv`,
  or `manifest.tsv.tmp` resolves outside the store.
- `refused-unusable-trash`: one of those four paths is a link, also when it stays
  inside the store, or has the wrong type (a file where a directory belongs, or
  the reverse).

A store that cannot be read or written is reported as `failed` with the error,
the run continues with the next store, and the exit code is 1. Files moved
before the failure stay in the trash.

An agent that gets a refusal reports it with the path. It does not remove,
repair or replace the link: the user decides what the link was for.

Review the candidates, then apply:

```bash
python3 ~/.agents/skills/purge-devtmp/scripts/purge_devtmp.py --all --apply
```

Keep files and repository units whose relative path carries the number of a
PRD in backlog, wip, or hold, or an open spec. Look for `NNNNN-name/` under
`docs/dev/project-management/specs/` and `.kiro/specs/`. A spec stays open
until `tasks.md` has at least one checkbox and all boxes are checked.
If `.specflow.json` lists artifacts, each must also be approved.
Its `hold.status` overrides these checks. A spec marked `on_hold` stays open.
A spec marked `abandoned` is closed. Keep evidence if the state or tasks
cannot be read. While any spec is open, also keep unnumbered paths
under `docs/dev/tmp/specflow/`, where specs share proof runs.

A number only inside a unit's member path does not keep the unit.
The number counts only at the start of a path
part or after a character that is not a letter or digit in any script
(`00123-x`, `review-00123c1`). It does not count inside a word
(`file00123.conf`, `café00123.conf`) or at the start of a hex run of 20 or more
characters (a git object or pack hash).
Everything else older than seven days is moved to
`docs/dev/tmp/.trash/<date>/`. Nothing is directly unlinked. A directory that
holds a .git entry (a cloned or templated fixture) moves as one unit, so the
trash never has to recreate paths a sandbox refuses. Trash batches
older than 30 days are removed on later apply runs. Use
`--min-age-days`, `--age-days`, or `--empty-trash-days` to override the
defaults.

The manifest at `docs/dev/tmp/.trash/manifest.tsv` records date, rule,
original path, and trash path. brush appends to the same manifest. In the
rows both tools write, the original path is relative to the repo root and the
trash path is relative to `docs/dev/tmp`. Pruning may have removed the
original parent directory, for a trashed file or a trashed directory unit
alike. From the repo root, create it before moving the path back:

```bash
mkdir -p <original path's parent>
mv docs/dev/tmp/<trash path> <original path>
```

For an old Brush row, the third field is repo-relative and the fourth can
also be repo-relative. If the fourth starts with `docs/dev/tmp/.trash/`,
use it directly from the repo root.

For an old purge-devtmp row, the third field can be store-relative. A
`stale-temp` row whose third field lacks the `docs/dev/tmp/` prefix usually
needs that prefix added before restoring. Old purge rows can also contain
store-relative paths that already start with `docs/dev/tmp/`. If the source
tool or original location is unclear, check the intended path before moving.

A candidate path containing a tab or any line-break character (newline,
carriage return, and the other `str.splitlines` separators) is refused and left in place,
reported as `refused-unsafe-path` with the reason; it is never trashed.
When a trash batch is emptied, its manifest rows are removed along with it
(rows from any cleanup tool sharing that batch date). Rows for retained
batches, unparseable historical rows, and rows whose batch failed to delete
are preserved.

## Tests

```bash
python3 -m pytest ~/.agents/skills/purge-devtmp/scripts -q
```
