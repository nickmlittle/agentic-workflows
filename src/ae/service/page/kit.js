// What the page draws with, and what only this page knows. Whatever an agent wrote goes in as text, never as HTML.

import * as rules from './rules.js';

export const $ = (id) => document.getElementById(id);
export const small = matchMedia('(max-width: 699px)');
/** No room for the bar, the talk and someone beside it. */
export const narrow = matchMedia('(max-width: 1099px)');
/** Room for the work beside the talk all the time. */
export const wide = matchMedia('(min-width: 1600px)');

/* What only this page knows. `view` is the conversation on screen, `beside` the work that's open
   beside it, `desk` the work or the inbox with the whole page, `design` what's tried,
   `settings` the part of the settings that's open */
export const ui = { view: '', beside: '', desk: null, design: null, settings: null, visit: new Set(), whint: '', ending: false, follow: true, stuck: true, news: 0, placed: '', opened: new Set(), hint: '', down: '', trying: '', tried: '', ready: false, adding: false, panel: '', other: '', typed: '', folders: [], ticked: new Map(), shown: new Map(), own: {} };

export const remembered = (name, usual) => { try { return JSON.parse(localStorage.getItem(name)) || usual; } catch { return usual; } };
export const remember = (name, value) => { try { localStorage.setItem(name, JSON.stringify(value)); } catch { /* a private window: it forgets */ } };
const DRAFTS = 'ae-drafts', SEEN = 'ae-seen-work';
export const drafts = remembered(DRAFTS, {});
export function draft(key, words) { if (words) drafts[key] = words; else delete drafts[key]; remember(DRAFTS, drafts); }
/** Merged work that the owner has looked at. It has no line in the bar any more. */
const looked = new Set(remembered(SEEN, []));
export const hasSeen = (task) => looked.has(task);
export function noteSeenWork(task) { if (!looked.has(task)) { looked.add(task); remember(SEEN, [...looked].slice(-200)); } }

export function h(tag, props = {}, ...inside) {
  const el = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (name.startsWith('on')) el[name] = value; else if (value === true) el.setAttribute(name, ''); else if (value !== false && value != null) el.setAttribute(name, value);
  }
  el.append(...inside.flat(9).filter((one) => one || one === 0));
  return el;
}
export const button = (name, press, cls = 'plain', more = {}) => h('button', { type: 'button', class: cls, 'data-f': name, onclick: press, ...more }, name);
/** What's going on in the line of steps. The turning line looks like "not needed" whenever it's level. */
export const ring = () => h('span', { class: 'ring', 'aria-hidden': 'true' });
export const spin = () => h('span', { class: 'spin', 'aria-hidden': 'true' });
/** What a mark says, for the talk: that has a dot for each. */
const DOTS = { '✓': 'ok', '>': 'ok', '-': 'no', '!': 'failed', '●': 'asks' };
export const marked = (mark, cls, ...words) => h('div', { class: 'said' }, h('span', { class: `mark ${cls} ${DOTS[mark] || ''}`, 'aria-hidden': 'true' }, mark), h('div', {}, words));
const inline = (parts) => parts.map((one) => (one.code ? h('code', {}, one.code) : one.bold ? h('strong', {}, one.bold) : one.text));
/** What an agent wrote. With `copy`, the id of the message, each block in it gets a Copy button. */
export const prose = (text, { copy = '', live = false, headings = false } = {}) => h('div', { class: 'prose' }, rules.prose(text, live, headings).map((part, i) => (part.head ? h('h4', {}, inline(part.head)) : 'block' in part ? drawBlock(part, copy && `copy-${copy}-${i}`) : part.table ? drawTable(part.table) : part.numbers ? h('ol', {}, part.list.map((one, n) => h('li', { value: parseInt(part.numbers[n], 10) }, h('span', {}, inline(one))))) : part.list ? h('ul', {}, part.list.map((one) => h('li', {}, h('span', {}, inline(one))))) : h('p', {}, inline(part.words)))));
/** One that's wider than the talk is scrolled by itself. */
const drawTable = ([head, ...rows]) => h('div', { class: 'grid', tabindex: '0', role: 'group', 'aria-label': 'Table' }, h('table', {}, h('thead', {}, h('tr', {}, head.map((one) => h('th', { scope: 'col' }, inline(one))))), h('tbody', {}, rows.map((row) => h('tr', {}, row.map((one) => h('td', {}, inline(one))))))));
/** Changed lines, each with its sign in front, on a fill of their own. */
export const changedLines = (lines) => lines.map((one, i) => h('span', { class: { '+': 'plus', '-': 'minus' }[one[0]] }, `${one || ' '}${i < lines.length - 1 ? '\n' : ''}`));
const isDiff = (lines) => lines.length > 1 && lines.some((one) => /^\+/.test(one)) && lines.every((one) => /^[-+ ]/.test(one));
export const bullets = (list) => prose(list.map((one) => `- ${one.replace(/\s*\n\s*/g, ' ')}`).join('\n'));

const COPIED = 2000; // ms that the button says so
const COULDNT = 'Couldn\'t copy. Select the text to copy it yourself.';
const copies = new Map(); // what came of pressing Copy, by the button's `data-f`. It's kept here, as the button may be drawn again
const presses = new Map(); // the last press on each, as an earlier one may be done later
/** A text to use elsewhere. Until it's closed it has no button, so that nobody copies half of it. */
function drawBlock({ block, closed }, key) {
  const can = Boolean(key && closed), lines = block.split('\n'), el = h('div', { class: 'block' }, h('pre', {}, isDiff(lines) ? changedLines(lines) : block), can && [button('Copy', () => copy(key, block), 'plain', { 'data-f': key }), h('p', { hidden: true }, COULDNT)]);
  if (can) showCopied(key, el); // so it's the same as the one on screen, and `patch` leaves that where it is
  return el;
}
function showCopied(key, within = document) {
  const pressed = within.querySelector(`[data-f="${CSS.escape(key)}"]`), how = copies.get(key)?.how;
  if (!pressed) return; // it isn't on screen any more
  pressed.textContent = how === 'copied' ? 'Copied' : 'Copy';
  pressed.nextElementSibling.hidden = how !== 'failed';
}
async function copy(key, text) {
  const now = { how: 'copied' }, isLast = () => presses.get(key) === now;
  presses.set(key, now);
  say(''); // or the same words wouldn't be read out a second time
  try { await navigator.clipboard.writeText(text); } catch { now.how = 'failed'; } // also if there's no clipboard
  if (!isLast()) return;
  copies.set(key, now);
  showCopied(key);
  setTimeout(() => { if (isLast()) say(now.how === 'copied' ? 'Copied.' : COULDNT); }, 50);
  if (now.how === 'copied') setTimeout(() => { if (copies.get(key) === now) { copies.delete(key); showCopied(key); } }, COPIED);
}
/** For screen readers. */
export const say = (words) => { $('tell').textContent = words; };

const DAY = 86400000;
const midnight = (when) => new Date(when).setHours(0, 0, 0, 0);
export const day = (when) => { const gone = Math.round((midnight(Date.now()) - midnight(when)) / DAY); return gone < 1 ? 'Today' : gone === 1 ? 'Yesterday' : new Date(when).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); };
export const clock = (when) => new Date(when).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
export const shortDay = (when) => (day(when) === 'Today' ? clock(when) : day(when) === 'Yesterday' ? 'Yesterday' : new Date(when).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }).replace(',', ''));
/** The time, with its day if that isn't today. */
export const when = (at) => (day(at) === 'Today' ? clock(at) : `${shortDay(at)}, ${clock(at)}`);
export const homeless = (path) => path.replace(/^\/(Users|home)\/[^/]+(?=\/|$)/, '~').replace(/^[A-Z]:\\Users\\[^\\]+(?=\\|$)/i, '~');

export const after = { toggled() {} }; // what has to be done once something was opened or closed
/** A line that opens for more, and stays open when it's drawn again. */
export function opens(key, head, words, inside) {
  const el = h('details', { open: ui.opened.has(key) }, h('summary', { 'data-f': key, onclick: () => { if (el.open) ui.opened.delete(key); else ui.opened.add(key); } }, h('span', {}, head), h('span', { class: 'more' }, h('span', { class: 'shut' }, words), h('span', { class: 'open' }, 'Close'))), inside);
  el.ontoggle = () => { if (el.isConnected) after.toggled(); };
  return el;
}

/** A part that opens where it stands. Only that is drawn again, so nothing above it moves and nothing is asked for. */
export function folds(key, make) {
  let el = null;
  const flip = () => { if (ui.opened.has(key)) ui.opened.delete(key); else ui.opened.add(key); const had = el; el = make(ui.opened.has(key), flip); had.replaceWith(el); el.querySelector(`[data-f="${CSS.escape(key)}"]`)?.focus({ preventScroll: true }); after.toggled(); };
  el = make(ui.opened.has(key), flip);
  return el;
}
/** A line of the talk: a dot that says how it stands, or none, and what's beside it. */
export const row = (dot, ...inside) => h('div', { class: 'row' }, h('span', dot === null ? {} : { class: `dot ${dot}`, 'aria-hidden': 'true' }), h('div', {}, inside));

/** Words of the owner's own, kept until they're sent. */
export function ownWords(key, label, name, take, one = false) {
  const wrong = h('p', { role: 'alert' }), box = h(one ? 'input' : 'textarea', { ...(one ? { type: 'text', autocomplete: 'off' } : { rows: 2 }), 'data-f': `${key}words`, oninput: () => { draft(key, box.value); after.typed?.(); } });
  box.value = drafts[key] || '';
  return h('form', { class: 'field', onsubmit: (e) => { e.preventDefault(); if (!box.value.trim()) { wrong.textContent = 'There\'s nothing in it yet.'; return; } take(box.value.trim()); } }, h('label', {}, label, box), h('button', { type: 'submit', class: 'solid' }, name), wrong);
}
export const askKey = (id) => `ask-${id}`;
/** Whether the box for own words is open under a question. It is if something was written in it. */
export const turned = (id) => ui.own[id] ?? Boolean(drafts[askKey(id)]);

let sigs = {};
export const fresher = (key, what) => { const sig = JSON.stringify(what); if (sigs[key] === sig) return false; sigs[key] = sig; return true; };
export const forget = () => { sigs = {}; };
/** Draws again without losing where the keyboard is. */
export function redraw(box, ...inside) {
  const was = box.contains(document.activeElement) && document.activeElement, f = was && was.dataset.f, from = was && was.selectionStart, to = was && was.selectionEnd;
  box.replaceChildren(...inside.flat(9).filter(Boolean));
  const el = f && box.querySelector(`[data-f="${CSS.escape(f)}"]`);
  if (!el) return;
  el.focus({ preventScroll: true });
  if (el.tagName === 'TEXTAREA' || el.type === 'text') el.setSelectionRange(from, to);
}
/** While words come in, only the last part changes, so what's selected above it stays selected. */
export function patch(old, fresh) {
  const a = [...old.children], b = [...fresh.children];
  b.forEach((el, i) => { if (!a[i]) old.append(el); else if (!a[i].isEqualNode(el)) a[i].replaceWith(el); });
  a.slice(b.length).forEach((el) => el.remove());
}

/** The kit's font is inside its style sheet as data, which the page's policy doesn't load from there. So its bytes are
 *  handed to the browser, which fetches nothing for them. */
export async function font(at) {
  const sheetText = await (await fetch(at)).text();
  const data = sheetText.match(/base64,([A-Za-z0-9+/=]+)/)?.[1];
  if (!data) return;
  const face = new FontFace('Inter Kit', Uint8Array.from(atob(data), (c) => c.charCodeAt(0)), { weight: '100 900' });
  document.fonts.add(await face.load());
}
