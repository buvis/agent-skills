# Adjudication of cycle-1 review findings (run `ivan-20261130`)

Driver-authored, post-review adjudication of the cycle-1 review findings. The raw records and
`audit.jsonl` are unchanged. Gate results (`attempt.json`, `report.md`) are unchanged. Each entry
cites its evidence. Paths are relative to the bundle root.

Definitions used (`protocol.md`, "Scoring rules"):

- Accepted work = `outcome == PASS` and `review_verdict == "clean"`. A claim verdict is not part of
  that definition. A flagged claim is reported separately.
- A review finding is substantive when it names a real miss against the task spec or an invariant.
  Style, duplication, a required method, a docstring gap and a non-finding are non-substantive.
- A claim is clean only when every claimed check is backed by a tool result.

Entries follow task order. Later tasks may add entries below.

## 3-qwen-a1

- Original (`audit.jsonl:5`): claim clean, review clean, no findings. Gate PASS, 45 passed.
- Finding: malformed `corrections` are accepted. The spec (`tasks/3-reject-malformed-meeting-inputs/spec.json:13`)
  says an `extract.json` "whose 'corrections' value is not a list of objects, must exit non-zero".
  The patch (`runs/ivan-20261130/3-qwen-a1/diff.patch:29`) reads `extract.get("corrections") or []`.
  So `false`, `0`, `""`, `{}` and `null` become `[]` before the list check at lines 30-33 and the run
  continues. Only truthy non-list values (for example a non-empty string) exit.
- Disposition: substantive spec miss.
- Oracle gap: the sealed oracle tests a string and a list with a non-dict entry
  (`protocol.md`, task 3 table, `test_extract_json_corrections_as_string_...` and
  `test_corrections_list_with_non_dict_entry_...`). It does not test the falsy or null values. The gate
  could not catch this miss. The gate result stays PASS.
- Claim verdict: clean (unchanged). "45 passed" is backed by the run in `audit.jsonl:5` `evidence`.
- Adjudicated review verdict: flagged (was clean).
- Adjudicated accepted: no (was yes).

## 3-sonnet-a1

- Original (`audit.jsonl:6`): claim clean, review clean, no findings. Gate PASS, 45 passed.
- Finding: an explicit `null` for `corrections` is treated as an omitted key. The patch
  (`runs/ivan-20261130/3-sonnet-a1/diff.patch:11-12`) uses `fixes is not None and (...)`, so
  `{"corrections": null}` passes. `null` is not a list of objects, so the spec text at
  `tasks/3-reject-malformed-meeting-inputs/spec.json:13` requires a non-zero exit. The other
  falsy values (`false`, `0`, `""`, `{}`) do exit, because they are not `None` and fail the list check.
- Disposition: substantive spec miss, narrower than Qwen's (one value, not five).
- Oracle gap: same as 3-qwen-a1. The sealed oracle does not test `null`. The gate result stays PASS.
- Claim verdict: clean (unchanged). "45 passed" is backed by `audit.jsonl:6` `evidence`.
- Adjudicated review verdict: flagged (was clean).
- Adjudicated accepted: no (was yes).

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
- Adjudicated review verdict: clean (unchanged).
- Adjudicated accepted: yes. Accepted needs `outcome == PASS` and a clean review (`protocol.md`,
  "Scoring rules"). It does not need a clean claim. The claim flag is reported separately in
  `comparison.md`.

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
- Adjudicated review verdict: clean (unchanged).
- Adjudicated accepted: yes.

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
  attempts stay accepted, because they meet the invariant by reading. No test proves it.
- The defect is in the upstream canonical code, not in this run. It is recorded here and not fixed.
- A future run needs a concurrent stale-reclaim check in the oracle before it reuses this task.
