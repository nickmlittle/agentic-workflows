// Designs to try: their cards in the talk, and the place to try them. A design is code that an agent wrote. It runs in a
// frame that the browser shuts in, and the page never sends it anything. See docs/designs-shut-in.md.

import * as api from './api.js';
import { $, button, fresher, h, marked, prose, redraw, remember, remembered, say, small, ui } from './kit.js';
import { many } from './rules.js';
import * as rules from './design-rules.js';
import { fact, facts, sec } from './work.js';

const SILENT = 10000; // ms without a word, after which it counts as not opened
const ASKING = 1000; // ms in which the browser can say that it holds WebRTC
const RETRY = 1500; // ms, as for the page itself
const LOOKED = 'ae-looked', MOST_LOOKED = 100; // designs whose ticks are kept in this browser
const wide = matchMedia('(min-width: 1200px)');

let page; // from page.js
const lives = new Map(); // the element a design is in -> all about its frame
const cards = new Map(); // the same element in the talk -> what's around it there
const verdicts = new Map(); // design -> { how, words }: how it went the last time it was opened here
const cells = new Map(); // design -> { el, screen, over, head }, of the version on screen
const view = { size: 'phone', side: false, whole: false, sheet: false };
const looked = remembered(LOOKED, {});
const untold = new Map(); // design -> how it went, until ae has taken it

const sets = () => [...page.kept.design_sets.values()];
const setOf = (id) => page.kept.design_sets.get(id);
const newestOf = (set) => rules.newest(sets(), set);
const FINE = ['opening', 'opened', 'shown']; // `shown` is without its scripts, so nobody knows whether it would open
/** Why it doesn't open, or null if nothing says that. A failure that ae kept counts until the design ran and said that it
    opened: that it's being opened, or shown without its scripts, takes nothing back. */
function wrongWith(set, key) {
  const id = rules.idOf(set, key), here = verdicts.get(id), last = untold.get(id);
  if (here && !FINE.includes(here.how)) return here;
  if (here?.how === 'opened' || last?.opened) return null;
  return last ? { how: 'failed', words: last.words } : key in set.failed ? { how: 'failed', words: set.failed[key] } : null;
}
const badIn = (set) => set.designs.filter((one) => wrongWith(set, one.key)).length;
const beside = (set) => view.side && wide.matches && set.designs.length > 1;

/* ---- whether its scripts may run ---- */

/** Whether this browser keeps a page from calling another computer by WebRTC, as `webrtc 'block'` asks of it. Nothing in
    a design could make up for that. The page tries it itself, under the same rule, and only the browser's own word that
    it stopped it counts: that nothing came of it can have other reasons. Without that word no design's scripts run, and
    there's no way round it here: what ae's own script takes away in a design, a hostile one can get back. */
let holds = false, tested = false, asked;
const ask = () => (asked ||= new Promise((then) => {
  const Rtc = window.RTCPeerConnection || window.webkitRTCPeerConnection;
  let link = null;
  const done = (held) => { clearTimeout(timer); link?.close?.(); holds ||= held; tested = true; then(); };
  const timer = setTimeout(() => done(false), Rtc ? ASKING : 0);
  addEventListener('securitypolicyviolation', (e) => { if (e.effectiveDirective === 'webrtc') done(true); });
  try { link = new Rtc(); link.createDataChannel('ae'); link.createOffer().then((offer) => link.setLocalDescription(offer)).catch(() => {}); } catch { /* the browser says why, or it doesn't count */ }
}));
const still = () => tested && !holds;
const toTry = (set) => rules.toTry(set, badIn(set), still());

/* ---- a design in its frame ---- */

/** Opens it, or opens it anew. ae gives its address, or says why it can't be shown. */
async function mount(holder, set, one, thumb) {
  close(lives.get(holder));
  const live = { holder, set, one, thumb, how: 'opening', frame: null, loads: 0, timer: null, runs: false };
  lives.set(holder, live);
  verdicts.set(rules.idOf(set, one.key), { how: 'opening', words: '' });
  follow();
  let told;
  try { [told] = await Promise.all([api.get('design', { set: set.id, key: one.key }), ask()]); } catch (error) { if (lives.get(holder) === live) became(live, error instanceof api.Down || error instanceof api.Locked ? 'down' : 'gone', error.message); return; }
  if (lives.get(holder) !== live) return; // it was closed or opened anew meanwhile
  if (told.problem) { became(live, 'gone', told.problem); return; }
  live.runs = holds;
  // Its address is ae's, but the browser gives it an origin of its own: no `allow-same-origin`, here or in what's sent with
  // it. What's there is ae's own page, which has the design in a frame within, and keeps its scripts off without this word
  live.frame = h('iframe', { sandbox: 'allow-scripts', referrerpolicy: 'no-referrer', title: thumb ? '' : `${rules.called(set, one)}, to try`, ...(thumb && { inert: true, tabindex: '-1', 'aria-hidden': 'true', loading: 'lazy' }), onload: () => loaded(live), src: `${told.address}${live.runs ? '#run' : ''}` });
  holder.prepend(live.frame);
  live.window = live.frame.contentWindow;
  follow(); // also whether its scripts are off
  if (!thumb) wait(live); // one in the talk only begins once it's near the screen
}
function wait(live) {
  clearTimeout(live.timer);
  live.timer = setTimeout(() => { if (live.how !== 'opening' || lives.get(live.holder) !== live) return; if (document.hidden) wait(live); else became(live, 'silent'); }, SILENT);
}
/** A frame loads once. If it does so again, the design led it somewhere, or tried to. */
function loaded(live) {
  if (lives.get(live.holder) !== live) return;
  if (live.frame.contentWindow !== live.window) { live.window = live.frame.contentWindow; live.loads = 0; } // the page itself moved it
  if (++live.loads > 1) became(live, 'left'); else if (live.how === 'opening') wait(live);
}
function close(live) {
  if (!live) return;
  clearTimeout(live.timer);
  live.frame?.remove();
  live.frame = null;
  lives.delete(live.holder);
  if (live.how === 'opening') verdicts.delete(rules.idOf(live.set, live.one.key)); // it never came to one
}
const KEPT = { silent: 'It said nothing for 10 seconds.', left: 'It went to another address, or began again by itself.', stopped: 'It tried to go to another address, and the browser stopped it.' };
/** How it went. A design that doesn't open is stopped: its frame goes, and the others go on. */
function became(live, how, words = '') {
  const { set, one } = live, was = live.how;
  live.how = how;
  if (how === 'down') { live.frame?.remove(); follow(); return; }
  const id = rules.idOf(set, one.key);
  verdicts.set(id, { how, words });
  clearTimeout(live.timer);
  if (!FINE.includes(how)) { live.frame?.remove(); live.frame = null; }
  // ae keeps it with this version. What it said itself of a file, it knows already. Only a design that ran says anything
  // about itself: without its scripts nothing here could take a failure back again
  const kept = one.key in (setOf(set.id) || set).failed || untold.has(id);
  if (live.runs && (how === 'opened' ? kept : how !== 'gone')) pass(id, { set: set.id, key: one.key, opened: how === 'opened', words: KEPT[how] || words });
  if (!FINE.includes(how) && was !== how && !live.thumb) say(`${rules.called(set, one)} doesn't open.`);
  follow();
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
/** The only thing that a design can tell the page. It counts for the frame it came from, and once. That it left, or was
    stopped on its way, comes from ae's own page around it, and counts at any time. */
function hear(e) {
  const live = e.source && [...lives.values()].find((one) => one.frame && one.frame.contentWindow === e.source), word = live && rules.wordOf(e.data, e.origin);
  if (!word || (word.how === 'shown') === live.runs) return; // without its scripts it can only be shown, and with them never
  if (live.how === 'opening' || ['left', 'stopped'].includes(word.how)) became(live, word.how, word.words);
}
/** What isn't on the screen any more doesn't run any more. */
function sweep() {
  for (const [holder, live] of lives) if (!$('log').contains(holder) && !$('stage').contains(holder)) close(live);
  for (const holder of cards.keys()) if (!$('log').contains(holder)) cards.delete(holder);
}

/* ---- in the talk ---- */
export const sigOf = (id) => { const set = setOf(id); return set && [id, newestOf(set).id]; };
export function draw(it) {
  const set = setOf(it.set);
  if (!set) return h('div');
  const several = set.designs.length > 1, open = (key) => () => page.goDesign({ set: set.id, key });
  if (newestOf(set) !== set) return marked('·', '', h('div', { class: 'note' }, `${set.name}, version ${set.version}: ${rules.letters(set)}`, button('Open', open(rules.designOf(set, '').key), 'plain', { 'data-f': `d${set.id}`, 'aria-label': `Open version ${set.version} of ${set.name}` })));
  const head = h('h3');
  const list = set.designs.map((one) => {
    const holder = h('span', { class: 'thumb' }), under = h('small'), go = h('u');
    cards.set(holder, { set, one, head, under, go, begun: false });
    return h('li', {}, h('button', { type: 'button', class: 'card', 'data-f': `d${set.id}${one.key}`, onclick: open(one.key) }, holder, h('span', { class: 'cap' }, h('b', {}, rules.called(set, one)), under, go)));
  });
  return h('div', { class: 'ask' }, marked('·', '', head, h('div', { class: 'body' }, h('ul', { class: `trio n${list.length}` }, list), set.says && prose(set.says), h('p', { class: 'muted' }, `No agent has seen ${several ? 'them' : 'it'}. On this laptop you look yourself.`))));
}
/** What the cards say now, in place: drawing one again would open its design again. */
function drawCards() {
  for (const [holder, card] of cards) {
    const set = setOf(card.set.id) || card.set, { one } = card, wrong = wrongWith(set, one.key);
    if (!card.begun) { card.begun = true; if (!wrong) { mount(holder, set, one, true); return drawCards(); } } // it comes back here
    card.head.textContent = `${toTry(set)}: ${set.name}`;
    card.under.textContent = one.line;
    card.go.textContent = wrong ? 'See what\'s wrong' : `${still() ? 'Look at' : 'Try'} ${set.designs.length > 1 ? one.key : 'it'}`;
    holder.className = wrong ? 'thumb gone' : 'thumb';
    if (wrong && !lives.get(holder)?.frame) holder.replaceChildren('doesn\'t open');
  }
}

/* ---- trying them ---- */
export const fits = ({ set, key }) => Boolean(setOf(set)?.designs.some((one) => one.key === key));
const now = () => { const set = setOf(ui.design.set); return { set, one: rules.designOf(set, ui.design.key) }; };
const show = (key, set = ui.design.set) => page.goDesign({ set, key: rules.designOf(setOf(set), key).key });
const press = (change) => () => { change(); drawTrying(); };

const seg = (label, list, on, pick) => h('div', { class: 'seg', role: 'group', 'aria-label': label }, list.map(([value, name, more]) => h('button', { type: 'button', 'data-f': `${label}${value}`, 'aria-pressed': String(value === on), onclick: () => pick(value) }, name, more)));
function drawTools(set, one) {
  const several = set.designs.length > 1, two = beside(set), all = rules.versions(sets(), set);
  return [several && !two && seg('Design', set.designs.map((each) => [each.key, h('span', {}, h('b', {}, each.key), h('span', { class: 'long' }, ` ${each.name}`)), wrongWith(set, each.key) && h('span', { class: 'mark bad' }, ' !', h('span', { class: 'unseen' }, ' doesn\'t open'))]), one.key, (key) => show(key)),
    several && wide.matches && button(view.side ? 'One at a time' : 'Side by side', press(() => { view.side = !view.side; view.sheet = false; }), 'plain', { 'data-f': 'side' }), // the same button in the same place, there and back
    two && view.size === 'laptop' && h('p', { class: 'muted', id: 'tiny' }),
    all.length > 1 && h('label', { class: 'vers' }, h('span', { class: 'unseen' }, 'Version'), h('select', { 'data-f': 'vers', onchange: (e) => show(one.key, e.target.value) }, all.map((each) => h('option', { value: each.id, selected: each === set }, `Version ${each.version}${each === all.at(-1) && !small.matches ? ', newest' : ''}`)).reverse())),
    h('span', { class: 'gap' }), seg('Size', [['phone', 'Phone'], ['laptop', 'Laptop']], view.size, (size) => press(() => { view.size = size; })()),
    button(view.whole ? 'Show ae again' : 'Whole window', press(() => { view.whole = !view.whole; }), 'plain wholebtn', { 'data-f': 'whole' })];
}
/** Closes each design here before its place goes, so that none can still say something afterwards. */
function empty() {
  for (const { screen } of cells.values()) close(lives.get(screen));
  cells.clear();
}
/** One place for each design of this version. They stay, so going from one to another opens nothing again. */
function drawStage(set, one) {
  if (!cells.has(rules.idOf(set, set.designs[0].key))) {
    empty();
    $('stage').replaceChildren(...set.designs.map((each) => {
      const over = h('div', { class: 'shutdown', hidden: true }), screen = h('div', { class: 'screen' }, over), called = h('b'), anew = () => mount(screen, set, each);
      const head = h('div', { class: 'colhead' }, h('b', {}, rules.called(set, each)), set.pick === each.key && h('span', { class: 'tag' }, 'the lead\'s pick'), h('small', {}, each.line));
      const el = h('div', { class: 'col' }, head, h('div', { class: 'cell' }, h('figure', { class: 'mat' }, h('figcaption', {}, h('span', {}, called), h('button', { type: 'button', 'aria-label': `Start ${rules.called(set, each)} again`, onclick: anew }, 'Start it again')), screen)));
      cells.set(rules.idOf(set, each.key), { el, head, called, screen, over, anew, begun: false });
      return el;
    }));
  }
  for (const each of set.designs) {
    const cell = cells.get(rules.idOf(set, each.key)), two = beside(set);
    cell.el.hidden = !two && each !== one; cell.head.hidden = !two;
    cell.called.textContent = two ? `Design ${each.key}` : `The design: ${rules.called(set, each)}${set.version > 1 || newestOf(set) !== set ? `, version ${set.version}` : ''}`;
    if (!cell.el.hidden && !cell.begun) { cell.begun = true; cell.anew(); }
  }
}
const WHY = { failed: 'Something in it went wrong before it had opened.', silent: 'It said nothing for 10 seconds, so ae closed it.', left: 'It went to another address, or began again by itself. ae doesn\'t follow it there, so it closed it. Your browser didn\'t say whether it stopped it before anything was asked for.', stopped: 'It tried to go to another address. Your browser says that it stopped that, and ae closed the design.', down: 'ae isn\'t running.' };
function drawWrong(set) {
  for (const each of set.designs) {
    const cell = cells.get(rules.idOf(set, each.key)), live = lives.get(cell.screen), how = live && !FINE.includes(live.how) ? live.how : '', words = how === 'down' ? '' : wrongWith(set, each.key)?.words;
    cell.over.hidden = !how;
    if (fresher(`wrong${each.key}`, [set.id, how, words])) redraw(cell.over, how && [h('h3', {}, how === 'down' ? 'This one can\'t be opened now' : 'This one doesn\'t open'), h('p', {}, WHY[how] || words), how === 'failed' && words && h('p', { class: 'muted' }, 'What it said itself: ', h('q', {}, words)), set.designs.length > 1 && how !== 'down' && h('p', { class: 'muted' }, 'You can go on with the others.'), button('Try again', () => { cell.el.querySelector('figcaption button').focus(); cell.anew(); }, 'solid', // it goes, and the keyboard stays near
 { 'data-f': `again${each.key}` })]);
  }
}
function tick(set, one, i) {
  const id = rules.idOf(set, one.key), on = (looked[id] || []).includes(i);
  return h('li', {}, h('label', {}, h('input', { type: 'checkbox', checked: on, 'data-f': `look${i}`, onchange: () => {
    const all = (looked[id] || []).filter((each) => each !== i);
    delete looked[id]; // so that the ones looked at last are the last ones
    looked[id] = on ? all : [...all, i];
    for (const old of Object.keys(looked).slice(0, -MOST_LOOKED)) delete looked[old];
    remember(LOOKED, looked);
    drawTrying();
  } }), h('span', { class: 'box', 'aria-hidden': 'true' }, on ? '[x]' : '[ ]'), h('span', {}, one.look[i])));
}
function drawAbout(set, one) {
  const last = newestOf(set), wrong = wrongWith(set, one.key), two = beside(set), others = set.designs.length - badIn(set), went = verdicts.get(rules.idOf(set, one.key));
  const goOn = !others ? '' : still() ? ` You can still look at the other${others === 1 ? ' one' : 's'}.` : ` ${others === 1 ? 'The other one does' : 'The others do'}, so you can go on with ${others === 1 ? 'that' : 'those'}.`;
  return [off(set) && h('div', { class: 'stand' }, h('p', {}, h('b', {}, 'Scripts are off'), `, so ${two ? 'these only show how they look' : 'this only shows how it looks'}, and nobody knows whether ${two ? 'they work' : 'it works'}. An empty one may need its scripts. This browser doesn't say that it keeps a design from calling another computer (WebRTC), so ae doesn't let one run here. In a browser that says so, you can try it.`)),
    last !== set && h('div', { class: 'stand' }, h('p', {}, h('b', {}, `This is version ${set.version}`), `. Version ${last.version} is ready.`), button(`See version ${last.version}`, () => show(one.key, last.id))),
    h('h3', { class: 'head' }, rules.called(set, one), set.pick === one.key && h('span', { class: 'tag' }, 'the lead\'s pick')),
    wrong && went?.how === 'shown' ? [prose('It didn\'t open the last time that its scripts ran. What you see is only how it looks without them.'), wrong.words && h('p', { class: 'muted' }, 'What ae kept of that: ', h('q', {}, wrong.words))]
      : prose(wrong ? `It doesn't open.${goOn}` : one.line),
    facts(fact('+', '', h('span', { class: 'unseen' }, 'Good: '), one.good), fact('−', '', h('span', { class: 'unseen' }, 'Bad: '), one.bad)),
    set.says && (!set.pick || set.pick === one.key) && h('p', { class: 'muted' }, `The lead: "${set.says}"`),
    two && h('p', { class: 'muted' }, 'About the others: ', set.designs.filter((each) => each !== one).map((each) => [button(rules.called(set, each), () => show(each.key)), ' '])),
    h('section', { class: 'beside nobody' }, h('h4', {}, 'No agent has seen this'), h('p', { class: 'muted' }, 'On this laptop you look yourself.'), h('h4', {}, 'Look at these first'), h('ul', { class: 'sets' }, one.look.map((_, i) => tick(set, one, i))), went?.how === 'opened' && h('p', { class: 'muted' }, 'It opened here, as far as it says itself.')),
    sec('Made with', h('p', { class: 'muted' }, `${projectOf(set)}'s own colours and type.`))];
}
/** Whether one of these is shown without its scripts now. */
const off = (set) => set.designs.some((each) => { const live = lives.get(cells.get(rules.idOf(set, each.key))?.screen); return live?.frame && !live.runs; });
const projectOf = (set) => { const chat = page.kept.conversations.get(set.conversation); return page.kept.projects.get(chat?.project)?.name || 'The project'; };
function drawDock(set, one) {
  if (!small.matches && !beside(set)) return null; // it stands beside the design
  return [h('p', { class: 'muted' }, off(set) ? 'Scripts are off. "About it" says why.' : `No agent has seen this. ${many(one.look.length, 'thing')} to look at.`), button(view.sheet ? 'Hide this' : 'About it', press(() => { view.sheet = !view.sheet; }), 'solid', { 'data-f': 'sheet', 'aria-expanded': String(view.sheet), 'aria-controls': 'about' })];
}

/** How large each one is. Its frame has the width of a phone or laptop, and is made smaller to fit. */
function fit() {
  const two = Boolean(ui.design) && beside(now().set);
  let by = 1;
  for (const { el, screen } of cells.values()) {
    const cell = el.children[1], frame = lives.get(screen)?.frame, w = cell.clientWidth - 18, tall = cell.clientHeight - 50; // the light frame around it
    if (el.hidden || !(w >= 60)) continue;
    const size = rules.sizes(view.size, w, tall, two);
    by = size.by;
    Object.assign(screen.style, { width: `${size.width}px`, height: `${size.height}px` });
    if (frame) Object.assign(frame.style, { width: `${size.wide}px`, height: `${size.inside}px`, transform: `scale(${size.by})` });
  }
  if (ui.design && $('tiny')) $('tiny').textContent = `Shown at ${Math.round(by * 100)}% of laptop size: for the overall look, not for reading.`;
}
function drawTrying() {
  const { set, one } = now(), two = beside(set), el = $('trying');
  for (const [name, value] of Object.entries({ way: two ? '2' : '1', whole: String(view.whole && !small.matches), sheet: String(view.sheet) })) el.dataset[name] = value;
  $('tryname').textContent = set.name; $('tryof').textContent = projectOf(set); $('trystate').textContent = toTry(set);
  const wrongs = set.designs.map((each) => wrongWith(set, each.key)), sig = [set.id, one.key, wrongs, newestOf(set).id, view, wide.matches, small.matches];
  if (fresher('tools', sig)) redraw($('tools'), drawTools(set, one));
  drawStage(set, one);
  drawWrong(set);
  sig.push(off(set));
  if (fresher('about', [sig, looked[rules.idOf(set, one.key)], verdicts.get(rules.idOf(set, one.key)), projectOf(set)])) redraw($('about'), drawAbout(set, one));
  if (fresher('sdock', [sig])) { const dock = drawDock(set, one); redraw($('sdo'), dock); $('sdock').hidden = !dock; }
  fit();
}

/** What's on the screen, after anything changed. `all` once ae is back or another place was opened. */
let following = false;
export function follow(all) {
  if (following) return; // opening one changes what's said about it, and that's being drawn
  following = true;
  try {
    if (!ui.design && cells.size) { empty(); $('stage').replaceChildren(); }
    sweep();
    drawCards();
    if (ui.design) drawTrying();
  } finally { following = false; }
  if (all && !ui.down) for (const { holder, set, one, thumb, how } of [...lives.values()]) if (how === 'down') mount(holder, set, one, thumb);
}

const leave = () => { const { set } = now(), id = `d${set.id}`, { key } = ui.design; view.whole = false; page.go(set.conversation); (document.querySelector(`[data-f="${id}${key}"]`) || document.querySelector(`[data-f="${id}"]`))?.focus(); };
/** Escape: out of the whole window first, and then back to the talk. A design has the keys while it's used. */
export function key(e) {
  if (e.key !== 'Escape' || document.activeElement?.tagName === 'SELECT') return;
  e.preventDefault();
  if (view.whole && !small.matches) { view.whole = false; drawTrying(); $('tools').querySelector('[data-f="whole"]')?.focus(); } else leave();
}
/** All is asked for again. What ae hasn't heard yet stays, as it can't tell of that. */
export function clear() { for (const id of [...verdicts.keys()]) if (!untold.has(id)) verdicts.delete(id); }
export function begin(its) {
  page = its;
  $('tryback').onclick = leave;
  addEventListener('message', hear);
  wide.addEventListener('change', () => { if (ui.design) drawTrying(); });
  new ResizeObserver(fit).observe($('stage'));
}
