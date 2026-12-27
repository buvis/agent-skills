<script>
  import { getContext } from 'svelte'
  import { actionsCsv, actionsMarkdown, fingerprint, unsureOwner } from '../lib/derive.js'
  import Cue from './Cue.svelte'
  import CopyButton from './CopyButton.svelte'

  const { transcript, extract, extractRan } = getContext('meeting')
  const actions = extract.actions ?? []
  const ownerOf = (action) => action.assignee || 'unassigned'
  const owners = ['all', ...new Set(actions.map(ownerOf))]

  // A title comes back every week, and so do the ids: a1, a2. A new extract can also number
  // the same actions in another way. The ticks belong to the words of one meeting, and in it
  // to an owner and the action text.
  const KEY = `debrief-done:${fingerprint(transcript.turns)}`
  const tickId = (action) => JSON.stringify([ownerOf(action), action.action])
  const stored = () => {
    try {
      return new Set(JSON.parse(localStorage.getItem(KEY) ?? '[]'))
    } catch {
      return new Set()
    }
  }

  let done = $state(stored())
  let owner = $state('all')
  let openRow = $state.raw(null)

  function toggle(id) {
    const next = new Set(done)
    if (!next.delete(id)) next.add(id)
    done = next
    localStorage.setItem(KEY, JSON.stringify([...next]))
  }

  const shown = $derived(
    owner === 'all' ? actions : actions.filter((a) => ownerOf(a) === owner),
  )
  const doneCount = $derived(actions.filter((a) => done.has(tickId(a))).length)
</script>

{#if !extractRan}
  <p class="empty">The extraction step hasn't run — no actions to show yet.</p>
{:else if !actions.length}
  <p class="empty">No action items were extracted from this meeting.</p>
{:else}
  <section class="sec">
    <h2>Actions <span class="muted">({doneCount}/{actions.length} done)</span></h2>

    <div class="chips">
      {#each owners as name, i (i)}
        <button class="chip" aria-pressed={owner === name} onclick={() => (owner = name)}>
          {name}
        </button>
      {/each}
      <CopyButton text={() => actionsMarkdown(shown)} label="Copy markdown" />
      <CopyButton text={() => actionsCsv(shown)} label="Copy CSV" />
    </div>

    <div class="scroll">
      <table>
        <thead>
          <tr>
            <th></th>
            <th>Action</th>
            <th>Owner</th>
            <th>Due</th>
            <th>Said at</th>
          </tr>
        </thead>
        <tbody>
          <!-- Two identities on purpose: the row is keyed by the action itself, because an
               extract can repeat an id. `id` is stored, so it has to stay the same across
               rebuilds of one meeting. Don't collapse them. -->
          {#each shown as action (action)}
            {@const id = tickId(action)}
            <tr>
              <td>
                <input
                  type="checkbox"
                  checked={done.has(id)}
                  onchange={() => toggle(id)}
                  aria-label="Mark done"
                />
              </td>
              <td>
                <button
                  class="linkish {done.has(id) ? 'done' : ''}"
                  onclick={() => (openRow = openRow === action ? null : action)}
                >
                  {action.action}
                </button>
                <span class="row">
                  {#if action.priority && action.priority !== 'normal'}
                    <span class="lbl sev-{action.priority}">{action.priority}</span>
                  {/if}
                  {#if action.status && action.status !== 'new'}
                    <span class="lbl">{action.status}</span>
                  {/if}
                  {#if action.confidence === 'low'}
                    <span class="lbl sev-warning">unsure</span>
                  {/if}
                </span>
                {#if openRow === action}
                  <div class="detail">
                    {#if action.quote}<div class="muted">“{action.quote}”</div>{/if}
                    {#if action.blocked_by}<div>Blocked by: {action.blocked_by}</div>{/if}
                    {#if action.assignee_confidence}
                      <div class="muted">owner confidence: {action.assignee_confidence}</div>
                    {/if}
                  </div>
                {/if}
              </td>
              <td>
                {action.assignee || '—'}
                {#if unsureOwner(action)}<span class="lbl sev-warning">unsure</span>{/if}
              </td>
              <td>
                {action.due || action.due_raw || '—'}
                {#if action.due && action.due_raw}<div class="muted">“{action.due_raw}”</div>{/if}
              </td>
              <td><Cue t={action.t} /></td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  </section>
{/if}

<style>
  .linkish {
    background: none;
    border: none;
    padding: 0;
    text-align: left;
    cursor: pointer;
    font-weight: 550;
  }
  .linkish:hover { color: var(--accent); }
  .detail {
    margin-top: 0.25rem;
    padding-left: 0.625rem;
    border-left: 2px solid var(--grid);
    font-size: 0.8125rem;
  }
</style>
