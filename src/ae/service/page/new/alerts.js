// The browser's alerts while these screens are open, turned on and off in Settings. What's told, in which words and where
// a press goes is `alert-rules.js`. The choices and what was told are kept in the browser.

import * as api from '../api.js';
import * as rules from '../alert-rules.js';
import { remember, remembered, say } from '../kit.js';
import { flat, keyOf } from '../work-rules.js';
import { route } from './chat-rules.js';
import * as says from './now-rules.js';

let page; // what `page.js` gives: { kept, rev, down, draw }
export const begin = (given) => { page = given; };

const CHOSEN = 'ae-alerts', TOLD = 'ae-alerted';
const TOGETHER = 2000; // ms. What comes within these is one alert
const KEPT = 500; // ids that the open pages share

const read = () => { const kept = remembered(CHOSEN, {}); return { on: kept.on === true, kinds: { ...kept.kinds } }; };
let chosen = read(), failed = false, sent = false, still = false;
const can = () => 'Notification' in globalThis;
const allowed = () => (can() ? Notification.permission : 'none');
const isOn = () => chosen.on && allowed() === 'granted';
const blocked = () => chosen.on && (!isOn() || failed); // or the browser has them, and not for a page

function choose(more) {
  chosen = { ...chosen, ...more };
  remember(CHOSEN, chosen);
  follow();
  page.draw();
}
addEventListener('storage', ({ key }) => { if (key === CHOSEN) { chosen = read(); follow(); page.draw(); } }); // another page changed it

/* ---- what ae has ----
   These screens only fetch what's on them. To tell of the rest, the leads' talks and the work that goes on are fetched
   here, and only while alerts are on. */
const talks = new Map(); // a lead's conversation -> its entries, by id
const answered = new Map(); // the decisions that came with them
const works = new Map(); // task -> the work, flat
let primed = false, queue = Promise.resolve();

const leads = () => [...page.kept.conversations.values()].filter((one) => !one.attempt);
const hear = (entry) => { if (!talks.has(entry.conversation)) talks.set(entry.conversation, new Map()); talks.get(entry.conversation).set(entry.id, entry); };

async function fetchTalk({ id }) {
  try {
    const part = await api.get('conversation', { id, most: 100 });
    part.entries.forEach(hear);
    if (!talks.has(id)) talks.set(id, new Map());
    for (const one of part.decisions) answered.set(one.id, one);
  } catch { /* asked again with the next change */ }
}
async function fetchWork(task) {
  try { works.set(task, flat(await api.get('work', { id: task }))); } catch { /* asked again with its next change */ }
}
/** All that isn't over, and what was merged since this page began to listen, as that may have been while ae was away. */
const fetchAll = () => Promise.all([
  ...leads().map(fetchTalk),
  ...[...page.kept.tasks.values()].filter((one) => !['done', 'dropped'].includes(one.state) || one.state === 'done' && Date.parse(one.ended) >= since).map((one) => fetchWork(one.id)),
]);
function fetchChanged(changes) {
  const tasks = new Set((changes.tasks || []).map((one) => one.id));
  for (const name of ['stages', 'attempts', 'evidence', 'findings', 'decisions']) for (const one of changes[name] || []) if (one.task) tasks.add(one.task);
  return Promise.all([...[...tasks].map(fetchWork), ...leads().filter((one) => !talks.has(one.id)).map(fetchTalk)]);
}

/** After each change, or with none after the page was loaded again. One goes after the other, and nothing waits. */
export function follow(changes, again = false) {
  queue = queue.then(async () => {
    if (!isOn()) { primed = false; return; }
    for (const one of changes?.entries || []) hear(one);
    if (!primed) {
      known = null;
      since = Date.now();
      from = page.rev();
      await fetchAll();
      primed = true;
    } else if (again) await fetchAll(); else if (changes) await fetchChanged(changes);
    notice();
  }).catch((error) => console.error(error)); // the rest of the page goes on without them
}

/* ---- what happened ---- */
let known = null, since = 0, from = 0, gathered = [], timer = null; // what this page knows of, since when and since which change, and what's to be told

const attemptOf = (decision) => page.kept.attempts.get(page.kept.conversations.get(decision.conversation)?.attempt);
function now() {
  const { projects, sessions, decisions } = page.kept;
  const all = new Map(answered);
  for (const [id, one] of decisions) if (!(all.get(id)?.rev > one.rev)) all.set(id, one);
  return rules.happened({
    projects, sessions, decisions: all, works,
    conversations: new Map(leads().map((one) => [one.id, one])),
    entriesOf: (id) => [...(talks.get(id)?.values() || [])].sort((a, b) => a.place - b.place),
    taskOf: (one) => one.task || attemptOf(one)?.task || '',
    roleOf: (one) => attemptOf(one)?.role || '',
  });
}

/** Whether they have that very thing in front of them. */
function looking(one) {
  const { view, id } = route(location.hash), chat = view === 'chat' && page.kept.conversations.get(id);
  const asked = view === 'now' && id && page.kept.decisions.get(id);
  const focused = !document.hidden && document.hasFocus(), question = one.open && one.id.slice('asks '.length);
  // A chat also shows questions of work that it isn't the builder's chat of, such as a merge.
  if (focused && view === 'chat' && question && document.querySelector(`[data-ask="${CSS.escape(question)}"]`)) return true;
  return rules.looking(one, {
    focused,
    view: view === 'chat' ? id : '',
    beside: view === 'work' ? id : page.kept.attempts.get(chat?.attempt)?.task || '',
    desk: asked ? { what: 'inbox', item: keyOf(asked) } : null,
  });
}

/** What was there when this began is nothing new, and neither is what's only fetched later. */
function notice() {
  const all = now();
  if (!known) { known = new Set(all.map((one) => one.id)); return; }
  const fresh = all.filter((one) => !known.has(one.id));
  for (const one of fresh) known.add(one.id);
  const news = fresh.filter((one) => !(one.at < since) && !(one.rev <= from) && rules.wanted(one, chosen.kinds));
  claim(news.filter(looking)); // at once, so that another page doesn't tell of it
  gathered.push(...news.filter((one) => !looking(one)));
  if (gathered.length && !timer) timer = setTimeout(tell, TOGETHER);
}
/** They went to something that was about to be told, so no page has to tell of it any more. */
export function saw() {
  const mine = gathered.filter(looking);
  if (!mine.length) return;
  gathered = gathered.filter((one) => !mine.includes(one));
  claim(mine);
}
async function tell() {
  timer = null;
  if (page.down()) return; // ae is away for a moment. Once it's back, what's still so is told
  const list = gathered, stillSo = new Set(now().map((one) => one.id));
  gathered = [];
  const mine = await claim(list.filter((one) => one.over || stillSo.has(one.id)));
  const news = isOn() ? mine.filter((one) => rules.wanted(one, chosen.kinds) && !looking(one)) : [];
  if (news.length) show(rules.alertOf(news), news[0].id);
}
/** Which of these no page in this browser has told of or shown yet. From now on they count as told. */
async function claim(list) {
  if (!list.length) return [];
  const take = () => {
    const told = remembered(TOLD, []), mine = list.filter((one) => !told.includes(one.id));
    if (mine.length) remember(TOLD, [...told, ...mine.map((one) => one.id)].slice(-KEPT));
    return mine;
  };
  return navigator.locks ? navigator.locks.request(TOLD, take) : take();
}
function show({ title, body, to }, tag) {
  try {
    const one = new Notification(title, { body, tag, icon: '../icon.svg' });
    one.onclick = () => { window.focus(); one.close(); goTo(to); };
    failed = false;
  } catch { failed = true; page.draw(); } // some browsers have them, and not for a page
  return !failed;
}
/** A piece of work has its own screen, which goes on to its builder's chat if it has one. */
function goTo({ task, talk, inbox }) {
  if (task) location.hash = says.piece(task);
  else if (inbox || !talk || !page.kept.conversations.has(talk)) location.hash = '#now';
  else location.hash = says.talk(talk);
}

/* ---- in Settings ---- */

async function turnOn() {
  failed = still = false;
  if (can() && allowed() === 'default') { try { await Notification.requestPermission(); } catch { failed = true; } }
  if (allowed() === 'default') { page.draw(); return; } // they shut the browser's question without an answer
  choose({ on: true });
  if (!isOn()) return;
  sent = show({ title: 'Alerts are on', body: 'This is how one looks.', to: {} }, 'ae-on');
  if (sent) say('Alerts are on.');
  page.draw(); // with how one looks
}
function check() {
  still = blocked();
  if (still) say('This browser still blocks them.'); else follow();
  page.draw();
}

/** The mark beside "Settings" in the list. */
export const trouble = () => (blocked() ? 'alerts blocked' : '');

const WHY_NOT = {
  none: 'This browser can\'t show alerts for a page.',
  denied: 'This browser keeps them from this page. Allow notifications for it, in the settings beside its address, and turn them on again.',
};

/** What `ui/screens/settings` shows of them on General. */
export function shownNow() {
  const how = failed ? 'none' : allowed(), on = isOn() && !failed, shut = blocked();
  return {
    on, shut, how, still, example: on && sent,
    why: WHY_NOT[how] || (on ? 'They come from this page, so keep it open. It can be behind other windows. What you\'re looking at gives none.' : 'Your browser asks you to allow them. Then ae tells you what changed while you were elsewhere.'),
    kinds: on ? rules.KINDS.map((one) => ({ ...one, checked: rules.isOn(chosen.kinds, one.id) })) : [],
  };
}
export function turnOff() { sent = false; choose({ on: false }); }
export const flip = (id) => choose({ kinds: { ...chosen.kinds, [id]: !rules.isOn(chosen.kinds, id) } });
export { turnOn, check };
