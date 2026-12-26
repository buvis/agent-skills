# PRD 00208: blocked review cycle 1

Review snapshot: `1443b2d39625b67e1b21ef322238e6507291f38d`. Range: `547e314bd3564d80d049c4dd59e14b3c18ecbaba..1443b2d39625b67e1b21ef322238e6507291f38d`.

This is a partial review record, not the canonical completed cycle review. No convergence or finalize transition occurred because the required Carl lens could not run.

## Blocker

Carl's real source wrapper was invoked with explicit `gemini-4-neon`. It exited 3 before reaching a model: `refusing nested dispatch (already inside a CLI agent)`. The nesting guard remains intact. No shell workaround, removed host marker, direct backend call, or model substitution was used. No retry can change this deterministic guard refusal. No model or effort execution evidence exists for Carl.

Resume requires the Carl wrapper to run outside a nested CLI session, or an explicit operator-authorized transport that preserves every guard. Do not retry the same nesting refusal automatically. Reuse successful reviewer evidence only after validating the implementation fingerprint and receipt hashes. Finish required adversarial verification, disposition, exit rule, batch suite, item ledger and canonical consolidated review before the phase transition. PRD 00208 stays in WIP; cycle 1 and base are unchanged. No push, merge, plan edit, 00183 edit, or next-PRD selection occurred.

## Provider coverage and evidence

provider_review_guard: satisfied

Both complete Alice/Blake/Bob rosters ran in isolated contexts. Each Blake received only the WIP PRD, blind rubric and output format, with no diff, card, task, implementation or prior-review context. Kiro was restricted to read/glob/grep tools and no shell.

- Anthropic Alice/Blake/Bob: Kiro `claude-opus-5.5`, xhigh. Native Claude was excluded because its quota reset is December 20 at 10:00 Europe/Prague.
- OpenAI Alice/Blake/Bob: native Codex `gpt-6.1-sol`, high. Their immutable runtime logs preserve actual selected model and effort.
- Eve: isolated native agent, explicit `gpt-6.1-sol`, high, using the complete Eve persona.
- Carl: wrapper refused before backend execution; unavailable.

All six mandatory helper receipts passed the host adapter's `bob_gap` check: current implementation fingerprint, PRD/cycle/root, raw and output hashes, provider model/effort evidence, permission status and complete mandatory rubric lines. The first local validation attempt lacked the plugin CLI import path; adding the existing module directory resolved that inspection error. No receipt or raw event was changed.

Evidence root: `~/.local/state/autocodex/reviews/00208-c1/`. Original prompts, outputs, helper receipts, raw event logs, stderr, pre-correction metrics row, consolidation, and receipt validation remain there. Each following name is relative to that root.

- `anthropic-alice.txt.receipt.json`: output SHA-256 `0e26deebf2b3c80613c47d728f3e2d657bded04250630c0c703b322d9b900fb7`; raw `anthropic-alice-1a11b5db07d0421f9b1d73088db133b4.jsonl` SHA-256 `a120a52ff80b9d13150838d3277b96c4f0b56db4b6738866ca50a53da5d34831`.
- `anthropic-blake.txt.receipt.json`: output SHA-256 `5ff6dd00b8e7424389af7bfb4f2fe8af9acd6a67a50ffb44ef7c4bb5ff867b58`; raw `anthropic-blake-12cb65e346de432480f3a6def6964b2c.jsonl` SHA-256 `4bbef209eada950b5db90e6ba41320cdb71794490ede6387d2505a342495adac`.
- `anthropic-bob.txt.receipt.json`: output SHA-256 `3df6cb783192f805989054916ab47ae6f5ef7b45bd7edbcd407a25b418806184`; raw `anthropic-bob-c79eab47b7004d64bc870897036a23c5.jsonl` SHA-256 `d22a99699ff45466f27fe5478d0d6673e7253aed290193d3c51a5d0811d0cbbc`.
- `openai-alice.txt.receipt.json`: output SHA-256 `b148c7e39ecfb2df87b35677f8293404e045eb92d0019b9a19ffb05ac3423c74`; raw `openai-alice-31842e2588204ba3a4e086c9345e7cf7.jsonl` SHA-256 `818b244a6df748cd36486987864476d8c7e2259e04db5b45f7c17ec98ea9ec31`.
- `openai-blake.txt.receipt.json`: output SHA-256 `f4a6a887b592790142272ea2bf3f872e7c0c098c9a53b63563f5a53d75cb9a8a`; raw `openai-blake-d2fbb75ba93c4ab1b5c3cf4830168f68.jsonl` SHA-256 `789f31af3a069948227ab9a09085df9d7ced805e676ba882426d5a1cbcc3ff51`.
- `openai-bob.txt.receipt.json`: output SHA-256 `33d30d106f268fefbfb46a074021d857e4b6939115681d77accc0cf86525b737`; raw `openai-bob-57cab449dc2640779cc7f1ab49b7d8e0.jsonl` SHA-256 `1465b7f2e85e7713d6ef231b80094cc7c532fe4171b7201f3c018eaed946b650`.

OpenAI actual model/effort was also checked in each native session `turn_context`, preserved in `openai-runtime-models.json`. Each original line is immutable and identified below.

- bob: `~/.codex/sessions/2026/12/18/rollout-2026-12-18T18-47-10-01a28a43-d3c3-7ae0-8146-08770cb46e6b.jsonl:9`, `gpt-6.1-sol` / `high`, line SHA-256 `933a6decb6f0bceb63cd477f53968a41633c143434504e945df4f3642423c2d8`.
- alice: `~/.codex/sessions/2026/12/18/rollout-2026-12-18T18-47-10-01a28a43-d3c3-7b13-a03c-19e29f2a2dab.jsonl:9`, `gpt-6.1-sol` / `high`, line SHA-256 `0b1d23c26741f7b1cfa9b295feb8c6d8ddda5214aec9ad119fb9206276f9e79e`.
- blake: `~/.codex/sessions/2026/12/18/rollout-2026-12-18T18-47-10-01a28a43-d3c3-7281-8f77-7fb91336da29.jsonl:9`, `gpt-6.1-sol` / `high`, line SHA-256 `df00303b6b5f09a232a41fe336c2c3743ba8d7c44f38df1a380eab60bb2083d5`.

The Codex raw streams also report a pre-existing deprecation warning: `[features].multi_agent` should migrate to `[agents].enabled`. No host config change was made. This report holds that out-of-scope follow-up.

The raw source personas define consensus R1-R4 and R6-R13, blind B1-B19, and doubt D1-D5. Bob received the complete Eve doubt and de-slop appendix. The user's R1-R5 wording does not name a separate source rubric, so no additional rubric IDs were invented. All original rubric lines follow below.

## Consolidated Findings

| Ref | Consensus | Severity | Issue | File | Task | Found By |
|-----|-----------|----------|-------|------|------|----------|
| R1 | [4/7] | 🟠 | Line 11 of the tracked `docs/dev/project-management/autopilot/autocodex-metrics.jsonl` is the new 00208 review row. Its `raw` field holds an absolute personal home path (`/Users/<user>/git/src/worktrees/...`). Earlier rows use repo-relative `docs/dev/project-management/autopilot/autocodex-sessions/...` paths. This repository is public, so the path leaks a username and machine layout. It also makes `scripts/test_public_doc_paths.py::test_tracked_project_management_documents_carry_no_personal_home_prefix` fail, which turns the PRD success criterion `uv run python scripts/gate.py` red. The plan's earlier `PASS 5407` result at `6ecadea` came before this row was written. Fix: rewrite the value as a repo-relative path, as on lines 1-10 | docs/dev/project-management/autopilot/autocodex-metrics.jsonl:11 | general | ALICE_ANTHROPIC, BOB_ANTHROPIC, ALICE_OPENAI, BOB_OPENAI |
| R2 | [2/7] | ⚪ | The new test methods and `assert_names` add type annotations (`-> None`, `list[str]`). No other test in the file has them, so the style drifts from the surrounding code. Drop them to match | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:308 | 1 | ALICE_ANTHROPIC, BOB_ANTHROPIC |
| R3 | [2/7] | ⚪ | Cannot statically verify: the three new tests fail on the tests-only commit `1565606` and pass at HEAD | N/A | 1 | BOB_ANTHROPIC, BOB_OPENAI |
| R4 | [1/7] | ⚪ | `MermaidTests` now calls `runpy.run_path(str(SCRIPTS / "mermaid_to_png.py"))` three times: in `run_main` at line 289, in the new test at line 309, and in `assert_names` at line 329. The new test also copies the success branch of the fake renderer in `run_main`. A `setUp` with `self.mod = runpy.run_path(...)`, which `EmbedTests` already uses, removes the repeated loads | skills/publish-confluence-docs/tests/test_confluence_exit_codes.py:309 | 1 | ALICE_ANTHROPIC |
| R5 | [1/7] | ⚪ | The PRD lists a known risk and no user-facing text mentions it: re-publishing a page that already has an attachment from a repeated heading uploads `Flow_2.png` as a new attachment, and the old attachment can stay orphaned on the page. The SKILL.md Notes bullet and the CHANGELOG line match the PRD text exactly, so this is a PRD gap, not an implementation defect. | skills/publish-confluence-docs/SKILL.md:142 | general | BLAKE_ANTHROPIC |
| R6 | [1/7] | ⚪ | Cannot statically verify: the full gate `uv run python scripts/gate.py` passes on the tree under review | N/A | general | BOB_ANTHROPIC |
| R7 | [1/7] | ⚪ | No real mmdc/Chromium render has confirmed that `Flow.png` and `Flow_2.png` both appear. Only the faked renderer did. Plan step 15 already records this check. | docs/dev/project-management/plans/next-feature-backlog-confluence.md | general | BOB_ANTHROPIC |
| R8 | [1/7] | ⚪ | A heading that sanitizes to an empty name still gives `.png`, and a second one now gives `_2.png`. The PRD Risk section puts this out of scope. | skills/publish-confluence-docs/scripts/mermaid_to_png.py | 2 | BOB_ANTHROPIC |
| R9 | [1/7] | ⚪ | Names are unique within one run only. A second run into the same output directory can still overwrite files. An existing Confluence attachment from a repeated heading can stay orphaned. The PRD Risk section accepts both. | skills/publish-confluence-docs/scripts/mermaid_to_png.py | 2 | BOB_ANTHROPIC |
| R10 | [1/7] | ⚪ | The absolute `raw` path comes from the autocodex metrics writer, which now writes absolute paths where earlier rows were relative. That writer lives outside this repo, in the autopilot plugin. | N/A | general | BOB_ANTHROPIC |

## Disposition at pause

- R1: corrected review bookkeeping only. The metrics reference now uses the existing repository-relative form. The original metrics row and immutable raw session remain preserved. The public-path regression suite passed 25 tests. The required adversarial HIGH-finding verification is not claimed complete; resume the skill's Verify step before closing the cycle.
- R2: pending disposition after the roster completes. This is a low style suggestion, with no behavioral defect reported. No implementation repair was dispatched during the blocker.
- R3: no new replay was run. Existing fail-first build evidence remains unchanged; do not execute the reviewer's suggested stash/checkout command against the live worktree.
- R4: pending disposition; a single-voice low refactor suggestion.
- R5, R8, R9: known limitations accepted by the PRD; orphan attachment cleanup, empty sanitized headings and uniqueness across separate runs are outside this change.
- R6: full pytest completed with 5407 passed, 12 skipped, exit 0. The earlier build gate was PASS 5407 FAIL 0 SKIP 12 EXIT 0 before the metrics row was added.
- R7: actual PNG rendering remains blocked by Chromium sandbox restrictions. The existing worktree plan holds the operator check; this review did not edit that plan.
- R10: a repeat-risk in the external autocodex metrics writer. The reviewer attributes it to the plugin, but this session did not verify that attribution. Inspect the host writer in its owning repository before fixing it. This report is the durable follow-up record.

## Verification

- `uv run pytest scripts/test_public_doc_paths.py -q`: 25 passed, exit 0.
- `uv run python3 skills/create-skill/scripts/validate_skill.py skills/publish-confluence-docs`: valid, exit 0.
- `braid --check`: 173 current, 20 ignored, zero drift, exit 0.
- `uv run pytest`: 5407 passed, 12 skipped in 443.22 seconds, exit 0. No tests were filtered or xfailed.

## Dispatch counts

```
fast-track:alice 2
fast-track:blake 2
fast-track:bob 2
fast-track:carl 1
fast-track:eve 1
fast-track:ivan 1
fast-track:tess 2
```

All review dispatch rows closed at terminal completion. Carl closed as error, the six helper lanes and Eve as ok. No item completion row was written, because the card remains blocked. The two Tess rows and one Ivan row belong to the existing build.

## Raw reviewer results

### ALICE_ANTHROPIC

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

### BLAKE_ANTHROPIC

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

### BOB_ANTHROPIC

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

### ALICE_OPENAI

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

### BLAKE_OPENAI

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

### BOB_OPENAI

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

### EVE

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


### CARL

Command: bash <autopilot-plugin-root>/skills/use-gemini/scripts/gemini-run.sh -m gemini-4-neon -f <evidence-root>/carl-prompt.md -o <evidence-root>/carl.txt
Exit: 3
stderr: refusing nested dispatch (already inside a CLI agent)
No guard was changed. No Carl model was reached.
