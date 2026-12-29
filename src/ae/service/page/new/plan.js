// The pane beside a chat: what's being agreed, or how the building of it goes, with the plan's question pinned at the
// bottom. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { h } from '../kit.js';
import { many } from '../rules.js';
import * as says from './now-rules.js';
import * as asking from './ask.js';

function agreed(plan, ctx) {
  const about = plan.about || plan.content;
  const open = new Map(about.open.map((one) => [one.id, one.what]));
  const added = about.new || [];
  const some = added.length < about.agreed.length + about.tickets.length + about.open.length;
  const note = (one, more) => {
    const from = one.chat !== plan.conversation && ctx.kept.conversations.get(one.chat)?.title;
    const words = [...more, some && added.includes(one.id) && 'just added', from && `from “${from}”`].filter(Boolean).join(' · ');
    return words && h('span', { class: 'muted' }, ` · ${words}`);
  };
  const part = (title, list, words, more = () => []) => list.length > 0 && [h('h3', {}, title), h('ul', { class: 'points' }, list.map((one) => h('li', {}, words(one, note(one, more(one))))))];
  const waits = (one) => (one.waits || []).filter((id) => open.has(id)).map((id) => `waits for: ${open.get(id)}`);
  return [
    about.outcome && h('p', { class: 'outcome' }, about.outcome),
    part('Agreed', about.agreed, (one, said) => [one.what, said]),
    part(many(about.tickets.length, 'ticket'), about.tickets, (one, said) => [one.title, said, one.text && h('span', { class: 'text' }, one.text)],
      (one) => [!one.ticket ? 'new' : one.text ? `#${one.ticket}` : `#${one.ticket}, from the backlog`, ...waits(one)]),
    part('Still open', about.open, (one, said) => [one.what, said]),
    about.hours > 0 && h('p', { class: 'muted' }, `About ${many(about.hours, 'hour')}.`, about.tickets.some((one) => waits(one).length) && ' What waits starts once you\'ve decided it.'),
    about.elsewhere && h('p', { class: 'muted' }, 'Its epic says it\'s in progress, though not from here. Look that nobody else is at it.'),
  ];
}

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
    (shown || waits.length > 0) && h('div', { class: 'pinned' }, asking.cards(shown ? [shown] : [], mine, { ...ctx, full: true })),
  ];
}
