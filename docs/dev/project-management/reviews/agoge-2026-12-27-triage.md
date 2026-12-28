# Triage of the agoge report of 2026-12-27

Decided 2026-12-27 on branch `bugfix/debrief-backlog`, step 2 of the lane plan.

Sources:

- `docs/dev/project-management/audit-results/agoge-2026-12-27.md`: 49 findings (4 HIGH, 18 MEDIUM, 27 LOW). Git ignores the file.
- Two deferred review items of this lane: 00220-c1-1 and 00219-c1-1.

Rule: an item gets work only when it is real (it happened, or it is on a path in use today), its harm is larger than its work, and nothing covers it. Findings about `debrief-meeting` are fixed on this branch. Findings about other skills become a PRD or are dropped. No finding needed a decision of the user.

"Checked" says how the claim was tested in this triage. "Test" means that a new regression test failed on the old code and passes on the new code. "Prototype" means that a throwaway build showed that the fix works. "Read" means that the code was read and agrees with the claim. "Report" means that the evidence of the report was accepted and not run again.

## Fixed on this branch

| Finding | Fix | Checked |
|---|---|---|
| 1 HIGH | Ticks belong to the words of one transcript, and in it to an owner and an action text. The title no longer decides | Test |
| 5 | `build.py` checks the type of each value that the page uses, and names the file and the key | Test |
| 6 | Escaped characters are decoded in VTT, SRT and Word text | Test |
| 10 | The Word reader keeps line breaks and tabs, and knows both layouts of a Teams export | Test, and public sample files |
| 11 | The Webex line with a name and an ID above the time gives the speaker | Test, and a public sample file |
| 12 | A guessed owner is marked `unsure` on the page and in both copy formats | Test |
| 13 | The spoken due date stands below the exact one | Test |
| 14 | The Brief has an "Answered" section | Test |
| 15 | Topic notes have their own section, with or without timecodes | Test |
| 16 | A turn is cut after 60 seconds. Speaker statistics still count the whole turn | Test |
| 17 | Names use the ink colour, and a dot carries the speaker colour | Test, and screenshots |
| 18 | The timeline has one row for each kind of item | Test, and screenshots |
| 23 | The page text is complete before the old file is opened for writing | Test |
| 24 | Lists use the object as key, not the id | Test |
| 25 | A clock text as timecode is refused with the key and the expected type | Test |
| 26, in part | `NaN` and `Infinity` are refused. The rest is under "Dropped" | Test |
| 27 | Each error of a damaged Word file ends in one line | Test |
| 28 | UTF-16 with a byte-order mark is read. Another encoding is refused by name | Test |
| 29 | A byte-order mark is removed | Test |
| 30, 31, 32, 00219-c1-1 | One rule for names, see below | Test |
| 00220-c1-1 | `transcript.json` is written as UTF-8 | Test |

### The rule for speaker names

- Two labels join only when they share a whole word. `J. Smith` and `S. Jones` stay two speakers (00219-c1-1). `B. Baker` and `Bob Baker` join (30).
- A label with fewer initials is handled first, and a role such as "(Guest)" does not count as a name. The full name wins over the initial (32).
- "Cleanup applied" names each label that the page replaced (31).
- When an initial fits two people, it joins the one with more cues, over all spellings of the name.

### Found during the work

- The strip "who is talking" had gaps while one person spoke for a long time. It now counts from the cues. Test.
- A code review of the changes gave five more defects, all fixed: a timecode on the cut between two turns, a speaker name with speech on its line in a Word file, a tick that was lost when a new extract changed the ids, an initial that fits two people, a decision without a title. Test for each.

## Moved to a PRD

The PRDs are in `docs/dev/project-management/prds/backlog/`.

| Finding | PRD | Checked |
|---|---|---|
| 2 HIGH, 3 HIGH, 22 | 00237, Confluence importer | Prototype on Python 3.10, 3.13 and 3.15 |
| 4 HIGH, 19, 20, 21 | 00238, Word and Markdown converters | Prototype on Python 3.10 |
| 43, 44 | 00239, image embed step | Read |
| 7 | 00240, brush integrity check | Reproduced: `git fsck` exits 16 on a stale commit graph, and 0 with the option |
| 9 | 00241, brush and key backups | Prototype of the name rule on 12 names |
| 8, 41 | 00242, purge-devtmp failure reports | Read |

PRDs 00237, 00238 and 00239 wait for 00234, because it changes the same scripts.

## Covered elsewhere

| Finding | Where |
|---|---|
| 47 | `master` commit b4c0c442 restored the missing changelog lines |

## Dropped

| Finding | Reason |
|---|---|
| 26, the rest | Only a `transcript.json` that was edited by hand has this shape. `parse.py` writes the file |
| 33 | Needs a file that somebody made to be slow. The Word part of it is gone with the new reader |
| 34 | Needs control codes in a file name or in a key that the model writes. The report calls it weak |
| 35 | It costs some scrolling. No wrong content is shown |
| 36 | brush never selects such a folder. Somebody must name its path |
| 37 | Needs an accented name with a junk ending. `git restore` brings the content back |
| 38, 39 | Rare states of a repository. No commit is lost |
| 40 | Needs the same folder in the trash twice. The file is misplaced, not lost |
| 42 | The report could not confirm it |
| 45, 46 | Need a wrong option on the command line. Nobody met the case |
| 48 | The user has the script, and the skills are the user's own |
| 49 | The autonomy rules of the user already say who reviews the document |

Checked: "Read" for 26, 33, 34 and 35, "Report" for the others.

## Restore commands of the report

Rejected. The report proposes to restore commits that it did not find on its branch. They are on `origin/master` (checked 2026-12-27).

## Limits

- The speaker and time layouts were checked with public sample files, not with an export of the user.
- A Teams export without end times gives a talk time of 0. That was so before, and it is not a finding.
