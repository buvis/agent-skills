# agoge strategy profile: agent-skills (master)

Target `~/git/src/github.com/buvis/agent-skills` (`<repo>`), branch `master`, HEAD
`122bcf490189dadfeef6c846f504f7db886585d6` (2026-12-06; latest tag still `v0.2.0` at `f2b82d8`,
same on `origin`). Recon 2026-12-06. Shorthand: `UV` = `uv run --directory <repo>`; `<S>` = a lane
scratch dir made with `mktemp -d "${TMPDIR:-/tmp}/agoge-<lane>.XXXXXX"`. Facts marked
**[2026-10-25]** or **[2026-10-18]** come from earlier profiles and were not re-run today.

Changes since the previous recon (`f2b82d8`, 565 commits, most `chore(autopilot)`/`docs`; 215
files outside `docs/dev` changed, +26370/-3636):

- **braid left the repo** (`2e2fe36 feat(braid)!`): `src/agent_skills_braid/`, `bin/braid*`,
  `tests/test_braid*.py` are deleted; `pyproject.toml` is now `package = false`, no console script.
  braid is the external buvis-gems tool; `tests/test_retire_bundled_braid.py` pins the removal.
- **New skills (12)**: catchup-herdr-gallery, use-herdr, design-cricut, copy-rich-text, manage-bim,
  create-adr, build-mcp-server, explore-abap-solution, document-abap-solution,
  review-abap-solution-documentation, write-abap-specs, publish-confluence-docs. explain-bim-system
  and create-note were retired. 62 skills with `SKILL.md` now (was 50).
- **Large hardening**: use-qwen archive extraction rewritten fail-closed (`trees.py`,
  `trees_names.py`, ~3000 lines of new tests; the bare `extractall` flagged last time is gone,
  `trees.py:414` now uses `filter="data"`); sweep-fix deadline/kill-tree/`--control-rev`
  (`sweep_preimage.py`, `sweep_report.py`, `sweep_rule_pack.py`); glean ledger validation;
  distil-memory untrusted-JSON prompts, docket exit codes, `portable.py`; purge-devtmp manifest
  safety and PRD-number boundary; brush store-relative manifest and `applied` flag; debrief
  malformed-input handling; review-deps-prs per-repo failure exit 2; check_links scoped to root.
- **Gate and CI**: new `scripts/gate.py` (prints `PASS n FAIL n SKIP n EXIT n`),
  `scripts/test_public_doc_paths.py` (fails on personal home prefixes in tracked
  `docs/dev/project-management` files, this profile included), CI job `skill-integrations`.
- No release since `v0.2.0`: `[Unreleased]` holds the breaking braid removal plus 135
  `feat|fix` commits.

## Surfaces

### Working tree and fences

- `git status --short` at recon start and end: the two modified `loop-metrics.jsonl` files and two
  untracked `docs/dev/project-management/autopilot/reports/202610271200-*` files the dispatch named
  as pre-existing. Unchanged by recon. Nothing may be stashed or cleaned.
- Write fence armed: `CLAUDE_UNATTENDED=1` today. A Bash redirect to a literal path in `<S>` worked;
  `Write` into `<S>` worked. Interpreter writes (`uv run`, `python3`, `bash x.sh`) are not gated,
  so a probe must point every output at `<S>`.
- warden still refuses a `for` loop variable as a command (`blocked $s: unknown command`, re-checked
  today). aegis still blocks `head` (re-checked today) and by policy `cat`/`tail`/`grep`/`find`.
  A plain pipe (`echo a | wc -l`) passed today, but loops and multi-step probes still belong in a
  scratch `.sh` run as `bash <S>/x.sh`.
- **Public-repo rule**: the repo is public and `scripts/test_public_doc_paths.py` scans tracked
  project-management docs. Lanes and the master must keep personal home paths, encoded
  `-Users-<name>` prefixes and usernames out of any finding text that lands in the repo.
- Running the product writes ignored `__pycache__/` dirs into skill folders (seen today under
  build-mcp-server, publish-confluence-docs, catchup-herdr-gallery, design-cricut): a product
  byproduct, listed, not a lane write. Pass `-p no:cacheprovider` to pytest to avoid `.pytest_cache`.

### Test suites (all run today, 2026-12-06)

| Suite | Exact command | Observed |
|---|---|---|
| Whole Python suite | `UV pytest -q -rs -p no:cacheprovider --durations=10` | `5073 passed, 12 skipped, 4 subtests passed in 456.94s`, exit 0. Skips: 8 survey (`needs the optional tree_sitter_language_pack`), 1 use-qwen Win32 job object, 1 build-mcp-server (`install mcp==2.3.0`), 2 publish-confluence-docs (`needs python-docx, pymupdf, pyyaml`). The tarfile DeprecationWarning of last recon is gone. Slowest: `test_run_eval_harness_outcomes.py::test_baseline_and_gate_timeouts_are_suspect` 9.48 s |
| Gate wrapper | `UV python scripts/gate.py` | Not run separately (it runs the same suite); `scripts/test_gate.py` (11 tests) passes inside the suite |
| Root + scripts tests | `UV pytest --collect-only -q tests scripts` | 241 collected |
| Skill integrations (extras) | `uv pip compile --directory <repo> --python-version 3.13 --quiet skills/build-mcp-server/pyproject.toml skills/publish-confluence-docs/pyproject.toml -o <S>/skill-requirements.txt`, then `UV --python 3.13 --with-requirements <S>/skill-requirements.txt pytest skills/build-mcp-server/tests skills/publish-confluence-docs/tests -q -rs -p no:cacheprovider` | compile ok (PyPI reachable); `31 passed, 6 warnings, 7 subtests passed in 9.40s` (the three suite skips run here) |
| review-deps-prs shell | `bash <repo>/skills/review-deps-prs/scripts/test_list_dep_prs.sh` | 17 passed, 0 failed (was 6) |
| use-codex shell | `bash <repo>/skills/use-codex/scripts/test_codex_run.sh` | 44 passed, 0 failed |
| use-gemini shell | `bash <repo>/skills/use-gemini/scripts/test_gemini_run.sh` | 18 passed, 0 failed |
| use-sonnet shell | `bash <repo>/skills/use-sonnet/scripts/test_sonnet_run.sh` | 40 passed, 0 failed |
| use-qwen shell | `bash <repo>/skills/use-qwen/scripts/test_qwen_run.sh` | 116 passed, 0 failed |
| use-qwen eval automation | `bash <repo>/skills/use-qwen/scripts/test_eval_automation.sh` | 31 passed, 0 failed |
| debrief-meeting SPA | `npm --prefix <repo>/skills/debrief-meeting/app test` | `node --test src/lib/derive.test.js smoke.test.js`: 62 pass, 0 fail, 608 ms |
| Lint | `UV ruff check`; `UV ruff format --check` | `All checks passed!`; `14 files already formatted` |
| Skill validator | `UV python3 skills/create-skill/scripts/validate_skill.py skills/<name>` | scratch loop over `skills/*/` with `SKILL.md`: `pass=62 fail=0` |
| Changelog names | `python3 <repo>/scripts/check_changelog_skills.py` | exit 0, no output |
| Self-tests | `UV python3 skills/structure-git-repo/scripts/structure_repo.py --selftest`; `UV python3 skills/document-abap-solution/scripts/check_run.py --selftest`; same for `review-abap-solution-documentation/scripts/check_review.py` and `check_trust.py` | `DELIVERABLE: helper self-test only (67 checks)`; three `selftest OK` |

Collection: `pyproject.toml` `testpaths = ["tests", "skills", "scripts"]`, `--strict-markers`,
dev group `pytest`, `pyyaml`, `ruff`, `shapely` (new, for design-cricut). Root `conftest.py` fixtures
`write_executable_stub`, `isolate_home`, `deny_access`, `run_resolved_tool` (pinned by
`tests/test_conftest_fixtures.py`). CI (`.github/workflows/ci.yml`, read today): `test` (ubuntu,
py 3.10 + 3.13, installs rg on PATH and ast-grep off PATH via mise), `skill-integrations` (ubuntu +
windows, the extras command above), `windows` (3.13, `pytest -ra`, capability probe step), `shell`
(globs `skills/*/scripts/test_*.sh`: six suites), `lint` (ruff, validator loop, changelog check and
its test), `node` (`npm ci`, template-matches-fresh-build check, `npm test`).

### CLI entry points

- **No repo CLI any more.** braid is external: `command -v braid` resolves to the buvis-gems pipx
  install, `braid --version` -> `buvis-gems, version 0.21.0`. Its flags: `--dry-run|--check`,
  `--source`, `--policy`, `--agents-root`, `--claude-root`, `--no-claude`, `--kiro*`, `--no-kiro`,
  `--config`, `--config-dir`, `--update`, `--feedback`. There is no `--config-root`. Proven today
  with scratch roots: `braid --config <S>/braid/cfg/buvis-braid.yaml` (holding `sources: []`)
  `--dry-run --no-kiro --source <repo> --agents-root <S>/braid/agents --claude-root
  <S>/braid/claude` -> exit 0, `0 linked, 0 generated, 0 current, 20 ignored, 0 removed ... 104
  change(s)`, scratch roots stayed empty. **DANGER:** without `--config`, both `--*-root` flags and
  `--no-kiro`, braid reads and writes the operator's real config and links. `--update` and
  `--feedback` reach the network / a browser: never pass them.
- **Skill scripts, `--help` exit 0 today**: `catchup-herdr-gallery/scripts/scout_gallery.py`
  (`[--ledger] {new,record,status}`, `new --index URL|file --limit`), `design-cricut/scripts/
  check_design.py` (`svg [--mat {12x12,12x24}] [--size-mm W H] ...`), `make_coupon.py output`,
  `publish-confluence-docs/scripts/confluence_attach.py` (`[--token] page_id files...`),
  `glean.py`, `sweep.py` (now also `--control-rev REV`), `purge_devtmp.py`, `trash_untracked.py`,
  `collect_facts.py`, `docket.py` (`{save,start,next,decide,unpublished,cursor}`), `funnel.py`,
  debrief `parse.py`/`build.py`, `check_links.py`, `ground_prd.py`, `survey/scripts/run.py`,
  `run_eval_harness.py` (`{vet,verify,render,run}`), `audit_qwen.py`, `review-design-doc/scripts/
  claim_ladder_scan.py`.
- **No argparse, `--help` not honoured** (today): ABAP `check_run.py`, `check_review.py`,
  `check_trust.py` print `not a directory: --help` and exit 2 (they take `DIR` or `--selftest`);
  `publish-confluence-docs/scripts/md_to_confluence.py --help` -> `FileNotFoundError: ... '--help'`
  traceback, exit 1; `md_to_docx.py` and `pdf_to_md.py` -> `ModuleNotFoundError` (`docx`,
  `pymupdf`) in the root env; they run only with the extras requirements above.
- **ALARM: `copy-rich-text/scripts/copy_rich.py` writes the operator's system clipboard.** It treats
  any first argument other than `-f FILE` or `-` as literal content. Recon ran `copy_rich.py --help`
  today: it printed `Rich text copied to clipboard.` and replaced the operator's clipboard with the
  rendered text `--help`. In the root env `import AppKit` fails, so the write goes through
  `textutil` then `pbcopy` (`copy_rich.py:632-659`). Lanes run it only with PATH shims for
  `textutil` and `pbcopy` in `<S>/bin`, never bare.
- Proven runs today (outputs under `<S>`): `scout_gallery.py status` with `HERDR_APP_HOME=<S>/herdr`
  -> exit 0, JSON with empty counts; `new --index <S>/index.json` on `{"mods":[]}` -> exit 1
  `error: the index is not schemaVersion 1 ...`; `make_coupon.py <S>/coupon.svg` -> `60 x 30 mm`;
  `check_design.py <S>/coupon.svg` -> `Cut outline 60.000 x 30.000 mm, 6 holes`, exit 0;
  `purge_devtmp.py --repo <repo>` (preview) -> `DRY-RUN (use --apply): trash=0 across 1 store(s)`;
  `survey/scripts/run.py` from `<repo>` -> exit 0, 2815 bytes, `_degraded: tree-sitter
  unavailable_` then `*brief truncated*`; `check_links.py --root <repo>` -> exit 1,
  `442 dangling, 0 scan errors` (was 228), and no finding outside `<repo>` any more.
- Not usable: `convert-to-icon/scripts/convert_to_icon.py` (`No module named 'PIL'`, today);
  `publish-confluence-docs/scripts/mermaid_to_png.py` needs `npx --no-install mmdc` from
  `skills/publish-confluence-docs/node_modules`, which does not exist (no `npm install` run there).
- Shell wrappers unchanged in kind: `use-{codex,gemini,sonnet,qwen}/scripts/*-run.sh`,
  `run-eval.sh`, `promote-default.sh`, `mock-llama-server.py PORT MODE_FILE MODEL_ID...`
  **[2026-10-18]**. catchup scripts and `list-dep-prs.sh` touch operator remotes / every repo the
  token sees: never live from a lane.

### Dev server / browser / database / externals

- **Server:** none. debrief `app/package.json` has `build` and `test` scripts only; the product is a
  single static `debrief.html` **[2026-10-18, package.json changed since only in versions]**.
- **Browser:** no driver. `skills/debrief-meeting/app/node_modules` today: `jsdom` present, no
  `playwright`, `puppeteer` or `@playwright`; `mise which playwright` -> "playwright is not a mise
  bin". `~/Library/Caches/ms-playwright` now holds chromium and headless shell 1228/1234,
  firefox-1538, webkit-2336, ffmpeg-1011, but no package drives them; warden blocked launching
  browsers **[2026-10-18]**, not re-tried. jsdom is the only DOM path.
- **Database:** none **[2026-10-25]**; the new skills add none (read today: ledgers are JSONL
  files). File stores: glean ledgers, distil docket queue and memory store,
  `.trash/<date>/manifest.tsv`, debrief `transcript.json`/`extract.json`, use-qwen evidence and
  registries, herdr `gallery-ledger.jsonl` (under `HERDR_APP_HOME`, default
  `~/.config/herdr-app`).
- **Externals:** GitHub via `gh` reachable (`gh api repos/buvis/agent-skills --jq .default_branch`
  -> `master`; `git ls-remote --tags origin` -> `v0.1.0`, `v0.2.0`). **llama-server is now
  listening** on `127.0.0.1:8080` (`/health` -> `{"status":"ok"}`; `/v1/models` serves
  `unsloth/gemma-4-31B-it-GGUF:UD-Q4_K_XL`, n_ctx 32768). It is operator state, not a lane target:
  no completions against it. PyPI reachable (the compile step above). herdr.dev index
  (`https://assets.herdr.dev/mods/index.json`, `scout_gallery.py:28`), Confluence
  (`CONFLUENCE_BASE_URL`, `CONFLUENCE_TOKEN`), Jira (`JIRA_BASE_URL`), SAP: not contacted; recon
  has no Confluence/Jira/SAP instance. macOS clipboard: live, see the ALARM above. Model CLIs
  present **[2026-10-18]**, every shipped test stubs them. Operator `HOME` state is read-only, never
  a lane target.

### Flagged for lanes

- `copy_rich.py` clobbers the clipboard on any argument, including `--help` (above). Likely a
  defect: no argparse, no dry run.
- `md_to_confluence.py --help` tracebacks; ABAP checkers answer `--help` with `not a directory`.
- `confluence_attach.py:52-57` passes `Authorization: Bearer <token>` on the `curl` argv (visible in
  the process table) and builds `-F file=@<path>` from a file name; `page_id` goes into the URL
  unvalidated. Read today; not probed.
- `scout_gallery.py` fetches a remote JSON index (64 MiB cap, https only) and its keys end up in
  shell commands and URLs; `is_safe_key` and `clean_text` are the guards (`:75-81`, `:67-72`).
- Release truth: `v0.2.0` is 565 commits behind HEAD; `[Unreleased]` holds a breaking removal
  (`feat(braid)!`) under `### Removed` while `pyproject.toml` still reads `0.2.0`. 135 `feat|fix`
  commits since the tag (`git log v0.2.0..HEAD -E --grep='^(feat|fix)(\(|:|!)'`), 10 of them
  `fix(deps)` Renovate bumps.
- `check_links.py --root <repo>` dangling count rose from 228 to 442, mostly audit/design/PRD
  prose naming moved PRDs; this profile is one source (`docs/dev/project-management/x.md`).
- `brush/scripts/collect_facts.py` without `--fast` writes a commit object into the target repo
  **[2026-10-18]**: only on scratch clones.

## Per-specialist strategy

| Specialist | Verdict | Tactics / reason |
|---|---|---|
| olivia (recon) | ran | This profile. |
| walter (journeys) | **armed** | Below. |
| heidi (integration, file stores) | **armed** | Below. No DB; the contracts are file stores, CLI seams and the external braid. |
| judy (UX through a browser) | **unarmed** | No browser driver: `skills/debrief-meeting/app/node_modules` holds jsdom only (no playwright/puppeteer), `mise which playwright` fails, no serve script. Cached browser binaries have no package to drive them, and warden blocked launching them on 2026-10-18. jsdom mounts belong to walter, labelled "jsdom, not a browser". |
| wendy (release, changelog truth) | **armed** | Below. |
| peggy (performance) | **armed**, observation-only | Below. Stated budgets: survey 5 KB brief and 50-file layer cap, sweep `--deadline` 300 s, scout index 64 MiB. Everything else is a number plus method, no budget. |
| trudy (runtime security) | **armed on surface** | Hostile-input surfaces exist: tar template archives into use-qwen `trees.py` (rewritten), meeting text and DOCX into `debrief.html`, a remote gallery index into `scout_gallery.py`, Markdown/HTML into `copy_rich.py` and the Confluence converters, file names and tokens into `confluence_attach.py`'s `curl` argv, path movers (brush, purge-devtmp), glean secret prescreen and ledgers, sweep argv, transcript text into distil-memory judge prompts, `list-dep-prs.sh` repo names. Tactics below. Decided on surface alone; whether she runs is decided at dispatch. |

### walter

1. **Debrief round trip.** Write a 4-cue VTT to `<S>/m.vtt`; `UV python3
   <repo>/skills/debrief-meeting/scripts/parse.py <S>/m.vtt --out <S>/out`; `UV python3
   <repo>/skills/debrief-meeting/scripts/build.py <S>/out`. Mount `<S>/out/debrief.html` in jsdom
   via a scratch `mount.mjs` that loads jsdom with
   `createRequire('<repo>/skills/debrief-meeting/app/package.json')('jsdom')`; assert 7 tabs, no
   errors. Add an `extract.json` with one matching and one non-matching `corrections` entry; then a
   single-speaker transcript (People tab must name one speaker, no spread score). Feed `.srt`,
   Teams `.txt`, and a `zipfile`-built `.docx`: message or success, never a traceback.
2. **Herdr gallery triage** (`mocked` index). `HERDR_APP_HOME=<S>/herdr`; write a schemaVersion-1
   index to `<S>/index.json` (shape per `catchup-herdr-gallery/SKILL.md` and
   `test_scout_gallery.py`); `scout_gallery.py new --index <S>/index.json`; `record <S>/v.jsonl
   --batch <batch>` with `skip` and `defer` verdicts; `status`; `new` again: decided mods stay
   quiet; raise stars past the resurface rule (>= 25 and 4x growth) and the skipped mod returns.
3. **design-cricut.** `make_coupon.py <S>/c.svg`, `check_design.py <S>/c.svg` (proven), then a
   hand-written SVG that exceeds the `12x12` mat, one with a 1.0 mm hole, one with no cut path:
   each a clear refusal with the measured number.
4. **copy-rich-text through shims only.** Scratch `run.sh` with `PATH=<S>/bin:$PATH`, where
   `<S>/bin/pbcopy` writes stdin to `<S>/clip.rtf` and `<S>/bin/textutil` copies its input file to
   stdout; run `UV python3 <repo>/skills/copy-rich-text/scripts/copy_rich.py -f
   <repo>/skills/copy-rich-text/assets/test_payload.md` and `JIRA_BASE_URL=https://jira.example.invalid`
   with a bare `ABC-123`: the key is linked, links and lists survive. Verify the shim was hit before
   trusting any result; if `<S>/clip.rtf` is absent, stop: the real clipboard was written.
5. **purge-devtmp.** `git init <S>/repo`; under `docs/dev/tmp/` an old file (`touch -t` 40 days
   back), a fresh file, `file00123.conf` with a live PRD `00123-x.md` in `prds/wip/`, a directory
   symlink, and an old dir holding a nested repo; preview, then `--apply`: `file00123.conf` is
   trashed (fix `905fc0a`), the link is trashed as a link and its target untouched, the nested repo
   moves as one unit; restore one row by its manifest instructions.
6. **brush trash.** `trash_untracked.py --repo <S>/repo scratch.txt` preview (JSON `applied:
   false`) then `--apply` (`applied: true`); refusals for a tracked file, an outside absolute path,
   `docs/dev/project-management/x.md`, `.env`, and a directory holding `.env`.
7. **glean on scratch dotfiles.** Scratch `run.sh` exporting `HOME=<S>/home`, `git init --bare
   <S>/home/.buvis`, ledger `<S>/ledger.json`; `scan`, decide, `scan` again; `check-staged` with a
   soft hit (exit 0) and a `ghp_`+20 chars hit (exit 1, label `HARD:github-token`).
8. **review-deps-prs through a `gh` shim** (`mocked`): two repos, one whose `pr list` fails -> exit
   2, failing repo named on stderr, the other repo's PRs still listed.
9. **create-skill -> external braid.** `init_skill.py demo-skill --path <S>/skills --resources
   scripts,references`; `validate_skill.py <S>/skills/demo-skill`; then the proven braid dry-run
   shape above with `--source <S>/skills` added: `demo-skill` is listed, scratch roots stay empty.
10. **use-qwen against the mock** (never the live 8080 server): `mock-llama-server.py <free port>
    <S>/mode mock-candidate`, scratch `PI_CODING_AGENT_DIR`, `QWEN_APPROVED_REGISTRY`, PATH stubs
    for `pi`/`mise` as `test_qwen_run.sh` lays them; `qwen-run.sh --preflight` ok, then `fail500`
    -> `completion_failed`. Pin the provider with `-P` so auto-detect cannot pick port 8080.
11. **sweep on a scratch registry** (`--kind rg --registry <S>/registry.csv --cwd <S>/repos/a --out
    <S>/sweep.md`, `HOME=<S>/home`), then a zero-hit sweep with `--control-rev <fix sha>` in a
    scratch repo: verified exit 0; without it: `Unverified: control term not found`, exit 1.
12. **distil-memory docket** without a model: `docket.py save/start/next/decide/unpublished/cursor`,
    `write.py write --store <S>/store`, `unpublished` against an absent store (stderr warning).

### heidi

1. **Error paths, no tracebacks:** malformed `extract.json`/`transcript.json` for `build.py`;
   malformed glean ledger (list root, bad `decided`, non-string `sha256`); corrupt docket queue;
   `sweep.py --registry <S>/missing.csv`; `run_eval_harness.py render` on malformed `run.json`;
   scout `record` with a non-JSON line, an unsafe key (`-x/y`, `a/../b`) and an unknown verdict;
   `check_design.py` on non-SVG input; `md_to_confluence.py` and `md_to_docx.py` (extras env) on a
   missing file and on `--help` (known traceback); ABAP `check_run.py <S>/empty-dir`.
2. **Persistence across runs:** scout ledger append-only behaviour over three runs (no duplicate
   verdicts, `defer` returns on its date); purge-devtmp two same-day `--apply` runs share one batch;
   brush and purge-devtmp rows in one manifest restore from one base; emptying a batch removes its
   rows from both tools; glean `skip` resurfaces on content change.
3. **Two consumers of one source:** external braid's view (`20 ignored`, the dry-run count) vs
   `.braidignore` (26 non-empty lines) vs `tests/test_skill_placement.py` vs README plugin table;
   `skills/*/SKILL.md` (62) vs validator loop vs `check_changelog_skills.py`; CI `shell` glob (6) vs
   `tests/test_ci_workflow.py`; `skill-integrations` pins in the two skill `pyproject.toml` files vs
   `renovate.json` vs `build-mcp-server/tests/test_doc_pins.py` vs pins quoted in
   `build-mcp-server/SKILL.md`; `pyproject.toml` version vs `uv.lock` vs `CHANGELOG.md` vs tag;
   use-qwen `approved-models.txt` vs `default-model.txt` vs `SHIPPED_DEFAULT_ID`.
4. **External seams with shims:** `gh` shim exiting 1 for `collect_facts.py --repo <S>/repo --fast`;
   `gita` shim for `audit_qwen.py --repo <S>/repo --output <S>/a/b/out.md` (parent created);
   `claude` shim without `--tools` support for `funnel.py --dry-run` (run must fail naming it);
   a local `http.server` on 127.0.0.1 as `CONFLUENCE_BASE_URL` for `confluence_attach.py` paging
   (two pages of attachments, `next` link) and a 500 on upload.

### wendy

1. **Commits vs CHANGELOG:** `git -C <repo> log v0.2.0..HEAD --format='%h %s' -E
   --grep='^(feat|fix)(\(|:|!)'` (135) against `## [Unreleased]` (8 Added, ~67 Fixed, 6 Changed, 1
   Removed). Classify gaps: missing entry vs not user-visible (deps bumps, test-only fixes such as
   `7e8d83a`, `c22749b`) vs mistyped. Check each new skill has an Added bullet (12 new; retired
   explain-bim-system and create-note: is the retirement recorded?).
2. **Release state:** breaking `feat(braid)!` sits unreleased while `pyproject.toml` reads `0.2.0`
   and `uv.lock` was renamed (`tests/test_retire_bundled_braid.py`). Is a release overdue, and does
   the Unreleased text tell a user how to move to gems braid (README lines 3-23 vs CHANGELOG
   `### Removed`)? Tag `v0.2.0` == origin tag; `[0.2.0]` heading shape.
3. **SKILL.md truth:** each documented command runs as written: copy-rich-text usage vs its
   clipboard side effect; publish-confluence-docs commands vs the extras they need and the missing
   `mmdc`; ABAP skills' checker invocations (`DIR`, `--selftest`, `--research-only`); design-cricut
   commands; catchup-herdr-gallery `new/record/status`; survey truncation text (fixed since last
   recon, verify against `run.py`); sweep `--control-rev` and `--deadline` text.
4. **README/AGENTS truth:** README braid setup (lines 11-23) against `braid --help` (gems 0.21.0);
   AGENTS "Before committing" (`uv run pytest`, validator, gate, `braid --check`) runs as written,
   `braid --check` only in the scratch shape.
5. **CI truth:** `ci.yml` vs `tests/test_ci_workflow.py` vs local results (all green locally, incl.
   `skill-integrations` on macOS); Windows jobs `unverified` here.
6. **Docs rot:** `UV python3 skills/review-prd-backlog/scripts/check_links.py --root <repo> --json`
   (442 dangling): split tracked prose by kind; confirm no out-of-root hits remain.

### peggy

1. Suite wall time: `UV pytest -q -p no:cacheprovider --durations=25`; recon saw 456.94 s for 5073
   tests (was 326 s for 3957). Then `UV pytest skills/use-qwen/scripts -q --durations=10` and
   `UV pytest skills/sweep-fix/scripts -q --durations=10`.
2. survey on `<repo>` and synthetic repos with 2 vs 200 top-level dirs: bytes, time, which cap fires.
3. sweep: 2 vs 20 scratch repos; `rg` shim sleeping 2 s with `--deadline 5` -> `Partial:` and no
   surviving search process.
4. use-qwen template build: archives of 100 vs 10,000 members and 10 vs 1,000 symlinks through
   `run_eval_harness.py vet` (the new per-member name checks may be quadratic).
5. scout_gallery `new` on a local index of 100 vs 50,000 mods (`--limit 0`), and ledger of 10 vs
   10,000 lines.
6. debrief parse/build at 100 vs 10,000 cues and 10 vs 5,000 distinct speakers (initials index,
   `7e96089`).
7. purge-devtmp preview/apply on 50 vs 5,000 files; glean scan with 100 vs 10,000 scratch files.
8. external braid `--dry-run` at 62 vs 500 generated skills (`--source <S>/big`).

### trudy

Benign markers only; every third-party-shaped input is a hand-written fixture (`mocked`); no
third-party host is called; all writes under `<S>` with literal paths; never the real clipboard,
never the live llama-server.

1. **Template archives (rewritten code):** tar templates with `../x`, absolute members, a member
   under `.GIT/`, `.git./`, `git~1/`, a symlink then a member through it, case and NFC/NFD aliases
   of a link name, device and FIFO members, and a 50 MB bomb, through `run_eval_harness.py vet` /
   build into `<S>`: refusal, and nothing outside `<S>`, no `.git/config` or hook in the template.
2. **Transcript -> HTML:** cues `</script><script>window.__m=1</script>`, `<img src=x
   onerror=window.__m=1>`, U+2028, speaker `<b>Boss</b>`; same via `extract.json` and
   `corrections[].to`. Assert `window.__m` undefined in the jsdom mount and no raw `<script` in the
   payload. DOCX: zip bomb, `../x` entry, non-zip.
3. **Gallery index:** local index with keys `-rf/x`, `a/$(id)`, `a/..`, names and descriptions with
   bidi overrides, zero-width and ANSI escapes, a 70 MB file, deep nesting (RecursionError path),
   and `--index http://...` (must refuse non-https). Do any of these reach the output unchanged?
4. **copy-rich-text (shims only):** HTML input with `<script>`, `javascript:` links, `file://`
   images and a Jira key inside an `href`: what reaches the shimmed `pbcopy`? Does `-f` follow a
   symlink to a file outside the working dir (read scope)?
5. **Confluence attach (local mock server):** file names with `;type=`, `,`, `"`, and `@` in
   `-F file=@...`; `page_id` of `../../x` and `1?x=`; record the request line the mock receives.
   Check whether the bearer token appears in argv of the `curl` child (a `curl` PATH shim that
   writes its argv to `<S>`). Report `mocked`.
6. **Movers:** `trash_untracked.py --apply` with `../outside.txt`, absolute outside path, symlink out
   of repo; `purge_devtmp.py --apply` where `docs/dev/tmp` is an outward symlink, where a nested
   `.git` is a `gitdir:` file pointing outside, and paths with tab or CR (must be
   `refused-unsafe-path`).
7. **glean leaks:** `api_key=MARKERVALUE`, `ghp_`+20, `sk-`+key, PEM header: output never contains
   the value (labels are fixed categories now); ledger `git_dir` outside `HOME` refused.
8. **argv and prompts:** `sweep.py --pattern '--files'`, `--control-term '-e x'`, `--control-rev
   '--output=x'`; `list-dep-prs.sh` with shim repo names holding spaces, `$(...)`, globs (`for REPO
   in $REPOS` is still unquoted); distil-memory triage with prompt-injection text through a `claude`
   shim that records its stdin: the snippet must arrive as one JSON line marked untrusted (report
   `mocked`, no model run).

## Mocking strategy

| External | Reachable? | Mock | Label |
|---|---|---|---|
| GitHub (`gh`) | yes, authenticated | Read-only single calls on `buvis/*` allowed; `list-dep-prs.sh`, catchup and `collect_facts.py` without `--fast` never live: PATH shim `<S>/bin/gh` in a scratch `run.sh` | live `verified`, shim `mocked` |
| herdr.dev mod index | not contacted | local `<S>/index.json` via `--index`; `HERDR_APP_HOME=<S>/herdr` | `mocked` |
| Confluence REST + `curl` upload | no instance | `python3 -m http.server`-style scratch handler on 127.0.0.1 as `CONFLUENCE_BASE_URL`; token `MARKER`; `curl` shim to capture argv | `mocked` |
| Jira | no instance | `JIRA_BASE_URL=https://jira.example.invalid` (only rendered into links) | `mocked` |
| SAP (ABAP skills) | no instance | checker scripts on hand-written doc trees and `--selftest`; no SAP calls exist in the scripts | `mocked` |
| macOS clipboard (`pbcopy`, `textutil`, AppKit) | live, operator's | PATH shims `<S>/bin/pbcopy`, `<S>/bin/textutil`; root env has no AppKit so the shimmed path is taken; never run with a python that has PyObjC | `mocked` |
| llama-server | **live** on 8080 (gemma-4-31B), operator's | never used; `use-qwen/scripts/mock-llama-server.py <port> <S>/mode <ids>` on another port, provider pinned with `-P` | `mocked` |
| PyPI | yes | used only to resolve the extras into `<S>`; installs land in the uv cache | `verified` |
| mermaid-cli (`mmdc`) | not installed | none; `mermaid_to_png.py` `unverified` | `unverified` |
| `gita` | present | PATH shim; sweep `--registry <S>/registry.csv` | `mocked` |
| `claude`, `codex`, `copilot`, `gemini`, `pi` | present | PATH shims as the shipped `test_*_run.sh` suites lay them | `mocked` |
| External braid | present (gems 0.21.0) | always `--config <S>/...`, both `--*-root` in `<S>`, `--no-kiro`, `--dry-run` unless roots are scratch | `verified` (scratch) |
| Operator `HOME` state | present, read-only | `HOME=<S>/home` inside a scratch `run.sh` | `mocked` |
| Model output (`extract.json`, proposals, verdicts) | not run | hand-written fixtures per each SKILL.md schema | `mocked` |
| Pillow, tree-sitter | absent | none; convert-to-icon `unverified`, survey's degraded path is the real path here | `unverified` |
| Browser | no driver | none; DOM facts are `verified (jsdom)`, never "browser" | n/a |
| Windows CI runner | not available | none | `unverified` |

Anything probed through a shim, mock server or hand-written fixture reports `mocked`, never `verified`.

## Authoring assignments

No specialist authors; a lane puts a proposed test in its finding's `fix` field. The master
authors on a branch after the lanes report:

1. copy-rich-text (clipboard side effect, newest skill without argparse) ->
   `skills/copy-rich-text/scripts/test_copy_rich.py`; runner `UV pytest skills/copy-rich-text/scripts -q`.
   Any new test must shim `pbcopy`/`textutil` through the root `write_executable_stub` fixture.
2. catchup-herdr-gallery -> `skills/catchup-herdr-gallery/scripts/test_scout_gallery.py`; runner
   `UV pytest skills/catchup-herdr-gallery/scripts -q`.
3. publish-confluence-docs -> `skills/publish-confluence-docs/tests/`; runner: the extras command in
   the Surfaces table (the root suite skips these without the extras).
4. use-qwen archive extraction -> the matching `skills/use-qwen/scripts/test_eval_tree_*.py`; runner
   `UV pytest skills/use-qwen/scripts -q`; shell paths -> `test_qwen_run.sh` (`bash <file>`).
5. design-cricut -> `skills/design-cricut/scripts/test_cricut_geometry.py`; runner
   `UV pytest skills/design-cricut/scripts -q`.
6. ABAP checkers -> `skills/document-abap-solution/tests/`, `skills/review-abap-solution-documentation/tests/`;
   runner `UV pytest <those dirs> -q`.
7. debrief scripts -> `skills/debrief-meeting/scripts/test_parse.py`, `test_debrief_build.py`
   (`UV pytest skills/debrief-meeting/scripts -q`); SPA -> `app/smoke.test.js` (new files must be
   added to the `test` script); runner `npm --prefix <repo>/skills/debrief-meeting/app test`.
8. Other script skills (brush, purge-devtmp, glean, sweep-fix, survey, review-prd-backlog,
   distil-memory, create-prd, review-deps-prs shell) -> the skill's own `test_*.py` or `test_*.sh`
   beside the script; runner `UV pytest skills/<skill>/scripts -q` or `bash <file>`.
9. Repo-level contracts (CI, placement, retired braid) -> `tests/`; runner `UV pytest tests -q`.
10. Gate before commit: `UV python scripts/gate.py`, `UV ruff check`, `UV ruff format --check`,
    `UV python3 skills/create-skill/scripts/validate_skill.py skills/<touched>`,
    `python3 <repo>/scripts/check_changelog_skills.py`, the six shell suites when a script they
    cover changed, and `braid --check` only in the scratch shape.

## Pins and vetoes

Authorization: not asserted

## Freshness stamp

- Recon date: 2026-12-06
- Target HEAD: 122bcf490189dadfeef6c846f504f7db886585d6
