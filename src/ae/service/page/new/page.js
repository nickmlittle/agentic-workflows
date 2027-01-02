// The new screens and the frame around them: Now here, a chat in `chat.js`. All of Now is one answer of /api/now, asked again when `changes` moves.
// What it says is in `now-rules.js`. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import * as alerts from './alerts.js';
import { $, draft, font, h, redraw, say } from '../kit.js';
import * as asking from './ask.js';
import * as chat from './chat.js';
import { loose, namesApart, newAddress, route } from './chat-rules.js';
import { alreadyThere } from './covered.js';
import * as designs from './design.js';
import { waitsToSign } from './flow-rules.js';
import * as health from './health.js';
import { arrivals, chevron, moving, working } from './moves.js';
import * as oneline from './oneline.js';
import * as says from './now-rules.js';
import * as settings from './settings.js';
import * as stopping from './stop.js';
import * as piecework from './work.js';
import * as screens from './built/screens.js';
import { arrived, never } from './standing.js';

const kept = Object.fromEntries(['projects', 'streams', 'conversations', 'sessions', 'plans', 'tasks', 'attempts', 'design_sets', 'decisions', 'held_starts'].map((name) => [name, new Map()]));
const wasOn = new Map(); // project -> the last yes to work there, where it was off as the page was opened
// What builders say and run comes apart from the lead's, and is the same to look at.
const ALSO = { conversations: 'worker_conversations', sessions: 'worker_sessions' };
// `menu` is the "…" menu that's open, by 'projects' or a project's id. `adding` is the form for a new project.
// `project` is the one whose chat was open last, until they go to Now.
// `shown` is the line that's open beside Now. `lost` are those whose answer didn't get through.
const ui = { down: '', problem: '', open: new Set(), more: false, hint: '', menu: '', adding: null, toBox: false, project: '', shown: '', answering: '', lost: new Set() };
const scrolled = new Map(); // how far each opened one was read
const came = new Map(); // view -> where it was opened from, and the address it was opened at
let goingBack = false; // an arrow of a screen was pressed
let now = null, rev = 0, round = 0, loaded = false;
let tools = []; // the AI tools on this laptop, which a yes to a piece of work goes by

const planAt = (project) => `#plan/${encodeURIComponent(project)}`;

/* ---- asking ae ---- */

// Now is asked for from several places, and the answers can come back in another order.
const askNow = says.newest(() => api.get('now'));

function merge(given) {
  for (const [name, map] of Object.entries(kept)) for (const one of [...given[name] || [], ...given[ALSO[name]] || []]) map.set(one.id, one);
  for (const one of given.was_on || []) wasOn.set(one.project, one);
  // Where work was switched on before the page was opened: `decisions` then has only what's still open.
  for (const one of [...given.switches || [], ...given.opened || []]) kept.decisions.set(one.id, one);
}

async function load() {
  const state = await api.get('state');
  for (const map of [...Object.values(kept), wasOn]) map.clear();
  merge(state); rev = state.rev;
  ui.problem = state.problem;
  alreadyThere(kept.plans.values()); // before the wait, so that nothing is drawn first
  now = await askNow() || now;
  health.forget();
  loaded = true;
  fetchTools(); // not waited for, as only a question about work needs them
}

/** Until they're known, a question about work has no buttons. */
async function fetchTools() {
  try { ({ tools } = await api.get('tools')); } catch { tools = []; }
  draw();
}

async function listen() {
  const mine = ++round;
  let ready = false;
  while (mine === round) {
    try {
      if (!ready) { await load(); ready = true; ui.down = ui.refused = ''; chat.forget(); settings.forget(); moved(); draw(); open(); alerts.follow(null, true); }
      const changes = await api.get('changes', { after: rev });
      if (mine !== round) return;
      if (changes.rev !== rev) {
        rev = changes.rev; merge(changes); chat.merge(changes); health.follow(changes); alerts.follow(changes); now = await askNow() || now; draw();
        // A tool may have come or gone since the page was opened.
        if (changes.decisions.some((one) => ['work', 'switch', 'held'].includes(one.kind) && one.state === 'open')) fetchTools();
      }
    } catch (error) {
      if (mine !== round) return;
      ready = false;
      ui.down = error instanceof api.Locked ? 'locked' : 'down';
      // ae answered and said no, as with a settings file that it can't read. Then it runs, and why is said.
      ui.refused = error instanceof api.Down || error instanceof api.Locked ? '' : ui.problem || error.message;
      draw();
      await new Promise((then) => { setTimeout(then, 1500); });
    }
  }
}

/** Does something in ae, and says so if it couldn't. */
async function tell(doing) {
  ui.hint = '';
  try { await doing(); return true; } catch (error) {
    ui.hint = error instanceof api.Down ? 'ae isn\'t running.' : error.message;
    say(ui.hint);
    return false;
  } finally {
    try { now = await askNow() || now; } catch { /* the loop says that it's down */ }
    draw();
  }
}

/** When the last thing at work ends while all work is held, nothing may be written down, so `changes` doesn't say it. */
setInterval(async () => {
  if (!now?.stopped || ui.down) return;
  let next;
  try { next = await askNow(); } catch { return; } // the loop says that it's down
  if (!next || (next.running === now.running && next.stopped === now.stopped)) return;
  now = next;
  draw();
}, 2000);

/** How long an agent has been at it, and that nothing is heard from one, come with no change on record. */
setInterval(async () => {
  if (!now?.running || now.stopped || ui.down || document.hidden) return;
  let next;
  try { next = await askNow(); } catch { return; } // the loop says that it's down
  if (!next) return;
  now = next;
  draw();
}, 10000);

/** They've seen what there was, up to when it was asked for. */
const seen = () => (now && !ui.down && document.body.dataset.view === 'now' ? api.post('here', { at: now.at }).catch(() => {}) : Promise.resolve());

/** A new chat of a project: a stream's, or a quick one that's tied to nothing. `words` are put in its box, not sent. */
async function start(project, stream, { title, words } = {}) {
  ui.more = false;
  ui.menu = '';
  draw(); // before the wait, so that what was pressed is gone and can't be pressed again
  let made;
  if (!await tell(async () => { made = await api.post('new_chat', { project, once: crypto.randomUUID(), ...(stream && { stream }), ...(title && { title }) }); merge({ conversations: [made] }); })) return;
  if (words) { draft(made.id, words); ui.toBox = true; }
  location.hash = says.talk(made.id, now?.opens[stream]?.plan);
}

const firsts = new Map(); // stream -> the first chat that's being made for it

/** The chat of a stream that has none. Pressed again before it's there, that's the same one. */
function firstChat(project, stream) {
  if (!firsts.has(stream)) firsts.set(stream, start(project, stream).finally(() => firsts.delete(stream)));
  return firsts.get(stream);
}

/* ---- a new project ---- */

async function openAdd() {
  const form = ui.adding = { name: '', folder: '', wrong: '', busy: false, found: [], once: crypto.randomUUID() };
  ui.menu = '';
  draw();
  listBox().querySelector('[data-f="project:name"]')?.focus();
  try { form.found = (await api.get('folders')).folders; } catch { return; } // the folder can be typed all the same
  if (ui.adding === form) draw();
}

function shutAdd() {
  ui.adding = null;
  draw();
  toDots('projects');
}

async function addProject(e) {
  e.preventDefault();
  const form = ui.adding;
  if (!form || form.busy) return;
  form.wrong = says.refusedName(form.name, [...kept.projects.values()]);
  if (form.wrong) { say(form.wrong); draw(); return; }
  form.busy = true;
  const folder = form.folder.trim();
  let made;
  const done = await tell(async () => {
    made = await api.post('project', { name: form.name.trim(), folders: folder ? [folder] : [], once: form.once });
    merge({ projects: [made.project], conversations: [made.conversation] });
  });
  form.busy = false;
  if (ui.adding !== form) return; // they closed it meanwhile
  if (!done) { form.wrong = ui.hint; ui.hint = ''; draw(); return; }
  ui.adding = null;
  draw();
  location.hash = says.talk(made.conversation.id);
}

function addForm() {
  const form = ui.adding;
  const field = (name, label, more) => {
    const box = h('input', { type: 'text', autocomplete: 'off', 'data-f': `project:${name}`, ...more, oninput: () => { form[name] = redraw.live(box).value; } });
    box.value = form[name];
    return h('label', {}, label, box);
  };
  return h('form', { class: 'newproject', 'aria-label': 'New project', onsubmit: addProject },
    field('name', 'Name'),
    field('folder', 'Folder, if it has one', { list: 'folders-found', placeholder: '~/Projects/my-app' }),
    h('datalist', { id: 'folders-found' }, form.found.map((one) => h('option', { value: one.path }, one.name))),
    form.wrong && h('p', { class: 'trouble', role: 'alert' }, form.wrong),
    h('div', {},
      h('button', { type: 'submit', class: 'btn', 'data-f': 'project:add' }, 'Add project'),
      press('project:cancel', shutAdd, 'btn quiet', 'Cancel')));
}

/* ---- the "…" menus ---- */

const toDots = (key) => listBox().querySelector(`[data-f="${CSS.escape(`menu:${key}`)}"]`)?.focus();

/** On a phone a project's menu comes up from the foot of the screen, and the others open in place. */
const asSheet = (key) => key !== 'projects' && matchMedia('(max-width: 899px)').matches;

/** A heading of the list with its "…" button, and what that opens beneath it. */
function headed(key, heading, label, items) {
  const open = ui.menu === key;
  return h('div', { class: 'menubox' },
    h('div', { class: 'headed' }, heading,
      h('button', { type: 'button', class: 'dots', 'data-f': `menu:${key}`, title: label, 'aria-expanded': String(open), onclick: () => { ui.menu = open ? '' : key; draw(); if (ui.menu && asSheet(key)) $('more').querySelector('.sheet')?.firstElementChild?.focus(); } },
        icon('more'), h('span', { class: 'unseen' }, label))),
    open && !asSheet(key) && h('ul', { class: 'menu' }, items.map((one) => h('li', {}, one))));
}

function shutMenu() {
  ui.menu = '';
  redraw($('side'), chatsScreen() ? [] : side());
  redraw($('more'), more());
  if (chatsScreen()) draw();
}

function projectItems(p, sheet = false) {
  const words = (name, mark, tail) => [sheet && icon(mark), h('span', { class: sheet ? null : 'name' }, name), tail && h(sheet ? 'small' : 'span', { class: sheet ? null : 'tail' }, tail)];
  return [
    link(says.settingsOf(p.id), `settings:${p.id}`, 'row', words('Settings', 'gear')),
    link(health.address(p.id), `health:${p.id}`, 'row', words('Health', 'pulse', health.slow(p.id) && 'slow tests')),
    link(planAt(p.id), `plan:${p.id}`, 'row', words('Plan and backlog', 'backlog')),
  ];
}

/** The menu of a project, as a phone has it. */
function projectSheet() {
  const p = ui.menu && asSheet(ui.menu) && kept.projects.get(ui.menu);
  if (!p) return null;
  return [
    press('scrim', () => { const key = ui.menu; shutMenu(); toDots(key); }, 'scrim', h('span', { class: 'unseen' }, 'Close')),
    h('div', { class: 'sheet', role: 'dialog', 'aria-label': `${p.name} menu` }, projectItems(p, true)),
  ];
}

/** A phone has no list beside the screen, so the form for a new project is on its Chats. */
function newProject() {
  if (matchMedia('(max-width: 899px)').matches) go('chats');
  openAdd();
}

const context = {
  kept, wasOn, tell, draw, start, merge, newProject,
  row: agentLine,
  get now() { return now; },
  get down() { return Boolean(ui.down); },
  get hinted() { return ui.hint; },
  hint(words) { ui.hint = words; if (words) say(words); },
  building,
  get ready() { return loaded; },
  tools: fetchTools,
  forCards: (here, more) => ({ kept, now, tell, draw, here, tools, down: Boolean(ui.down), building: context.building, ...more }),
  backFrom,
  wentBack,
};
health.begin(context);
setInterval(() => oneline.tick(kept, Boolean(ui.down)), 1000);
alerts.begin({ kept, draw, rev: () => rev, down: () => Boolean(ui.down) });

/** Where the arrow of a screen goes: where it was opened from, or `usual` when it was opened by its address. */
function backFrom(view, usual) {
  const had = came.get(view);
  return had ? had.from : usual;
}
function wentBack() { goingBack = true; }
/** Called at each move. Going back to a screen isn't opening it, so it keeps where it was opened from: the browser
 *  keeps that with each place in its history, and an arrow of ours says that it's going back. */
function remember(before, after) {
  const from = route(before).view, to = route(after).view, returned = goingBack;
  goingBack = false;
  if (from === to) return;
  const stored = history.state?.from;
  if (stored) came.set(to, { from: stored, at: after });
  else if (!returned) came.set(to, { from: before || '#now', at: after });
  if (came.has(to)) history.replaceState({ from: came.get(to).from }, '');
}

/** What a question beside Now needs besides: where to talk it over, and what's next once it's answered. */
const forPanel = () => context.forCards('', {
  panel: true, hinted: ui.hint,
  talkHref: (w) => says.talkAbout(w, now.opens, [...kept.conversations.values()], [...kept.plans.values()]),
  /** The lines as they stand before an answer of `w` is sent, to know what comes after it. */
  sending(w) {
    ui.answering = w.decision;
    return lines().map((one) => one.dataset.line);
  },
  answered(w, order) {
    ui.answering = '';
    ui.lost.delete(w.decision);
    if (ui.shown !== w.decision) return; // they've gone on to another meanwhile
    const next = says.nextLine(order, w.decision, order.filter((id) => !now.waits.some((one) => one.decision === id)));
    location.replace(next ? `#now/${next}` : '#now');
  },
  lost(w) { ui.answering = ''; ui.lost.add(w.decision); draw(); },
});

/** Goes on to where an old address leads. Says whether there was somewhere to go. */
function moved() {
  const to = newAddress(location.hash, (id) => kept.conversations.has(id));
  if (to === location.hash) return false;
  location.replace(to);
  return true;
}

/** The chat in the address, if it names one. */
function open() {
  const at = route(location.hash);
  if (at.view !== 'work') piecework.leave();
  if (at.view === 'chat') { chat.show(at.id, context, at.plan, at.at); return; }
  chat.leave();
  if (at.view === 'work') piecework.show(at.id, context, at.step);
}

/* ---- small parts ---- */

const SHAPES = {
  gear: 'M12 9a3 3 0 1 0 .01 0zM12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2', pulse: 'M3 12h4l3-7 4 14 3-7h4',
  plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
};
function icon(name) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('class', 'ico'); svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', SHAPES[name]);
  svg.append(path);
  return svg;
}
const link = (href, f, cls, ...inside) => h('a', { href, 'data-f': f, class: cls }, ...inside);
const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const turned = new Map(); // by key, when it was last opened or shut, for its chevron
const toggle = (key) => () => { if (!ui.open.delete(key)) ui.open.add(key); turned.set(key, Date.now()); draw(); };
const opener = (key, cls, ...inside) => h('button', { type: 'button', 'data-f': key, class: cls, 'aria-expanded': String(ui.open.has(key)), onclick: toggle(key) }, ...inside, chevron(ui.open.has(key), turned.get(key)));

/** The rows of what's lined up in a `list`, with what was just added lit up. Called also while the list is shut, so
 *  that what's added meanwhile isn't taken for new when it's opened later. */
function queued(list, next) {
  const key = (one) => one.ticket || one.title, since = arrivals(`next:${list}`, next.map(key));
  return next.map((one) => moving(h('li', {}, one.title), 'just', since(key(one))));
}

/* ---- the list on the left ---- */

const notSaved = () => h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), 'not saved');

/** Whether a stream is what runs a build of Plan and backlog. */
const isBuild = (stream) => Boolean(now?.builds?.includes(stream));

/** On a project's name where something there needs the owner. */
const needsDot = (project) => Boolean(now) && [...says.answerable(now), ...says.stuckAgents(now)].some((w) => w.project === project) && h('span', { class: 'needsdot', role: 'img', 'aria-label': 'needs you' });

/** What the list of chats has, which the sidebar and a phone's Chats both draw: each project with its rows, and what's
 *  finished or put away. */
function chatsList() {
  const at = route(location.hash);
  const projects = [...kept.projects.values()];
  const rows = new Map((now?.projects || []).flatMap((p) => p.streams.map((s) => [s.id, s])));
  const waiting = new Set([...(now?.waits || []), ...(now?.flows || []).filter(waitsToSign)].map((w) => w.conversation)), waits = new Set((now?.waits || []).map((w) => w.stream).filter(Boolean));
  const talks = [...kept.conversations.values()].filter((c) => !c.attempt);
  const row = (id, f, name, tail, needs, current = id === at.id, make, plan) => ({ id, f, name, tail, needs, current: Boolean(id) && current, href: id ? says.talk(id, plan) : null, make });
  const names = namesApart(talks, [...kept.streams.values()]);
  const chatName = (c) => names.get(c.id) || c.title || 'New chat';
  const chatRow = (c, name = chatName(c), tail = '') => row(c.id, `c:${c.id}`, name, tail, waiting.has(c.id));
  const streamRow = (s, f, tail, needs) => {
    const { chat, plan } = now.opens[s.id], own = talks.filter((c) => c.stream === s.id);
    // Two streams can open one chat, each with its own plan. Then only the one whose plan is shown is the one that's on.
    const current = at.id === chat && at.plan ? at.plan === plan
      : own.some((c) => c.id === at.id) || (at.id === chat && !kept.conversations.get(chat)?.stream);
    return row(chat, f, s.title, tail, needs, current, () => firstChat(s.project, s.id), plan);
  };
  const { quick, planning, away } = loose([...kept.conversations.values()], [...kept.streams.values()], [...kept.plans.values()], now?.waits || []);
  // A build is on Plan and backlog, so it isn't listed as a stream while it runs.
  const listedStreams = [...kept.streams.values()].filter((s) => now && s.id in now.opens && (s.state === 'done' || !isBuild(s.id)));
  const finished = listedStreams.filter((s) => s.state === 'done');
  return {
    projects: projects.map((p) => {
      const streams = listedStreams.filter((s) => s.project === p.id && !['done', 'dropped'].includes(s.state)).sort((a, b) => a.place - b.place);
      return {
        p,
        rows: [
          ...streams.map((s) => {
            const its = rows.get(s.id);
            return streamRow(s, `s:${s.id}`, its ? `${its.done}/${its.total}` : s.state === 'planned' ? 'planning' : '', waits.has(s.id));
          }),
          // One with no plan's outcome to go by is named as any chat is.
          ...planning.filter((one) => one.chat.project === p.id).map((one) => chatRow(one.chat, one.name === (one.chat.title || 'New chat') ? chatName(one.chat) : one.name, 'planning')),
          ...quick.filter((c) => c.project === p.id).map((c) => chatRow(c)),
        ],
      };
    }),
    finished: [...finished.map((s) => streamRow(s, `f:${s.id}`, '', false)), ...away.map((c) => chatRow(c))],
  };
}

function side() {
  const at = route(location.hash), view = document.body.dataset.view;
  const quiet = view === 'now'; // Now says what waits, so beside it the list only names things
  const { projects, finished } = chatsList();
  const row = ({ id, f, name, tail, needs, current, href, make }) => h('li', {}, h(id ? 'a' : 'button', { type: id ? null : 'button', class: `row${needs && !quiet ? ' needs' : ''}${current ? ' on' : ''}`, 'data-f': f, href, onclick: id ? null : make, title: name },
    needs && !quiet && h('span', { class: 'dot', role: 'img', 'aria-label': 'waits for you' }), h('span', { class: 'name' }, name), tail && !quiet && h('span', { class: 'tail' }, tail)));
  return [
    h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' },
      h('li', {}, link('#new', 'new', `row new${view === 'new' ? ' on' : ''}`, icon('plus'), h('span', { class: 'name' }, 'New'))),
      h('li', {}, h('a', { class: `row gonow${quiet ? ' on' : ''}`, href: '#now', 'data-f': 'gonow' }, h('span', { class: 'name' }, 'Now'), quiet && now && says.waiting(now) > 0 && h('span', { class: 'tail' }, String(says.waiting(now)))))),
    projects.map(({ p, rows }) => {
      const inside = [...rows.map(row), ...sideAgents(p.id)];
      const onHealth = view === 'health' && at.project === p.id;
      if (onHealth || health.slow(p.id)) inside.push(h('li', {}, h('a', { class: `row${onHealth ? ' on' : ''}`, href: health.address(p.id), 'data-f': `sidehealth:${p.id}`, 'aria-current': onHealth ? 'page' : null }, h('span', { class: 'name' }, 'Health'), !onHealth && h('span', { class: 'tail' }, 'slow tests'))));
      if (view === 'plan' && at.project === p.id) inside.unshift(h('li', {}, h('a', { class: 'row on', href: planAt(p.id), 'data-f': 'sideplan', 'aria-current': 'page' }, h('span', { class: 'name' }, 'Plan and backlog'))));
      // Listed also with nothing in it, as its name and menu are the way to it.
      return h('section', {}, headed(p.id, h('h3', {}, link(planAt(p.id), `name:${p.id}`, 'pname', p.name, !quiet && needsDot(p.id))), `${p.name} menu`, projectItems(p)), inside.length > 0 && h('ul', {}, inside));
    }),
    h('div', { class: 'foot' },
      ui.adding && addForm(),
      finished.length > 0 && [opener('finished', 'quiet', `Finished, ${finished.length}`), ui.open.has('finished') && h('ul', {}, finished.map(row))],
      // The Projects menu has no heading of its own: its "…" stands at the foot, beside Stop all work.
      held('side'),
      h('ul', {}, h('li', {}, link('#settings', 'settings', `row${view === 'settings' ? ' on' : ''}`, h('span', { class: 'name' }, 'Settings'), settings.unsaved() ? h('span', { class: 'tail' }, notSaved()) : alerts.trouble() && h('span', { class: 'tail' }, alerts.trouble())))),
      headed('projects', h('div', { class: 'allwork' }, stopControls('side')), 'Projects menu',
        [press('addproject', openAdd, 'row', 'New project')])),
  ];
}

/** A phone has no sidebar to show as its Chats, so they're a screen of their own. */
const chatsScreen = () => document.body.dataset.view === 'chats' && matchMedia('(max-width: 899px)').matches;
/** Where the list of chats is on screen. */
const listBox = () => $(chatsScreen() ? 'screens' : 'side');

const chatsView = {
  list: chatsList, planAt,
  needs: (project) => Boolean(needsDot(project)),
  healthAt: (project) => health.slow(project) && health.address(project),
  menu(project) {
    ui.menu = ui.menu === project ? '' : project;
    draw();
    if (ui.menu) $('more').querySelector('.sheet')?.firstElementChild?.focus();
  },
  form: () => ui.adding && addForm(),
  isOpen: () => ui.open.has('finished'),
  toggle: () => toggle('finished')(),
  trouble: () => (settings.unsaved() ? 'not saved' : alerts.trouble()),
};

/** On a laptop, each agent of a project under its other rows. Whoever waits for them has the dot that a question has. */
function sideAgents(project) {
  const its = now?.projects.find((p) => p.project === project);
  if (!its) return [];
  const asked = new Set(says.answerable(now).map((w) => w.task).filter(Boolean));
  return says.flightsOf(its).map((f) => {
    const row = says.agent(f), needs = asked.has(f.task);
    return h('li', { class: 'agent' }, h('a', { class: `row${row.stuck ? ' bad' : ''}`, href: agentAt(f), 'data-f': `side:${f.task}`, title: `${f.title}: ${row.says}` },
      needs ? mark({}) : mark(null, row.stuck, row.stands), h('span', { class: 'name' }, f.title), !needs && row.time && h('span', { class: 'tail' }, row.time)));
  });
}

const ALL_WORK = {
  pause: ['Pause all work', stopping.pauseAll],
  stop: ['Stop all work', stopping.stopAll],
  continue: ['Continue all work', stopping.continueAll],
};

function stopControls(where) {
  if (!now || ui.down) return [];
  return says.allWork(now).map((which) => {
    const [words, run] = ALL_WORK[which];
    return press(`${which}:${where}`, () => { ui.more = false; tell(run); }, 'underlined', words);
  });
}

/** Whether ae can be closed yet, while all work is held. */
function held(where) {
  const words = now && !ui.down && says.held(now);
  return words && h('p', { class: `held in-${where}`, role: 'status' }, words);
}

/* ---- how a stream's items are getting on, beside its chat ---- */

/** A piece of work that's done: it opens its builder's chat. If there's none, the chat that asked for it where that's
 *  told, or else the screen of the work. */
function doneLink(one, f) {
  if (!one.task) return one.title;
  // Where tidying left its folder, the chat that asked for it doesn't say why. The work's own screen does.
  const left = !['', 'yes', 'kept', undefined].includes(kept.tasks.get(one.task)?.tidied);
  const chat = one.chat || (!left && one.conversation);
  return h('a', { class: 'underlined', href: chat ? says.talk(chat) : says.piece(one.task), 'data-f': f }, one.title);
}

/** Each item of a stream: done, being built with its step, and lined up. What a finished stream didn't do is left in the
 *  backlog, and what's left of one still in planning is not started. */
function building(s) {
  const rest = s.state === 'done' ? 'left in the backlog' : s.state === 'planned' ? 'not started' : 'lined up';
  const doneKey = `pane-done:${s.id}`, nextKey = `pane-next:${s.id}`;
  const bar = (kinds) => h('span', { class: 'strips', 'aria-hidden': 'true' }, kinds.map((kind) => h('span', { class: `strip ${kind}` })));
  const next = queued(s.id, s.next);
  return [
    bar(says.strips(s)),
    s.finished.length > 0 && h('div', { class: 'items' }, opener(doneKey, 'quiet', 'Done'),
      ui.open.has(doneKey) && h('ul', { class: 'points' }, s.finished.map((one) => h('li', {}, doneLink(one, `item:${one.ticket}`))))),
    flights(s.flight),
    s.next.length > 0 && h('div', { class: 'items' }, bar(s.next.map(() => 'open')), opener(nextKey, 'quiet', `${s.next.length} ${rest}`),
      ui.open.has(nextKey) && h('ul', { class: 'points' }, next)),
  ];
}

/* ---- Now ---- */

/** Where a row of an agent leads. */
const agentAt = (f) => says.opens(f, builder(f.task));

/** The builder's chat of a piece of work, or the screen of the work while there's none. */
function builder(task) {
  const its = piecework.builderChat(kept, task);
  return its ? says.talk(its.id) : says.piece(task);
}

function block(f) {
  const its = says.flight(f);
  const along = h('i');
  along.style.width = `${its.along}%`; // set here, as the page's policy allows no style in the markup
  return h('li', {}, h('a', { class: `block ${its.kind}`, href: agentAt(f), 'data-f': `t:${f.task}` },
    h('b', {}, its.kind === 'stuck' && h('span', { 'aria-label': 'stuck' }, '! '), f.title),
    h('span', { class: 'says' }, its.says, h('span', { class: 'unseen' }, `, step ${f.step} of ${f.of}`)),
    h('span', { class: 'along', 'aria-hidden': 'true' }, along)));
}

const flights = (list) => h('ul', { class: 'blocks' }, list.map(block));

/* Now itself is drawn with React (`ui/screens/now.jsx`). What's here is what it needs of the page, and what a chat
   shows the same way. */

const byBuilder = (w) => Boolean(kept.conversations.get(w.conversation)?.attempt);
const needs = (w) => says.need(w, { builder: byBuilder(w), tools });
/** What a line goes by where it's named by itself. */
const lineWords = (w) => (w.title ? `${w.title}: ${needs(w)}` : needs(w));

/** A row's mark by how the work stands, with that in a word for a screen reader. */
const MARKS = { running: ['turn', 'at work'], ready: ['turn', 'getting ready'], paused: ['bars', 'paused'], pausing: ['turn', 'pausing'], stopped: ['bars', 'stopped'], refused: ['bars', 'not merged'], off: ['bars', 'switched off'], limit: ['ring', 'waits'], turn: ['ring', 'waits'] };
function standsMark(stands) {
  if (!MARKS[stands]) return null;
  const [shape, word] = MARKS[stands];
  if (shape === 'turn') return [working(), h('span', { class: 'unseen' }, word)];
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 12 12'); svg.setAttribute('class', `tickmark ${shape === 'ring' ? 'todo' : 'twobars'}`); svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', shape === 'ring' ? 'M6 2.2a3.8 3.8 0 1 0 .01 0z' : 'M4 2.5v7M8 2.5v7');
  svg.append(path);
  return [svg, h('span', { class: 'unseen' }, word)];
}
const mark = (wait, stuck, stands) => h('span', { class: 'nm' },
  stuck || wait?.kind === 'held' ? h('span', { class: 'bang', role: 'img', 'aria-label': 'stuck' }, '!')
    : wait ? h('span', { class: 'needsdot', role: 'img', 'aria-label': 'waits for you' }) : standsMark(stands));

/** An agent at work, as a row that opens its chat. `project` names its project, where the row isn't under it. */
function agentLine(row) {
  return h('li', { class: `nr ag${row.sub ? ' sub' : ''}` },
    h('a', { class: 'nl', href: agentAt(row.flight), 'data-f': `t:${row.flight.task}` },
      mark(null, row.stuck, row.stands), h('span', { class: 'nn' }, row.name),
      h('span', { class: row.stuck ? 'nw bad' : 'nw' }, [row.projectName, row.says].filter(Boolean).join(' · ')),
      h('span', { class: 'tm' }, row.time)));
}

/** The lines of what waits, as they stand on Now. */
const lines = () => [...$('screens').querySelectorAll('[data-line]')];

/** What the screen of Now is drawn with, besides what every screen has. */
const nowView = {
  ui, isBuild, planAt, firstChat, forPanel, lineWords,
  needs,
  toggle: (key) => toggle(key)(),
  undone: (id) => location.replace(`#now/${id}`),
};

/** Which line is open, as the address says. A phone's pane is the whole screen, so the keyboard mustn't get to the list
 *  beside it. Gives the one that was open. */
function opened() {
  const had = ui.shown, at = route(location.hash);
  ui.shown = at.view === 'now' ? at.id : '';
  // A phone's pane covers the whole screen, and the keyboard is kept from what's under it.
  for (const under of ['side', 'tabs']) $(under).inert = Boolean(ui.shown) && matchMedia('(max-width: 899px)').matches;
  return had;
}

const pane = () => $('screens').querySelector('.pane .read');
/** How far the opened one is read, to come back to. */
function readTo() {
  const read = pane(), id = read?.querySelector('[data-id]')?.dataset.id;
  if (id) scrolled.set(id, read.scrollTop);
  return read;
}

/** After the screen is drawn: one that's opened again is where it was read to, and the keyboard goes to what was just
 *  opened or back to its line. */
function focusPanel(had, before) {
  const read = pane();
  if (read && read !== before) read.scrollTop = scrolled.get(read.querySelector('[data-id]')?.dataset.id) || 0;
  if (had === ui.shown) return;
  if (ui.shown) $('screens').querySelector(`[data-f="read:${CSS.escape(ui.shown)}"]`)?.focus({ preventScroll: true });
  else if (had) lines().find((one) => one.dataset.line === had)?.focus({ preventScroll: true });
}

function main() {
  if (ui.down === 'locked') return h('p', { class: 'trouble' }, 'This page has no key. Open ae again with `ae`, or from a page of it that works.');
  if (!now) return h('p', { class: 'trouble' }, ui.refused || (ui.down ? 'ae isn\'t running.' : ''));
  return []; // the screens are drawn by `screens`, in an element of their own
}

/* ---- the phone's bar and its sheet ---- */

function tabs() {
  const view = document.body.dataset.view;
  const tab = (name, label, on, run, mark) => press(`tab:${name}`, run, on ? 'on' : '', icon(name), h('span', {}, label),
    mark && h('i', { class: 'undot', 'aria-hidden': 'true' }), mark && h('span', { class: 'unseen' }, ', Settings not saved'));
  const its = says.currentProject(ui.project, [...kept.projects.keys()]);
  return [
    h('div', { class: 'bar' },
      tab('now', 'Now', view === 'now' && !ui.more, () => go('now')),
      tab('chats', 'Chats', view === 'chats' && !ui.more, () => go('chats')),
      // With no project there's no backlog, and New says that one comes first.
      link(its ? planAt(its) : '#new', 'tab:backlog', view === 'plan' && !ui.more ? 'on' : '', icon('backlog'), h('span', {}, 'Backlog')),
      tab('more', 'More', ui.more, () => { ui.more = !ui.more; ui.menu = ''; asking.stir(); draw(); }, settings.unsaved())),
    press('fab', () => go('new'), 'fab', icon('plus'), h('span', { class: 'unseen' }, 'New')),
  ];
}

const shutSheet = () => { ui.more = false; asking.stir(); draw(); };
const sheet = () => ui.more && [
  press('scrim', shutSheet, 'scrim', h('span', { class: 'unseen' }, 'Close')),
  h('div', { class: 'sheet', role: 'dialog', 'aria-label': 'More' },
    press('moredecided', () => go('decided'), '', 'Decided without you'),
    held('more'),
    stopControls('more'),
    // A phone's Chats has no Projects menu, so what was in it is here.
    press('moreproject', () => { go('chats'); openAdd(); }, '', 'New project'),
    link('#settings', 'moresettings', '', 'Settings', settings.unsaved() && notSaved())),
];

const more = () => projectSheet() || sheet();

/** What the screens need that only the page knows. */
const arrow = (view, usual) => () => { wentBack(); location.hash = backFrom(view, usual); };
const forScreens = { now: nowView, chats: chatsView, needs: (project) => Boolean(needsDot(project)), back: arrow('health', '#chats'), newBack: arrow('new', '#now'), settingsBack: arrow('settings', '#now') };

function draw() {
  asking.fresh();
  const at = route(location.hash);
  document.body.dataset.view = at.view === 'work' ? 'chat' : at.view;
  ui.project = says.projectAt(at.view, at.view === 'chat' ? kept.conversations.get(at.id)?.project : at.project, ui.project);
  health.need(Boolean(ui.down));
  $('side').hidden = chatsScreen();
  redraw($('side'), chatsScreen() ? [] : side());
  const had = opened(), read = readTo(); // before the screen, which shows which line is open
  redraw($('main'), ['chat', 'settings', 'work'].includes(route(location.hash).view) ? [] : main());
  chat.draw();
  piecework.draw();
  settings.draw(context); // before its screen, as it reads what that shows
  // Settings says for itself that ae isn't running, also where nothing was ever heard from it.
  screens.draw(context, (now || at.view === 'settings') && (at.view !== 'chats' || chatsScreen()) ? at : { view: '' }, forScreens);
  settings.drawn();
  focusPanel(had, read);
  redraw($('tabs'), tabs());
  alerts.saw();
  redraw($('more'), more());
  asking.drawn();
  document.title = now && says.waiting(now) ? `(${says.waiting(now)}) ae` : 'ae';
}

/* ---- leaving, coming back, and the start ---- */

// The backlog is read again now and then while it's looked at.
setInterval(() => { if (route(location.hash).view === 'plan' && !document.hidden && !ui.down) draw(); }, 30000);
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !e.defaultPrevented && screens.VIEWS.includes(route(location.hash).view) && route(location.hash).view !== 'now' && !ui.menu && !ui.more) screens.escape(context, route(location.hash)); });

const go = (view) => { if (ui.more) shutSheet(); location.hash = view; };

// What's covered goes by the width of the window.
matchMedia('(max-width: 899px)').addEventListener?.('change', () => draw());

// From one screen to another inside this page. What was seen on Now is said as it's left.
addEventListener('hashchange', async (e) => {
  if (moved()) return; // and this comes again, for where it went
  const before = new URL(e.oldURL).hash, from = route(before).view, to = route(location.hash).view;
  remember(before, location.hash);
  ui.more = false;
  ui.menu = ui.hint = '';
  // "End this work?" is asked anew of whoever comes back to it.
  never();
  asking.never();
  arrived();
  designs.close();
  asking.stir();
  if (from === 'now' && to === 'now') { draw(); return; } // a line was opened or shut: the list stays where it is
  if (from !== 'plan' && to === 'plan') screens.stale(route(location.hash).project);
  // New is written in at once, so it's drawn before anything is waited for. With a keyboard the box has it straight
  // away. Not on a phone, where that would bring a keyboard up over the screen.
  if (to === 'new') { draw(); if (!matchMedia('(max-width: 899px)').matches) screens.focusNew(); }
  if (from === 'now' && to !== 'now' && now && !ui.down) {
    const told = api.post('here', { at: now.at }).catch(() => {});
    if (to !== 'new') await told;
  }
  if (to === 'now' && now && !ui.down) try { now = await askNow() || now; } catch { /* the loop says so */ }
  if (to === 'health' && (from !== 'health' || route(before).project !== route(location.hash).project)) health.open(route(location.hash).project);
  draw();
  open();
  if (ui.toBox && to === 'chat') {
    ui.toBox = false;
    const box = $('chat').querySelector('textarea');
    box?.focus();
    box?.setSelectionRange(box.value.length, box.value.length);
  }
  if (to !== 'chat' && to !== 'work') scrollTo(0, 0);
});

// A link away from these screens: say what's been seen first, as the next page would cut the request off.
addEventListener('click', (e) => {
  const to = e.target.closest?.('a[href]');
  if (!to || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0 || to.getAttribute('href').startsWith('#')) return;
  e.preventDefault();
  Promise.race([seen(), new Promise((then) => { setTimeout(then, 800); })]).then(() => location.assign(to.href));
});
// A press anywhere else shuts an open menu. Drawn a moment later, as a link that's taken out of the page isn't followed.
addEventListener('click', (e) => {
  if (ui.menu && !e.composedPath().some((el) => el.classList?.contains('menu') || el.classList?.contains('dots') || el.classList?.contains('sheet'))) setTimeout(shutMenu);
});
// And so does leaving it with Tab.
addEventListener('keyup', (e) => {
  if (e.key === 'Tab' && ui.menu && !document.activeElement?.closest('.menubox')?.querySelector('.menu') && !document.activeElement?.closest('.sheet')) shutMenu();
});
// Esc takes back "End this work?" first, so this stands before what closes a card with it.
addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.key !== 'Escape' || ![never(), asking.never()].includes(true)) return;
  e.preventDefault();
  draw();
});
// Up and down, or J and K, go from line to line, and Esc from what's opened back to its line.
addEventListener('keydown', (e) => {
  // What has the focus may have taken the key already, as a screen that's being tried does.
  if (e.defaultPrevented || route(location.hash).view !== 'now' || ui.menu || ui.more || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'Escape' && ui.shown) { location.replace('#now'); return; }
  const step = { ArrowDown: 1, j: 1, ArrowUp: -1, k: -1 }[e.key];
  if (!step || /^(TEXTAREA|SELECT|INPUT)$/.test(e.target.tagName)) return;
  const all = lines(), here = ui.shown || document.activeElement?.dataset?.line;
  const i = all.findIndex((one) => one.dataset.line === here);
  const next = all[i < 0 ? 0 : (i + step + all.length) % all.length];
  if (!next) return;
  e.preventDefault();
  if (ui.shown) location.replace(`#now/${next.dataset.line}`); else next.focus();
});
addEventListener('keydown', (e) => {
  if (e.defaultPrevented) return;
  if (e.key === 'Escape' && ui.menu) { const key = ui.menu; shutMenu(); toDots(key); return; }
  if (e.key === 'Escape' && ui.adding && e.target.closest?.('.newproject')) { shutAdd(); return; }
  if (e.key !== 'Escape' || chat.shutPlan() || !(ui.more || ui.open.has('since'))) return;
  ui.open.delete('since');
  shutSheet();
});
document.addEventListener('visibilitychange', async () => {
  if (document.visibilityState === 'hidden') { seen(); return; }
  if (now && !ui.down) try { now = await askNow() || now; draw(); } catch { /* the loop says so */ }
});
addEventListener('pageshow', (e) => { if (e.persisted) { ui.menu = ''; listen(); } });

font('inter.css').catch(() => { /* the system's font does */ });

api.onKey(() => listen());
if (globalThis.mode) globalThis.mode.told = () => draw();
designs.begin(() => draw());
draw();
api.unlock().then(listen, () => { ui.down = 'locked'; draw(); });
