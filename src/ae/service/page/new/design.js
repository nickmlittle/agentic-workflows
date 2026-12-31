// A design, tried over the whole screen, one at a time. It's code that an agent wrote, so it runs in the frame that the
// browser shuts in, and the page never sends it anything. See docs/designs-shut-in.md.

import * as api from '../api.js';
import * as rules from '../design-rules.js';
import { shutFrame } from '../frame.js';
import { $, h, say } from '../kit.js';

const SILENT = 10000; // ms without a word, after which it counts as not opened
const RETRY = 1500; // ms, as for the page itself
const FINE = ['opening', 'opened'];
const KEPT = { silent: 'It said nothing for 10 seconds.', left: 'It went to another address, or began again by itself.', stopped: 'It tried to go to another address, and the browser stopped it.' };
const WHY = { failed: 'Something in it went wrong before it had opened.', silent: 'It said nothing for 10 seconds, so ae closed it.', left: 'It went to another address, or began again by itself. ae doesn\'t follow it there, so it closed it.', stopped: 'It tried to go to another address. Your browser says that it stopped that, and ae closed the design.' };

const verdicts = new Map(); // design -> { how, words }: how it went the last time it was opened here
const untold = new Map(); // design -> how it went, until ae has taken it
let shown = null; // what's over the screen: the set, which of it, how wide, and its frame
let changed = () => {};

/** The newest version of the designs that a chat knows by this name, if there are any. */
export const setNamed = (kept, conversation, name) => rules.newest([...kept.design_sets.values()], { conversation, name });

/** Why it doesn't open, or nothing if nothing says that. A failure that ae kept counts until the design said that it
 *  opened. */
export function wrongWith(set, key) {
  const here = verdicts.get(rules.idOf(set, key));
  if (here && !FINE.includes(here.how)) return here;
  if (here?.how === 'opened') return null;
  return key in (set.failed || {}) ? { how: 'failed', words: set.failed[key] } : null;
}

/** Has ae keep how it went, and tries again until ae has it: ae can be away just then. Only the last one counts. */
async function pass(id, went) {
  const goes = untold.has(id);
  untold.set(id, went);
  if (goes) return; // the one before is still on its way, and this goes after it
  while (untold.has(id)) {
    const now = untold.get(id);
    try { await api.post('design_opened', now); } catch (error) {
      if (error instanceof api.Down || error instanceof api.Locked) { await new Promise((then) => { setTimeout(then, RETRY); }); continue; }
    } // anything else is ae's answer: it doesn't take this one
    if (untold.get(id) === now) untold.delete(id);
  }
}

/** How it went. One that doesn't open is stopped: its frame goes. */
function became(live, how, words = '') {
  if (shown?.live !== live) return;
  const { set, key } = shown, id = rules.idOf(set, key);
  live.how = how;
  clearTimeout(live.timer);
  if (how !== 'gone') verdicts.set(id, { how, words });
  if (!FINE.includes(how)) { live.frame?.remove(); live.frame = null; }
  // ae keeps it with this version. What it said itself of a file, it knows already.
  const known = key in (set.failed || {}) || untold.has(id);
  if (how === 'opened' ? known : how !== 'gone') pass(id, { set: set.id, key, opened: how === 'opened', words: KEPT[how] || words });
  if (!FINE.includes(how)) {
    const why = how === 'gone' ? words : WHY[how] || words;
    shown.over.hidden = false;
    shown.over.replaceChildren(h('h3', {}, 'This one doesn\'t open'), h('p', {}, why), h('button', { type: 'button', class: 'btn', 'data-f': 'tryanew', onclick: mount }, 'Try again'));
    say('This design doesn\'t open.');
  }
  changed();
}

const wait = (live) => {
  clearTimeout(live.timer);
  live.timer = setTimeout(() => { if (live.how !== 'opening' || shown?.live !== live) return; if (document.hidden) wait(live); else became(live, 'silent'); }, SILENT);
};
/** A frame loads once. If it does so again, the design led it somewhere, or tried to. */
function loaded(live) {
  if (shown?.live !== live || !live.frame) return;
  if (++live.loads > 1) became(live, 'left'); else if (live.how === 'opening') wait(live);
}

function close_(live) {
  if (!live) return;
  clearTimeout(live.timer);
  live.frame?.remove();
  live.frame = null;
}

/** Opens it, or opens it anew. ae gives its address, or says why it can't be shown. */
async function mount() {
  close_(shown.live);
  const live = { how: 'opening', frame: null, loads: 0, timer: null };
  const { set, key } = shown;
  shown.live = live;
  verdicts.delete(rules.idOf(set, key));
  shown.over.hidden = true;
  let told;
  try { told = await api.get('design', { set: set.id, key }); } catch (error) { became(live, 'gone', error.message); return; }
  if (shown?.live !== live) return; // it was closed or opened anew meanwhile
  if (told.problem) { became(live, 'gone', told.problem); return; }
  // Its address is ae's, but the browser gives it an origin of its own.
  live.frame = shutFrame(told.address, `${rules.called(set, rules.designOf(set, key))}, to try`, () => loaded(live));
  shown.screen.prepend(live.frame);
  fit();
  wait(live);
}

/** Its frame has the width of a phone or a laptop, and is made smaller to fit. */
function fit() {
  const frame = shown?.live?.frame, place = shown?.place;
  if (!frame || !(place.clientWidth >= 60)) return;
  const size = rules.sizes(shown.size, place.clientWidth - 24, place.clientHeight - 24);
  Object.assign(shown.screen.style, { width: `${size.width}px`, height: `${size.height}px` });
  Object.assign(frame.style, { width: `${size.wide}px`, height: `${size.inside}px`, transform: `scale(${size.by})` });
}

const choice = (f, on, words, run) => h('button', { type: 'button', class: 'btn', 'data-f': f, 'aria-pressed': String(on), onclick: run }, words);

function top() {
  const { set, key, size } = shown;
  const turn = (to) => () => { shown.key = to; top(); mount(); };
  const width = (to) => () => { shown.size = to; top(); fit(); };
  shown.head.replaceChildren(...[
    h('button', { type: 'button', class: 'underlined', 'data-f': 'tryback', onclick: close }, '‹ Back'),
    h('h2', {}, set.version > 1 ? `${set.name}, version ${set.version}` : set.name),
    set.designs.length > 1 && h('div', { role: 'group', 'aria-label': 'Design' }, set.designs.map((one) => choice(`trykey${one.key}`, one.key === key, rules.called(set, one), turn(one.key)))),
    h('div', { role: 'group', 'aria-label': 'Size' }, [['phone', 'Phone'], ['laptop', 'Laptop']].map(([value, words]) => choice(`trysize${value}`, value === size, words, width(value)))),
    h('button', { type: 'button', class: 'underlined', 'data-f': 'tryagain', onclick: mount }, 'Start it again'),
  ].filter(Boolean));
}

export function tryIt(set, key) {
  close();
  const head = h('header', {}), screen = h('div', { class: 'screen' }), over = h('div', { class: 'shutdown', hidden: true });
  const place = h('div', { class: 'place' }, screen, over);
  const el = $('tryview');
  el.setAttribute('aria-label', `${set.name}, to try`);
  el.replaceChildren(head, place);
  el.hidden = false;
  const from = document.activeElement?.dataset?.f;
  shown = { el, head, screen, over, place, set, from, key: rules.designOf(set, key).key, size: matchMedia('(max-width: 899px)').matches ? 'phone' : 'laptop', live: null };
  top();
  head.querySelector('button')?.focus();
  mount();
}

export function close() {
  if (!shown) return;
  const { el, live, from } = shown;
  close_(live);
  shown = null;
  el.replaceChildren();
  el.hidden = true;
  if (from) document.querySelector(`[data-f="${CSS.escape(from)}"]`)?.focus();
}

/** The only thing that a design can tell the page. It counts for the frame it came from. */
function hear(e) {
  const live = shown?.live, word = live?.frame && e.source === live.frame.contentWindow && rules.wordOf(e.data, e.origin);
  if (!word) return;
  if (live.how === 'opening' || ['left', 'stopped'].includes(word.how)) became(live, word.how, word.words);
}

/** `draw` draws the page again, as what it says of a design can have changed. */
export function begin(draw) {
  changed = draw;
  addEventListener('message', hear);
  addEventListener('resize', fit);
  // Escape shuts this and nothing under it.
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && shown) { e.preventDefault(); e.stopImmediatePropagation(); close(); } }, true);
}
