// Renders the built single-file page in jsdom. Catches the runtime breakage a
// successful `vite build` cannot: a missing field, a bad lookup, a dead tab.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { JSDOM, VirtualConsole } from 'jsdom'

const TEMPLATE = new URL('../assets/template.html', import.meta.url)

const PAYLOAD = {
  transcript: {
    meta: { duration: 135, cues: 4, turns: 3, words: 30, has_timecodes: true },
    speakers: [
      { id: 's0', name: 'Sam Okafor', words: 20, turns: 2, seconds: 40, share_words: 66.7,
        share_time: 66.7, wpm: 30, questions: 1, interruptions: 0, longest_turn: 25,
        first_t: 2, last_t: 120 },
      { id: 's1', name: 'Alex Rivera', words: 10, turns: 1, seconds: 20, share_words: 33.3,
        share_time: 33.3, wpm: 30, questions: 0, interruptions: 1, longest_turn: 20,
        first_t: 12, last_t: 32 },
    ],
    turns: [
      { t: 2, end: 11, text: 'Agenda today is the store migration.', i: 0, s: 's0' },
      { t: 12, end: 32, text: 'Works for me, I have a hard stop.', i: 1, s: 's1' },
      { t: 52.5, end: 120, text: 'Then we go with Postgres.', i: 2, s: 's0',
        raw: 'Then we go with postgres.' },
    ],
    matrix: { s0: { s1: 1 }, s1: { s0: 1 } },
    buckets: { size: 67.5, series: [{ t: 0, by: { s0: 8, s1: 9 } }, { t: 67.5, by: { s0: 13 } }] },
    corrections: [{ kind: 'speaker-merge', from: 'Okafor, Sam', to: 'Sam Okafor' }],
    warnings: [],
  },
  extract: {
    meta: { title: 'Store migration sync', date: '2026-08-06', platform: 'Teams' },
    tldr: ['Postgres wins on licence cost.'],
    summary: 'One paragraph.\n\nAnother paragraph.',
    agenda: [{ title: 'Store migration', planned: true, t: 2, end: 120, coverage: 'full' }],
    topics: [{ id: 't1', title: 'Store migration', t: 2, end: 120, summary: 'Picked Postgres.',
               notes: ['42k licence'] }],
    decisions: [{ id: 'd1', title: 'Use Postgres', t: 52.5, status: 'made',
                  decision: 'Migrate to Postgres.', decider: 'Sam Okafor', context: 'Licensing.',
                  alternatives: [{ option: 'SQL Server', why_not: 'cost' }],
                  consequences: ['ops tuning'], confidence: 'high' }],
    actions: [{ id: 'a1', action: 'Talk to reporting', assignee: 'Alex Rivera',
                due: '2026-08-13', t: 12 }],
    questions: [{ q: 'Can reporting move?', asked_by: 'Sam Okafor', t: 12, answered: false }],
    risks: [{ risk: 'Reporting reads the old store', raised_by: 'Alex Rivera', t: 12,
              severity: 'high', addressed: false }],
    entities: { systems: ['PostgreSQL'], metrics: [{ label: 'licence', value: '42k', t: 12 }] },
    glossary: [{ term: 'autovacuum', definition: 'reclaims dead rows', t: 52.5 }],
    quotes: [{ text: 'Then we go with Postgres.', who: 'Sam Okafor', t: 52.5 }],
    quality: { on_topic_ratio: 0.95, notes: ['closed every item'] },
    dynamics: ['Sam chaired.'],
    email: 'Subject: outcomes',
  },
  extract_ran: true,
}

function mount(page, { storage } = {}) {
  // jsdom does not run type="module", and running the bundle inline would fire
  // before #app exists. Lift it out and eval it once the document is built —
  // same code, same order a deferred module script would give it.
  const [tag, bundle] = page.match(/<script type="module"[^>]*>([\s\S]*?)<\/script>/)
  const errors = []
  const dom = new JSDOM(page.replace(tag, ''), {
    runScripts: 'dangerously',
    pretendToBeVisual: true,
    // jsdom treats the default about:blank as an opaque origin, where
    // localStorage throws instead of working — give it a real origin so the
    // app's own localStorage use behaves as it would in a browser.
    url: 'https://example.org/',
    virtualConsole: new VirtualConsole().on('jsdomError', (e) => errors.push(e)),
  })
  for (const [key, value] of Object.entries(storage ?? {})) {
    dom.window.localStorage.setItem(key, value)
  }
  dom.window.eval(bundle)
  assert.deepEqual(errors.map((e) => e.message), [], 'the page threw while mounting')
  const doc = dom.window.document
  // Svelte 5 applies updates in a microtask, so every click needs a flush
  const flush = () => new Promise((resolve) => dom.window.setTimeout(resolve, 0))
  const openTab = async (label) => {
    const button = [...doc.querySelectorAll('nav.tabs button')].find((b) =>
      b.textContent.trim().startsWith(label),
    )
    assert.ok(button, `missing tab ${label}`)
    button.click()
    await flush()
    return button
  }
  const clickText = async (selector, text) => {
    const node = [...doc.querySelectorAll(selector)].find((n) => n.textContent.trim() === text)
    assert.ok(node, `no ${selector} reading "${text}"`)
    node.click()
    await flush()
  }
  return { doc, flush, openTab, clickText, storage: dom.window.localStorage }
}

function render(payload = PAYLOAD, { storage } = {}) {
  const page = readFileSync(TEMPLATE, 'utf8').replace(
    '__MEETING_PAYLOAD__',
    JSON.stringify(payload).replace(/<\//g, '<\\/'),
  )
  return mount(page, { storage })
}

function renderRaw(rawText) {
  const page = readFileSync(TEMPLATE, 'utf8').replace(
    '__MEETING_PAYLOAD__',
    rawText.replace(/<\//g, '<\\/'),
  )
  return mount(page)
}

test('mounts the page and shows the meeting title', () => {
  const { doc } = render()
  assert.equal(doc.querySelector('h1').textContent.trim(), 'Store migration sync')
  assert.match(doc.querySelector('.subtitle').textContent, /2026-08-06/)
})

test('opens on the brief with the headline counts', () => {
  const { doc } = render()
  const tiles = [...doc.querySelectorAll('.tile')].map((t) => t.textContent.replace(/\s+/g, ''))
  assert.ok(tiles.includes('1decisions'), `tiles were: ${tiles.join(' | ')}`)
  assert.match(doc.body.textContent, /Postgres wins on licence cost/)
})

test('every tab shows its own content', async () => {
  const { doc, openTab } = render()
  const expected = {
    Brief: /At a glance/,
    Timeline: /What was discussed/,
    Actions: /Talk to reporting/,
    Decisions: /Use Postgres/,
    People: /Airtime/,
    Transcript: /Agenda today is the store migration/,
    Insights: /Risks raised/,
  }
  for (const [label, pattern] of Object.entries(expected)) {
    await openTab(label)
    assert.match(doc.querySelector('main').textContent, pattern, `${label} tab is wrong`)
  }
})

test('a timecode chip moves the reader to that turn in the transcript', async () => {
  const { doc, openTab, clickText } = render()
  await openTab('Decisions')
  await clickText('main .cue', '0:53') // decision sits at t=52.5
  const transcriptTab = [...doc.querySelectorAll('nav.tabs button')].find((b) =>
    b.textContent.trim().startsWith('Transcript'),
  )
  assert.equal(transcriptTab.getAttribute('aria-current'), 'page')
  assert.match(doc.querySelector('.turn.focused').textContent, /Then we go with Postgres/)
})

test('marks a corrected turn and can show the original wording', async () => {
  const { doc, openTab, clickText } = render()
  await openTab('Transcript')
  assert.match(doc.querySelector('main').textContent, /edited/)
  await clickText('.chip', 'original wording')
  assert.match(doc.querySelector('main').textContent, /Then we go with postgres\./)
})

test('the transcript search input has an accessible name and the turn count is announced', async () => {
  const { doc, openTab } = render()
  await openTab('Transcript')
  const searchInput = doc.querySelector('main input[type="search"]')
  assert.ok(searchInput, 'missing the transcript search input')
  assert.equal(searchInput.getAttribute('aria-label'), 'Search the transcript')
  const count = doc.querySelector('main .muted')
  assert.ok(count, 'missing the turn count element')
  assert.equal(count.getAttribute('aria-live'), 'polite')
  assert.equal(count.textContent.trim(), '3 of 3 turns')
})

test('builds an ADR from a decision on demand', async () => {
  const { doc, openTab, clickText } = render()
  await openTab('Decisions')
  await clickText('.chip', 'Show ADR')
  const adr = doc.querySelector('main pre').textContent
  assert.match(adr, /# ADR: Use Postgres/)
  assert.match(adr, /\*\*SQL Server\*\* — not chosen: cost/)
})

// The ticks of one mounted page, as a second page would find them in the same browser.
async function tickFirstAction(payload) {
  const { doc, flush, openTab, storage } = render(payload)
  await openTab('Actions')
  doc.querySelector('main tbody input[type=checkbox]').click()
  await flush()
  assert.match(doc.querySelector('main h2').textContent, /\(1\/\d+ done\)/)
  return Object.fromEntries(Object.entries(storage))
}

async function tickedActions(payload, storage) {
  const { doc, openTab } = render(payload, { storage })
  await openTab('Actions')
  return {
    head: doc.querySelector('main h2').textContent.replace(/\s+/g, ' ').trim(),
    ticked: [...doc.querySelectorAll('main tbody tr')]
      .filter((tr) => tr.querySelector('input[type=checkbox]').checked)
      .map((tr) => tr.querySelector('.linkish').textContent.trim()),
  }
}

test('a new meeting with the same title and action ids starts without ticks', async () => {
  const storage = await tickFirstAction(PAYLOAD)
  const next = structuredClone(PAYLOAD)
  next.transcript.turns[0].text = 'Agenda today is the release window.'
  assert.deepEqual(await tickedActions(next, storage), { head: 'Actions (0/1 done)', ticked: [] })
})

test('a rebuilt debrief of the same meeting keeps its ticks', async () => {
  const storage = await tickFirstAction(PAYLOAD)
  const rebuilt = structuredClone(PAYLOAD)
  rebuilt.extract.meta = { title: 'Another title', date: '2026-08-07' }
  assert.deepEqual(await tickedActions(rebuilt, storage), {
    head: 'Actions (1/1 done)',
    ticked: ['Talk to reporting'],
  })
})

test('an action keeps its tick when a new extract gives it another id', async () => {
  const storage = await tickFirstAction(PAYLOAD)
  const rebuilt = structuredClone(PAYLOAD)
  const [action] = rebuilt.extract.actions
  rebuilt.extract.actions = [{ ...action, id: 'a1', action: 'Found later' }, { ...action, id: 'a2' }]
  assert.deepEqual((await tickedActions(rebuilt, storage)).ticked, ['Talk to reporting'])
})

test('the same action of another owner has its own tick', async () => {
  const payload = structuredClone(PAYLOAD)
  const [action] = payload.extract.actions
  payload.extract.actions.push({ ...action, id: 'a2', assignee: 'Sam Okafor' })
  const storage = await tickFirstAction(payload)
  assert.equal((await tickedActions(payload, storage)).head, 'Actions (1/2 done)')
})

test('an action with other words under the same id is not ticked and not counted', async () => {
  const storage = await tickFirstAction(PAYLOAD)
  const rebuilt = structuredClone(PAYLOAD)
  rebuilt.extract.actions[0].action = 'Book the release window'
  assert.deepEqual(await tickedActions(rebuilt, storage), { head: 'Actions (0/1 done)', ticked: [] })
})

test('an action with no id stays ticked by its own text, not its position in the list', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.actions = [{ action: 'Draft the runbook', t: 30 }, { action: 'Order cake', t: 31 }]
  const storage = await tickFirstAction(payload)
  payload.extract.actions.reverse()
  assert.deepEqual((await tickedActions(payload, storage)).ticked, ['Draft the runbook'])
})

test('an uncertain owner is marked in the actions table', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.actions = [
    { action: 'Ask finance', assignee: 'Alex Rivera', assignee_confidence: 'low', t: 12 },
    { action: 'Ask legal', assignee: 'Sam Okafor', assignee_confidence: 'high', t: 13 },
  ]
  const { doc, openTab } = render(payload)
  await openTab('Actions')
  const owners = [...doc.querySelectorAll('main tbody tr')].map((tr) =>
    tr.cells[2].textContent.replace(/\s+/g, ' ').trim(),
  )
  assert.deepEqual(owners, ['Alex Rivera unsure', 'Sam Okafor'])
})

test('the due column shows the spoken date, also when the exact one is empty', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.actions = [
    { action: 'One', due: '', due_raw: 'next Friday', assignee: '', t: 1 },
    { action: 'Two', due: '2026-08-14', due_raw: 'end of the sprint', t: 2 },
    { action: 'Three', due: '', due_raw: '', t: 3 },
  ]
  const { doc, openTab } = render(payload)
  await openTab('Actions')
  const rows = [...doc.querySelectorAll('main tbody tr')].map((tr) =>
    [2, 3].map((n) => tr.cells[n].textContent.replace(/\s+/g, ' ').trim()),
  )
  assert.deepEqual(rows, [['—', 'next Friday'], ['—', '2026-08-14 “end of the sprint”'], ['—', '—']])
  assert.ok([...doc.querySelectorAll('.chip')].some((c) => c.textContent.trim() === 'unassigned'))
})

test('empty text reads as no data on every tab', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.meta.title = ''
  payload.extract.agenda[0].coverage = ''
  payload.extract.questions[0].asked_by = ''
  payload.extract.decisions = [{ title: '', decision: 'Migrate to Postgres.', status: '', t: 5 }]
  payload.extract.risks[0].raised_by = ''
  payload.extract.glossary = [{ term: 'WAL', expansion: '', definition: '', t: 5 }]
  const { doc, openTab } = render(payload)
  const main = () => doc.querySelector('main').textContent.replace(/\s+/g, ' ')
  assert.equal(doc.querySelector('h1').textContent.trim(), 'Meeting Debrief')
  assert.match(main(), /Store migration covered/)
  assert.match(main(), /asked by someone/)
  await openTab('Decisions')
  assert.equal(doc.querySelector('main .card h3').textContent.trim(), 'Migrate to Postgres.')
  assert.equal(doc.querySelector('main .card .lbl').textContent.trim(), 'made')
  await openTab('Insights')
  assert.match(main(), /raised by someone/)
  assert.match(main(), /WAL——/)
})

for (const ratio of [null, undefined]) {
  test(`an on-topic ratio of ${ratio} prints no percentage`, async () => {
    const payload = structuredClone(PAYLOAD)
    payload.extract.quality = { on_topic_ratio: ratio, notes: ['closed every item'] }
    const { doc, openTab } = render(payload)
    await openTab('Insights')
    assert.match(doc.querySelector('main').textContent, /closed every item/)
    assert.doesNotMatch(doc.querySelector('main').textContent, /stayed on topic/)
  })
}

test('an entity given as a number is shown', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.entities = { tickets: [4711] }
  const { doc, openTab } = render(payload)
  await openTab('Insights')
  assert.match(doc.querySelector('main').textContent, /4711/)
})

test('a question answered in the meeting is shown with its answer', () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.questions.push(
    { q: 'Is the nightly export enough?', answered: true, answer: 'Yes, says reporting.', t: 52.5 },
  )
  const { doc } = render(payload)
  const section = [...doc.querySelectorAll('main section.sec')].find(
    (s) => s.querySelector('h2')?.textContent.trim() === 'Answered',
  )
  assert.ok(section, 'missing the Answered section')
  assert.match(section.textContent, /Is the nightly export enough\?/)
  assert.match(section.textContent, /Yes, says reporting\./)
  assert.equal(section.querySelector('.cue').textContent.trim(), '0:53')
  assert.doesNotMatch(section.textContent, /Can reporting move/)
})

test('topic notes are shown for a transcript without timecodes', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.transcript.meta.duration = 0
  payload.extract.topics = [{ title: 'Store migration', summary: 'Picked Postgres.', notes: ['42k licence'] }]
  const { doc, openTab } = render(payload)
  await openTab('Timeline')
  const main = doc.querySelector('main').textContent
  assert.match(main, /no timecodes, so there is no timeline/)
  assert.match(main, /Picked Postgres\./)
  assert.match(main, /42k licence/)
})

test('findings of one moment sit in a row per kind, each mark with a spoken name', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract.decisions[0].t = 12
  const { doc, openTab } = render(payload)
  await openTab('Timeline')
  const rows = [...doc.querySelectorAll('main .lane')]
    .filter((lane) => lane.querySelector('.pin'))
    .map((lane) => [
      lane.querySelector('.lane-name').textContent.trim(),
      [...lane.querySelectorAll('.pin')].map((pin) => pin.getAttribute('aria-label')),
    ])
  assert.deepEqual(rows, [
    ['decisions', ['decision: Use Postgres (0:12)']],
    ['actions', ['action: Talk to reporting (0:12)']],
    ['questions', ['question: Can reporting move? (0:12)']],
    ['risks', ['risk: Reporting reads the old store (0:12)']],
  ])
})

test('speaker names in the transcript use the text colour, with the speaker colour as a dot', async () => {
  const { doc, openTab } = render()
  await openTab('Transcript')
  const meta = doc.querySelector('.turn .meta')
  assert.equal(meta.querySelector('.who').getAttribute('style'), null)
  assert.match(meta.querySelector('.dot').getAttribute('style'), /--cat1/)
})

// WCAG AA asks 4.5 for text of normal size.
test('text colours keep a readable contrast on every ground they are used on', () => {
  const css = readFileSync(new URL('./src/app.css', import.meta.url), 'utf8')
  const colour = (name) => css.match(new RegExp(`--${name}: (#[0-9a-f]{6});`))[1]
  const luminance = (hex) => {
    const [r, g, b] = [1, 3, 5]
      .map((at) => parseInt(hex.slice(at, at + 2), 16) / 255)
      .map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
  }
  const contrast = (text, ground) =>
    (luminance(colour(ground)) + 0.05) / (luminance(colour(text)) + 0.05)
  const pairs = [
    ...['ink', 'ink-2', 'muted', 'accent'].flatMap((text) =>
      ['plane', 'surface', 'raised'].map((ground) => [text, ground]),
    ),
    ...['good', 'warning', 'serious', 'critical'].map((text) => [text, 'raised']),
  ]
  const weak = pairs
    .filter(([text, ground]) => contrast(text, ground) < 4.5)
    .map(([text, ground]) => `${text} on ${ground}: ${contrast(text, ground).toFixed(2)}`)
  assert.deepEqual(weak, [])
  // the status colours are only used in labels, which bring their own ground
  assert.match(css.match(/\.lbl \{[^}]*\}/)[0], /background: var\(--raised\)/)
})

test('brief tiles show numeric counts and no not-run note when extract_ran is absent from the payload', async () => {
  const payload = structuredClone(PAYLOAD)
  delete payload.extract_ran
  const { doc, openTab } = render(payload)
  await openTab('Brief')
  const tiles = [...doc.querySelectorAll('.tile')].map((t) => t.textContent.replace(/\s+/g, ''))
  assert.ok(tiles.includes('1decisions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(tiles.includes('1actions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(tiles.includes('1openquestions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(!tiles.some((t) => t.includes('—')), `a tile showed the em-dash placeholder: ${tiles.join(' | ')}`)
  assert.doesNotMatch(doc.querySelector('main').textContent, /extraction step hasn't run/)
})

// The test above covers the absent-field fallback (absence reads as "ran").
// These cover the other side: when extraction never ran, the tiles and empty
// states must say so instead of showing a false zero.
test('brief tiles show em dashes and a not-run note when extraction did not run', () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = false
  payload.extract = {}
  const { doc } = render(payload)
  const tiles = [...doc.querySelectorAll('.tile')].map((t) => t.textContent.replace(/\s+/g, ''))
  assert.ok(tiles.includes('—decisions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(tiles.includes('—actions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(tiles.includes('—openquestions'), `tiles were: ${tiles.join(' | ')}`)
  assert.ok(tiles.includes('—liverisks'), `tiles were: ${tiles.join(' | ')}`)
  assert.equal(
    doc.querySelector('main .muted').textContent.trim(),
    "The extraction step hasn't run — decisions, actions, open questions, and live risks above are not counted.",
  )
})

test('brief live-risks tile shows the unresolved count when extraction ran', () => {
  const { doc } = render()
  const tiles = [...doc.querySelectorAll('.tile')].map((t) => t.textContent.replace(/\s+/g, ''))
  assert.ok(tiles.includes('1liverisks'), `tiles were: ${tiles.join(' | ')}`)
})

test('decisions tab shows the not-run message when extraction did not run', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = false
  payload.extract = {}
  const { doc, openTab } = render(payload)
  await openTab('Decisions')
  assert.equal(
    doc.querySelector('main .empty').textContent.trim(),
    "The extraction step hasn't run — no decisions to show yet.",
  )
})

test('actions tab shows the not-run message when extraction did not run', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = false
  payload.extract = {}
  const { doc, openTab } = render(payload)
  await openTab('Actions')
  assert.equal(
    doc.querySelector('main .empty').textContent.trim(),
    "The extraction step hasn't run — no actions to show yet.",
  )
})

test('decisions tab still reports none extracted when extraction ran but found nothing', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = true
  payload.extract.decisions = []
  const { doc, openTab } = render(payload)
  await openTab('Decisions')
  assert.equal(
    doc.querySelector('main .empty').textContent.trim(),
    'No decisions were extracted from this meeting.',
  )
})

// Regression: {#each} blocks keyed by a list item's own value (instead of a
// stable id or index) throw `each_key_duplicate` when two items share that
// value — on the default tab this blanks the whole page at mount (zero body
// characters); on other tabs it silently breaks the tab switch. Either way,
// duplicate-valued items should render twice, not crash.

// Each row clones PAYLOAD, mutates one field to hold a duplicate, opens the
// tab that renders it, and counts how many times the duplicated string
// appears in `main`. Counts vary: most fields render once per entry (2 dupes
// -> 2), but a timeline topic's title renders in both the lane strip and the
// "What was discussed" card, so two duplicate topics -> 4.
const DUPLICATE_CASES = [
  {
    name: 'renders duplicate tldr bullets on the brief instead of crashing',
    mutate: (payload) => {
      payload.extract.tldr = ['Duplicate insight bullet.', 'Duplicate insight bullet.']
    },
    tab: 'Brief',
    text: 'Duplicate insight bullet.',
    count: 2,
  },
  {
    name: 'renders duplicate agenda titles on the brief instead of crashing',
    mutate: (payload) => {
      payload.extract.agenda = [
        { title: 'Duplicate Agenda Item', planned: true, t: 2, end: 60, coverage: 'full' },
        { title: 'Duplicate Agenda Item', planned: false, t: 61, end: 120, coverage: 'partial' },
      ]
    },
    tab: 'Brief',
    text: 'Duplicate Agenda Item',
    count: 2,
  },
  {
    name: 'renders duplicate followups on the brief instead of crashing',
    mutate: (payload) => {
      payload.extract.followups = [
        { what: 'Duplicate followup text.', when: 'next sync', who: 'Sam Okafor' },
        { what: 'Duplicate followup text.', when: 'next sync', who: 'Sam Okafor' },
      ]
    },
    tab: 'Brief',
    text: 'Duplicate followup text.',
    count: 2,
  },
  {
    name: 'renders duplicate transcript warnings on the brief instead of crashing',
    mutate: (payload) => {
      payload.transcript.warnings = ['Duplicate transcript warning.', 'Duplicate transcript warning.']
    },
    tab: 'Brief',
    text: 'Duplicate transcript warning.',
    count: 2,
  },
  {
    name: 'renders duplicate risks on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.risks = [
        { risk: 'Duplicate risk text.', raised_by: 'Alex Rivera', t: 12, severity: 'high',
          addressed: false },
        { risk: 'Duplicate risk text.', raised_by: 'Sam Okafor', t: 40, severity: 'medium',
          addressed: true },
      ]
    },
    tab: 'Insights',
    text: 'Duplicate risk text.',
    count: 2,
  },
  {
    name: 'renders duplicate quality notes on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.quality = {
        on_topic_ratio: 0.95,
        notes: ['Duplicate quality note.', 'Duplicate quality note.'],
      }
    },
    tab: 'Insights',
    text: 'Duplicate quality note.',
    count: 2,
  },
  {
    name: 'renders duplicate blockers on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.blockers = [
        { what: 'Duplicate blocker text.', depends_on: 'Vendor SLA', t: 20 },
        { what: 'Duplicate blocker text.', depends_on: 'Vendor SLA', t: 40 },
      ]
    },
    tab: 'Insights',
    text: 'Duplicate blocker text.',
    count: 2,
  },
  {
    name: 'renders duplicate assumptions on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.assumptions = [
        { assumption: 'Duplicate assumption text.', validated: false, t: 10 },
        { assumption: 'Duplicate assumption text.', validated: true, t: 20 },
      ]
    },
    tab: 'Insights',
    text: 'Duplicate assumption text.',
    count: 2,
  },
  {
    name: 'renders duplicate quotes on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.quotes = [
        { text: 'Duplicate quoted text.', who: 'Sam Okafor', t: 10 },
        { text: 'Duplicate quoted text.', who: 'Alex Rivera', t: 20 },
      ]
    },
    tab: 'Insights',
    text: 'Duplicate quoted text.',
    count: 2,
  },
  {
    name: 'renders duplicate glossary terms on the insights tab instead of crashing',
    mutate: (payload) => {
      payload.extract.glossary = [
        { term: 'DuplicateTerm', definition: 'First definition.', t: 10 },
        { term: 'DuplicateTerm', definition: 'Second definition.', t: 20 },
      ]
    },
    tab: 'Insights',
    text: 'DuplicateTerm',
    count: 2,
  },
  {
    name: 'renders duplicate dynamics notes on the people tab instead of crashing',
    mutate: (payload) => {
      payload.extract.dynamics = ['Duplicate dynamics note.', 'Duplicate dynamics note.']
    },
    tab: 'People',
    text: 'Duplicate dynamics note.',
    count: 2,
  },
  {
    name: 'renders a decision sharing a title with no id instead of crashing',
    mutate: (payload) => {
      payload.extract.decisions = [
        {
          title: 'Use Postgres',
          t: 52.5,
          status: 'made',
          decision: 'Migrate to Postgres.',
          decider: 'Sam Okafor',
          context: 'Licensing.',
          alternatives: [{ option: 'SQL Server', why_not: 'cost' }],
          consequences: ['ops tuning'],
          confidence: 'high',
        },
        {
          title: 'Use Postgres',
          t: 90,
          status: 'made',
          decision: 'Second duplicate decision entry.',
          decider: 'Alex Rivera',
          context: 'Duplicate context.',
          alternatives: [],
          consequences: [],
          confidence: 'medium',
        },
      ]
    },
    tab: 'Decisions',
    text: 'Use Postgres',
    count: 2,
  },
  {
    name: 'renders two topics sharing a title with no id instead of crashing',
    mutate: (payload) => {
      payload.extract.topics = [
        { title: 'Duplicate Topic Title', t: 10, end: 20, summary: 'First summary.',
          notes: ['note one'] },
        { title: 'Duplicate Topic Title', t: 30, end: 40, summary: 'Second summary.',
          notes: ['note two'] },
      ]
    },
    tab: 'Timeline',
    text: 'Duplicate Topic Title',
    // the title renders once in the lane strip and once in the "What was
    // discussed" card, per topic: 2 topics x 2 places = 4.
    count: 4,
  },
  {
    name: 'renders duplicate notes within a timeline topic instead of crashing',
    mutate: (payload) => {
      payload.extract.topics[0].notes = ['Duplicate topic note.', 'Duplicate topic note.']
    },
    tab: 'Timeline',
    text: 'Duplicate topic note.',
    count: 2,
  },
  {
    name: 'renders two actions sharing an id instead of crashing',
    mutate: (payload) => {
      payload.extract.actions = [{ id: 'a1', action: 'Same id.' }, { id: 'a1', action: 'Same id.' }]
    },
    tab: 'Actions',
    text: 'Same id.',
    count: 2,
  },
  {
    name: 'renders two decisions sharing an id instead of crashing',
    mutate: (payload) => {
      payload.extract.decisions = [{ id: 'd1', title: 'Same id.' }, { id: 'd1', title: 'Same id.' }]
    },
    tab: 'Decisions',
    text: 'Same id.',
    count: 2,
  },
  {
    name: 'renders two topics sharing an id instead of crashing',
    mutate: (payload) => {
      payload.extract.topics = [
        { id: 't1', title: 'Same id.', t: 1, end: 2 }, { id: 't1', title: 'Same id.', t: 3, end: 4 },
      ]
    },
    tab: 'Timeline',
    text: 'Same id.',
    count: 4, // lane and card, as above
  },
]

for (const { name, mutate, tab, text, count } of DUPLICATE_CASES) {
  test(name, async () => {
    const payload = structuredClone(PAYLOAD)
    mutate(payload)
    const { doc, openTab } = render(payload)
    await openTab(tab)
    const main = doc.querySelector('main').textContent
    assert.ok(main.length > 0, 'main was empty')
    const found = main.split(text).length - 1
    assert.equal(found, count, `expected "${text}" to render ${count} times, main was: ${main}`)
  })
}

test('a zero-hit correction shows the not-found badge, distinct from an applied one', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.transcript.corrections = [
    { from: 'Teh', to: 'The', applied: 0 },
    { from: 'Okafor, Sam', to: 'Sam Okafor', applied: 2 },
  ]
  const { doc, openTab } = render(payload)
  await openTab('Insights')

  const section = [...doc.querySelectorAll('main section.sec')].find(
    (s) => s.querySelector('h2')?.textContent.trim() === 'Cleanup applied',
  )
  assert.ok(section, 'missing the Cleanup applied section')
  const items = [...section.querySelectorAll('ul > li')]
  assert.equal(
    items.length,
    2,
    `expected 2 correction rows, got: ${items.map((li) => li.textContent.trim())}`,
  )

  const notFound = items.find((li) => li.textContent.includes('not found'))
  const applied = items.find((li) => li.textContent.includes('(2×)'))
  assert.ok(notFound, `no correction row read "not found": ${items.map((li) => li.textContent.trim())}`)
  assert.ok(applied, `no correction row read "(2×)": ${items.map((li) => li.textContent.trim())}`)
  assert.notEqual(notFound.textContent.trim(), applied.textContent.trim())

  const badge = notFound.querySelector('.lbl.sev-warning')
  assert.ok(badge, 'the not-found row is missing the .lbl.sev-warning badge')
  assert.equal(badge.textContent.trim(), 'not found')
  assert.ok(
    !/\(\d+×\)/.test(notFound.textContent),
    `the not-found row should not show an applied count: ${notFound.textContent.trim()}`,
  )
})

test('insights tab shows the not-run message when extraction never ran and there is nothing to show', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = false
  payload.extract = {}
  payload.transcript.corrections = []
  const { doc, openTab } = render(payload)
  await openTab('Insights')
  assert.equal(
    doc.querySelector('main .empty').textContent.trim(),
    "The extraction step hasn't run — nothing to show yet.",
  )
})

test('insights tab reports nothing to show when extraction ran but found nothing', async () => {
  const payload = structuredClone(PAYLOAD)
  payload.extract_ran = true
  payload.extract = {}
  payload.transcript.corrections = []
  const { doc, openTab } = render(payload)
  await openTab('Insights')
  assert.equal(
    doc.querySelector('main .empty').textContent.trim(),
    'Nothing to show for this meeting.',
  )
})

function soloPayload(shareWords = 100) {
  const payload = structuredClone(PAYLOAD)
  const [sam] = payload.transcript.speakers
  payload.transcript.speakers = [{ ...sam, words: 30, turns: 3, share_words: shareWords }]
  payload.transcript.turns = payload.transcript.turns.map((t) => ({ ...t, s: 's0' }))
  payload.transcript.matrix = {}
  payload.transcript.buckets = { size: 67.5, series: [{ t: 0, by: { s0: 17 } }, { t: 67.5, by: { s0: 13 } }] }
  return payload
}

async function airtimeText(payload) {
  const { doc, openTab } = render(payload)
  await openTab('People')
  const section = [...doc.querySelectorAll('main section.sec')].find(
    (s) => s.querySelector('h2')?.textContent.trim() === 'Airtime',
  )
  assert.ok(section, 'missing the Airtime section')
  return { section, text: section.querySelector('p').textContent.replace(/\s+/g, ' ').trim() }
}

test('single-speaker airtime names one speaker, their real share, and no spread score', async () => {
  const { section, text } = await airtimeText(soloPayload(88.2))
  assert.equal(text, 'One speaker was identified: Sam Okafor, with 88.2% of the words. Spread: not applicable.')
  assert.doesNotMatch(text, /two loudest|0 = even/)
  assert.match(section.querySelector('tbody').textContent, /Sam Okafor/)
  assert.equal(section.querySelectorAll('tbody tr').length, 1)
})

test('two-speaker airtime keeps the top-two summary and spread score', async () => {
  const { text } = await airtimeText(PAYLOAD)
  assert.equal(
    text,
    'The two loudest voices took 100% of the words. Spread score 0.17 (0 = even, 1 = one person).',
  )
})

test('renders the not-built sentence when the marker was never substituted', () => {
  const marker = readFileSync(TEMPLATE, 'utf8').match(/__[A-Z]+_PAYLOAD__/)[0]
  const { doc } = renderRaw(marker)
  assert.equal(
    doc.querySelector('.empty').textContent.trim(),
    'No payload was injected into this file. Re-run scripts/build.py.',
  )
})

test('renders the bound reason for a structurally wrong payload', () => {
  const { doc } = renderRaw(JSON.stringify({ transcript: {} }))
  const text = doc.querySelector('.empty').textContent.trim()
  assert.equal(text, 'The injected payload is present but unreadable: missing transcript.turns')
  assert.doesNotMatch(text, /build\.py|Re-run/)
})

test('renders the parser message for a truncated payload', () => {
  const { doc } = renderRaw('{"transcript":{"turns":[')
  let parserMessage
  try {
    JSON.parse('{"transcript":{"turns":[')
  } catch (e) {
    parserMessage = e.message
  }
  const text = doc.querySelector('.empty').textContent.trim()
  assert.equal(text, `The injected payload is present but unreadable: ${parserMessage}`)
  assert.doesNotMatch(text, /build\.py|Re-run/)
})

test('renders a different sentence for each of the three failure causes', () => {
  const marker = readFileSync(TEMPLATE, 'utf8').match(/__[A-Z]+_PAYLOAD__/)[0]
  const texts = [marker, JSON.stringify({ transcript: {} }), '{"transcript":{"turns":['].map(
    (raw) => renderRaw(raw).doc.querySelector('.empty').textContent.trim(),
  )
  assert.equal(new Set(texts).size, 3)
})
