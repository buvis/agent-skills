# agoge strategy profile: agent-skills (bugfix/debrief-backlog)

Target `<repo>` = the git worktree on branch `bugfix/debrief-backlog`, HEAD
`8da27c60ff06551d9732746233de58246da6573e`. Recon 2026-12-27. Shorthand: `UV` =
`uv run --directory <repo>`; `<S>` = a lane scratch dir made with
`mktemp -d "${TMPDIR:-/tmp}/agoge-<lane>.XXXXXX"`; `<C>` = a clone, `git clone <repo> <S>/c`; `<D>` =
`<repo>/skills/debrief-meeting`. Facts marked **[2026-12-26]**, **[2026-12-06]** or **[2026-10-25]** come
from earlier profiles and were not re-run today.

**Scope of this run:** first the `debrief-meeting` batch (PRDs 00218, 00219, 00220), then what changed
since `3fb44968` and no lane has probed: brush, purge-devtmp, the Confluence scripts, `lazy`, `follow-up`,
`sonnet-run.sh`, the CI `mermaid` job. 74 product files, +6020/-1876.

**Already decided, do not report again:**

- Every item in `docs/dev/project-management/reviews/agoge-2026-12-23-and-26-triage.md` and
  `docs/dev/project-management/audit-results/agoge-2026-12-06.md`.
- Known and deferred from this batch. A lane may show the user-visible effect, but must name the item:
  **00218** bzip2/LZMA members that understate their size, on a Python whose zipfile does not bound them;
  **00219-c1-1** crossed initials (`J. Smith`, `S. Jones`) merge into one speaker;
  **00220-c1-1** `parse.py` writes `transcript.json` without an explicit UTF-8 encoding.
- Parked in `prds/hold/`: **00233** (Confluence attach/embed: timeouts, bad tokens, bad base URL, odd
  answers), **00234** (importer tracebacks on unreadable input or a missing output folder), **00227**
  (use-qwen suite time), 00201, 00203, 00221, 00222, 00232. **00202** (missing changelog lines) is
  filled in on `master`, not on this branch.

**Leads** below are marked `seen today`: recon ran them once. They are not findings yet. A lane must
reproduce each one, judge who can reach it, and rate it.

## Surfaces

### Branch, master and CI (measured 2026-12-27 13:12 CET)

- `rev-list --left-right --count HEAD...master` = 35 / 21. This branch has no remote branch and no CI run.
- CI on `master` is **green** (run 52096135488): shell, windows, skill-integrations (2), mermaid, lint,
  test 3.10 and 3.13, node. The red state of the last profile is gone.
- The merge with `master` **conflicts** (previewed in a clone): `CHANGELOG.md`, `project-capsule.md`, three
  Autopilot ledger files, and the PRD files 00183 and 00201 (`hold/` here, `done/` on `master`).
- `git status --short` before this write: two modified `loop-metrics.jsonl` and two untracked
  `autopilot/reports/202612271040-*` files (the operator's). Do not stash or clean.

### Fences and dangers

- Hooks refuse `cat`, `head`, `tail`, `find`, `grep` on files (`sed -n` and `rg` work), `env` as a
  command that lists variables, a direct `gitleaks`, and shell redirects into source-like files. Write
  scripts with `Write`, then `bash <S>/x.sh`.
- Set `PYTHONDONTWRITEBYTECODE=1`; pass `-p no:cacheprovider --basetemp=<S>/pt` to pytest; run product
  scripts with `python3 -IB`.
- **Public-repo rule**: no personal home paths, usernames or hostnames in finding text.
- **DANGER:** `purge_devtmp.py --all` walks the real home: always `env HOME=<S>/home`. `--apply` of either
  trash script only on a scratch repo. `collect_facts.py` writes a dangling commit into the repo it reads
  and calls `git ls-remote` and `gh`: run it on `<C>`, never on `<repo>`. `git merge-tree --write-tree`
  also writes objects: `<C>` only. `copy_rich.py` writes the real clipboard. `braid` needs scratch
  `--config` and roots. Autopilot commands change live state: do not run them.

### Test suites (run today at HEAD)

| Suite | Exact command | Observed |
|---|---|---|
| Whole Python suite (repo venv, Python 3.15.2) | `UV pytest -q -rs -p no:cacheprovider --durations=12 --basetemp=<S>/pt` | `6304 passed, 19 skipped, 128 subtests passed in 652.64s`, other work running beside it. Skips: 9 Confluence and 1 mcp (extras), 8 survey (tree-sitter), 1 Win32 |
| Skill extras | `uv pip compile --directory <C> --python-version 3.13 --quiet skills/build-mcp-server/pyproject.toml skills/publish-confluence-docs/pyproject.toml -o <S>/req.txt`, then `env UV_PROJECT_ENVIRONMENT=<S>/venv313 uv run --directory <C> --frozen --python 3.13 --with-requirements <S>/req.txt pytest skills/build-mcp-server/tests skills/publish-confluence-docs/tests -q -rs -p no:cacheprovider --basetemp=<S>/pt313` | `66 passed, 99 subtests passed`: covers the 10 extras skips |
| Python 3.10, changed areas | `env UV_PROJECT_ENVIRONMENT=<S>/venv310 uv run --directory <C> --frozen --python 3.10 pytest skills/debrief-meeting/scripts skills/brush/scripts skills/purge-devtmp/scripts skills/publish-confluence-docs/tests -q -rs -p no:cacheprovider --basetemp=<S>/pt310` | `602 passed, 9 skipped` (extras) in 49 s |
| debrief page | `cd <C>/skills/debrief-meeting/app && npm ci --cache <S>/npm-cache && npm test`; `npm run build`, `cmp dist/index.html ../assets/template.html` | 62 pass, 0 fail; template equals a fresh build |
| Engine wrappers | `bash <C>/skills/use-{sonnet,codex,gemini}/scripts/test_{sonnet,codex,gemini}_run.sh` | 42 / 44 / 18 passed |
| use-qwen shell, review-deps-prs | `test_qwen_run.sh`, `test_eval_automation.sh`, `test_list_dep_prs.sh` | 116 / 31 / 21 passed **[2026-12-26]** |
| Lint, validator, changelog names | `UV ruff check --no-cache`; `UV ruff format --no-cache --check`; `UV python skills/create-skill/scripts/validate_skill.py skills/<name>`; `python3 <repo>/scripts/check_changelog_skills.py` | clean; 66 of 66 skills; exit 0 |

### CLI entry points (run today)

- debrief: `python3 -IB <D>/scripts/parse.py <file> --out <S>/d`, then `build.py <S>/d [--out F]`.
- brush: `python3 -IB <C>/skills/brush/scripts/collect_facts.py --repo <C> [--fast]` (JSON, 1.9 s on the
  clone); `trash_untracked.py --repo <R> [--min-age-days N] [--rule X] [--apply] <paths>` (dry run by default).
- purge-devtmp: `env HOME=<S>/home python3 -IB <C>/skills/purge-devtmp/scripts/purge_devtmp.py
  {--repo <R> | --all} [-v] [--apply] [--empty-trash-days N]`.
- Confluence, stdlib only: `confluence_attach.py`, `confluence_embed_images.py`, `confluence_to_md.py`,
  `mermaid_to_png.py`. Need the extras venv: `md_to_confluence.py`, `md_to_docx.py`, `docx_to_md.py`, `pdf_to_md.py`.
- `sonnet-run.sh -d DIR "prompt"` with a `claude` shim on PATH that prints its arguments: `--add-dir DIR`
  comes before `--effort`, the prompt is last, exit 0.
- `node ~/.config/herdr-app/bin/plan.mjs --help`: has `wait N --check`, `wait N --end`, `waits`, `fix`, `point`,
  `add --before`, as `follow-up` says.
- braid (external), exit 0, 21 ignored, scratch roots stayed empty: `braid --config
  <S>/braid/cfg/buvis-braid.yaml --dry-run --no-kiro --source <C> --agents-root <S>/braid/agents
  --claude-root <S>/braid/claude`, the yaml holding `sources: []`. `lazy` and `follow-up` link in both roots.
- The README does not list all skills (60 of 66 are absent, on purpose). That is not a gap.

### Server / browser / database / externals

- **Server:** none. debrief ships a static `debrief.html`.
- **Browser: works.** Recipe under judy. Headless Chromium 160 (cached build 1259) opened a built page over
  `file://` at 1280 and 375 px, all seven tabs, 0 console errors, 0 network requests, no sideways overflow.
- **Mermaid CLI: works** with a wrapper. `npm install --prefix <C>/skills/publish-confluence-docs --cache
  <S>/npm-cache` with `PUPPETEER_SKIP_DOWNLOAD=1`; `PUPPETEER_EXECUTABLE_PATH` = a scratch script that runs
  the headless shell of the judy recipe with `--no-sandbox "$@"` (without that flag: 30 s timeout, exit 1). The
  CI fixture gave PNGs of 300 and 600 px.
- **Database:** none **[2026-10-25]**. File stores: `.trash/manifest.tsv` (shared by brush and purge-devtmp),
  `transcript.json` and `extract.json`, glean ledgers, docket queue, use-qwen evidence, Autopilot state.
- **Externals:** `gh` works for reads. npm and PyPI reachable. `curl`, `pdftotext`, `claude`, `codex`,
  `copilot`, `pi`, `rg`, `node` present; `gemini`, `mmdc` absent from PATH. **gitleaks:** only a shim with no version
  set, so `history_secrets` is a warning, never a result. **llama-server on 127.0.0.1:8080 does not answer.**
  Confluence, Jira, SAP, herdr.dev, Design Space: not contacted.

## Per-specialist strategy

| Specialist | Verdict | Tactics / reason |
|---|---|---|
| olivia (recon) | ran | This profile. |
| walter (journeys) | **armed** | Below. debrief end to end, Confluence round trip, brush to restore, sonnet runner. |
| heidi (integration, file stores) | **armed** | Below. No DB; the contracts are JSON files, one shared manifest, git facts, a local HTTP stub. |
| judy (UX through a browser) | **armed** | Below. Chromium opened the page today; the script is ready to copy. One page only. |
| wendy (release, changelog truth) | **armed** | Below. 35 `feat`/`fix`/`perf` commits, a new skill, a conflicting merge. |
| peggy (performance) | **armed**, observation-only | Below. No stated budget except the 200 MB DOCX cap. |
| trudy (runtime security) | **armed on surface** | Below. Untrusted transcripts in a parser and an HTML page, trash moves in cloned repos, a bearer token. |

### walter

1. **debrief from DOCX and VTT.** Write a DOCX (`zipfile`, one `word/document.xml`) and a VTT with `R&amp;D`,
   `5 &lt; 6`, `<w:br/>` inside a paragraph, and the Teams "Name, two spaces, time" header. `seen today`: the
   page shows `R&amp;D` literally, from both formats. Does a correction or a search for `R&D` then fail?
2. **Speaker names (00219)** in the page: Transcript, People, Insights "Cleanup applied". `seen today`:
   `A. Rivera (Guest)` + `Alex Rivera`, once each, shows **A. Rivera** (the role counts as words), against the
   changelog line "by the fullest form"; `A. Rivera` + `Rivera, Alex` records `Rivera, Alex into Alex
   Rivera`, so the replaced `A. Rivera` is named nowhere. Try three spellings and unequal counts.
3. **Refusals a user meets (00218, 00220).** Over-cap DOCX, damaged DOCX, UTF-16 VTT, empty file, folder as
   input. `seen today`: damaged compressed data gives a `zlib.error` traceback; a UTF-16 VTT gives "no speech
   found", which does not name the encoding. Is an output folder left behind?
4. **Confluence round trip:** `md_to_confluence.py` on a file with code, table, note, nested list, then
   `confluence_to_md.py`. `seen today`: a code macro body in `<![CDATA[...]]>`, the form that
   `md_to_confluence.py` itself writes, comes back as an **empty code block, exit 0**; a `warning` macro vanishes.
5. **brush by its SKILL.md** on a scratch repo: facts, dry run, `--apply`, restore with the documented `mv`,
   also with a pruned parent, a space in the name, and the same path trashed twice in one day.
6. **sonnet-run.sh** with the shim: `-d A -d B`, `-S`, a prompt that starts with `-`, resume mode.

### heidi

1. **`extract.json` and `transcript.json` into `build.py`.** `seen today`: `NaN` in `extract.json` builds with exit 0
   and the page has no tabs ("unreadable"); a lone `\ud83d` gives a `UnicodeEncodeError` traceback; `warnings`
   as a string and `corrections` as an object in `transcript.json` give tracebacks; two turns with the same
   `i` build. A model writes `extract.json`, so rate those cases higher than hand-edited `transcript.json`.
2. **brush integrity fact.** `seen today`: `integrity.ok` is false on a clone of this repo only because of a
   stale commit-graph; without `objects/info/commit-graphs` the same clone passes `git fsck`. `hygiene-rules.md`
   then blocks every branch and worktree deletion. Build a small repro: `commit-graph write`, drop a
   branch, `prune --expire=now`, run the facts.
3. **One manifest, two writers.** brush `--apply`, then purge-devtmp `--apply --empty-trash-days 0` on a batch with
   an old date: rows, `.dup` and `-2` names, a legacy row, a non-UTF-8 name, an interrupted `manifest.tsv.tmp`.
4. **`collect_facts.py` on odd repos:** no commits (`seen today`: traceback, no JSON), detached HEAD, no `origin`,
   default branch neither `master` nor `main`, a tag with a branch's name, a linked worktree.
5. **Attach and embed against a local server** (`mocked`): copy `recording_server` from
   `skills/publish-confluence-docs/tests/test_confluence_exit_codes.py`. Three listing pages, 409 on PUT, and an
   image given as a path (`out/Wide.png`): attach uploads the basename, embed writes the path as the file name.
   Skip what 00233 lists.

### judy

Setup, run today as written. `<S>/r` holds the page, `<S>/pw` the driver:

```bash
npm install --prefix <S>/pw --cache <S>/npm-cache --no-audit --no-fund playwright-core
mkdir -p <S>/r/shots && cd <S>/r
printf 'WEBVTT\n\n00:00:02.000 --> 00:00:11.000\n<v Sam Okafor>Agenda is the store migration.</v>\n\n00:00:12.000 --> 00:00:32.000\n<v A. Rivera>Works for me.</v>\n\n00:00:52.500 --> 00:02:00.000\n<v Sam Okafor>Then we go with Postgres.</v>\n\n00:02:01.000 --> 00:02:15.000\n<v Rivera, Alex>I talk to reporting.</v>\n' > m.vtt
python3 -IB <D>/scripts/parse.py m.vtt --out m-debrief
node -e 'const f=require("fs"),s=f.readFileSync(process.argv[1],"utf8");f.writeFileSync(process.argv[2],JSON.stringify(eval("("+s.match(/const PAYLOAD = (\{[\s\S]*?\n\})/)[1]+")").extract))' <D>/app/smoke.test.js m-debrief/extract.json
python3 -IB <D>/scripts/build.py m-debrief
node <S>/pw/open.mjs m-debrief/debrief.html shots 375x800
```

`<S>/pw/open.mjs` (create it with `Write`; the clipboard is a stub, so the real one is never touched):

```js
import { chromium } from 'playwright-core'
import { pathToFileURL } from 'node:url'
import { homedir } from 'node:os'
const [file, out, size = '1280x800'] = process.argv.slice(2)
const [width, height] = size.split('x').map(Number)
const b = await chromium.launch({ executablePath: `${homedir()}/Library/Caches/ms-playwright/` +
  'chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell' })
const ctx = await b.newContext({ viewport: { width, height } })
await ctx.addInitScript(() => Object.defineProperty(navigator, 'clipboard',
  { value: { writeText: async (t) => { window.copied = t } } }))
const p = await ctx.newPage()
const log = []
p.on('console', (m) => log.push(m.text()))
p.on('pageerror', (e) => log.push(`pageerror ${e.message}`))
p.on('request', (r) => /^(file|data):/.test(r.url()) || log.push(`request ${r.url()}`))
await p.goto(pathToFileURL(file).href)
console.log(b.version(), await p.locator('h1').innerText())
for (const tab of ['Brief', 'Timeline', 'Actions', 'Decisions', 'People', 'Transcript', 'Insights']) {
  await p.locator('nav.tabs button', { hasText: tab }).click()
  const chars = (await p.locator('main').textContent()).length
  const wide = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth)
  console.log(tab, { chars, wide })
  await p.screenshot({ path: `${out}/${size}-${tab}.png`, fullPage: true })
}
await p.locator('nav.tabs button', { hasText: 'Actions' }).click()
await p.locator('main button', { hasText: /copy/i }).first().click()
console.log({ copied: await p.evaluate(() => window.copied), pwned: await p.evaluate(() => window.PWNED), log })
await b.close()
```

Read text with `textContent`: turns use `content-visibility: auto`, so `innerText` skips them.

1. **Golden path:** a timecode chip jumps to the right turn and the turn is in view; search, speaker filter
   and "original wording" together; tick an action, reload, is it still ticked; every copy button.
2. **This batch in the page:** the shown speaker name, "Cleanup applied", the edited mark, `R&amp;D` as text.
3. **Thin and broken:** no `extract.json`; one speaker; no timecodes; the `NaN` page: does the text help?
4. **Load:** two hours, 10 speakers with long names, 40 actions, long unbroken words, 375 px. Look for overflow.
5. **Access:** keyboard only, visible focus, does focus follow a jump; contrast of grey, green and blue text on
   the blue-grey ground (measure it); 200 % zoom; `emulateMedia({ media: 'print' })`.
6. Label page behaviour `verified` (real Chromium) and meeting content `mocked`.

### wendy

1. `git -C <repo> log --no-merges 3fb44968..HEAD -E --grep='^(feat|fix|perf)(\(|:|!)'` (35) against
   `[Unreleased]`. Leave out the lines of 00202. Look for merge damage: a doubled or lost bullet.
2. **The four debrief bullets** against the code: "by the fullest form", "names the speaker label that was
   replaced", "200 MB", "not UTF-8, with a one-line error" (see walter 2 and 3, heidi 1).
3. **Merge preview in `<C>`:** resolve `CHANGELOG.md` both ways: which bullets does a careless merge lose?
4. **`lazy`, `follow-up`, `handoff-session`, `create-prd` and the three review skills:** do they give one rule for
   "ask or decide", and does each named skill, file, argument (`walk`, `drop`) and `plan.mjs` verb exist?
   Do they work on a host without the user's own files?
5. **brush and purge-devtmp prose** against the code: refusal names, the restore commands, "gitleaks not
   installed" when a shim exists but does not run, what blocks a deletion.
6. **CI:** what this branch adds that no CI job has run yet (no push); does `mermaid` test what its comment says?

### peggy

1. **DOCX parse** with `/usr/bin/time -l`: valid documents of 10, 50 and 190 MB unpacked: seconds and peak memory.
   Is a 200 MB cap safe on a small machine?
2. **Tag regex.** `seen today`: a DOCX of 356 bytes with 200,000 unclosed `<` takes 8.1 s (50,000: 0.5 s;
   100,000: 1.9 s), so time grows with the square. Measure one more size, share it with trudy 1.
3. **parse and build** at 1,000, 5,000 and 20,000 cues, one speaker against alternating speakers.
4. **Page** in Chromium: open, first Transcript click and one search key at 500 and 5,000 turns.
5. **`collect_facts.py`** on `<C>`: 10 against 200 remote branches, `--fast` against full, share of `git fsck`.
6. Suite time: 653 s today, under load, 356 tests more than on 2026-12-26 (633 s). 00227 covers use-qwen.

### trudy

Benign markers only; hand-written fixtures (`mocked`); no third-party host; writes under `<S>` only.

1. **Transcript as an attack on the parser:** the unclosed `<` DOCX (peggy 2), `<w:tab` without an end, the
   same in VTT, two members named `word/document.xml`, a stated size of 0. Name 00218 for bzip2/LZMA.
2. **Transcript and extract as an attack on the page** (real browser, judy recipe): `<img src=x
   onerror=window.PWNED=1>`, `</script>`, `<!--<script>`, `U+2028` in names, turns, titles, `links` and `email`;
   `=HYPERLINK(...)` in an action, then the CSV copy. Check `pwned`, `log` and requests.
3. **What brush will trash.** `seen today`, dry run: `cert.p12` and `app.keystore` are accepted, though
   `collect_facts.py` classes both as `secret`; so is a **nested git repo** once its files are 3 days old. Trash is
   deleted after 30 days. Also try a nested repo with unpushed commits and a linked worktree inside the repo.
4. **Trash containment** in a hostile clone: `docs`, `docs/dev` or `docs/dev/tmp` as links, `.trash` or the manifest as
   a link, a hard-linked manifest, a manifest row with `..`, a link swapped between check and move.
5. **Confluence token** (`mocked`, two local ports): 301, 302, 307, 308 to another port, to `http` from `https`,
   userinfo, upper-case host; the listing, the PUT and the curl upload. Is the token in argv or in any output?
6. **Terminal output:** escape codes and newlines in file names, link targets and branch names through both
   trash scripts and `collect_facts.py`; in speaker names through `parse.py`.

## Mocking strategy

| External | Reachable? | Mock | Label |
|---|---|---|---|
| Browser | Chromium headless | none needed; `playwright-core` in `<S>/pw` | `verified` |
| Meeting transcripts, `extract.json` | none | hand-written VTT, DOCX, JSON | `mocked` content, `verified` script and page behaviour |
| Confluence | not contacted | `HTTPServer` on 127.0.0.1, `CONFLUENCE_BASE_URL=http://127.0.0.1:<port>`, a fake token | `mocked` |
| mermaid-cli | yes, in `<C>` | none needed; the wrapper above | `verified` |
| GitHub (`gh`), `origin` | reads work | read-only calls on `buvis/*`; a local bare repo as `origin` for brush; a `gh` shim for `gh pr list` | live `verified`, shim `mocked` |
| gitleaks | shim without a version | PATH shim that writes a report file | `mocked` |
| `claude`, `codex`, `copilot`, `gemini`, `pi` | present or absent | PATH shims that print their arguments, as the shipped `test_*_run.sh` do | `mocked` |
| llama-server | not answering | `skills/use-qwen/scripts/mock-llama-server.py <port> <S>/mode <ids>`, never port 8080 | `mocked` |
| Clipboard | operator's | page: the stub in `open.mjs`; shell: PATH shims `pbcopy`, `textutil` | `mocked` |
| Autopilot state, Design Space data, `~/.agents`, `~/.claude` | operator's | do not touch; fixtures under `<S>` | `mocked` |
| Jira, SAP, herdr.dev | not contacted | `https://jira.example.invalid`; local files | `mocked` |
| Windows, LibreOffice, tree-sitter | absent or not checked | none; CI logs are evidence for Windows | `unverified` |

Anything probed through a shim, a stub server or a hand-written fixture reports `mocked`, never `verified`.

## Authoring assignments

No specialist authors; a lane puts a proposed test in its finding's `fix` field. The master authors on a
branch after the lanes report:

1. debrief scripts -> `skills/debrief-meeting/scripts/test_parse.py`, `test_debrief_build.py`;
   `UV pytest skills/debrief-meeting/scripts -q`. First choice: entities, damaged data, the tag regex.
2. debrief page -> `skills/debrief-meeting/app/smoke.test.js` (jsdom, `npm test`). Do not add Playwright.
3. brush -> `skills/brush/scripts/test_brush_vetoes.py`, `test_brush_facts.py`; purge-devtmp ->
   `test_purge_devtmp_stores.py`; `UV pytest skills/brush/scripts skills/purge-devtmp/scripts -q`.
4. Confluence -> `skills/publish-confluence-docs/tests/`, with the extras command above. A round trip from
   `md_to_confluence.py` to `confluence_to_md.py` is the missing test.
5. Gate before commit: `UV python scripts/gate.py`, both ruff commands, the skill validator on touched
   skills, `python3 <repo>/scripts/check_changelog_skills.py`.

## Pins and vetoes

Authorization: not asserted

## Freshness stamp

- Recon date: 2026-12-27
- Target HEAD: 8da27c60ff06551d9732746233de58246da6573e
