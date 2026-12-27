# Decision Audit Log: 00233-confluence-scripts-crash-or-hang-on-bad-answers-v1

PRD: `00233-confluence-scripts-crash-or-hang-on-bad-answers-v1.md`
Started: 2026-12-27T14:25:52Z
Completed: 2026-12-27T14:25:52Z
Autonomous: 15  |  Deferred: 0  |  Doubts: 0

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: Design approach for 00233

**Choice**: One fetch_json and one input_error in each script; no shared module and no response size cap

**Rationale**: Keeps the scripts standalone as PRD 00235 left them. A size cap makes http.client accept a cut body (measured on 3.10, 3.13, 3.15). Three review dispatches; the last text fix after dispatch 3 was not reviewed again. Unresolved non-blockers are in the design doc under Not covered.

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: The PRD's one test file would pass the 800-line limit

**Choice**: Put the transport and listing tests of task 2 in a new sibling file, test_confluence_transport.py

**Rationale**: The style gate stops at 800 lines. Sibling test imports are an existing pattern here. The two test names that the PRD fixes stay in the PRD's file.

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: The per-task reviewer script cannot sign in from this session (OAuth refresh, Keychain not writable)

**Choice**: Run Pat as a fresh native agent: autopilot:worker-opus wrapper, model sonnet, high effort, same rendered prompt, read-only

**Rationale**: The user's rules allow native Claude as an Anthropic review route, and it needs no credential file. Applies to tasks 1 to 3 of this PRD

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R2: Attachment uploads can still wait forever. The curl POST has no `--max-time` or `--connect-timeout` and `subprocess.run` has no `timeout`; against a silent local server `upload()` was still blocked after 45 s. The PRD limits `timeout=30` to `urlopen`, but its problem statement names "wait forever"

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; settled in the design (Risks: the PRD limits the timeout to urlopen, and a large upload can take longer than 30 seconds). R1 makes the changelog say so.

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R3: Whitespace-only base URLs now produce an argument error, but no test pins this change. Add a case for both scripts asserting exit 2, the missing-base message and zero requests.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; both halves are pinned: the trim by test_base_url_is_trimmed_and_its_scheme_may_be_upper_case, the argument error for a missing URL by test_confluence_portability.py:58

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R4: The test server catches every OSError from accept, request reading and response writing. Catch the expected socket timeout separately and propagate unexpected server errors to the test thread.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; a server failure cannot make these tests pass, because each one asserts the exact error name and the methods that the server received

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R5: The negative JSON-message assertion duplicates the exact stderr comparison in assert_refused. Remove the negative assertion.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; the PRD asks for this wording check by name, and it costs one line

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R6: Two tests manually calculate the warning suffix length and slice stderr. Replace both comparisons with `self.assertTrue(err.endswith(PUT_END + "\n"), err)` using the applicable error string.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; style of a correct assertion

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R7: Mechanical replay reports 11 touched tests passing against the base, including both named acceptance tests. On the base overlay, run `uv run python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_exit_codes.py -k InputCheckTests -k EmbedMessageTests -v` and compare individual subtest failures with the replay classifications.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: contradicted by measurement: the replay script does not count SUBFAILED; 24 of 33 new tests fail on the old code and the other 9 pin behavior that must stay

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R8: Mechanical replay reports 19 touched tests passing against the base, including the timeout assertion. On the base overlay, run `uv run python -m unittest discover -s skills/publish-confluence-docs/tests -p test_confluence_transport.py -v` and distinguish preservation tests from missed subtest failures.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: contradicted by measurement: the replay script does not count SUBFAILED; 24 of 33 new tests fail on the old code and the other 9 pin behavior that must stay

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R9: Stale design note: it says `main` in the embed script has 53 lines and "Splitting it is not part of this fix", but 5c3dbfd1 extracted `place_image` and `main` is now 42 lines. Update or drop the bullet.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; a line count in the design record of this PRD, with no effect on the code

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R10: No code change needed: both [MECH] fail-first lines ("11" and "19 touched tests pass against the pre-change code") are false positives. The replay counted parent tests as passed while their subTests failed. I reran the new test classes with `unittest` against a scratch copy of 329a82ab: 24 of 33 fail there. The 9 that pass are accept-path or preservation tests.

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; no change asked for, it confirms the measurement in R7 and R8

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R11: With `curl` missing from PATH, `confluence_attach.py` ends in a `FileNotFoundError` traceback (reproduced) instead of one `ERROR:` line. This is outside the cases the PRD lists

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; older than this PRD and not in its list; SKILL.md names curl as a prerequisite to check first

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: R12: A base URL with `user:password@` passes the new check, and the transport error then prints the password: `InvalidURL("nonnumeric port: 'made-up-pass@example.invalid'")` (reproduced with the attach script; the embed script uses the same code path)

**Choice**: discarded (cycle 1 decision gate)

**Rationale**: single-voice; settled in the design (Not covered: a base URL that holds user:password@)

### [autonomous] 2026-12-27T14:25:52Z

**Decision**: The CHANGELOG `Fixed` entry says "a request that gets no answer ends after 30 seconds instead of waiting forever" for these scripts. This is false for the attachment upload requests sent through curl, which have no time limit. Limit the claim to attachment listings and page reads and updates.

**Choice**: auto-fixed

**Rationale**: fixed by review-close
