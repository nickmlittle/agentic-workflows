// The browser's own alerts, for what changes while the owner is elsewhere. They come from this page, so it has to be open.
// What they say is in `alert-rules.js`. The choices are kept in the browser, as its permission is too.

import { $, button, fresher, h, narrow, redraw, remember, remembered, ui } from './kit.js';
import * as rules from './alert-rules.js';
import * as work from './work.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

const CHOSEN = 'ae-alerts', TOLD = 'ae-alerted';
const TOGETHER = 2000; // ms. What comes within these is one alert
const KEPT = 500; // ids that the open pages share

const read = () => { const kept = remembered(CHOSEN, {}); return { on: kept.on === true, kinds: { ...kept.kinds } }; };
let chosen = read(), open = false, failed = false;
const choose = (more) => { chosen = { ...chosen, ...more }; remember(CHOSEN, chosen); page.changed(); };
addEventListener('storage', ({ key }) => { if (key === CHOSEN) { chosen = read(); page.changed(); } }); // another page changed it

const can = () => 'Notification' in globalThis;
const allowed = () => (can() ? Notification.permission : 'none');
const isOn = () => chosen.on && allowed() === 'granted';

/* ---- what happened ---- */
let known = null, since = 0, from = 0, gathered = [], timer = null; // what this page knows of, since when and since which change, and what's to be told
const now = () => rules.happened({ ...page.kept, works: work.loaded(), entriesOf: page.entriesOf, taskOf: work.taskOf, roleOf: work.roleOf });
const looking = (one) => rules.looking(one, { focused: !document.hidden && document.hasFocus(), view: ui.beside && narrow.matches ? '' : ui.view, beside: ui.beside, desk: ui.desk });

/** After each change. What was there when the page was opened is nothing new, and neither is what's only fetched later. */
export function notice() {
  try {
    const all = now();
    if (!known) { known = new Set(all.map((one) => one.id)); since = Date.now(); from = page.rev(); return; }
    const fresh = all.filter((one) => !known.has(one.id));
    for (const one of fresh) known.add(one.id);
    const news = isOn() ? fresh.filter((one) => !(one.at < since) && !(one.rev <= from) && rules.wanted(one, chosen.kinds)) : [];
    claim(news.filter(looking)); // at once, so that another page doesn't tell of it
    gathered.push(...news.filter((one) => !looking(one)));
    if (gathered.length && !timer) timer = setTimeout(tell, TOGETHER);
  } catch (error) { console.error(error); } // the rest of the page goes on without them
}
/** They went to something that was about to be told, so no page has to tell of it any more. */
function saw() {
  const mine = gathered.filter(looking);
  if (!mine.length) return;
  gathered = gathered.filter((one) => !mine.includes(one));
  claim(mine);
}
async function tell() {
  timer = null;
  if (!ui.ready) return; // ae is away for a moment. Once it's back, what's still so is told
  const list = gathered, still = new Set(now().map((one) => one.id));
  gathered = [];
  const mine = await claim(list.filter((one) => one.over || still.has(one.id)));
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
    const one = new Notification(title, { body, tag, icon: 'icon.svg' });
    one.onclick = () => { window.focus(); one.close(); goTo(to); };
    failed = false;
  } catch { failed = true; page.changed(); } // some browsers have them, and not for a page
}
function goTo({ task, stage, talk, inbox }) {
  open = false;
  if (task) return work.seeWork(task, stage);
  if (inbox) return page.goDesk({ what: 'inbox', item: '' });
  return page.go(page.kept.conversations.has(talk) ? talk : '');
}

/* ---- the button at the top, and its panel ---- */
async function turnOn() {
  open = true; failed = false;
  if (can() && allowed() !== 'granted') { try { await Notification.requestPermission(); } catch { failed = true; } }
  if (allowed() !== 'granted') { page.changed(); return; }
  choose({ on: true });
  show({ title: 'Alerts are on', body: 'This is how one looks.', to: {} }, 'ae-on');
}
const WHY_NOT = {
  none: 'This browser can\'t show alerts for a page.',
  denied: 'This browser keeps them from this page. Allow notifications for it, in the settings beside its address, and press "Turn them on" again.',
  default: 'They\'re only shown once you allow notifications in the question that your browser asks.',
};
export function draw() {
  saw();
  const press = $('alerts'), box = $('alerting'), on = isOn(), how = allowed(), blocked = chosen.on && !on || failed;
  if (!fresher('alerts', [on, how, blocked, failed, open, chosen.kinds])) return;
  press.textContent = blocked ? 'alerts: blocked' : on ? 'alerts: on' : 'alerts: off';
  press.className = blocked ? 'bad' : '';
  press.setAttribute('aria-expanded', String(open));
  press.title = on || blocked ? '' : 'Turns on alerts on your desktop';
  press.onclick = () => { if (!on && !open) turnOn(); else { open = !open; page.changed(); } };
  box.hidden = !open;
  if (!open) return;
  const shut = () => { open = false; page.changed(); press.focus(); };
  box.onkeydown = (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); shut(); } };
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, on ? 'Alerts are on' : 'Alerts are off'), button('Close', shut, 'plain', { 'data-f': 'closealerts' })),
    !on && h('p', { class: 'prose', role: 'status' }, failed ? WHY_NOT.none : WHY_NOT[how] || 'You turned them off.'),
    on && failed && h('p', { class: 'prose bad', role: 'status' }, WHY_NOT.none),
    on && [h('p', { class: 'prose' }, 'They come from this page, so keep it open. It can be behind other windows. What you\'re looking at gives none.'),
      h('ul', { class: 'changes' }, rules.KINDS.map(drawKind)),
      h('p', { class: 'muted' }, 'An alert has the project\'s name, the title of the work and what happened. No alert just now? Then your computer may hold them back: look at the notifications of this browser in its settings, and at its focus or do not disturb.')],
    h('div', { class: 'do' }, on ? button('Turn them off', () => choose({ on: false }), 'solid', { 'data-f': 'alertsoff' }) : how !== 'none' && button('Turn them on', turnOn, 'solid', { 'data-f': 'alertson' })));
}
function drawKind({ id, name, about }) {
  const on = rules.isOn(chosen.kinds, id);
  return h('li', {}, h('label', {}, h('input', { type: 'checkbox', checked: on, 'data-f': `alert${id}`, onchange: () => choose({ kinds: { ...chosen.kinds, [id]: !on } }) }), h('span', { class: 'box', 'aria-hidden': 'true' }, on ? '[x]' : '[ ]'), h('span', { class: 'what' }, name, about && h('small', {}, about))));
}
