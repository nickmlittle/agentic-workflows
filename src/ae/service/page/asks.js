// The answers to a question, as a numbered list with a pointer: for the arrows, 1 to 9, Enter, the mouse and a finger. Every
// question that ae draws in a talk, about work or in the inbox has its answers here, so what keeps a press from counting by
// accident is only here too. What an answer allows isn't: that's for whoever gives the list its `then`.

import { $, h, say, small, ui } from './kit.js';

/** ms in which a press was meant for what was there before: after a question came, changed, moved or came back on screen. */
export const SETTLES = 500;
const TOO_SOON = 'That came too soon, so nothing is chosen yet. Press once more.', HIDDEN = 'Not all of this was in view, so nothing is chosen yet. Press once more.', SPACE = 'Space chooses nothing here. Press Enter or a number.';
const MOVED = 8; // pixels, from which a list isn't where it was

const at = new Map(); // list -> its marked answer
const born = new Map(); // list -> what it asked when it was drawn, and since when it asks that
const sending = new Set(); // lists whose answer is on its way
const lists = new Map(); // list -> { el, buttons, press, further, tooSoon }, as last drawn
let since = 0; // the last time that something moved, or that a press didn't count
let given = ''; // the list that the page itself gave the keyboard, until they go on in it. Space may then be meant for scrolling
let late = null; // the answer that says so: { key, id, words }

const there = ({ buttons: [first] }) => Boolean(first?.isConnected) && first.offsetParent !== null; // by its first answer, as on a phone the list itself may have no box of its own
const within = (box) => [...lists.values()].filter((list) => there(list) && box.contains(list.el));
/** Something else is on screen than a moment ago. */
export const stir = () => { since = Date.now(); };

/** `rows` are [{ id, words, then, detail, off, ticked, more, f }]. `ticked` is only there for one that can be ticked, `more` goes
 *  below it, `off` is one that can't be chosen now, and `f` is its name for the keyboard. `about` is all that a yes would be to:
 *  if that's another thing, it's another question. What the owner ticks isn't part of it. */
export function answers(key, rows, { about = null, box = true } = {}) {
  const sig = JSON.stringify([about, rows.map((one) => one.id), ui.down]);
  if (born.get(key)?.sig !== sig) born.set(key, { sig, at: Date.now() });
  if (!rows.some((one) => one.id === at.get(key))) at.set(key, rows[0]?.id);
  const buttons = rows.map((one, i) => h('button', { type: 'button', class: one.id === at.get(key) ? 'on' : '', tabindex: one.id === at.get(key) ? '0' : '-1', 'data-f': one.f || `${key}${one.id}`, 'aria-current': one.id === at.get(key) && 'true', 'aria-pressed': one.ticked === undefined ? null : String(one.ticked), 'aria-expanded': one.open === undefined ? null : String(one.open), 'aria-disabled': one.off && 'true', onclick: () => press(i), onfocus: () => mark(i) },
    h('span', { class: 'no' }, `${i + 1}.`), h('span', { class: 'what' }, one.ticked !== undefined && h('span', { class: 'box', 'aria-hidden': 'true' }, one.ticked ? '[x] ' : '[ ] '), one.words, one.detail && h('small', {}, one.detail), late?.key === key && late.id === one.id && lateLine())));
  const further = h('p', { class: 'further', hidden: true });
  const el = h('div', { class: 'opts' }, h('div', { role: 'group', 'aria-label': 'Answers' }, rows.map((one, i) => [i < rows.length - 1 ? buttons[i] : h('div', { class: 'last' }, further, buttons[i]), one.more && h('div', { class: 'rest' }, one.more)])), h('p', { class: 'hint1' }, hintFor(rows, box))), list = { el, buttons, press, further, tooSoon: (i) => notYet(i, TOO_SOON) };
  function mark(i) {
    at.set(key, rows[i].id);
    buttons.forEach((one, n) => { one.className = n === i ? 'on' : ''; one.setAttribute('tabindex', n === i ? '0' : '-1'); if (n === i) one.setAttribute('aria-current', 'true'); else one.removeAttribute('aria-current'); });
  }
  async function press(i) {
    if (sending.has(key)) return; // the second of two presses
    if (Date.now() - Math.max(since, born.get(key).at) < SETTLES) { notYet(i, TOO_SOON); return; }
    if (!inView(buttons[i], buttons.at(-1))) { notYet(i, HIDDEN); buttons[i].scrollIntoView({ block: 'nearest' }); return; }
    mark(i); unsay(); given = '';
    if (rows[i].off) return;
    sending.add(key);
    try { await rows[i].then(); } finally { sending.delete(key); }
  }
  /** Says that nothing has happened, where they pressed, so that nobody takes it for stuck or for answered. */
  function notYet(i, words) {
    stir(); unsay(); mark(i);
    late = { key, id: rows[i].id, words };
    buttons[i].querySelector('.what').append(lateLine());
    say(words);
  }
  el.onkeydown = (e) => {
    const i = buttons.indexOf(document.activeElement), number = /^[0-9]$/.test(e.key), to = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: buttons.length - 1 }[e.key];
    if (i < 0 || e.metaKey || e.ctrlKey || e.altKey || e.isComposing) return;
    if (e.key === ' ') { if (given === key) { e.preventDefault(); if (!e.repeat) notYet(i, SPACE); } return; }
    if (number || to !== undefined || e.key === 'Tab') given = '';
    if (number) { e.preventDefault(); if (!e.repeat) choose(list, Number(e.key)); } else if (buttons[to]) { e.preventDefault(); buttons[to].focus(); } // past its ends is for the page
  };
  el.onkeyup = (e) => { if (e.key === ' ' && given === key) e.preventDefault(); }; // some browsers press a button only then
  lists.set(key, list);
  return el;
}
function hintFor(rows, box) {
  if (small.matches) return box ? 'Or write something else below' : '';
  const keys = rows.length > 1 ? `1 to ${Math.min(rows.length, 9)} ${rows.some((one) => one.ticked !== undefined) ? 'ticks or chooses' : 'answers'} at once, or arrows and enter` : '1 or enter';
  return box ? `${keys} · or write something else below` : keys;
}
const lateLine = () => h('small', { class: 'late' }, late.words);
function unsay() {
  late = null;
  for (const { el } of lists.values()) el.querySelector('.late')?.replaceWith('');
}
function choose(list, number) {
  const one = list.buttons[number - 1];
  if (one) { one.focus({ preventScroll: true }); list.press(number - 1); }
}
/** Whether all of an answer can be seen, or nothing chooses it: the last one, "No", may lie over what's behind it. */
function inView(el, last) {
  const box = ['scroll', 'about1', 'cards', 'view', 'about'].map($).find((one) => one?.contains(el));
  if (!box) return true;
  const its = el.getBoundingClientRect(), { top, bottom } = box.getBoundingClientRect(), over = last.previousSibling?.hidden === false && last.previousSibling.getBoundingClientRect(), end = el === last ? bottom : Math.min(bottom, Math.max(over?.height ? over.top : last.getBoundingClientRect().top, its.top));
  return its.top >= top - MOVED && its.bottom <= end + MOVED || its.top <= top + MOVED && its.bottom >= end; // or it's taller than there's room for, and fills it
}

/** A number pressed elsewhere in `box` than in its list. Only if there's one list in it, so that it's clear which is meant. */
export function takesNumber(e, box) {
  const some = /^[1-9]$/.test(e.key) ? within(box) : [];
  if (some.length !== 1) return false;
  e.preventDefault();
  if (!e.repeat) choose(some[0], Number(e.key));
  return true;
}
/** Gives the keyboard to the last list in there: to its marked answer, or its last one. Whether there's any. */
export function focusIn(box, last = false) {
  const list = box && within(box).at(-1);
  given = last ? '' : [...lists].find(([, one]) => one === list)?.[0] || '';
  (last ? list?.buttons.at(-1) : list?.buttons.find((one) => one.className === 'on'))?.focus({ preventScroll: !last });
  return Boolean(list);
}

/** A press on an answer that came too soon, for whoever stopped it before it got here. Not on `but`, which has its answer. */
export function tooSoon(el, but) {
  for (const [key, { buttons, tooSoon: no }] of lists) { const i = buttons.findIndex((one) => one.contains(el)); if (i >= 0 && key !== but) no(i); }
}
/** On a phone, and on the page with work or the inbox, "No" lies over what's behind it, so it says there how many answers are still to come. */
function countBelow() {
  for (const { buttons, further } of lists.values()) {
    if (!buttons.length) continue;
    const end = buttons.at(-1).getBoundingClientRect().top, lies = small.matches || $('view').contains(buttons[0]), below = (from) => (lies ? buttons.slice(0, -1).filter((one) => one.getBoundingClientRect().bottom > from + MOVED).length : 0);
    const tells = (n) => { further.hidden = !n; further.textContent = n ? `${n} more ${n === 1 ? 'answer' : 'answers'} below` : ''; };
    tells(below(end));
    if (!further.hidden) tells(below(end - (further.getBoundingClientRect().height || 0))); // it lies over some of them itself
  }
}

/** Where the lists are, before the page is drawn again. */
export const places = () => new Map([...lists].filter(([, list]) => there(list)).map(([key, { buttons }]) => [key, buttons[0].getBoundingClientRect().top]));
/** After it: if one came, went or isn't where it was, the next press has to wait. `view` is what the page shows. */
let shown = '';
export function settle(was, view) {
  for (const [key, list] of lists) if (!list.el.isConnected) { lists.delete(key); if (late?.key === key) late = null; }
  const now = places(), other = view !== shown || now.size !== was.size || [...now].some(([key, top]) => !was.has(key) || Math.abs(was.get(key) - top) > MOVED);
  shown = view;
  if (other) stir();
  countBelow();
}

/** A key that's held down chooses nothing, on any button. */
export function wire() {
  document.addEventListener('keydown', (e) => { if (e.repeat && ['Enter', ' '].includes(e.key) && e.target?.closest?.('button')) { e.preventDefault(); e.stopPropagation(); } }, true);
  document.addEventListener('scroll', countBelow, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) stir(); });
}
