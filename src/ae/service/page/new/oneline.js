// The card under the lead's line where fixes wait a moment before they start: what's in it, the way to stop it, and
// what came of it. ae keeps the time itself; the page only shows it, and says when the owner is writing.

import * as api from '../api.js';
import { drafts, h } from '../kit.js';
import * as says from './chat-rules.js';

const told = new Map(); // held start -> when ae was last told that they're writing
const AGAIN = 2000; // ms

/** `ctx` is the page's: `kept`, `now`, `down`, `tell`, and `row`, an agent at work as a row of Now. */
export function card(id, ctx) {
  const held = ctx.kept.held_starts.get(id);
  if (!held) return [];
  const post = (what, given) => () => ctx.tell(() => api.post(what, { held: id, ...given }));
  const press = (f, run, cls, words) => h('button', { type: 'button', 'data-f': `${f}:${id}`, class: cls, onclick: run }, words);
  const shown = says.heldCard(held, Date.now() / 1000, Boolean(drafts[held.conversation]?.trim()));
  if (held.state === 'held') {
    return h('div', { class: 'held2' },
      h('ul', {}, shown.parts.map((part, n) => h('li', { class: part.out ? 'out' : null },
        h('span', {}, part.title, ' ', h('small', {}, part.kind)),
        !ctx.down && shown.parts.length > 1 && press(`leave${n}`, post('leave_out', { part: n, out: !part.out }), 'underlined', part.out ? 'Put back' : 'Leave out')))),
      h('div', { class: 'acts' },
        !ctx.down && press('drop', post('dont_start'), 'btn', 'Don\'t start'),
        !ctx.down && press('startnow', post('start_now'), 'btn quiet', 'Start now'),
        h('span', { class: 'quietline count', 'data-held': id }, shown.count)));
  }
  const rows = shown.started.map((part) => {
    const flight = part.task && !part.problem && ctx.now && says.flightOf(ctx.now, part.task);
    if (flight) return ctx.row(says.agent(flight)); // as it stands on Now, while it's at work
    return h('li', {}, part.task
      ? h('a', { class: 'underlined', href: `#work/${encodeURIComponent(part.task)}`, 'data-f': `held:${part.task}` }, part.title)
      : h('span', {}, part.title),
    part.problem && h('span', { class: 'quietline bad' }, ` · ${part.problem}`));
  });
  return [
    shown.words && h('p', { class: 'quietline' }, shown.words, shown.again && !ctx.down && [' ', press('after', post('start_now'), 'underlined', 'Start it after all')]),
    rows.length > 0 && h('ul', { class: 'heldrows' }, rows),
  ];
}

/** Once a second: the countdown moves, and while they're writing ae is told, so that it waits. */
export function tick(kept, down) {
  for (const held of kept.held_starts.values()) {
    if (held.state !== 'held') { told.delete(held.id); continue; }
    const writing = Boolean(drafts[held.conversation]?.trim());
    const count = document.querySelector(`[data-held="${CSS.escape(held.id)}"]`);
    // Its words are changed where they are, as React holds that text and writes to it again.
    const words = says.heldCard(held, Date.now() / 1000, writing).count;
    if (count?.firstChild && count.firstChild.nodeValue !== undefined) count.firstChild.nodeValue = words; else if (count) count.textContent = words;
    if (writing && !down && Date.now() - (told.get(held.id) || 0) >= AGAIN) {
      told.set(held.id, Date.now());
      api.post('typing', { held: held.id }).catch(() => {});
    }
  }
}
