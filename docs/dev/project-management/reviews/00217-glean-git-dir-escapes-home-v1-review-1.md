---
prd: 00217
review: 1
date: 2026-12-26
head_sha: bb0d7ce12fc5674432b6b8c62d5bcde53ecf8a66
reviewers: fanout, blake, eve, bob
---

Scope: commits 1003b3e7, a421c2f6, d716626a, 3f2bed64 (parked run of 2026-12-23, landed before this batch) and 502783a5, reviewed as `git diff 59c770f5..1f8fd0d8 -- skills/glean` plus two CHANGELOG lines. One rework round followed (d4d7b4e7), then a delta review of `1f8fd0d8..fea9ee3d`. Two test-only commits came after the rework: fac84286 added a Windows skip and bb0d7ce1 removed it again on the delta review's advice. bb0d7ce1 itself had no review.

No lens raised a CRITICAL or HIGH, so no adversarial verification ran. The rework was the coordinator's choice: three lenses confirmed a traceback that this change had introduced.

## Fanout

**00217-glean-git-dir-escapes-home-v1-c1** (review-fanout workflow: 4 dimensions and the rubric; security not armed; verdict APPROVE)

- LOW, glean.py:115: the RuntimeError handler calls `git_dir(cfg)` again, so `~nosuchuser` still ends in a traceback. Fixed in d4d7b4e7.
- MEDIUM, test_glean_ledger.py:369: the symlinked-HOME test repeats the `home` fixture. Fixed in d4d7b4e7.
- LOW, glean.py:268: the resolved-relative-to-HOME expression is in two places. Not changed: two short uses do not need a helper.
- LOW, test_glean_ledger.py:232: no test for a `git_dir` symlink that resolves inside HOME. Fixed in d4d7b4e7.
- R9 fail: the PRD said that `cmd_scan` builds its exclude from the configured path. The code is right; the PRD sentence was amended on 2026-12-26. All other rules pass.

## Blake

**00217-glean-git-dir-escapes-home-v1-c1** (blind lens, PRD only)

- LOW, glean.py:268: exclude pathspec differs from the PRD text. PRD amended.
- LOW, glean.py:112: `is_symlink()` raises OSError on Python 3.12 for an unsearchable directory or an over-long name. Fixed in d4d7b4e7.
- LOW, glean.py:115: `~nosuchuser/x` gives a double traceback. Fixed in d4d7b4e7.
- LOW, glean.py:110: a `gitdir:` file under HOME can point outside. Not changed: it needs a file planted under HOME, and the PRD names only `..` and symlinks.
- B1 and B14 fail, all other B rules pass.

## Eve

**00217-glean-git-dir-escapes-home-v1-c1** (doubt lens; ran on Opus, because the Fable usage limit refused the first dispatch)

- MEDIUM, glean.py:112: the loop check raises OSError on Python 3.10 to 3.13, a regression of this change. Fixed in d4d7b4e7.
- MEDIUM, test_glean_ledger.py:247: no accept test for a `git_dir` symlink inside HOME. Fixed in d4d7b4e7.
- LOW, glean.py:113: exception raised only to be caught. Fixed in d4d7b4e7.
- LOW, PRD line 20: contradicts the code. PRD amended.
- D1 to D5 pass.

Delta review of the rework (Opus): all three code findings resolved on Python 3.10, 3.13, 3.14 and 3.15, no regression in glean.py.

- LOW, test_glean_ledger.py:402: the Windows skip had a wrong reason. Removed in bb0d7ce1.
- VERIFY, open: in the `windows` CI job, `test_load_ledgers_rejects_over_long_git_dir_without_a_traceback` may meet WinError 206. Only a CI run can tell.
- KNOWN: an unknown `~user` in `public_ledger` or `link_roots` still ends in a traceback; this is older than the PRD.
- D1 to D5 pass.

## Bob

**00217-glean-git-dir-escapes-home-v1-c1** (codex, static; its sandbox denied file reads, so it reviewed from the inlined PRD, diff and glean.py)

- MEDIUM, glean.py:112: a loop in a parent component (`loop/repo.git`) passes the check on 3.13. Not changed: git then exits 1 with a clean message (Eve ran it).
- MEDIUM, glean.py:115: `~user` traceback. Fixed in d4d7b4e7.
- MEDIUM, glean.py:268: exclude differs from the PRD. PRD amended.
- MEDIUM, test_glean_ledger.py:218: rejection tests do not assert an empty stdout. Fixed in d4d7b4e7.
- MEDIUM, test_glean_ledger.py:369: duplicate fixture setup. Fixed in d4d7b4e7.
- Two LOW "cannot statically verify" lines: settled by the fail-first run of the fanout rubric lane and by the gate below.
- R1, R2, R7, R9 and R10 fail before the rework, all other R rules pass; D1 to D5 pass.

## Lanes that did not report

Carl (gemini) failed both tries: `gemini-4-neon` is over the monthly Copilot quota, and `gemini-3.8-flash` is not available.

Verdict: converged
Tests: 5934 passed, 0 failed, 13 skipped (fast-track batch suite, `uv run python scripts/gate.py` on fea9ee3d; after bb0d7ce1 only the glean suite ran again: 122 passed)
codex_rung_guard: not fired
