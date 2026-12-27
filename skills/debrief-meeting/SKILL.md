---
name: debrief-meeting
description: Use when turning a meeting transcript (Teams/Webex/Zoom VTT, SRT, DOCX, TXT) into a self-contained interactive HTML debrief - agenda, notes, actions, decisions as ADRs, speaking share, timeline. Triggers on "debrief meeting", "process transcript".
compatibility: "Portable; a self-contained transcript parser and Svelte app needing only python3 and, to rebuild the template, npm. Parsing is stdlib-only, so a host that can run a script and write a file can run it."
---

# Debrief Meeting

Turn a raw meeting transcript into `<transcript>-debrief/debrief.html`: one
self-contained Svelte SPA with the agenda, notes, action items, decisions
rendered as ADRs, participants and their speaking share, a clickable timeline,
and the cleaned transcript. Every extracted item carries the timecode it came
from, and clicking it jumps to that moment in the transcript.

## Dependencies

- CLIs: `python3` (stdlib only - DOCX is unzipped with `zipfile`).
- Path: `~/.agents/skills/debrief-meeting/assets/template.html` - the pre-built SPA. Missing
  it means `build.py` exits; rebuild per the maintenance section.
- Optional: `npm` plus node, only for the maintenance-only SPA rebuild.
- Privacy: the debrief lands next to the input transcript and contains the full
  meeting. Treat it as confidential; never commit it to a repo.

## Workflow

### 1. Normalize (deterministic)

```bash
python3 ~/.agents/skills/debrief-meeting/scripts/parse.py /path/to/transcript.vtt
```

Reads `.vtt` (also Webex, which names the speaker above the time), `.srt`,
`.docx` (both Teams Word exports) and plain text (including the Teams "copy
transcript" layout and `[00:12:34] Name: text`). Writes
`<transcript>-debrief/transcript.json`. Override the location with `--out DIR`.
A `.docx` whose document part unpacks to more than 200 MB is refused, and so is
text that is neither UTF-8 nor UTF-16 with a byte order mark: convert it first.

It canonicalises speaker names (`Rivera, Alex` / `A. Rivera` / `Alex Rivera
(Guest)` collapse into one person), drops the growing duplicate lines live
captions emit, merges cues into turns, and computes speaking stats, the
turn-taking matrix and per-slot participation. One person who keeps talking gets
a new turn about every minute, so that a timecode lands near its words; the
speaking stats still count that speech as one turn. Report any `WARN` lines to
the user verbatim - "no timecodes", "only one speaker" and "unattributed speech"
all mean the page will be thinner than usual.

- An initial joins a full name only when the rest of the name is equal:
  `J. Smith` and `S. Jones` stay two people. With two full names that fit,
  `A. Rivera` joins the one who speaks more often. Check the `speaker-merge`
  entries in `corrections` when a meeting has such names.
- A Teams Word export opens with the meeting title and date. They arrive as a
  first turn by `Unknown`: use them for `meta`, and tell the user that this is
  the unattributed speech.

### 2. Correct and extract (model step)

Read `transcript.json` - not the raw file; it is smaller and already cleaned -
and write `extract.json` next to it. Every field is optional: the page hides
sections it has no data for. **Omit a key rather than inventing content.** An
empty text or `null` also reads as "no data". Keep the types shown here: `build.py`
refuses a list, number or `true`/`false` that is written as something else.

```json
{
  "meta": {"title": "", "date": "2026-08-06", "platform": "Teams", "type": "design review",
           "purpose": "one line", "attendees_not_speaking": ["Name"]},
  "tldr": ["3-5 bullets a reader can act on without the rest"],
  "summary": "paragraphs separated by blank lines",
  "agenda": [{"title": "", "planned": true, "t": 0, "end": 300,
              "coverage": "full|partial|skipped", "note": ""}],
  "topics": [{"id": "t1", "title": "", "t": 0, "end": 300, "summary": "", "notes": [""]}],
  "decisions": [{"id": "d1", "title": "", "t": 0, "status": "made|deferred|blocked|revisit",
                 "decision": "", "decider": "", "context": "",
                 "alternatives": [{"option": "", "why_not": ""}], "consequences": [""],
                 "confidence": "high|medium|low", "quote": ""}],
  "actions": [{"id": "a1", "action": "", "assignee": "", "assignee_confidence": "high|medium|low",
               "due": "2026-08-13", "due_raw": "next Friday", "t": 0,
               "priority": "high|normal|low", "status": "new|in-flight|blocked",
               "blocked_by": "", "quote": "", "confidence": "high|medium|low"}],
  "questions": [{"q": "", "asked_by": "", "t": 0, "answered": false, "answer": "", "owner": ""}],
  "risks": [{"risk": "", "raised_by": "", "t": 0, "severity": "high|medium|low",
             "mitigation": "", "addressed": false}],
  "blockers": [{"what": "", "owner": "", "t": 0, "depends_on": ""}],
  "assumptions": [{"assumption": "", "by": "", "t": 0, "validated": false}],
  "disagreements": [{"topic": "", "positions": [{"who": "", "stance": ""}], "t": 0,
                     "resolved": true, "resolution": ""}],
  "entities": {"people": [{"name": "", "role": "", "org": ""}], "teams": [""], "systems": [""],
               "tools": [""], "vendors": [""], "documents": [""], "tickets": [""], "links": [""],
               "metrics": [{"label": "", "value": "", "t": 0}]},
  "glossary": [{"term": "", "expansion": "", "definition": "", "t": 0}],
  "quotes": [{"text": "", "who": "", "t": 0, "why": ""}],
  "followups": [{"what": "", "when": "", "who": ""}],
  "quality": {"on_topic_ratio": 0.8, "tangents": [{"t": 0, "what": ""}], "notes": [""]},
  "dynamics": ["observations about who drove, who went quiet, who was talked over"],
  "email": "draft follow-up email, plain text",
  "corrections": [{"from": "sequel server", "to": "SQL Server", "reason": "ASR", "turn": 12}]
}
```

**Corrections come first.** `corrections` are case-insensitive whole-word
replacements applied across every turn (add `"turn": N` to limit one to a single
turn). Use them only where the transcript is provably wrong: mangled product
and person names, acronyms, numbers contradicted elsewhere in the meeting.
Never rewrite meaning, never tidy grammar - the original wording stays one
toggle away on the page, and every replacement is listed under "Cleanup
applied". `build.py` warns when a correction matches nothing, which usually
means you guessed the misspelling.

Rules for everything else:

- **Ground every item in a timecode.** `t` is seconds from `transcript.json`.
  An item without a `t` still renders but loses its link back to the evidence.
- **Distinguish a commitment from a musing.** "I will talk to reporting before
  Friday" is an action. "Someone should probably look at that" is not - it is
  an open question or a risk.
- **Resolve relative dates** against `meta.date` and put the result in `due`,
  keeping the words actually spoken in `due_raw`.
- **Say when you are unsure.** `confidence: "low"` renders as an "unsure" badge on
  the item, and `assignee_confidence: "low"` as one beside the owner, also in the
  Markdown and CSV copies. That is far better than a confident wrong assignee.
- **A decision needs a decider or an explicit non-decision.** If the room drifted
  without concluding, that is `status: "deferred"`, not a made decision.
- **Alternatives are what makes an ADR worth having.** Record the option that
  lost and why; an ADR with no rejected option is just a note.
- **Agenda coverage is a finding.** A planned item that never got discussed
  (`coverage: "skipped"`) is one of the most useful things on the page.
- **Prefer fewer, sharper items.** Twelve vague actions are worth less than four
  real ones.

Also worth extracting when the meeting has it: unvalidated assumptions stated as
fact, positions that never converged, jargon a newcomer would not follow,
numbers and estimates, tickets and links mentioned aloud, praise worth
repeating, and anything that needs escalating.

### 3. Build and open

```bash
python3 ~/.agents/skills/debrief-meeting/scripts/build.py /path/to/transcript-debrief
open /path/to/transcript-debrief/debrief.html   # attended only
```

`build.py` applies the corrections, injects `{transcript, extract, extract_ran}`
into the template and writes `debrief.html` beside the JSON (`--out FILE` to
redirect).
It works without `extract.json` - you get the transcript view only, and it says
so. It also warns about unknown keys in `extract.json` at every level, which is
how a typo like `action_items` or `actions[].task` gets caught instead of silently
rendering nothing. A value of the wrong type stops the build with one line that
names it (`actions[2].t`): correct `extract.json` and build again. A failed build
leaves an earlier `debrief.html` as it was.

`open` needs a desktop session. In an unattended run (`CLAUDE_UNATTENDED=1`),
skip it and report the written path.

## What the page shows

Brief (glance tiles, TL;DR, notes, agenda coverage, open and answered questions,
follow-up email) · Timeline (one row of pins each for decisions, actions, questions
and risks, topic gantt, who-is-talking strip, topic notes) · Actions (filter by
owner, tick off, copy markdown or CSV) · Decisions
(each expandable into a copyable ADR) · People (speaking share, pace, questions,
interruptions, turn-taking matrix) · Transcript (search, filter by speaker,
original-wording toggle) · Insights (risks, blockers, assumptions, disagreements,
quotes, numbers, jargon, cleanup log).

The browser remembers the ticked actions per transcript, so they survive a rebuild
with a new `extract.json`. An action whose wording or owner changed starts without
a tick.

## Tests

```bash
npm --prefix ~/.agents/skills/debrief-meeting/app install
python3 -m pytest ~/.agents/skills/debrief-meeting/scripts -q
npm --prefix ~/.agents/skills/debrief-meeting/app test
```

The npm run includes a jsdom smoke test that mounts the built
`assets/template.html` and drives every tab, so it fails if the template and the
payload shape drift apart.

## Rebuilding the SPA template (maintenance only)

Needed after changing `app/` sources or dependencies. CI fails when the
committed template differs from a fresh build:

```bash
npm --prefix ~/.agents/skills/debrief-meeting/app install
npm --prefix ~/.agents/skills/debrief-meeting/app run build
cp ~/.agents/skills/debrief-meeting/app/dist/index.html ~/.agents/skills/debrief-meeting/assets/template.html
npm --prefix ~/.agents/skills/debrief-meeting/app test
```
