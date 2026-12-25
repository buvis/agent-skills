---
head_sha: 2d27988b7bbc74d16d2741a4a17d952a7048ea47
reviewers: alice,blake,bob,eve
---

# PRD 00208 review cycle 1

autocodex_alice_anthropic_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/anthropic-alice.txt.receipt.json
autocodex_blake_anthropic_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/anthropic-blake.txt.receipt.json
autocodex_bob_anthropic_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/anthropic-bob.txt.receipt.json
autocodex_alice_openai_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/openai-alice.txt.receipt.json
autocodex_blake_openai_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/openai-blake.txt.receipt.json
autocodex_bob_openai_receipt: ../../../../../.local/state/autocodex/reviews/00208-c1/openai-bob.txt.receipt.json
provider_review_guard: satisfied
codex_rung_guard: not fired
The model-provider guard supersedes the legacy launcher guard. Eve also ran.

## Alice

**Anthropic**

[ALICE] 🟠 Line 11 of the tracked `docs/dev/project-management/autopilot/autocodex-metrics.jsonl` is the new 00208 review row. Its `raw` field holds an absolute personal home path (`/Users/<user>/git/src/worktrees/...`). Earlier rows use repo-relative `docs/dev/project-management/autopilot/autocodex-sessions/...` paths. This repository is public, so the path leaks a username and machine layout. It also makes `scripts/test_public_doc_paths.py::test_tracked_project_management_documents_carry_no_personal_home_prefix` fail, which turns the PRD success criterion `uv run python scripts/gate.py` red. The plan's earlier `PASS 5407` result at `6ecadea` came before this row was written. Fix: rewrite the value as a repo-relative path, as on lines 1-10 | File: docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 | Task: general
[ALICE] ⚪ The new test methods and `assert_names` add type annotations (`-> None`, `list[str]`). No other test in the file has them, so the style drifts from the surrounding code. Drop them to match | File: skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:308 | Task: 1
[ALICE] ⚪ `MermaidTests` now calls `runpy.run_path(str(SCRIPTS / "mermaid_to_png.py"))` three times: in `run_main` at line 289, in the new test at line 309, and in `assert_names` at line 329. The new test also copies the success branch of the fake renderer in `run_main`. A `setUp` with `self.mod = runpy.run_path(...)`, which `EmbedTests` already uses, removes the repeated loads | File: skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:309 | Task: 1

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

**Openai**

[ALICE] 🟡 New metrics entry includes a personal username in an absolute session path, contrary to public-repository rules. Store the path relative to the repository. | File: docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 | Task: general

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

## Blake

**Anthropic**

[BLAKE] ⚪ The PRD lists a known risk and no user-facing text mentions it: re-publishing a page that already has an attachment from a repeated heading uploads `Flow_2.png` as a new attachment, and the old attachment can stay orphaned on the page. The SKILL.md Notes bullet and the CHANGELOG line match the PRD text exactly, so this is a PRD gap, not an implementation defect. | File: skills/publish-confluence-docs/SKILL.md:142 | Task: general

I checked the code by reading it only, because the host restriction forbids running pytest or the validator and no test gate result came with this review. What I traced:

- **Naming rule** (skills/publish-confluence-docs/scripts/mermaid_to_png.py:25-38): the code keeps a lowercased `taken` set and builds the name as `{safe}_{n}` from n=2, so the suffix is always added to the sanitized base name. Each final name is recorded in document order. All five table rows give the expected names, including `## Flow 2` → `Flow_2_2` and `## flow` → `flow_2`. The `diagram_N` fallback is unchanged.
- **Unchanged parts**: the signature, the (name, source) return shape, `render`, the CLI and the exit codes all stay the same.
- **Docstring** (mermaid_to_png.py:13-16): the paragraph matches the PRD text, and "compared ignoring case" occurs once.
- **Tests** (skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:308-345): the regression test runs `main` with a fake renderer that writes the `-o` file. It checks return code 0, both PNGs, and the content of both `.mmd` files. On the old code it would fail because `Flow_2.png` is never written. Every table row is checked through `subTest`.
- **SKILL.md**: the bullet is the last item under `## Notes` and occurs once. It adds nothing that the validator's frontmatter, reference or bash checks would reject.
- **CHANGELOG.md:30**: the line sits under `## [Unreleased]` then `### Fixed` and occurs once.
- **Other copies**: no other copy of `mermaid_to_png.py` exists in the repo.
- **Out of scope**: names that sanitize to empty and orphan cleanup are not handled, as the PRD says.

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

**Openai**

[BLAKE] ✅ No issues found

B1: pass
B2: pass
B3: pass
B4: pass
B5: pass
B6: pass
B7: pass
B8: pass
B9: pass
B10: pass
B11: pass
B12: pass
B13: pass
B14: pass
B15: pass
B16: pass
B17: pass
B18: pass
B19: pass

## Bob

**Anthropic**

[BOB] 🟠 The new `autocodex-metrics.jsonl` row stores `"raw": "/Users/<user>/git/src/worktrees/..."`, an absolute home path, in a public repo. Earlier rows use repo-relative paths. `scripts/test_public_doc_paths.py` reads tracked files under `docs/dev/project-management` from the working tree, and its `HOME_PREFIX` regex matches this line. The full gate in the PRD Success Criteria is therefore red at the current tree, even though the build reported it green at `6ecadea`. | File: docs/dev/project-management/autopilot/autocodex-metrics.jsonl | Task: general
[BOB] ⚪ The new test methods add `-> None` and `list[str]` annotations. No other test or helper in `test_confluence_exit_codes.py` has annotations, so the style drifts from the file. | File: skills/publish-confluence-docs/tests/test_confluence_exit_codes.py | Task: 1
[BOB] ⚪ Cannot statically verify: the three new tests fail on the tests-only commit `1565606` and pass at HEAD | File: N/A | Task: 1
[BOB] ⚪ Cannot statically verify: the full gate `uv run python scripts/gate.py` passes on the tree under review | File: N/A | Task: general
[BOB] ⚪ No real mmdc/Chromium render has confirmed that `Flow.png` and `Flow_2.png` both appear. Only the faked renderer did. Plan step 15 already records this check. | File: docs/dev/project-management/plans/next-feature-backlog-confluence.md | Task: general
[BOB] ⚪ A heading that sanitizes to an empty name still gives `.png`, and a second one now gives `_2.png`. The PRD Risk section puts this out of scope. | File: skills/publish-confluence-docs/scripts/mermaid_to_png.py | Task: 2
[BOB] ⚪ Names are unique within one run only. A second run into the same output directory can still overwrite files. An existing Confluence attachment from a repeated heading can stay orphaned. The PRD Risk section accepts both. | File: skills/publish-confluence-docs/scripts/mermaid_to_png.py | Task: 2
[BOB] ⚪ The absolute `raw` path comes from the autocodex metrics writer, which now writes absolute paths where earlier rows were relative. That writer lives outside this repo, in the autopilot plugin. | File: N/A | Task: general

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

FIX:
- Absolute personal home path in a public, tracked metrics row, which turns `test_public_doc_paths` red — `docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11` — change `raw` to the repo-relative `docs/dev/project-management/autopilot/autocodex-sessions/b3f29c9c90eb4cdf9b7d8cedd12a4652.jsonl`, the same form as the earlier rows. Then re-run `uv run pytest scripts/test_public_doc_paths.py`.
- Type annotations do not match the file's style — `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:308,328,337,342` — remove `-> None` and the `list[str]` parameter annotations so the new methods match the rest of `MermaidTests`.

VERIFY:
- Fail-first replay — run `git stash -u && git checkout 1565606 && uv run pytest skills/publish-confluence-docs/tests -k "two_blocks_under_one_heading or duplicate_names_get_numbered or case_variant_names"`. Expect 3 failed. Return to the branch with `git checkout - && git stash pop`, then run the same command and expect 3 passed.
- Full gate after the FIX above — `uv run python scripts/gate.py` must end with `FAIL 0 EXIT 0`, and `uv run pytest scripts/test_public_doc_paths.py` must pass.

KNOWN:
- Real Chromium render not done — the sandbox closes the browser before it writes PNGs, and plan step 15 already holds the operator check.
- Empty sanitized heading gives `.png` / `_2.png` — the PRD Risk section puts this out of scope.
- Uniqueness covers one run only, and old Confluence attachments can stay orphaned — the PRD Solution says "unique within the run", and its Risk section accepts orphaned attachments.
- The autocodex writer now writes absolute `raw` paths — the writer is in the autopilot plugin repo, not this one, so record an issue or PRD there instead of patching it here.

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

**Openai**

[BOB] 🟡 Added metrics row contains a personal absolute path, violating repository policy and matching the public-path test’s rejection rule | File: docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 | Task: general
[BOB] ⚪ Cannot statically verify: regression tests, full test gate, skill validation, and braid checks pass | File: N/A | Task: general

FIX:
- Personal path in metrics — docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 — Change `raw` to the repository-relative `docs/dev/project-management/autopilot/autocodex-sessions/...` path.

VERIFY:
- Runtime checks remain unverified — Run `uv run pytest skills/publish-confluence-docs/tests`, `uv run python scripts/gate.py`, `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs`, and `braid --check`.

KNOWN:
- (none)

R1: pass
R2: pass
R3: pass
R4: pass
R6: pass
R7: pass
R8: pass
R9: pass
R10: pass
R11: pass
R12: pass
R13: pass

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Eve

FIX:
- LOW: New metrics row exposes a personal home path in this public repository — docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 — Change `raw` to the repository-relative `docs/dev/project-management/autopilot/autocodex-sessions/b3f29c9c90eb4cdf9b7d8cedd12a4652.jsonl`, matching existing rows.
VERIFY:
- (none)
KNOWN:
- (none)

D1: pass
D2: pass
D3: pass
D4: pass
D5: pass

## Dispositions

R1: refuted as a current defect by isolated Victor (gpt-6.1-sol, medium). Original defect was real; review bookkeeping was normalized before this session. Latest raw path is repository-relative; all 25 public-path tests pass. No implementation repair or rework occurred.
R2: rejected as cosmetic; annotations do not change behavior and removing them would change the reviewed implementation without a defect.
R3: existing fail-first evidence retained in build logs. No destructive replay.
R4: rejected as optional refactoring outside this fix.
R5, R8, R9: accepted PRD limitations.
R6: existing full suite evidence reused: 5407 passed, 12 skipped, exit 0. Only review bookkeeping changed since that run.
R7: real Chromium render remains an operator check in existing plan step 15; no plan edit.
R10: external metrics writer repeat-risk remains recorded in the pending report, outside this PRD.

## Carl unavailable

Original wrapper exit 3 nesting refusal retained unchanged. Operator reports tool-free availability probes: gemini-4-neon quota exhausted; gemini-3.8-flash unavailable; native gemini absent. Optional Carl omitted. No retry or guard bypass.

## Verification

Victor: refuted: true. Current metrics have no personal home prefix; 25 public-path tests pass. Narrow skill suite: 36 passed, 2 skipped, 26 subtests passed. Prior full suite: 5407 passed, 12 skipped, exit 0. Prior validator valid and braid zero drift. Immutable reviewer evidence and original rubric verdicts retained.

Verdict: converged
Tests: 5407 passed, 0 failed, 12 skipped
batch suite: 5407 passed, 0 failed, 12 skipped, exit 0

Exit: committed; no surviving findings, no implementation rework. Item ledger findings array records the surviving set; original raised findings remain in the preserved pending report and raw reviewer sections above. Victor ran as isolated gpt-6.1-sol / medium; verdict saved in docs/dev/tmp/00208-victor-result.md and quoted above.
