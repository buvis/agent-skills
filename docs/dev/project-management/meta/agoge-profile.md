# agoge strategy profile: agent-skills (feature/backlog-small)

Target `<repo>` = the git worktree on branch `feature/backlog-small`, HEAD
`a3d87d10058d144785b6e1e370e0a0dc97ea6868`. Recon 2026-12-23. Shorthand: `UV` =
`uv run --directory <repo>`; `<S>` = a lane scratch dir made with
`mktemp -d "${TMPDIR:-/tmp}/agoge-<lane>.XXXXXX"`. Facts marked **[2026-12-06]**, **[2026-10-25]** or
**[2026-10-18]** come from earlier profiles and were not re-run today.

Previous agoge run: `docs/dev/project-management/audit-results/agoge-2026-12-06.md` (34 findings).
**Lanes do not re-report it.**

- Fixed since `122bcf4`, with tests: findings 3 (`3ec3d55`), 8 (PRD 00210), 12 (00214), 16 (00216),
  21 (00211), 23 (00212), 24 (00213), 32 and 33 (00215).
- Still open, parked as PRDs in `docs/dev/project-management/prds/hold/` (00201-00209, 00217-00228):
  brush and purge path handling, glean `git_dir`, debrief parse/build, use-qwen template symlinks,
  Confluence attach/embed/mermaid/converters, braid migration note, changelog backfill, release,
  slow tests. No code change to brush, glean, debrief scripts, `trees.py` or publish-confluence-docs
  scripts since `122bcf4`. 00217 was run by the loop but sits in `hold/`; glean is unchanged.
- `check_review.py --help` still prints `not a directory: --help` (today); PRD 00229 is on `master`.
- Rejected at the walk, do not raise again: findings 25-28.

Changed since `122bcf4` (25 `feat|fix` commits; 53 files outside project-management, +3672/-355):

- **New skill `backup-cricut-projects`** (`scripts/cricut_projects.py`, never probed by agoge).
- **use-qwen `vet`**: new `side_effects` and `coverage` checks, `candidate_cmd` and `behaviors` in
  `spec.json`, `run` refuses older `vetting.json` (PRD 00182, never probed by agoge).
- copy-rich-text escaping and image containment; sweep `--out` exclusion; funnel `triage_error`;
  list-dep-prs stderr and line reading; ABAP `--help` and empty directory; purge-devtmp PRD-number
  boundary; `ground_prd` bold `New symbols` and hidden dirs; watch-ci `notify.py`; debrief app deps
  and rebuilt `template.html`.

## Surfaces

### Alarm: local `master` tip drops merged work (measured 2026-12-23, outside this branch)

`master` = `1e4fa1f`, a merge of `31563d9` and `5c19a0f` (`bugfix/qwen-eval-evidence`, PRD 00230)
titled `feat(design-cricut): ...`. `git diff --shortstat master^2 master` = 40 files, +498/-4140;
against `master^1` = 3 files, +14/-1. So the tree holds almost nothing of the second parent:
`test_run_eval_vet_side_effects_project.py` and the eval hardening of `eb6a321` are absent from
`master` although their commits are ancestors. `origin/master` is `3dfa290`. The work still exists on
`bugfix/qwen-eval-evidence`. Cause not established. **The operator should check this before
`master` is pushed.** Lanes probe HEAD of this branch, not `master`.

### Working tree and fences

- `git status --short` at recon start and before this write: two modified `loop-metrics.jsonl` files
  and two untracked `autopilot/reports/202612131945-*` files (the operator's). Do not stash or clean.
- `<repo>/.venv` exists (created before this recon). `skills/debrief-meeting/app/node_modules` does
  **not** exist in this worktree.
- Branch and `master` diverge (`rev-list --left-right --count HEAD...master` = 67 / 65).
- Today: a Bash redirect that writes a source-like file was blocked by the Echo hook (use `Write`
  for scratch scripts); aegis blocked `tail`. `CLAUDE_UNATTENDED=1`. warden refusing `for`
  variables **[2026-12-06]**: put loops in a scratch `.sh` and run `bash <S>/x.sh`.
- **Public-repo rule**: `scripts/test_public_doc_paths.py` scans tracked project-management docs.
  Keep personal home paths and usernames out of finding text.
- Set `PYTHONDONTWRITEBYTECODE=1`, pass `-p no:cacheprovider` and `--basetemp=<S>/pt` to pytest.
- **DANGER:** `copy_rich.py` writes the operator's clipboard for any content argument (only `-h` and
  `--help` are safe). `braid` without scratch `--config` and roots writes real links.
  `cricut_projects.py backup` without `--source` reads the operator's real Design Space data (the
  directory exists on this machine).

### Test suites (run today at HEAD)

| Suite | Exact command | Observed |
|---|---|---|
| Whole Python suite | `UV pytest -q -rs -p no:cacheprovider --durations=8 --basetemp=<S>/pt` | `5438 passed, 13 skipped, 47 subtests passed in 501.01s`. Skips: 8 survey (tree-sitter), 3 need skill extras, 1 Win32, 1 `os.waitid unavailable` (`test_sweep_scan_kill_tree.py:83`) |
| Skill extras | `uv pip compile --directory <repo> --python-version 3.13 --quiet skills/build-mcp-server/pyproject.toml skills/publish-confluence-docs/pyproject.toml -o <S>/req.txt`, then `UV_PROJECT_ENVIRONMENT=<S>/venv313 uv run --directory <repo> --frozen --python 3.13 --with-requirements <S>/req.txt pytest skills/build-mcp-server/tests skills/publish-confluence-docs/tests -q -rs -p no:cacheprovider` | `31 passed, 6 warnings, 7 subtests passed` |
| review-deps-prs | `bash <repo>/skills/review-deps-prs/scripts/test_list_dep_prs.sh` | 21 passed |
| use-codex / gemini / sonnet | `bash <repo>/skills/use-{codex,gemini,sonnet}/scripts/test_{codex,gemini,sonnet}_run.sh` | 44 / 18 / 40 passed |
| use-qwen | `bash .../use-qwen/scripts/test_qwen_run.sh`; `test_eval_automation.sh` | 116 / 31 passed |
| debrief SPA | scratch copy: `git -C <repo> archive HEAD skills/debrief-meeting \| tar -x -C <S>/app`, then from a scratch `.sh`: `cd <S>/app/skills/debrief-meeting/app && npm ci --cache <S>/npm-cache && npm test` | 62 pass, 0 fail. `npm --prefix ... ci` fails (`Missing: app@ from lock file`): `cd` in the script instead |
| Lint | `UV ruff check --no-cache`; `UV ruff format --no-cache --check` | passed; 14 files formatted |
| Skill validator | `UV python3 skills/create-skill/scripts/validate_skill.py skills/<name>` | loop over 63 skills: 63 pass |
| Changelog names | `python3 <repo>/scripts/check_changelog_skills.py` | exit 0 |

CI (`.github/workflows/ci.yml`) is unchanged since `122bcf4`; its Windows jobs cannot run here.

### CLI entry points

- `--help` works today: `cricut_projects.py` (`backup DEST [--source]`, `report FOLDER`,
  `compare FOLDER PROJECT SVG`), ABAP `check_run.py` and `check_trust.py`, `funnel.py`,
  `sweep.py`, `ground_prd.py`.
- Broken today, already recorded: `check_review.py --help`; `md_to_confluence.py --help` traceback.
- Other script CLIs (scout_gallery, design-cricut, glean, purge-devtmp, brush, docket, debrief
  `parse.py`/`build.py`, check_links, survey, run_eval_harness `{vet,verify,render,run}`, audit_qwen,
  claim_ladder_scan) unchanged in shape **[2026-12-06]**.
- `cricut_projects.py backup <S>/dest --source <S>/src` on a one-project fixture
  (`src/123/Canvas/p1/{Details,JSON}`) ran today: `BACKUP: 1 projects ... 1 public-eligible`,
  `report` listed it at 25.40 x 25.40.
- braid is external (buvis-gems 0.21.0). Safe shape, ran today with exit 0 and empty scratch roots:
  `braid --config <S>/braid/cfg/buvis-braid.yaml --dry-run --no-kiro --source <repo> --agents-root
  <S>/braid/agents --claude-root <S>/braid/claude` with the yaml holding `sources: []`.
- `check_links.py --root <repo>`: exit 1, `305 dangling, 0 scan errors` (was 442).

### Server / browser / database / externals

- **Server:** none; debrief ships a static `debrief.html`.
- **Browser:** no driver. A scratch `npm ci` yields `jsdom` only, no playwright or puppeteer;
  `mise which playwright` fails. jsdom is the only DOM path.
- **Database:** none **[2026-10-25]**. File stores: glean ledgers, docket queue, memory store,
  `.trash/<date>/manifest.tsv`, use-qwen evidence, herdr `gallery-ledger.jsonl`, and the new Cricut
  backup folder (`design-space/`, `PROJECTS.md`).
- **Externals:** `gh` reachable (default branch `master`); origin tags `v0.1.0`, `v0.2.0`. PyPI and
  the npm registry reachable. **llama-server on 127.0.0.1:8080 did not answer today.** `claude`,
  `codex`, `copilot`, `pi`, `gita`, `rg` on PATH; `gemini` and `mmdc` are not. herdr.dev,
  Confluence, Jira, SAP, Design Space: not contacted.

## Per-specialist strategy

| Specialist | Verdict | Tactics / reason |
|---|---|---|
| olivia (recon) | ran | This profile. |
| walter (journeys) | **armed** | Below. |
| heidi (integration, file stores) | **armed** | Below. No DB; the contracts are file stores and CLI seams. |
| judy (UX through a browser) | **unarmed** | No browser driver: the debrief app's dependencies give jsdom only (scratch `npm ci` today), `mise which playwright` fails, no serve script. |
| wendy (release, changelog truth) | **armed** | Below. |
| peggy (performance) | **armed**, observation-only | Below. No stated budget on the new code. |
| trudy (runtime security) | **armed on surface** | New untrusted-input surfaces: Design Space project files and SVG into `cricut_projects.py`, a rewritten Markdown escaper in `copy_rich.py`, eval `spec.json` commands and mutant patches in `vet`, a branch name in the watch-ci command. Decided on surface alone. |

### walter

1. **Cricut backup round trip** (`mocked` data). Build `<S>/src/123/Canvas/<id>/{Details,JSON}`
   from `references/project-format.md` and `test_cricut_projects.py`. Follow SKILL.md: `backup`,
   read `PROJECTS.md`, `compare` with a matching SVG (PASS, exit 0), a moved layer (FAIL, 1), an SVG
   with a transform (`cannot read`, 2). Then change the project and back up again; then **delete a
   project at the source** and back up again (the copy "never deletes": does the list still present
   it as current?). Two account folders without `--source` selecting one.
2. **Vet with the new checks**, as a user following `references/eval-runbook.md`: write a task with
   `behaviors` and `mutants/*.patch` by the runbook alone, `run_eval_harness.py vet` in `<S>`; read
   what a not-ready task reports for a surviving mutant, a non-applying mutant and a stray write.
   Fixtures: `eval_harness_run_helpers.py` / `eval_harness_fixtures.py`. Then `run` against a
   `vetting.json` without the two keys: refusal names the fix.
3. **funnel failed triage** with a `claude` PATH shim that exits 1: the saved report and stdout agree.
4. **sweep rerun**: the documented fix, rerun, `--out` outside `audit-results/`, twice.
5. **copy-rich-text through shims only**: `<S>/bin/pbcopy` writes stdin to `<S>/clip.rtf`,
   `<S>/bin/textutil` copies its input file to stdout, `PATH=<S>/bin:$PATH`, run under `UV` only.
   `-f <repo>/skills/copy-rich-text/assets/test_payload.md` and ordinary Markdown (underscores and
   `&` in URLs, emphasis around links, images beside the input file, tables): did escaping break
   normal output? If `<S>/clip.rtf` is absent, stop: the real clipboard was written.

### heidi

1. **cricut_projects error paths**: `Details` as a list, `JSON` without `canvasRootGroup`,
   truncated JSON, non-numeric `groupTransform`, very deep `groupGroups` (the handler at
   `cricut_projects.py:151` does not list `RecursionError`), unreadable `Images`, `dest` inside
   `source`, a foreign `PROJECTS.md`, one bad project among good ones (the copy happens before the
   list fails: state left behind).
2. **vet persistence**: re-vet after a failed `coverage`: is a stale `ready` marker or old
   `vetting.json` left that lets `run` proceed? `render` on records from before the new keys.
3. **watch-ci notify seam** (`mocked`): run the two SKILL.md commands against a scratch
   `HOME=<S>/home` `notify.py` shim; exit code propagation, and the real `--send` argument shape if
   readable.
4. **Two consumers of one source**: README skill and plugin tables vs `skills/*/SKILL.md` (63) vs
   `.braidignore` vs braid dry-run count (20 ignored); `cricut_projects.py` path contract vs
   `design-cricut` SVG export (run `check_design.py` and `compare` on one file).

### wendy

1. `git -C <repo> log 122bcf4..HEAD -E --grep='^(feat|fix)(\(|:|!)'` (25) against `[Unreleased]`.
   Only gaps newer than PRD 00202's list count. Check the 00182 `use-qwen` bullets against the code.
2. **backup-cricut-projects SKILL.md claims** vs code: "never copies the login files", "`Public:
   yes` means every layer comes from a vector upload", exit codes 0/1/2, "a restore is not
   verified", the reference's field list.
3. **Changed SKILL.md text** as written: sweep `--out` rules, copy-rich-text image and link rules,
   distil-memory `triage_error`, purge-devtmp number boundary, watch-ci notify order (a personal hook
   path in a public cross-agent skill), ABAP checker usage.
4. **Branch vs master release truth**: `CHANGELOG.md` will conflict or drift at step 11 of
   `plans/next-feature-backlog-small.md`; see the alarm above (report its state, do not touch it).

### peggy

1. **copy_rich inline restore**: one line holding 100 vs 5,000 links or code spans
   (`markdown_to_html` imported under `UV`, no clipboard). `_attribute_source` and the final restore
   loop over every placeholder, so expect superlinear cost; count and time it.
2. **vet cost**: `coverage` clones and runs the tests once per behavior; 1 vs 20 behaviors, and
   `side_effects` snapshot on a repo of 100 vs 10,000 files.
3. **cricut_projects** `report`/`backup`: 10 vs 1,000 projects; second backup with large `Images`.
4. Suite time: 501 s today (457 s on 2026-12-06). Slowest are still use-qwen eval harness cases;
   PRD 00227 covers the slow marker, so report only new causes.

### trudy

Benign markers only; hand-written fixtures (`mocked`); no third-party host; all writes under `<S>`;
never the real clipboard or real Design Space data.

1. **cricut_projects**: symlinks inside `Canvas`/`Images` or `metadata.db` pointing outside the
   account folder (`copytree` follows them by default: does foreign content, or a login file, land in
   the backup repo?). Project, image and font names with newlines, `|`, Markdown links, HTML: can a
   row forge `Public: yes` in `PROJECTS.md`? Fail-open search: content the classifier does not look
   at (pattern fills, images on non-`LAYER` records, non-int or string image IDs, `USER_VECTOR` on a
   library image) yields `yes`. SVG entity expansion in `compare`.
2. **copy_rich** (shims or import only): literal `\x00INLINE0\x00` in input; link URL or alt
   holding code spans, links, Jira keys; image symlink inside the input directory pointing outside;
   `data:text/html` image; `JIRA_BASE_URL` with quotes; HTML input passthrough (document what
   reaches the clipboard).
3. **vet side_effects**: a candidate command that writes outside the clone, into `.git/`, or to a
   gitignored path: is `stray` empty? A `mutants/x.patch` that is a symlink out of the task dir, or
   that edits the oracle. Do `behaviors` ids or paths reach a shell?
4. **funnel triage_error**: `claude` shim printing `MARKER` secrets and another user's path to
   stderr: what lands in the report under `audit-results/` of a public repo (only `~` is redacted)?
5. **watch-ci**: a legal branch name holding `$(touch <S>/m)` placed into the documented
   `"{repo} {branch}"` command in scratch. This is an instruction to a model: report `mocked`.

## Mocking strategy

| External | Reachable? | Mock | Label |
|---|---|---|---|
| Design Space local data | present, operator's | never used; fixtures under `<S>/src` with `--source` | `mocked` |
| GitHub (`gh`) | yes | read-only single calls on `buvis/*`; `list-dep-prs.sh`, catchup, `collect_facts.py` without `--fast` only with a `<S>/bin/gh` shim | live `verified`, shim `mocked` |
| `claude`, `codex`, `copilot`, `pi` (and absent `gemini`) | present/absent | PATH shims as the shipped `test_*_run.sh` lay them | `mocked` |
| Model output (`extract.json`, verdicts, eval engine) | not run | hand-written fixtures; the fake eval engine | `mocked` |
| macOS clipboard | live, operator's | PATH shims `pbcopy`, `textutil`; `uv run` only (system `python3` has AppKit and skips the shims) | `mocked` |
| `~/.claude/hooks/notify.py` | operator's | shim under `<S>/home`; never send | `mocked` |
| llama-server | not answering today | `use-qwen/scripts/mock-llama-server.py <port> <S>/mode <ids>`, provider pinned with `-P`, never 8080 | `mocked` |
| herdr.dev index | not contacted | local `<S>/index.json`, `HERDR_APP_HOME=<S>/herdr` | `mocked` |
| Confluence, Jira, SAP | no instance | local handler on 127.0.0.1; `JIRA_BASE_URL=https://jira.example.invalid`; hand-written doc trees | `mocked` |
| External braid | present | scratch `--config`, scratch roots, `--no-kiro`, `--dry-run` | `verified` (scratch) |
| `mmdc`, Pillow, tree-sitter, Windows | absent | none | `unverified` |
| Browser | no driver | DOM facts are `verified (jsdom)`, never "browser" | n/a |

Anything probed through a shim, mock server or hand-written fixture reports `mocked`, never `verified`.

## Authoring assignments

No specialist authors; a lane puts a proposed test in its finding's `fix` field. The master authors
on a branch after the lanes report:

1. backup-cricut-projects -> `skills/backup-cricut-projects/scripts/test_cricut_projects.py`;
   `UV pytest skills/backup-cricut-projects/scripts -q`.
2. copy-rich-text -> `skills/copy-rich-text/scripts/test_copy_rich.py` (shim `pbcopy`/`textutil`
   with the root `write_executable_stub` fixture); `UV pytest skills/copy-rich-text/scripts -q`.
3. use-qwen vet -> `skills/use-qwen/scripts/test_run_eval_vet_{side_effects,coverage}.py`;
   `UV pytest skills/use-qwen/scripts -q`. Settle the `master` alarm before editing this area.
4. Other script skills -> the `test_*.py`/`test_*.sh` beside the script; `UV pytest
   skills/<skill>/scripts -q` or `bash <file>`. Repo contracts -> `tests/`; `UV pytest tests -q`.
5. Gate before commit: `UV python scripts/gate.py`, `UV ruff check`, `UV ruff format --check`, the
   skill validator on touched skills, `python3 <repo>/scripts/check_changelog_skills.py`.

## Pins and vetoes

Authorization: not asserted

## Freshness stamp

- Recon date: 2026-12-23
- Target HEAD: a3d87d10058d144785b6e1e370e0a0dc97ea6868
