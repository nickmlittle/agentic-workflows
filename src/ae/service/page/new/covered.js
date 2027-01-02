// All that a yes covers, for a plan, a piece of work and a set of ticket changes. Nothing here is folded or cut off, as
// the yes comes after it. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { bullets, h, prose } from '../kit.js';
import { many } from '../rules.js';
import { labelOf, reviewsOf, takesUp, toolName, whoLine } from '../work-rules.js';
import { arrivals, there } from './moves.js';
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
  const part = (title, list, words, more = () => [], kind = 'agreed') => list.length > 0 && [h('h3', {}, title), h('ul', { class: `points ${kind}` }, list.map((one) => row(one, words(one, note(one, more(one))))))];
  // A row that was just added is lit up, from as far along as it is (`moves.js`).
  const row = (one, inside) => {
    const added = since(one.id), lit = added !== null;
    return h('li', { 'data-row': `${id}:${one.id}`, 'data-f': `row:${id}:${one.id}`, class: lit ? 'just' : null, 'data-since': lit ? Date.now() - added : null }, inside);
  };
  const waits = (one) => (one.waits || []).filter((id) => open.has(id)).map((id) => `waits for: ${open.get(id)}`);
  return [
    about.outcome && [h('h3', {}, 'Outcome'), h('p', { class: 'outcome' }, about.outcome)],
    part('Agreed', about.agreed, (one, said) => [one.what, said]),
    part(many(about.tickets.length, 'ticket'), about.tickets, (one, said) => [one.title, said, one.why && h('span', { class: 'text' }, `Why it's added: ${one.why}`), (one.text || one.as_written) && h('div', { class: 'text' }, prose(one.text || one.as_written, { headings: true }))],
      (one) => [!one.ticket ? `new ${one.type || 'ticket'}` : one.text ? `#${one.ticket}` : `#${one.ticket}, from the backlog`, one.costs_money && 'costs money', one.cant_be_undone && 'can\'t be undone', ...waits(one)].filter(Boolean), 'tickets'),
    part('Still open', about.open, (one, said) => [one.what, said]),
    about.hours > 0 && h('p', { class: 'muted' }, `About ${many(about.hours, 'hour')}.`, about.tickets.some((one) => waits(one).length) && ' What waits starts once you\'ve decided it.'),
    about.epic && h('p', { class: 'muted' }, `Its epic is #${about.epic}.`),
    about.elsewhere && h('p', { class: 'muted' }, 'Its epic says it\'s in progress, though not from here. Look that nobody else is at it.'),
  ];
}

const section = (title, ...inside) => [h('h3', {}, title), ...inside];
const STAGES = { everyday: 'review, fix', risky: 'review, fix, and only if needed a second review and final fixes' };

/** Who does each part, each with a choice of AI tool and model. `tools` is what /api/tools says. */
function who(w, rows, ctx) {
  const tools = ctx.tools, gone = (name) => !tools.some((one) => one.name === name && one.there);
  const value = (tool, model) => `${tool}|${model || 'auto'}`;
  return h('ul', { class: 'who' }, rows.map((row) => {
    const own = value(row.tool, row.model), all = new Map([[own, row]]);
    for (const tool of tools) for (const model of tool.models?.length ? tool.models : ['auto']) if (!all.has(value(tool.name, model))) all.set(value(tool.name, model), { tool: tool.name, model });
    const at = (key) => tools.findIndex((one) => one.name === key.split('|')[0]);
    // A list keeps what was picked until ae says otherwise, so one that ae wouldn't take is put back.
    const use = async (e) => { const list = e.target, [tool, model] = list.value.split('|'); if (!await ctx.tell(() => api.post('use', { task: w.task, role: row.role, tool, model }))) list.value = own; };
    const missing = tools.length > 0 && gone(row.tool);
    return h('li', {}, h('b', {}, row.label),
      // A phone (`away`) reads who does it. It's changed on the Mac.
      ctx.away ? h('span', {}, labelOf(row)) : h('select', { 'data-f': `${w.decision}:who:${row.role}`, 'aria-label': row.label, disabled: ctx.down, onchange: use }, [...all].sort(([a], [b]) => at(a) - at(b))
        .map(([key, one]) => h('option', { value: key, selected: key === own, disabled: tools.length > 0 && gone(one.tool) }, tools.length && gone(one.tool) ? `${toolName(one.tool)} (not on this laptop)` : labelOf(one)))),
      h('span', { class: missing ? 'bad' : 'muted' }, missing ? `${toolName(row.tool)} isn't on this laptop. Choose another.` : row.words));
  }));
}

/** Work that's built without a design. */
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
      who(w, rows, ctx),
      h('p', { class: 'muted' }, `The stages: ${there ? '' : 'build, '}${STAGES[agreed.level] || 'first review, fix, second review, final fixes'}, done.`),
      h('p', { class: 'muted' }, reviewsOf(agreed)),
      h('p', { class: 'muted' }, 'They may use the network.'),
      free.map((one) => h('p', {}, `On this laptop, ae can't hold ${one.label} inside its folder. It's told to stay there, but nothing stops it.`))),
    section('Where it goes',
      h('p', {}, there ? ['On a branch of its own, which begins at the last commit of ', h('code', {}, agreed.branch.name), ' that you see above'] : 'Built on a branch of its own', `. It's merged into ${agreed.into} ${agreed.lands === 'github' ? 'on GitHub' : 'on this laptop'} by itself if all is fine. Otherwise you're asked.`),
      agreed.repo && h('p', { class: 'muted' }, `In the folder ${agreed.repo}.`)),
    agreed.setup && section('What gets a fresh copy ready', h('pre', {}, agreed.setup)),
    agreed.checks && section('What ae checks itself', h('pre', {}, agreed.checks), h('p', { class: 'muted' }, 'After everything that\'s built or fixed.'), agreed.leaves_out && h('p', {}, `They leave something out: ${agreed.leaves_out}`)),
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
