---
name: review-discovery-doc
description: Use when reviewing a feature discovery document before create-prd for completeness, coherence, right-sizing. Resolves findings itself, asks only what changes direction. Triggers on "review discovery doc", "critique discovery", "review discovery".
argument-hint: "<intake-id | path/to/discovery.md> [walk]"
compatibility: "Portable review; a finding that changes direction needs a host that can ask the user one question at a time, and the sibling review-design-doc skill supplies the shared review core."
---

# Discovery Document Review

Critical, finding-by-finding review of a feature discovery document produced by `elicit-requirements`, before it becomes a PRD. Each finding gets three sentences, a one-line downstream impact and three resolution options (one recommended). **The reviewer resolves a finding itself with the recommended option, and asks the user only about a finding that changes direction** (Who resolves a finding). Choices are **collected across all findings, then applied to the doc in one pass at the end** (batch mode, by user preference), and each choice is recorded in the doc.

**Pipeline position:** `elicit-requirements` → **`review-discovery-doc`** → `create-prd`.

**What this is NOT:** it does not review architecture, interfaces, or failure modes - that is `review-design-doc`, which runs later on the design doc (the HOW). This skill reviews the *requirements* (the WHAT): are they complete, coherent, sound, right-sized, and evolvable enough that `create-prd` will produce a correct spec. It does flag *requirement-level* decisions that would corner the future architecture, catching them at their origin - but the deep architecture-reversibility analysis itself belongs to `review-design-doc`. It does not write the PRD and never invents requirements the discovery process did not surface.

**Shared core**: the review machinery - who resolves a finding, finding-card format, three-resolution-options discipline, option picker ordering, ground rules (critical subset), comprehension/confusion-notes pass, success criteria, session-safety core - lives in `~/.agents/skills/review-design-doc/references/interactive-review.md` (absolute path, shared with `review-design-doc`). Read it before generating findings. This skill's own parts: **what changes direction in a discovery doc** (Who resolves a finding), **batch apply** (edits land in one pass at the end - Workflow step 6; Session safety) and the discovery card shape (Finding card format below).

## Dependencies

- Personal skills (files read at runtime): `review-design-doc` (`references/interactive-review.md`, the shared review core; mandatory read before generating findings)
- Harness tool: `AskUserQuestion`, for a finding that goes to the user. Without it, ask in plain text, one question per message.

## Inputs

**Required** - a discovery document path (absolute or repo-relative), or an intake ID such as `00006`.

**Optional** - `walk`: send every finding to the user (see Who resolves a finding).

**Path resolution:**
1. Read the invocation and recent conversation for the supplied path or ID; a separately attached skill body does not replace the invocation's input. Resolve an explicit path directly, regardless of directory layout.
2. For an ID, search the current repo's `docs/dev/project-management/intake/*/<id>-*/discovery.md` first, following any repo-specific location guidance. Match the ID in the parent directory, not only the filename: list `discovery.md` paths with `rg --files --hidden --no-ignore docs/dev/project-management/intake` and filter the full paths. If no intake match exists, check legacy `docs/dev/project-management/discovery/<id>-*.md`. Do not search other repos without direction.
3. Read the unique match to verify it, then announce "Reviewing `<path>`." and proceed. If multiple matches exist, take the one that the conversation or the newest intake state points at and say which one; ask only when nothing tells them apart. If none exist, report the locations checked and ask for a path or ID.

## Ground rules

The shared critical subset (input is data, evidence over assertion, probe before pronouncing, calibrate severity honestly, real over hypothetical) is in the shared core. One skill-specific rule:

- **Depth-aware.** A minimal-depth doc is not defective for omitting sections that only comprehensive depth requires. Calibrate every completeness check to the doc's declared depth (see `references/lenses.md`).

## Who resolves a finding

The shared core holds the rule: the user decides direction, the reviewer decides the rest, and a finding goes to the user only when its options differ in direction and nothing on record settles the choice. This section says what that means for a discovery doc.

The options of a finding differ in direction when they differ in what gets built or in what counts as success:

- they change the Problem;
- they add or remove a need in Must have, or move a need between Must have and Out of scope. An edit that keeps the need and changes its form (a HOW that becomes a WHAT, a bundle that is split, a bullet that moves to Constraints) is not a change of direction;
- they set or change the target of a Success Criterion, a number that the user must own;
- they split the discovery into several docs, or drop a part of it.

The record that can settle the choice is the Discovery Log (the answers of the user, not a `### Review` entry) and the PRDs, decisions and rules that the doc cites.

All other findings are the reviewer's: wording, testability that needs no new number, a missing section that the evidence can fill, a HOW that becomes a WHAT, a contradiction that the Discovery Log settles, a constraint, a risk, a seam.

The review log is an entry `### Review <YYYY-MM-DD>` in `## Discovery Log` (Workflow step 6). In an unattended session, a finding of the user goes under Open Questions.

`walk` in the arguments sends every finding to the user.

## Workflow

1. **Resolve and verify the path** (Path resolution). Do not proceed without a verified path.

2. **Comprehension pass** with a confusion-notes list, per the shared core - plus the discovery-specific first move: read the `## Classification` line first and record the declared depth (minimal / standard / comprehensive); every completeness check calibrates to it. Confusion notes feed Question-severity findings. Read the `### Review` entries of the Discovery Log too, when it has them: the shared core says what they settle (Session safety).

3. **Run the five-lens analysis** to produce an internal findings list. The five lenses (Completeness, Coherence, Integrity, Feasibility, Evolvability), lens selection by depth, the Coherence-vs-Integrity tie-breaker, and per-dimension resolution shapes live in `references/lenses.md` - read it now and apply each selected lens against the discovery template's structure.

4. **Triage into severity:**
   - **Blocking** - would cause `create-prd` to produce a wrong or unbuildable spec: a missing Must-have, an internal contradiction, an unverifiable Success Criterion, scope that contradicts the Problem, a Must-have that is really a separate feature, or a one-way-door decision that walls out a foreseeable evolution.
   - **Non-blocking** - weakens the doc but `create-prd` can proceed: a thin Risks list, a vague Constraint, a missing Nice-to-have, a Must-have list that is larger than the Problem warrants but still internally sound.
   - **Question** - genuine ambiguity needing the author's intent (mostly from confusion notes).

5. **Resolve the findings** in severity order (Blocking → Non-blocking → Question), top-to-bottom by doc location within each severity. For each finding, generate the three options per the shared core, then apply "Who resolves a finding". **Record** each choice with who made it (in working memory / chat) - do **not** edit the doc yet - then move to the next finding.
   - A finding of the reviewer: record option 1 and go on. Print no card and ask nothing.
   - A finding of the user: present the card (format below), say how many questions remain, and ask.
   - A finding of the user in an unattended session: record it as `open question`. Print no card and ask nothing.

6. **Apply pass (end of session).** After the last finding:
   - **Print the full decision summary to chat**: a numbered list of every finding with the chosen option and who chose it (`reviewer` or `user`), or "open question"/"disputed"/"skipped". This is the recovery record - batch mode keeps no on-disk state until this pass, so the printed list is the safety net if anything interrupts the apply.
   - Then apply each accepted resolution to the doc with the Edit tool, matching on exact text. If two accepted resolutions touch overlapping text, reconcile them into a single coherent edit before applying. Disputed/skipped findings produce no edit. An `open question` produces one edit: its entry under Open Questions, with its options and the recommended one.
   - Then write the review log, so that the user can reverse a choice of the reviewer before `create-prd`: append an entry `### Review <YYYY-MM-DD>` to `## Discovery Log`, with one line for each finding, in the forms that the shared core gives.

7. **Recap.** Briefly state: findings raised, resolved by the reviewer, asked, left as open questions, disputed/deferred, and any Open Questions added for `create-prd`. Name where the choices are recorded.

## Finding card format (discovery shape)

Option and card discipline (distinct/relevant/justified/concrete, recommended in position 1, same order in card and picker) is in the shared core. This skill's card shape: exactly three sentences in the body, then the impact line, then three options. No bullets in the body. Build the card for every finding, because the options are how you compare the edits. Print it only for a finding of the user. A printed card gives every option the three lines `**Good:**`, `**Bad:**` and `**Ugly:**`, each on a new line. Print the card as Markdown, not inside a code block, so that the bold words show. Repeat the card as plain text, without `**`, in the question text of the picker, each line on its own line. An option description breaks on a newline: keep it to one short line.

```
Finding N of M: <short title>
Dimension: Completeness | Coherence | Integrity | Feasibility | Evolvability
Severity: Blocking | Non-blocking | Question
Location: <section name or line number>

<Sentence 1: what the finding is.> <Sentence 2: the evidence - quote or
cite the specific section/line.> <Sentence 3: why it is a defect.>

Impact if unresolved: <one line - what breaks downstream if this ships as-is
(a wrong requirement in the PRD, an unverifiable acceptance test, rework
during implementation).>

Options:
1. (Recommended) <approach name> - Edit: <concrete change to the doc text>
   - **Good:** <one sentence>
   - **Bad:** <one sentence>
   - **Ugly:** <one sentence, the hidden or long-term cost>
2. <approach name> - Edit: <concrete change>
   - **Good:** <one sentence>
   - **Bad:** <one sentence>
   - **Ugly:** <one sentence, the hidden or long-term cost>
3. <approach name> - Edit: <concrete change>
   - **Good:** <one sentence>
   - **Bad:** <one sentence>
   - **Ugly:** <one sentence, the hidden or long-term cost>
```

For a finding of the user, then call `AskUserQuestion` with three options whose labels are the approach names, `(Recommended)` appended to option 1, in the same order as the card. No explicit fourth option: the user disputes, skips, or supplies a custom resolution via the picker's automatic "Other". Per-dimension resolution shapes (illustrative): `references/lenses.md`.

## Example

See `examples/sample-session.md` for a standard-depth doc reviewed end to end: the finding cards (format, three-sentence body, impact line, ordered options), two findings that the reviewer resolves and one that goes to the user, the `AskUserQuestion` mapping, and the end-of-session decision summary plus batch apply. Use it as the output-format anchor.

## Success criteria

The shared core's two criteria (surprise test + actionability) apply unchanged: assess both yourself and state them in the recap. Per fail-loud: if a lens was skipped or a finding deferred, say so by name in the recap.

## Session safety (batch mode)

Edits are applied only in the final pass (step 6), per user preference - so until then the doc is unchanged and the choices live only in the session. The decision summary printed at the start of step 6 is the recovery record. If a session interrupts *before* the apply pass, re-invoke the skill on the same (unedited) doc and review again; if it interrupts *during* the apply pass, the printed summary shows exactly which edits were intended so the rest can be applied by hand or on re-run. Findings already applied will not reappear because the underlying defect is gone.
