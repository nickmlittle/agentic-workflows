// All that a yes covers, for a plan, a piece of work and a set of ticket changes. Nothing here is folded or cut off, as
// the yes comes after it. `says.answersHere` says when this is all of it. Text from agents and tickets only ever goes in
// as text.

import { bullets, h, prose } from '../kit.js';
import { many } from '../rules.js';
import { labelOf, reviewsOf, takesUp, whoLine } from '../work-rules.js';
import { arrivals, moving, there } from './moves.js';
import * as says from './now-rules.js';

const rowsOf = (content) => [...content.agreed, ...content.tickets, ...content.open].map((one) => one.id);

/** The plans as the page gets its data: their rows aren't new. A plan that's made later has only new ones. */
export function alreadyThere(plans) {
  for (const one of plans) there(`plan:${one.id}`, rowsOf(one.content));
}

export function plan(it, ctx) {
  const about = it.about || it.content;
  const open = new Map(about.open.map((one) => [one.id, one.what]));
  const added = about.new || [];
  const some = added.length < about.agreed.length + about.tickets.length + about.open.length;
  const note = (one, more) => {
    const from = one.chat !== it.conversation && ctx.kept.conversations.get(one.chat)?.title;
    const words = [...more, some && added.includes(one.id) && 'just added', from && `from “${from}”`].filter(Boolean).join(' · ');
    return words && h('span', { class: 'muted note' }, h('span', { class: 'unseen' }, ' · '), words);
  };
  const id = it.id || about.plan; // the plan's row has the one, and a question about it the other
  const since = arrivals(`plan:${id}`, rowsOf(about), Date.now(), true);
  const part = (title, list, words, more = () => [], kind = 'agreed') => list.length > 0 && [h('h3', {}, title), h('ul', { class: `points ${kind}` }, list.map((one) => moving(h('li', { 'data-row': `${id}:${one.id}` }, words(one, note(one, more(one)))), 'just', since(one.id))))];
  const waits = (one) => (one.waits || []).filter((id) => open.has(id)).map((id) => `waits for: ${open.get(id)}`);
  return [
    about.outcome && [h('h3', {}, 'Outcome'), h('p', { class: 'outcome' }, about.outcome)],
    part('Agreed', about.agreed, (one, said) => [one.what, said]),
    part(many(about.tickets.length, 'ticket'), about.tickets, (one, said) => [one.title, said, one.why && h('span', { class: 'text' }, `Why it's added: ${one.why}`), one.text && h('span', { class: 'text' }, one.text)],
      (one) => [!one.ticket ? `new ${one.type || 'ticket'}` : one.text ? `#${one.ticket}` : `#${one.ticket}, from the backlog`, one.costs_money && 'costs money', one.cant_be_undone && 'can\'t be undone', ...waits(one)].filter(Boolean), 'tickets'),
    part('Still open', about.open, (one, said) => [one.what, said]),
    about.hours > 0 && h('p', { class: 'muted' }, `About ${many(about.hours, 'hour')}.`, about.tickets.some((one) => waits(one).length) && ' What waits starts once you\'ve decided it.'),
    about.epic && h('p', { class: 'muted' }, `Its epic is #${about.epic}.`),
    about.elsewhere && h('p', { class: 'muted' }, 'Its epic says it\'s in progress, though not from here. Look that nobody else is at it.'),
  ];
}

const section = (title, ...inside) => [h('h3', {}, title), ...inside];
const STAGES = { everyday: 'review, fix', risky: 'review, fix, and only if needed a second review and final fixes' };

/** Work that's built without a design. `tools` is what /api/tools says. */
function work(w, ctx) {
  const { agreed, workflow } = w.about;
  const there = takesUp(w.about);
  const rows = says.doing(w.about);
  const free = [...new Set(rows.map((row) => row.tool))].map((tool) => ctx.tools.find((one) => one.name === tool)).filter((one) => one?.not_held);
  return [
    w.ticket && h('p', { class: 'muted' }, `Ticket #${w.ticket}`), // two can have the same title
    agreed.changed && section('Changed since you were last asked', prose(agreed.changed)),
    agreed.designs === 'none' && h('p', { class: 'muted' }, 'Built without a design. The lead says that it isn\'t for any of those there are.'),
    section('What you\'ll have', prose(agreed.what || '')),
    section('It\'s right when', bullets(agreed.right || [])),
    agreed.know && section('Worth knowing', prose(agreed.know)),
    agreed.not?.length > 0 && section('Not in it', bullets(agreed.not)),
    !agreed.checks && h('p', { class: 'bad' }, 'This project has no checks, so ae can\'t check the work itself. Only the reviewers look at it.'),
    section('Who does it',
      h('p', {}, whoLine(workflow, agreed)),
      h('ul', { class: 'points' }, rows.map((row) => h('li', {}, `${row.label}: ${labelOf(row)}`))),
      h('p', { class: 'muted' }, `The stages: ${there ? '' : 'build, '}${STAGES[agreed.level] || 'first review, fix, second review, final fixes'}, done.`),
      h('p', { class: 'muted' }, reviewsOf(agreed)),
      h('p', { class: 'muted' }, 'They may use the network.'),
      free.map((one) => h('p', {}, `On this laptop, ae can't hold ${one.label} inside its folder. It's told to stay there, but nothing stops it.`))),
    section('Where it goes',
      h('p', {}, there ? ['On a branch of its own, which begins at the last commit of ', h('code', {}, agreed.branch.name), ' that you see above'] : 'Built on a branch of its own', `. It goes into ${agreed.into} ${agreed.lands === 'github' ? 'on GitHub' : 'on this laptop'}, and only after your yes.`),
      agreed.repo && h('p', { class: 'muted' }, `In the folder ${agreed.repo}.`)),
    agreed.setup && section('What gets a fresh copy ready', h('pre', {}, agreed.setup)),
    agreed.checks && section('What ae checks itself', h('pre', {}, agreed.checks), h('p', { class: 'muted' }, 'After everything that\'s built or fixed.'), agreed.leaves_out && h('p', {}, `They leave something out: ${agreed.leaves_out}`)),
    h('p', { class: 'muted' }, 'Once it\'s built it\'s merged by itself if all is fine.'),
  ];
}

/** A set of ticket changes, each with a tick. `on` are the ids that are ticked. */
function tickets(w, on, turn) {
  const { name, why, changes } = w.about;
  const designs = (row) => row.designs && h('p', { class: 'muted' }, row.designs === 'none' ? `Not for the designs there are: ${(row.beside || []).map((one) => `“${one}”`).join(', ')}.` : `For the designs “${row.designs}”.`);
  return [
    h('p', {}, h('b', {}, `${name}: ${many(changes.length, 'ticket change')}`)),
    why && h('p', {}, why),
    h('ul', { class: 'points' }, changes.map((row) => h('li', {},
      h('label', { class: 'tick' }, h('input', { type: 'checkbox', 'data-f': `${w.decision}:tick:${row.id}`, checked: on.has(row.id), onchange: () => turn(row.id) }), h('span', {}, h('b', {}, row.what), ` ${row.title}`)),
      row.why && h('p', {}, row.why),
      designs(row),
      h('dl', {}, h('dt', {}, 'Now'), h('dd', {}, row.now), h('dt', {}, 'Then'), h('dd', {}, row.then))))),
    h('p', { class: 'muted' }, 'Only what you tick is made.'),
  ];
}

/** `ticks` is for a set of changes: which are ticked, and what turns one. */
export function covered(w, ctx, ticks) {
  const inside = w.kind === 'plan' ? plan({ about: w.about, conversation: w.conversation }, ctx) : w.kind === 'work' ? work(w, ctx) : w.kind === 'tickets' ? tickets(w, ticks.on, ticks.turn) : null;
  return inside && h('div', { class: 'covered' }, inside);
}
