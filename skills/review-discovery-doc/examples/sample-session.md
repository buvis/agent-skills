# Sample session: review-discovery-doc

A standard-depth discovery doc reviewed end to end. This anchors the output format: the finding card, the three-sentence body, the impact line, the ordered options, who resolves each finding, the `AskUserQuestion` mapping for the one finding that goes to the user, and the end-of-session decision summary plus batch apply. It is illustrative, not a transcript to copy verbatim.

## The doc under review

`docs/dev/project-management/discovery/00007-notification-digest.md` (excerpt):

```markdown
# Discovery: Notification Digest

## Classification
Depth: standard | Date: 2026-06-28

## Problem
Users get one email per event. The volume is overwhelming, so they mute
notifications entirely and then miss the ones that matter.

## Requirements
### Must have
- Batch events into a periodic digest email.
- Send the digest via SendGrid.
- Let users pick digest frequency: hourly, daily, or weekly.
- Group events by project and by type in the digest.
### Nice to have
- Per-project frequency overrides.
### Out of scope
- SMS and push digests.

## Success Criteria
- Digest emails are well received by users.

## Risks
- A digest could itself become noisy if a project is very active.

## Open Questions
- Should muted projects still appear in the digest?

## Discovery Log
### Q1: How do users control volume today?
**Answer**: Only an all-or-nothing global mute.
```

Declared depth is **standard**, so all five lenses run as full passes.

## Findings, resolved in severity order

Severity order: Blocking, then Non-blocking, then Question. Top-to-bottom by doc location within each severity. Choices are recorded, not applied yet.

The reviewer builds a card for each finding, because the options are how it compares the edits. It prints a card only for a finding that goes to the user. All three cards are shown here to anchor the format.

---

```
Finding 1 of 3: Vendor named as a requirement
Dimension: Integrity
Severity: Blocking
Location: Requirements > Must have, bullet 2

This Must-have states "Send the digest via SendGrid", which is a HOW, not a
WHAT. The need is "deliver the digest by email"; SendGrid is one
implementation of it, and that choice belongs to design-solution. Pinning a
vendor at discovery both mis-states the requirement and bakes in a one-way
door (it also trips Evolvability, but the root defect is the requirement's
form, so it is filed under Integrity to avoid double-flagging).

Impact if unresolved: the PRD inherits a vendor lock-in as a hard
requirement, and switching providers later reads as a scope change rather
than an implementation detail.

Options:
1. (Recommended) State the need - Edit: replace bullet with "Deliver the
   digest by email."
2. Demote to Constraint - Edit: remove the bullet; add under Constraints
   "Email delivery uses SendGrid (existing account)" with a one-line reason.
3. Defer - Edit: remove the bullet; add under Open Questions "Which email
   provider? Decide in design."
```

**Who resolves:** the reviewer. All three options keep the need "deliver the digest by email", so none changes what gets built, and the Discovery Log does not name SendGrid, so no answer of the user is dropped. No card is printed and nothing is asked.

**Recorded:** option 1 (reviewer).

---

```
Finding 2 of 3: Success criterion is not measurable
Dimension: Integrity
Severity: Blocking
Location: Success Criteria, bullet 1

"Digest emails are well received by users" is not falsifiable - there is no
metric and no threshold. "Well received" cannot be tested, so no acceptance
check can be written against it. The Problem already names the real outcome:
fewer people mute notifications, which is measurable.

Impact if unresolved: create-prd has no acceptance bar, so the PRD ships with
an untestable success criterion and "done" becomes a matter of opinion.

Options:
1. (Recommended) Tie to the Problem metric - Edit: replace with "Global mute
   rate drops by at least 30% within 60 days of launch."
   - **Good:** It measures the outcome that the Problem names.
   - **Bad:** The result arrives only 60 days after launch.
   - **Ugly:** Other changes can move the mute rate and hide the effect of the digest.
2. Use an engagement metric - Edit: replace with "Digest open rate is at
   least 40%."
   - **Good:** The open rate is visible soon after launch.
   - **Bad:** An opened digest does not show that users like it.
   - **Ugly:** The team can tune subject lines and still lose users to muting.
3. Open question - Edit: replace with "Global mute rate drops by a target
   that is not set yet."; add under Open Questions "What is the target
   mute-rate reduction? Set the number before PRD."
   - **Good:** No number is invented today.
   - **Bad:** The criterion cannot be tested yet.
   - **Ugly:** The PRD can ship with the gap if nobody returns to it.
```

**Who resolves:** the user. The options set the target of a Success Criterion, and the Discovery Log holds no number. The card is printed with the line "This is the only question of this review."

`AskUserQuestion`: option 1 `Tie to Problem metric (Recommended)`, option 2 `Engagement metric`, option 3 `Open question`. ("Other" = dispute or custom.)

**Recorded:** option 3 (user: wants to set the number during create-prd).

---

```
Finding 3 of 3: Frequency leaves no room for the named override
Dimension: Evolvability
Severity: Non-blocking
Location: Requirements > Must have, bullet 3

Frequency is stated as one setting per user, yet the Nice-to-have
"per-project frequency overrides" names the next step: a frequency per
project. A requirement that reads as one value per user invites a data model
with no place for that override, so adding it later means a migration rather
than an extension. This is an evidence-backed lock-in (the Nice-to-have is
the named, foreseeable evolution), not speculation.

Impact if unresolved: the override feature later forces a migration of every
stored frequency value, turning an additive change into a redesign.

Options:
1. (Recommended) Word it as a default - Edit: replace with "Let users pick a
   default digest frequency: hourly, daily, or weekly."
2. Model as an open schedule - Edit: replace with "Let users set digest
   frequency from an extensible schedule (presets hourly, daily, weekly to
   start)."
3. Force the seam in design - Edit: add under Open Questions "Will frequency
   vary per project? If so, design must not store one value per user."
```

**Who resolves:** the reviewer. The Must-have stays "let users pick the frequency"; only its wording changes. Option 1 is the smallest edit that keeps room for the override that the doc names. Option 2 adds a seam for custom schedules, a case that nobody named, so it cannot stand first.

**Recorded:** option 1 (reviewer).

## End of session: decision summary, then batch apply

Per batch mode, the summary is printed to chat first (the recovery record), then the edits are applied.

```
Decision summary (3 findings):
1. Vendor named as a requirement (Integrity, Blocking) -> option 1: state the need (reviewer)
2. Success criterion not measurable (Integrity, Blocking) -> option 3: open question (user)
3. Frequency leaves no room for the named override (Evolvability, Non-blocking) -> option 1: word it as a default (reviewer)
Disputed/skipped: none.
```

Then the Edit tool applies each accepted resolution, matching exact text:

- Bullet 2 of Must-have -> "Deliver the digest by email."
- Success Criteria bullet 1 -> "Global mute rate drops by a target that is not set yet."; Open Questions gains "What is the target mute-rate reduction? Set the number before PRD."
- Bullet 3 of Must-have -> "Let users pick a default digest frequency: hourly, daily, or weekly."

Two of these touch the Must-have list but different bullets, so no reconciliation is needed. If two accepted resolutions had edited the same bullet, they would be merged into one coherent edit before applying.

Last, the choices go into the doc, one line for each finding, where the user can reverse a choice of the reviewer before `create-prd`:

```markdown
## Discovery Log
### Q1: How do users control volume today?
**Answer**: Only an all-or-nothing global mute.
### Review 2026-06-29
- Vendor named as a requirement: stated the need. Decided by the reviewer. Why: SendGrid is a HOW, and the choice belongs to design. Other options: demote to Constraint; defer.
- Success criterion is not measurable: open question. Decided by the user.
- Frequency leaves no room for the named override: worded as a default. Decided by the reviewer. Why: the Nice-to-have names per-project overrides, not custom schedules. Other options: open schedule; force the seam in design.
```

## Recap

3 findings raised (2 Blocking, 1 Non-blocking): 2 resolved by the reviewer, 1 asked, none disputed. One Open Question added for create-prd (the mute-rate target), so one Blocking finding stays open until the number is set. The choices are in the Discovery Log under "Review 2026-06-29". Surprise test met: the vendor-as-requirement lock-in is not in the Discovery Log.
