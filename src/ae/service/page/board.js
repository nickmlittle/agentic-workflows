// All the work that goes on, a card for each piece: beside the talk where there's room, and on the first page. What needs the
// owner has its whole question in its card, the same one as everywhere else. What it says comes from `bar-rules.js`, as in the bar.

import * as bar from './bar-rules.js';
import { markOf, tiny } from './bar.js';
import { aeDoes, DOES, doer, stepsNow } from './beside.js';
import { $, day, fresher, h, narrow, redraw, ui, when, wide } from './kit.js';
import * as rules from './rules.js';
import { many } from './rules.js';
import * as work from './work-rules.js';
import * as works from './work.js';

let page; // what `page.js` gives: goBeside
export const begin = (given) => { page = given; };

let drawn = new Map(), inside = new Map(), drawnFor = null; // the projects as `keyed` has them, what's in each, and whose it is
const places = new Map(); // conversation, or '' for the first page -> how far it was scrolled

/** With a talk it takes the place that an opened piece of work has, so that opening one moves nothing. */
const shows = (every) => every.length > 0 && !ui.desk && !ui.design && !ui.settings && (ui.view ? wide.matches && !ui.beside : !narrow.matches);

/* ---- a card ---- */
/** What's asked about it, for its card. What the lead asks in its talk is only there: with two lists, nobody knows which one a key is for. */
const asked = (one, more) => { const its = works.questionPart(one, more); return its && ui.view && more.question.kind === 'work' ? { sig: 'talk', make: () => h('p', { class: 'how1' }, 'The lead asks you about this in the talk.') } : its; };
/** Who is at it, and with what. */
function nowOf(one, how) {
  const role = doer(one), last = work.triesOf(one, work.current(one)).at(-1);
  if (['turn', 'done'].includes(how)) return '';
  if (how === 'refused' || bar.isStill(how) && how !== 'quiet') return 'Its files are kept';
  if (!role) return aeDoes(one).replace(/^ae (is )?/, 'ae: ');
  const step = last && works.entriesOf(one, last).findLast((each) => each.kind === 'activity' && DOES[each.data.what]);
  return `${role.charAt(0).toUpperCase()}${role.slice(1)}: ${!step ? 'is starting' : `${DOES[step.data.what]} ${['read', 'edit'].includes(step.data.what) ? rules.lastPart(step.text) : rules.oneLine(step.text)}`}`;
}
const changedIn = (one) => { const told = works.changedBy(one)?.told; return told?.files.length ? work.sum(told).replace(',', ' changed,') : ''; };
const drawPath = (steps, waits) => h('div', { class: 'path' }, steps.map(([name, its, on]) => (on && !waits ? h('span', { class: 'at', 'aria-current': 'step' }, name) : h('span', {}, on || ['waiting', 'skipped'].includes(its) ? h('span', { class: 'mark', 'aria-hidden': 'true' }, '-') : markOf(its), name, h('span', { class: 'unseen' }, `, ${works.STANDS[its] || its}`)))));
function cardOf({ one, more }) {
  const how = bar.howIs(one, more), question = asked(one, more), steps = stepsNow(one, more), { id, title } = one.task;
  return { id, sig: JSON.stringify([title, how, question?.sig, steps]), make: () => h('section', { class: `piece ${how === 'asks' ? 'you' : ''}`, 'aria-label': title, tabindex: '-1', 'data-f': `on${id}` }, // so that a press anywhere on it puts the keyboard in it
    h('button', { type: 'button', class: 'opens', 'data-f': `card${id}`, onclick: () => page.goBeside(id) }, markOf(how), h('span', {}, title), h('u', {}, 'Open')),
    h('div', {}, question ? question.make() : [h('p', { class: `how1 ${how === 'quiet' ? 'bad' : ''}` }), h('div', { class: 'far1' }), h('p', { class: 'muted now1' }, h('span', { class: 'who1' }), h('span', { class: 'files1' })), drawPath(steps, how === 'turn')])) };
}
/** What changes with the time is put in its place, so that nothing is drawn again for it. */
function fill(el, { one, more }) {
  const how = bar.howIs(one, more), far = bar.far(one, more), put = (cls, words) => { const its = el.querySelector(`.${cls}`); if (its.textContent !== words) its.textContent = words; };
  if (!el.querySelector('.now1')) return; // it asks something
  const now = nowOf(one, how), files = changedIn(one);
  put('how1', `${bar.detail(one, more)}.`); put('who1', now); put('files1', `${now && files && ' · '}${files}`);
  const box = el.querySelector('.far1'), sig = JSON.stringify([far, how]);
  if (box.sig !== sig) { box.sig = sig; box.replaceChildren(...(far ? [tiny(far, { big: true, still: bar.isStill(how) })] : [])); }
}

/* ---- drawing ---- */
const goneOf = (its) => its.map(({ one, more }) => ({ title: one.task.title, how: bar.stageOf(one, more), at: Date.parse(one.task.ended) || 0 })).sort((a, b) => b.at - a.at).map((it) => ({ ...it, when: it.at ? when(it.at) : '' }));
function drawGone(el, list, home) {
  const today = list.every(({ at }) => day(at) === 'Today');
  redraw(el, list.length > 0 && [!home && h('h4', { class: 'over' }, today ? 'Merged today' : 'Merged'), h('ul', { class: 'lately' }, list.map(({ title, how, when: at }) => h('li', {}, markOf('done'), h('span', {}, home ? `${how}: ${title}` : `${title}${how.replace('Merged', '')}`), h('span', {}, at))))]);
}
/** One project: its cards, and below them what was merged. On the first page its name is above them. */
function sectionOf({ id, name }, home) {
  const its = { cards: h('div', { class: 'cards' }), gone: h('div'), store: new Map(), sig: '' };
  inside.set(id, its);
  return h('section', { 'aria-label': name }, home && h('h4', { class: 'over' }, name), its.cards, its.gone);
}
/** `every` is all about each conversation. With `all`, nothing is taken over from before. */
export function draw(every, all) {
  const box = $('cards'), home = !ui.view, on = shows(every), whose = on ? ui.view : null;
  if (drawnFor !== null && drawnFor !== whose) places.set(drawnFor, box.scrollTop);
  $('board').hidden = !on;
  if (all || drawnFor !== whose) { drawn = new Map(); inside = new Map(); box.replaceChildren(); } // also so that a question has only one list of answers in the page
  if (!on) { drawnFor = null; return; }
  const some = every.filter((p) => home || p.id === ui.view).map((p) => ({ id: p.id, name: p.name, its: works.inBar(p.id) })).filter(({ its }) => its.length), hows = some.flatMap(({ its }) => its).map(({ one, more }) => bar.howIs(one, more)), n = hows.filter((how) => how === 'going').length;
  const title = home ? 'All the work' : `Work in ${every.find((p) => p.id === ui.view).name}`, state = ui.down ? 'stopped' : n ? `${n} at work` : 'nobody at work';
  if (all || drawnFor !== whose || fresher('boardhead', [title, state])) $('boardhead').replaceChildren(h('h3', {}, title), h('span', { class: 'muted' }, state));
  box.className = home && some.length ? 'home' : '';
  works.keyed(box, drawn, some.length ? some.map((p) => ({ ...p, sig: p.name })) : [{ id: 'nothing', sig: '' }], (p) => (p.its ? sectionOf(p, home) : h('p', { class: 'muted' }, home ? 'Nothing is going on. Open a project and tell its lead what you\'d like.' : 'Nothing is going on here. Work that you approve is shown here while it\'s built.')));
  for (const { id, its } of some) {
    const part = inside.get(id), live = its.filter((it) => !it.merged), gone = goneOf(its.filter((it) => it.merged)), sig = JSON.stringify(gone);
    works.keyed(part.cards, part.store, live.map(cardOf), (it) => it.make());
    for (const it of live) fill(part.store.get(it.one.task.id).el, it);
    if (part.sig !== sig) { part.sig = sig; drawGone(part.gone, gone, home); }
  }
  if (drawnFor !== whose) { drawnFor = whose; box.scrollTop = places.get(whose) || 0; }
}
/** Goes there with the keyboard: to the first that needs them, or else to the first of them. */
export const focus = () => ($('cards').querySelector('.piece.you .opens') || $('cards').querySelector('.opens') || $('cards')).focus();
