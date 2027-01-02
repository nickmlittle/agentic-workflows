// The new screens and the frame around them: Now here, a chat in `chat.js`. All of Now is one answer of /api/now, asked again when `changes` moves.
// What it says is in `now-rules.js`. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import * as alerts from './alerts.js';
import { $, chevron, draft, font, h, redraw, say, working } from '../kit.js';
import * as asking from './ask.js';
import * as chat from './chat.js';
import { loose, namesApart, newAddress, route } from './chat-rules.js';
import { alreadyThere } from './covered.js';
import * as designs from './design.js';
import { waitsToSign } from './flow-rules.js';
import * as health from './health.js';
import { arrivals } from './moves.js';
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
// `adding` is the form for a new project.
// `project` is the one whose chat was open last, until they go to Now.
// `shown` is the line that's open beside Now. `lost` are those whose answer didn't get through.
const ui = { down: '', problem: '', open: new Set(), hint: '', adding: null, toBox: false, project: '', shown: '', answering: '', lost: new Set() };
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
  draw();
  const name = () => listBox().querySelector('[data-f="project:name"]')?.focus();
  name();
  setTimeout(name); // a laptop's menu takes the keyboard back to its button once this was pressed in it
  try { form.found = (await api.get('folders')).folders; } catch { return; } // the folder can be typed all the same
  if (ui.adding === form) draw();
}

function shutAdd() {
  ui.adding = null;
  draw();
  toDots();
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
    const box = h('input', { type: 'text', class: 'field', autocomplete: 'off', 'data-f': `project:${name}`, ...more, value: form[name], oninput: (e) => { form[name] = e.currentTarget.value; } });
    return h('label', {}, label, box);
  };
  return h('form', { class: 'side-form newproject', 'aria-label': 'New project', onsubmit: addProject },
    field('name', 'Name'),
    field('folder', 'Folder, if it has one', { list: 'folders-found', placeholder: '~/Projects/my-app' }),
    h('datalist', { id: 'folders-found' }, form.found.map((one) => h('option', { value: one.path }, one.name))),
    form.wrong && h('p', { class: 'trouble', role: 'alert' }, form.wrong),
    h('div', { class: 'acts' },
      h('button', { type: 'submit', class: 'btn', 'data-f': 'project:add' }, 'Add project'),
      press('project:cancel', shutAdd, 'btn quiet', 'Cancel')));
}

/* ---- the "…" menus ---- */

const toDots = () => listBox().querySelector('[data-f="menu:projects"]')?.focus();

/** What a project's "…" has, in the sidebar and on a phone's Chats. */
const projectItems = (p) => [
  { f: `settings:${p.id}`, label: 'Settings', icon: 'gear', href: says.settingsOf(p.id) },
  { f: `health:${p.id}`, label: 'Health', icon: 'pulse', href: health.address(p.id), tail: health.slow(p.id) ? 'slow tests' : '' },
  { f: `plan:${p.id}`, label: 'Plan and backlog', icon: 'backlog', href: planAt(p.id) },
];

/** A phone has no list beside the screen, so the form for a new project is on its Chats. */
function newProject() {
  if (matchMedia('(max-width: 899px)').matches) location.hash = '#chats';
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

const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const turned = new Map(); // by key, when it was last opened or shut, for its chevron
const toggle = (key) => () => { if (!ui.open.delete(key)) ui.open.add(key); turned.set(key, Date.now()); draw(); };
const opener = (key, cls, ...inside) => h('button', { type: 'button', 'data-f': key, class: cls, 'aria-expanded': String(ui.open.has(key)), onclick: toggle(key) }, ...inside, chevron(ui.open.has(key), turned.get(key)));

/** The rows of what's lined up in a `list`, with what was just added lit up. Called also while the list is shut, so
 *  that what's added meanwhile isn't taken for new when it's opened later. */
function queued(list, next) {
  const key = (one) => one.ticket || one.title, since = arrivals(`next:${list}`, next.map(key));
  return next.map((one) => {
    const added = since(key(one));
    return h('li', { class: added === null ? null : 'just', 'data-since': added === null ? null : Date.now() - added }, one.title);
  });
}

/* ---- the list on the left ---- */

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

/** What ae's sidebar has, which `ui/screens/frame.jsx` draws. */
function side() {
  const at = route(location.hash), view = document.body.dataset.view;
  const quiet = view === 'now'; // Now says what waits, so beside it the list only names things
  const { projects, finished } = chatsList();
  const row = (one) => (quiet ? { ...one, needs: false, tail: '' } : one);
  return {
    isNew: view === 'new', isNow: quiet,
    waiting: quiet && now && says.waiting(now) > 0 ? String(says.waiting(now)) : '',
    projects: projects.map(({ p, rows }) => {
      const inside = [...rows.map(row), ...sideAgents(p.id)];
      const onHealth = view === 'health' && at.project === p.id;
      if (onHealth || health.slow(p.id)) inside.push({ f: `sidehealth:${p.id}`, name: 'Health', href: health.address(p.id), current: onHealth, tail: onHealth ? '' : 'slow tests' });
      if (view === 'plan' && at.project === p.id) inside.unshift({ f: 'sideplan', name: 'Plan and backlog', href: planAt(p.id), current: true });
      // Listed also with nothing in it, as its name and menu are the way to it.
      return { id: p.id, name: p.name, href: planAt(p.id), menu: projectItems(p), rows: inside };
    }),
    foot: {
      form: ui.adding && addForm, finished: finished.map(row), open: ui.open.has('finished'), toggle: toggle('finished'),
      // On Now it's said above the work.
      held: quiet ? '' : held(),
      decided: view === 'decided', health: view === 'health' && !at.project,
      settings: { current: view === 'settings', unsaved: settings.unsaved(), trouble: alerts.trouble() },
      stops: stopControls('side'), newProject: openAdd,
    },
  };
}

/** A phone has no sidebar to show as its Chats, so they're a screen of their own. */
const chatsScreen = () => document.body.dataset.view === 'chats' && matchMedia('(max-width: 899px)').matches;
/** Where the list of chats is on screen. */
const listBox = () => $(chatsScreen() ? 'screens' : 'frame');

const chatsView = {
  list: chatsList, planAt,
  needs: (project) => Boolean(needsDot(project)),
  healthAt: (project) => health.slow(project) && health.address(project),
  menu: projectItems,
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
    return { f: `side:${f.task}`, name: f.title, href: agentAt(f), title: `${f.title}: ${row.says}`, tail: !needs && row.time ? row.time : '',
      agent: { needs, stuck: !needs && row.stuck, stands: !needs && MARKS[row.stands] } };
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
    return { f: `${which}:${where}`, words, run: () => tell(run) };
  });
}

/** Whether ae can be closed yet, while all work is held. */
const held = () => (now && !ui.down && says.held(now)) || '';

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
  const along = h('i', { style: { width: `${its.along}%` } });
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
  const svg = h('svg', { viewBox: '0 0 12 12', class: `tickmark ${shape === 'ring' ? 'todo' : 'twobars'}`, 'aria-hidden': 'true' },
    h('path', { d: shape === 'ring' ? 'M6 2.2a3.8 3.8 0 1 0 .01 0z' : 'M4 2.5v7M8 2.5v7' }));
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
  $('frame').inert = Boolean(ui.shown) && matchMedia('(max-width: 899px)').matches;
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

/* ---- the phone's bar ---- */

/** A chat, New and Settings have the whole screen, with a way back of their own. */
const NO_BAR = ['chat', 'new', 'settings'];

function bar() {
  const view = document.body.dataset.view;
  if (NO_BAR.includes(view)) return null;
  const its = says.currentProject(ui.project, [...kept.projects.keys()]);
  return {
    view: view === 'plan' ? 'backlog' : view,
    // With no project there's no backlog, and New says that one comes first.
    backlog: its ? planAt(its) : '#new',
    more: [
      { f: 'moredecided', label: 'Decided without you', icon: 'check', href: '#decided' },
      { f: 'morehealth', label: 'Health', icon: 'pulse', href: '#health' },
      held() && { f: 'moreheld', label: held(), disabled: true },
      ...stopControls('more').map(({ f, words, run }) => ({ f, label: words, run })),
      // A phone's Chats has no Projects menu, so what was in it is here.
      { f: 'moreproject', label: 'New project', run: newProject },
      { f: 'moresettings', label: 'Settings', icon: 'gear', href: '#settings', tail: settings.unsaved() ? 'not saved' : '' },
    ],
  };
}

/** What the screens need that only the page knows. */
const arrow = (view, usual) => () => { wentBack(); location.hash = backFrom(view, usual); };
const forScreens = { now: nowView, chats: chatsView, needs: (project) => Boolean(needsDot(project)), back: arrow('health', '#chats'), newBack: arrow('new', '#now'), settingsBack: arrow('settings', '#now') };

function draw() {
  asking.fresh();
  const at = route(location.hash);
  document.body.dataset.view = at.view === 'work' ? 'chat' : at.view;
  ui.project = says.projectAt(at.view, at.view === 'chat' ? kept.conversations.get(at.id)?.project : at.project, ui.project);
  health.need(Boolean(ui.down));
  const had = opened(), read = readTo(); // before the screen, which shows which line is open
  redraw($('main'), ['chat', 'settings', 'work'].includes(route(location.hash).view) ? [] : main());
  chat.draw();
  piecework.draw();
  settings.draw(context); // before its screen, as it reads what that shows
  // Settings says for itself that ae isn't running, also where nothing was ever heard from it.
  screens.draw(context, (now || at.view === 'settings') && (at.view !== 'chats' || chatsScreen()) ? at : { view: '' }, forScreens);
  settings.drawn();
  focusPanel(had, read);
  screens.frame({ side: chatsScreen() ? null : side(), bar: bar() });
  alerts.saw();
  asking.drawn();
  document.title = now && says.waiting(now) ? `(${says.waiting(now)}) ae` : 'ae';
}

/* ---- leaving, coming back, and the start ---- */

// The backlog is read again now and then while it's looked at.
setInterval(() => { if (route(location.hash).view === 'plan' && !document.hidden && !ui.down) draw(); }, 30000);
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !e.defaultPrevented && screens.VIEWS.includes(route(location.hash).view) && route(location.hash).view !== 'now') screens.escape(context, route(location.hash)); });

// What's covered goes by the width of the window.
matchMedia('(max-width: 899px)').addEventListener?.('change', () => draw());

// From one screen to another inside this page. What was seen on Now is said as it's left.
addEventListener('hashchange', async (e) => {
  if (moved()) return; // and this comes again, for where it went
  const before = new URL(e.oldURL).hash, from = route(before).view, to = route(location.hash).view;
  remember(before, location.hash);
  ui.hint = '';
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
  if (to === 'health' && route(location.hash).project && (from !== 'health' || route(before).project !== route(location.hash).project)) health.open(route(location.hash).project);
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
// Esc takes back "End this work?" first, so this stands before what closes a card with it.
addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.key !== 'Escape' || ![never(), asking.never()].includes(true)) return;
  e.preventDefault();
  draw();
});
// Up and down, or J and K, go from line to line, and Esc from what's opened back to its line.
addEventListener('keydown', (e) => {
  // What has the focus may have taken the key already, as a screen that's being tried does.
  if (e.defaultPrevented || route(location.hash).view !== 'now' || e.metaKey || e.ctrlKey || e.altKey) return;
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
  if (e.key === 'Escape' && ui.adding && e.target.closest?.('.newproject')) { shutAdd(); return; }
  if (e.key !== 'Escape' || chat.shutPlan() || !ui.open.has('since')) return;
  ui.open.delete('since');
  draw();
});
document.addEventListener('visibilitychange', async () => {
  if (document.visibilityState === 'hidden') { seen(); return; }
  if (now && !ui.down) try { now = await askNow() || now; draw(); } catch { /* the loop says so */ }
});
addEventListener('pageshow', (e) => { if (e.persisted) listen(); });

font('inter.css').catch(() => { /* the system's font does */ });

api.onKey(() => listen());
if (globalThis.mode) globalThis.mode.told = () => draw();
designs.begin(() => draw());
draw();
api.unlock().then(listen, () => { ui.down = 'locked'; draw(); });
