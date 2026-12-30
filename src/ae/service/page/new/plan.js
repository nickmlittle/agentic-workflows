// The pane beside a chat: what's being agreed, or how the building of it goes, with the plan's question pinned at the
// bottom. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { h } from '../kit.js';
import { plan as agreed } from './covered.js';
import * as says from './now-rules.js';
import * as asking from './ask.js';

/** `it` has the plan's row, the stream as `now` gives it, the plans waiting here with the one of them that's `shown`,
 *  and which answers go with it. Only the plan that's on the screen has its buttons. */
export function pane({ plan, stream, waits, shown, mine }, ctx) {
  const building = stream && stream.state !== 'planned';
  const others = waits.filter((w) => w !== shown);
  const count = building && says.line(stream);
  const paused = stream?.state === 'paused';
  return [
    h('header', {},
      h('h2', {}, building ? count.join(', ').replace(/^./, (first) => first.toUpperCase()) : 'The plan'),
      building && ['under way', 'paused'].includes(stream.state) && !ctx.down && h('button', { type: 'button', class: 'underlined', 'data-f': 'planpause', onclick: () => ctx.tell(() => api.post(paused ? 'resume' : 'pause', { stream: stream.id })) }, paused ? 'Continue' : 'Pause'),
      building && !ctx.down && says.finishing(stream) && h('button', { type: 'button', class: 'underlined', 'data-f': 'planstopnow', onclick: () => ctx.tell(() => api.post('pause', { stream: stream.id, now: true })) }, 'Stop now'),
      h('button', { type: 'button', class: 'underlined shut', 'data-f': 'planshut', onclick: ctx.shut }, 'Close')),
    h('div', { class: 'planned' },
      // What's asked about is what's shown, also while what was agreed before is being built.
      shown ? [agreed({ about: shown.about, conversation: shown.conversation }, ctx), building && ctx.building(stream)]
        : building ? [ctx.building(stream), plan && h('details', {}, h('summary', {}, 'What was agreed'), agreed(plan, ctx))]
          : plan ? agreed(plan, ctx) : h('p', { class: 'muted' }, 'Nothing is agreed yet.'),
      others.map((w) => h('p', { class: 'muted' }, `Another plan waits: ${w.about.outcome || w.question} `, h('button', { type: 'button', class: 'underlined', 'data-f': `pick:${w.decision}`, onclick: () => ctx.pick(w.decision) }, 'Show')))),
    // Also with nothing left to ask: an answer that was just pressed keeps its Undo here. An empty one takes no room.
    h('div', { class: 'pinned' }, asking.cards(shown ? [shown] : [], mine, { ...ctx, full: true })),
  ];
}
