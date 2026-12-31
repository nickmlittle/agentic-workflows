// The page: draws what ae keeps, and passes on what the owner says and chooses.

import * as api from './api.js';
import * as asks from './asks.js';
import { $, after, askKey, button, changedLines, clock, day, draft, drafts, folds, fresher, h, homeless, marked, opens, ownWords, patch, prose, redraw, row, narrow, say, small, spin, turned, ui } from './kit.js';
import * as rules from './rules.js';
import { many } from './rules.js';
import { ABOUT_WORK, keyOf, long } from './work-rules.js';
import * as switches from './switch.js';
import * as folders from './folders.js';
import * as designs from './designs.js';
import * as prototypes from './prototypes.js';
import * as alerts from './alerts.js';
import * as health from './health.js';
import * as settings from './settings.js';
import * as work from './work.js';
import * as bar from './bar.js';
import * as beside from './beside.js';
import * as board from './board.js';

const FIRST = 100; // entries of each conversation
const JUST_GONE = 600; // ms after the list of commands or a question went, as long as a double press can take

/* What ae told us, by id */
const kept = { projects: new Map(), conversations: new Map(), sessions: new Map(), decisions: new Map(), design_sets: new Map(), tasks: new Map(), attempts: new Map(), worker_conversations: new Map() };
const talks = new Map(); // conversation -> { entries: Map, earlier, more }
let rev = 0, problem = '';

/* ---- what's there ---- */
const chats = () => [...kept.conversations.values()];
const entriesOf = (id) => [...(talks.get(id)?.entries.values() || [])].sort((a, b) => a.place - b.place);
const sessionOf = (id) => [...kept.sessions.values()].findLast((one) => one.conversation === id);

/** Whoever is open stands in the place of the talk, so nothing in that is seen. */
const covered = () => Boolean(ui.beside) && narrow.matches;
/** All about one conversation, worked out once for each time the page is drawn. */
function look(id) {
  const chat = kept.conversations.get(id), project = kept.projects.get(chat.project), entries = entriesOf(id), session = sessionOf(id);
  const list = rules.items(entries, kept.decisions, session?.state === 'working' && !ui.down);
  // It can't say so itself any more. Once it's back, its own note takes the place of this one.
  if (ui.down === 'down' && session?.state === 'working' && !rules.open(list)) list.push({ id: 'cut', k: 'note', how: 'ae stopped', text: '', at: Date.now(), place: Infinity });
  const folder = project.folders[0] ? homeless(project.folders[0].path) : '';
  const trust = [...kept.decisions.values()].filter((one) => one.conversation === id && one.kind === 'trust').at(-1);
  const p = { id, chat, project, name: project.name, folder, entries, session, list, trouble: ui.down ? null : rules.trouble(entries), refused: trust?.state === 'answered' && trust.choices[0] === 'no', trust };
  p.queue = rules.waiting(entries);
  p.asks = rules.open(list);
  p.working = session?.state === 'working' && !ui.down;
  p.waits = Boolean(p.asks) && typeof p.asks.decision.about.helper !== 'string'; // a helper's question holds up only the helper
  p.helped = !ui.down && rules.helped(entries);
  p.starting = !p.working && !p.trouble && !ui.down && session?.state === 'starting';
  p.fresh = ui.view === id && !covered() ? 0 : rules.unread(entries, chat.seen);
  return p;
}

const keep = (name, one) => { const had = kept[name].get(one.id); if (!had || !(had.rev > one.rev)) kept[name].set(one.id, one); };
function merge(changes) {
  rev = changes.rev;
  for (const name of Object.keys(kept)) for (const one of changes[name] || []) keep(name, one);
  for (const one of [...changes.switches || [], ...changes.opened || []]) keep('decisions', one);
  for (const one of changes.entries || []) {
    if (!talks.has(one.conversation)) talks.set(one.conversation, { entries: new Map(), earlier: 0, more: false });
    talks.get(one.conversation).entries.set(one.id, one);
  }
  // What a worker says is only kept once someone looks at it. Then all of it is fetched.
  for (const one of changes.worker_entries || []) { if (one.by !== 'owner') work.hears(one.conversation); talks.get(one.conversation)?.entries.set(one.id, one); }
}

async function load() {
  const state = await api.get('state');
  for (const all of Object.values(kept)) all.clear();
  talks.clear(); work.clear(); switches.clear(); designs.clear(); health.clear();
  merge(state);
  problem = state.problem;
  await Promise.all([...chats().map((one) => fetchPart(one.id)), work.load()]);
  if (!kept.projects.size) await findFolders();
}
async function fetchPart(id, before) {
  const talk = talks.get(id) || { entries: new Map(), earlier: 0, more: false };
  talks.set(id, talk); // before it's asked for, so that nothing that's said meanwhile is lost
  const part = await api.get('conversation', { id, most: FIRST, ...(before && { before }) }).catch((error) => { if (!talk.entries.size) talks.delete(id); throw error; });
  for (const one of part.entries) if (!talk.entries.has(one.id)) talk.entries.set(one.id, one);
  for (const one of part.decisions) keep('decisions', one);
  talks.set(id, Object.assign(talk, { earlier: part.earlier, more: part.more, there: true }));
}

/** Hears of every change, for as long as the page is open. */
let round = 0;
async function listen() {
  const mine = ++round;
  while (mine === round) {
    try {
      if (!ui.ready) { await load(); ui.ready = true; if (ui.down) { ui.down = ''; prototypes.back(); say('It\'s back.'); } if (!ui.view && !ui.desk && !ui.design && !ui.settings) toAddress(); else if ((ui.desk && !work.fits(ui.desk)) || (ui.beside && !beside.opened()) || (ui.design && !designs.fits(ui.design))) go('', true); else changed(true); alerts.notice(); }
      const before = rev, changes = await api.get('changes', { after: rev });
      if (mine !== round) return;
      if (changes.rev !== before) { await work.follow(changes); if (mine !== round) return; announce(changes); merge(changes); health.follow(changes); designs.wentBack(changes.entries || []); changed(); alerts.notice(); }
    } catch (error) {
      if (mine !== round) return;
      ui.ready = false;
      const down = error instanceof api.Down ? 'down' : error instanceof api.Locked ? 'locked' : 'down';
      if (ui.down !== down) { ui.down = down; changed(); }
      await new Promise((then) => { setTimeout(then, 1500); });
    }
  }
}
const announced = new Set();
function announce(changes) {
  for (const one of changes.decisions) if (one.state === 'open' && !announced.has(one.id)) { announced.add(one.id); const it = work.waiting().find((each) => each.decision.id === one.id); if (one.conversation === ui.view && !ABOUT_WORK.includes(one.kind)) say(`The lead asks: ${rules.heading(one)}`); else if (it) say(`Needs you: ${work.headOf(it)}`); }
  for (const one of changes.design_sets || []) if (one.conversation === ui.view && !kept.design_sets.has(one.id)) say(`There's something to try: ${one.name}`);
  for (const one of changes.sessions) if (one.conversation === ui.view && one.state === 'ready' && kept.sessions.get(one.id)?.state === 'working') say('The lead has answered.');
}

/** Asks ae for something. Says in the hint what went wrong. */
async function tell(name, given) {
  if (ui.hint) { hint(''); changed(); }
  try { return await api.post(name, given); } catch (error) {
    if (error instanceof api.Down || error instanceof api.Locked) { ui.ready = false; ui.down = error instanceof api.Down ? 'down' : 'locked'; }
    hint(ui.desk && ui.down ? '' : error.message || 'ae isn\'t running.'); // on the work it says so already
    changed();
    return null;
  }
}

/* ---- what the owner does ---- */
/* Each with a few words that go on from its name, for its button, and what it does for the list that "/" opens */
const COMMANDS = [
  ['/where', 'things stand', 'Asks the lead where things stand.', () => send('Where do things stand?')],
  ['/more', 'of the answer', 'Asks the lead for what it left out of its last answer.', () => send('Give me the rest of your last answer.')],
  ['/refine', 'the backlog', 'Asks the lead to go through the backlog with you.', () => send('Let\'s refine the backlog.')],
  ['/fresh', 'lead', 'Starts a new lead, for when the conversation gets long. Everything said so far stays on this page. The new lead begins with your decisions, the open tickets and the last messages, and can look up the rest.', async () => { if (look(ui.view).working) hint('Once it\'s finished, or after you stop it.'); else { ui.stuck = true; await tell('fresh', { conversation: ui.view }); } return true; }],
];
async function send(words) {
  const p = look(ui.view), typed = words.trim();
  if (!typed) return true;
  if (typed.startsWith('/')) {
    const one = COMMANDS.find(([name]) => name === typed.toLowerCase());
    if (!one) { hint(`There's no ${typed.split(/\s/)[0]}. There's ${COMMANDS.map(([name]) => name).join(', ')}.`); return false; }
    return one[3]();
  }
  if (!canSend(p)) { hint(`It stays here. Nothing can be sent until ${ui.down ? 'ae is' : 'the lead is'} back.`); return false; }
  if (soundsLikeOne(p, typed)) { hint('That doesn\'t answer the question above. Use its own choices, so that a yes can\'t land on something else.'); place(true); return false; }
  ui.stuck = true; ui.news = 0;
  return Boolean(await tell('say', { conversation: p.id, text: words, once: crypto.randomUUID() }));
}
const soundsLikeOne = (p, typed) => p.asks && rules.likeAnAnswer(typed) && !(['work', 'tickets'].includes(p.asks.decision.kind) && !rules.fromDesign(p.asks.decision)); // an answer to the question that's open
/** The same from beside a design, which ae tells the lead with it. What's in the way, or nothing once it's sent: `then` gets its id. With the same `once` it's the same message, however often it's sent. */
async function sendFrom(id, words, { set, key }, once, then) {
  const p = look(id), typed = words.trim();
  if (typed.startsWith('/')) return 'Commands go in the talk itself.';
  if (!canSend(p)) return `It stays here. Nothing can be sent until ${ui.down ? 'ae is' : 'the lead is'} back.`;
  if (soundsLikeOne(p, typed)) return 'A question is open in the talk, and that sounds like an answer to it. Answer it there, so that a yes can\'t land on something else.';
  const done = await tell('say', { conversation: id, text: words, once, set, key });
  if (!done) return ui.hint || 'ae isn\'t running.';
  if (then) then(done.entry?.id);
  return '';
}
const canSend = (p) => !ui.down && (!p.trouble || p.trouble.how === 'limit');
let answeredAt = 0, answeredTo = '';
async function answer(decision, choices, words = '') {
  if (ui.down || Date.now() - (ui.shown.get(decision.id) || 0) < asks.SETTLES) return false;
  ui.stuck = true;
  const onCard = $('cards').contains(document.activeElement), key = keyOf(decision), done = await tell('answer', { decision: decision.id, ...(choices && { choices }), words });
  if (!done) return false; // what they wrote stays
  answeredAt = Date.now(); answeredTo = decision.id;
  keep('decisions', done.decision); draft(askKey(key), ''); delete ui.own[key];
  work.letGo(); // they're done here, so the page goes on with the work
  if (work.taskOf(decision)) await work.fetchWork(work.taskOf(decision)).catch(() => {});
  changed();
  if (ui.desk) $('view').focus({ preventScroll: true }); else if (onCard && !$('board').hidden) $('cards').focus({ preventScroll: true }); else if (ui.beside && work.taskOf(decision) === ui.beside) $('aname').focus({ preventScroll: true }); else { toBox(); toQuestion(); }
  return true;
}
async function again() {
  if (ui.trying) return;
  const p = ui.view && look(ui.view);
  ui.trying = ui.down || p?.trouble?.how || 'again';
  changed();
  if (ui.down) { ui.ready = false; listen(); } else for (const one of chats()) if (one.id === ui.view || (!ui.view && look(one.id).trouble)) await tell('again', { conversation: one.id });
  setTimeout(() => { ui.trying = ''; changed(); }, 1500);
}
function carryOn() { ui.stuck = true; tell('say', { conversation: ui.view, text: 'Carry on where you stopped.', once: crypto.randomUUID() }); toBox(); }
async function takeBack(entry) {
  const id = ui.view;
  if (!await tell('take_back', { entry: entry.id })) return;
  putBack(id, entry.text);
  if (ui.view === id) box.focus(); else changed();
}
async function addProject(name, folder) {
  name = name.trim();
  if (!name) return 'It needs a name.';
  if ([...kept.projects.values()].some((one) => one.name.toLowerCase() === name.toLowerCase())) return `There's already a ${name}.`;
  try {
    const made = await api.post('project', { name, folders: folder ? [folder] : [], once: crypto.randomUUID() });
    kept.projects.set(made.project.id, made.project); kept.conversations.set(made.conversation.id, made.conversation);
    talks.set(made.conversation.id, { entries: new Map(), earlier: 0, more: false });
    ui.adding = false; ui.other = ''; ui.typed = '';
    go(made.conversation.id);
    return '';
  } catch (error) { return error.message || 'ae isn\'t running.'; }
}
async function findFolders() { try { ui.folders = (await api.get('folders')).folders; } catch { ui.folders = []; } }
/** This page shows a project by its talk. One that ae found by itself has none, and it's made only when they ask for it here. */
const bare = () => [...kept.projects.values()].filter((p) => !chats().some((one) => one.project === p.id));
async function startChat(project) {
  const made = await tell('new_chat', { project, once: `first-${project}` }); // two presses make one
  if (!made) return;
  keep('conversations', made);
  if (!talks.has(made.id)) talks.set(made.id, { entries: new Map(), earlier: 0, more: false });
  go(made.id);
}

/* ---- going to a project, to its work or to what waits ---- */
const parts = () => location.hash.slice(1).split('/').map((one) => { try { return decodeURIComponent(one); } catch { return ''; } });
const addressOf = () => (ui.settings ? ['settings', ui.settings.tab, ui.settings.project] : ui.design ? ['designs', ui.design.set, ui.design.key] : ui.desk ? (ui.desk.what === 'inbox' ? ['inbox', ui.desk.item] : ['work', ui.desk.task, ui.desk.stage]) : [ui.view, ui.beside]).filter(Boolean).map(encodeURIComponent).join('/');
async function toAddress() {
  const [what, one, stage] = parts();
  if (what === 'settings') return settings.goTo(one, stage);
  if (what === 'inbox') return goDesk({ what, item: one || '' }, true);
  if (what === 'work' && one) {
    const desk = { what, task: one, stage: stage || '' };
    if (!work.fits(desk) && kept.tasks.has(one)) await work.fetchWork(one).catch(() => {});
    if (work.fits(desk)) return goDesk(desk, true);
  }
  if (what === 'designs') { const at = location.hash, away = await prototypes.find(one); if (away || location.hash !== at) return null; } // it's tried again once ae is back, or they went elsewhere meanwhile
  if (what === 'designs' && designs.fits({ set: one, key: stage })) return goDesign({ set: one, key: stage });
  if (!kept.conversations.has(what)) return go('', true);
  if (one && !work.loaded().has(one) && kept.tasks.has(one)) await work.fetchWork(one).catch(() => {});
  return one && work.loaded().get(one)?.task.conversation === what ? goBeside(one, true) : go(what, true, { stays: ui.view === what });
}
const noteAddress = (stay) => { if (location.hash.slice(1) !== addressOf()) history[stay ? 'replaceState' : 'pushState'](null, '', addressOf() ? `#${addressOf()}` : location.pathname); };
/** Opens the work or the inbox. */
function goDesk(desk, stay) {
  shut(); menu.left = false;
  const same = ui.desk?.what === desk.what && ui.desk.task === desk.task;
  if (!same || desk.what !== 'inbox') ui.visit.clear();
  ui.view = ui.beside = ''; ui.design = null; ui.settings = null; ui.desk = { ...desk }; ui.hint = ''; ui.ending = false;
  work.settle(ui.desk);
  if (!same) ui.opened = new Set();
  changed(true);
  noteAddress(stay);
  if (!same || (small.matches && desk.what === 'inbox')) $('deskname').focus({ preventScroll: true });
  else if (small.matches) $('view').focus({ preventScroll: true });
  else $(desk.what === 'inbox' ? 'list' : 'steps').querySelector('[aria-current="true"]')?.focus({ preventScroll: true });
}
/** Opens a design to try. From one to another the address only changes, so that "back" leads to the talk. */
function goDesign(design) {
  const was = ui.design;
  shut(); menu.left = false; ui.visit.clear();
  ui.view = ui.beside = ''; ui.desk = null; ui.settings = null; ui.design = { list: was?.list, ...design }; ui.hint = ''; ui.ending = false;
  changed();
  noteAddress(Boolean(was));
  if (!was) $('tryname').focus({ preventScroll: true });
}
/** Opens the settings. They lead back to where the owner came from. */
function goSettings(part) {
  const was = ui.settings, from = was?.from || { view: ui.view, beside: ui.beside, desk: ui.desk };
  shut(); menu.left = false; ui.visit.clear();
  ui.view = ui.beside = ''; ui.desk = null; ui.design = null; ui.settings = { ...part, from }; ui.hint = ''; ui.ending = false;
  changed();
  noteAddress(Boolean(was));
  if (!was) $('setname').focus({ preventScroll: true });
}
function leaveSettings() {
  const { view, desk, beside: its } = ui.settings.from;
  if (desk && work.fits(desk)) goDesk(desk); else if (its && work.loaded().has(its)) goBeside(its); else go(kept.conversations.has(view) ? view : '');
  if (!ui.view && !ui.desk) $('prefs').focus({ preventScroll: true });
}
/** Opens a talk. With `stays` it's there already, and only whoever is beside it changes: what's typed, the place in it and the
 *  keyboard stay as they are. */
function go(id, stay, { task = '', stays = false } = {}) {
  const same = stays && ui.view === id;
  ui.beside = task;
  if (same) { changed(); noteAddress(stay); if (!task) (small.matches ? $('name') : $('say')).focus({ preventScroll: true }); return; }
  shut(); menu.left = false;
  ui.desk = null; ui.design = null; ui.settings = null; ui.visit.clear();
  ui.view = id; ui.placed = ''; ui.opened = new Set(); ui.stuck = true; ui.hint = '';
  if (id) {
    const { seen } = kept.conversations.get(id), entries = entriesOf(id);
    ui.news = seen ? entries.find((one) => one.place > seen && rules.isNews(one))?.place || 0 : 0;
    if (!ui.down) tell('opened', { conversation: id });
  }
  noteAddress(stay);
  changed(true);
  if (!id) return;
  $('say').value = drafts[id] || ''; grow();
  if (!task) (small.matches ? $('name') : $('say')).focus({ preventScroll: true });
  askedFor = ''; toQuestion();
}
/** Opens a piece of work beside the talk with its lead, or in the place of that if there's no room for both. */
function goBeside(task, stay) {
  const one = work.loaded().get(task), lead = one?.task.conversation;
  if (!lead) return;
  const other = ui.beside !== task, here = document.activeElement;
  go(lead, stay, { task, stays: true });
  if (other) say(`${one.task.title} is open.`);
  if (narrow.matches || !here || here === document.body || !here.isConnected || $('board').contains(here)) $('aname').focus({ preventScroll: true });
}
/** To a question that a lead asked in its talk, also one with more said below it. */
function goAsked(id, decision) {
  go(id, false, { stays: ui.view === id });
  const it = current.list.find((each) => each.decision?.id === decision || each.all?.some((one) => one.id === decision)), el = it && drawn.get(it.id)?.el;
  if (!el) return;
  ui.placed = 'asked'; scroll.scrollTop = el.offsetTop - 14; measure();
  el.setAttribute('tabindex', '-1'); el.focus({ preventScroll: true });
}
/** From its row in the bar. Whoever is open there stays open beside its own lead, unless that takes the place of the talk. */
const goLead = (id) => go(id, false, { stays: ui.view === id, task: ui.view === id && !narrow.matches ? ui.beside : '' });
/** Puts words into the box for a lead, and goes there. They aren't sent. */
function toLead(id, words) {
  draft(id, [drafts[id], words].filter(Boolean).join('\n'));
  if (ui.view !== id || narrow.matches) go(id, false, { stays: ui.view === id });
  $('say').value = drafts[id]; grow(); changed();
  $('say').focus({ preventScroll: true });
}
addEventListener('popstate', async () => {
  if (location.hash.slice(1) === addressOf()) return;
  const left = ui.design && designs.setOf(ui.design.set), list = ui.design?.list;
  await toAddress();
  if (left && ui.view === left.conversation) prototypes.backTo(left, list)?.focus();
});

/** What's really on the screen has been seen. ae keeps how far. */
function noteSeen() {
  const chat = kept.conversations.get(ui.view), last = entriesOf(ui.view).at(-1)?.place || 0;
  if (!chat || covered() || document.hidden || ui.down || last <= chat.seen) return;
  chat.seen = last;
  api.post('seen', { conversation: chat.id, place: last }).catch(() => {});
}

/* ---- drawing. Whatever an agent wrote goes in as text, never as HTML ---- */
const until = (trouble) => (trouble?.until ? clock(trouble.until * 1000) : '');

const NOTES = { interrupted: ['-', 'You stopped it.'], failed: ['!', 'Claude Code stopped before it had answered. What you wrote is kept.'], 'ae stopped': ['!', 'Cut off when ae stopped. What you wrote is kept.'], ended: ['!', 'Claude Code closed before it had answered. What you wrote is kept.'], limit: ['-', 'Cut off by the usage limit. It carries on from here afterwards.'] };
const fromLead = (it) => prose(it.text, { copy: it.id, live: it.live });
const DRAW = {
  day: (it) => h('div', { class: 'day' }, it.text),
  new: () => h('div', { class: 'new' }, 'New'),
  earlier: (it) => h('div', { class: 'note' }, it.n ? `${many(it.n, 'earlier message')}.` : 'There\'s more before this.', button(`Show ${it.n ? Math.min(it.n, 60) : 60} more`, () => earlier()), it.n > 60 && button('From the beginning', () => earlier(true))),
  empty: (it) => h('div', {}, banner(), h('div', { class: 'prose' }, h('p', {}, it.text))),
  me: (it) => h('div', { class: 'said me', title: clock(it.at) }, h('span', { class: 'by', 'aria-hidden': 'true' }, '>'), h('div', { class: 'words' }, h('span', { class: 'unseen' }, 'You: '), it.text)),
  lead: (it, p, its) => (its?.worker ? h('div', { class: 'said', title: clock(it.at) }, h('span'), prose(it.text, { live: it.live })) : h('div', { class: 'row', title: clock(it.at) }, h('span', { class: 'dot says', 'aria-hidden': 'true' }), fromLead(it))),
  act: (it, p, its) => (its?.worker ? workersActs(it) : h('div', { class: 'acts' }, it.steps.length ? rules.apart(it.steps).map((one) => (one.fold ? drawFold(one) : drawStep(one.step, p))) : row('going', 'Thinking…'))),
  took: (it) => h('div', { class: 'took' }, row(null, `Took ${long(it.secs)} · done ${clock(it.at)}`)),
  flow: (it) => marked('·', '', h('div', { class: 'note' }, it.text)),
  note(it, p) {
    const [mark, usual] = NOTES[it.how] || NOTES.failed, words = p.session?.tool === 'codex' ? usual.replace('Claude Code', 'Codex') : usual;
    return marked(mark, mark === '!' ? 'bad' : '', h('div', { class: 'note' }, words, it.text && it.how !== 'interrupted' && ` ${it.text}`, rules.canCarryOn(p.list, it) && !p.working && !p.queue.length && canSend(p) && button('Carry on', carryOn)));
  },
  fresh: (it) => marked('-', '', opens(it.id, 'A fresh lead took over, with everything on record', 'What it was told', h('div', { class: 'brief' }, it.told.split('\n\n').map((part) => { const [head, ...rest] = part.split('\n'); return rest.length ? h('section', {}, h('h3', {}, head), prose(rest.join('\n'))) : h('p', {}, head); })))),
  kept: ({ id, decision }) => marked('✓', '', opens(id, `Written down: ${decision.question}`, 'Show', h('div', { class: 'did' }, h('p', {}, 'You said, without being asked:'), h('pre', {}, decision.words)))),
  ask: drawAsk,
  set: drawSet,
  designs: (it) => designs.draw(it),
  shown: (it) => designs.drawShown(it),
  dropped: (it) => designs.drawDropped(it),
  picked: (it) => designs.drawPicked(it),
  work:(it) => work.drawProposed(it),
};
/** What a worker did, in one line that opens. */
function workersActs(it) {
  const last = it.steps.at(-1), mark = h('span', { class: 'mark', 'aria-hidden': 'true' }, it.live ? spin() : '·'); // ✓ at a piece of work is for what ae checked
  if (!last) return h('div', { class: 'said' }, mark, h('div', { class: 'note' }, 'Thinking'));
  const head = it.live ? doing(last) : `${rules.sumUp(it.steps)}${it.secs ? `, ${it.secs}\u00a0s` : ''}`;
  return h('div', { class: 'said' }, mark, h('div', {}, opens(it.id, head, 'Show', h('ol', { class: 'did' }, it.steps.map((one) => h('li', {}, h('span', {}, rules.DID[one.what] || 'Used'), h('div', {}, one.about, one.state === 'failed' && h('span', { class: 'res bad' }, ' · didn\'t work'), one.out && h('pre', {}, one.out))))))));
}
const doing = (step) => `${rules.DOING[step.what] || 'Using'} ${rules.oneLine(step.about).slice(0, 200)}`;
/* A lead's steps. What a result shows is only cut here: ae keeps all of it, and "show" has it */
const toggle = (key, open, flip, words) => h('button', { type: 'button', class: 'showit', 'data-f': key, 'aria-expanded': String(open), onclick: flip }, words);
/** One line for what belongs together. It opens to each of them. */
const drawFold = ({ id, fold }) => folds(id, (open, flip) => {
  const parts = rules.sums(fold).map((one) => (one.bold ? h('b', {}, one.bold) : one.text));
  if (fold.some((one) => one.state === 'going')) return row(null, h('span', { class: 'showit' }, parts, '…'));
  return row(null, toggle(id, open, flip, [parts, ' · ', h('u', {}, open ? 'close' : 'show')]), open && h('div', { class: 'each' }, fold.map((one) => h('div', {}, `${rules.DID[one.what] || 'Used'} ${one.about}`, drawOut(one)))));
});
const more = (id, out, open, flip) => toggle(id, open, flip, open ? h('u', {}, 'show less') : [out.rest ? `… +${many(out.rest, 'line')} · ` : '… · ', h('u', {}, 'show')]);
/** What came of a step in such a line, cut like any other result. */
const drawOut = (step, id = `${step.id}+`) => folds(id, (open, flip) => {
  const out = rules.cutShort(step.out);
  return out.text && h('div', { class: 'result' }, h('div', {}, h('pre', {}, open ? step.out.replace(/\s+$/, '') : out.text), out.more && more(id, out, open, flip)));
});
/** What the owner did with the question that this step had to ask, if it's that one: '', 'open' or 'no'. */
function askedOf(step, p) {
  const its = p.list.map((it) => it.decision).find((one) => one?.kind === 'permission' && one.question === step.about && Date.parse(one.asked) >= step.at);
  return its?.state === 'open' ? (step.state === 'going' ? 'open' : '') : its?.state === 'answered' && its.choices[0] === 'no' && step.state === 'failed' ? 'no' : '';
}
/** What it did: its name and what it was about, and below that what came of it. */
const drawStep = (step, p) => folds(step.id, (open, flip) => {
  const kept = rules.keptShut(step), asked = askedOf(step, p), failed = step.state === 'failed' && !kept && !asked, going = step.state === 'going';
  const about = rules.cutShort(step.what === 'notes' ? 'the project\'s notes' : step.about, 2), out = rules.cutShort(kept || asked ? '' : step.out), cut = about.more || out.more;
  const came = asked === 'open' ? 'Waits for you' : going ? 'Running…' : asked === 'no' ? 'You said no' : kept ? ['Read nothing. ae kept ', h('code', {}, kept), ' shut. By its name it may hold sign-ins or keys. ae doesn\'t let the lead read such files in a folder that you opened for it.'] : step.state === 'cut off' ? 'Cut off' : failed && !out.text ? 'It didn\'t work' : '';
  return row(asked === 'open' ? 'asks' : going ? 'going' : failed ? 'failed' : kept || asked || step.state === 'cut off' ? 'no' : 'ok',
    h('div', { class: 'act' }, h('b', {}, rules.STEP[step.what] || rules.DID[step.what] || 'Use'), failed && h('span', { class: 'unseen' }, ' didn\'t work'), about.text && ['(', open ? step.about : about.text, ')']),
    (came || out.text || cut) && h('div', { class: `result ${failed ? 'failed' : ''}` }, h('div', {}, came && h('div', { class: kept ? 'note' : 'is' }, came), out.text && h('pre', {}, open ? step.out.replace(/\s+$/, '') : out.text), cut && more(step.id, out, open, flip))));
});
const banner = () => h('pre', { class: 'banner', 'aria-hidden': 'true' }, '  __ _  ___\n / _` |/ _ \\\n| (_| |  __/\n \\__,_|\\___|');

/** `its` says whose question it is, if it's not the lead's: { who, folder }. */
function drawAsk(it, p, its = {}) {
  if (it.decision.kind === 'switch') return switches.draw(it);
  const { decision } = it, { kind, about } = decision, head = rules.heading(decision, its.who), folder = kind === 'trust' ? about.folders.map(homeless).join(', ') : its.folder ?? p?.folder ?? '';
  if (!ui.shown.has(decision.id)) ui.shown.set(decision.id, Date.now());
  const elsewhere = kind === 'permission' && about.what === 'run' && about.where;
  const where = kind === 'trust' ? 'Say yes if you know where everything in it came from. You\'re asked once for each folder.' : kind !== 'permission' ? '' : its.who ? `${about.what === 'edit' ? `It writes in ${folder}` : elsewhere ? 'It runs there' : `It runs in ${folder}`}, as you.` : its.worker ? '' : about.what === 'edit' ? `In the folder ae keeps for ${p.name}. Nothing else changes.` : rules.sure({ ...about, where: elsewhere }, folder || `the folder ae keeps for ${p.name}`);
  const exact = kind === 'trust' ? folder : kind === 'permission' ? (about.what === 'edit' ? rules.inPlace(decision.question) : decision.question) : '';
  const replaced = decision.replaces && kept.decisions.get(decision.replaces);
  const before = decision.replaces && h('p', { class: 'muted' }, replaced ? `Now it's: ${replaced.question} ${rules.answered(replaced)}. ` : 'This would change something you decided before. ', `Why change it: ${decision.replaces_why}`);
  if (decision.state === 'withdrawn') return marked('-', '', opens(it.id, `Not answered: ${exact || head}`, 'Show', h('div', { class: 'did' }, h('p', {}, head), h('p', { class: 'muted' }, decision.why))));
  if (decision.state === 'answered') {
    const no = decision.choices?.[0] === 'no';
    if (kind === 'trust' && no) return marked('-', '', h('div', { class: 'note' }, `You don't trust ${folder}, so there's no lead here. What you write is kept.`, p.trust === decision && button('Ask me again', again)));
    const made = decision.outcome?.made, short = made?.state === 'failed' && ` · ae couldn't make all of it: ${made.why}`;
    const line = kind === 'plan' ? `${no ? 'Not now' : 'You agreed'}: ${about.outcome}${short || ''}` : kind === 'trust' ? `You trust ${folder}` : kind === 'permission' ? `${{ yes: 'Yes', always: 'Yes, and always here', opens: 'Yes, and from now on in its folder', no: 'No' }[decision.choices[0]]}: ${rules.inOneLine(exact)}` : `${head} ${rules.answered(decision)}`;
    return marked(no ? '-' : '✓', '', opens(it.id, line, 'Show', h('div', { class: 'did' }, h('p', {}, head), kind === 'plan' && drawPlan(decision), exact && h('pre', {}, exact), about.detail && h('pre', {}, about.detail), decision.words && h('p', {}, `You wrote: ${decision.words}`), before, about.opens && decision.choices?.[0] === 'opens' && h('p', { class: 'muted' }, 'The folder: ', h('code', {}, homeless(about.opens))), about.means && h('p', {}, about.means), about.reason ? h('p', { class: 'muted' }, `Why it was recommended: ${about.reason}`) : decision.pick_why && h('p', { class: 'muted' }, `Its reason for its pick: ${decision.pick_why}`), where && h('p', { class: 'muted' }, where))));
  }
  const writes = about.what === 'edit', permits = kind === 'permission', looks = permits && !writes;
  const small_ = { always: about.always && `Any command that starts with ${about.always}, in this project only.`, opens: about.opens && ['For good: all that\'s in ', h('code', {}, homeless(about.opens)), ', also what\'s added later. Only this project\'s lead, and only reading. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys, by their names, stay shut. You can take it back at the top of this page.'], no: permits && (writes && !its.who ? 'It stays in this conversation.' : 'It carries on without.') };
  const detail = (one) => (['question', 'plan'].includes(kind) ? one.detail : small_[one.id]);
  const picked = about.reason ? ' · recommended' : ' · the lead\'s pick'; // one from before has no reason of someone else's
  const label = (one) => (permits ? { yes: writes ? 'Yes, write it' : 'Yes, this once' }[one.id] || one.label : one.label);
  const own = kind === 'question' && !decision.replaces && !decision.many && decision.options.length > 0, asked = { about: [decision.question, about, decision.options, decision.replaces], box: !its.who && Boolean(ui.view) };
  const list = decision.many ? drawTicks(decision, asked) : decision.options.length > 0 && asks.answers(decision.id, [...decision.options.map((one) => ({ id: one.id, words: [label(one), decision.pick.includes(one.id) && h('span', { class: 'pick' }, picked)], detail: [detail(one), decision.pick.includes(one.id) && decision.pick_why && h('span', { class: 'why' }, decision.pick_why)].filter(Boolean), then: () => answer(decision, [one.id]) })),
    ...(own ? [{ id: 'own', words: 'Something else', open: turned(decision.id), then: () => { ui.own[decision.id] = !turned(decision.id); changed(); document.querySelector(`[data-f="${askKey(decision.id)}words"]`)?.focus(); } }] : [])], asked);
  const words = kind === 'question' && !decision.replaces && (turned(decision.id) || !decision.options.length) && ownWords(askKey(decision.id), 'Your answer', 'Answer', (text) => answer(decision, null, text), true);
  return h('div', { class: `ask asks ${permits ? 'permits' : ''}`, role: 'group', 'aria-label': head }, marked('●', 'you', h('h3', {}, permits ? TO_DO[about.what] || 'Do something' : head), h('div', { class: 'body' },
    about.helper && h('p', { class: 'why' }, `${(its.who || 'the lead').replace(/^t/, 'T')} started it for: `, h('code', {}, about.helper)), looks && about.detail && h('p', { class: 'why' }, 'Its reason: ', h('q', {}, about.detail)),
    exact && h('pre', { class: 'exact' }, exact), writes && about.detail && h('pre', { class: 'lines' }, changedLines(about.detail.split('\n'))),
    looks && drawPlainly(about, where), looks && about.note && h('p', {}, about.note), elsewhere && h('p', {}, h('b', {}, 'In another folder: '), h('code', {}, homeless(elsewhere))), kind === 'trust' && h('p', {}, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'), about.means && h('p', {}, about.means), before, kind === 'plan' && drawPlan(decision), !looks && where && h('p', { class: 'why' }, where), permits && h('p', { class: 'may' }, head), list, words)));
}
/** What the owner is asked to agree to. What wasn't in what they were asked last is marked, and another chat that it came from is named. */
function drawPlan({ about, conversation }) {
  const open = new Map(about.open.map((one) => [one.id, one.what]));
  const some = about.new.length < about.agreed.length + about.tickets.length + about.open.length;
  const note = (one, more) => {
    const from = one.chat !== conversation && kept.conversations.get(one.chat)?.title;
    const words = [...more, some && about.new.includes(one.id) && 'just added', from && `from “${from}”`].filter(Boolean).join(' · ');
    return words && h('span', { class: 'muted' }, ` · ${words}`);
  };
  const part = (title, list, words, more = () => []) => list.length > 0 && h('div', { class: 'prose' }, h('p', {}, h('strong', {}, title)), h('ul', {}, list.map((one) => h('li', {}, h('span', {}, words(one), note(one, more(one)))))));
  const waits = (one) => one.waits.filter((id) => open.has(id)).map((id) => `waits for: ${open.get(id)}`);
  return [
    part('Agreed', about.agreed, (one) => one.what),
    part(many(about.tickets.length, 'ticket'), about.tickets, (one) => one.title, (one) => [!one.ticket ? 'new' : one.text ? `#${one.ticket}` : `#${one.ticket}, from the backlog`, ...waits(one)]),
    part('Still open', about.open, (one) => one.what),
    h('p', {}, `About ${many(about.hours, 'hour')}.`, about.tickets.some((one) => waits(one).length) && ' What waits starts once you\'ve decided it.'),
    about.elsewhere && h('p', { class: 'why' }, 'Its epic says it\'s in progress, though not from here. Look that nobody else is at it.'),
  ];
}
const TO_DO = { run: 'Run a command', edit: 'Write a file', web: 'Look at an address', read: 'Read a file', search: 'Search' };
/** What a command does, in ae's words. What's from the command itself looks like code, so that it can't pass for ae's. */
function drawPlainly({ what, plainly, may_show: shows }, where) {
  const out = plainly && rules.outside({ what, plainly }), code = (text) => h('code', {}, text), spaced = (parts) => parts.flatMap((one, i) => (i ? [' ', one] : [one]));
  return [h('p', { class: 'why' }, plainly?.does.map((line) => [h('span', {}, spaced(line.map((one) => one.words || code(one.name)))), '. ']), out && ['Outside the project: ', spaced(out.folders.map((one) => code(homeless(one)))), '. ', out.after, ' '], where),
    plainly && shows && h('p', {}, h('b', {}, 'A yes could show it sign-ins and keys. '), 'In ', code(homeless(shows)), ' there may be files that usually hold them. ae keeps those shut when the lead reads there by itself, but can\'t for this.')];
}
const ticks = (decision) => { if (!ui.ticked.has(decision.id)) ui.ticked.set(decision.id, new Set(decision.pick)); return ui.ticked.get(decision.id); };
/** One that can be ticked, as an answer of its question. It changes nothing before they're approved. */
const tickRow = (decision, id, words, more = {}) => { const on = ticks(decision); return { id, words, ticked: on.has(id), then: () => { if (on.has(id)) on.delete(id); else on.add(id); changed(); }, ...more }; };
function drawTicks(decision, asked) {
  const on = ticks(decision);
  return [decision.pick_why && h('p', { class: 'why' }, `${decision.about.reason ? 'Ticked is what\'s recommended' : 'The lead ticked its own pick'}: ${decision.pick_why}`), asks.answers(decision.id, [...decision.options.map((one) => tickRow(decision, one.id, one.label, { detail: one.detail })),
    { id: '+yes', f: `${decision.id}yes`, words: on.size ? `Choose ${on.size === 1 ? 'this one' : `these ${on.size}`}` : 'Nothing is ticked', off: !on.size, then: () => answer(decision, decision.options.map((one) => one.id).filter((id) => on.has(id))) }, { id: '+none', words: 'None of them', then: () => answer(decision, []) }], asked)];
}
function drawSet(it, p) {
  const { decision } = it, set = rules.set(decision), on = ticks(decision), open = set.state === 'open', busy = p.working || Boolean(ui.down);
  const result = (row) => (row.res === 'made' ? ['✓', '', ''] : row.res === 'failed' ? ['!', 'bad', ` · not made, ${row.problem.replace(/\.$/, '')}`] : row.res ? ['', '', ''] : ['-', '', ' · left as it was']);
  const line = (row) => { const [mark, cls, words] = result(row); return [h('span', { class: `box mark ${cls}`, 'aria-hidden': 'true' }, ' ', mark || spin()), h('span', { class: 'what' }, h('b', {}, row.what), ` ${row.title}`, h('span', { class: `res ${cls}` }, words, row.made.length > 0 && ` · it's ${row.made.join(', ')}`))]; };
  const rest = (row) => [row.designs && h('div', {}, row.designs === 'none' ? `Not for the designs there are: ${row.beside.map((one) => `"${one}"`).join(', ')}.` : `For the designs "${row.designs}".`), opens(`${it.id}${row.id}+`, row.why, 'Exact change', h('dl', { class: 'was' }, h('dt', {}, 'Now'), h('dd', {}, row.now), h('dt', {}, 'Then'), h('dd', {}, row.then)))];
  const list = !open && h('ul', { class: 'changes' }, set.rows.map((row) => h('li', { class: row.chosen ? '' : 'off' }, line(row), h('div', { class: 'rest' }, rest(row)))));
  const all = set.rows.length;
  if (open) return h('div', { class: 'ask asks', role: 'group', 'aria-label': set.name }, marked('●', 'you', h('h3', {}, `${set.name}: ${many(all, 'ticket change')}`), h('div', { class: 'body' }, set.why && h('p', { class: 'why' }, set.why),
    asks.answers(decision.id, [...set.rows.map((row) => tickRow(decision, row.id, [h('b', {}, row.what), ` ${row.title}`], { more: rest(row) })),
      { id: '+yes', f: `${decision.id}yes`, words: !on.size ? 'Nothing is ticked' : on.size === all ? (all === 1 ? 'Approve it' : `Approve all ${all}`) : `Approve ${on.size}, leave ${all - on.size} out`, detail: p.working && 'Once the lead has finished.', off: !on.size || busy, then: () => answer(decision, set.rows.map((row) => row.id).filter((id) => on.has(id))) }, { id: '+none', words: 'None of them', off: Boolean(ui.down), then: () => answer(decision, []) }], { about: decision.about, box: Boolean(ui.view) }),
    h('p', { class: 'why' }, 'Such as "leave out 12". Only what you approve is made.'))));
  if (set.state === 'none') return marked('-', '', opens(it.id, `${set.name}: none of them. Nothing changed`, 'Show', list));
  if (set.state === 'replaced') return marked('-', '', opens(it.id, `${set.name}: replaced by a newer set. Nothing changed`, 'Show', list));
  if (set.state === 'making') return h('div', { class: 'ask' }, marked(spin(), '', h('h3', {}, `${set.name}: making ${many(set.chosen, 'change')}`), h('div', { class: 'body' }, list)));
  if (!set.failed) return marked('✓', '', opens(it.id, `${set.name}: ${set.made === all ? `all ${all}` : `${set.made} of ${all}`} made`, 'Show', list), rules.onYour(decision) && h('div', { class: 'note' }, `Made ${rules.onYour(decision, rules.IN_THE_TALK)}`));
  const retry = async () => { for (const row of set.rows) if (row.res === 'failed') await tell('retry', { decision: decision.id, part: row.id }); };
  return h('div', { class: 'ask' }, marked('!', 'bad', h('h3', {}, `${set.name}: ${set.made} made, ${set.failed} not`), h('div', { class: 'body' }, list, h('div', { class: 'do' }, button(set.failed === 1 ? 'Try that one again' : `Make the other ${set.failed}`, retry, 'solid', { disabled: busy })))));
}
function field(label, name, take) {
  const wrong = h('p', { role: 'alert' }), box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': 'field', oninput: () => { ui.typed = box.value; } });
  box.value = ui.typed;
  return h('form', { class: 'field', onsubmit: async (e) => { e.preventDefault(); wrong.textContent = await take(box.value.trim()); } }, h('label', {}, label, box), h('button', { type: 'submit', class: 'solid' }, name), wrong);
}

/* What's in the way. [mark, heading, words, button] */
const WRONG = {
  down: () => ['bad', 'ae isn\'t running', [`What you see is saved, and so is what you write. ${work.goingOn() ? 'The work stopped with it, and its files are kept. ' : ''}To start it again, type `, h('code', {}, 'ae app'), ' in a terminal. This page carries on by itself once it\'s back.'], 'Try again'],
  locked: () => ['bad', 'ae was started again', ['This page is from before that. Type ', h('code', {}, 'ae app'), ' in a terminal. It opens a new page, and this one carries on too.'], 'Try again'],
  missing: () => ['bad', 'Claude Code isn\'t on this laptop', ['The lead needs it to answer. Install it from claude.com/claude-code, then check again. What was said before is all here.'], 'Check again'],
  'signed out': () => ['bad', 'Claude Code is signed out', ['Type ', h('code', {}, 'claude'), ' in a terminal and sign in there. ae never sees your password.'], 'Check again'],
  limit: (one) => ['', `Claude's usage limit is reached${until(one) && ` until ${until(one)}`}`, [`You can go on writing. It waits here and goes ${until(one) ? `at ${until(one)}` : 'once that\'s over'}, and so does what was cut off.`], 'Try now'],
  'no folder': (one) => ['bad', 'The project\'s folder isn\'t there', [one.text], 'Check again'],
  elsewhere: (one) => ['bad', 'This lead is open somewhere else', [one.text], 'Check again'],
  "can't start": (one) => ['bad', 'The lead can\'t start', [one.text], 'Try again'],
};
function wrong(how) {
  const [cls, head, words, press] = WRONG[how.how](how);
  return h('section', { class: 'wrong' }, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, cls ? '!' : '-'), h('div', {}, h('h3', {}, head), h('p', {}, words), button(ui.trying ? 'Trying...' : press, again, 'solid', { disabled: Boolean(ui.trying), 'data-f': 'again' })));
}

/** The top, and what the first page has besides the bar: what's in the way, and adding a project. */
function drawPlaces(all) {
  const waits = work.waiting(), you = waits.length, others = waits.filter((one) => one.conversation !== ui.view).length, home = !ui.view && !ui.desk && !ui.design && !ui.settings;
  document.title = you ? `ae (${you})` : 'ae';
  bar.draw();
  const how = ui.down ? { how: ui.down } : all.map((p) => p.trouble).find((one) => one && ['missing', 'signed out', 'limit'].includes(one.how)), slim = current && bar.summary(current.id);
  if (fresher('slim', [slim, ui.view])) { $('slim').hidden = !slim; if (slim) $('slim').replaceChildren(h('span', {}, slim[0], slim[1] > 0 && [', ', h('b', {}, `● ${slim[1]} need${slim[1] === 1 ? 's' : ''} you`)]), h('u', {}, 'See them')); }
  const some = all.length + bare().length; // a project without a chat is one too
  if (!fresher('places', [some, home, others, how, ui.adding, ui.other, ui.trying, ui.folders, ui.ready, problem, you, ui.desk?.what])) return;
  $('count').replaceChildren(!ui.ready && !some ? '' : some ? many(some, 'project') : 'no projects yet');
  $('tray').hidden = !you && ui.desk?.what !== 'inbox'; $('tray').textContent = you ? `${you} need${you === 1 ? 's' : ''} you` : 'Nothing needs you';
  $('every').hidden = you < 2 || ui.desk?.what === 'inbox';
  $('back').textContent = others ? `< ${others} need${others === 1 ? 's' : ''} you` : '< All';
  $('back').classList.toggle('you', others > 0);
  $('tree').hidden = !some;
  redraw($('downs'), !some && banner(), home && how && wrong(how), problem && h('p', { class: 'muted' }, problem));
  redraw($('adds'), home && ui.ready && h('div', { id: 'add' }, ui.adding || !some ? drawAdd(some) : button('Add a project', async () => { await findFolders(); ui.adding = true; changed(); $('places').querySelector('.choices button')?.focus(); })));
}
const ALT = /mac/i.test(navigator.platform || '') ? 'Option' : 'Alt';
function drawAdd(some) {
  const turn = (to) => () => { ui.other = ui.other === to ? '' : to; ui.typed = ''; changed(); $('places').querySelector('.field input')?.focus(); };
  const wrongAdd = h('p', { class: 'muted', role: 'alert' });
  return [h('h2', {}, some ? 'Add a project' : 'What would you like to work on?'), !some && h('div', { class: 'prose' }, h('p', {}, `Each project has a lead: someone to think with, who knows where things stand and keeps what you agree.${ui.folders.length ? ' These folders are on this laptop.' : ''}`)),
    h('div', { class: 'choices' }, ui.folders.map(({ name, path }) => h('button', { type: 'button', 'data-f': `add${path}`, onclick: async () => { wrongAdd.textContent = await addProject(name, path); } }, h('span', {}, name, h('small', {}, homeless(path))))),
      h('button', { type: 'button', 'data-f': 'addfolder', 'aria-expanded': String(ui.other === 'folder'), onclick: turn('folder') }, h('span', {}, 'Another folder'))), wrongAdd,
    ui.other === 'folder' && field('Where it is, such as ~/Projects/my-app', 'Add it', (path) => (/^(~|\/|[a-z]:[\\/])/i.test(path) && rules.lastPart(path) !== '~' && rules.lastPart(path) ? addProject(rules.lastPart(path), path) : 'Start it with ~/ or /, and end it with the folder.')),
    h('div', { class: 'choices' }, h('button', { type: 'button', 'data-f': 'addname', 'aria-expanded': String(ui.other === 'name'), onclick: turn('name') }, h('span', {}, 'Something without a folder', h('small', {}, 'A move, a report, a trip. It needs no code.')))),
    ui.other === 'name' && field('What it\'s called', 'Add it', (name) => addProject(name, '')),
    some > 0 && button('Never mind', () => { ui.adding = false; ui.other = ''; changed(); })];
}

/* The conversation: only what changed is drawn again */
let drawn = new Map();
const scroll = $('scroll');
function rows(p) {
  const talk = talks.get(p.id), list = [];
  if (talk?.more) list.push({ id: 'earlier', k: 'earlier', n: talk.earlier });
  const open = p.list.filter((it) => it.decision?.state === 'open'), times = rules.took(p.list, p.working); // what's open stands at the end, right above the box, also when more is said meanwhile
  let was = '', news = false;
  for (const it of p.list) {
    if (it.id === 'thinking' || open.includes(it)) continue; // the first is the line above the box
    const d = it.id === 'cut' ? was || day(Date.now()) : day(it.at);
    if (d !== was) list.push({ id: `day${d}`, k: 'day', text: d });
    was = d;
    if (ui.news && !news && it.place >= ui.news) { news = true; list.push({ id: 'new', k: 'new' }); }
    list.push(it);
    if (times.has(it.id)) list.push({ id: `took${it.id}`, k: 'took', secs: times.get(it.id), at: it.at });
  }
  list.push(...open);
  if (!p.list.length && ui.ready) list.push({ id: 'empty', k: 'empty', text: `Nothing said yet. Tell the lead what ${p.name} is for, or just start with what's on your mind.` });
  return list;
}
function drawLog(p, all) {
  const held = all && heldCopy(), was = held && held.getBoundingClientRect().top;
  if (all) { drawn = new Map(); $('log').replaceChildren(); }
  const list = rows(p), keep = new Set(list.map((it) => it.id)), end = p.list.at(-1), tall = !all && p.asks && ui.placed === p.asks.id && drawn.get(p.asks.id)?.el, stood = tall && tall.offsetTop;
  const said = p.list.filter((it) => it.decision?.kind === 'permission').map(({ decision: { id, state, choices } }) => [id, state, choices]);
  let grew = all, before = null;
  for (const [key, one] of drawn) if (!keep.has(key)) { one.el.remove(); drawn.delete(key); grew = true; }
  for (const it of list) {
    // Designs are only drawn again for another version: each time opens them again
    const ask = it.decision?.state === 'open', sig = JSON.stringify(it.k === 'designs' ? designs.sigOf(it.set) : [it, it.k === 'act' && said, ['shown', 'dropped', 'picked'].includes(it.k) && designs.sigOfNote(it), it === end, p.refused, p.working, p.queue.length > 0, ui.down, p.trouble?.how, ask && turned(it.decision.id), ask && [...ticks(it.decision)], it.k === 'work' && work.sigOfAsk(it.decision), it.decision?.kind === 'switch' && [ask && switches.sigOf(it.decision.project), rules.switched(kept.decisions.values(), it.decision.project).map((one) => one.id)]]), had = drawn.get(it.id);
    if (ask && !ui.shown.has(it.decision.id)) ui.shown.set(it.decision.id, Date.now());
    if (!had) {
      const el = h('li', { class: it.k === 'day' ? 'day' : null }, it.k === 'day' ? it.text : DRAW[it.k](it, p));
      if (before) before.after(el); else $('log').prepend(el);
      drawn.set(it.id, { el, sig }); grew = true; before = el;
      continue;
    }
    if (before ? before.nextSibling !== had.el : $('log').firstChild !== had.el) { if (before) before.after(had.el); else $('log').prepend(had.el); }
    if (had.sig !== sig) {
      const old = it.k === 'lead' && had.el.querySelector('.prose');
      if (old) patch(old, fromLead(it)); else redraw(had.el, DRAW[it.k](it, p));
      had.sig = sig; grew = true;
    }
    before = had.el;
  }
  const again = held && $('log').querySelector(`[data-f="${CSS.escape(held.dataset.f)}"]`);
  if (again) { again.focus({ preventScroll: true }); scroll.scrollTop += again.getBoundingClientRect().top - was; } // there may be less above it now
  if (tall && tall.offsetTop !== stood) scroll.scrollTop += tall.offsetTop - stood; // what's said meanwhile comes in above it
  if (grew) place();
}
let current = null; // the project on screen, as last drawn
const tail = () => (current?.asks ? drawn.get(current.asks.id)?.el : null);
/** The Copy button that has the keyboard. */
const heldCopy = () => (document.activeElement?.closest('#log .block') ? document.activeElement : null);
/** Scrolls there, but only as far as that button stays in view, unless they had scrolled on past it themselves. */
function scrollsTo(to) {
  const at = heldCopy()?.getBoundingClientRect(), view = scroll.getBoundingClientRect(), from = scroll.scrollTop - view.top;
  scroll.scrollTop = at && at.bottom > view.top ? Math.min(Math.max(to, from + at.bottom + 14 - scroll.clientHeight), from + at.top - 14) : to;
}
/** Keeps to the end while they're there. A question taller than the window is shown from its top, once. */
function place(force) {
  if ((!ui.stuck || ui.placed === 'asked') && !force) { measure(); return; } // what they went to stays, until they go on from there
  const el = tail(), key = el && current.asks.id, news = ui.news && drawn.get('new')?.el;
  if (el && el.offsetHeight > scroll.clientHeight - 60) { if (force || ui.placed !== key) scrollsTo(el.offsetTop - 14); ui.placed = key; }
  else if (news && ui.placed !== 'new' && scroll.scrollHeight - news.offsetTop > scroll.clientHeight) { scrollsTo(news.offsetTop - 14); ui.placed = 'new'; }
  else if (!(news && ui.placed === 'new')) scrollsTo(scroll.scrollHeight);
  measure();
}
function measure() {
  const el = tail(), near = scroll.scrollHeight - scroll.scrollTop - scroll.clientHeight < 80, box = el?.getBoundingClientRect(), view = scroll.getBoundingClientRect();
  const seen = box && box.top < view.bottom - 80 && box.bottom > view.top + 40, you = Boolean(el && !seen);
  ui.stuck = near || Boolean(seen);
  if (near && ['new', 'asked'].includes(ui.placed)) ui.placed = '';
  $('latest').hidden = you ? false : near || Boolean(seen);
  $('latest').textContent = you ? 'It needs you' : 'Back to the latest';
  $('latest').classList.toggle('you', you);
}
scroll.addEventListener('scroll', measure, { passive: true });
$('latest').onclick = () => { ui.stuck = true; ui.placed = ''; ui.news = 0; const el = tail(); scroll.scrollTop = el ? el.offsetTop - 14 : scroll.scrollHeight; measure(); toBox(); };
/** More of what a worker did, from before what's shown. */
async function earlierOf(id) { try { await fetchPart(id, Math.min(...[...talks.get(id).entries.values()].map((one) => one.place))); changed(); } catch { /* ae isn't running, and the page says so */ } }
async function earlier(whole) {
  const id = ui.view, talk = talks.get(id), from = scroll.scrollHeight - scroll.scrollTop;
  try { do await fetchPart(id, Math.min(...[...talk.entries.values()].map((one) => one.place))); while (whole && talk.more && ui.view === id); } catch { return; }
  if (ui.view !== id) return;
  ui.stuck = false;
  changed();
  scroll.scrollTop = scroll.scrollHeight - from;
  $('log').querySelector('button')?.focus({ preventScroll: true });
}

const STATES = { down: 'not running', locked: 'not running', missing: 'can\'t start', 'signed out': 'signed out', 'no folder': 'can\'t start', elsewhere: 'open elsewhere', "can't start": 'can\'t start' };
const inWay = (how) => STATES[how.how] || (until(how) ? `waits until ${until(how)}` : 'waits');
function drawDock(p) {
  const how = ui.down ? { how: ui.down } : p.trouble, limit = how?.how === 'limit', asks = Boolean(p.asks);
  const both = asks && !p.waits && p.working && !how; // a helper asks, and the lead itself goes on
  const state = how ? inWay(how) : asks ? `waits for you${both && !small.matches ? ', and at work' : ''}` : p.starting ? 'getting ready' : p.working ? 'thinking' : p.helped ? 'has a helper at work' : !p.refused && ['ready', 'working'].includes(p.session?.state) ? 'ready' : 'not started';
  if (fresher('head', [p.id, p.name, state, p.folder])) {
    $('name').textContent = p.name;
    const last = p.folder.search(/[\\/][^\\/]*$/); // what's before it gives way when there's no room
    $('kind').title = p.folder;
    $('kind').replaceChildren(...(last > 0 ? [h('span', {}, p.folder.slice(0, last)), h('span', {}, p.folder.slice(last))] : [h('span', {}, p.folder || 'no repository')]));
    $('lead').replaceChildren(...[(p.working && !asks) || both || (p.helped && !asks && !how) || p.starting ? [spin(), ' '] : [], small.matches ? '' : 'lead: ', state].flat());
    $('lead').className = how && !limit ? 'bad' : asks && !how ? 'you' : '';
  }
  const goes = limit ? (until(how) ? `goes at ${until(how)}` : 'goes when that\'s over') : how ? 'goes once that\'s put right' : p.trust?.state === 'open' || p.refused ? 'waits for a yes to the folder' : p.starting || !p.working ? 'goes when it\'s ready' : p.waits ? 'the lead reads it after your answer' : 'the lead reads it at its next step';
  const passed = p.working && !how; // ae gives it to the lead at once then, so there's nothing to take back
  const freshens = p.starting && p.list.at(-1)?.k === 'fresh';
  if (fresher('above', [p.id, how, ui.trying, p.queue.map((one) => one.id), goes, passed, p.starting, freshens])) redraw($('above'), how && wrong(how), p.starting && !p.queue.length && h('div', { class: 'waits' }, h('span', {}, freshens ? 'A fresh lead is reading what\'s on record. You can go on writing.' : 'The lead is getting ready. You can already write.')),
    p.queue.map((one) => h('div', { class: 'waits' }, h('span', {}, `> ${one.text}`), h('span', {}, goes), !passed && button('Take it back', () => takeBack(one), 'plain', { 'data-f': one.id }))));
  const can = canSend(p);
  drawLive();
  $('send').disabled = !can;
  $('say').placeholder = !can ? (small.matches ? 'Can\'t be sent yet' : 'You can write. It can\'t be sent yet') : asks ? (small.matches ? 'Or say something else' : 'Say something else, and answer above') : small.matches ? 'Say anything, or type /' : `Say anything to ${p.name}'s lead`;
  if (fresher('keys', [ui.hint, p.id, small.matches])) redraw($('keys'), ui.hint && h('p', { id: 'hint', class: 'loud', role: 'status' }, ui.hint), COMMANDS.map(([name, few, words, run]) => h('button', { type: 'button', 'data-f': name, title: words, onclick: () => { hint(''); run().then(() => changed()); } }, h('b', {}, name), ' ', h('span', {}, few))), !ui.hint && h('span', { id: 'hint' }, `${ALT}+↓ opens the next agent`));
}
/* What goes on, for how long, and that it can be stopped: one line, right above the box */
const goingSince = new Map(); // conversation -> since when it has been at it, without what the owner took to answer
let known = false; // whether the page was there when what goes on now began
function noteSince(every) {
  for (const p of every) {
    if (!p.working && !p.helped || p.waits) goingSince.delete(p.id);
    else if (!goingSince.has(p.id)) goingSince.set(p.id, known ? Date.now() : p.list.findLast((it) => it.k === 'me')?.at || Date.now());
  }
  known ||= ui.ready;
}
function drawLive() {
  const p = current, on = Boolean(p) && (p.working || p.helped) && !ui.down;
  $('live').hidden = $('stop').hidden = !on;
  $('live').className = on && p.waits ? 'waits' : '';
  if (!on) return;
  if (p.waits) { if (fresher('live', ['waits'])) { $('doing').textContent = 'Waits for you'; $('stop').replaceChildren('(', h('u', {}, 'stop'), ')'); } return; }
  const steps = p.entries.filter((one) => one.kind === 'activity' && one.state === 'going'), last = steps.findLast((one) => p.working && one.data.what !== 'helper') || steps.at(-1);
  const words = last ? doing({ what: last.data.what, about: last.text }) : 'Thinking', secs = long((Date.now() - goingSince.get(p.id)) / 1000);
  if (!fresher('live', [words, secs, small.matches])) return;
  $('doing').textContent = `${words}…`;
  $('stop').replaceChildren(`(${secs} · `, h('u', {}, small.matches ? 'stop' : 'esc to stop'), ')');
}
function hint(words) { ui.hint = words; }

let talksNow = []; // all about each conversation, as last drawn
/** What they were at may be gone once it's drawn again. Then the keyboard stays in that part. From the page itself a number would
 *  be for whatever question is left, such as the lead's. */
function keepKeyboard() {
  const was = document.activeElement, part = ['cards', 'about1'].find((id) => $(id).contains(was));
  return () => { if (part && document.activeElement !== was && [document.body, null].includes(document.activeElement)) (part === 'about1' ? ui.beside && $('aname') : $('board').hidden ? ui.view && box : $('cards'))?.focus?.({ preventScroll: true }); };
}
function changed(all) {
  const were = asks.places(), stay = keepKeyboard(), every = chats().map((one) => look(one.id));
  noteSince(every);
  current = every.find((p) => p.id === ui.view) || null;
  $('app').dataset.view = current ? (ui.beside ? 'beside' : 'talk') : ui.desk ? ui.desk.what : ui.design ? 'trying' : ui.settings ? 'settings' : 'home';
  $('talk').hidden = !current; $('agent').hidden = !current || !ui.beside; $('desk').hidden = !ui.desk; $('trying').hidden = !ui.design; $('settings').hidden = !ui.settings;
  if (!current && drawn.size) { drawn = new Map(); $('log').replaceChildren(); } // the designs in it stop too
  talksNow = every;
  work.listenToAll();
  drawPlaces(every); alerts.draw(); settings.draw(); board.draw(every, all);
  if (ui.desk) work.drawDesk(all);
  if (current) { drawDock(current); if (ui.beside) beside.draw(all); else beside.forgetIt(); switches.drawPanel(current); folders.drawPanel(current); prototypes.drawPanel(current); health.drawPanel(current); drawLog(current, all); noteSeen(); }
  designs.follow(all);
  stay(); toQuestion();
  asks.settle(were, seenNow());
}
const seenNow = () => JSON.stringify([ui.view, ui.beside, ui.desk, ui.design?.set, ui.design?.key, ui.settings?.tab, covered()]);

/* ---- the box and the keys ---- */
const box = $('say');
const grow = () => { box.style.height = 'auto'; box.style.height = `${box.scrollHeight}px`; if (ui.stuck) place(); };
function typed() {
  draft(ui.view, box.value);
  grow();
}
/** Puts a message before what's written in its own project, also if they went elsewhere meanwhile. */
function putBack(id, words) {
  if (ui.view === id) { box.value = box.value ? `${words}\n${box.value}` : words; shut(); typed(); } else draft(id, [words, drafts[id]].filter(Boolean).join('\n'));
}
const toBox = () => { if (ui.design) { $('tsay').focus({ preventScroll: true }); return; } if (!matchMedia('(pointer: coarse)').matches) box.focus({ preventScroll: true }); };
/** A question has the keyboard once it's there, but only if nothing is being written, and only if it can be seen. */
let askedFor = '';
function toQuestion() {
  const its = current?.asks && !covered() ? `${ui.view}/${current.asks.id}` : '';
  if (its === askedFor) return;
  if (its && (!ui.stuck || !tail())) return; // they read further up. It's tried again once they're back
  askedFor = its;
  if (!its || small.matches || matchMedia('(pointer: coarse)').matches || box.value || menu.names || ![document.body, box].includes(document.activeElement)) return;
  if (asks.focusIn(tail())) asks.stir();
}
box.oninput = () => { typed(); offer(); if (ui.hint) { hint(''); drawDock(current); } };

/* The list of commands, for as long as what's in the box can become one. The keyboard stays in the box */
const menu = { names: null, at: 0, left: false, gone: 0 }; // what's listed, the marked one, whether they closed it with Escape, and when it went
function offer() {
  const names = rules.commandsFor(box.value, COMMANDS.map(([name]) => name));
  if (!names) { shut(); menu.left = false; return; }
  if (menu.left || String(names) === String(menu.names) && names.length) return;
  const none = `No command begins with ${box.value}.`;
  menu.names = names; menu.gone = 0;
  $('commands').hidden = false;
  $('commands').replaceChildren(names.length ? h('ul', { id: 'commandlist', role: 'listbox', 'aria-label': 'Commands' }, COMMANDS.filter(([name]) => names.includes(name)).map(([name, , words], i) => h('li', { id: `command${i}`, role: 'option', onclick: () => { mark(i); $('line').requestSubmit(); }, onmousemove: () => mark(i) }, h('b', {}, name), h('span', {}, words)))) : h('p', {}, none));
  if (names.length) { box.setAttribute('aria-controls', 'commandlist'); mark(0); } else unmark();
  say(names.length > 1 ? `${names.length} commands. Up and down choose, Enter takes one.` : names.length ? '1 command. Enter takes it.' : none);
}
function mark(i) {
  menu.at = i;
  [...$('commandlist').children].forEach((el, n) => { el.setAttribute('aria-selected', String(n === i)); if (n === i) el.scrollIntoView({ block: 'nearest' }); });
  box.setAttribute('aria-activedescendant', `command${i}`);
}
const unmark = () => { box.removeAttribute('aria-controls'); box.removeAttribute('aria-activedescendant'); };
function shut() {
  if (!menu.names) return;
  menu.names = null; menu.gone = Date.now();
  $('commands').hidden = true; $('commands').replaceChildren();
  unmark(); say('');
}
box.onblur = () => { if (menu.names && document.activeElement !== box) { shut(); menu.gone = 0; } }; // not when they only went to another window. A press beside the list counts
// The list lies over the conversation. So the second press of two would answer a question behind it, such as a merge
for (const id of ['talk', 'agent', 'board', 'desk']) $(id).addEventListener('click', (e) => { if (['stop', 'astop', 'wstop'].includes(e.target?.closest?.('button')?.id)) return; if (Date.now() - Math.max(answeredAt, id === 'talk' ? menu.gone : 0) < JUST_GONE) { e.stopPropagation(); e.preventDefault(); asks.tooSoon(e.target, answeredTo); } }, true);
$('line').onmousedown = (e) => { if (menu.names && e.target !== box) e.preventDefault(); }; // or the list would be gone before the press counts
$('line').onsubmit = async (e) => {
  e.preventDefault();
  const words = box.value, id = ui.view, command = menu.names?.[menu.at];
  shut(); menu.left = false;
  hint('');
  box.value = ''; typed();
  if (!await send(command || words)) putBack(id, words);
  changed();
};
const stop = () => { tell('stop', { conversation: ui.view }); toBox(); };
$('stop').onclick = stop;
const choices = () => [...(tail()?.querySelectorAll('.opts button, .changes input, .field input, .field textarea, select, .do button:not(:disabled)') || [])];
box.onkeydown = (e) => {
  if (e.isComposing) return;
  const plain = !e.shiftKey && !e.metaKey && !e.ctrlKey && !e.altKey, some = menu.names?.length, move = { ArrowUp: -1, ArrowDown: 1 }[e.key];
  if (menu.names && plain && e.key === 'Escape') { e.preventDefault(); shut(); menu.left = true; return; }
  if (some && plain && move) { e.preventDefault(); mark((menu.at + move + some) % some); return; }
  if (some && plain && e.key === 'Tab') { e.preventDefault(); $('line').requestSubmit(); return; }
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('line').requestSubmit(); } else if (e.key === 'ArrowUp' && !box.value && tail() && (asks.focusIn(tail(), true) || choices().length)) { e.preventDefault(); if (document.activeElement === box) choices().at(-1).focus(); }
};
asks.wire();
/** From the bar to the talk, to whoever is beside it, and around. */
function around(by) {
  const at = document.activeElement, all = [[$('places'), bar.focus], [$('talk'), () => box.focus({ preventScroll: true })], [$('agent'), beside.focusBox], [$('board'), board.focus]].filter(([el]) => !el.hidden && el.offsetParent !== null), i = all.findIndex(([el]) => el.contains(at));
  all[(i + by + all.length) % all.length]?.[1]();
}
document.addEventListener('keydown', (e) => {
  if (!e.defaultPrevented && !e.isComposing && !ui.settings && !ui.design && !e.metaKey && !e.ctrlKey) {
    if (e.altKey && !e.shiftKey && ['ArrowDown', 'ArrowUp'].includes(e.key)) { e.preventDefault(); bar.step(e.key === 'ArrowDown' ? 1 : -1); return; }
    if (e.key === 'F6' && !e.altKey) { e.preventDefault(); around(e.shiftKey ? -1 : 1); return; }
  }
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
  if (ui.settings) { settings.key(e); return; }
  if (ui.design) { designs.key(e); return; }
  if (ui.desk) { work.deskKey(e); return; }
  const el = document.activeElement, inBox = /^(TEXTAREA|SELECT)$/.test(el.tagName) || (el.tagName === 'INPUT' && el.type === 'text'), move = { ArrowUp: -1, ArrowDown: 1 }[e.key];
  // On a card a number is only for its own question, and Escape for nobody that's at work
  const card = el.closest('.piece');
  if (card || el === $('cards')) {
    if (e.key === 'Escape') { if (current) toBox(); else bar.focus(); return; }
    if (card && !inBox && !(current && box.value) && asks.takesNumber(e, card)) return;
    if (move || !current || /^[0-9]$/.test(e.key)) return; // it scrolls, and a number isn't something to say to the lead
  }
  if (!current) {
    if (inBox) { if (e.key === 'Escape') { ui.other = ''; changed(); } return; }
    const list = [...$('places').querySelectorAll('#tree [tabindex="0"], button:not(:disabled)')], nth = /^[1-9]$/.test(e.key) && chats()[e.key - 1];
    if (nth) { e.preventDefault(); go(nth.id); } else if (move) { e.preventDefault(); list[(list.indexOf(el) + (list.includes(el) ? move : move > 0 ? 1 : 0) + list.length) % list.length]?.focus(); }
    return;
  }
  if (e.key === 'Escape') { bar.hideTip(); if (ui.beside) go(ui.view, false, { stays: true }); else { if (current.working && !(current.waits && el.closest('.opts'))) stop(); toBox(); } return; } // from a question it only goes to the box
  // The line in the bar that opened a piece of work counts as part of it
  if (move && el.closest('#agent .opts')) { e.preventDefault(); if (move > 0) beside.focusBox(); return; }
  if (!inBox && !box.value && !$('asay').value && (el === document.body ? !$('cards').querySelector('.opts') && asks.takesNumber(e, $('app')) : $('scroll').contains(el) ? asks.takesNumber(e, $('scroll')) : $('about1').contains(el) || $('ahead').contains(el) || ui.beside && el.dataset?.key === ui.beside ? asks.takesNumber(e, $('about1')) : false)) return;
  const list = choices(), i = list.indexOf(el);
  if (move && i >= 0) { e.preventDefault(); (list[i + move] || (move > 0 ? box : el)).focus(); return; }
  if (e.key.length === 1 && e.key !== ' ' && !inBox && box.offsetParent !== null) box.focus({ preventScroll: true }); // typing always lands in the box
});
$('home').onclick = () => go('');
$('back').onclick = () => go('');
$('slim').onclick = () => { const { id } = current.project; go(''); bar.showProject(id); };
$('tray').onclick = () => bar.nextThatNeeds();
document.addEventListener('visibilitychange', () => { if (!document.hidden) changed(); });
new ResizeObserver(() => { if (ui.stuck) place(); else measure(); }).observe(scroll);

after.toggled = () => { if (current) measure(); else work.toggled(); };
folders.begin({ kept, tell, changed, homeless, say });
designs.begin({ kept, go, goDesk, goDesign, tell, answer, changed, look, sendFrom, draw: (it, p) => DRAW[it.k](it, p), backTo: prototypes.backTo });
prototypes.begin({ kept, tell, changed, goDesign, say });
alerts.begin({ rev: () => rev, kept, entriesOf, go, goDesk, changed });
switches.begin({ kept, tell, answer, send, changed });
settings.begin({ kept, changed, goSettings, leaveSettings, noteAddress, say });
health.begin({ kept, tell, send, changed, say });
bar.begin({ all: () => talksNow, bare, startChat, state:(p) => inWay(p.trouble), go, goAsked, goLead, goBeside, goDesk, goDesign, changed });
board.begin({ goBeside });
beside.begin({ kept, talks, tell, go, goDesk, changed, wrong, toLead, say });
work.begin({ goBeside, goDesign, tickRow, ticks, sigOfSwitch: (decision) => decision.kind === 'switch' && switches.sigOf(decision.project), kept, keep, talks, entriesOf, fetchPart, earlierOf, tell, answer, go, goDesk, noteAddress, changed, look, wrong, say, draw: (kind, it, p, its) => DRAW[kind](it, p, its) });
work.wire(); bar.wire(); beside.wire();
setInterval(() => { if (!document.hidden && ui.ready) { const were = asks.places(), stay = keepKeyboard(); bar.draw(); if (ui.beside) beside.tick(); board.draw(talksNow); drawLive(); stay(); asks.settle(were, seenNow()); } }, 1000); // the minutes go on by themselves
api.onKey(() => { ui.ready = false; listen(); });
changed();
api.unlock().catch(() => {}).then(listen);
