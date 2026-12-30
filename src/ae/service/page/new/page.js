// The new screens and the frame around them: Now here, a chat in `chat.js`. All of Now is one answer of /api/now, asked again when `changes` moves.
// What it says is in `now-rules.js`. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { $, draft, h, redraw, say } from '../kit.js';
import * as asking from './ask.js';
import * as chat from './chat.js';
import { loose, namesApart, route } from './chat-rules.js';
import { alreadyThere } from './covered.js';
import * as decided from './decided.js';
import { arrivals, chevron, moving } from './moves.js';
import * as says from './now-rules.js';
import * as starter from './starter.js';
import * as stopping from './stop.js';

const kept = Object.fromEntries(['projects', 'streams', 'conversations', 'sessions', 'plans', 'tasks', 'attempts'].map((name) => [name, new Map()]));
// What builders say and run comes apart from the lead's, and is the same to look at.
const ALSO = { conversations: 'worker_conversations', sessions: 'worker_sessions' };
// `menu` is the "…" menu that's open, by 'projects' or a project's id. `adding` is the form for a new project.
// `project` is the one whose chat was open last, until they go to Now.
const ui = { down: '', open: new Set(), more: false, hint: '', menu: '', adding: null, toBox: false, project: '' };
let now = null, rev = 0, round = 0;
let tools = []; // the AI tools on this laptop, which a yes to a piece of work goes by

/* ---- asking ae ---- */

// Now is asked for from several places, and the answers can come back in another order.
const askNow = says.newest(() => api.get('now'));

function merge(given) {
  for (const [name, map] of Object.entries(kept)) for (const one of [...given[name] || [], ...given[ALSO[name]] || []]) map.set(one.id, one);
}

async function load() {
  const state = await api.get('state');
  for (const map of Object.values(kept)) map.clear();
  merge(state); rev = state.rev;
  alreadyThere(kept.plans.values()); // before the wait, so that nothing is drawn first
  now = await askNow() || now;
  fetchTools(); // not waited for, as only a question about work needs them
}

/** Until they're known, a question about work is answered in today's page. */
async function fetchTools() {
  try { ({ tools } = await api.get('tools')); } catch { tools = []; }
  draw();
}

async function listen() {
  const mine = ++round;
  let ready = false;
  while (mine === round) {
    try {
      if (!ready) { await load(); ready = true; ui.down = ''; chat.forget(); draw(); open(); }
      const changes = await api.get('changes', { after: rev });
      if (mine !== round) return;
      if (changes.rev !== rev) {
        rev = changes.rev; merge(changes); chat.merge(changes); now = await askNow() || now; draw();
        // A tool may have come or gone since the page was opened.
        if (changes.decisions.some((one) => ['work', 'switch'].includes(one.kind) && one.state === 'open')) fetchTools();
      }
    } catch (error) {
      if (mine !== round) return;
      ready = false;
      ui.down = error instanceof api.Locked ? 'locked' : 'down';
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

function newStream(project) {
  start(project, undefined, { title: 'New stream', words: 'I\'d like to plan a new stream: ' });
  toDots(project); // the menu is gone, and the keyboard stays where it was opened
}

/* ---- a new project ---- */

async function openAdd() {
  const form = ui.adding = { name: '', folder: '', wrong: '', busy: false, found: [], once: crypto.randomUUID() };
  ui.menu = '';
  draw();
  $('side').querySelector('[data-f="project:name"]')?.focus();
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
    const box = h('input', { type: 'text', autocomplete: 'off', 'data-f': `project:${name}`, ...more, oninput: () => { form[name] = box.value; } });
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

const toDots = (key) => $('side').querySelector(`[data-f="${CSS.escape(`menu:${key}`)}"]`)?.focus();

/** A heading of the list with its "…" button, and what that opens beneath it. */
function headed(key, heading, label, items) {
  const open = ui.menu === key;
  return h('div', { class: 'menubox' },
    h('div', { class: 'headed' }, heading,
      h('button', { type: 'button', class: 'dots', 'data-f': `menu:${key}`, title: label, 'aria-expanded': String(open), onclick: () => { ui.menu = open ? '' : key; draw(); } },
        icon('more'), h('span', { class: 'unseen' }, label))),
    open && h('ul', { class: 'menu' }, items.map((one) => h('li', {}, one))));
}

function shutMenu() {
  ui.menu = '';
  redraw($('side'), side());
}

/** A project that ae found by itself has no chat for today's page to open. Pressing Backlog makes one. */
async function firstBacklog(project) {
  ui.menu = '';
  draw();
  let made;
  // The same `once` as today's page, so there's one first chat however it was asked for.
  if (await tell(async () => { made = await api.post('new_chat', { project, once: `first-${project}` }); })) location.assign(says.today(made.id));
}

/** What opens a project's backlog: its name in the list, its menu and the phone's tab. */
function toBacklog(project, f, cls, ...inside) {
  const there = says.backlogOf(project, [...kept.conversations.values()]);
  return there ? link(there, f, cls, ...inside) : press(f, () => firstBacklog(project), cls, ...inside);
}

function projectItems(p) {
  return [
    press(`newstream:${p.id}`, () => newStream(p.id), 'row', 'New stream'),
    link(says.settingsOf(p.id), `settings:${p.id}`, 'row', 'Settings'),
    toBacklog(p.id, `backlog:${p.id}`, 'row', 'Backlog'),
  ];
}

/** A phone has no list beside the screen, so the form for a new project is on its Chats. */
function newProject() {
  if (matchMedia('(max-width: 899px)').matches) go('chats');
  openAdd();
}

const context = {
  kept, tell, draw, start, merge, newProject,
  get now() { return now; },
  get down() { return Boolean(ui.down); },
  get hinted() { return ui.hint; },
  hint(words) { ui.hint = words; if (words) say(words); },
  building,
  forCards: (here, more) => ({ kept, now, tell, draw, here, tools, down: Boolean(ui.down), building: context.building, ...more }),
};

/** The chat in the address, if it names one. */
function open() {
  const at = route(location.hash);
  if (at.view === 'chat') chat.show(at.id, context, at.plan); else chat.leave();
}

/* ---- small parts ---- */

const SHAPES = {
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

function side() {
  const at = route(location.hash), view = document.body.dataset.view;
  const projects = [...kept.projects.values()];
  const rows = new Map((now?.projects || []).flatMap((p) => p.streams.map((s) => [s.id, s])));
  const waiting = new Set((now?.waits || []).map((w) => w.conversation)), waits = new Set((now?.waits || []).map((w) => w.stream).filter(Boolean));
  const talks = [...kept.conversations.values()].filter((c) => !c.attempt);
  const row = (id, f, name, tail, needs, current = id === at.id, make, plan) => h('li', {}, h(id ? 'a' : 'button', { type: id ? null : 'button', class: `row${needs ? ' needs' : ''}${id && current ? ' on' : ''}`, 'data-f': f, href: id ? says.talk(id, plan) : null, onclick: id ? null : make, title: name },
    needs && h('span', { class: 'dot', role: 'img', 'aria-label': 'waits for you' }), h('span', { class: 'name' }, name), tail && h('span', { class: 'tail' }, tail)));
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
  const listedStreams = [...kept.streams.values()].filter((s) => now && s.id in now.opens);
  const finished = listedStreams.filter((s) => s.state === 'done');
  return [
    h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' },
      h('li', {}, link('#new', 'new', `row new${view === 'new' ? ' on' : ''}`, icon('plus'), h('span', { class: 'name' }, 'New'))),
      h('li', {}, h('a', { class: `row gonow${view === 'now' ? ' on' : ''}`, href: '#now', 'data-f': 'gonow' }, h('span', { class: 'name' }, 'Now')))),
    projects.map((p) => {
      const streams = listedStreams.filter((s) => s.project === p.id && !['done', 'dropped'].includes(s.state)).sort((a, b) => a.place - b.place);
      const inside = [
        ...streams.map((s) => {
          const its = rows.get(s.id);
          return streamRow(s, `s:${s.id}`, s.state === 'planned' ? 'planning' : its ? `${its.done}/${its.total}` : '', waits.has(s.id));
        }),
        // One with no plan's outcome to go by is named as any chat is.
        ...planning.filter((one) => one.chat.project === p.id).map((one) => chatRow(one.chat, one.name === (one.chat.title || 'New chat') ? chatName(one.chat) : one.name, 'planning')),
        ...quick.filter((c) => c.project === p.id).map((c) => chatRow(c)),
      ];
      // Listed also with nothing in it, as its menu is how a stream is begun there.
      return h('section', {}, headed(p.id, h('h3', {}, toBacklog(p.id, `name:${p.id}`, 'pname', p.name)), `${p.name} menu`, projectItems(p)), inside.length > 0 && h('ul', {}, inside));
    }),
    h('div', { class: 'foot' },
      ui.adding && addForm(),
      finished.length + away.length > 0 && [opener('finished', 'quiet', `Finished, ${finished.length + away.length}`), ui.open.has('finished') && h('ul', {},
        finished.map((s) => streamRow(s, `f:${s.id}`, '', false)),
        away.map((c) => chatRow(c)))],
      // The Projects menu has no heading of its own: its "…" stands at the foot, beside Stop all work.
      held('side'),
      headed('projects', h('div', { class: 'allwork' }, stopControls('side')), 'Projects menu',
        [press('addproject', openAdd, 'row', 'New project'), link(says.today(), 'today', 'row todays', 'Settings, backlog and the rest')])),
  ];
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
 *  told, or else the work in today's page. */
function doneLink(one, f) {
  if (!one.task) return one.title;
  const chat = one.chat || one.conversation;
  return h('a', { class: 'underlined', href: chat ? says.talk(chat) : says.work(one.task), 'data-f': f }, one.title);
}

/** Each item of a stream: done, being built with its step, and lined up. What a finished stream didn't do is left in the
 *  backlog. */
function building(s) {
  const rest = s.state === 'done' ? 'left in the backlog' : 'lined up';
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

/** A stream's name, which opens its chat and plan. One with no chat yet gets one when it's pressed. */
function opens(project, id, cls, f, words) {
  const { chat, plan } = now.opens[id];
  if (chat) return h('a', { class: cls, href: says.talk(chat, plan), 'data-f': f }, words);
  return press(f, () => firstChat(project, id), cls, words);
}

function header() {
  const jump = () => {
    const all = [...document.querySelectorAll('[data-ask]')];
    if (!all.length) return;
    ui.at = ((ui.at ?? -1) + 1) % all.length;
    all[ui.at].scrollIntoView({ block: 'center' }); all[ui.at].focus({ preventScroll: true });
  };
  const words = says.heading(now);
  return h('header', {},
    h('h1', {}, now.waits.length ? press('jump', jump, 'jump', words) : words),
    now.done.length > 0 && h('div', { class: 'since' }, opener('since', 'quiet', h('span', { class: 'strip since', 'aria-hidden': 'true' }), `${now.done.length} done since you left`),
      ui.open.has('since') && h('div', { class: 'pop' }, says.doneBy(now).map((group) => h('section', {}, h('h3', {}, group.name), h('ul', {}, group.done.map((one) => h('li', {}, doneLink(one, `pop:${one.task}`)))))))),
    now.decided.length > 0 && link('#decided', 'decided', 'underlined decidedlink', `${now.decided.length} decided without you`));
}

/** The builder's chat of a piece of work, or the work in today's page while there's none. */
function builder(task) {
  const builds = (a) => a?.task === task && ['builder', 'designer'].includes(a.role); // not a reviewer's
  const its = [...kept.conversations.values()].filter((c) => c.attempt && builds(kept.attempts.get(c.attempt))).sort((a, b) => (a.made < b.made ? -1 : 1)).at(-1);
  return its ? says.talk(its.id) : says.work(task);
}

function block(f) {
  const its = says.flight(f);
  const along = h('i');
  along.style.width = `${its.along}%`; // set here, as the page's policy allows no style in the markup
  return h('li', {}, h('a', { class: `block ${its.kind}`, href: builder(f.task), 'data-f': `t:${f.task}` },
    h('b', {}, its.kind === 'stuck' && h('span', { 'aria-label': 'stuck' }, '! '), f.title),
    h('span', { class: 'says' }, its.says, h('span', { class: 'unseen' }, `, step ${f.step} of ${f.of}`)),
    h('span', { class: 'along', 'aria-hidden': 'true' }, along)));
}

const flights = (list) => h('ul', { class: 'blocks' }, list.map(block));

function lined(key, next) {
  return next.length > 0 && h('div', { class: 'next' },
    opener(key, 'quiet', h('span', { class: 'strips', 'aria-hidden': 'true' }, next.slice(0, 8).map(() => h('span', { class: 'strip open' }))), `${next.length} lined up`),
  );
}
const listed = (key, cls, rows) => ui.open.has(key) && h('ol', { class: `list ${cls}` }, rows);

/** A stream's line, as `says.line` has it, with how many are done in bold. */
function progress(s) {
  const [first, , ...rest] = says.line(s);
  return h('span', {}, `${first}, `, h('b', {}, String(s.done)), ` of ${s.total}`, rest.map((words) => `, ${words}`));
}

function stream(project, s) {
  const doneKey = `done:${s.id}`, nextKey = `next:${s.id}`;
  // What was done since they left also has the chat that asked for it, for a piece that has no builder's chat.
  const since = new Map((now.done || []).map((one) => [one.task, one]));
  const done = s.finished.map((one) => ({ ...since.get(one.task), ...one }));
  const paused = s.state === 'paused';
  const idle = s.total > 0 && s.done === s.total ? 'All done' : s.state === 'under way' && s.next.length ? 'Nothing is being built' : '';
  // With something done, the bar and its line are one button that lists it.
  const bar = h('span', { class: 'strips', 'aria-hidden': 'true' }, says.strips(s).map((kind) => h('span', { class: `strip ${kind}` })));
  return h('section', { class: 'goal' },
    h('div', { class: 'bar-of' },
      h('div', { class: 'stem' },
        opens(project, s.id, 'stream', `open:${s.id}`, s.title),
        done.length ? opener(doneKey, 'of done-bar', bar, progress(s)) : [bar, h('span', { class: 'of' }, progress(s))]),
      s.flight.length ? flights(s.flight) : h('p', { class: 'idle' }, idle),
      lined(nextKey, s.next),
      // In the empty top of the right column. Pause shows once the stream is pointed at or has the keyboard.
      !ui.down && h('div', { class: paused ? 'goes on' : 'goes' },
        press(`pause:${s.id}`, () => tell(() => api.post(paused ? 'resume' : 'pause', { stream: s.id })), 'underlined', paused ? 'Continue' : 'Pause'),
        says.finishing(s) && press(`stopnow:${s.id}`, () => tell(() => api.post('pause', { stream: s.id, now: true })), 'underlined', 'Stop now'))),
    done.length > 0 && listed(doneKey, 'done-list', done.map((one) => h('li', {}, doneLink(one, `was:${one.ticket}`)))),
    listed(nextKey, 'next-list', queued(s.id, s.next)),
    asks((w) => w.stream === s.id));
}

function fixes(p) {
  const its = p.fixes, key = `next:fixes:${p.project}`;
  // A project with none yet is told of too, so that its first one is new.
  if (!its) arrivals(`next:fixes:${p.project}`, []);
  return its && h('section', { class: 'goal flat' },
    h('div', { class: 'bar-of' },
      h('div', { class: 'stem' }, h('span', { class: 'stream' }, 'Small fixes'), its.done_since > 0 && h('span', { class: 'far' }, `${its.done_since} done since you left`)),
      its.flight.length ? flights(its.flight) : h('p', { class: 'idle' }, its.next.length ? 'Starts when a builder is free' : ''),
      lined(key, its.next)),
    listed(key, 'next-list', queued(`fixes:${p.project}`, its.next)));
}

/** The questions that belong here, and what was just answered here. */
const asks = (here) => asking.cards(now.waits.filter(here), here, context.forCards(''));

/** A line for each stream of a project that's only planned. */
const planned = (id) => (now.planned.find((one) => one.project === id)?.streams || []).map((s) => h('p', { class: 'planned-line' },
  opens(id, s.id, '', `planned:${s.id}`, `${s.title} · Not started`)));

function project(p) {
  const ids = new Set(p.streams.map((s) => s.id));
  return h('section', { class: 'proj' }, h('h2', {}, p.name), h('div', { class: 'rows' },
    p.streams.map((s) => stream(p.project, s)), fixes(p), planned(p.project), asks((w) => w.project === p.project && !ids.has(w.stream))));
}

/** The projects with nothing under way or paused: what's only planned there, and what waits, each under its name. */
function others(shown) {
  const ids = new Set([...now.planned, ...now.waits, ...now.pressed, ...now.settled].map((one) => one.project).concat([...kept.projects.keys()]));
  return [...ids].filter((id) => !shown.has(id)).map((id) => {
    const lines = planned(id), inside = asks((w) => w.project === id).flat();
    if (!lines.length && !inside.length) return null;
    return h('section', { class: 'proj' }, h('h2', {}, kept.projects.get(id)?.name || ''), h('div', { class: 'rows' }, lines, inside));
  });
}

function main() {
  if (ui.down === 'locked') return h('p', { class: 'trouble' }, 'This page has no key. Open ae again with `ae`, or from a page of it that works.');
  if (!now) return h('p', { class: 'trouble' }, ui.down ? 'ae isn\'t running.' : '');
  if (route(location.hash).view === 'new') return []; // `starter.js` has its own part of the page
  if (route(location.hash).view === 'decided') {
    return [ui.down && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'), ui.hint && h('p', { class: 'trouble' }, ui.hint),
      decided.screen({ now, kept, tell, down: Boolean(ui.down), start })];
  }
  const shown = new Set(now.projects.map((p) => p.project));
  return [
    ui.down && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'),
    header(),
    held('main'),
    ui.hint && h('p', { class: 'trouble' }, ui.hint),
    now.projects.map(project),
    others(shown),
    !now.projects.length && !now.waits.length && !now.planned.length && h('p', { class: 'muted' }, 'Nothing is under way.'),
  ];
}

/* ---- the phone's bar and its sheet ---- */

function tabs() {
  const view = document.body.dataset.view;
  const tab = (name, label, on, run) => press(`tab:${name}`, run, on ? 'on' : '', icon(name), h('span', {}, label));
  const its = says.currentProject(ui.project, [...kept.projects.keys()]);
  const backlog = [icon('backlog'), h('span', {}, 'Backlog')];
  return [
    h('div', { class: 'bar' },
      tab('now', 'Now', view === 'now' && !ui.more, () => go('now')),
      tab('chats', 'Chats', view === 'chats' && !ui.more, () => go('chats')),
      // With no project there's no backlog, and today's page is where one begins.
      its ? toBacklog(its, 'tab:backlog', '', ...backlog) : link(says.today(), 'tab:backlog', '', ...backlog),
      tab('more', 'More', ui.more, () => { ui.more = !ui.more; asking.stir(); draw(); })),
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
    link(says.today(), 'moretoday', '', 'Settings, backlog and the rest')),
];

function draw() {
  asking.fresh();
  const at = route(location.hash);
  document.body.dataset.view = at.view;
  ui.project = says.projectAt(at.view, at.view === 'chat' ? kept.conversations.get(at.id)?.project : '', ui.project);
  redraw($('side'), side());
  redraw($('main'), route(location.hash).view === 'chat' ? [] : main());
  chat.draw();
  starter.draw(context);
  redraw($('tabs'), tabs());
  redraw($('more'), sheet());
  asking.drawn();
  document.title = now?.waits.length ? `(${now.waits.length}) ae` : 'ae';
}

/* ---- leaving, coming back, and the start ---- */

const go = (view) => { if (ui.more) shutSheet(); location.hash = view; };

// From one screen to another inside this page. What was seen on Now is said as it's left.
addEventListener('hashchange', async (e) => {
  const from = route(new URL(e.oldURL).hash).view, to = route(location.hash).view;
  ui.more = false;
  ui.menu = ui.hint = '';
  asking.stir();
  if (from === 'decided' && to !== 'decided') decided.leave();
  if (from === 'new' && to !== 'new') starter.leave();
  // New is written in at once, so it's drawn before anything is waited for. With a keyboard the box has it straight
  // away. Not on a phone, where that would bring a keyboard up over the screen.
  if (to === 'new') { draw(); if (!matchMedia('(max-width: 899px)').matches) starter.focus(); }
  if (from === 'now' && to !== 'now' && now && !ui.down) {
    const told = api.post('here', { at: now.at }).catch(() => {});
    if (to !== 'new') await told;
  }
  if (to === 'now' && now && !ui.down) try { now = await askNow() || now; } catch { /* the loop says so */ }
  draw();
  open();
  if (ui.toBox && to === 'chat') {
    ui.toBox = false;
    const box = $('chat').querySelector('textarea');
    box?.focus();
    box?.setSelectionRange(box.value.length, box.value.length);
  }
  if (to !== 'chat') scrollTo(0, 0);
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
  if (ui.menu && !e.composedPath().some((el) => el.classList?.contains('menu') || el.classList?.contains('dots'))) setTimeout(shutMenu);
});
// And so does leaving it with Tab.
addEventListener('keyup', (e) => {
  if (e.key === 'Tab' && ui.menu && !document.activeElement?.closest('.menubox')?.querySelector('.menu')) shutMenu();
});
addEventListener('keydown', (e) => {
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

/** The kit's font is inside its style sheet as data, which the page's policy doesn't load from there. So its bytes are
 *  handed to the browser, which fetches nothing for them. */
async function font() {
  const sheetText = await (await fetch('inter.css')).text();
  const data = sheetText.match(/base64,([A-Za-z0-9+/=]+)/)?.[1];
  if (!data) return;
  const face = new FontFace('Inter Kit', Uint8Array.from(atob(data), (c) => c.charCodeAt(0)), { weight: '100 900' });
  document.fonts.add(await face.load());
}
font().catch(() => { /* the system's font does */ });

api.onKey(() => listen());
draw();
api.unlock().then(listen, () => { ui.down = 'locked'; draw(); });
