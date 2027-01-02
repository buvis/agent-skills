# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **follow-up**: prefer parallel worktrees for independent implementations, with a plan on each branch and one merge wait per branch in the parent plan.
- **name-files**: preview, apply and verify music filenames by folder.

- **agent-skills**: use shared host model settings for Codex, Claude, Gemini on Copilot and Autopilot dispatch. Codex also accepts an explicit effort on fresh and resumed calls.

- **close**: review every request and follow-up, answer what was missed and what could improve, then report session closure and worktree cleanup separately.
- **close**: request a prompt Herdr review after a safe end-of-step check.
- **close**: a standalone close command can request closure of the current Herdr tab while it is in view.
- **close**: request Herdr closure for a local Kiro V3 conversation when its live session can be verified.

### Changed

- **lazy**: a long instruction document is now read and run by the agent; the user gets only the steps left, one per message (at most five for screen navigation), with terminal commands in place of click paths.
- **backup-cricut-projects**: set Python 3.11 as the minimum supported version.
- **catchup-herdr-gallery**: set Python 3.11 as the minimum supported version.
- **convert-to-icon**: set Python 3.11 as the minimum supported version.
- **copy-rich-text**: set Python 3.11 as the minimum supported version.
- **design-cricut**: set Python 3.11 as the minimum supported version.
- **purge-devtmp**: set Python 3.11 as the minimum supported version.
- **structure-git-repo**: set Python 3.11 as the minimum supported version.
- **python**: set Python 3.11 as the minimum supported version.
- **use-qwen**: a template build checks archive links against one link index and one directory set per archive, so its cost grows with members plus links instead of members times links.

### Fixed

- **design-cricut**: find the correct public or private project folder, deliver files directly and check the design without a test cut. Include metric sizes, full steps, layer settings, pen colours and Attach sets in the README and reply.
- **close**: allow a finished session to close when a verified later step owns delivery of all local commits, including runner ticks. A CI check alone cannot take over a push.
- **close**: keep sessions open for unanswered choices and recover them in follow-up even when the report omitted them.
- **close**: record follow-ups before closing and let sessions finish when a later plan step owns the push, CI or follow-up PRD.
- **drive-autopilot**: skip exhausted routes across sessions and check local holds before Claude, Codex and Copilot helper calls.

- **use-qwen**: `--approved-only` now rejects Qwen4-35B UD-Q4_K_XL after its failed qualification. Manual use remains available.
- **publish-confluence-docs**: importing a Confluence page keeps code blocks, link text and the text after a panel; panels become quotes, images become `[Image: name]` placeholders, pipes in table cells are escaped, and macro settings no longer show as text.
- **convert-to-icon**: run shaded icon tracing on Python 3.14 and 3.15.
- **follow-up**: a wait that only a person can check gets instructions (`Wait check: ask: <instructions>`), so the Plan panel shows what to do and takes the answer. The skill no longer writes `Wait check: false`, which `plan.mjs` now refuses.
- **skills**: a question of `follow-up`, `lazy`, `review-design-doc`, `review-discovery-doc` or `review-prd-backlog` shows Good, Bad and Ugly on separate lines in the picker, not as one line with broken characters.
- **use-qwen**: template extraction refuses a symlink that lands in `.git` (any case, NTFS trailing dots or spaces, `git~1`), and `contained()` refuses any path that lands there, so an eval task's oracle overlay can no longer plant a git hook that runs on the next commit.
- **use-qwen**: an eval task's oracle overlay refuses an oracle path that is a directory in the clone, and names that a disk merges by full case folding (`ß` and `ss`, `ſ` and `s`) count as one name, so neither route can plant a git hook or overwrite a file outside the clone; the refusal also judges the path the disk really opens, so a climb after a link spelled in another case cannot escape it.
- **debrief-meeting**: `build.py` refuses a `transcript.json` whose `turns` is not a list of turns with an integer `i` and a string `text`, and a `transcript.json` or `extract.json` that is not UTF-8, with a one-line error and exit 1, instead of a traceback or an empty-looking page.
- **debrief-meeting**: `parse.py` refuses a DOCX whose `word/document.xml` unpacks to more than 200 MB, with a one-line error and exit 1, instead of inflating it into memory.
- **debrief-meeting**: when spellings of one speaker merge, the debrief names them by the fullest form (`Rivera, Alex` shows as Alex Rivera), not by an initial such as `A. Rivera`, when both forms occur equally often.
- **debrief-meeting**: the cleanup list names each speaker label that was replaced by another name (`Merged speaker A. Rivera into Alex Rivera`), instead of naming the kept name twice or leaving a label out.
- **debrief-meeting**: Teams transcripts exported to Word are read with their speakers, times and line breaks; before, the whole meeting became one block of text by `Unknown`.
- **debrief-meeting**: Webex VTT transcripts show their speakers, which Webex writes on the line above the time.
- **debrief-meeting**: two people with crossed initials (`J. Smith`, `S. Jones`) stay two speakers, and an initial such as `A. Rivera` no longer joins Alex Rivera and Anna Rivera into one.
- **debrief-meeting**: a role such as `(Guest)` after an initial no longer makes the initial win over the full name.
- **debrief-meeting**: a timecode lands near its words when one person talks for a long time, because a long speech is cut into turns of about a minute.
- **debrief-meeting**: escaped characters in DOCX, VTT and SRT files read as typed (`R&D`, not `R&amp;D`).
- **debrief-meeting**: UTF-16 transcripts and UTF-8 files with a byte order mark keep their first speaker; text in an older encoding is refused with a one-line error instead of showing broken names.
- **debrief-meeting**: a damaged or password-protected DOCX is refused with a one-line error instead of a traceback.
- **debrief-meeting**: `transcript.json` is written as UTF-8 on every system, so `build.py` can read names with accents on Windows.
- **debrief-meeting**: a new debrief no longer opens with the ticks of an earlier meeting that had the same title. Ticks now belong to the transcript, so ticks made before this version are empty in a rebuilt page.
- **debrief-meeting**: `build.py` refuses an `extract.json` value that the page cannot show, with one line that names it (`actions[2].t`), and warns about unknown keys at every level; before, the page broke or left the item out without a word.
- **debrief-meeting**: a build that fails keeps the `debrief.html` that exists.
- **debrief-meeting**: an owner that is only a guess is marked "unsure" in the actions table and in the Markdown and CSV copies (new last CSV column `assignee_confidence`), and the spoken due date shows below the exact one.
- **debrief-meeting**: an empty text in `extract.json` reads as "no data", so an empty due date shows the spoken one, and a missing on-topic ratio no longer reads as 0%.
- **debrief-meeting**: questions that the meeting answered are listed on the Brief tab with their answers.
- **debrief-meeting**: the topic notes also show for a transcript without timecodes.
- **debrief-meeting**: the timeline has one row each for decisions, actions, questions and risks, so an action no longer covers the decision of the same moment, and a screen reader reads out each mark.
- **debrief-meeting**: speaker names, headings, side text and labels have a readable contrast.
- **debrief-meeting**: items that share an id no longer stop the Actions, Decisions or Timeline tab from opening.
- **publish-confluence-docs**: a token with a line break is refused before any request and is no longer printed, whitespace around the token and the base URL is ignored, and a base URL without `http://` or `https://` is named as the cause.
- **publish-confluence-docs**: an attachment listing, a page read or a page update that gets no answer ends after 30 seconds instead of waiting forever; a cut-short or malformed answer, or a listed attachment without a title or an id, gives one `ERROR:` line instead of a traceback; and an attachment listing that repeats the same page ends with an error instead of running forever.
- **publish-confluence-docs**: when a page update fails, the error says that the update may have been applied, so check the page before a second run; the error for a page answer without a title now names `title`.
- **publish-confluence-docs**: `confluence_to_md.py`, `docx_to_md.py` and `pdf_to_md.py` print one `ERROR:` line that names the input, and exit 1, when the input cannot be read or converted or the output cannot be written, such as into a missing folder; before, they ended with a traceback.
- **publish-confluence-docs**: `confluence_to_md.py`, `docx_to_md.py` and `pdf_to_md.py` keep an existing output file when a page title, a file name or piped input holds a byte that is not valid UTF-8; before, the file was left empty.
- **purge-devtmp**: keep temporary files linked to open or held specs and shared specflow evidence while any spec is open.

## [0.3.0] - 2026-12-27

### Security

- **debrief-meeting**: document the withdrawal of GHSA-fc5q-39xc-vjpf and verify the existing locked build; no dependency change is required for this advisory.

### Added

- **brush**: reports repo corruption (`git fsck`), merged branches on `origin`, tags missing or different on `origin`, and gitleaks history findings, as manual report items; a failed fsck blocks branch and worktree deletion.
- **drive-autopilot**: run or resume one PRD from another agent with the installed Autopilot runtime, isolated reviews and shared state.
- **follow-up**: new skill. Processes the follow-up items of a final report: it does what can be done now, asks each decision one at a time with options and a recommendation, writes a backlog PRD with a `Scope:` line for the rest, and records every open item in the worktree plan, so that no item is lost or duplicated.
- **follow-up**: the labels of the worktree plan read in order (1, 2, 3); the skill never writes or leaves a suffixed label such as `4a`.
- **follow-up**: each run re-assesses the whole worktree plan against what the session found. It finishes the steps that are done or obsolete, corrects stale details and notes, moves a step that stands in the wrong place, and reports each change with its reason.
- **follow-up**: a plan step that waits says what it waits for and holds a `Wait check:` command that tells if the wait is over. The skill writes the two parts together, and each run runs the checks: it ends a wait that is over, corrects the rest, and reports what each check says.
- **handoff-session**: the hand-off revises the waits of the worktree plan and puts each wait that still holds in the prompt, with its check.
- **sync-plan-issue**: a waiting step of the worktree plan keeps its `(waiting for ...)` words in the issue.
- **backup-cricut-projects**: new skill. Copies the Cricut Design Space projects that are saved for offline use to a private repository and lists them. It marks a project as public-eligible only when every layer comes from the user's own uploads and it has no text. Its `compare` command checks a saved project against its SVG source: layer names, operations, hidden layers, Attach, mirror, the place and size of each layer, and the total size.
- **design-cricut**: a design with pen or score layers always comes with the Design Space steps to set each layer's operation and pen, and a list of what each layer draws.
- **design-cricut**: every design gets an instructions file in its output folder with a table of layers, operations and colours, and the reply repeats the layer colours after each layer change. The steps are written for a beginner and include Attach and the mat check.
- **design-cricut**: the Design Space handoff points at the `compare` command of `backup-cricut-projects` for the saved-project check.
- **catchup-herdr-gallery**: new skill. Checks the herdr.dev mod gallery against a Herdr setup and asks only about mods that fit. Every mod seen gets a verdict in `gallery-ledger.jsonl` in the Herdr home, so a decided mod is not asked about again; a skipped mod returns only after strong star growth, a deferred one on its date.
- **use-herdr**: new skill grounded in Herdr's installed guide and CLI manuals, with worktree spaces, terminal routing, customization checks, and observed tab-versus-space behavior.
- **create-adr**, **build-mcp-server**, **explore-abap-solution**, **document-abap-solution**, **review-abap-solution-documentation**, **write-abap-specs**, **publish-confluence-docs**: seven new skills. Fixtures use neutral `ZEXAMPLE_*` names; SAP, Jira, and Confluence access is caller-supplied.
- **copy-rich-text**: new skill. Copies Markdown or HTML to the macOS clipboard as rich text (HTML plus an RTF fallback) so links, lists, images, tables, and Teams-native code blocks survive a paste into Microsoft Teams or Outlook. Set `JIRA_BASE_URL` to auto-link bare issue keys.
- **manage-bim**: new skill. Entry point for any BIM vault task: it has the agent read `bim --skill` (CLI and vault conventions) and adds the note-taking judgement bim cannot make (copy or extraction, article detection, message links, template choice) before creating the note with `bim create --json`. Vault content (notes, inbox, tags, search results) reaches the session only when the user asked for that read or approved it. Requires buvis-gems 0.20.0 or newer.
- **sweep-fix**: `sweep.py` accepts `--deadline N` (default 300), a wall-clock budget in seconds for the whole sweep. A repo whose scan has not finished when the budget runs out is reported rather than waited for, and the report's `Partial: N repos not scanned (sweep deadline expired)` line means the sweep is incomplete and the pattern may still have hits in those repos.
- **use-qwen**: an eval task's `spec.json` may set `candidate_cmd`, a non-empty list of non-empty shell command segments that runs a candidate. An absent key means none; a malformed value fails the spec load naming the key.
- **use-qwen**: an eval task's `spec.json` may list `behaviors`, each a kebab-case `id`, the `text` it comes from, and a `mutants/<name>.patch` that breaks it.
- **use-qwen**: `vet` runs a `side_effects` check: a task whose test command (or `candidate_cmd`) changes a tracked or new file outside the writable and oracle paths, or times out, is not ready.
- **use-qwen**: `vet` runs a `coverage` check: each listed behavior's mutant must make the oracle fail, and a task with no behaviors or a surviving mutant is not ready. A mutant that does not apply, or whose file is missing, counts as surviving.
- **use-qwen**: `run` refuses a task vetted before the `side_effects` and `coverage` checks (re-vet it), and the report shows a `side_effects` and a `coverage` line per task.
- **use-qwen**: `vetting.json` records gain `side_effects` and `coverage` keys; a record vetted before them still validates.
- **design-cricut**: create and check true-size Maker 5 cut, pen, and score designs, measure exported SVG geometry, and generate a cardstock test coupon.
- **lazy**: new skill. Three gates stand before a question, a hand-off and a follow-up item. The user decides only what is irreversible or changes direction, gets a step only when the agent cannot do it, and an item gets work only when it is real and its harm is larger than the work. `/lazy` sweeps the open questions, steps and follow-ups of a session, decides and does what it can, and reports the short list that is left.
- **lazy**: `/lazy` answers with one brief in place of a long final report. It gives the result, the steps that only the user can do (complete in themselves, in Simplified Technical English), the follow-ups that are tracked and need nothing from the user, whether the session can close, and the next step. The sweep runs `follow-up` first, so that each follow-up item is in the worktree plan, and a question shows `Good`, `Bad` and `Ugly` for each option.
- **survey**, **review-design-doc**: `run.py` and the `adversarial_signal_scan.py`, `claim_ladder_scan.py` and `section_weight_audit.py` scans print a one-line usage and exit 0 on `-h` or `--help`, instead of running the survey or failing with `error: not a file: --help`.

### Fixed

- **follow-up**, **review-design-doc**, **review-discovery-doc**, **review-prd-backlog**: each option of a decision question now shows bold `Good`, `Bad` and `Ugly` on separate lines.
- **purge-devtmp**, **brush**: a `docs/dev/tmp` that holds the repo or sits in its `.git` is refused as `refused-repo-root-store`, and a `.trash`, today's batch or manifest path that leads out of the store as `refused-outward-trash`; `DEVTMP_OUTWARD_STORES` lifts neither.
- **purge-devtmp**, **brush**: a `.trash`, today's batch or a manifest path that is a link inside its store, or has the wrong type, is refused as `refused-unusable-trash`; before, a cloned repo could use such a link to make purge-devtmp delete files in the run that trashed them, delete live scratch directories, or overwrite a live file.
- **purge-devtmp**: one store that cannot be read or written no longer stops an `--all` run; it is reported as `failed` and the exit code is 1.
- **purge-devtmp**: a trash batch named for a date that the system clock cannot represent, such as `0001-01-01`, is kept, instead of stopping the run with an `OverflowError` traceback.
- **purge-devtmp**, **brush**: a trash manifest or a file name that is not UTF-8 no longer crashes the run.
- **brush**: `trash_untracked.py` reads tracked file names as UTF-8 on Windows too, so a tracked file with an accented name keeps its protection.
- **purge-devtmp**: control characters in a link target or file name are escaped in the output, so a cloned repo cannot forge report lines.
- **brush**: a refused store reports the path that caused it.
- **brush**: judges a branch on `origin` as merged against `origin/<default>`, not the `origin/HEAD` target, and ignores `origin/HEAD` without a configured `origin`.
- **brush**: report commands name the full ref, so deleting a branch cannot delete a tag of the same spelling.
- **brush**: no longer lists the main checkout as a linked worktree on Windows.
- **brush**: reads worktree branch names that contain Unicode line separators in full.
- **brush**: `trash_untracked.py` moves nothing when git cannot list tracked files, and refuses a `--rule` with a tab or line break.
- **brush**, **purge-devtmp**: a later move no longer lands inside a directory trashed earlier the same day, which broke the restore.
- **brush**: protects the repo root and full Unicode case-folded names, rejects paths that would break the restore record, and preserves existing trash entries when a suffix is occupied.
- **brush**: keeps the default branch out of remote-delete suggestions when a tag shadows its name, ignores stale tracking refs without a configured `origin`, and reads branch and tag names containing pipes.
- **brush**: checks local branch and worktree ancestry against exact Git refs, even when tags share branch names or branch names contain slashes.
- **purge-devtmp**: preserves dangling links at trash destinations and avoids moving files through trashed links.
- **purge-devtmp**: `--all` now always reports a refused outward store link, whichever order its label and its owner's store sort in.
- **brush**: `trash_untracked.py` trashes a symlink itself, judged by its own age, instead of the file or directory it points to; a dangling link can now be trashed, and a link already in the trash is no longer replaced. Exact `.git`, `docs`, and `doc` paths are refused, and nested moves avoid trashed symlink parents.
- **brush**: `trash_untracked.py` folds case before its vetoes, so `DOCS/...`, `.GIT/...`, `SRC/keep.py` or `notes.MD` typed on a case-insensitive disk is refused instead of moving a project record, `.git` internals or a tracked file.
- **copy-rich-text**: Markdown that names an HTML tag in inline code, such as `` `<br>` ``, is converted as Markdown. Before, the whole file was pasted as raw source without escaping.
- **copy-rich-text**: with `JIRA_BASE_URL` set, an issue key in an image URL, alt text or another HTML attribute stays as it is and no longer breaks the tag.
- **copy-rich-text**: a link or image address may hold balanced parentheses, such as `.../wiki/Foo_(bar)`.
- **copy-rich-text**: a `|` in a list item, a heading or plain text stays text. Only a header line with a `|---|` line below it opens a table.
- **backup-cricut-projects**: one unreadable project no longer leaves an old `PROJECTS.md` beside newer files. `backup` writes the list with that project as `no: the project cannot be read`, names it and exits 2.
- **backup-cricut-projects**: every run without a result exits 2, so exit 1 from `compare` means only that the project differs from the file. An SVG with a width of zero is refused without a traceback.
- **backup-cricut-projects**: `compare` and the skill say that shapes are not compared, `PROJECTS.md` names each hidden layer, and `Changed` shows the time, so a second change on the same day is visible.
- **distil-memory**: a `--distil` run whose every model call failed exits 1 with an error, and a judge that fails without an error message is reported with its exit code.
- **use-qwen**: the eval harness makes its own commits without the user's commit signing, so `vet` no longer fails when the signing agent is locked, and a failed template seal shows git's own error.
- **drive-autopilot**: the skill names the command that abandons a PRD at the review cap for good, so that the next PRD can start.
- **review-abap-solution-documentation**: check_review.py answers -h and --help with its usage and exit 0, instead of failing with "not a directory: --help".
- **glean**: a ledger `git_dir` that leaves `$HOME` through `..` or a symlink is now refused as outside the supported home layout, the same as an absolute path outside `$HOME`.
- **glean**: when `$HOME` itself is a symlink, a `git_dir` given by its real path inside the home directory is now accepted, and a `git_dir` that is a symlink loop is refused as outside the supported home layout. A `git_dir` with an unknown `~user` exits 1 with a message instead of a traceback.
- **distil-memory**: a `funnel.py` run whose triage failed now says so in the saved report: a `triage_error:` line names the error, and a failure note replaces "How to proceed", so the file no longer reads like a dry run.
- **review-deps-prs**: when one repo's `gh pr list` fails, `list-dep-prs.sh` prints gh's own error on the line after "gh pr list failed for <repo>", and it reads repo names one per line, so a name is never split on spaces or expanded as a glob.
- **sweep-fix**: a rerun with `--out` outside `audit-results/` no longer counts its previous report as hits, and no longer aborts as a broken pattern when only that report holds the control term.
- **sweep-fix**: keep scanning other repositories when a hit path cannot be resolved and report path errors during the control check.
- **document-abap-solution**, **review-abap-solution-documentation**: check_run.py and check_trust.py answer -h and --help with their usage and exit 0, instead of failing with "not a directory: --help".
- **review-abap-solution-documentation**: check_trust.py on a directory with no documentation files prints `no documentation files found in <dir>` and exits 2, instead of reporting "No mechanical findings." and exiting 0.
- **use-qwen**: keep private provider URLs out of diagnostics and reject a project check that starts no program through `uv run`, such as `echo uv run pytest` or `uv run --help`.
- **use-sonnet**: `sonnet-run.sh -d DIR` without `-S` passes the prompt to claude again; it was read as one more directory.
- **publish-confluence-docs**: `confluence_attach.py` and `confluence_embed_images.py` refuse a redirect to another origin, so the Confluence token is no longer sent to another host, such as an SSO login page.
- **publish-confluence-docs**: on Python 3.10, a 308 redirect to another origin is refused with the message that names the target, not with a bare `HTTP Error 308`.
- **publish-confluence-docs**: `confluence_embed_images.py` prints a one-line error and exits 1, not a traceback, when Confluence answers with a login or proxy page, and refuses a page id that is not all ASCII digits before it sends any request.
- **publish-confluence-docs**: the Confluence, Word and PDF importers show help with `--help` and report missing input files and invalid arguments without a traceback.
- **publish-confluence-docs**: `md_to_confluence.py` and `md_to_docx.py` print usage for `--help` and a one-line error for a missing input file, instead of a traceback.
- **publish-confluence-docs**: `mermaid_to_png.py` names a second diagram under the same heading `<heading>_2.png` (then `_3`, ...), instead of overwriting the first.
- **publish-confluence-docs**: `confluence_attach.py` hands the Confluence token to curl on stdin, so it no longer shows in the process list during an upload. Uploads need curl 7.55 or newer.
- **publish-confluence-docs**: `confluence_attach.py` prints a one-line error and exits 1, not a traceback, when the attachment listing answers 200 with a login or proxy page instead of Confluence JSON.
- **publish-confluence-docs**: Confluence attachment uploads preserve parent directory components and handle commas and semicolons in file and directory names. The command rejects page IDs that contain anything other than ASCII digits.
- **drive-autopilot**: a named PRD starts after a finished batch. Before, the helper answered "batch drained" to every request once one batch had ended.
- **drive-autopilot**: the helper refuses an Autopilot release it was not tested with, reports pending custody as `custody_pending`, and no longer stops when aegis or warden updates.
- **drive-autopilot**: the skill says how to stamp the implementor by provider, where a Claude fallback must run, when to leave a build session, and how to replace the plugin-root placeholder.
- **drive-autopilot**: a finished or stalled PRD no longer blocks the next one, `resume` after a pause at the review cap leads to the resume or abandon choice, and a review file named `-review-01.md` counts.
- **follow-up**: when `plan.mjs done N` refuses a duplicate step number, use the intended step's line address, such as `done L52`.
- **follow-up**: an item that a plan step only notes is sorted and processed, not dropped as a duplicate. An item for a repository that the session cannot write to becomes a waiting step that holds the evidence and the proposed change.
- **follow-up**: a new plan step goes where it runs, before the step that needs it, and no longer at the end of the plan with the order written as text. Its line stays short: the reason, the command, the check and the order go in labelled details below it.
- **follow-up**: an item outside the scope of the plan gets no plan step. A PRD item still gets its backlog PRD. The report hands every other such item back with a file that holds the text of its step, for the user to place. A run no longer reports an out-of-scope step that the user decided to keep.
- **backup-cricut-projects**: the workflow tells the user to turn "Save for Offline" off and on again for a changed project, because a normal save does not update the offline copy. The `design-cricut` handoff says the same. The workflow also tells the user to keep Design Space open until the backup is done, because a close and open can drop the offline copies.
- **backup-cricut-projects**: the skill no longer names a copy back as the probable restore. A test showed that Design Space deletes a copied-back project that the Cricut cloud does not know. The skill now says that the backup is a record, and how to make a lost project again.
- **watch-ci**: the notify step runs `~/.claude/hooks/notify.py --send` when that hook exists, so the notification is signed and goes to the desktop or the phone by presence. The `NTFY_URL` and `NTFY_TOPIC` curl stays as the fallback.
- **copy-rich-text**: `copy_rich.py -h` and `--help` print the usage and exit, instead of copying the text `--help` to the clipboard.
- **copy-rich-text**: Markdown text, link URLs and image attributes are HTML-escaped, and only http, https and mailto links stay clickable; any other scheme is copied as plain text.
- **copy-rich-text**: a local image is embedded only when it is an image file in the directory of the `-f` input file or below it. Any other local path, and every local path in argument or stdin input, shows `[image not embedded: ...]` and prints a warning.
- **purge-devtmp**: a file named like `file00123.conf` or `café00123.conf` (with the accent composed or decomposed), or a git object or pack whose hash holds or starts with `00123`, no longer counts as linked to live PRD 00123, so it is trashed when old.
- **convert-to-icon**: a first run on a machine no longer fails with `module 'vtracer' has no attribute 'convert_image_to_svg_py'`. The script now requires vtracer below 1.0, because vtracer 1.0.0 replaced that function.
- **use-qwen**: a failed template build now removes empty directories it created, even when an intermediate directory is already gone.
- **use-qwen**: a template file executable only by group or other now lands non-executable on every Python, as `tarfile`'s data filter does.
- **use-qwen**: the eval harness now records the qwen provider URL in `run.json` and samples the server before and after dispatch in `server-samples.json`; the report marks server continuity `unverified` when the samples are missing, fail, or differ. `vet` now refuses a uv-project candidate that hides setup writes: it must run the tests through `uv run` with no bypass flag or variable, after a `uv sync` on the same clone.
- **use-qwen**: a template build refuses an executable file that needs an index mode change and has no matching tracked path.
- **use-qwen**: hashing or overlaying a list of files walks the tree once, and empty lists skip the walk.
- **use-qwen**: when the tar reader detects a truncated template archive, the build reports an unreadable archive and cleans up staging.
- **distil-memory**: `docket unpublished` identifies a non-directory store, reports store probe errors, and omits the unmatched-store warning when the queue has no kept entries.
- **glean**: a volatile ledger entry with an invalid `sha256`, including `null`, now fails with a message naming the ledger file.
- **sweep-fix**: cleanup checks that a timed-out search is still running before signaling its process group.
- **use-qwen**: a restarted pi run that ends without an answer of its own now fails the dispatch instead of returning the earlier run's answer.
- **elicit-requirements**: an intake item created in a worktree or on a feature branch no longer reuses a number another branch holds. The skill merges the default branch in first, scans every ref, commits the item on the default branch and merges it back.
- **create-prd**: a PRD created in a worktree or on a feature branch no longer reuses a number another branch holds. The skill merges the default branch in first, scans every ref, commits the PRD on the default branch and merges it back.
- **purge-devtmp**: manifest records are appended without newline translation, so on Windows a row no longer ends in `\r\n` and a later rewrite no longer keeps a stray `\r`.
- **sweep-fix**: pre-image exports reject paths that can escape the temporary directory on Windows and refuse temporary directories inside swept repos.
- **sweep-fix**: when the sweep deadline expires on Windows, in-flight searches are killed at once, so several stalled `taskkill` calls no longer each add their own 5-second wait before the sweep exits.
- **sweep-fix**: a zero-hit sweep whose control term is also absent now saves its report with an `Unverified: control term not found` line and exits 1 instead of 0.
- **sweep-fix**: a zero-hit sweep can now be verified and exit 0: `sweep.py --control-rev REV` runs the control check on the files the fix commit changed, as they were before it, instead of on the swept live tree where the bug is already gone.
- **sweep-fix**: the control-term search skips saved reports under `docs/dev/project-management/audit-results/`, so a rerun no longer finds the term in an earlier report and aborts as a broken pattern.
- **distil-memory**: judge calls run with no built-in tools and ignore inherited MCP servers, and triage sends each snippet as one JSON-encoded line marked as untrusted data; a `claude` CLI without `--tools` or `--strict-mcp-config` fails the run with its error.
- **distil-memory**: the distil and dedup prompts also send the snippet and the proposed memory text as one JSON-encoded line marked as untrusted data, so instructions inside a transcript reach the judge only as data.
- **use-codex**: inside an outer Seatbelt sandbox (run-agent), `codex-run.sh` runs codex without its own sandbox instead of failing every file read with `sandbox_apply: Operation not permitted`, and says so on stderr.
- **use-sonnet**: `sonnet-run.sh` loads the long-lived setup token from `~/.local/secrets/claude-setup-token` when `CLAUDE_CODE_OAUTH_TOKEN` is unset, so a nested `claude` no longer fails with "OAuth token revoked".
- **build-mcp-server**: generated projects declare their package and development dependencies, load `.env` explicitly, and are installed and tested by the optional integration suite.

- **publish-confluence-docs**: image placeholders preserve unrelated and nested macros, attachment names are XML-escaped, and uploads check curl failures using the platform's null device. CI runs the optional MCP and document conversion tests on Linux and Windows.
- **create-adr**: the template's outer fence preserves its nested diagram block.
- **publish-confluence-docs**: Mermaid rendering works with mermaid-cli 12, which removed `-w`; `--width` now sets the PNG's largest side (before scale). Node 22.13 or newer is required.

- **use-qwen**: use native separators in relative symlink targets; Windows links now remain readable through directory aliases without collapsing parent hops.
- **use-qwen**: reject Windows root-relative archive member names before creating links, preserving archive containment when the Windows and archive-validation fixes are combined.
- **braid**, **create-prd**, **distil-memory**, **glean**, **purge-devtmp**, **use-qwen**: handle Windows symlink spellings and directory links, citation paths, and byte-preserving writes; make Windows test fixtures use native paths and explicit line endings, including **sweep-fix** permission failures.
- **use-qwen**: `qwen-run.sh` exits nonzero when pi ends without a completed final answer (a length or error stop, a truncated stream, or compaction with no later answer) even if pi exited 0, and `run-eval.sh` dispatches each task once instead of retrying it on a tree the failed run may have edited.
- **use-qwen**: `qwen-run.sh` dispatches pi with `--no-extensions`, so the pi-llama extension's `[llama-cpp] failed to reach http://localhost:8080` warning no longer appears in dispatch output, where it read as a failed request on runs that succeeded.
- **use-sonnet**: support tool-free reviews and headless review continuation with `--tools` and `--resume-print`, while retaining explicit effort and permission defaults.
- **convert-to-icon**: `favicon.ico` now holds 16 to 256 px (the `.ico` maximum) instead of stopping at 48 px, so it stays sharp on high-density screens and where it is shown large.
- **use-qwen**: manual template extraction ignores archive directory modes like the data filter, types root and implicit-directory symlinks correctly, and translates seal failures to `TreeError` while removing staging.
- **use-qwen**: template archive extraction now fails closed: it refuses members that escape the destination, cross a link, collide by case, or use Windows-shaped paths, never runs an unfiltered `extractall`, and exposes the tree only after a staged, sealed extraction. Archive-domain names are judged as a name-merging host keys them (case and Unicode normalization form), so a member reaching a link under an alias of that link's own name is refused instead of writing outside the destination.
- **use-qwen**: template archive extraction now works on native Windows: symlinks get the right file or directory type, a member's executable bit survives the seal under `core.filemode=false`, and a refused extraction removes its read-only staging directory instead of leaving it behind. A seal with thousands of files or non-ASCII names keeps every executable bit, a template whose links use Windows separators clones, and a failed cleanup no longer hides the original build error.
- **use-qwen**: template archive extraction refuses a member under any `.git` path component (any case, NTFS trailing dots or spaces, `git~1`), so a crafted archive can no longer plant a `.git/config` (for example a `core.fsmonitor` command) or hook that survives `git init` into the sealed template and every clone.
- **use-qwen**: `contained()` also refuses a path that reaches a link through another case or Unicode spelling of its name on a name-merging host, and a failed template build keeps files another writer placed in a directory the build created.
- **use-qwen**: `qwen-run.sh` treats a pi run that restarts after an answer as incomplete until the restarted run reaches its own `agent_end`.
- **use-qwen**: `fresh_clone` now writes cloned symlink text with the host separator, so a cloned chain link whose text holds `/` (e.g. `alias/calc.py`) resolves on native Windows instead of failing with `OSError: [Errno 22]`.
- **purge-devtmp**: candidate paths containing a tab or line break are refused and reported as `refused-unsafe-path` instead of writing an unrestorable manifest row; emptying a trash batch now also removes its manifest rows (from either tool), preserving retained-batch and unparseable historical rows.
- **purge-devtmp**: restoration instructions now create the original parent directory before moving a trashed file or directory unit back, so restoring a unit whose parent was pruned no longer fails with `mv` exit 1.
- **brush**: the manifest's fourth column is now store-relative (`.trash/<date>/<rel>`, resolve from `docs/dev/tmp`), matching purge-devtmp, so one base restores rows from either tool.
- **brush**: `trash_untracked.py` reads an absolute path literally instead of stripping its leading `/`, so an absolute path inside the repo works and one outside is refused as `outside repo` rather than re-rooted onto a repo file of the same spelling.
- **brush**: `trash_untracked.py` JSON output now carries a top-level `applied` flag (`false` for a preview, `true` for `--apply`), so a consumer reading stdout alone no longer mistakes a preview's `moved` list for files that moved.
- **purge-devtmp**: symlinks to directories inside `docs/dev/tmp` are now counted, previewed, and trashed as link objects judged by their own age; the walk still never enters the target, which stays untouched.
- **sweep-fix**: `sweep.py` terminates every search process tree (and its descendants) still running when the `--deadline` expires, instead of merely stopping to wait for it; the deadline now also bounds the final control-verification check, so an expired zero-hit sweep refuses as unverified (`sweep unverified: ...` on stderr, exit 1, no report written) instead of running an unbounded fresh verification.
- **review-deps-prs**: the discovery script now reports each repo whose PR lookup failed on stderr and exits 2, so a partial or empty scan is not mistaken for a clean one.
- **create-prd**: `ground_prd.py` exits 2 with a clear message for an invalid `--root` or unreadable input; relative PRD paths are excluded relative to cwd.
- **create-prd**: `ground_prd.py` accepts a bold `New symbols:` line, finds names that exist only in a hidden directory such as `.github`, and lets `(unverified library claim)` waive an external name that the repo does not hold, instead of blocking the save.
- **review-prd-backlog**: `check_links.py` no longer misreads UUID/dispatch-id fragments, quoted prior-run diagnostics, or backtick-wrapped `[[...]]` syntax examples and fenced "observed evidence" transcripts as dangling PRD or memory references.
- **review-prd-backlog**: `check_links.py` scans a repository's home auto-memory files only when the root resolves to `~/.claude`, so broken references in external memory files no longer fail a clean repository check.
- **use-qwen**: `render` refuses a `run.json` with a missing or mistyped task field, `config`, `versions`, `server` block or engine id with a one-line message instead of a Python traceback.
- **glean**: `scan` no longer crashes when the host denies `stat` or `lstat` on an untracked dotfile (seen in an agent sandbox on `~/.python_history`); the file is listed as a candidate with an `unreadable` hint.
- **glean**: directories over `MAX_DIR_FILES` now get a count+latest-mtime fallback fingerprint (`count_mtime`) instead of no fingerprint at all, so a skip/machine ledger decision on a large skipped directory stops resurfacing forever once it crosses the cap.
- **debrief-meeting**: the People tab describes a single-speaker meeting with that speaker's real word share and marks spread as not applicable, instead of claiming two loudest voices and a spread score of 0.
- **glean**: a hand-edited ledger with the wrong shape (a list root, a non-object entry, a missing or invalid `decided` date, a non-string `git_dir` or `link_roots` element, a `git_dir` outside `$HOME`) now exits 1 with a message naming the file and field, instead of a traceback.
- **glean**: a ledger entry whose `verdict` is a list or object exits 1 with a message naming the ledger file instead of an unhashable-type traceback, and verdict and fingerprint errors name the ledger file.
- **glean**: `scan` and `check-staged` label a hard secret hit by fixed category (`HARD:private-key`, `HARD:github-token`, `HARD:sk-key`, `HARD:aws-access-key`, `HARD:slack-token`) instead of the first four matched characters, which for an `sk-` key included one secret character. Because the keywords change, an existing ledger entry may resurface once; no ledger migration runs.
- **survey**: a layer with no naming samples (all three counts zero) now shows `unknown` in the brief instead of claiming camelCase.
- **distil-memory**: a transcript with non-object JSON lines or invalid UTF-8 no longer aborts the whole `funnel.py` scan; the damage is skipped with a stderr warning naming the file, and entries holding a raw U+2028, U+2029 or U+0085 inside a string are no longer dropped.
- **distil-memory**: `docket.py unpublished` warns on stderr when the `--store` directory does not exist, even when it still lists unpublished ids, and when no kept queue entry belongs to that store, so a mistyped store no longer reads as fully published.
- **distil-memory**: `write.py` refuses an absent `--store` with `store directory does not exist: <store>` instead of naming a temporary file, and creates nothing.
- **distil-memory**: judge replies that are neither `transient` nor `durable` (empty output, an error string) are counted as `unclassified` in the yield report with a stderr warning; a run where every reply is unclassified skips the distil stage, writes its report, and exits 1.
- **distil-memory**: `funnel.py` runs within the same second no longer overwrite each other's report; a taken name gets a `-2`, `-3`, ... suffix shared by the report and its proposals directory.
- **distil-memory**: proposal and discard manifests record a transcript under the home as `~/...`, and the yield report names its proposals directory repository-relative, so published artefacts no longer carry the operator's home path; `docket.py` reads both the new and the older absolute records for queue deduplication and store matching.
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

### Changed

- **purge-devtmp**: manifest rows now record the original path relative to the repo root (`docs/dev/tmp/<path>`), like brush rows, so one restore command works for rows from either tool; SKILL.md explains how to read older rows.
- **run-agoge** (documentation copy): every finding in the JSON sidecar carries `lanes`, the lanes merged into it, and the contract says `agoge-gym`'s scorer matches the finding's `title`. The gym notes point at the arm `bin/arm` prints, outside the gym, and say to copy a run's report out before re-arming. Mirrors the agoge plugin.
- **run-agoge** (documentation copy): synced to agoge 0.3.1. Runs snapshot the target before and after the lanes and fail on any change, lanes follow a scratch contract, the report and sidecar carry the target's integrity, and emitted PRDs take create-prd's minimal shape.
- **sweep-fix**: `sweep.py` scans every gita-registered repo in parallel instead of one at a time, bounded by the `--deadline` above (default 300s).
- **debrief-meeting**: `assets/template.html` is rebuilt with current releases of svelte, vite and their plugins.
- **debrief-meeting**: speaker matching in `parse.py` compares a new label only with groups that share its initials, so transcripts with thousands of distinct speaker labels no longer take quadratic time; the resulting speaker names and merges are unchanged.
- **debrief-meeting**: CI now fails when `assets/template.html` differs from a fresh `npm run build`, and Renovate groups the app's dependency bumps into one PR.
- **purge-devtmp**: a `docs/dev/tmp` symlink that leads out of its repo is skipped and reported as `refused-outward-store`, in `--all` and `--repo` runs alike, unless `DEVTMP_OUTWARD_STORES` names its target; before, a cloned repo could use that link to aim the 30-day trash delete at any directory you own.
- **brush**: `trash_untracked.py` refuses every path with `refused-outward-store` when `docs/dev/tmp` leads out of the repo, unless `DEVTMP_OUTWARD_STORES` names its target.
- **follow-up**: an item must be worth work before it gets a step or a PRD. A failure that nobody saw, a cosmetic point and a low finding are dropped with the reason `not worth the work`; an offer is tested like an item. A decision goes to the user only when it is irreversible or changes direction: the skill makes all other choices, also on the `Decide:` and waiting steps that the plan already has, and reports each with how to undo it. A step waits for the user only after the skill tried it, and the report then names it as a required action of the user. A plan without a `Scope:` line gets one from the purpose of its branch, without a question.
- **review-discovery-doc**, **review-design-doc**, **review-prd-backlog**: the reviewer resolves a finding itself with the recommended option and records the choice in the document or the report. It asks the user only about a finding that changes direction: what gets built, a number that the user owns, a one-way door, a waived blocker. A review no longer raises a "what if one day" point, and it prefers the smallest edit that removes the defect. In an unattended session it asks nothing and writes each finding of the user into the document or the report. `walk` in the arguments brings back the question for every finding.
- **handoff-session**: the prompt goes to the clipboard without a question. "Needs the user" holds only what no agent can decide or do: the session makes a reversible decision itself and records it.
- **create-prd**: a source that states the problem, the scope and the check needs no discovery document and no "skip" from the user. When a part is missing, the skill asks for it or runs `elicit-requirements` itself. A point that the evidence settles is resolved without a question, and the guess-density gate chooses its route (read, spike or ask) without a question.
- **use-herdr**: when the work of an agent reaches a step of the plan or of a workflow that needs a fresh session, the agent starts that one session in a tab, with the launcher of the user.

### Removed

- **braid**: the bundled agent-skills-braid package; install braid from buvis-gems and list sources in ~/.config/buvis/buvis-braid.yaml
  - Upgrading from 0.2.0: after you pull, the old `braid` fails with `ModuleNotFoundError: No module named 'agent_skills_braid.cli'`, and `uv tool install buvis-gems` fails with `Executable already exists: braid`. Run `uv tool uninstall agent-skills-braid` first, then `uv tool install buvis-gems`.
  - Move every source path from the files in `~/.config/agent-skills/sources.d/` (or `$AGENT_SKILLS_CONFIG/sources.d/`) to the `sources:` list in `~/.config/buvis/buvis-braid.yaml`. Add the path of this checkout too: 0.2.0 used it without an entry. Machine-only sources go in `~/.local/.config/buvis/buvis-braid.yaml` under `sources+:`; a plain `sources:` there replaces the shared list, and `braid` then removes the shared skills. Add the path of a `.braidignore` from the old config directory under `policies:` in `~/.config/buvis/buvis-braid.yaml`, or under `policies+:` in the machine-only file.
  - The new braid has no `--config-root` and does not read `AGENT_SKILLS_CONFIG`. The 0.2.0 variables `AGENTS_ROOT`, `CLAUDE_ROOT` and `KIRO_ROOT` are renamed; `braid --help` names the variables it reads. Run `braid --check` to confirm the move.

## [0.2.0] - 2026-10-25

### Changed

- **brush**: `trash_untracked.py` previews by default; pass `--apply` to move files to `.trash` and write the manifest row.
- **survey**: `_survey` now reads each sampled file from disk once and reuses that text for symbol extraction and the error-style scan, instead of reading it up to three times per run; the brief trimmer replaced its quadratic pop loop with a binary search, bounded at a logarithmic number of calls. Output is unchanged.

### Fixed

- **review-deps-prs**: the discovery script now walks every repo the token can reach, including organization repos, instead of the account's own repos only, and recognizes bot authors that `gh` reports as `app/renovate` or `app/dependabot`.
- **glean**: `scan` no longer offers a nested `.local/` directory (for example `.config/.local/`) as a tracking candidate when git lists it collapsed; the builtin never verdict covers it.
- **purge-devtmp**: a temp directory holding a nested `.git` moves to trash as one unit, so the purge no longer dies under a sandbox that refuses to create `.git/hooks`, and the loop's drain-time purge completes.
- **purge-devtmp**: `--apply --empty-trash-days 0` no longer deletes the batch the same run just trashed; `empty_old_trash` keeps a named batch regardless of age.

## [0.1.0] - 2026-10-18

### Added

- **elicit-requirements**: writes the discovery document into an intake item (`intake/new/NNNNN-slug/discovery.md`), creating `idea.md` from the input when the item is new and reusing an existing item's number and `qa-log.md` answers; the sequence scan counts intake directories and the next-step hint passes the intake ID to `review-discovery-doc` and `create-prd`. Legacy `discovery/` is used only by repos that have it and no `intake/`.
- **create-prd**: accepts intake discovery docs (`intake/*/NNNNN-*/discovery.md`, by path or ID), lets the first PRD keep its intake item's number and counts intake directories in the sequence scan, and after saving moves the item to `intake/processed/`, repointing the PRD's `Source:` line and the idea's `Status:` line (new step 6.5).
- **glean**: `check-staged` always refuses `~/.local` and any nested `.local/` path, and `scan` no longer suggests `~/.local/bin` scripts for tracking.
- **create-prd**: step 5.55 now runs a grounding check (`ground_prd.py`) on the draft before it can be saved, catching citations, symbols, and library references that do not resolve against the repo or its installed packages.
- **review-prd-backlog**: step 1 now also runs the same grounding check across the backlog and wip PRDs, flagging unresolved citations and symbols as Blocking findings and unverified library claims as Non-blocking.
- **glean**: new skill for recurring checkups of a bare-repo dotfiles setup. It lists untracked config in `$HOME` (including hand-written scripts in an ignored `~/.local/bin`), prescreens it for secrets by keyword and line only, walks the verdicts with you, and records them in a split public/local ledger. Settled verdicts stay quiet. Skip and machine-bound ones come back when their content fingerprint changes or after 180 days. `glean.py check-staged` blocks a commit that stages the plaintext of a git-secret file, a `never` path, an unencrypted `.secret` blob, or a credential-shaped string.
- **distil-memory**: `docket.py unpublished --store <path> [--queue <path>]` lists the kept entries whose memory or `MEMORY.md` pointer is missing or out of date in that store, one id per line in queue order (exit 1 when any, 0 when none, 2 for an unreadable queue or an entry missing its id, decision or transcript path). `docket.py decide <id> kept --file <path> [--name <new>]` now also works on an already-kept entry, so a name collision can be renamed and re-published.
- **braid**: enroll Kiro with `--kiro` / `--kiro-agent`; subsequent syncs, previews and drift checks maintain its skill links and selected custom-agent resources, with backups and preservation of other settings.
- **structure-git-repo**: new skill that scaffolds an empty Git repository or
  restructures an existing one toward the common layout (README and AGENTS.md,
  `docs/dev/`, mise tasks with `tools/` shims, host and workflow integrations),
  applied by purpose. The layout is advice, not a mandate: a part that does not
  fit the repository is flagged in a `MISFIT` block and reported as a deviation
  instead of being forced.
- **convert-to-icon**: new skill that turns an image into a `<name>.icons/`
  bundle: a raster is traced to a master SVG, checked against its source, and
  drawn into the web, Windows, macOS, iOS and Android icon files; pointed at
  an SVG it writes only the files the bundle is missing. A pre-rounded plate,
  square or round, is extended to the corners so the platform rounds it once;
  an outline around the art is not taken for a plate, and art with no
  background gets a white or near-black field, whichever it uses less of;
  a gradient or picture plate, however soft its shading, is cropped to each
  circle cut, or kept whole with `--picture extend`; `build --fit` tightens
  a half-empty canvas to its art; `trace --page` names a page that art
  running off the edge hides; a tiny source is traced at no less than
  512 px, so its curves come out smooth; `--move` on `trace` and `build`
  puts the source into the bundle instead of a copy of it, and leaves in
  place a source the bundle does not hold as it is, a master rewritten by
  `--fit` included; the review reports a default that loses nothing (a flat
  plate extended to the corners, a round badge cropped to the circle) as a
  note, so a `DOUBT` always means stop and ask; a photo is traced with a warning that names it as
  the cause of a poor result, and gets no Android themed layer; glowing art
  is traced as crisp strokes over its page with the fade redrawn as a blur,
  and other shading can be retraced with `trace --detail fine`; a raster
  source is kept in the bundle under its own file name; the check sheets go
  to the temp folder, not the bundle.
- **use-qwen**: render eval rounds into evidence, scoreboard and audit queue from attempt records (`run_eval_harness.py render`); a refused render exits 1 with one `render refused:` line naming the malformed `run.json`, `vetting.json`, `attempt.json` or `audit.jsonl` row instead of a traceback
- **capture-experiment**: notes carry an `id` frontmatter field holding the
  same zettelkasten id as the filename, matching the `digest-github-repo`
  template, so vault-wide queries on `id` see experiment notes too.
- **handoff-session**: new skill that turns the current session into a
  paste-ready continuation prompt for the next one (state, work done, open
  tasks, decisions, dead ends, what needs the user), saves it under
  `docs/dev/tmp/`, and copies it to the system clipboard on request.
- **brief-portfolio**: the nav names itself (`aria-label="Sections"`) and the
  active tab announces itself (`aria-current="page"`) to assistive tech,
  instead of only a CSS class marking the current view.
- **brief-portfolio**: the Repos tab's filter input and sort select now carry
  `aria-label`s ("Filter repos", "Sort repos"), instead of relying on
  placeholder text that vanishes once the user types.
- **brief-portfolio**: the four toggle chips (Todo's "hide done", Work's
  "deps-bot PRs" and "drafts", and the header's org filter) now expose their
  on/off state via `aria-pressed`, instead of relying on the `active` CSS
  class alone.
- **distil-memory**: `docket.py`'s `save`, `start`, `next`, `decide` and
  `cursor` now accept `--queue PATH` and operate on exactly that file,
  whatever the working directory is.
- **changelog-check**: CI now fails when a skill directory under `skills/` is
  not named anywhere in this file (`scripts/check_changelog_skills.py`),
  catching a shipped skill that never got a changelog entry before merge. The
  name must appear in exact case, and the check reads this repo's `skills/` and
  `CHANGELOG.md` from its own location, so it reports the same result from any
  working directory.
- **use-sonnet**: `sonnet-run.sh` takes `-S/--session-id UUID`, pinning the
  Claude session id in print mode so a caller can find the transcript
  afterwards. Interactive, resume and continue runs are unaffected.
- **use-qwen**: `run_eval_harness.py` runs a whole comparison round unattended
  with one command, where every step was run by hand before, and every attempt
  record is produced by code. `vet` seals and qualifies every task under
  `tasks/` in an evidence directory (pre-task tree, oracle tests, prompt,
  baseline, canonical and necessity checks, `ready` marker); `run` takes every
  ready task through one or two engines, `--shape description|tdd`, under one
  `--bound` and one `--gate-bound`, and writes a sealed `attempt.json` per
  attempt whose outcome and class are derived by code; `verify` re-checks an
  evidence directory's records.
- **create-prd**: a model-tier gate that decides each PRD's `default_model`
  floor instead of leaving it to habit. Seven escalators (invented algorithm,
  concurrency, equivalence obligation, invented contract, destructive blast
  radius, generative prose, cross-cutting shape change) force `opus`; a PRD
  whose every edit is transcription gets `sonnet`; omitting the field keeps
  `haiku` reachable. The verdict and a one-line `model_tier_rationale` are
  written into the frontmatter, so a later reader can tell a decision from a
  default.

- **sweep-fix**: a portfolio-wide bug-pattern sweep. After a fix lands in the
  current repo, the skill derives a search pattern from the fix's diff, sweeps
  every gita-registered repo for the same pattern, and reports the hits with a
  per-hit walkthrough; fixes are applied only in the current repo, and only
  after explicit approval.

- **distil-memory**: an approved proposal can now be written into its project's
  memory store. The memory file lands beside the transcript that produced it and
  a matching one-line pointer is upserted into that store's `MEMORY.md`. A store
  that does not exist stops the write instead of being created, a new proposal
  never overwrites an existing memory that happens to share a filename, and an
  update that did not change the description leaves `MEMORY.md` untouched.
- **distil-memory**: proposal decisions now persist across sessions. Each run's
  proposals are queued to disk by `scripts/docket.py`, so an interrupted
  approval sitting resumes at the next undecided proposal with no duplicates
  and no skips. A sitting is capped at 10 decisions; a dropped proposal is
  filtered out of later runs over the same window unless the distil rubric
  changes, which reopens it. The queue file itself stays
  `dev/local/audit-results/distil-memory-queue.json`.
- **distil-memory**: a keep / edit / drop approval walkthrough. The skill now
  documents how to decide queued proposals one at a time and write the kept
  ones into the memory store beside the transcript that produced them. Nothing
  reaches a memory directory without an explicit per-entry decision, and the
  stage is invoked, never triggered - there is no always-on hook.
- **distil-memory**: `--distil` now turns surviving slices into memory-file
  proposals on disk. Each run publishes a
  `dev/local/audit-results/distil-memory-<stamp>-proposals/` directory holding
  one file per proposal plus a proposals and a discards manifest, stamped like
  the report beside it and written before it, so a saved report never names a
  directory that is not there. Each slice is typed against the memory plane
  beside its own transcript, and a memory that cannot be typed is kept as new
  and carries the reason. The yield report gained five lines - proposals,
  discards, new vs update, skipped by limit, dedup errors - each reading `n/a`
  until a stage produces it, so a report never implies a count it does not
  have. `--distil-limit` (25 by default, `0` for no cap) caps how many
  survivors are distilled and the report states the remainder; a negative limit
  is a usage error that names the flag and stops before a single transcript is
  read, and `--distil` alongside `--dry-run` says on stderr that it is being
  ignored, since a dry run makes no model calls.
- **distil-memory**: turn a surviving transcript slice into a complete memory
  file, or into a named discard. A strong-tier model gets the slice plus a few
  existing memories as anchors and answers with either a discard line or a
  whole file; nothing becomes a proposal until it passes the memory-file
  validators, so a rambling or half-written answer leaves a discard that says
  what was wrong with it. A model that fails to answer is a discard too, never
  a crash - except a missing CLI, which stops the run rather than turning every
  remaining slice into an empty discard. Discard reasons never quote the slice
  they came from.
- **distil-memory**: type a proposed memory as new or as an update of an
  existing one. Only the shortlisted memories are read, and a proposal whose
  name a memory already holds is typed an update without asking a model at all.
  Otherwise one strong-tier question covers the whole shortlist, and an answer
  naming no memory reads as new. A judge that fails raises instead of answering
  new, so a duplicate is never filed as a new memory because the model never
  replied.
- **distil-memory**: narrow a proposed memory to the few existing memories it
  might duplicate, by reading the memory index alone. Bullet links in
  `MEMORY.md` become name-to-cue entries, and each is scored against the
  proposal's name and description by the Jaccard ratio of their content words,
  so a long entry that merely mentions the query's words ranks below a short one
  that is about them. An absent index reads as an empty one, while an index that
  exists but cannot be read raises rather than silently answering "no
  duplicates".
- **distil-memory**: publish a run's proposals and discards atomically. The
  output directory is reserved with an exclusive `mkdir`, built in a sibling
  staging directory, and swapped into place with a single rename, so a reader
  sees either the complete run or no directory at all - never a report naming
  more proposals than the directory holds. A second run against an existing
  directory is refused rather than merged into, and two proposals whose names
  reduce to the same filename stem get numbered suffixes instead of
  overwriting each other.
- **distil-memory**: hold a distilled memory file to what this feature is
  allowed to emit. On top of the generic contract, it pins `metadata.type` to
  `project`, rejects a frontmatter-only fragment, rejects every malformed
  `[[wiki-link]]` naming the offending text, and requires at least one link once
  the memory index has something to link to. Also reduces a proposed name to a
  safe filename stem, and cuts the evidence excerpt around the verification
  marker rather than at the head, so the sentence that justified the slice
  survives truncation.
- **distil-memory**: check a proposed memory file against the memory-file
  contract before it can reach the queue. Rejects a missing or empty `name` or
  `description`, a `metadata.type` outside the four allowed values, and a
  description that merely restates its own `**How to apply:**` line, naming the
  field or rule that rejected it. Calibrated against the memory files that
  already exist rather than against an invented format.
- **distil-memory**: funnel Claude Code transcripts down to memory candidates
  without letting a model read the corpus wholesale. Selects transcripts by
  `--days`, `--all` or `--project`, slices assistant-authored text on
  verification markers with a regex (no model), triages the survivors on a
  cheap tier, and prints a per-stage yield report - transcripts read, slices
  matched, slices kept, survivors - that always states its counts, including
  zero. `--dry-run` prices a sweep with no model call at all. Refuses to run
  against a claude-checkup parser older than `0.2.2`, naming the version it
  resolved, because older releases over-count user prompts by roughly 41%.
- **capture-experiment**: write up a spike or experiment session as a single
  zettelkasten note - hypothesis, setup, summarized observations, dead ends,
  and verdict - before the details are lost to compaction or a new session.
  Request-only, needs only a title.
- **plan-port**: plan a port of a skill, tool, or plugin into a target -
  inventory the source's documented behavior one row at a time, classify each
  row `port`, `redesign`, or `drop` with a mandatory reason, walk every
  proposed drop past you individually, and emit a dependency-ordered phase list
  plus a retirement block that says when the original may finally be deleted.
- **braid**: compose skills from several source repositories listed in
  `~/.config/agent-skills/sources.d/`, rejecting duplicate skill names before
  writing anything.
- **braid**: record every owned link in a state manifest so cleanup removes
  only what braid created.
- **braid**: fall back to NTFS junctions on Windows when directory symlink
  privileges are unavailable.
- **braid**: ship as an installable package (`uv tool install --editable .`)
  exposing a `braid` command.
- **skills**: migrate `spike`, `review-design-doc`, `review-discovery-doc`, and
  `review-prd-backlog` from the Claude-only tree, so the skills that reference
  them are no longer pointing at something a user cannot obtain.
- **AGENTS.md**: repository working rules covering portable path references,
  the `${CLAUDE_SKILL_DIR}` substitution trap, plugin dependency declarations,
  and the pre-commit checks.
- **skills**: publish `web-patterns`, `web-performance`, and `web-security`, the
  three strunk skills that had no copy here at all.
- **skills**: publish `survey`, the on-demand codebase brief. Its one tie to
  Claude Code was a `sys.path` insert reaching a hook library for a cached
  optional import of `tree_sitter_language_pack`; the skill now does that import
  itself in six lines and no longer writes an audit entry on a host without the
  package, which is what made a survey create a store it promises never to
  create. The hardcoded skip list lost the twenty directory names taken from one
  host's config tree: they would have dropped a real `tasks/`, `logs/` or
  `jobs/` layer out of anyone else's brief, and only build and dependency output
  is skipped now. tree-sitter stays optional and the degraded note still says
  when it was absent.
- **skills**: publish `purge-devlocal`, the `dev/local` garbage collector that
  `brush` delegates to. Its classifier was already stdlib-only; the port
  rewrote four `CLAUDE_SKILL_DIR` paths and pointed the post-apply link check
  at `~/.agents/skills/review-prd-backlog/`, which now resolves for every host
  rather than one. The optional `engram` harvest and the per-project memory
  store are declared as optional instead of assumed, and `--all`'s Go-style
  layout assumption is stated where a reader meets it. `--repo` now refuses a
  path that is not a store instead of sweeping the project it points at, which
  mattered because the wire-in runs `--apply` unattended.
- **skills**: publish `brush`, the project hygiene pass. Its git core was
  already host-neutral; five `CLAUDE_SKILL_DIR` paths became `~/.agents/skills/`
  ones, and the two Claude-only enrichments now say so instead of assuming: the
  notify ping skips when the script is absent, and phase 5 promotes memories
  only where the host keeps a per-project store. The preflight refusal that
  named one machine's dotfiles repo now refuses any work-tree that is `$HOME`,
  the batch probe no longer takes the preflight down on a host without `pgrep`,
  and phase 1 names the standalone `catchup` copy the other hosts actually get.
- **skills**: publish `audit-qwen`, the report card for the `use-qwen` fence.
  Its telemetry was already read per repo under `dev/local/autopilot`, so the
  only tie was repo discovery appending `~/.claude` unconditionally; it is now
  included when it actually holds a ledger, and the no-gita fallback scans the
  working directory instead of one host's config dir.
- **skills**: publish `brief-portfolio` and `use-qwen`. `brief-portfolio` needed
  only its asset paths rewritten; its Claude-config-maintenance row now reports
  "never" off Claude Code and says so. `use-qwen` needed more: two helper
  scripts resolved a root by walking three levels up, which lands on `~/.agents`
  through the link farm, and `promote-default.sh` copied a file it never checked
  existed, so a promotion silently skipped updating the integration doc. Both
  fixed; its 99 shell tests pass from the new location.
- **skills**: publish `assess-evolution` and `debrief-meeting`, the two
  Claude-only skills whose coupling turned out to be cosmetic. Both now reach
  Codex, Copilot and Gemini: `assess-evolution` lost a `~/.claude/rules/`
  pointer it only needed the principle from, and `debrief-meeting`'s twelve
  `CLAUDE_SKILL_DIR` paths became `~/.agents/skills/` ones. Its parser is
  stdlib-only, so it needs no dependency the repo did not already have.
- **AGENTS.md**: describe the documentation-copy class - where it lives, what
  it ships, the banner it carries, and why plugin paths are written
  `<name-plugin-root>/...` instead of a placeholder that expands to nothing.
- **catchup-ecc**: scans new commits in the external affaan-m/everything-claude-code repo for ideas worth adopting.
- **check-python-compat**: checks Python code for version-compatibility issues targeting 3.10+.
- **digest-github-repo**: generates a zettelkasten digest of GitHub repo activity (issues, PRs, commits) for triage.
- **e2e-testing**: guidance for writing Playwright E2E tests and deciding what to test in a web UI.
- **frontend-patterns**: guidance for building Svelte 5 / SvelteKit components.
- **manage-agents-md**: creates, audits, or improves an AGENTS.md file, or promotes project memories into it.
- **python-patterns**: guidance for writing, reviewing, or refactoring Python code.
- **research**: researches a topic via multi-source synthesis such as a literature review or competitive analysis.
- **resolve-git-conflicts**: resolves git merge, rebase, cherry-pick, and stash conflicts.
- **review-deps-prs**: triages open Renovate/Dependabot/manual dependency PRs across all repos.
- **review-with-doubt**: a skeptical self-review that assumes the solution is incomplete before finalizing work.
- **rust-testing**: guidance for writing, fixing, or reviewing Rust tests.
- **sync-plan-issue**: pushes a finished plan summary to a new or existing GitHub issue.
- **watch-ci**: polls GitHub Actions after a push or PR creation until completion, with a failure summary.

### Changed

- **create-prd**: the optional frontmatter list names every key the autopilot pipeline reads (`pause_on_ambiguity`, `eligibility`, `plan_expansion`, `session_model` and `lane` join the seven), and step 3 gains the Path rule for lane-routed PRDs (repo-relative, no globs, every task-touched file in the tree).
- **review-prd-backlog**: lens A recognizes the same twelve frontmatter keys with their valid values instead of flagging five of them as unknown, and lens C checks the Path rule.
- **structure-git-repo**: create and check Claude's AGENTS.md import bridge by default with no opt-in; preserve existing native instructions and add adjacent bridges for maintained nested instruction scopes.
- **working documents**: store durable project-management artifacts under
  `docs/dev/project-management/` and disposable assets under the globally
  ignored `docs/dev/tmp/`; replace `purge-devlocal` with `purge-devtmp`.
- **use-qwen**: record Qwen3.8's measured multi-file trust scope (single-file-only) in the Model Selection guidance, backed by a 6-task comparison against Sonnet.
- **brief-portfolio**: nag each config audit on its own cadence instead of
  showing one coarse "config maintenance" row. Every machine audit gets its own
  overdue row against its own horizon, and `purge-devlocal` is tracked per repo.
- **braid**: read exclusions from `.braidignore` policy files in each source,
  replacing the single `~/.agents/braid.ignore` file.
- **audit-context**, **audit-mcp-health**, **audit-sessions**: retire the Codex
  forks and keep their claude-checkup twins as specifications under
  `docs/plugin-skills/`, which say which config dir they read instead of
  implying a Codex-native one.
- **skills**: declare plugin dependencies in a `## Dependencies` section and
  namespace plugin skills as `plugin:skill` in `convene-council`, `create-prd`,
  `debug-stuck-agent`, and `elicit-requirements`.

### Removed

- **skills**: retire the ten Codex audit forks (`audit-codex-config`,
  `audit-hooks`, `audit-memory`, `audit-permissions`, `audit-plugins`,
  `audit-project-orphans`, `audit-rules`, `audit-security`, `audit-settings`,
  `audit-skills`). They were the Claude audits with `.claude` swapped for
  `.codex`, and Codex keeps none of those paths: config is `config.toml`, not
  `settings.json`; sessions live in `sessions/<year>/<month>/`, not
  `projects/<encoded>/sessions-index.json`; `skills/` holds only `.system`; and
  `rules/` is one file. They scanned what was not there and reported clean.
- **skills**: retire the four Codex storage workflows (`agent-sort`,
  `restore-tasks`, `resume-session`, `save-session`) for the same reason. They
  read `~/.codex/tasks`, `~/.codex/projects`, `~/.codex/decisions`,
  `~/.codex/commands` and `~/.codex/dev`; none of those exist.
- **brief-portfolio**: the skill and its app are gone (af1b704); the entries above that name it stay as written

### Fixed

- **glean**: the credential prescreen no longer reads `sk-` inside a kebab-case word (such as `task-tracking-to-statectl`) as an API key, so `check-staged` no longer blocks a commit of ordinary prose that contains one.
- **distil-memory**: `docket.py save` refuses a non-UTF-8 `proposals.json` or sibling file, and a `proposals.json` that is not a list, holds a non-object record, or has a record missing `name`, `file`, `kind`, `transcript`, `line_no` or `evidence_text`, with exit 1 and a reason naming the record's position, instead of a traceback; nothing is saved.
- **distil-memory**: `docket.py save`, `decide` and `start` report a failed queue write (disk full, permission denied, unwritable parent) as `cannot write the review queue <path>: <error>` with exit 1, instead of a traceback; the queue file is left as it was.
- **distil-memory**: `docket.py save` refuses a record whose `name`, `file`, `kind`, `transcript` or `evidence_text` is not a string, or whose `line_no` is not an integer, with exit 1 and a reason naming the key and the record's position, instead of a traceback; a failed queue write no longer leaves a `.tmp` file beside the queue.
- **distil-memory**: `docket.py save` names a missing or non-directory `--proposals-dir` as the path to fix, instead of reporting a `proposals.json` inside it.
- **review-discovery-doc**: resolve intake IDs to `intake/<state>/<id>-<slug>/discovery.md`, including IDs supplied before an attached skill body; retain explicit paths and the legacy discovery layout, asking only when resolution fails or is ambiguous.

- **sweep-fix**: a `--cwd` containing `..`, a timed-out or failing `mise which ast-grep`, and an unreadable registry now stop with a one-line error naming the cause instead of a traceback or a duplicate repo entry
- **sweep-fix**: a second same-day sweep with the same reason writes a `-2` (then `-3`, ...) report instead of overwriting the first
- **sweep-fix**: the ast-grep rule block now quotes every message and pattern, so values such as timestamps, `1:30`, `=` or control characters no longer break or change type when the rule file is loaded
- **sweep-fix**: a sweep run from a subdirectory of a repo now scans the whole repo and no longer reports that repo as a registry gap
- **sweep-fix**: exits 1 with a one-line error instead of writing a report when its scan tool, registry or control check is unusable
- **distil-memory**: judge calls no longer save session transcripts into the corpus that later runs scan, and long prompts go on stdin instead of argv, so a large prompt no longer fails with an ARG_MAX error.
- **distil-memory**: re-running `write.py write` for a memory that is already on disk is now safe. Identical memory text and a current `MEMORY.md` pointer are left alone, a missing or stale pointer is added or fixed once, and a new entry no longer gets a second pointer line for the same memory. Multi-line and padded descriptions get a single-line pointer that reads back the same.
- **distil-memory**: `write.py write` given an entry whose `kind` is null or not a string now exits 1 with the reason on stderr and leaves the store untouched, instead of crashing with a traceback.
- **distil-memory**: `write.py write` now also exits 1 with a reason, store untouched, when stdin is not UTF-8 JSON, the JSON is not an object, or the entry's name reduces to nothing. An update whose `existing_text` is null is rolled back and refused the same way. Duplicate `MEMORY.md` lines for one memory, left by older runs, collapse to a single current pointer.
- **distil-memory**: `docket.py decide --file` given a note file that is not UTF-8 now exits 1 naming the file, queue untouched, instead of crashing with a traceback.
- **use-qwen**: on Windows the eval harness now runs the `bash` that PATH names. Windows looks in `System32` first, where `bash` is the WSL launcher, so every baseline, gate and engine command failed with "Windows Subsystem for Linux has no installed distributions" on a host without a distribution. A command is now resolved through PATH, the child's own when it has one, as on other hosts.
- **use-qwen**: a task can be sealed again on Windows. Git writes its objects read-only and Windows will not delete such a file, so replacing a sealed template stopped with `PermissionError`; the read-only bit is now cleared and the delete retried.
- **use-qwen**: a task's `repo` such as `1:/repo` or `?:/repo` is refused as relative on every Python. From Python 3.12 the loader accepted it as an absolute Windows path, because pathlib there takes any character before the colon for a drive; a drive is now one letter (or a UNC share), whatever the interpreter.
- **use-qwen**: sealing the same eval task twice now gives the same template sha and the same `pretask` digest. The sealed commit was dated by the clock, so two seals of identical inputs disagreed whenever they fell in different seconds; it now carries a fixed date. A task sealed before this change keeps the sha it recorded and still verifies.
- **braid**: `--check` and `--dry-run` now report a link the state file no longer records as `MISMATCH ORPHAN` and count it as drift, when it points into a source's `skills/` or into the union; such a link used to stay invisible once the state file was lost. The scan covers the union, the Claude projection and, when Kiro is enrolled, its skills root. Reporting only: no mode removes it, so delete it by hand. A link the scan cannot read stops the run with `braid: cannot scan <root> for orphan links: <reason>` and exit 2.
- **braid**: `--check` and `--dry-run` no longer abort on a managed path that is no longer wanted and was changed by hand; they report it as `MISMATCH CHANGED`, count it as drift and finish the report, so `--check` exits 1 there instead of 2. Sync still refuses to touch it.
- **braid**: a failed state write now exits 2 with `braid: cannot write Braid state <path>: <reason>` instead of a traceback, and no longer leaves one `..braid-state.json.<pid>.tmp` snapshot behind per failed run. A snapshot that cannot be removed no longer hides that message either.
- **braid**: a symlinked entry directly under a source's `skills/` is no longer inventoried, so a link planted in a configured source tree can no longer project a directory living anywhere on disk into the agents root. The skip applies to `--dry-run`, `--check` and sync alike, and real directories are inventoried exactly as before. The drop is silent by decision: an operator who symlinks skills into a source tree loses them from the inventory rather than seeing a warning.
- **brief-portfolio**: a repo's activity trend no longer plateaus at the 200-commit cap. `collect.py` now records the true window total beside the capped commit list (`commit_count`, from `git rev-list --count` on the origin default branch) and each history row's commit field reads that count, falling back to the list length when the count is absent. A failed count leaves the key absent and lands a `commit_count:` entry in the repo's `errors`. The page reads it too: a repo's "What happened" heading now says `<n> of <total> shown` when its list is capped (instead of reporting the cap, `200 commits`, as the whole truth) and plain `<n> commits` when it is not, and the Brief headline totals the true counts rather than the truncated lists. A record collected before this change has no count and renders exactly what it rendered before. The commit list itself stays capped by decision.
- **brief-portfolio**: `collect.py` no longer fuses a torn `history.jsonl` tail into the next run's row; if the file is non-empty and its last byte isn't a newline, a newline is written before the new record, so the new record always decodes on its own line and the torn fragment is left unchanged for `build.py` to skip. The tail check now seeks to the final byte and appends in binary mode, instead of reading the whole (ever-growing) file just to check one byte, so a fragment ending in a lone `\r` (which text-mode universal-newline translation reported as already ending in `\n`) is still detected and repaired.
- **brief-portfolio**: external PRs, CI runs, todos, and security alerts carrying non-http(s) URLs now render as plain text instead of clickable links.
- **brief-portfolio**: `build.py` no longer crashes with a traceback on a torn `history.jsonl` line, a truncated `data.json`, or an invalid `epics.json`; a bad history line is skipped with one `WARN: history.jsonl line <N> skipped: <reason>` on stderr (the rest of the page still builds), and a bad `data.json` or `epics.json` exits with a one-line `<path>: <error>` message instead.
- **brief-portfolio**: `data.json`, `data-prev.json` and their `.tmp` files, plus a freshly-created out directory, are now written owner-only (POSIX `chmod 0o600`/`0o700`, Windows `icacls`) instead of the default world-readable mode, so a subprocess-stderr snippet carrying a leaked credential is never left in a world-readable file.
- **brief-portfolio**: a failure to protect `data.json`, `data-prev.json`, their temporary files, or a freshly-created out directory now exits the collect run with a clear `cannot protect <path>: <error>` message and cleans up any temporary already written, instead of crashing with a raw traceback and possibly leaving an unprotected file behind.
- **brief-portfolio**: `collect_ci` no longer reports a failed `actions/runs` fetch (such as a 500) as "no CI runs" with zero warnings; only HTTP 403/404 still read as Actions disabled (`ci: []`, no error), and every other failure lands a `ci:` entry in the repo's `errors` and leaves the `ci` key absent, which the page already renders as "not collected this run".
- **brief-portfolio**: a `skills.jsonl` row whose `ts` is not a string, does not parse as ISO 8601, has no timezone, or lies in the future no longer aborts the collect run after all the GitHub work; both metrics readers skip such rows and the run writes `data.json` from the valid ones, an unexpected skill-adherence reader failure costs only that tile (one `WARN skill_adherence:` on stderr), and the audit-cadence newest-day no longer lets `not-a-date` or a future date win, so that audit's nag fires again.
- **brief-portfolio**: `collect.py` no longer skips a repo's local-only hygiene facts (`prds`, `changelog_unreleased`, `brush_last_run`, `purge_last_run`) when its `gh api repos/<owner>/<name>` metadata call fails; those four collectors now run before the metadata call instead of after, so a repo that was brushed and purged never shows a false "never brushed"/"never purged" nag just because GitHub was unreachable that run.
- **brief-portfolio**: `collect.py` no longer crashes the whole collect run when a repo's `gh api repos/<owner>/<name>` metadata call answers with a non-JSON or empty body; the failure now lands as a `meta:` entry in that repo's `errors` and collection continues, matching the existing HTTP-403 handling.
- **brief-portfolio**: `build.py` no longer reads the whole `history.jsonl` into memory before slicing the last 60 lines; a bounded `deque(maxlen=60)` scan over the open file now retains at most 60 nonblank raw lines regardless of file size, composed with the existing per-line tolerant decode (a retained malformed line still warns by its physical line number, with no backfill from older rows).
- **brief-portfolio**: the Todos tab's "copy open as markdown" clipboard text no longer lets a hostile todo action fragment the output or inject extra checklist lines; whitespace runs (including embedded newlines) collapse to one space and any literal backslash or square bracket in the action is escaped before it is interpolated, so the copied text always has exactly one line per open todo.
- **brief-portfolio**: `collect.py`'s remote-URL parser no longer accepts a query string, an embedded `/../` path segment, or a `.`/`..` owner or name as a valid GitHub slug; `REMOTE_RE`'s owner and name capture groups admit only ASCII letters, digits, underscores, dots and hyphens, and `repo_slug` now rejects a matched `.` or `..` outright, so a hostile `git@github.com:owner/repo?x=1.git`-shaped remote in `.git/config` is skipped with a reason instead of reaching a `gh api` call or a page href with the query string or traversal fragment intact.
- **use-qwen**: `run_eval_harness.py` now refuses `inf`, `nan` and a non-numeric value for `--bound` and `--gate-bound` with one argparse error naming the flag, the value and the reason, so every deadline a run promises is finite; the test-only `gates.run_gates` driver is gone, the production attempt loop being the one gate orchestration.
- **use-qwen**: a description task whose `task_text` carries its acceptance bullets (or a pin or invariant opening a line with a patch marker) now vets, the leak refusal covering only the tdd `architecture` and anchors; a relative `repo`, an absolute, backslash or `..`-traversing read anchor, an anchor naming a writable or oracle path, and a declared `kind` that contradicts the classified writable count are refused by name; `spec.json` and `dispatch-references.json` are read as UTF-8 on every host; and a task directory without an integer prefix is refused with a `SpecError` naming it instead of a raw `ValueError`.
- **use-qwen**: an eval-harness attempt's usage now sums every assistant message of the transcript once (lines sharing a Claude Code `message.id` count as one) instead of reading the last message alone, a malformed transcript text block reads as an incomplete run instead of crashing the attempt, and a successful Claude edit whose result carries `is_error: false` now counts for first-edit timing.
- **use-qwen**: a tdd oracle that lives in a directory the template lacks now dispatches instead of ending in PREP_MISMATCH, an oracle overlay that changes nothing no longer aborts the run (the seal and the gate land an empty commit), a refused re-vet leaves no stale `ready` marker behind, the warmup list shares one gate deadline instead of a fresh one per segment, and every vet check holds the gate lock under its own label.
- **use-qwen**: an eval-harness run now writes one run-level prompt per task and halts before dispatching an attempt whose prompt copy no longer matches the recorded SHA256, refuses a run id that is not one directory name and an engine roster that is empty, longer than two or names an engine twice before writing anything, probes `/props` at the `baseUrl` models.json configures for the provider name (a null block naming the provider and file when it resolves to none), and records the sealed dispatch-reference versions (`ivan`, `subagent-dispatch`) beside the CLI versions in a tdd run's `run.json`.
- **use-qwen**: the eval harness now seals and rechecks `pretask.json` with the other inputs, `verify` reports a completed attempt's missing stage artifacts (prompt, status, baseline output, sealed record, patch, gate outputs), and filenames with non-ASCII, quote or tab characters survive sealing and snapshotting under their real names.
- **use-qwen**: the eval harness now judges a tree's symlinks by where they
  resolve, hop by hop, so a chain of links that lands outside the tree (or a
  link cycle) is refused before sealing, cloning or hashing, and a candidate's
  non-UTF-8 edit no longer aborts observation or leaves the clone's index dirty.
- **use-qwen**: an eval-harness attempt whose usage-limit check could not run
  (`usage_limit: unchecked`, e.g. no checker configured) is now recorded as
  unchecked and still counts as a valid attempt, instead of being discarded as
  if the limit had been hit.
- **use-qwen**: on Windows the eval harness now halts the run with
  `job_assignment_failed` when the host refuses to resume a contained child
  (the child is killed, not left suspended), releases every job handle once
  the attempt's tree is reaped instead of at harness exit, and keeps the gate
  lock marker when a gate's descendants survive the reap.
- **use-qwen**: an eval-harness engine whose process tree still has members
  after the run now halts the run (`HALTED:orphans`, command `engine`) instead
  of letting the survivors reach the gates and the next attempt; only a child
  the host refused to create, or whose capture file it could not open, is
  recorded `not-started` (a failure after creation is a started run and is
  never retried as a harness fault); a
  Windows containment refusal after creation records `launch: started` with
  the engine's argv; and a `cmd:` engine's stdout now lands in `out.txt` with
  its stderr alone in `wrapper.txt`.
- **use-qwen**: the eval-harness record contract now accepts a native Windows
  clone or repo path (`C:\...`, `C:/...`, `\\server\share\...`) alongside a
  POSIX one, so a Windows attempt publishes instead of failing validation,
  and it validates the field domains of `run.json`, `pretask.json`,
  `sealed.json` and the `server` block (an all-null run record is rejected
  naming the field) instead of checking their key sets alone.
- **review-prd-backlog**: `check_links` now stats each distinct `(token, root)`
  pair at most once per process instead of once per reference - 1,216 stat calls
  dropped to 150 on the real backlog (87.7% were repeats of a path already
  checked).
- **distil-memory**: a run that loses the race for its output directory on
  Windows now leaves the winning run's published proposals alone instead of
  deleting the directory it failed to claim.
- **braid**: `braid --help` now describes `--policy`, `--agents-root`,
  `--claude-root`, `--config-root` and `--no-claude`, each of which previously
  printed a blank description - the working `--policy` flag was reachable only
  by reading the source. The three root overrides also name the environment
  variable they take precedence over.
- **braid**: the README documents both backup destinations as the code builds
  them, `~/.claude/skills-backup/<timestamp>-<pid>/project/` and
  `<agents-root>/backups/<timestamp>-<pid>/compose/`. The documented path
  previously omitted the category level and the union destination entirely, so
  an operator hunting a displaced skill found an empty directory. The flag
  prose is now a `| Flag | Effect |` table.
- **distil-memory**: a typing call that times out now records a fixed message
  naming only the timeout, instead of one carrying the whole `claude` command
  line - which held the proposal's text and up to five shortlisted memory
  files, and was written verbatim into `proposals.json` and printed in the
  review queue.
- **sweep-fix**: a mistyped `--out` is now refused before any repo is
  searched, instead of after every repo has already been scanned and the
  results thrown away.
- **survey**: build and dependency directories (`node_modules`, `build`,
  `__pycache__`, `.venv`, …) are now pruned at every depth, not just at the
  top level, so a brief samples real source instead of compiled bytecode, and
  the walk no longer descends into the subtrees it excludes.
- **survey**: only regular files enter a layer — a dangling symlink no longer
  takes one of the 50 per-layer slots away from real source.
- **brief-portfolio**: the documented `## Tests` command block now installs
  before it tests, instead of dying with `ERR_MODULE_NOT_FOUND` on a fresh
  clone that has never run `npm install`.
- **debrief-meeting**: the documented `## Tests` command block now installs
  before it tests, instead of dying with `ERR_MODULE_NOT_FOUND` on a fresh
  clone that has never run `npm install`.
- **debrief-meeting**: the live-risks tile no longer shows a false `0` when
  extraction hasn't run — it now renders `—` like its three sibling tiles,
  and the not-run note names live risks alongside decisions, actions, and
  open questions.
- **capture-experiment**: a title with a backslash no longer breaks the
  note's YAML (backslashes are escaped before quotes, frontmatter only), and
  a second capture in the same second regenerates its id from the clock
  instead of advancing it by arithmetic.
- **brief-portfolio**: a repo whose GitHub metadata call failed is now marked
  `e: 1` in its trend-history row, instead of being recorded as a fabricated
  all-zero data point the trend sparkline cannot tell apart from a real quiet
  repo.
- **brief-portfolio**: the CI wall now renders "No CI runs." when no repo has
  CI data, instead of printing its heading over blank space with no trace of
  why.
- **brief-portfolio**: repos whose CI was never fetched this run are now named
  below the CI wall ("N not collected this run: owner/name, ..."), instead of
  silently dropping out of the wall with no trace they were skipped.
- **brief-portfolio**: copying open follow-ups with nothing open no longer
  wipes the clipboard and claims success — it declines with a "nothing to
  copy" status instead.
- **brief-portfolio**: the "copy open as markdown" button and each per-group
  copy button are now disabled whenever there is nothing open to copy,
  instead of staying clickable and relying on the decline status alone.
- **brief-portfolio**: a declined copy is now announced truthfully even right
  after a successful one, instead of the aria-live region still showing the
  previous copy's "✓ copied" status.
- **brief-portfolio**: `loadDone()`/`saveDone()` no longer throw when
  `localStorage` is unreachable (e.g. an opaque-origin mount, or a browser
  blocking site data) — the page no longer blanks silently at mount on those
  browsers.
- **brief-portfolio**: show a one-line notice ("Checked state will not
  persist: this browser is blocking local storage.") above the tabs when
  `localStorage` is blocked, instead of silently dropping the ability to
  persist checked-todo state.
- **brief-portfolio**: `build.py --dir <somewhere>` now writes the page beside
  the inputs it read (`<dir>/portfolio-brief.html`) instead of always
  overwriting the live dashboard under `$HOME`, regardless of `--dir`.
- **brush**: `trash_untracked.py` now vetoes, moves, and records one
  normalised path everywhere, so a `sub/../dev/local/keep.bin` spelling gets
  the same `protected path` refusal (and the same tracked-file protection) as
  the plain spelling, instead of bypassing containment and landing on a
  protected file.
- **brush**: on Windows, `trash_untracked.py` again refuses tracked files and
  anything under `dev/local`, `docs` or `.git`. It compared a backslash path
  against git's slash-separated names, so every one of those refusals silently
  passed and the file was trashed.
- **brief-portfolio**: escape every `<` in the collected JSON payload instead
  of only `</`, so a repo title or issue title containing `<!--<script>` can no
  longer move the HTML tokenizer into script-data-double-escaped state and
  blank the built page.
- **debrief-meeting**: escape every `<` in the collected JSON payload instead
  of only `</`, so a transcript turn containing `<!--<script>` can no longer
  move the HTML tokenizer into script-data-double-escaped state and blank the
  built page.
- **use-qwen**: dispatch a prompt that starts with `-` (a ledger checklist line
  like `- [ ] ...`) without `pi` misreading it as an unrecognized CLI flag and
  refusing to run. Such prompts now go to `pi` over stdin, byte-verbatim.
- **use-sonnet**: same fix as use-qwen above, for `claude --print` rejecting a
  hyphen-prefixed prompt as an unrecognized CLI flag. Such prompts now go to
  `claude` over stdin, byte-verbatim.
- **distil-memory**: write the memory file and the `MEMORY.md` index atomically,
  leaving no partial temp file behind when a write fails. The index is rewritten
  whole on every pointer upsert, so a process killed mid-write used to truncate
  it and lose every pointer line recorded before it, not just the one being
  added.
- **distil-memory**: carry a proposal's `dedup_error` through into the queue, so
  the approval walkthrough can warn that the proposal's new-versus-update
  verdict is not trustworthy. The field used to be dropped at ingestion, hiding
  the warning from the only person it was meant for.
- **distil-memory**: report queue and write errors from the `docket` and `write`
  command lines instead of raising a Python traceback. A refused decision or a
  missing memory store now prints its message to stderr and exits 1.
- **brief-portfolio**: keep collecting when the skill-metrics log exists but
  cannot be read. An unreadable `skills.jsonl` used to abort the whole run and
  discard every repo already collected; the audit-cadence rows now fall back to
  "never" and the brief still renders.
- **purge-devlocal**: stamp today's `.trash/<date>/` batch directory on every
  `--apply` run, not only when something was actually trashed. A run over an
  already-clean store used to leave no trace, so anything reading that
  directory as "when did this last run" could never advance. On a run that
  trashes nothing, the stamp is now written after the retention pass, so a low
  `--empty-trash-days` no longer deletes it again immediately.
- **distil-memory**: keep transcript text out of stderr when the cheap-tier
  judge times out. The timeout message used to be the raw
  `subprocess.TimeoutExpired` text, which carries the whole command line and so
  echoed back the slice being classified; it now names only the timeout
  duration.
- **distil-memory**: point the yield report at the proposals directory the run
  actually published. It used to name a fixed
  `dev/local/audit-results/proposals/`, which no run ever creates, so anyone
  following the report found nothing. A run that fails to publish now names no
  proposals directory at all.
- **distil-memory**: reject a proposal whose name leaves nothing safe to use as
  a filename, instead of ending the run. Because the name is model output, a
  name like `!!! ???` used to raise out of the whole run before the yield
  report was printed; it is now an ordinary reasoned discard, so the run still
  reports what it read.
- **distil-memory**: read the memory index once instead of checking for it and
  then reading it. In the window between the two calls an index that was merely
  absent could be reported as unreadable, which is the one distinction that
  decides whether a fact is typed as new or as an update.
- **distil-memory**: skip a candidate memory name that is not a plain filename
  stem, so a malformed index entry cannot read a file from outside the memory
  directory. A refused name is treated as absent, exactly like a stale index
  entry, so it cannot manufacture a dedup error either.
- **distil-memory**: skip a candidate whose file is a link out of the memory
  directory. The name rule above only reads the name, so an ordinary stem whose
  file in the plane pointed elsewhere still handed back another directory's
  bytes under a memory's name. Each path is now resolved before it is opened,
  and a link that stays inside the plane is still read in full.
- **distil-memory**: give every discard a reason. A model that ended its
  `DISCARD:` line without words used to leave a blank field in `discards.json`,
  which the run then reported as a discard nobody could act on; it now says the
  model stated no reason.
- **distil-memory**: skip the distil stage when triage failed, instead of
  publishing an empty proposals directory and reporting zero proposals. Zero
  means the stage ran and found nothing, so reporting it for a stage that never
  had any input misread a failed run as an empty one. Such a run now reports
  the distil counts as `n/a` and writes no directory.
- **distil-memory**: sanitise an update proposal's target stem the same way a
  new proposal's is sanitised, so an updated name carrying unsafe characters
  can no longer land under an unusable filename; and ship `write.py`'s
  documented `write --store` command line, which the approval walkthrough
  invokes to write an approved proposal from stdin.
- **distil-memory**: `docket.load()` now raises `QueueError` naming the
  corruption for an unreadable, empty, or structurally invalid review queue,
  instead of leaking a bare `JSONDecodeError`/`KeyError` that looked
  identical to a drained queue. This now covers a queue whose bytes are not
  valid UTF-8, which used to escape as an uncaught `UnicodeDecodeError` and
  crash `next` with exit 1 and empty stdout - byte-for-byte a drained queue -
  and a queue holding the JSON literal `null`, which used to be reported as
  an empty file rather than as a payload that is not the queue object.
- **distil-memory**: `docket.py`'s `next`, `cursor`, `start`, and `save`
  subcommands now exit 2 with the corruption named on stderr when the review
  queue is unreadable, instead of exiting 1 with empty stdout exactly like a
  drained or capped queue. `decide` keeps its exit 1 for a refused decision
  against a readable queue, but also now exits 2 when the queue itself is
  unreadable - and it reads the queue once instead of twice, so a corruption
  arriving mid-command can no longer come back as a refused decision.
- **distil-memory**: `save` now derives its default queue from
  `--proposals-dir`'s parent instead of walking up from the working
  directory when `--queue` is omitted, so the queue follows the proposals
  it describes rather than the shell it was invoked from. This changes
  where an existing `save` call with no `--queue` writes; `start`, `next`,
  `decide`, and `cursor` keep the cwd walk.
- **create-skill**: `validate_skill.py --help` and `-h` now print usage and
  exit 0, instead of treating the flag as a path and dying with
  `[ERROR] Path not found: <repo>/--help`.
- **create-skill**: the scaffolder's printed step 3 now names the
  interpreter-prefixed union validator
  (`python3 ~/.agents/skills/create-skill/scripts/validate_skill.py <dir>`),
  instead of the Claude-only `~/.claude/skills/...` form that
  `braid --no-claude` never creates.
- **catchup**: read the keepers from `dev/local/meta/` and write the capsule
  there, falling back to the older root path only on an unmigrated store. The
  root compat symlinks are gone, so the previous root-only paths would have
  minted a second capsule that nothing reads.
- **catchup-upstream**: look for and delete the legacy upstream cursor at both
  `dev/local/meta/` and the older root path.
- **use-qwen**: `promote-default.sh` rewrites its files on Linux too. It used
  the BSD spelling `sed -i ''`, which GNU sed reads as two filenames, so every
  literal-id replacement failed with "can't read s|...|" and a promotion left
  the files untouched. Now edits through a temp file and writes back with
  `cat`, preserving the mode of the executable test script it rewrites.
- **create-skill**: drop the `PERMISSION_BINARIES` allowlist from the validator.
  Every entry was extensionless while the check it fed only flags script
  suffixes, so the two conditions were mutually exclusive and the list could
  never change a verdict - it just published one machine's permission config,
  private tool names included. A test now pins the real rule: a script suffix
  is flagged, an extensionless binary path is not, whatever it is called.
- **skills**: replace hardcoded home paths with the portable
  `~/.agents/skills/<name>/` form, so helper scripts resolve on any machine.
- **create-skill**: restore the `${CLAUDE_SKILL_DIR}` placeholder that a
  rendered save had replaced with an absolute path.
- **create-skill**: run the validator acceptance test against this repository
  instead of a machine-specific skills directory, and exempt
  `~/.agents/skills/` from the bare-script-path lint.
- **convene-council**: drop the dead pointer to a `run-autopilot` reference
  file that moved to the autopilot plugin.
- **skills**: describe the personal-runtime compatibility class without naming
  the author, which also removes the collision with the autopilot reviewer
  persona of the same name.
- **explain-interactively**: lead the description with its trigger, and clone a
  GitHub source into the session scratchpad instead of `/tmp`.
- **explain-interactively**: `build.sh` takes the course directory as an argument
  and resolves every path from it, so assembling no longer depends on the caller
  having changed into the course directory first. It refuses, without writing,
  when the argument is missing or the directory has no `modules/`.
- **python-testing**, **rust-patterns**: restore the rulings the plugin twins
  fixed, which the first import had carried over in their thinned form.
- **apply-design-system**: rename `design-system` to match its strunk twin,
  replace the superseded body, and ignore the name so Claude Code stops loading
  a second, contradictory design skill alongside the plugin one.
- **gateguard**: point at the aegis hook with a marker that cannot half-resolve,
  replacing a `${CLAUDE_PLUGIN_ROOT}` that expands to nothing off Claude Code.
- **use-codex**, **use-gemini**, **use-sonnet**: ship the helper scripts. They
  carry no Claude coupling, so publishing them as documentation was wrong, and
  it broke a path Codex's own rules file allow-lists. Their SKILL.md now points
  at `~/.agents/skills/<name>/scripts/`, which resolves on every host.
- **work**: the qwen helper paths in the documentation copy resolve again. They
  named `~/.agents/skills/use-qwen/` while `use-qwen` sat outside the union, so
  all three pointed at nothing. Publishing `use-qwen` here fixes it at the
  source; the copy is byte-identical to the released plugin again.

[Unreleased]: https://github.com/buvis/agent-skills/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/buvis/agent-skills/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/buvis/agent-skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/buvis/agent-skills/releases/tag/v0.1.0
