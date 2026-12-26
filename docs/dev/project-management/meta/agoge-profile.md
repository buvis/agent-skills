# agoge strategy profile: agent-skills (feature/backlog-small)

Target `<repo>` = the git worktree on branch `feature/backlog-small`, HEAD
`3fb44968136a3707a31dd2c0749477ea2196ecfe`. Recon 2026-12-26. Shorthand: `UV` =
`uv run --directory <repo>`; `<S>` = a lane scratch dir made with
`mktemp -d "${TMPDIR:-/tmp}/agoge-<lane>.XXXXXX"`. Facts marked **[2026-12-23]**, **[2026-12-06]** or
**[2026-10-25]** come from earlier profiles and were not re-run today.

**Already reported, do not report again:** `docs/dev/project-management/audit-results/agoge-2026-12-23.md`
(26 findings, walkthrough pending) and `agoge-2026-12-06.md` (34 findings).

- 2026-12-23 list: **none fixed.** No commit since `a3d87d1` changes `cricut_projects.py`,
  `copy_rich.py`, `funnel.py`, `distil.py` or `sweep.py`. `vetting.py` and the runbook changed, but not
  for findings 7, 11, 12, 21 or 25. A lane may report that a finding got worse, with its number.
- Finding 14 of that list **came true**: the merge `b33d98fa` left the backup-cricut "Save for Offline"
  bullet twice in `CHANGELOG.md` (lines 49 and 59, old and long form; `master` has it once).
- 2026-12-06 list, fixed since the last profile: `check_review.py --help` (`a8aef1d6`, PRD 00229) and
  glean `git_dir` outside home (PRD 00217). The Confluence script findings (PRDs 00204-00209, 00228)
  are worked on `master` only; this branch still has the old scripts. Do not probe them here.
- The rest is parked in `docs/dev/project-management/prds/hold/`. Rejected at the walk: findings 25-28.

Changed since `a3d87d1` (44 files outside project-management, +4248/-119):

- **New skill `drive-autopilot`** (`scripts/prepare.py`, 409 lines, never probed by agoge).
- **New skill `follow-up`** (prose only, never probed).
- **use-qwen eval harness, PRD 00230**: run schema 2 with `provider_url`, `server-samples.json`, the
  `Server continuity` report block, uv-project `side_effects` vetting, URL redaction.
- glean `git_dir` checks; `check_review.py` argparse; jsdom 31.1.0; prose in design-cricut,
  backup-cricut-projects, handoff-session, sync-plan-issue, `AGENTS.md`, `README.md`.

## Surfaces

### Branch, master and CI (measured 2026-12-26 12:30 CET)

- The old alarm is **dropped**: `e1eecfd5` is on `master` and `origin/master` (both `9927581c`), and
  `skills/use-qwen` is identical on this branch and `master`.
- Branch and `master` diverge: `rev-list --left-right --count HEAD...master` = 95 / 34. The branch has
  no remote branch and no CI run of its own.
- **Alarm: CI on `master` is red** (run 51931764210). The `windows` job has 18 failures, all in
  `test_run_eval_vet_side_effects_project.py`, a file this branch shares, so this branch will most
  likely fail there too. Cause seen on macOS: `candidate_refusal(("C:\\tools\\uv.exe run pytest",))`
  answers "does not run the tests through uv run", with forward slashes it answers `None`
  (`shlex.split` drops the backslashes). The `test (3.10)` job has 2 failures, both Confluence
  redirect tests that exist on `master` only.
- `git status --short` before this write: two modified `loop-metrics.jsonl` files and two untracked
  `autopilot/reports/202612261007-*` files (the operator's). Do not stash or clean.

### Fences and dangers

- `CLAUDE_UNATTENDED=1`. Hooks blocked today: `cat` and `tail` on files, a hand-written wait loop on a
  background task, and a redirect to a source-like file (`.md`, `.py`). Write scripts with `Write`,
  then run `bash <S>/x.sh`. Use literal paths: `cd "$VAR"` then `ls` was refused.
- A lane runs inside a live Autopilot loop: `_AUTOPILOT_LOOP` and `_AUTOPILOT_LOOPS_DIR` are set.
- **Public-repo rule**: keep personal home paths and usernames out of finding text.
- Set `PYTHONDONTWRITEBYTECODE=1`, pass `-p no:cacheprovider` and `--basetemp=<S>/pt` to pytest.
- **DANGER:** `copy_rich.py` writes the operator's clipboard for any content argument. `braid` without
  scratch `--config` and roots writes real links. `cricut_projects.py backup` without `--source` reads
  the operator's real data. The `enter`, `autopilot` and `statectl` commands that `prepare.py` prints
  **change Autopilot state**: run them only in a scratch project with a scratch `HOME`.

### Test suites (run today at HEAD)

| Suite | Exact command | Observed |
|---|---|---|
| Whole Python suite | `UV pytest -q -rs -p no:cacheprovider --durations=12 --basetemp=<S>/pt` | `5948 passed, 13 skipped, 47 subtests passed in 632.75s`, with other suites running beside it. Skips: 8 survey (tree-sitter), 3 need skill extras, 1 Win32, 1 `os.waitid` |
| Python 3.10, changed areas | `env UV_PROJECT_ENVIRONMENT=<S>/venv310 uv run --directory <repo> --frozen --python 3.10 pytest skills/use-qwen/scripts skills/drive-autopilot skills/glean/scripts -q -rfs -p no:cacheprovider --basetemp=<S>/pt310` | **`5 failed, 3635 passed, 1 skipped in 689.28s`**. All 5 are `test_prepare.py` `test_real_*` cases: the installed Autopilot 0.10.0 cannot import a `datetime` name on 3.10 (`enter` traceback). SKILL.md asks for 3.11+, but neither `prepare.py` nor the tests check the version |
| drive-autopilot only | `UV pytest skills/drive-autopilot/tests -q -rs -p no:cacheprovider --basetemp=<S>/pt` | part of the full run, no skip here. It uses the installed Autopilot 0.10.0. In CI no runtime is installed, so the runtime cases skip there (seen in the `windows` job log) |
| Skill extras | `uv pip compile --directory <repo> --python-version 3.13 --quiet skills/build-mcp-server/pyproject.toml skills/publish-confluence-docs/pyproject.toml -o <S>/req.txt`, then `env UV_PROJECT_ENVIRONMENT=<S>/venv313 uv run --directory <repo> --frozen --python 3.13 --with-requirements <S>/req.txt pytest skills/build-mcp-server/tests skills/publish-confluence-docs/tests -q -rs -p no:cacheprovider --basetemp=<S>/pt313` | `31 passed, 7 subtests passed` |
| review-deps-prs | `bash <repo>/skills/review-deps-prs/scripts/test_list_dep_prs.sh` | 21 passed |
| use-codex / gemini / sonnet | `bash <repo>/skills/use-{codex,gemini,sonnet}/scripts/test_{codex,gemini,sonnet}_run.sh` | 44 / 18 / 40 passed |
| use-qwen shell | `bash <repo>/skills/use-qwen/scripts/test_qwen_run.sh`; `test_eval_automation.sh` | 116 / 31 passed |
| debrief SPA | `git -C <repo> archive HEAD skills/debrief-meeting \| tar -x -C <S>/app`, then in a scratch `.sh`: `cd <S>/app/skills/debrief-meeting/app && npm ci --cache <S>/npm-cache && npm test` | 62 pass, 0 fail, jsdom 31.1.0 |
| Lint | `UV ruff check --no-cache`; `UV ruff format --no-cache --check` | passed; 14 files formatted |
| Skill validator | `UV python3 skills/create-skill/scripts/validate_skill.py skills/<name>` | 65 of 65 pass |
| Changelog names | `python3 <repo>/scripts/check_changelog_skills.py` | exit 0 |

### CLI entry points (run today)

- `python3 -IB <repo>/skills/drive-autopilot/scripts/prepare.py {status|resume|<PRD>} [--blind | --check X]`:
  `--help` and `status` exit 0 (`"no state"`). In a scratch git repo with one backlog PRD and
  `env -u _AUTOPILOT_LOOP`, it returns the build JSON (exit 0). With the loop variable set it refuses
  (`active Autopilot loop`, exit 1), below the git root it refuses, `--blind` outside review refuses.
- `check_review.py --help` works. `run_eval_harness.py {vet,verify,render,run}`, `glean.py`
  (`scan`, `check-staged`, `--ledger`) and `cricut_projects.py` answer `--help`.
- `md_to_confluence.py --help` still gives a traceback here (parked, fixed on `master`).
- `candidate_refusal` accepts `uv run true`, and also `("uv run true", "python -m pytest")`: it needs one
  `uv run` segment, not a test run through it (function call today, no `vet` run).
- `check_links.py --root <repo>` (in `skills/review-prd-backlog/scripts/`): `550 dangling, 0 scan errors`
  (305 on 2026-12-23). Cause of the rise not checked.
- braid is external (buvis-gems 0.21.0). Safe shape, exit 0, scratch roots stayed empty:
  `braid --config <S>/braid/cfg/buvis-braid.yaml --dry-run --no-kiro --source <repo> --agents-root
  <S>/braid/agents --claude-root <S>/braid/claude` with the yaml holding `sources: []`; 21 ignored.
- Other CLIs (scout_gallery, design-cricut, purge-devtmp, brush, docket, survey, audit_qwen,
  claim_ladder_scan) unchanged **[2026-12-06]**.

### Server / browser / database / externals

- **Server:** none. debrief ships a static `debrief.html`.
- **Browser: works (new).** Earlier profiles said "no driver". The repo has no Playwright, but the user
  cache `~/Library/Caches/ms-playwright` holds Chromium, Firefox and WebKit builds, and
  `npm install --prefix <S>/pw --cache <S>/npm-cache playwright-core` works. The bundled revision
  (1260) is absent, so pass `executablePath` =
  `~/Library/Caches/ms-playwright/chromium_headless_shell-1234/<chrome-headless-shell-*>/chrome-headless-shell`
  (expand `~`). Headless Chromium 151 opened a built `debrief.html` over `file://`: title, tabs and
  glance tiles rendered, 0 console errors. Firefox and WebKit launches not tried.
- **Database:** none **[2026-10-25]**. File stores: glean ledgers, docket queue, memory store,
  `.trash/<date>/manifest.tsv`, use-qwen evidence (now with `server-samples.json`), herdr
  `gallery-ledger.jsonl`, Cricut backup folder, Autopilot `state.json` and PRD folders (read by
  `prepare.py`).
- **Externals:** `gh` reachable (default branch `master`); tags `v0.1.0`, `v0.2.0`. PyPI and npm
  reachable. **llama-server on 127.0.0.1:8080 does not answer.** `claude`, `codex`, `copilot`, `pi`,
  `gita`, `rg`, `node` on PATH; `gemini` and `mmdc` are not. herdr.dev, Confluence, Jira, SAP, Design
  Space: not contacted.

## Per-specialist strategy

| Specialist | Verdict | Tactics / reason |
|---|---|---|
| olivia (recon) | ran | This profile. |
| walter (journeys) | **armed** | Below. New skill `drive-autopilot`, new vet and report behaviour. |
| heidi (integration, file stores) | **armed** | Below. No DB; the contracts are file stores and CLI seams. |
| judy (UX through a browser) | **armed** (new) | Below. Headless Chromium opened the debrief page today. One page only. |
| wendy (release, changelog truth) | **armed** | Below. 29 `feat\|fix` commits, a merge, two new skills. |
| peggy (performance) | **armed**, observation-only | Below. Narrow: no stated budget. |
| trudy (runtime security) | **armed on surface** | Below. A helper that loads code from a registry path and emits shell commands; URL redaction; a path-containment fix; a command filter; model text in an HTML page. |

### walter

All `prepare.py` runs: `cd <S>/drv`, `env -u _AUTOPILOT_LOOP -u _AUTOPILOT_LOOPS_DIR HOME=<S>/home
_AUTOPILOT_SKILL_ROOT=<installed autopilot 0.10.0>/skills/run-autopilot python3 -IB
<repo>/skills/drive-autopilot/scripts/prepare.py ...`.

1. **drive-autopilot, first PRD**: `git init` a scratch project, one PRD in `prds/backlog/`, follow
   SKILL.md: `prepare.py 00001-demo.md`, run the printed `enter` in scratch, `prepare.py resume`,
   `status`, then `--check tasks_done` with unfinished tasks. Is each refusal enough to act on?
   Setup steps to copy: `start_build` in `skills/drive-autopilot/tests/test_prepare.py`.
2. **drive-autopilot, stops**: cap pause, stalled PRD in `hold/`, closed batch with `resume` and with a
   named PRD, a number instead of a basename (SKILL.md says "resolve a number only if unique": who does
   it?), an untested runtime version, no registry file.
3. **uv-project vet**: a task whose tree has `uv.lock`, by the runbook alone: no `candidate_cmd`,
   `uv run pytest`, `uv run --no-build pytest` (refused today: does the message say why?),
   `uv run true`. Command: `UV python3 skills/use-qwen/scripts/run_eval_harness.py vet <S>/ev`.
4. **Run and render with the mock server** (`mocked`): `python3
   <repo>/skills/use-qwen/scripts/mock-llama-server.py <port> <S>/mode <model id>`,
   `PI_CODING_AGENT_DIR=<S>/pi` with a `models.json`, the fake engine from
   `eval_harness_fixtures.py`; then `render` and read `Server continuity` for a verified run, a
   server stopped halfway, a changed model id, and an old schema 1 bundle.
5. **glean** with scratch `HOME`: `glean.py --ledger <S>/l.json scan` for a normal, `..`, symlinked and
   `~nouser` `git_dir`: message and exit code.

### heidi

1. **`prepare.py` against real state shapes**: truncated JSON, missing `rework_cap`, `tasks` without
   `status`, unknown `phase`, future `schema_version`; no traceback, no write to `state.json`.
   PRD in two folders; review file named `-review-1.md` and `-review-01.md` together.
2. **Two consumers of one contract**: `prepare.py` imports private runtime symbols (`cli.gate`,
   `review_stage`, `transitions`, `custody`). Compare with the installed 0.10.0. The tests use the
   installed runtime when one exists; CI has none and skips those cases, so CI never tests this seam.
   On Python 3.10 `prepare.py` prints an `enter` command that then crashes: does it warn?
3. **server-samples seam** (`mocked`): `/props` 200 with `/v1/models` 500, slow answers, a redirect,
   non-object JSON, `after` missing, an unwritable run dir. `verify` and `render` must agree.
4. **vet persistence**: old `vetting.json` without `setup`/`refusal`: `run` refuses with the remedy,
   `render` still works on an old bundle.
5. **Lists that must agree**: 65 `skills/*/SKILL.md`, the README tables, `.braidignore`, braid
   `21 ignored`; dependencies that `follow-up` and `drive-autopilot` name exist.

### judy

Build a page: write a VTT file, `python3 <repo>/skills/debrief-meeting/scripts/parse.py <S>/m.vtt --out
<S>/m-debrief`, write `<S>/m-debrief/extract.json` with every key of the SKILL.md schema, `python3
<repo>/skills/debrief-meeting/scripts/build.py <S>/m-debrief`. Open `file://<S>/m-debrief/debrief.html`
with the browser recipe above. `file://` only, no server.

1. **Golden path**: all seven tabs (Brief, Timeline, Actions, Decisions, People, Transcript, Insights),
   a timecode jump to the transcript, transcript search and the raw/clean toggle, copy buttons (grant
   clipboard permission in the context; never the real clipboard).
2. **Empty and thin**: no `extract.json`, one speaker, no timecodes: hidden sections, clear text.
3. **Load**: a two-hour meeting with 10 speakers, long names, long titles, 40 actions.
4. **Sizes and access**: 375, 768 and 1280 px; keyboard only through the tabs; visible focus; tab
   roles; text contrast (grey text on a blue-grey ground); the print style (`@media print` exists; there is no dark mode).
5. Label results `verified` for page behaviour (real Chromium), `mocked` for the meeting content.

### wendy

1. `git -C <repo> log a3d87d1..HEAD -E --grep='^(feat|fix)(\(|:|!)'` (29) against `[Unreleased]`. Known
   and not new: the duplicate bullet (finding 14). Look for other merge damage: entries under a wrong
   heading, `Fixed` entries for skills that were never released (`follow-up`, `drive-autopilot`), a
   `Security` entry that says no change was needed.
2. **drive-autopilot claims**: SKILL.md, `references/dispatch.md` and the README row against
   `prepare.py`: "0.10 release only", "Only status works without the runtime", `custody_pending`,
   "read-only", POSIX Python 3.11+ against the CI matrix (3.10, Windows).
3. **Runbook against code**: the bypass flag and variable lists, `schema_version` 2, "a schema 1 run is
   never verified", sample keys, "raw gates may still use isolated commands".
4. **follow-up prose**: does it contradict `handoff-session`, `sync-plan-issue` or itself? Do the
   `plan.mjs` verbs it names exist? Personal paths in a public cross-agent skill?
5. **Merge state**: preview the merge with `master` in a scratch clone
   (`git clone <repo> <S>/c`), never in the target.

### peggy

1. **`prepare.py` start cost**: `status` against `resume`, 10 runs each; a `state.json` with 10 against
   1,000 tasks.
2. **vet on a uv project**: how much `uv sync` adds per task and what share of one gate bound it takes.
   Use `UV_CACHE_DIR=<S>/uv` for the cold case.
3. **debrief page**: load time and scroll in Chromium for 100 against 5,000 turns.
4. **Suite time**: 633 s today against 501 s, but other suites ran at the same time, so the numbers do
   not compare. 510 tests more. PRD 00227 covers the slow marker; report only a new cause, from an
   unloaded run.

### trudy

Benign markers only; hand-written fixtures (`mocked`); no third-party host; all writes under `<S>`;
never the real clipboard, the real Autopilot state or real Design Space data.

1. **`prepare.py` trust chain**: the registry (`_AUTOPILOT_PLUGINS_JSON`) or `_AUTOPILOT_SKILL_ROOT`
   names a directory whose `cli` package is imported. With scratch copies: does a registry or `.claude`
   inside the target repo, a symlinked root, or a `cli.py` in the working directory get imported? Marker:
   `touch <S>/m`.
2. **`prepare.py` output as instructions**: a legal PRD file name or `repo_root` with spaces, quotes,
   newlines or `$(touch <S>/m)` in the printed `enter` command and JSON. Symlinked `prds/wip`, `reviews/`
   or PRD file that points outside the repo: is outside text printed by `--blind`?
3. **URL redaction**: `models.json` `baseUrl` with user info, `?key=MARKER`, `#MARKER`, a key in the
   path, `@` in the path, upper-case scheme, a server that redirects to `/x?key=MARKER`. Search every
   file in the run dir, `halted.txt`, logs and stderr for `MARKER`. Local mock server only.
4. **vet command filter**: ways past `candidate_refusal` that still hide writes: `uv run true` plus a
   second segment, `UV_*` variables not in the list, `uv run sh -c '...'`, a `uv.toml` in the tree.
   The spec is operator-written, so rate as a false "ready", not as an escape. Finding 21 covers writes
   outside the clone.
5. **glean containment**: `git_dir` as a symlink swapped after the check, a `.git` file with a `gitdir:`
   line that points outside home, a bare repo whose config sets `core.fsmonitor` to `touch <S>/m`
   (scratch `HOME` only).
6. **debrief page** (real browser): `<img onerror>`, `</script>`, `javascript:` and `U+2028` in speaker
   names, turns, `extract.json` links and the email field; watch for a marker in `window` and for any
   network request.

## Mocking strategy

| External | Reachable? | Mock | Label |
|---|---|---|---|
| Installed Autopilot runtime | yes, 0.10.0 | the real package read-only through `_AUTOPILOT_SKILL_ROOT`; scratch project, scratch `HOME`; never `<repo>` state | `verified` (scratch); a copied or altered runtime is `mocked` |
| Autopilot `state.json`, reviews | operator's | hand-written files under `<S>/drv` | `mocked` |
| llama-server | not answering | `mock-llama-server.py <port> <S>/mode <ids>`, `PI_CODING_AGENT_DIR=<S>/pi`, never port 8080 | `mocked` |
| `claude`, `codex`, `copilot`, `pi` (and absent `gemini`) | present/absent | PATH shims as the shipped `test_*_run.sh` lay them; the fake eval engine | `mocked` |
| Meeting transcripts and `extract.json` | none | hand-written VTT and JSON | `mocked` content, `verified` page behaviour |
| Browser | Chromium headless | none needed; `playwright-core` in `<S>/pw` | `verified` |
| GitHub (`gh`) | yes | read-only single calls on `buvis/*`; shim for `list-dep-prs.sh` | live `verified`, shim `mocked` |
| Design Space local data | operator's | fixtures under `<S>/src` with `--source` | `mocked` |
| macOS clipboard, `~/.claude/hooks/notify.py` | operator's | PATH shims `pbcopy`, `textutil`; hook shim under `<S>/home`; never send | `mocked` |
| herdr.dev, Confluence, Jira, SAP | not contacted | local `index.json`; local handler on 127.0.0.1; `JIRA_BASE_URL=https://jira.example.invalid` | `mocked` |
| External braid | present | scratch `--config` and roots, `--no-kiro`, `--dry-run` | `verified` (scratch) |
| Windows | absent | CI logs through `gh run view --log-failed` are evidence; nothing runs here | `unverified` locally |
| `mmdc`, Pillow, tree-sitter | absent | none | `unverified` |

Anything probed through a shim, mock server or hand-written fixture reports `mocked`, never `verified`.

## Authoring assignments

No specialist authors; a lane puts a proposed test in its finding's `fix` field. The master authors
on a branch after the lanes report:

1. drive-autopilot -> `skills/drive-autopilot/tests/test_prepare.py`;
   `UV pytest skills/drive-autopilot/tests -q`.
2. use-qwen vet and samples -> `skills/use-qwen/scripts/test_run_eval_vet_side_effects_project.py`,
   `test_eval_engine_probes.py`; `UV pytest skills/use-qwen/scripts -q`. A case for a Windows `uv` path
   can run on every OS through `candidate_refusal`.
3. glean -> `skills/glean/scripts/test_glean_ledger.py`; `UV pytest skills/glean/scripts -q`.
4. debrief page -> `skills/debrief-meeting/app/smoke.test.js` (jsdom, `npm test`). Do not add Playwright
   to the repo for this.
5. Other script skills -> the test beside the script. Repo contracts -> `tests/`; `UV pytest tests -q`.
6. Gate before commit: `UV python scripts/gate.py`, `UV ruff check`, `UV ruff format --check`, the skill
   validator on touched skills, `python3 <repo>/scripts/check_changelog_skills.py`.

## Pins and vetoes

Authorization: not asserted

## Freshness stamp

- Recon date: 2026-12-26
- Target HEAD: 3fb44968136a3707a31dd2c0749477ea2196ecfe
