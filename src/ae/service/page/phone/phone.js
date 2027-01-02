// The phone's page: what needs the owner and their chats, over Tailscale. See `ae.service.phone` for what it can ask.
// A question is the app's own card, so that it says here what it says on the Mac. Nothing here starts new work.
// Whatever an agent wrote goes in as text, never as HTML.

import * as api from '../api.js';
import { $, clock, draft, drafts, font, h, prose, redraw, say } from '../kit.js';
import * as asking from '../new/ask.js';
import { firstPlace, loose, namesApart, roleOf, route as chatRoute } from '../new/chat-rules.js';
import * as designs from '../new/design.js';
import { box as whoReads, waitsToSign } from '../new/flow-rules.js';
import * as says from '../new/now-rules.js';

const PAIRED = 'ae-phone'; // 'paired' or 'removed', kept over a reload
const AGAIN = 3000; // ms between tries to reach the Mac

const kept = Object.fromEntries(['projects', 'streams', 'conversations', 'sessions', 'plans', 'tasks', 'attempts', 'design_sets', 'decisions', 'held_starts'].map((name) => [name, new Map()]));
const ALSO = { conversations: 'worker_conversations', sessions: 'worker_sessions' };
// `view` is 'loading' until ae has said whether it knows this phone, then 'app' or 'pair'.
const ui = { view: 'loading', down: false, since: '', trouble: '', hint: '', answering: '', card: null, code: '', wrong: '', pairing: false, sending: '' };
const talks = new Map(); // conversation -> its entries by id
const seenUpTo = new Map(), sent = new Map(), mine = new Set(), older = new Set(); // `older` are chats with more before what's shown
let now = null, rev = 0, round = 0, tools = [], fresh = new Set(), drawn = '', chat = null;

api.asPhone(10000);

/* ---- asking ae ---- */

const askNow = says.newest(() => api.get('now'));

function merge(given) {
  for (const [name, map] of Object.entries(kept)) for (const one of [...given[name] || [], ...given[ALSO[name]] || []]) map.set(one.id, one);
  for (const one of [...given.entries || [], ...given.worker_entries || []]) talks.get(one.conversation)?.set(one.id, one);
}

async function load() {
  const state = await api.get('state');
  for (const map of Object.values(kept)) map.clear();
  talks.clear();
  older.clear();
  merge(state);
  rev = state.rev;
  now = await askNow() || now;
  fresh = new Set((await api.get('unseen')).conversations);
  ui.view = 'app';
  localStorage.setItem(PAIRED, 'paired');
  api.get('tools').then((said) => { tools = said.tools; draw(); }, () => {}); // only a question about work needs them
  openTalk();
}

function reached() {
  ui.down = false;
  ui.trouble = '';
  ui.since = clock(Date.now());
}

async function listen() {
  const my = ++round;
  let ready = false;
  while (my === round) {
    try {
      if (!ready) {
        await load();
        if (my !== round) return;
        ready = true;
        reached();
        draw();
      }
      const changes = await api.get('changes', { after: rev });
      if (my !== round) return;
      reached();
      if (changes.rev !== rev) {
        rev = changes.rev;
        merge(changes);
        now = await askNow() || now;
        if (changes.entries?.length) fresh = new Set((await api.get('unseen')).conversations);
        draw();
      }
    } catch (error) {
      if (my !== round) return;
      if (error instanceof api.Unpaired) { locked(); return; }
      ready = false;
      ui.down = true;
      ui.trouble = error instanceof api.Down ? '' : error.message; // ae answered, and said no
      draw();
      await new Promise((then) => { setTimeout(then, AGAIN); });
    }
  }
}

/** This phone isn't known, or not any more. Nothing of the owner's work stays on it. */
function locked() {
  round++;
  const had = localStorage.getItem(PAIRED);
  if (had) {
    localStorage.setItem(PAIRED, 'removed');
    for (const key of Object.keys(drafts)) draft(key, '');
  }
  for (const map of Object.values(kept)) map.clear();
  talks.clear();
  sent.clear();
  mine.clear();
  now = ui.card = chat = null;
  designs.close();
  Object.assign(ui, { view: 'pair', down: false, answering: '', hint: '', sending: '' });
  draw();
}

/** Does something in ae, and says so if it couldn't. */
async function tell(doing, failed = 'That didn\'t reach your Mac. It still waits. Try again.') {
  ui.hint = '';
  try {
    await doing();
  } catch (error) {
    if (error instanceof api.Unpaired) { locked(); return false; }
    ui.hint = error instanceof api.Down ? failed : error.message;
    say(ui.hint);
    draw();
    return false;
  }
  try { now = await askNow() || now; } catch { /* the loop says that it's down */ }
  draw();
  return true;
}

/* ---- where it's at ---- */

function route() {
  const at = chatRoute(location.hash);
  if (at.view === 'now' && at.id) return { view: 'wait', id: at.id };
  return ['now', 'chats', 'chat'].includes(at.view) ? at : { view: 'now' };
}

/** What's said in a chat. The tool steps among it aren't shown here. */
const isSaid = (one) => one.kind === 'message' || one.kind === 'note';
const saidIn = (entries) => [...entries.values()].filter(isSaid).length;

/** A chat's newest entries, or those before what's there, until something that was said is among them. */
async function fetchTalk(id, entries) {
  const had = saidIn(entries);
  do {
    const part = await api.get('conversation', { id, ...(entries.size > 0 && { before: firstPlace([...entries.values()]) }) });
    for (const one of part.entries) if (!entries.has(one.id)) entries.set(one.id, one);
    if (part.more) older.add(id); else older.delete(id);
  } while (older.has(id) && saidIn(entries) === had);
}

async function openTalk() {
  const at = route();
  if (at.view !== 'chat' || talks.has(at.id)) return;
  const entries = new Map();
  talks.set(at.id, entries);
  try { await fetchTalk(at.id, entries); } catch { talks.delete(at.id); return; } // the loop says why
  draw();
}

/* ---- small parts ---- */

const NS = 'http://www.w3.org/2000/svg';
function icon(shape, cls = 'ico', box = '0 0 24 24') {
  const svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', box); svg.setAttribute('class', cls); svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', shape);
  svg.append(path);
  return svg;
}
const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const turning = () => h('span', { class: 'mark work' }, icon('M6 1.5a4.5 4.5 0 1 1-4.5 4.5', 'turns', '0 0 12 12'));
const needsDot = () => h('span', { class: 'needsdot', role: 'img', 'aria-label': 'waits for you' });
const projectName = (id) => kept.projects.get(id)?.name || '';

const banner = () => ui.down && h('div', { class: 'banner', role: 'alert' },
  h('b', {}, ui.trouble ? 'ae can\'t go on' : 'Can\'t reach your Mac'),
  h('span', {}, ui.trouble || 'It may be asleep, or this phone is offline.', ui.since && ` What you see is from ${ui.since}.`),
  press('retry', () => { listen(); }, 'btn', 'Try again'));

function tabs(view) {
  const tab = (name, label, shape) => h('a', { href: `#${name}`, class: view === name ? 'on' : '', 'data-f': `tab:${name}`, 'aria-current': view === name ? 'page' : null }, icon(shape), h('span', {}, label));
  return h('div', { class: 'bar' }, tab('now', 'Now', 'M4 11l8-7 8 7v9H4z'), tab('chats', 'Chats', 'M5 5h14v10H10l-5 4z'));
}

/* ---- pairing, and a Mac that can't be reached ---- */

async function pair() {
  if (ui.pairing) return;
  if (!ui.code.trim()) { ui.wrong = 'Type the code that your Mac shows.'; draw(); return; }
  Object.assign(ui, { pairing: true, wrong: '' });
  draw();
  try {
    await api.post('pair', { code: ui.code });
    localStorage.setItem(PAIRED, 'paired');
    Object.assign(ui, { view: 'loading', code: '', pairing: false });
    location.hash = '#now';
    draw();
    listen();
  } catch (error) {
    ui.pairing = false;
    ui.wrong = error instanceof api.Down ? 'Your Mac can\'t be reached. Try again.' : error.message;
    draw();
  }
}

function pairScreen() {
  const removed = localStorage.getItem(PAIRED) === 'removed';
  const box = h('input', {
    id: 'code', 'data-f': 'code', class: ui.wrong ? 'wrong' : '', autocomplete: 'off', autocapitalize: 'characters', spellcheck: 'false', maxlength: '9', placeholder: 'XXXX-XXXX',
    oninput: () => { ui.code = redraw.live(box).value; }, onkeydown: (e) => { if (e.key === 'Enter') pair(); },
  });
  box.value = ui.code;
  return h('main', { class: 'pair' },
    h('h1', {}, removed ? 'This phone was removed' : 'Pair this phone'),
    h('p', {}, removed ? 'It was removed on your Mac, and shows nothing of your work any more. To pair it again, on your Mac' : 'This is done once. On your Mac',
      ', open ', h('b', {}, 'Settings'), ', then ', h('b', {}, 'Phone'), ', and press ', h('b', {}, 'Pair a phone'), '. Scan what it shows, or type the code here.'),
    h('label', { for: 'code' }, 'Code'),
    box,
    ui.wrong && h('p', { class: 'err', role: 'alert' }, ui.wrong),
    h('button', { type: 'button', class: 'btn go', 'data-f': 'pair', disabled: ui.pairing, onclick: pair }, ui.pairing ? 'Pairing…' : 'Pair this phone'));
}

const cold = () => h('main', { class: 'pair' },
  h('h1', {}, ui.trouble ? 'ae can\'t go on' : 'Can\'t reach your Mac'),
  h('p', {}, ui.trouble || 'It may be asleep, or this phone is offline or not on Tailscale. Nothing is lost: your work is on the Mac.'),
  press('retry', () => { listen(); }, 'btn go', 'Try again'));

/* ---- what the app's own cards go by ---- */

const ctx = () => ({
  kept, now, tell, draw, here: '', tools, panel: true, away: true, hinted: ui.hint,
  down: ui.down || Boolean(ui.answering),
  talkHref: (w) => says.talkAbout(w, now.opens, [...kept.conversations.values()], [...kept.plans.values()]),
  sending(w) { ui.answering = w.decision; queueMicrotask(draw); return []; },
  answered(w) {
    ui.answering = '';
    mine.add(w.decision);
    location.hash = '#now';
    draw();
  },
  lost() { ui.answering = ''; draw(); },
  words: (w) => w.title || w.question,
  undone: (id) => mine.delete(id),
});

/* ---- Now ---- */

function needRow(row) {
  if (row.type === 'agent') return h('li', { class: 'nr ag' }, h('div', { class: 'nl' }, h('span', { class: 'nm' }, '!'), h('span', { class: 'nn' }, row.name), h('span', { class: 'nw bad' }, `${row.projectName} · ${row.says}`)));
  const w = row.wait, builder = Boolean(kept.conversations.get(w.conversation)?.attempt);
  return h('li', { class: 'nr ag' }, h('a', { class: 'nl', href: `#now/${encodeURIComponent(w.decision)}`, 'data-f': `w:${w.decision}` },
    h('span', { class: 'nm' }, needsDot()), h('span', { class: 'nn' }, row.name),
    h('span', { class: 'nw you' }, `${row.projectName} · ${says.waitSays(w, says.need(w, { builder, tools }))}`)));
}

/** A chat's link, or what it's like where there's no chat to open: a phone doesn't start one. */
const toChat = (conversation, cls, f, ...inside) => (conversation
  ? h('a', { class: cls, href: says.talk(conversation), 'data-f': f }, ...inside)
  : h('div', { class: cls }, ...inside));

function streamRow(row) {
  if (row.type === 'agent') {
    return h('li', { class: `nr ag${row.sub ? ' sub' : ''}` }, h('div', { class: 'nl' },
      h('span', { class: 'nm' }, row.stuck ? '!' : turning()),
      h('span', { class: 'nn' }, row.name), h('span', { class: row.stuck ? 'nw bad' : 'nw' }, row.says), h('span', { class: 'tm' }, row.time)));
  }
  if (row.type === 'stream') {
    const { stream } = row, bar = h('i');
    if (stream.total) bar.style.width = `${(stream.done / stream.total) * 100}%`;
    return h('li', { class: 'nr' }, toChat(now.opens[stream.id]?.chat, 'nl', `s:${stream.id}`, h('span', { class: 'nm' }), h('span', { class: 'nn' }, row.name), row.says && h('span', { class: 'nw' }, row.says)),
      stream.total > 0 && h('span', { class: 'more' }, h('span', { class: 'thin', 'aria-hidden': 'true' }, bar), h('span', { class: 'n' }, `${stream.done}/${stream.total}`)));
  }
  return h('li', { class: 'nr' }, toChat(row.conversation, 'nl', null, h('span', { class: 'nm' }), h('span', { class: 'nn' }, row.name), row.says && h('span', { class: 'nw' }, row.says)));
}

function nowScreen() {
  const projects = [...kept.projects.values()], needs = says.needs(now, projects);
  return h('main', { class: 'page' },
    h('header', { class: 'nowhead' }, h('h1', {}, says.waiting(now) > 0 && needsDot(), says.heading(now)), asking.receipt(ctx())),
    needs.length > 0 && h('section', { class: 'group need' }, h('h2', {}, 'Waits for you'), h('ul', {}, needs.map(needRow))),
    says.rows(now, projects).map((group) => h('section', { class: 'group' }, h('h2', {}, group.name), h('ul', {}, group.rows.map(streamRow)))));
}

/* ---- one question ---- */

/** In place of the buttons, once it's answered: on the Mac, or here and this was gone back to. */
function answered(w) {
  const row = now.pressed.find((one) => one.decision === w.decision) || kept.decisions.get(w.decision);
  const labels = (row?.choices || []).map((id) => w.options.find((one) => one.id === id)?.label || id).join(', ');
  const what = labels || row?.words || (row?.choices ? 'None of them' : '');
  const said = row?.state === 'withdrawn' ? ['This question was closed. ', row.why]
    : !what ? ['This doesn\'t wait for you any more.']
      : [mine.has(w.decision) ? 'You answered' : `Already answered on your Mac${row.answered ? ` at ${clock(row.answered)}` : ''}`, ': ', h('b', {}, what), '.'];
  return h('div', { class: 'foot asked whole' }, h('p', { class: 'answered' }, said), h('div', { class: 'do' }, h('a', { class: 'btn', href: '#now', 'data-f': 'backnow' }, 'Back to Now')));
}

function waitScreen(id) {
  const waiting = now.waits.find((one) => one.decision === id);
  ui.card = waiting || (ui.card?.decision === id ? ui.card : now.pressed.find((one) => one.decision === id) || null);
  const w = ui.card;
  const head = h('header', { class: 'chathead' }, h('a', { class: 'back', href: '#now', 'aria-label': 'Back to Now', 'data-f': 'back' }, '‹'),
    h('h1', {}, w ? [projectName(w.project), w.title].filter(Boolean).join(', ') : ''));
  let parts;
  if (!w) {
    parts = [h('div', { class: 'read' }, h('p', {}, 'This doesn\'t wait for you any more.'), h('a', { class: 'btn', href: '#now', 'data-f': 'backnow' }, 'Back to Now'))];
  } else {
    asking.fresh();
    const [read, foot] = asking.card(w, ctx());
    if (waiting && ui.down) foot.prepend(h('p', { class: 'err' }, 'Nothing can be answered until your Mac is reached.'));
    if (waiting && ui.answering === id) foot.append(h('p', { class: 'muted', role: 'status' }, 'Sending…'));
    parts = [read, waiting ? foot : answered(w)];
  }
  return h('div', { class: 'screen' }, banner(), head, parts);
}

/* ---- the chats ---- */

function chatsScreen() {
  const conversations = [...kept.conversations.values()], streams = [...kept.streams.values()];
  // As on the Mac, also a chat with a design or an example that waits to be signed off.
  const waiting = new Set([...now.waits, ...(now.flows || []).filter(waitsToSign)].map((w) => w.conversation)), waits = new Set(now.waits.map((w) => w.stream).filter(Boolean));
  const { quick, planning } = loose(conversations, streams, [...kept.plans.values()], now.waits);
  const names = namesApart(conversations.filter((c) => !c.attempt), streams);
  const row = (conversation, name, tail, needs) => h('li', {}, toChat(conversation, `row${needs || fresh.has(conversation) ? ' needs' : ''}`, conversation ? `c:${conversation}` : null,
    needs ? h('span', { class: 'dot', role: 'img', 'aria-label': 'waits for you' }) : fresh.has(conversation) && h('span', { class: 'new', role: 'img', 'aria-label': 'something new' }),
    h('span', { class: 'name' }, name), tail && h('span', { class: 'tail' }, tail)));
  const chatRow = (c, tail) => row(c.id, names.get(c.id) || c.title || 'New chat', tail, waiting.has(c.id));
  const progress = new Map(now.projects.flatMap((p) => p.streams.map((s) => [s.id, s])));
  return h('main', { class: 'page chats' }, h('h1', {}, 'Chats'), [...kept.projects.values()].map((p) => h('section', {}, h('h3', { class: 'pname' }, p.name), h('ul', {},
    streams.filter((s) => s.project === p.id && s.id in now.opens && !['done', 'dropped'].includes(s.state)).sort((a, b) => a.place - b.place).map((s) => {
      const its = progress.get(s.id);
      return row(now.opens[s.id].chat, s.title, its ? `${its.done}/${its.total}` : s.state === 'planned' ? 'planning' : '', waits.has(s.id));
    }),
    planning.filter((one) => one.chat.project === p.id).map((one) => chatRow(one.chat, 'planning')),
    quick.filter((c) => c.project === p.id).map((c) => chatRow(c))))));
}

/* ---- one chat ---- */

const draftKey = (id) => `phone-say:${id}`;

async function send(id) {
  const words = (drafts[draftKey(id)] || '').trim();
  if (!words || ui.down || ui.sending) return;
  // A second try of the same words isn't a second message.
  if (sent.get(id)?.[0] !== words) sent.set(id, [words, crypto.randomUUID()]);
  ui.sending = id;
  draw();
  await tell(async () => {
    const { entry } = await api.post('say', { conversation: id, text: words, once: sent.get(id)[1] });
    if (entry?.id) talks.get(id)?.set(entry.id, entry);
    draft(draftKey(id), '');
    sent.delete(id);
    if (chat?.id === id) chat.area.value = '';
  }, 'That didn\'t reach your Mac. Your words are still here.');
  ui.sending = '';
  draw();
}

/** Its parts are made once and filled again, so that what's being typed stays, and the keyboard too. */
function chatParts(id) {
  if (chat?.id === id) return chat;
  const area = h('textarea', { rows: '2', 'data-f': 'say', 'aria-label': 'To the lead', placeholder: 'To the lead', oninput: () => draft(draftKey(id), area.value) });
  area.value = drafts[draftKey(id)] || '';
  const top = h('div', {}), talk = h('div', { class: 'talk' }), to = h('div', { class: 'to' });
  const root = h('div', { class: 'screen' }, top, talk, h('div', { class: 'below' }, h('div', { class: 'box' }, area, to)));
  return chat = { id, root, top, talk, to, area, last: '' };
}

function chatScreen(id) {
  const parts = chatParts(id), c = kept.conversations.get(id), project = projectName(c?.project);
  const entries = [...talks.get(id)?.values() || []].sort((a, b) => a.place - b.place);
  const shown = entries.filter(isSaid);
  // Who reads it, as on the Mac: a builder's chat is to that agent, and a flow may have another than the lead read it.
  const attempt = c?.attempt && kept.attempts.get(c.attempt);
  const reader = attempt ? roleOf(attempt.role) : whoReads((now.flows || []).find((one) => one.conversation === id))?.to.toLowerCase();
  const other = reader && reader !== 'lead' ? `the ${reader}` : '';
  for (const name of ['placeholder', 'aria-label']) parts.area.setAttribute(name, `To ${other || 'the lead'}`);
  const working = [...kept.sessions.values()].filter((one) => one.conversation === id).at(-1)?.state === 'working';
  redraw(parts.top, banner(), h('header', { class: 'chathead' }, h('a', { class: 'back', href: '#chats', 'aria-label': 'Back to Chats', 'data-f': 'back' }, '‹'),
    h('h1', {}, h('span', { class: 'muted' }, `${project}, `), c?.title || 'New chat')));
  redraw(parts.talk, h('div', { class: 'column' },
    older.has(id) && press('earlier', () => { tell(() => fetchTalk(id, talks.get(id)), 'That didn\'t reach your Mac. Try again.'); }, 'underlined earlier', 'Earlier'),
    // Each is named, so that earlier ones coming in don't take what's scrolled in it.
    shown.map((one) => (one.kind === 'note' ? h('p', { class: 'quietline', 'data-f': `said:${one.id}` }, one.text)
      : one.by === 'owner' ? h('div', { class: `me${one.state === 'waiting' ? ' waiting' : ''}`, 'data-f': `said:${one.id}` }, h('p', {}, one.text), one.state === 'waiting' && h('span', { class: 'quietline' }, 'Waiting to be read.'))
        : h('div', { class: 'reply', 'data-f': `said:${one.id}` }, prose(one.text)))),
    working && !ui.down && h('p', { class: 'muted' }, turning(), 'Working'),
    ui.hint && h('p', { class: 'trouble', role: 'alert' }, ui.hint)));
  redraw(parts.to, h('span', {}, ui.down ? 'Your words are kept here' : `To ${other || `the ${project} lead`}`),
    h('button', { type: 'button', class: 'send', 'aria-label': 'Send', 'data-f': 'send', disabled: ui.down || Boolean(ui.sending), onclick: () => send(id) }, '↑'));
  // Down to what's newest when there's something new, and not when they asked for what came before.
  const newest = shown.at(-1)?.id || '';
  if (parts.last !== newest) { parts.last = newest; queueMicrotask(() => { parts.talk.scrollTop = parts.talk.scrollHeight; }); }
  const last = entries.at(-1)?.place || 0;
  if (last > (seenUpTo.get(id) ?? c?.seen ?? 0) && !ui.down && !document.hidden) {
    seenUpTo.set(id, last);
    fresh.delete(id);
    api.post('seen', { conversation: id, place: last }).catch(() => seenUpTo.delete(id));
  }
  return parts.root;
}

/* ---- drawing ---- */

/** One node that's the whole screen. The same one stays where it is, as taking it out would lose what's typed. */
function whole(node) {
  const screen = $('screen');
  if (screen.firstChild !== node) screen.replaceChildren(node);
}

function draw() {
  const at = route(), inside = ui.view === 'app' && now;
  document.body.dataset.view = inside ? at.view : ui.view;
  redraw($('tabs'), inside && ['now', 'chats'].includes(at.view) && tabs(at.view));
  document.title = inside && says.waiting(now) ? `(${says.waiting(now)}) ae` : 'ae';
  if (at.view !== 'chat' || !inside) chat = null;
  if (ui.view === 'pair') { redraw($('screen'), pairScreen()); return; }
  if (!now) { redraw($('screen'), ui.down ? cold() : h('p', { class: 'muted loading' }, 'Looking for your Mac.')); return; }
  if (at.view === 'chat') { whole(chatScreen(at.id)); return; }
  // While they write under a question, nothing is drawn anew unless it changes what they can do.
  const stands = JSON.stringify([at, ui.down, ui.answering, ui.hint, now.waits.find((w) => w.decision === at.id)]);
  const typing = document.activeElement?.tagName === 'TEXTAREA' && $('screen').contains(document.activeElement);
  if (at.view === 'wait' && typing && stands === drawn) return;
  drawn = stands;
  redraw($('screen'), at.view === 'wait' ? waitScreen(at.id) : at.view === 'chats' ? chatsScreen() : [banner(), nowScreen()]);
  asking.drawn();
}

/* ---- the start ---- */

font('/new/inter.css').catch(() => { /* the system's font does */ });
designs.begin(draw);
addEventListener('hashchange', () => {
  ui.hint = '';
  asking.never();
  asking.stir();
  designs.close();
  openTalk();
  draw();
});
// Coming back to the phone, it may be long since it heard from the Mac.
document.addEventListener('visibilitychange', () => { if (!document.hidden && ui.view !== 'pair') listen(); });
addEventListener('online', () => { if (ui.view !== 'pair') listen(); });
/** How long an agent has been at it comes with no change on record. */
setInterval(async () => {
  if (!now?.running || ui.down || ui.view !== 'app' || document.hidden || route().view !== 'now') return;
  try { now = await askNow() || now; } catch { return; } // the loop says that it's down
  draw();
}, 15000);

if ('serviceWorker' in navigator) {
  // The page's rules take an address for a script only from a policy.
  const url = window.trustedTypes ? window.trustedTypes.createPolicy('ae-phone', { createScriptURL: () => '/sw.js' }).createScriptURL('/sw.js') : '/sw.js';
  navigator.serviceWorker.register(url).catch(() => {}); // without it a Mac that's asleep shows the browser's own error
}

const given = new URLSearchParams(location.hash.slice(1)).get('code');
if (given) {
  ui.code = given;
  history.replaceState(null, '', location.pathname); // not left in the address, or in the history
}
draw();
listen();
