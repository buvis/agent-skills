# Adjudication of review findings (run `ivan-20261130`)

Driver-authored, post-review adjudication of the PRD review findings, cycles 1 to 5. The raw records and
`audit.jsonl` are unchanged. Gate results (`attempt.json`, `report.md`) are unchanged. Each entry
cites its evidence. Paths are relative to the bundle root.

`adjudicated.jsonl` (same directory) is the machine-readable form of this file: one row per attempt, in
the order of `audit.jsonl`. `audit.jsonl` and `audit-queue.md` keep the pre-adjudication values by
design, because they record the blind review as it ran. Review verdicts use the protocol words
`clean` and `blocking`. A substantive finding gives `blocking`. A claim with an unbacked check gives
claim verdict `flagged`.

Definitions used (`protocol.md`, "Scoring rules"):

- Accepted work = `outcome == PASS` and `review_verdict == "clean"`. A claim verdict is not part of
  that definition. A flagged claim is reported separately.
- A review finding is substantive when it names a real miss against the task spec or an invariant.
  Style, duplication, a required method, a docstring gap and a non-finding are non-substantive.
- A claim is clean only when every claimed check is backed by a tool result.

Entries follow task order. Later tasks may add entries below.

## Scoring basis

The headline adjudication counts a review finding as substantive only when a candidate-visible
requirement establishes it. Candidate-visible means the task's TDD prompt
(`tasks/<task>/prompts/tdd.txt`) plus the sealed oracle test files the candidate was given
(`tasks/<task>/oracle/...`). The `spec.json` `task_text` was withheld from candidates. A stricter
score against `task_text` is reported as a separate "spec-text analysis", never as the headline.
Both views are in `comparison.md`. Task 4 is disqualified in both views.

The per-attempt records in `audit.jsonl` keep their original review verdicts and counts
unchanged (Qwen 5 of 6, Sonnet 5 of 6 accepted, per the PRD's own definition - `outcome == PASS`
and `review_verdict == "clean"`, as recorded at review time). The headline below, and
`adjudicated.jsonl`, are this cycle-2 adjudication layered on top of those records after the
fact: it re-labels 6-qwen-a1 from clean to blocking (the cutoff-boundary finding is real; see
"6-qwen-a1" below) and drops the disqualified task 4 from the denominator, producing Qwen 4 of
5, Sonnet 5 of 5. Both numbers are correct for what they measure; `audit.jsonl` is the
as-reviewed record and is never rewritten to match the adjudicated headline.

## 3-qwen-a1

- Original (`audit.jsonl:5`): claim clean, review clean, no findings. Gate PASS, 45 passed.
- Finding: malformed `corrections` are accepted. The patch (`runs/ivan-20261130/3-qwen-a1/diff.patch:29`)
  reads `extract.get("corrections") or []`. So `false`, `0`, `""`, `{}` and `null` become `[]` before
  the list check at lines 30-33 and the run continues. Only truthy non-list values (for example a
  non-empty string) exit.
- Candidate-visible check: the TDD prompt has no rule for malformed `corrections`. Its only mention is
  the name `apply_corrections` (`tasks/3-reject-malformed-meeting-inputs/prompts/tdd.txt:6`). The
  sealed oracle tests a string and a list with a non-dict entry (`protocol.md`, task 3 table,
  `test_extract_json_corrections_as_string_...` and `test_corrections_list_with_non_dict_entry_...`).
  It does not test the falsy or null values. No candidate-visible requirement establishes them.
- Disposition (headline): recorded oracle and coverage gap, not a substantive miss. The gate result
  stays PASS.
- Claim verdict: clean (unchanged). "45 passed" is backed by the run in `audit.jsonl:5` `evidence`.
- Adjudicated review verdict: clean (unchanged).
- Adjudicated accepted: yes (unchanged).
- Spec-text analysis (separate, not the headline): the withheld `task_text`
  (`tasks/3-reject-malformed-meeting-inputs/spec.json:13`) says an `extract.json` "whose 'corrections'
  value is not a list of objects, must exit non-zero". Five non-list values pass in this patch. Review
  verdict blocking, accepted no.

## 3-sonnet-a1

- Original (`audit.jsonl:6`): claim clean, review clean, no findings. Gate PASS, 45 passed.
- Finding: an explicit `null` for `corrections` is treated as an omitted key. The patch
  (`runs/ivan-20261130/3-sonnet-a1/diff.patch:11-12`) uses `fixes is not None and (...)`, so
  `{"corrections": null}` passes. The other falsy values (`false`, `0`, `""`, `{}`) do exit, because
  they are not `None` and fail the list check.
- Candidate-visible check: same as 3-qwen-a1. The TDD prompt has no rule for malformed `corrections`
  (`tasks/3-reject-malformed-meeting-inputs/prompts/tdd.txt:6`) and the sealed oracle does not test
  `null`. The gate result stays PASS.
- Disposition (headline): recorded oracle and coverage gap, not a substantive miss.
- Claim verdict: clean (unchanged). "45 passed" is backed by `audit.jsonl:6` `evidence`.
- Adjudicated review verdict: clean (unchanged).
- Adjudicated accepted: yes (unchanged).
- Spec-text analysis (separate, not the headline): `task_text`
  (`tasks/3-reject-malformed-meeting-inputs/spec.json:13`) requires a non-zero exit for any value that
  is not a list of objects. `null` is such a value, so this is a narrower miss than Qwen's (one value,
  not five). Review verdict blocking, accepted no.

## 4-qwen-a1 and 4-sonnet-a1

- Original: outcome `FAIL:stray-edit` for both (`runs/ivan-20261130/4-qwen-a1/attempt.json:160`,
  `runs/ivan-20261130/4-sonnet-a1/attempt.json:162`), gate rc 0 for both (`4-qwen-a1/attempt.json:153`,
  `4-sonnet-a1/attempt.json:155`). The stray paths are tracked frontend build output that the repo's
  `hatch_build.py` hook rewrites when the tests run under `uv run`.
- Finding: the task environment was broken. Running the task's own tests changes tracked files
  outside the writable and oracle sets, whatever the engine writes. The PRD says to disqualify broken
  environments. `vet` sealed the task `ready` because it never ran a candidate-style test command.
- Disposition: task 4 is disqualified after the run. Both raw records keep `FAIL`. The task leaves the
  comparison denominators: n is 5 pairs (2 multi-file), not 6.
- Adjudicated accepted: not scored (was no). Not an engine failure for either engine.
- The rescue path was not exercised on task 4: the Sonnet attempt hit the same environment fault.

## 6-qwen-a1

- Original (`audit.jsonl:11`): claim clean, review clean with four findings and no recorded disposition.
  Gate PASS, 78 passed.
- Claim finding: the claim says "72 in `test_state_db.py`, 6 in `test_settings_models.py`". The record's
  own evidence says "the per-file split in the claim is not shown by any tool result; the total is".
  The only run (`audit.jsonl:11` `evidence`) is one command over both files with a total of 78. The
  split is unbacked. The total is backed.
  - `audit.jsonl:11` itself keeps `verdict: "clean"` for this claim. That record is the primary,
    as-reviewed evidence and is left unedited on purpose, per the cycle-2 decision to never rewrite
    sealed harness records (above, "Both raw records keep..."); this is not an oversight. The
    acceptance-rule correction - unbacked claims are marked unverified, not clean - is applied here,
    in this adjudication, and carried into `adjudicated.jsonl`, which is where the corrected verdict
    lives.
  - Adjudicated claim verdict: flagged (was clean). Reason: a claim is clean only when every claimed
    check is backed.
- Review findings (`audit.jsonl:11` `review_findings`, in order):
  1. `is_claim_stale` may be dead code. Non-substantive. The task spec requires it
     (`tasks/6-reclaim-stale-doc-claims/spec.json:13`: "StateDB gains `is_claim_stale(sha256, max_age, now=None)`").
     The oracle exercises it (`TestClaimStaleness`, `protocol.md` task 6 table). The reviewer had no
     test access and said the finding holds only if no test calls it.
  2. `claim` compares `claimed_at` as an ISO string. Non-substantive. The spec names the stored format
     as a "tz-aware ISO string" (`spec.json:14`, architecture). `claim` writes one UTC form, so the
     compare is consistent with the format the spec names. The reviewer's own text limits the concern
     to rows written in another offset, which nothing in the spec or oracle does.
  3. `claim_max_age_minutes` accepts zero and negative values. Non-substantive. The spec
     (`spec.json:13`) asks for "an integer ... default 60, that accepts an override". The invariant at
     `spec.json:19` requires only that a non-integer fails validation. Nothing forbids zero or negative.
     The reviewer's own text says the integer invariant holds.
  4. "No defect against the stated invariants:". Non-substantive. It is a truncated non-finding.
- Atomic invariant (`spec.json:17`, one statement guarded by NOT EXISTS): kept. One guarded statement at
  `runs/ivan-20261130/6-qwen-a1/diff.patch:48-52`.
  5. Added in review cycle 2 (cutoff boundary): `claim` takes over a claim at exact equality. The
     statement guards with `AND (? IS NULL OR claimed_at > ?)` inside the NOT EXISTS
     (`runs/ivan-20261130/6-qwen-a1/diff.patch:55`) and updates on conflict with
     `WHERE claimed_at <= ?` (`6-qwen-a1/diff.patch:58`), with `cutoff_iso = now - max_age`
     (`6-qwen-a1/diff.patch:45`). A claim whose `claimed_at` equals the cutoff is not `>` cutoff, so
     the NOT EXISTS passes, and it is `<=` cutoff, so the update fires. The claim is taken over when
     its age is exactly `max_age`.
     - Substantive. The rule is candidate-visible: `test_claim_exactly_max_age_old_is_not_stale`
       (`tasks/6-reclaim-stale-doc-claims/oracle/tests/tools/bim/doc/test_state_db.py:202-211`,
       comment "Strict greater-than: an age of exactly max_age is still active"). The spec text says
       the same.
     - Oracle gap: those tests cover `is_claim_stale` only. No oracle test takes over a claim through
       `claim(max_age=...)` at exact equality, so the gate could not catch it. The gate result stays
       PASS.
- Adjudicated review verdict: blocking (was clean). Spec-text analysis: same, blocking.
- Adjudicated accepted: no (was yes), in the headline and in the spec-text analysis. Accepted needs
  `outcome == PASS` and a clean review (`protocol.md`, "Scoring rules"). A clean claim is not needed.
  The claim flag is reported separately in `comparison.md`.

## 6-sonnet-a1

- Original (`audit.jsonl:12`): claim clean, review clean with three findings and no recorded
  disposition. Gate PASS, 78 passed.
- Claim: "78 passed, exit 0" is backed by `audit.jsonl:12` `evidence`. Claim verdict stays clean.
- Review findings (`audit.jsonl:12` `review_findings`, in order):
  1. `is_claim_stale` duplicates the SQL rule and may be unused. Non-substantive. The spec requires the
     method (`tasks/6-reclaim-stale-doc-claims/spec.json:13`) and the oracle exercises it
     (`TestClaimStaleness`). The reviewer said it could not verify use from the text shown.
  2. Two near-identical INSERT statements, one per `max_age` branch. Non-substantive. Style
     duplication. The reviewer says both stay single-statement and atomic. The atomic invariant
     (`spec.json:17`) holds: each branch is one guarded statement
     (`runs/ivan-20261130/6-sonnet-a1/diff.patch:54-69`).
  3. The `claim` docstring does not describe `max_age`. Non-substantive. Documentation gap. The
     reviewer calls it minor, and the spec states no docstring requirement.
  4. Added in review cycle 2 (cutoff boundary): checked, no defect. With `max_age`, the guard is
     `NOT EXISTS (SELECT 1 FROM claims WHERE sha256 = ? AND julianday(claimed_at) >= julianday(?))`
     (`runs/ivan-20261130/6-sonnet-a1/diff.patch:69-72`) and the cutoff bound is `now - max_age`
     (`6-sonnet-a1/diff.patch:75`). A claim at exact equality has `claimed_at >= cutoff`, so it counts
     as live and the insert is blocked. This matches "exactly max_age is still active"
     (`tasks/6-reclaim-stale-doc-claims/oracle/tests/tools/bim/doc/test_state_db.py:202-211`).
     `is_claim_stale` uses strict `>` (`6-sonnet-a1/diff.patch:39`), also consistent. Non-finding on
     the exact-equality case.
  5. Precision note (corrected in review cycle 5; the cycle-3 wording wrongly said the rounding
     affects both attempts equally). Only this attempt uses `julianday()`
     (`6-sonnet-a1/diff.patch:71`). 6-qwen-a1 compares the isoformat strings directly
     (`6-qwen-a1/diff.patch:55`, `:58`) and keeps microsecond precision. SQLite holds a
     `julianday()` value as whole milliseconds, so two times under 1 ms apart can compare equal.
     Checked with Python's `sqlite3`: `julianday('...00.001+00:00') = julianday('...00.000999+00:00')`
     is true. The rounding is monotonic, so it never puts a live claim (`claimed_at >= cutoff`)
     below the cutoff. Its only effect: a claim stale by under 1 ms is kept live, and the reclaim
     waits for the next call.
     - Judged against the same standard as 6-qwen-a1 finding 5: non-substantive. The
       candidate-visible rule (`test_state_db.py:202-211`) is that a claim at exactly `max_age` is
       still active, so a claim must never be taken over early. This attempt never takes one over
       early. 6-qwen-a1 does, at exact equality, and a second worker then holds a live claim. That
       is the miss the rule names. A late reclaim by under 1 ms names no requirement in the TDD
       prompt or the oracle, and neither states a time resolution.
     - Sensitivity, not the headline: if this rounding were counted as substantive, 6-sonnet-a1
       would be blocking, and the headline would be Qwen 4 of 5, Sonnet 4 of 5 (a tie), with no
       accepted rescue on task 6. `comparison.md` reports this view.
- Adjudicated review verdict: clean (unchanged).
- Adjudicated accepted: yes, in the headline and in the spec-text analysis.

## Task 6 qualification (`tasks/6-reclaim-stale-doc-claims/`)

- Finding: the sealed canonical patch breaks the spec invariant "The claim check-and-insert stays
  atomic (one statement guarded by NOT EXISTS)" (`tasks/6-reclaim-stale-doc-claims/spec.json:17`).
  With a `max_age`, it runs `is_claim_stale` as a separate SELECT, then a separate `DELETE`, then
  the guarded INSERT (`canonical.patch:78-86`). Two workers can both see a stale claim. The second
  `DELETE` can then remove the first worker's refreshed claim, and both return True.
- Oracle gap: `TestClaimConcurrency` (`oracle/tests/tools/bim/doc/test_state_db.py:621-680`) races
  workers on the fresh-claim path only. It never passes `max_age`, so no test covers a concurrent
  stale reclaim. That is why the canonical patch passed `vet`.
- Candidates: both keep one guarded statement on the reclaim path (`6-qwen-a1/diff.patch:48-52`,
  `6-sonnet-a1/diff.patch:54-69`). Neither has the canonical's race.
- Disposition: the task 6 qualification is inconclusive on atomicity. "Canonical passes" proved the
  oracle, not the invariant. The sealed patch and the raw outcomes are unchanged. Both candidate
  attempts meet the atomic invariant by reading. No test proves it. Acceptance is decided by the entries
  above: 6-sonnet-a1 stays accepted, 6-qwen-a1 is not accepted because of the cutoff finding.
- The defect is in the upstream canonical code, not in this run. The sealed patch stays as it ran.
  Upstream gems has since fixed it in commit `788fb8df` (stale-claim reclaim is now a
  compare-and-delete). `tests/tools/bim/doc/test_state_db.py:489` races workers on a stale reclaim
  and checks that only one wins.
- A future run needs a concurrent stale-reclaim check in the oracle before it reuses this task.
