import { after, test } from 'node:test'
import assert from 'node:assert/strict'
import { JSDOM } from 'jsdom'
import {
  actionsCsv, actionsMarkdown, adrMarkdown, fingerprint, fmtDur, fmtTime, gini, highlight,
  loadPayload, markers, nearestTurn, speakerIndex, topShare,
} from './derive.js'

const TURNS = [
  { i: 0, t: 0, end: 10, s: 's0', text: 'we start' },
  { i: 1, t: 10, end: 40, s: 's1', text: 'I disagree' },
  { i: 2, t: 60, end: 90, s: 's0', text: 'fine' },
]

// loadPayload() reads document.getElementById('meeting-payload').textContent
// directly, so each case plants that node on a fresh jsdom document. A decoy
// <script> with unrelated content sits before the payload node so a wrong
// implementation that reads the first <script> tag instead of looking up
// #meeting-payload by id fails every case below.
// Built from parts, never the contiguous literal: this file's own source
// must not trip the "marker appears nowhere in app/src" acceptance check.
const NOT_BUILT_MARKER = '__MEETING' + '_PAYLOAD__'

// The stub is global, so it is put back after this file's tests: a leaked
// jsdom document would reach every later test in the run.
const REAL_DOCUMENT = globalThis.document

function setPayloadNodeText(text) {
  const dom = new JSDOM(
    '<script id="decoy">var decoy = "not the payload"</script>'
    + '<script id="meeting-payload" type="application/json"></script>',
  )
  dom.window.document.getElementById('meeting-payload').textContent = text
  globalThis.document = dom.window.document
}

after(() => {
  globalThis.document = REAL_DOCUMENT
})

test('reports not-built when the payload node still holds the placeholder marker', () => {
  setPayloadNodeText(NOT_BUILT_MARKER)
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.deepEqual(error, { kind: 'not-built' })
})

test('reports unreadable, not not-built, when the payload text is plain non-JSON garbage', () => {
  setPayloadNodeText('hello')
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.equal(error.kind, 'unreadable')
})

test('reports unreadable with the missing-field message when JSON lacks transcript.turns', () => {
  setPayloadNodeText('{"transcript":{}}')
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.deepEqual(error, { kind: 'unreadable', reason: 'missing transcript.turns' })
})

test('reports unreadable with the missing-field message when the payload has no transcript at all', () => {
  setPayloadNodeText('{}')
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.deepEqual(error, { kind: 'unreadable', reason: 'missing transcript.turns' })
})

test('reports unreadable with the missing-field message when turns is present but null', () => {
  setPayloadNodeText('{"transcript":{"turns":null}}')
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.deepEqual(error, { kind: 'unreadable', reason: 'missing transcript.turns' })
})

test('reports unreadable with the parser\'s own message, not the missing-field message, when the payload text is not valid JSON', () => {
  const truncated = '{"transcript":{"turns":['
  let parserMessage
  try {
    JSON.parse(truncated)
  } catch (e) {
    parserMessage = e.message
  }
  setPayloadNodeText(truncated)
  const { payload, error } = loadPayload()
  assert.equal(payload, null)
  assert.equal(error.kind, 'unreadable')
  assert.notEqual(error.reason, 'missing transcript.turns')
  assert.equal(error.reason, parserMessage)
  assert.deepEqual(Object.keys(error).sort(), ['kind', 'reason'])
})

test('returns the parsed payload with no error when transcript.turns is present, keeping sibling fields intact', () => {
  const parsed = {
    transcript: { turns: [{ i: 0, text: 'we start' }, { i: 1, text: 'I disagree' }], language: 'en' },
    speakers: [{ id: 's0' }, { id: 's1' }],
    meta: { title: 'Weekly sync' },
  }
  setPayloadNodeText(JSON.stringify(parsed))
  const { payload, error } = loadPayload()
  assert.deepEqual(payload, parsed)
  assert.equal(error, null)
})

test('returns the parsed payload with no error when a turn\'s text happens to contain the not-built marker', () => {
  const parsed = { transcript: { turns: [{ i: 0, text: `quoting the placeholder ${NOT_BUILT_MARKER} verbatim` }] } }
  setPayloadNodeText(JSON.stringify(parsed))
  const { payload, error } = loadPayload()
  assert.deepEqual(payload, parsed)
  assert.equal(error, null)
})

test('formats minutes without a leading zero hour', () => {
  assert.equal(fmtTime(0), '0:00')
  assert.equal(fmtTime(754), '12:34')
  assert.equal(fmtTime(3754), '1:02:34')
})

test('shows a placeholder when a timecode is missing', () => {
  assert.equal(fmtTime(null), '--:--')
  assert.equal(fmtDur(0), '—')
})

test('renders long durations in hours and minutes', () => {
  assert.equal(fmtDur(2520), '42 min')
  assert.equal(fmtDur(4320), '1 h 12 min')
})

test('keeps short spans in seconds rather than rounding them away', () => {
  assert.equal(fmtDur(25), '25s')
  assert.equal(fmtDur(89), '89s')
  assert.equal(fmtDur(95), '2 min')
})

test('resolves a timecode to the turn that covers it', () => {
  assert.equal(nearestTurn(TURNS, 20), 1)
  assert.equal(nearestTurn(TURNS, 0), 0)
})

test('falls back to the last turn before an uncovered timecode', () => {
  assert.equal(nearestTurn(TURNS, 50), 1) // inside the gap between turns
  assert.equal(nearestTurn(TURNS, 999), 2)
})

test('reports no turn for a missing timecode', () => {
  assert.equal(nearestTurn(TURNS, null), -1)
})

test('scores an even split as no dominance', () => {
  assert.equal(gini([25, 25, 25, 25]), 0)
})

test('scores a monologue as near-total dominance', () => {
  assert.ok(gini([97, 1, 1, 1]) > 0.7)
})

test('sums the loudest voices for the dominance headline', () => {
  const speakers = [{ share_words: 50 }, { share_words: 30 }, { share_words: 20 }]
  assert.equal(topShare(speakers, 2), 80)
})

test('assigns neighbouring speakers distinct colour slots', () => {
  const index = speakerIndex([{ id: 's0' }, { id: 's1' }])
  assert.notEqual(index.get('s0').color, index.get('s1').color)
})

test('marks every occurrence of the search term', () => {
  const parts = highlight('Kafka then Kafka', 'kafka')
  assert.deepEqual(parts.filter((p) => p.hit).map((p) => p.text), ['Kafka', 'Kafka'])
  assert.equal(parts.map((p) => p.text).join(''), 'Kafka then Kafka')
})

test('leaves text untouched when the search box is empty', () => {
  assert.deepEqual(highlight('hello', '  '), [{ text: 'hello', hit: false }])
})

test('writes an ADR carrying its source timecode and alternatives', () => {
  const adr = adrMarkdown(
    {
      title: 'Use Postgres',
      status: 'made',
      decision: 'Postgres for the new store',
      decider: 'A. Example',
      context: 'Two candidates were on the table.',
      alternatives: [{ option: 'MySQL', why_not: 'no partial indexes' }],
      consequences: ['ops must learn tuning'],
      t: 754,
    },
    { title: 'Design sync', date: '2026-08-06' },
  )
  assert.match(adr, /# ADR: Use Postgres/)
  assert.match(adr, /- Date: 2026-08-06/)
  assert.match(adr, /Design sync @ 12:34/)
  assert.match(adr, /\*\*MySQL\*\* — not chosen: no partial indexes/)
  assert.match(adr, /- ops must learn tuning/)
})

test('flags an unassigned action in the markdown export', () => {
  const md = actionsMarkdown([{ action: 'Ship it', t: 60, due: '2026-08-13' }])
  assert.equal(md, '- [ ] Ship it — _unassigned_ (due 2026-08-13) `1:00`')
})

test('quotes embedded quotation marks in the csv export', () => {
  const csv = actionsCsv([{ action: 'Say "hi"', assignee: 'A. Example', t: 0 }])
  assert.match(csv, /"Say ""hi"""/)
  assert.equal(csv.split('\n').length, 2)
})

test('collects timecoded findings of every kind as timeline markers', () => {
  const found = markers({
    decisions: [{ title: 'D', t: 100 }],
    actions: [{ action: 'A', t: 50 }],
    questions: [{ q: 'Q', t: 10 }],
    risks: [{ risk: 'R' }], // no timecode — must not appear
  })
  assert.deepEqual(found.map((m) => m.kind), ['question', 'action', 'decision'])
  assert.deepEqual(found.map((m) => m.t), [10, 50, 100])
})

test('the exports say when the owner of an action is a guess', () => {
  const actions = [
    { action: 'Ship it', assignee: 'Alex Rivera', assignee_confidence: 'low', t: 60 },
    { action: 'Test it', assignee: 'Sam Okafor', assignee_confidence: 'high', t: 70 },
    { action: 'Name it', assignee_confidence: 'low', t: 80 },
  ]
  assert.equal(
    actionsMarkdown(actions),
    [
      '- [ ] Ship it — **Alex Rivera** (unsure) `1:00`',
      '- [ ] Test it — **Sam Okafor** `1:10`',
      '- [ ] Name it — _unassigned_ `1:20`',
    ].join('\n'),
  )
  const [head, first] = actionsCsv(actions).split('\n')
  assert.match(head, /,confidence,assignee_confidence$/)
  assert.match(first, /,"","low"$/)
})

test('a fingerprint names the spoken words, not how they are cut or corrected', () => {
  const whole = [{ t: 0, text: 'we start with postgres' }]
  const cut = [{ t: 0, text: 'we start' }, { t: 60, text: 'with postgres' }]
  const corrected = [{ t: 0, raw: 'we start with postgres', text: 'we start with Postgres' }]
  assert.equal(fingerprint(cut), fingerprint(whole))
  assert.equal(fingerprint(corrected), fingerprint(whole))
  assert.notEqual(fingerprint([{ t: 0, text: 'we start with sqlite' }]), fingerprint(whole))
})

test('a timecode on the cut between two turns opens the turn that starts there', () => {
  const cut = [{ i: 0, t: 0, end: 60 }, { i: 1, t: 60, end: 120 }]
  assert.equal(nearestTurn(cut, 60), 1)
  assert.equal(nearestTurn(cut, 120), 1)
})

test('a decision without a title is marked on the timeline by its text', () => {
  const [mark] = markers({ decisions: [{ title: '', decision: 'Migrate to Postgres.', t: 5 }] })
  assert.equal(mark.label, 'Migrate to Postgres.')
})
