// The one way a question is put and answered, on Now, under a chat and beside it. An answer is only ever sent by the
// owner's own press on its button, and never by one that was meant for what was there before.

import * as api from '../api.js';
import { draft, drafts, h } from '../kit.js';
import { many } from '../rules.js';
import * as says from './now-rules.js';
import { sheet } from './sheet.js';

const LATE = 4000; // ms that it says what became of an answer that was pressed
const born = new Map(), before = new Map(), placed = new Map(), sending = new Set();
const opened = new Set(); // the questions whose "Why" is open
// By press: what was pressed here in this page's words, what was written if anything was, and until when by this page's
// clock something is shown.
const told = new Map(), ends = new Map();
let ending = ''; // the question whose press to end its work they're asked about a second time

/** Escape, or leaving, takes back "End this work?". */
export function never() {
  if (!ending) return false;
  ending = '';
  return true;
}

/** Call before a page is drawn: a card that wasn't drawn last time is a new one. */
export function fresh() {
  before.clear();
  for (const [key, one] of born) before.set(key, one);
  born.clear();
}
/** Call when something else moved under the pointer, such as another screen or a sheet. */
export function stir() { born.clear(); before.clear(); }

function since(w, answers) {
  const sig = JSON.stringify([w.question, w.about, w.options, w.pick, w.many, answers]);
  const had = born.get(w.decision) || before.get(w.decision);
  const now = had?.sig === sig ? had : { sig, at: Date.now() };
  born.set(w.decision, now);
}

/** Call once a page is drawn: a card that has moved may now be under a finger that was on its way to another. */
export function drawn() {
  const now = new Map();
  for (const el of document.querySelectorAll('[data-ask]')) {
    const id = el.dataset.ask, top = Math.round(el.getBoundingClientRect().top + scrollY), one = born.get(id);
    if (one && placed.has(id) && placed.get(id) !== top) one.at = Date.now();
    now.set(id, top);
  }
  placed.clear();
  for (const [id, top] of now) placed.set(id, top);
}

/** Whether all of the button can be seen and nothing lies over it, a sheet or the edge of what scrolls. */
function inSight(el) {
  const box = el.getBoundingClientRect(), mid = box.left + box.width / 2;
  const clear = [box.top + 2, box.bottom - 2].every((y) => el.contains(document.elementFromPoint(mid, y)));
  if (!clear) el.scrollIntoView({ block: 'center' });
  return clear;
}
/** A held key mustn't press again. */
const held = (e) => { if (e.repeat && (e.key === 'Enter' || e.key === ' ')) e.preventDefault(); };

/** Whether less than `ms` have gone since this was first asked about `key`. The page is drawn again once they have. */
function still(key, ms, draw) {
  if (!ends.has(key)) {
    ends.set(key, Date.now() + ms);
    setTimeout(draw, ms);
  }
  return Date.now() < ends.get(key);
}

/** Takes back a press. What was written with it is back in its box. */
async function takeBack(w, tell) {
  const written = told.get(w.press)?.[2];
  const taken = await tell(() => api.post('take_answer_back', { decision: w.decision, press: w.press }));
  if (taken && written) draft(...written);
  return taken;
}

/** The line that stands where the card was. All of it goes by what ae says of that press: it has Undo while ae lists the
 *  press as one that can be taken back, and after that says what became of the answer. */
function line(w, { down, tell, draw, named }) {
  // In a talk a question goes by its own words (`named`); elsewhere by what it's about.
  const [said, of] = told.get(w.press) || ['You answered', w.title || w.question];
  const words = `${said}: ${named || of}`;
  if (w.state === 'withdrawn') {
    return still(`over:${w.press}`, LATE, draw) && h('p', { class: 'answered' }, `Your answer wasn't taken, as the question is closed: ${w.title || w.question}. ${w.why}`);
  }
  if (w.state) return still(`over:${w.press}`, LATE, draw) && h('p', { class: 'answered' }, words, ' ae has it now, so it can\'t be taken back.');
  const take = () => takeBack(w, tell);
  return h('p', { class: 'answered' }, words,
    still(`undo:${w.press}`, w.left * 1000, draw) && [' ', h('button', { type: 'button', class: 'underlined', 'data-f': `undo:${w.decision}`, disabled: down, onkeydown: held, onclick: take }, 'Undo')]);
}

/** A plan that isn't agreed yet, where all of it isn't on the screen: a few lines, and the way to where it's read and
 *  agreed. */
function planToAgree(w) {
  const { outcome, tickets, hours } = w.about;
  const size = [Array.isArray(tickets) && many(tickets.length, 'ticket'), hours > 0 && `about ${many(hours, 'hour')}`].filter(Boolean).join(', ');
  return h('div', { class: 'asked', 'data-ask': w.decision, tabindex: '-1', role: 'group', 'aria-label': w.question },
    h('div', { class: 'what' },
      h('p', {}, h('b', {}, 'A plan to agree: '), outcome || w.question, size && h('span', { class: 'muted' }, ` · ${size}`))),
    h('div', { class: 'do' }, h('a', { class: 'btn', href: says.talk(w.conversation, w.about.plan), 'data-f': `look:${w.decision}` }, 'Read and agree')));
}

/** The last answer that can still be taken back, for beside Now's heading, or why one wasn't taken. It goes by its
 *  line's `name` and need. `undone` is told which question came back. */
export function receipt(ctx) {
  const { now, tell, draw, down, words, undone } = ctx;
  const last = [...now?.pressed || []].reverse().find((w) => still(`undo:${w.press}`, w.left * 1000, draw));
  const lost = !last && [...now?.settled || []].reverse().find((w) => w.state === 'withdrawn' && still(`over:${w.press}`, LATE, draw));
  if (lost) return h('p', { class: 'receipt bad', role: 'status' }, `Your answer wasn't taken, as the question is closed: ${words(lost)}. ${lost.why}`);
  if (!last) return h('p', { class: 'receipt', role: 'status' });
  const said = (told.get(last.press)?.[0] || 'You answered').replace(/^You chose “(.*)”$/, '$1');
  const take = async () => { if (await takeBack(last, tell)) undone?.(last.decision); };
  return h('p', { class: 'receipt', role: 'status' }, h('span', {}, h('b', {}, said), ` · ${words(last)}`),
    h('button', { type: 'button', class: 'underlined', 'data-f': `undo:${last.decision}`, disabled: down, onkeydown: held, onclick: take }, 'Undo'));
}

/** A question as a card. `tell` does what's asked of ae and draws again. `here` is the chat it's drawn in, if any, and
 *  `full` says that all of a plan is on the screen beside it. With `panel`, what's read and what's pinned under it come
 *  apart, as beside Now. */
export function card(w, ctx) {
  const { down, tell, draw, here = '', full = false, panel = false } = ctx;
  if (w.kind === 'plan' && !here && !full && !panel) return planToAgree(w);
  const its = sheet(w, ctx);
  const beside = full && w.kind === 'plan';
  const twice = ending === w.decision && its.presses.find((one) => one.twice);
  // Asked a second time, the card is as new, so a press on its way elsewhere doesn't end anything.
  since(w, [its.presses.map((one) => [one.id, one.label, Boolean(one.off)]), its.boxes.map((one) => one.id), Boolean(twice)]);
  const answer = (make) => async (e) => {
    const it = born.get(w.decision), press = make(e);
    if (down || sending.has(w.decision) || !it || !says.settled(it.at, Date.now()) || !inSight(e.currentTarget)) return;
    if (ending === w.decision) ending = ''; // only now: a press that came too soon leaves the question open
    sending.add(w.decision);
    const order = ctx.sending?.(w);
    // `run` does what's asked for, where that isn't an answer that could be taken back.
    const sent = await tell(press.run || (async () => {
      const { choices, words, said } = press;
      const { decision } = await api.post('answer', { decision: w.decision, ...(choices && { choices }), ...(words && { words }), undoable: true });
      const written = words && its.boxes.find((one) => one.id === press.id);
      told.set(decision.pressed, [ctx.said?.(press.id) || said, w.title || w.question, written && [written.draftKey, drafts[written.draftKey] || words]]);
      if (written) draft(written.draftKey, '');
    }));
    sending.delete(w.decision);
    if (sent) ctx.answered?.(w, order); else ctx.lost?.(w);
  };
  // What it means for them and what's recommended are one paragraph. In a chat, where there's room, each choice's detail
  // is told by itself.
  // In a chat on a phone (`phone`) a question is short, and the rest of it is under "Why".
  const folded = Boolean(ctx.phone && here && !panel) && w.kind === 'question' && its.presses.length > 0;
  const short = folded && says.consequences(w);
  const means = w.kind !== 'permission' && w.kind !== 'held' && (short ? short.words : w.about.means);
  // `bare` is where the buttons are renamed, so what's told by their old names isn't.
  const rest = ctx.bare ? [] : its.presses.filter((one) => one.detail && (!short || short.rest.some((other) => other.id === one.id))).map((one) => h('p', { class: 'muted' }, `${one.label}: `, one.detail));
  const pick = w.kind !== 'tickets' && !w.many && w.options.find((one) => w.pick.includes(one.id));
  const reason = folded && pick ? says.reasonUnderWhy(w, short.rest) : '';
  const advised = pick && its.presses.length > 0 && [h('b', {}, `Recommended: ${pick.label}`), !reason && w.pick_why && `, ${w.pick_why}`];
  const more = folded && Boolean(w.about.background || rest.length || reason), shut = more && !opened.has(w.decision);
  const why = () => { if (!opened.delete(w.decision)) opened.add(w.decision); draw(); };
  const read = [
    h('h3', {}, its.title),
    panel ? means && h('p', {}, means) : (means || advised) && h('p', {}, means, means && advised && ' ', advised),
    !shut && w.about.background && h('p', { class: 'muted' }, w.about.background),
    !beside && its.body.length > 0 && h('div', { class: 'covered' }, its.body),
    its.wait && h('p', { class: 'muted' }, its.wait),
  ];
  const button = (f, cls, run, words, off = false) => h('button', { type: 'button', class: cls, 'data-f': `${w.decision}:${f}`, disabled: down || off, onkeydown: held, onclick: run }, words);
  const turn = (to) => () => { ending = to; draw(); };
  // "Never mind" takes the very place of the press that asked, so a second press there ends nothing.
  const press = (one) => {
    const cls = `btn${one.yes ? ' yes' : ''}`;
    if (!one.twice) return button(one.id, cls, answer(() => one), one.label, one.off);
    return ending === w.decision ? button(one.id, 'btn', turn(''), 'Never mind') : button(one.id, cls, turn(w.decision), one.label, one.off);
  };
  const sure = twice && h('div', { class: 'sure2 endask', role: 'group', 'aria-label': 'End this work?' },
    h('p', {}, h('b', {}, 'End this work? '), twice.twice),
    button('endit', 'btn', answer(() => twice), 'End it'));
  const toggle = (one) => h('button', { type: 'button', class: 'btn', 'data-f': `${w.decision}:${one.id}`, 'aria-expanded': String(one.open), disabled: ctx.away && down, onkeydown: held, onclick: () => { one.turn(!one.open); draw(); document.querySelector(`[data-f="${w.decision}:box:${one.id}"]`)?.focus(); } }, one.toggle);
  const written = (one) => {
    const words = drafts[one.draftKey] || '';
    const area = h('textarea', { rows: '3', 'data-f': `${w.decision}:box:${one.id}`, value: words, oninput: (e) => {
      const typed = e.currentTarget.value, had = Boolean(drafts[one.draftKey]?.trim()), has = Boolean(typed.trim());
      draft(one.draftKey, typed);
      e.currentTarget.closest('.own').querySelector('button').disabled = down || !has;
      if (had !== has) draw(); // its line says that there's a draft
    } });
    const go = h('button', { type: 'button', class: 'btn', 'data-f': `${w.decision}:send:${one.id}`, disabled: down || !words.trim(), onkeydown: held,
      onclick: answer((e) => one.press(e.currentTarget.closest('.own').querySelector('textarea').value.trim())) }, one.go);
    return h('div', { class: 'own' }, h('label', {}, one.label, area), go);
  };
  const talkTo = ctx.talkHref ? ctx.talkHref(w) : says.talk(w.conversation, '', w.decision);
  // "Change something first" stands where the server's choices have it.
  const inOrder = () => {
    const at = (id) => w.options.findIndex((one) => one.id === id), row = its.presses.map((one) => [at(one.id), press(one)]);
    for (const one of its.boxes.filter((each) => each.toggle)) {
      const before = one.id === 'change' ? row.findIndex(([place]) => place > at('change')) : -1;
      row.splice(before < 0 ? row.length : before, 0, [w.options.length, toggle(one)]);
    }
    return row.map(([, button]) => button);
  };
  const whyButton = () => more && h('button', { type: 'button', class: 'underlined why', 'data-f': `why:${w.decision}`, 'aria-expanded': String(!shut), onclick: why }, shut ? 'Why' : 'Less');
  const buttons = !ctx.pinned && h('div', { class: 'do' },
    inOrder(),
    !here && h('a', { class: 'btn quiet', href: talkTo, 'data-f': `talk:${w.decision}` }, 'Talk about it'),
    whyButton());
  const boxes = its.boxes.filter((one) => one.open).map(written);
  const named = { 'data-ask': w.decision, role: 'group', 'aria-label': w.question };
  if (panel) {
    // Now draws what's pinned with the design system's question card, and says how (`ctx.pinned`).
    const over = [
      ctx.hinted && h('p', { class: 'trouble', role: 'alert' }, ctx.hinted),
      its.covers && h('p', { class: 'covers' }, its.covers),
      its.note && h('p', {}, its.note),
      advised && h('p', {}, advised),
      !twice && rest, // it says the same, and a phone has no room for both
      sure];
    return [
      h('div', { class: 'read', tabindex: '-1', 'data-f': `read:${w.decision}`, 'data-id': w.decision }, h('div', { class: 'asked whole', role: 'group', 'aria-label': w.question }, h('div', { class: 'what' }, read))),
      h('div', { class: 'foot asked whole', 'data-f': `foot:${w.decision}`, ...named },
        ctx.pinned ? ctx.pinned({ over, answers: [inOrder(), !here && h('a', { class: 'btn quiet', href: talkTo, 'data-f': `talk:${w.decision}` }, 'Talk about it')], boxes }) : [over, buttons, boxes]),
    ];
  }
  const what = h('div', { class: 'what' }, read, !shut && rest, !shut && reason && h('p', { class: 'muted' }, `Why ${pick.label}: ${reason}`), its.covers && h('p', { class: 'covers' }, its.covers), its.note && h('p', {}, its.note));
  const attrs = { class: its.whole && !beside ? 'asked whole' : 'asked', tabindex: '-1', 'data-f': `card:${w.decision}`, ...named };
  // A chat drawn with React puts it on the design system's question card, as Now does.
  if (ctx.pinned) return h('div', attrs, ctx.pinned({ over: [what, sure], answers: [inOrder(), !here && h('a', { class: 'btn quiet', href: talkTo, 'data-f': `talk:${w.decision}` }, 'Talk about it'), whyButton()], boxes }));
  return h('div', attrs, what, sure, buttons, boxes);
}

/** These questions, and what was just answered of those that `here` picks. */
export function cards(waits, here, ctx) {
  // Pressed here or in another page: ae lists them all.
  return [
    [...ctx.now?.pressed || [], ...ctx.now?.settled || []].filter(here).map((w) => line(w, ctx)).filter(Boolean),
    waits.map((w) => card(w, ctx)),
  ];
}
