---
name: distil-memory
description: Use when promoting durable facts from Claude Code session transcripts into memory - scans transcripts for measured/verified claims, filters to genuine assistant prose, triages survivors with a cheap-tier judge, and reports what to promote.
---

# Distil Memory

Mine Claude Code session transcripts for facts worth promoting into memory.
Scans a window of transcripts for assistant-authored claims carrying a
measured/verified/confirmed/reproduced/proven marker, strips out anything
that isn't the model's own authored prose (tool calls, thinking, compaction
summaries, non-assistant turns), then asks a cheap-tier judge to separate
durable facts from transient confirmations (a passing test, a repeated "yes
it works"). What survives becomes a yield report naming what to review and
promote by hand, and behind `--distil` a set of typed, evidenced proposals a
human reviews. A separate approval stage can write a proposal, but only after
an explicit per-entry decision.

## Dependencies

- `claude-checkup:audit-sessions`'s `parser.py`
  (`~/.claude/plugins/cache/buvis-plugins/claude-checkup/*/skills/audit-sessions/scripts/parser.py`),
  minimum version `0.2.2`. `corpus.py`'s `resolve_parser()` dynamically
  imports the highest-versioned installed copy directly (not a package
  import); `assert_contract()` hard-fails below `0.2.2`, the release that
  fixed `d10ecb1`'s `promptSource=="sdk"` bug - older parsers over-count
  user prompts by roughly 41%. `funnel.py`'s `main()` exits non-zero on
  four failure paths, each printing to stderr: an absent or stale cache
  raises `StaleParserError`; a triage model-call failure (the `claude` CLI
  errors, is missing, or times out); a triage whose every reply was
  unclassified; and a report-write failure. There is no fallback for any
  of the four.
- `encode-incident`, pointed at rather than invoked. It owns `feedback`
  memories; this skill emits `project` memories only, and neither skill reads
  or rewrites the other's type. Nothing here depends on it being installed.

## Invocation

```bash
python3 ~/.agents/skills/distil-memory/scripts/funnel.py [--days N] [--all] [--project NAME] [--dry-run] [--distil] [--distil-limit N]
```

## Flags

- `--days N` (default `30`): only include transcripts whose latest activity
  is on or after `now - N days` (UTC). A transcript whose date can't be
  determined - `parse_session()` returns `None`, or `SessionData.latest` is
  `None` - is kept regardless, since there's no evidence to justify dropping
  it.
- `--all`: skip the date filter entirely; every transcript under
  `~/.claude/projects/` is read regardless of age. Overrides `--days`.
- `--project NAME`: restrict to project directories whose name ends with
  `-NAME` (Claude Code encodes the repo path into the directory name, so
  this matches on the trailing project segment).
- `--dry-run`: run selection and scanning only, skip the judge-triage stage.
  `survivors` renders as `n/a` in the yield report (it is also `n/a` after a
  triage model-call failure). Use this to preview `slices_matched`/`slices_kept`
  before spending judge calls.
- `--distil`: run the distil stage on the survivors (step 4). Ignored with
  `--dry-run`, since a dry run makes no model calls - the CLI prints a note to
  stderr saying so and continues.
- `--distil-limit N` (default `25`): cap how many survivors are distilled.
  `0` means no cap. A negative value is a usage error - argparse rejects it
  before the run starts. Triage is never capped: it makes one cheap-tier call
  per kept slice before this limit applies, so on a wide window the run's cost
  and wall time are dominated by triage (the first real run spent 315 triage
  calls, about 58 minutes, against 5 distil calls). Bound it with `--days` or
  `--project`, not with this flag.

## Pipeline

1. **Select** (`corpus.py:select_transcripts`): resolve the
   highest-versioned `claude-checkup` parser (see Dependencies), then list
   transcripts under `~/.claude/projects/` filtered by
   `--days`/`--all`/`--project`.
2. **Scan** (`funnel.py:scan`): one read pass per transcript. Counts every
   assistant-role text block carrying a raw marker hit (`measured`,
   `verified`, `confirmed`, `reproduced`, `proven`, case-insensitive,
   word-boundary) as one `slices_matched`, before filtering - a block with
   three markers still counts as one. Then applies
   `assistant_only` (drops non-assistant entries, `isMeta` entries,
   compaction summaries, non-text content blocks, and empty/whitespace
   text) and marker-matches what's left; survivors of both are
   `slices_kept`.
3. **Triage** (`funnel.py:triage`, skipped on `--dry-run`): a cheap-tier
   (`haiku`) judge classifies each kept slice as `transient` (verifies
   something already known or already working) or `durable` (a new fact
   worth remembering). Replies are matched after case and whitespace
   normalization. Fail-open: a reply that is neither label (empty output, an
   error string, prose) keeps the slice, counts it as `unclassified`, and
   prints a count-only warning to stderr. What's left is `survivors`. When
   every reply of a nonempty triage is unclassified, the judge answered
   nothing usable: the run skips the distil stage, still writes the report,
   and exits 1.
4. **Distil** (`funnel.py:_distil_and_publish`, runs only behind `--distil`):
   calls `distil.distil` at the `strong` tier to turn each surviving slice
   into either a complete memory file (a proposal, carrying the transcript
   path, line number and slice text it came from) or a discard naming why it
   was refused. Each proposal is then typed with `dedup.classify`, also
   `strong` tier: `new`, or `update <existing-name>` when the proposal
   restates a memory that already exists. Deduplication is two steps on
   purpose - `dedup.shortlist` narrows the field using MEMORY.md's recall
   cues, and only the shortlisted memory files are then read. Reading every
   memory file on every proposal is the cost this two-step avoids. Every
   judge call runs without tools, and every transcript-derived input (snippet
   or proposal text) goes in as untrusted JSON data on the prompt's final line.
5. **Report** (`funnel.py:render_yield`): prints the yield report and
   writes it to `docs/dev/project-management/audit-results/distil-memory-<UTC timestamp>.md`
   (`%Y%m%dT%H%M%SZ`). A rerun within the same second adds `-2`, `-3`, and
   so on, so no run overwrites an earlier report or proposals directory.

## Yield report

Ten counts, in order - five from stages 1-3, then five from the distil stage:

- `transcripts_read` - transcripts selected by step 1.
- `slices_matched` - assistant-role text blocks carrying a raw marker hit
  found in step 2, before `assistant_only` filtering (one per block, not
  one per marker).
- `slices_kept` - marker-matched slices that survived `assistant_only`
  filtering.
- `survivors` - slices that survived judge triage (`n/a` on `--dry-run` and
  also `n/a` after a triage model-call failure).
- `unclassified` - survivors kept only because the judge's reply was neither
  `transient` nor `durable` (`n/a` when triage did not run).
- `proposals` - complete memory files emitted by step 4.
- `discards` - slices the distiller refused, each with a reason.
- `new_vs_update` - the split of typed proposals, rendered `<new>/<update>`.
- `skipped_by_limit` - survivors the `--distil-limit` cap skipped.
- `dedup_errors` - proposals whose typing could not be verified (the memory
  plane or a shortlisted candidate could not be read). The proposal is kept,
  but its `new`/`update` verdict is not trustworthy.

All five distil lines render `n/a` when the distil stage did not run; a stage
that ran and yielded nothing reports `0`.

Written to `docs/dev/project-management/audit-results/distil-memory-<UTC timestamp>.md`. The
distil stage writes
`docs/dev/project-management/audit-results/distil-memory-<UTC timestamp>-proposals/` beside it,
sharing the run's one timestamp and suffix: one `<name>.md` per proposal (the complete
memory file) plus `proposals.json` and `discards.json`. That directory is
published atomically - a reader sees a complete directory or none at all,
never a partial one.

Review the survivors and proposals by hand. The five-stage pipeline stops at
typed, evidenced proposals. Use the approval stage below to decide whether to
write each one.

A triage that failed to classify anything - the judge call itself failed, or
every reply was unclassified - adds a `triage_error: <text>` line directly
after `unclassified`, and replaces the closing `How to proceed:` paragraph
with a failure note telling the reader the run holds no judged survivors and
to fix the error and rerun. `<text>` is folded onto one line, has the
operator's home directory masked as `~`, and is cut to 500 characters. A
report with neither marker is a dry run or a run whose triage answered.

## Approval walkthrough (stage 6)

This stage is invoked after a distil run has published a proposals directory.
There is no always-on hook; this stage is invoked, never triggered. No
automatic write anywhere: nothing reaches a memory directory without an
explicit per-entry decision.

Before the first sitting, add the published proposals to the durable queue:

```bash
python3 ~/.agents/skills/distil-memory/scripts/docket.py save --proposals-dir <proposals-dir> --queue "<queue-path>"
```

The driver derives `<queue-path>` as `<proposals-dir>`'s parent directory joined
with `distil-memory-queue.json`, matching `save`'s own default when no
`--queue` is given. `docket.py` does not compute this derivation itself once
the flag is passed explicitly - every example below passes the same derived
`<queue-path>`.

Then run this walkthrough in chat. Ask about one entry at a time, with no bulk
approval or rejection:

1. Start the sitting once. This resets the sitting's decision count, not the
   lifetime cursor:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py start --queue "<queue-path>"
   ```

2. Get the next undecided entry and keep the printed JSON as `entry.json`:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py next --queue "<queue-path>" > entry.json
   ```

   Empty output with exit 1 means either the queue is drained or this sitting
   has reached `docket.PER_RUN_CAP` (10). Stop and report. `next` enforces the
   cap itself, so do not count decisions in chat. A queue file that is
   unreadable produces exit 2 instead; stop and report that separately from
   a drained or capped queue.

3. Show `transcript`, `line_no`, and `evidence_text`, then show the proposed
   `file_text`. For an update, show `existing_text` beside `file_text`. When
   the entry's `dedup_error` is not null, show it too and say plainly that
   this proposal's new-versus-update verdict is not trustworthy. Ask for one
   decision: keep, edit, or drop.

4. For drop, record the decision and return to step 2:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py decide "<id>" dropped --queue "<queue-path>"
   ```

5. For keep with no edit, record the decision, derive the store path as
   `portable.local_path(entry["transcript"]).parent / "memory"`, then write
   the saved entry. Published transcript paths under the home read `~/...`;
   `local_path` expands that against this machine's home and takes a legacy
   absolute path as written, where a bare `Path(...)` would not expand `~`:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py decide "<id>" kept --queue "<queue-path>"
   python3 ~/.agents/skills/distil-memory/scripts/write.py write --store "<store-path>" < entry.json
   ```

   The driver computes `<store-path>` from the entry. Neither `docket.py` nor
   `write.py` computes it. `write.py` prints the memory file path, followed by
   the `MEMORY.md` pointer line or the literal `MEMORY.md: unchanged`.

   Recording `kept` is not the same as having published. The decision and the
   write are two separate steps, and only the write puts the memory file on
   disk. `decide` exits 1 for a refused decision or when the queue cannot be
   written (stderr: `cannot write the review queue <path>: <error>`), and 2 if
   the queue cannot be read; `write` exits 1. Both print the reason to stderr
   instead of raising, so a failure here is legible. If `write.py write` exits
   non-zero after the `kept` decision, fix the cause named on stderr first (a
   missing store directory, for example, is reported, never created; that is
   deliberate), then re-run the same `write.py write` command with the same
   `entry.json` the driver still holds from step 2. A re-run is safe: identical
   memory text and a current pointer are no-ops, and a missing or stale pointer
   is added or fixed once. The entry stays `kept` in the queue meanwhile, and
   `next` skips decided entries. A bare `decide "<id>" kept` on a kept entry is
   refused, and so is a change from `kept` to `dropped`. The same recovery
   applies to step 6's edit path, after its `decide ... kept --file ...` call.

   A keep whose write fails with "already exists" means a different memory
   already holds that name. Rename the proposal through the edit path (step 6):
   re-emit the file with a new `name` in its frontmatter, save it as
   `<edited-file-path>`, then record the rename:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py decide "<id>" kept --name "<new-name>" --file "<edited-file-path>" --queue "<queue-path>"
   ```

   This is a recovery edit. `decide` accepts it on an already-kept entry: it
   replaces the entry's name and `file_text` and moves no counter. `--name`
   without `--file` is refused, so the entry's name cannot drift from the
   name in its file. Set `name`
   and `file_text` in `entry.json` to the same values, then re-run
   `write.py write`.

6. For edit, use `funnel.judge(prompt, "strong")`, the skill's one model-call
   route, to re-emit the whole memory file with the requested change. Validate
   that whole file with `proposal.validate_distil_output(proposal, index_has_names)`
   before replacing the queued `file_text`:

   - Build `proposal` from the queue entry and the re-emitted text: an
     `Evidence(transcript=entry["transcript"], line_no=entry["line_no"],
     text=entry["evidence_text"])`, then a `Proposal` with `file_text` set to
     the freshly re-emitted text, `evidence` set to that `Evidence`, and
     `kind`, `existing_text`, and `dedup_error` carried over unchanged from the
     queue entry.
   - Derive `index_has_names` for the same `<store-path>` used in step 5:

     ```python
     index_has_names = bool(dedup.parse_index(dedup.read_index(Path("<store-path>"))))
     ```

     Guessing `True` against a store with an empty index wrongly rejects a
     linkless edit; guessing `False` skips the link rule entirely.

   If validation fails, report the failure, write nothing,
   and leave the proposal as it was: undecided, or still `kept` for a step 5
   recovery edit. A re-emitted file failing the frontmatter contract is not
   written, and the queue entry does not change.

   After validation succeeds, replace `file_text` in the driver's saved
   `entry.json`, save the same text as `<edited-file-path>`, then run:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py decide "<id>" kept --file "<edited-file-path>" --queue "<queue-path>"
   python3 ~/.agents/skills/distil-memory/scripts/write.py write --store "<store-path>" < entry.json
   ```

   Derive `<store-path>` with the same expression from step 5. The `--file`
   value replaces the queue entry's `file_text`; the refreshed `entry.json`
   gives that same replacement to `write.py`. This `decide` works for an
   undecided entry and, for a recovery edit (step 5), for an already-kept one.
   Return to step 2 after any completed decision.

7. When `next` exits 1 (drained or capped), check what is still unpublished,
   then write a sitting report under
   `docs/dev/project-management/audit-results/`. A `next` that produces exit 2 means the queue
   file is unreadable; stop and report the failure instead of writing a
   sitting report.

   Before the sitting report, for each distinct `<store-path>` among the
   queue's kept entries (derive each with the step 5 expression), run:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py unpublished --store "<store-path>" --queue "<queue-path>"
   ```

   - Exit 0 with no output: nothing in that store is unpublished.
   - Exit 1 with ids on stdout (one per line, in queue order): those kept
     entries are not fully published. `unpublished` prints ids only, so
     work out the reason with the writer's own rules, never by hand
     (`entry` is the kept queue entry):

     ```python
     stem, _ = write._target_stem(entry)
     target = Path("<store-path>") / f"{stem}.md"
     description = proposal.parse_frontmatter(entry["file_text"])["description"]
     indexes, current = write._pointer_state(write._index_lines(Path("<store-path>") / "MEMORY.md"), stem, description)
     ```

     The reason is the first that holds: `target` is missing; its text
     differs from the entry's `file_text`; `indexes` is empty (no pointer);
     `indexes` has more than one line (duplicate pointers); otherwise the
     one pointer carries a stale description. Any of these calls raising
     means the entry or the store is malformed; report that as the reason.
     Show the user each listed entry: its id, its target name, and that reason.
     Ask, per entry, whether to publish it now. A memory the user
     deleted or hand-edited on purpose is declined, not restored. For each
     confirmed id, rebuild `entry.json` from that queue entry:

     ```python
     json.dumps(next(e for e in json.loads(Path("<queue-path>").read_text())["entries"] if e["id"] == "<id>" and e["decision"] == "kept"))
     ```

     The `decision` filter matters: `save` re-adds an id dropped under an
     older rubric, so a dropped and a kept entry can share one id. Show the
     user that same kept entry, then run the write and record its result:

     ```bash
     python3 ~/.agents/skills/distil-memory/scripts/write.py write --store "<store-path>" < entry.json
     ```

     Attempt every confirmed id once per pass, then re-run `unpublished`.
     Stop when it exits 0, or when a pass publishes nothing new (the confirmed
     ids it lists are the same set as the previous pass). List every
     confirmed id still printed, with its write's stderr, in the report.
   - Exit 1 with empty stdout: the store check failed, and stderr names it
     (`cannot check the store <store>: <error>`). Report it.
   - Exit 2: the queue is unreadable. Report it and write no sitting report.

   In the sitting report, include counts of kept without edit, edited, and
   dropped entries, the lifetime cursor printed by:

   ```bash
   python3 ~/.agents/skills/distil-memory/scripts/docket.py cursor --queue "<queue-path>"
   ```

   Also include every path written. List the entries the user declined to
   publish apart from the failed writes, so the sitting cannot end silently
   having lost one. Compare the cursor with the total entry count in
   `<queue-path>` to distinguish a drained queue from a sitting that stopped
   at the cap. End with this verbatim block:

   ```text
   How to proceed: this report was also written to docs/dev/project-management/audit-results/. Review the survivors and promote durable facts into memory.
   ```

## Out of scope

- **Corrections as a second signal.** The measured yield is thin - 11 raw
  matches across 8 files - and no detector, criterion or funnel stage is
  specified for them.
- **Cross-project routing.** A fact established about repo B during a session
  in repo A is proposed into repo A's memory. Having the model guess the
  target repo is the same class of mistake as the encoder bug that was
  retired.
