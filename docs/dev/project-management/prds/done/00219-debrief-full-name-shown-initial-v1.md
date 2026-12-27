---
design: skip
default_model: sonnet
model_tier_rationale: One ranking key in the display-name choice, with exact expected names in every test.
---
# debrief shows a full-name speaker as an initial

Source: agoge run 2026-12-06, finding 22 of 34 (LOW, verified, lane walter), `docs/dev/project-management/audit-results/agoge-2026-12-06.md`. Operator accepted option A on 2026-12-10.

Depends on: PRD 00218 (debrief DOCX size cap). Both change `skills/debrief-meeting/scripts/parse.py` and `skills/debrief-meeting/scripts/test_parse.py`; run this one after 00218 lands.

## Problem

`canonicalize` merges `Rivera, Alex` and `A. Rivera` into one speaker, then picks the display name with the key "most words, then most frequent" (skills/debrief-meeting/scripts/parse.py:244-251, inside `display_form` of the max). Both spellings have two words. When they also tie on frequency, the first variant in the group wins, and the group lists variants alphabetically within a count, so `A. Rivera` becomes the name. A more frequent initial form beats a full name the same way.

If unchanged: debriefs name people less clearly than the transcript does. The People tab shows `A. Rivera`, and Insights says the full name was merged into the initial. This is cosmetic.

## Solution

Add a function `_display_rank(variant, count)` to `parse.py` that returns a tuple of three integers, in this order:

- words: the number of whitespace-separated words in the raw variant, as today.
- count: how often the variant occurs, as today.
- full tokens: the number of name tokens in `display_form(variant)` that are not initials. Tokens are the runs of word characters, the same tokenization `name_key` uses. An initial is a token of exactly one alphabetic character. A digit token is never an initial, so `Speaker 1` keeps its number as a full token.

`canonicalize` picks each group's display name with the maximum of `_display_rank(v, counts[v])` over its variants. So the order is: most words, then most frequent, then fewest initials. When all three tie, the first variant still wins, as today.

Decided by the operator (option A, "prefer non-initial tokens in the display tiebreak"): the initials rule is a tiebreak only, after frequency. `Rivera, Alex` beats `A. Rivera` when they tie on words and frequency. A more frequent `A. Rivera` still wins over a less frequent full name, as today. The merge records follow the mapping, as today, so Insights reads `Merged speaker Rivera, Alex into Alex Rivera`.

Group matching does not change: which labels merge, and into which group, stays exactly as PRDs 00095 and 00150 left it.

## Requirements

### Must have
- `canonicalize(["Rivera, Alex", "A. Rivera"])` maps both labels to `Alex Rivera`, and its one merge record has `to` equal to `Alex Rivera`.
- `canonicalize(["A. Rivera", "A. Rivera", "A. Rivera", "Alex Rivera"])` maps both labels to `A. Rivera` (frequency still ranks before initials).
- A VTT transcript whose speakers are `Rivera, Alex` and `A. Rivera`, one cue each, normalizes to one speaker named `Alex Rivera`.
- `canonicalize(["A. Rivera", "Alex Rivera"])` gives the one merge record `from` `A. Rivera` `to` `Alex Rivera` (added in review: the display name was the record's own label, so Insights read `Merged speaker Alex Rivera into Alex Rivera`). `test_merge_record_names_the_replaced_label_when_plain_full_name_wins` pins it, and the full-scan oracle builds its expected records by the same rule.
- `test_indexed_matching_picks_the_same_group_as_a_full_scan` builds its expected display names with `_display_rank` instead of the old inline key. Its purpose (indexed matching equals a full scan) does not change; only the shared display rule does.
- All other speaker tests in `skills/debrief-meeting/scripts/test_parse.py` pass unchanged.
- CHANGELOG.md gets this line under `## [Unreleased]`, `### Fixed`:

  ```markdown
  - **debrief-meeting**: when spellings of one speaker merge, the debrief names them by the fullest form (`Rivera, Alex` shows as Alex Rivera), not by an initial such as `A. Rivera`, when both forms occur equally often.
  ```

### Nice to have
- None.

## Implementation

### Module: speaker display name
- **Location**: `skills/debrief-meeting/scripts/parse.py`, `skills/debrief-meeting/scripts/test_parse.py`, `CHANGELOG.md`
- **Responsibility**: Rank a group's spellings so a full name beats an initial form.
- **Exports**: new function `_display_rank`; `canonicalize` keeps its signature.
- New symbols: `_display_rank`, `test_prefers_full_name_over_initial_form_when_variants_tie`, `test_keeps_more_frequent_initial_form_over_rare_full_name`, `test_debrief_speaker_list_shows_full_name_when_variants_tie`
- **Risk**: Display names change only where spellings tie on words and frequency. A more frequent initial form keeps winning, by the operator's choice of a tiebreak-only rule. A label with a role suffix still counts the suffix as a word, as today (option B, "longest form", was rejected for picking role suffixes). The full-scan oracle test changes its display key, so a mistake in `_display_rank` would not show up as an oracle mismatch; the new name tests pin the rule instead.

### Dependencies
- speaker display name: depends on PRD 00218 landing first (same files).

## Test Strategy

Add the three tests to `skills/debrief-meeting/scripts/test_parse.py`, beside `test_merges_comma_swapped_and_abbreviated_names`. The first two call `canonicalize` and assert the exact mapping and merge records. The second is a guard: it passes on the unmodified code and stops a later change from ranking initials above frequency. The third calls `normalize_text` on a two-cue VTT (`<v Rivera, Alex>` and `<v A. Rivera>`) and asserts the speaker names, mirroring what the People tab showed. Then switch the oracle in `test_indexed_matching_picks_the_same_group_as_a_full_scan` to `_display_rank`.

The finding's evidence, verbatim (verified, page rendered in jsdom):

```
Evidence (confirmed, jsdom): The People tab showed `A. Rivera 56.7%`, and Insights said `Merged speaker Rivera, Alex into A. Rivera`.
```

Re-run on 2026-12-10 against the current `parse.py`:

```
canonicalize(['Rivera, Alex', 'A. Rivera'])
  -> ({'A. Rivera': 'A. Rivera', 'Rivera, Alex': 'A. Rivera'}, [{'kind': 'speaker-merge', 'from': 'Rivera, Alex', 'to': 'A. Rivera'}])
canonicalize(['A. Rivera', 'A. Rivera', 'A. Rivera', 'Alex Rivera'])
  -> ({'A. Rivera': 'A. Rivera', 'Alex Rivera': 'A. Rivera'}, [{'kind': 'speaker-merge', 'from': 'Alex Rivera', 'to': 'A. Rivera'}])
normalize_text(<two-cue VTT>, 'vtt') speakers -> ['A. Rivera']
```

## Tasks

### Phase 0: Fix
- [ ] Add `test_prefers_full_name_over_initial_form_when_variants_tie` and `test_debrief_speaker_list_shows_full_name_when_variants_tie`; watch them fail - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_parse.py -k "prefers_full_name or shows_full_name"` fails on the unmodified code.
- [ ] Add `_display_rank`, use it in `canonicalize`, add the guard `test_keeps_more_frequent_initial_form_over_rare_full_name`, and switch the oracle in `test_indexed_matching_picks_the_same_group_as_a_full_scan` to it (depends on: previous task) - Acceptance: `uv run pytest skills/debrief-meeting/scripts/test_parse.py` passes.
- [ ] Add the CHANGELOG line (depends on: previous task) - Acceptance: `rg -n -F "names them by the fullest form" CHANGELOG.md` matches.

## Success Criteria

- `uv run pytest skills/debrief-meeting/scripts` passes; the project's full test gate (`uv run python scripts/gate.py`) passes.
