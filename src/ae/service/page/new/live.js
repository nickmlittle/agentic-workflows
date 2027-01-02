// Plan and backlog of one project: one list, most wanted first, with builds cut from the top. As drawn in
// docs/drawings/393-live-plan/v4.html. ae keeps where each ticket stands, and each change is a request that answers with
// the whole list anew. Text from tickets only ever goes in as text.

import * as api from '../api.js';
import { clock, h, redraw, say } from '../kit.js';
import * as says from './live-rules.js';
import { talk } from './lead-chat.js';
import { talk as talkOf } from './now-rules.js';
import { tryIt } from './design.js';
import { chevron } from './moves.js';

const STALE = 30000; // ms after which the list is read again while it's on the screen
const SOON = 3000; // and while the lead is at a build
const lists = new Map(); // project -> when it was asked for, and the answer
// What's open, picked or being typed on the screen. It isn't kept.
const fresh = () => ({ open: '', menu: '', edit: null, picked: new Set(), selecting: false, picking: null, panel: null, shown: '', receipt: null, dropped: false, answering: null, words: '', jumped: -1 });
let ui = fresh();
const jots = new Map(); // project -> what's half typed, and its label
let on = '', busy = false, ctx = null, again = 0;
let choosing = false; // a phone's choice of project is up

export const address = (project) => `#plan/${encodeURIComponent(project)}`;

const draw = () => ctx.draw();
const answer = () => lists.get(on)?.answer || null;

async function read(project) {
  lists.set(project, { ...lists.get(project), asked: Date.now() });
  try {
    const given = await api.get('live', { project });
    // What a press has answered since is newer than this.
    if (lists.get(project).asked !== -1) lists.set(project, { asked: Date.now(), answer: given });
  } catch (error) {
    if (!(error instanceof api.Down)) lists.set(project, { asked: Date.now(), answer: { ...(lists.get(project).answer || { builds: null }), problem: error.message } });
  }
  draw();
}

/** Read again the next time it's drawn. */
export function stale(project) {
  const had = lists.get(project);
  if (had) lists.set(project, { ...had, asked: 0 });
}

/** Leaving the screen closes what was open on it. */
export function leave() { choosing = false; ui = fresh(); on = ''; clearTimeout(again); again = 0; }

/* ---- picking a project on a phone ---- */

export const picking = () => choosing;

function shutPicker() {
  choosing = false;
  draw();
  byFocus('pick')?.focus();
}

export function projects(context, project, dot) {
  if (!choosing) return [];
  return [h('button', { type: 'button', class: 'scrim', 'data-f': 'scrim', onclick: shutPicker }, h('span', { class: 'unseen' }, 'Close')),
    h('div', { class: 'sheet projects', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Which project' },
      [...context.kept.projects.values()].map((p) => h('a', { class: `row${p.id === project ? ' on' : ''}`, href: address(p.id), 'data-f': `pick:${p.id}`, 'aria-current': p.id === project ? 'true' : null, onclick: () => { choosing = false; draw(); } },
        h('span', { class: 'name' }, p.name), dot(p.id))))];
}

/** A change, which goes in at once. Whether it did. */
async function send(name, body) {
  if (busy) return false;
  busy = true;
  const project = on;
  let done = false;
  try {
    const given = await api.post(name, { project, ...body });
    lists.set(project, { asked: Date.now(), answer: given });
    ui.receipt = { words: given.said, press: name === 'live_undo' ? '' : given.undo?.press, joined: name === 'live_move' ? body.to : '' };
    done = true;
  } catch (error) {
    // An Undo that failed can be pressed again.
    ui.receipt = { words: error instanceof api.Down ? 'ae isn\'t running. Nothing changed.' : error.message, bad: true, press: name === 'live_undo' ? body.press : '' };
    stale(project); // it may have gone on elsewhere
  }
  busy = false;
  say(ui.receipt.words);
  draw();
  return done;
}

async function move(tickets, to, where = {}) {
  ui.menu = '';
  if (await send('live_move', { tickets, to, ...where })) { ui.open = ''; ui.picked.clear(); draw(); }
}

/* ---- finding ---- */

const running = () => answer().running || [];
const lists_ = () => [...running().map((b) => [b.id, b.tickets]), ...answer().builds.map((b) => [b.id, b.tickets]), ['backlog', answer().backlog]];
/** Every build that a ticket can be put in. */
const targets = () => [...running(), ...answer().builds];
const where = (id) => lists_().find(([, tickets]) => tickets.some((t) => t.id === id))?.[0];
const listOf = (key) => lists_().find(([one]) => one === key)?.[1] || [];

/** Before the one above, or before the one after the one below. */
function step(id, by) {
  const key = where(id), list = listOf(key), at = list.findIndex((t) => t.id === id), to = at + by;
  if (to < 0 || to >= list.length) return;
  const before = list[by < 0 ? to : to + 1]?.id;
  move([id], key, before ? { before } : {});
}

/* ---- small parts ---- */

const btn = (words, f, run, cls = '', more = {}) => h('button', { type: 'button', class: `btn ${cls}`, 'data-f': f, onclick: run, ...more }, words);
const link = (words, f, run) => h('button', { type: 'button', class: 'underlined', 'data-f': f, onclick: run }, words);

function menu(key, label, items, words) {
  const list = items.filter(Boolean), open = ui.menu === key;
  if (!list.length) return null;
  return h('span', { class: 'lp-menu' },
    h('button', { type: 'button', class: words ? 'btn' : 'btn quiet lp-dots', 'aria-label': label, 'aria-haspopup': 'true', 'aria-expanded': String(open), 'data-f': key, onclick: () => { ui.menu = open ? '' : key; draw(); } }, words || '⋯'),
    open && h('span', { class: 'lp-drop', role: 'group', 'aria-label': label }, list.map(([name, run, f]) => h('button', { type: 'button', 'data-f': f, onclick: () => { ui.menu = ''; run(); draw(); } }, name))));
}

const DRAWN = { merged: 'M2 6.5l3 3 5-6', building: 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5', paused: 'M4 2v8M8 2v8' };

/** The mark before a ticket: a ring for what hasn't started, and else how far it got. */
function mark(state) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', '0 0 12 12'); svg.setAttribute('class', 'lp-mark'); svg.setAttribute('aria-hidden', 'true');
  const shape = document.createElementNS(NS, DRAWN[state] ? 'path' : 'circle');
  for (const [name, value] of Object.entries({ ...(DRAWN[state] ? { d: DRAWN[state] } : { cx: 6, cy: 6, r: 4 }), fill: 'none', stroke: 'currentColor', 'stroke-width': 1.5, 'stroke-linecap': 'round' })) shape.setAttribute(name, value);
  svg.append(shape);
  return svg;
}

function field(into, name, more = {}) {
  const box = h(more.rows ? 'textarea' : 'input', { class: 'lp-field', 'data-f': `edit:${name}`, ...(!more.rows && { type: 'text', autocomplete: 'off' }), ...more, oninput: () => { into[name] = redraw.live(box).value; } });
  box.value = into[name];
  return box;
}

const drag = (id) => (e) => { e.dataTransfer.setData('text/plain', `ticket:${id}`); e.dataTransfer.effectAllowed = 'move'; };
const dragged = (e) => { const [what, id] = String(e.dataTransfer.getData('text/plain')).split(':'); return what === 'ticket' ? id : ''; };

/* ---- a ticket ---- */

function row(t, key) {
  const build = key === 'backlog' ? null : answer().builds.find((b) => b.id === key), open = ui.open === t.id;
  const places = [...targets().map((b) => [b.name, () => move([t.id], b.id), `add:${t.id}:${b.id}`]), ['A new build', () => move([t.id], 'new'), `add:${t.id}:new`]];
  const quick = !build && !ui.selecting && h('span', { class: 'lp-hover' }, targets().length
    ? menu(`add:${t.id}`, `Add ${t.title} to a build`, places, 'Add to…')
    : btn('Start a build', `start:${t.id}`, () => move([t.id], 'new')));
  const picked = (yes) => { if (yes) ui.picked.add(t.id); else ui.picked.delete(t.id); draw(); };
  const el = h('li', { class: `lp-row${open ? ' open' : ''}`, 'data-ticket': t.id },
    h('div', { class: 'lp-line', draggable: 'true', ondragstart: drag(t.id),
      ondragover: (e) => { e.preventDefault(); redraw.live(el).classList.add('drop-here'); }, ondragleave: () => redraw.live(el).classList.remove('drop-here'),
      ondrop: (e) => { e.preventDefault(); e.stopPropagation(); const from = dragged(e); if (from && from !== t.id) move([from], key, { before: t.id }); } },
      h('span', { class: 'lp-grip', 'aria-hidden': 'true' }, '⠿'),
      ui.selecting && h('label', { class: 'lp-pick' }, selectBox(t)),
      h('button', { type: 'button', class: 'lp-name', 'data-f': `t:${t.id}`, 'aria-expanded': String(open),
        onclick: () => { if (ui.selecting) { picked(!ui.picked.has(t.id)); return; } ui.open = open ? '' : t.id; ui.edit = null; ui.menu = ''; draw(); },
        onkeydown: (e) => { if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); step(t.id, e.key === 'ArrowUp' ? -1 : 1); } } },
        mark(), t.title, (t.type || t.stopped) && h('span', { class: 'lp-tag' }, [says.LABELS[t.type], t.stopped && 'stopped part-way'].filter(Boolean).join(' · '))),
      h('span', { class: 'lp-quick' }, t.minutes ? h('span', { class: 'lp-hint lp-time' }, says.duration(t.minutes)) : quick)),
    open && details(t, key, build));
  return el;
}

const editing = (t) => (mode, name, text) => () => { ui.edit = { ticket: t.id, mode, name, text, was: { title: t.title, text: t.text } }; draw(); };

function details(t, key, build) {
  if (ui.edit?.ticket === t.id) return editor(t);
  const list = listOf(key), at = list.findIndex((one) => one.id === t.id), below = build ? list.slice(at).map((one) => one.id) : [];
  const others = targets().filter((b) => b.id !== key);
  const last = build && answer().builds.at(-1) === build;
  const places = [
    ...others.map((b) => [b.name, () => move([t.id], b.id), `to:${b.id}`]),
    build && last && list.length > 1 && ['A follow-up build', () => move([t.id], 'new', { after: key }), 'tonext'],
    !build && ['A new build', () => move([t.id], 'new'), 'tonew'],
    build && ['Backlog', () => move([t.id], 'backlog', { top: true }), 'toback'],
  ];
  const edit = editing(t);
  return h('div', { class: 'lp-more' },
    h('p', {}, t.text || 'No words yet.'),
    t.stopped && h('p', { class: 'lp-hint' }, 'Stopped part-way. The half-built code is kept. For now, building it again starts afresh.'),
    h('div', { class: 'lp-acts' },
      btn('Edit', `editw:${t.id}`, edit('edit', t.title, t.text)),
      menu(`v:${t.id}`, `Move ${t.title}`, places, build ? 'Move' : 'Add to'),
      menu(`m:${t.id}`, `More for ${t.title}`, [
        at > 0 && ['Move to top', () => move([t.id], key, { top: true }), 'top'],
        at > 0 && ['Move up', () => step(t.id, -1), 'up'],
        at < list.length - 1 && ['Move down', () => step(t.id, 1), 'down'],
        ['Split in two', edit('split', `${t.title}: first part`, `${t.title}: the rest`), 'split'],
        build && at > 0 && below.length > 1 && [`Split the build here (${below.length} go on)`, () => move(below, 'new', { after: key }), 'here'],
        ...Object.entries(says.LABELS).filter(([type]) => type !== t.type).map(([type, name]) => [`Label: ${name}`, () => send('live_edit', { ticket: t.id, label: type }), `lb:${type}`]),
        ['Drop', () => send('live_drop', { ticket: t.id }), 'drop'],
      ])));
}

function editor(t) {
  const split = ui.edit.mode === 'split', edit = ui.edit;
  const ok = async (e) => {
    e.preventDefault();
    const name = edit.name.trim(), text = edit.text.trim();
    if (!name || (split && !text)) { ui.receipt = { words: split ? 'Both parts need a title.' : 'A ticket needs a title.', bad: true }; draw(); return; }
    // Only what they changed from what they opened, so that what changed elsewhere meanwhile stays.
    const changed = split ? null : { ...(name !== edit.was.title && { title: name }), ...(text !== edit.was.text.trim() && { text }) };
    if (changed && !Object.keys(changed).length) { ui.edit = null; draw(); return; }
    const done = await send(split ? 'live_split' : 'live_edit', { ticket: t.id, ...(split ? { first: name, second: text } : changed) });
    if (done) { ui.edit = null; draw(); }
  };
  return h('form', { class: 'lp-more', onsubmit: ok },
    h('label', {}, h('span', { class: 'lp-hint' }, split ? 'First part' : 'Title'), field(edit, 'name')),
    h('label', {}, h('span', { class: 'lp-hint' }, split ? 'Second part' : 'What it does'), split ? field(edit, 'text') : field(edit, 'text', { rows: '3' })),
    h('div', { class: 'lp-acts' }, h('button', { type: 'submit', class: 'btn go', 'data-f': 'editok' }, split ? 'Split' : 'Save'),
      btn('Not now', 'editno', () => { ui.edit = null; draw(); }, 'quiet')));
}

const rows = (tickets, key, none) => h('ul', { class: 'lp-rows', 'aria-label': 'Tickets',
  ondragover: (e) => e.preventDefault(), ondrop: (e) => { e.preventDefault(); const from = dragged(e); if (from) move([from], key); } },
tickets.length ? tickets.map((t) => row(t, key)) : h('li', { class: 'lp-empty' }, none));

/* ---- a build ---- */

function cancelPanel(b) {
  const p = ui.panel, n = says.plural(b.tickets.length);
  const choice = (to, words) => {
    const radio = h('input', { type: 'radio', name: 'lp-to', 'data-f': `to:${to}`, onchange: () => { p.to = to; } });
    radio.checked = p.to === to;
    return h('label', {}, radio, words);
  };
  return h('div', { class: 'lp-panel' }, h('h3', {}, `Cancel ${b.name}?`),
    h('p', {}, `Nothing has merged. ${n} not started.`),
    h('div', {}, h('p', { class: 'lp-hint' }, `What's left, ${n}, goes`), choice('backlog', 'to the top of the backlog'), choice('follow', 'into a follow-up build')),
    h('div', { class: 'lp-acts' }, btn('Cancel the build', 'dofinish', async () => { if (await send('live_cancel', { build: b.id, to: p.to })) { ui.panel = null; draw(); } }, 'go'),
      btn('Keep it as it is', 'keepit', () => { ui.panel = null; draw(); }, 'quiet')));
}

function renaming(b) {
  const edit = ui.edit;
  return h('form', { class: 'lp-panel', onsubmit: async (e) => {
    e.preventDefault();
    if (await send('live_rename', { build: b.id, name: edit.name, outcome: edit.outcome })) { ui.edit = null; draw(); }
  } }, field(edit, 'name', { 'aria-label': 'Build\'s name' }), field(edit, 'outcome', { 'aria-label': 'What it delivers', placeholder: 'What it delivers' }),
  h('div', { class: 'lp-acts' }, h('button', { type: 'submit', class: 'btn go', 'data-f': 'renok' }, 'Save'), btn('Not now', 'renno', () => { ui.edit = null; draw(); }, 'quiet')));
}

/** The tick that selects a ticket. */
function selectBox(t) {
  const box = h('input', { type: 'checkbox', 'aria-label': `Select ${t.title}`, 'data-f': `sel:${t.id}`, onchange: () => { if (redraw.live(box).checked) ui.picked.add(t.id); else ui.picked.delete(t.id); draw(); } });
  box.checked = ui.picked.has(t.id);
  return box;
}

/** Several at once, ticked in the backlog. */
function picker(b) {
  const backlog = answer().backlog;
  const look = b.review ? b.review.look : b.look;
  if (!backlog.length || look === 'looking' || look === 'planning') return null;
  if (ui.picking?.build !== b.id) return h('p', { class: 'lp-addmore' }, link('+ Add from the backlog', `pick:${b.id}`, () => { ui.picking = { build: b.id, ids: new Set() }; draw(); }));
  const ids = ui.picking.ids;
  return h('div', { class: 'lp-picker' },
    h('ul', {}, backlog.map((t) => {
      const box = h('input', { type: 'checkbox', 'data-f': `p:${t.id}`, onchange: () => { if (redraw.live(box).checked) ids.add(t.id); else ids.delete(t.id); draw(); } });
      box.checked = ids.has(t.id);
      return h('li', {}, h('label', {}, box, h('span', {}, t.title), t.type && h('span', { class: 'lp-hint' }, says.LABELS[t.type])));
    })),
    h('div', { class: 'lp-acts' }, btn(ids.size ? `Add ${ids.size}` : 'Add', 'pickadd', () => {
      const chosen = backlog.filter((t) => ids.has(t.id)).map((t) => t.id);
      ui.picking = null;
      if (chosen.length) move(chosen, b.id); else draw();
    }, 'go'), btn('Not now', 'pickno', () => { ui.picking = null; draw(); }, 'quiet')));
}

/** The one next step of a build that hasn't started. */
function nextStep(b, index) {
  const first = !index && !answer().running?.length;
  const ask = () => send('live_review', { build: b.id });
  if (b.look === 'ready') return btn('Start building', `start:${b.id}`, () => send('live_start', { build: b.id, once: `${b.id}-${Date.now()}` }), first ? 'yes' : '');
  if (b.look === 'draft') return btn('Ask for review', `review:${b.id}`, ask, 'go');
  if (b.look === 'plan') return btn('Plan it', `plan:${b.id}`, ask, 'yes');
  if (b.look === 'failed') return btn('Try now', `retry:${b.id}`, ask);
  if (b.look === 'question') return btn('Answer', `answer:${b.id}`, () => { ui.answering = b.id; ui.words = ''; draw(); byFocus(`reply:${b.id}`)?.focus(); }, 'yes');
  return null;
}

const byFocus = (f) => document.getElementById('main')?.querySelector(`[data-f="${f}"]`);

function answerBox(b) {
  if (b.look !== 'question' || ui.answering !== b.id) return null;
  const box = h('input', { type: 'text', class: 'lp-field', 'aria-label': 'Your answer', placeholder: 'Your answer', 'data-f': `reply:${b.id}`, autocomplete: 'off', oninput: () => { ui.words = redraw.live(box).value; } });
  box.value = ui.words;
  return h('form', { class: 'lp-jot lp-reply', onsubmit: async (e) => {
    e.preventDefault();
    const words = ui.words.trim();
    if (!words) { redraw.live(box).focus(); return; }
    if (await send('live_answer', { build: b.id, words })) { ui.answering = null; ui.words = ''; draw(); }
  } }, box, h('button', { type: 'submit', class: 'btn', 'data-f': `send:${b.id}` }, 'Send'));
}

function buildView(b, index) {
  const rename = ui.edit?.build === b.id;
  return h('section', { class: 'lp-build', 'aria-label': b.name, 'data-build': b.id },
    h('div', { class: 'lp-head' }, !rename && h('h2', {}, b.name),
      h('span', { class: 'lp-count' }, (b.look === 'question' || b.look === 'plan') && h('span', { class: 'needsdot', 'aria-hidden': 'true' }), ' ', says.status(b, index, clock)),
      h('span', { class: 'lp-acts' }, b.look === 'ready' && !b.redesign && b.design && link('Design', `design:${b.id}`, () => { const set = ctx.kept.design_sets.get(b.design.set); if (set) tryIt(set, b.design.key); }), !b.redesign && nextStep(b, index), menu(`b:${b.id}`, `More for ${b.name}`, [
        ['Rename', () => { ui.edit = { build: b.id, name: b.name, outcome: b.outcome }; }, `ren:${b.id}`],
        changeDesign(b),
        ['Cancel build', () => { ui.panel = { build: b.id, to: 'backlog' }; }, `fin:${b.id}`],
      ]))),
    rename ? renaming(b) : (b.why || b.outcome) && h('p', { class: 'lp-outcome' }, says.reason(b)),
    waitsForDesign(b),
    answerBox(b),
    designPanel(b),
    ui.panel?.build === b.id && !ui.panel.design && cancelPanel(b),
    rows(b.tickets, b.id, 'No tickets.'), picker(b));
}

/* ---- the design, and the outcome ---- */

const WAITS = 'The design is being changed. This build waits for your sign-off.';
const openChat = (chat, key) => link('Open its chat', key, () => { location.hash = talkOf(chat); });
const waitsForDesign = (b) => b.redesign && h('p', { class: 'lp-hint' }, WAITS, ' ', openChat(b.design_chat, `signat:${b.id}`));
const changeDesign = (b) => b.redraw && !b.redesign && ['Change the design', () => { ui.panel = { build: b.id, design: true }; }, `des:${b.id}`];

function designPanel(b) {
  if (ui.panel?.build !== b.id || !ui.panel.design) return null;
  const same = targets().filter((each) => each.design_chat === b.design_chat);
  return h('div', { class: 'lp-panel' }, h('h3', {}, 'Change the design?'), h('p', {}, says.redesign(same)),
    h('div', { class: 'lp-acts' }, btn('Change the design', `redo:${b.id}`, async () => { if (await send('live_redesign', { build: b.id })) { ui.panel = null; draw(); } }),
      btn('Keep the design', `keepdes:${b.id}`, () => { ui.panel = null; draw(); }, 'quiet')));
}

/** After something was taken out that the outcome names. */
function outcomeQuestion(b) {
  if (!b.gone?.length) return null;
  const words = says.without(b);
  // Where the one that was taken out is next built, if that's soon.
  const next = b.gone.length === 1 && answer().builds.some((each, index) => (index === 0 || each.name === b.follow) && each.tickets.some((t) => t.id === b.gone[0].id));
  const change = async (outcome) => { if (await send('live_outcome', { build: b.id, outcome })) { ui.edit = null; draw(); } };
  const edit = ui.edit?.gone === b.id ? ui.edit : null;
  return h('div', { class: 'lp-panel' }, h('h3', {}, h('span', { class: 'needsdot', 'aria-hidden': 'true' }), ` ${words.asks}`),
    h('p', {}, words.agreed),
    b.without && h('p', {}, h('b', {}, 'Recommended: change the outcome '), `to “${b.without.replace(/\.$/, '')}”${next ? `, and build ${b.gone[0].title} next.` : '.'}`),
    edit && h('form', { onsubmit: (e) => { e.preventDefault(); change(edit.outcome); } }, field(edit, 'outcome', { 'aria-label': 'What it delivers' }),
      h('div', { class: 'lp-acts' }, h('button', { type: 'submit', class: 'btn go', 'data-f': `newok:${b.id}` }, 'Save'), btn('Not now', `newno:${b.id}`, () => { ui.edit = null; draw(); }, 'quiet'))),
    !edit && h('div', { class: 'lp-acts' },
      btn('Change the outcome', `newout:${b.id}`, () => { if (b.without) change(b.without); else { ui.edit = { gone: b.id, outcome: b.outcome }; draw(); } }, 'yes'),
      btn('Put it back', `putback:${b.id}`, () => send('live_put_into', { build: b.id })),
      btn('Talk about it', `talko:${b.id}`, () => talk(on, ctx), 'quiet')));
}

/* ---- one that was started ---- */

const pause = async (body, paused) => {
  try { await api.post(paused ? 'resume' : 'pause', body); } catch (error) { ui.receipt = { words: error.message, bad: true }; }
  stale(on);
  draw();
};

/** One of its tickets. What's offered goes by how far it got. */
function runningRow(t, b) {
  const open = ui.open === t.id;
  const el = h('li', { class: `lp-row${open ? ' open' : ''}`, 'data-ticket': t.id },
    h('div', { class: 'lp-line' },
      h('span', { class: 'lp-grip', 'aria-hidden': 'true' }),
      ui.selecting && (t.state === 'merged' || t.state === 'building' ? null : h('label', { class: 'lp-pick' }, selectBox(t))),
      h('button', { type: 'button', class: 'lp-name', 'data-f': `t:${t.id}`, 'aria-expanded': String(open), onclick: () => { ui.open = open ? '' : t.id; ui.edit = null; ui.menu = ''; draw(); } }, mark(t.paused ? 'paused' : t.state), t.title, t.type && h('span', { class: 'lp-tag' }, says.LABELS[t.type])),
      h('span', { class: 'lp-quick lp-state' }, h('span', { class: 'lp-hint' }, says.state(t, b)),
        t.state === 'merged' && !t.tried && btn('Try it', `try:${t.id}`, () => { ui.open = t.id; draw(); }))),
    open && runningDetails(t, b));
  return el;
}

const tryActs = (t) => !t.tried && h('div', { class: 'lp-acts' },
  btn('Looks right', `right:${t.id}`, () => send('live_tried', { ticket: t.id, right: true })),
  btn('Not right', `wrong:${t.id}`, () => send('live_tried', { ticket: t.id, right: false })));

function runningDetails(t, b) {
  if (ui.edit?.ticket === t.id) return editor(t);
  const words = [h('p', {}, t.text || 'No words yet.'), t.held && h('p', { class: 'lp-hint' }, t.held)];
  if (t.state === 'merged') return h('div', { class: 'lp-more' }, words, h('p', { class: 'lp-hint' }, 'Merged, so it can\'t be taken out. If it\'s wrong, say “Not right” and it becomes a fix.'), tryActs(t));
  const edit = editing(t);
  if (t.state === 'building') {
    return h('div', { class: 'lp-more' }, words, h('p', { class: 'lp-hint' }, 'Work has begun. Stopping it keeps the half-built code, but building it again starts afresh.'),
      h('div', { class: 'lp-acts' }, btn(`Stop and move to ${b.follow}`, `stop:${t.id}`, () => send('live_stop', { build: b.id, ticket: t.id })),
        menu(`m:${t.id}`, `More for ${t.title}`, [
          [t.paused ? 'Continue' : 'Pause', () => pause({ task: t.task }, t.paused), 'pause'],
          ['Edit words', edit('edit', t.title, t.text), 'editw'],
        ])));
  }
  const places = [
    ...targets().filter((each) => each.id !== b.id).map((each) => [each.name, () => move([t.id], each.id), `to:${each.id}`]),
    ['A follow-up build', () => move([t.id], 'new', { after: b.id }), 'tonext'],
    ['Backlog', () => move([t.id], 'backlog', { top: true }), 'toback'],
  ];
  const here = b.tickets.findIndex((each) => each.id === t.id);
  const below = b.tickets.slice(here).filter((each) => ['waiting', 'new', 'held'].includes(each.state)).map((each) => each.id);
  return h('div', { class: 'lp-more' }, words,
    h('div', { class: 'lp-acts' }, btn('Edit', `editw:${t.id}`, edit('edit', t.title, t.text)), menu(`v:${t.id}`, `Move ${t.title}`, places, 'Move'),
      menu(`m:${t.id}`, `More for ${t.title}`, [
        ['Split in two', edit('split', `${t.title}: first part`, `${t.title}: the rest`), 'split'],
        here > 0 && below.length > 1 && [`Split the build here (${below.length} go on)`, () => move(below, 'new', { after: b.id }), 'here'],
        ...Object.entries(says.LABELS).filter(([type]) => type !== t.type).map(([type, name]) => [`Label: ${name}`, () => send('live_edit', { ticket: t.id, label: type }), `lb:${type}`]),
        ['Drop', () => send('live_drop', { ticket: t.id }), 'drop'],
      ])));
}

/** The one question about time: asked only when a running build gets much longer. */
function timeQuestion(b) {
  if (!b.ask) return null;
  const held = b.tickets.filter((t) => t.state === 'held'), next = answer().builds[0];
  return h('div', { class: 'lp-panel' }, h('h3', {}, h('span', { class: 'needsdot', 'aria-hidden': 'true' }), ` ${b.name} takes ${says.duration(b.ask.longer)} longer. Keep it all in this build?`),
    h('p', {}, `${says.plural(held.length)} more than you agreed to: ${held.map((t) => t.title).join(', ')}. The rest carries on meanwhile.`),
    h('div', { class: 'lp-acts' },
      btn(`Keep, about ${says.duration(b.ask.total)}`, `keep:${b.id}`, () => send('live_keep', { build: b.id }), 'yes'),
      btn(next ? 'Put them in the next build' : 'Put them in a follow-up', `putnext:${b.id}`, () => move(held.map((t) => t.id), next ? next.id : 'new', next ? { top: true } : { after: b.id })),
      btn('Talk about it', `talkq:${b.id}`, () => talk(on, ctx), 'quiet')));
}

function finishPanel(b) {
  const p = ui.panel, count = (state) => b.tickets.filter((t) => t.state === state).length;
  const merged = count('merged'), going = count('building'), rest = b.tickets.length - merged - going;
  const choice = (to, words) => {
    const radio = h('input', { type: 'radio', name: 'lp-to', 'data-f': `to:${to}`, onchange: () => { p.to = to; } });
    radio.checked = p.to === to;
    return h('label', {}, radio, words);
  };
  return h('div', { class: 'lp-panel' }, h('h3', {}, merged ? `Finish ${b.name} here?` : `Cancel ${b.name}?`),
    h('p', {}, [merged ? `${says.plural(merged)} merged, and stay merged.` : 'Nothing has merged.', going ? `${says.plural(going)} being built ${going === 1 ? 'is' : 'are'} stopped, with the work kept.` : '', rest ? `${says.plural(rest)} not started.` : ''].filter(Boolean).join(' ')),
    h('div', {}, h('p', { class: 'lp-hint' }, `What's left, ${says.plural(going + rest)}, goes`), choice('backlog', 'to the top of the backlog'), choice('follow', b.design ? 'into a follow-up build, on the same design' : 'into a follow-up build')),
    h('p', { class: 'lp-hint' }, 'This can\'t be undone.'),
    h('div', { class: 'lp-acts' }, btn(merged ? 'Finish here' : 'Cancel the build', 'dofinish', async () => { if (await send('live_finish', { build: b.id, to: p.to })) { ui.panel = null; draw(); } }, 'go'),
      btn('Keep it as it is', 'keepit', () => { ui.panel = null; draw(); }, 'quiet')));
}

const reviewNew = (b) => b.review?.look === 'draft' && btn(`Review ${b.review.new} new`, `review:${b.id}`, () => send('live_review', { build: b.id }), 'go');

function runningView(b) {
  // What the lead is asked or says of the new ones reads as it does on a build that hasn't started.
  const asked = { id: b.id, look: b.review?.look, why: b.review?.why, tries: b.review?.tries };
  const merged = b.tickets.some((t) => t.state === 'merged');
  return h('section', { class: 'lp-build', 'aria-label': b.name, 'data-build': b.id },
    h('div', { class: 'lp-head' }, h('h2', {}, b.name), h('span', { class: 'lp-count' }, says.running(b)),
      h('span', { class: 'lp-acts' },
        b.why && btn('Try again', `restart:${b.id}`, () => send('live_start', { build: b.id, once: `${b.id}-${Date.now()}` })),
        reviewNew(b) || (['question', 'plan', 'failed'].includes(asked.look) && nextStep(asked, 0)),
        !b.review?.new && !b.redesign && b.stream && btn(b.paused ? 'Continue' : 'Pause', `pause:${b.id}`, () => pause({ stream: b.stream }, b.paused)),
        menu(`b:${b.id}`, `More for ${b.name}`, [
          b.review?.new && b.stream && [b.paused ? 'Continue' : 'Pause', () => pause({ stream: b.stream }, b.paused), `pause:${b.id}`],
          ctx.now?.opens[b.stream]?.chat && ['Open its chat', () => { location.hash = talkOf(ctx.now.opens[b.stream].chat); }, `chat:${b.id}`],
          b.design && ['Open the design', () => { const set = ctx.kept.design_sets.get(b.design.set); if (set) tryIt(set, b.design.key); }, `open:${b.id}`],
          changeDesign(b),
          [merged ? 'Finish here' : 'Cancel build', () => { ui.panel = { build: b.id, to: 'backlog' }; }, `fin:${b.id}`],
        ]))),
    (b.why || b.outcome) && h('p', { class: 'lp-outcome' }, b.why || b.outcome),
    asked.why && h('p', { class: 'lp-outcome' }, says.reason(asked)),
    waitsForDesign(b),
    answerBox(asked),
    designPanel(b),
    ui.panel?.build === b.id && !ui.panel.design && finishPanel(b),
    outcomeQuestion(b),
    !b.gone?.length && timeQuestion(b),
    h('ul', { class: 'lp-rows', 'aria-label': 'Tickets' }, b.tickets.map((t) => runningRow(t, b))),
    picker(b));
}

/** The ones that are over, with what merged. */
function finishedView(done) {
  return done.length > 0 && h('section', { class: 'lp-build' }, done.map((f) => h('div', { 'data-build': f.id },
    h('button', { type: 'button', class: 'muted', 'data-f': `done:${f.id}`, 'aria-expanded': String(ui.shown === f.id), onclick: () => { ui.shown = ui.shown === f.id ? '' : f.id; draw(); } }, `${f.name}, finished. ${f.note}`),
    ui.shown === f.id && h('ul', { class: 'lp-rows' }, f.tickets.map((t) => h('li', { class: 'lp-row' },
      h('div', { class: 'lp-line' }, h('span', { class: 'lp-grip', 'aria-hidden': 'true' }), h('span', { class: 'lp-name' }, mark('merged'), t.title), h('span', { class: 'lp-hint lp-state' }, says.state({ ...t, state: 'merged' }, f))),
      h('div', { class: 'lp-more' }, h('p', {}, t.text || 'No words yet.'), tryActs(t))))))));
}

/** To each build that waits for the owner, one press after another. */
function waits() {
  const given = answer(), found = says.waiting(given.builds, given.running || []);
  if (!found.length) return null;
  return h('button', { type: 'button', class: 'btn quiet', 'data-f': 'waits', onclick: () => {
    ui.jumped = (ui.jumped + 1) % found.length;
    draw();
    document.getElementById('main')?.querySelector(`[data-build="${found[ui.jumped].id}"]`)?.scrollIntoView?.({ block: 'start' });
  } }, h('span', { class: 'needsdot', 'aria-hidden': 'true' }), ` ${found.length} ${found.length === 1 ? 'waits' : 'wait'} for you`);
}

/* ---- the screen ---- */

/** A title, and a label if they like. It joins the end of the backlog. */
function adder(project) {
  if (!jots.has(project)) jots.set(project, { title: '', label: '' });
  const jot = jots.get(project);
  const box = h('input', { type: 'text', class: 'lp-field', placeholder: 'Jot an idea', 'aria-label': 'New ticket', 'data-f': 'newticket', autocomplete: 'off', oninput: () => { const had = Boolean(jot.title); jot.title = redraw.live(box).value; if (had !== Boolean(jot.title)) draw(); } });
  box.value = jot.title;
  const labels = h('div', { class: 'lp-labels', role: 'group', 'aria-label': 'Label, if you like', hidden: !jot.title }, Object.entries(says.LABELS).map(([type, name]) =>
    btn(name, `new:${type}`, () => { jot.label = jot.label === type ? '' : type; draw(); }, '', { 'aria-pressed': String(jot.label === type) })));
  return h('form', { class: 'lp-adder', onsubmit: async (e) => {
    e.preventDefault();
    const title = jot.title.trim();
    if (!title) { redraw.live(box).focus(); return; }
    if (!await send('live_add', { title, ...(jot.label && { label: jot.label }) })) return;
    jots.set(project, { title: '', label: '' });
    draw();
  } }, h('div', { class: 'lp-jot' }, box, h('button', { type: 'submit', class: 'btn', 'data-f': 'addticket' }, 'Add')), labels);
}

function selbar() {
  const given = answer();
  // In the order they stand on the page.
  const order = lists_().flatMap(([, tickets]) => tickets).filter((t) => ui.picked.has(t.id));
  if (!order.length) return null;
  const ids = order.map((t) => t.id), from = where(ids[0]);
  const news = from === 'backlog' ? [] : listOf(from).filter((t) => t.type === 'feature');
  return h('div', { class: 'lp-selbar', role: 'group', 'aria-label': 'Selected' },
    h('b', {}, `${ids.length} selected`),
    btn(from === 'backlog' ? 'Make a new build' : 'Move to a follow-up', 'selnew', () => move(ids, 'new', from === 'backlog' ? {} : { after: from }), 'go'),
    targets().filter((b) => ids.some((id) => where(id) !== b.id)).map((b) => btn(`To ${b.name}`, `sel-to:${b.id}`, () => move(ids, b.id))),
    ids.some((id) => where(id) !== 'backlog') && btn('To backlog', 'selback', () => move(ids, 'backlog', { top: true })),
    news.some((t) => !ui.picked.has(t.id)) && link(`Select all ${news.length} new features`, 'selallnew', () => { news.forEach((t) => ui.picked.add(t.id)); draw(); }),
    link('Clear', 'selclear', () => { ui.picked.clear(); draw(); }));
}

function plan() {
  const given = answer();
  const running = given.running || [];
  const done = given.finished || [];
  if (!given.builds.length && !running.length && !given.backlog.length && !given.dropped.length && !done.length) {
    return h('div', { class: 'lp-blank' }, h('h2', {}, 'Nothing in the backlog'), h('p', { class: 'muted' }, 'Jot an idea, or tell the lead what you want.'));
  }
  return [
    running.map(runningView),
    given.builds.map(buildView),
    h('section', { class: 'lp-build', 'aria-label': 'Backlog', 'data-build': 'backlog' },
      h('div', { class: 'lp-head' }, h('h2', {}, 'Backlog'), h('span', { class: 'lp-count' }, `${says.plural(given.backlog.length)}, most wanted first`)),
      h('p', { class: 'lp-hint' }, 'Not in a build. Nothing here starts by itself.'),
      rows(given.backlog, 'backlog', 'Nothing waits here.')),
    finishedView(done),
    given.dropped.length > 0 && h('section', { class: 'lp-build' },
      h('button', { type: 'button', class: 'muted', 'data-f': 'dropped', 'aria-expanded': String(ui.dropped), onclick: () => { ui.dropped = !ui.dropped; draw(); } }, `Dropped, ${given.dropped.length}`),
      ui.dropped && h('ul', { class: 'lp-rows' }, given.dropped.map((t) => h('li', { class: 'lp-row' }, h('div', { class: 'lp-more' }, h('div', { class: 'lp-acts' }, h('span', {}, t.title), link('Put back', `back:${t.id}`, () => send('live_put_back', { ticket: t.id })))))))),
  ];
}

export function screen(context, project) {
  ctx = context;
  if (project !== on) { ui = fresh(); on = project; }
  const had = lists.get(project);
  if (!ctx.down && ctx.ready && (!had || Date.now() - had.asked >= STALE)) read(project);
  const name = ctx.kept.projects.get(project)?.name || '';
  const given = answer(), receipt = ui.receipt;
  // While the lead is at one, what it says shows soon.
  const looking = (look) => look === 'looking' || look === 'planning';
  if (!again && (given?.builds?.some((b) => looking(b.look) || b.checking) || given?.running?.some((b) => looking(b.review?.look)))) {
    again = setTimeout(() => { again = 0; stale(project); draw(); }, SOON);
  }
  const top = h('div', { class: 'lp-top' },
    h('div', { class: 'lp-bar' }, h('h1', {}, matchMedia('(max-width: 899px)').matches
      ? h('button', { type: 'button', class: 'pickproject', 'data-f': 'pick', 'aria-haspopup': 'dialog', 'aria-expanded': String(choosing), onclick: () => { choosing = true; draw(); } }, h('span', { class: 'unseen' }, 'Project: '), name, chevron(false))
      : name), h('span', { class: 'lp-hint' }, 'Plan and backlog'), h('span', { class: 'lp-gap' }),
      given?.builds && (given.builds.length > 0 || given.backlog.length > 0) && link(ui.selecting ? 'Done' : 'Select', 'select', () => { ui.selecting = !ui.selecting; ui.picked.clear(); ui.menu = ''; draw(); }),
      given?.builds && waits(),
      btn(matchMedia('(max-width: 899px)').matches ? 'Lead' : 'Talk to the lead', 'talklead', () => talk(project, context), '', { 'aria-label': 'Talk to the lead' })),
    ctx.down && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'),
    receipt && h('div', { class: `lp-receipt${receipt.bad ? ' bad' : ''}`, role: 'status' }, h(receipt.bad ? 'b' : 'span', {}, receipt.words),
      receipt.joined && reviewNew(given?.running?.find((b) => b.id === receipt.joined) || {}),
      receipt.press && link('Undo', 'undo', () => send('live_undo', { press: receipt.press }))),
    given?.problem && h('p', { class: 'trouble' }, given.problem, ' ', link('Try again', 'again', () => { stale(project); draw(); })));
  const ready = Boolean(given?.builds);
  document.body.classList.toggle('selecting', ready && ui.selecting);
  return [h('div', { class: 'lp' }, top, ready ? [adder(project), plan(), selbar()] : !given && h('p', { class: 'muted' }, 'Reading the tickets.'))];
}

/** Esc shuts what's open, the last first. */
export function escape() {
  if (choosing) { shutPicker(); return; }
  if (ui.menu) ui.menu = '';
  else if (ui.edit || ui.panel || ui.picking || ui.answering) ui.edit = ui.panel = ui.picking = ui.answering = null;
  else if (ui.open || ui.picked.size) { ui.open = ''; ui.picked.clear(); } else return;
  draw();
}

/** A press anywhere else shuts an open menu. */
export function pressed(e) {
  if (!ui.menu || e.composedPath().some((el) => el.classList?.contains('lp-menu'))) return;
  setTimeout(() => { ui.menu = ''; draw(); });
}
