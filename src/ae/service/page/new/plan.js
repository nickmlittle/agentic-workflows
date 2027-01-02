// The pane beside a chat: what's being agreed, or how the building of it goes, with the plan's question pinned at the
// bottom. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { h } from '../kit.js';
import { plan as agreed } from './covered.js';
import { chevron } from './moves.js';
import * as says from './now-rules.js';
import * as asking from './ask.js';

/** The heading's words while it's built: the phase, how far, and what was added. The number that's done stands out. */
function counted(stream) {
  const [phase, , added] = says.line({ ...stream, left: null });
  return [phase.replace(/^./, (first) => first.toUpperCase()), ', ', h('b', {}, String(stream.done)), ` of ${stream.total}`, added && `, ${added}`];
}

/** `it` has the plan's row, the stream as `now` gives it, the plans waiting here with the one of them that's `shown`,
 *  and which answers go with it. Only the plan that's on the screen has its buttons. `streams` has the stream's other
 *  open questions and which answers go with those, and `here` is the chat beside. */
export function pane({ plan, stream, waits, shown, mine, streams = null, here = '' }, ctx) {
  // There's a stream here only if it has a row: one still in planning has it once its work is under way.
  const building = Boolean(stream), unagreed = stream?.state === 'planned';
  const others = waits.filter((w) => w !== shown);
  const paused = stream?.state === 'paused';
  return [
    h('header', {},
      h('h2', { class: building ? 'counted' : null }, building ? counted(stream) : shown ? 'The plan so far' : 'The plan'),
      building && !paused && stream.left != null && h('span', { class: 'timeleft' }, says.left(stream.left)),
      building && ['under way', 'paused'].includes(stream.state) && !ctx.down && h('button', { type: 'button', class: 'underlined', 'data-f': 'planpause', onclick: () => ctx.tell(() => api.post(paused ? 'resume' : 'pause', { stream: stream.id })) }, paused ? 'Continue' : 'Pause'),
      building && !ctx.down && says.finishing(stream) && h('button', { type: 'button', class: 'underlined', 'data-f': 'planstopnow', onclick: () => ctx.tell(() => api.post('pause', { stream: stream.id, now: true })) }, 'Stop now'),
      h('button', { type: 'button', class: 'underlined shut', 'data-f': 'planshut', onclick: ctx.shut }, 'Close')),
    h('div', { class: 'planned', 'data-f': `planned:${here}:${shown?.about.plan || plan?.id}` },
      // What's asked about is what's shown, also while what was agreed before is being built.
      shown ? [agreed({ about: shown.about, conversation: shown.conversation }, ctx), building && ctx.building(stream)]
        : unagreed ? [ctx.building(stream), plan && agreed(plan, ctx)]
        : building ? [ctx.building(stream), plan && h('details', {}, h('summary', {}, 'What was agreed', chevron(false)), agreed(plan, ctx))]
        : plan ? agreed(plan, ctx) : h('p', { class: 'muted' }, 'Nothing is agreed yet.'),
      others.map((w) => h('p', { class: 'muted' }, `Another plan waits: ${w.about.outcome || w.question} `, h('button', { type: 'button', class: 'underlined', 'data-f': `pick:${w.decision}`, onclick: () => ctx.pick(w.decision) }, 'Show')))),
    // Also with nothing left to ask: an answer that was just pressed keeps its Undo here. An empty one takes no room.
    // The questions come first, and starting the plan after them.
    h('div', { class: 'pinned', 'data-f': `pinned:${here}` },
      // With all that their yes covers, as they're not the plan that's on the screen.
      streams && asking.cards(streams.waits, streams.said, { ...ctx, here }),
      asking.cards(shown ? [shown] : [], mine, { ...ctx, full: true })),
  ];
}
