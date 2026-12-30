// Designs to try: their cards in the talk, and the place to try them. A design is code that an agent wrote. It runs in a
// frame that the browser shuts in, and the page never sends it anything. See docs/designs-shut-in.md.

import * as api from './api.js';
import { $, button, draft, drafts, fresher, h, marked, prose, redraw, say, small, spin, ui, when } from './kit.js';
import { drawLooks, ticksOf } from './looked.js';
import { likeAnAnswer, many, which } from './rules.js';
import * as rules from './design-rules.js';
import { olds } from './prototypes.js';
import { changeOf, drawAgreed, fact, facts, lastAsked, looseOf, seeWork, sec, sigOfAsk, whoIsMissing } from './work.js';

const SILENT = 10000; // ms without a word, after which it counts as not opened
const RETRY = 1500; // ms, as for the page itself
const KEYS = 250; // ms between two looks at who has the keyboard
const MOST_BESIDE = 3; // designs side by side
const wide = matchMedia('(min-width: 1200px)');

let page; // from page.js
const lives = new Map(); // the element a design is in -> all about its frame
const cards = new Map(); // the same element in the talk -> what's around it there
const verdicts = new Map(); // design -> { how, words }: how it went the last time it was opened here
const cells = new Map(); // design -> { el, screen, over, head }, of the version on screen
const view = { size: 'phone', side: false, whole: false, sheet: false, tab: 'read' };
const untold = new Map(); // design -> how it went, until ae has taken it
const takers = new Set(); // designs that took the keyboard in the talk. They don't run there again

const sets = () => [...page.kept.design_sets.values(), ...olds.values()];
export const setOf = (id) => page.kept.design_sets.get(id) || olds.get(id);
const newestOf = (set) => rules.newest(sets(), set);
const FINE = ['opening', 'opened'];
/** Why it doesn't open, or null if nothing says that. A failure that ae kept counts until the design said that it
    opened: that it's being opened takes nothing back. */
function wrongWith(set, key) {
  const id = rules.idOf(set, key), here = verdicts.get(id), last = untold.get(id);
  if (here && !FINE.includes(here.how)) return here;
  if (here?.how === 'opened' || last?.opened) return null;
  return last ? { how: 'failed', words: last.words } : key in set.failed ? { how: 'failed', words: set.failed[key] } : null;
}
const badIn = (set) => set.designs.filter((one) => wrongWith(set, one.key)).length;
const toTry = (set) => rules.toTry(set, badIn(set));
const canStand = (set) => !signing() && wide.matches && set.designs.length > 1 && set.designs.length <= MOST_BESIDE;
const beside = (set) => view.side && canStand(set);

/** The open question whether to build one of these, and that it's exactly the one on the screen. */
const asksOf = (set) => rules.asksToBuild(page.kept.decisions.values(), set, setOf);
const askedOf = (set) => (ours(set) ? rules.askedToBuild(asksOf(set), ui.design) : null);
const designIn = (decision) => decision.about.agreed.design;
const signing = () => { if (!ui.design) return null; const { set, one } = now(), asked = askedOf(set); return asked && rules.isThis(designIn(asked), set, one.key) ? asked : null; };
const workOf = (set, begun) => (ours(set) ? rules.builtFrom(page.kept.tasks.values(), set, setOf, begun) : null);
const isBuilding = (set) => { const its = workOf(set, true); return its && its.state !== 'done' ? its : null; };

/* ---- a design in its frame ---- */

/** The one place where the page makes a frame for a design, wherever it's shown. */
export function shutFrame(address, title, onload, more) {
  return h('iframe', { sandbox: 'allow-scripts', referrerpolicy: 'no-referrer', title, ...more, onload, src: address });
}

/** Opens it, or opens it anew. ae gives its address, or says why it can't be shown. */
async function mount(holder, set, one, thumb) {
  close(lives.get(holder));
  const live = { holder, set, one, thumb, how: 'opening', frame: null, loads: 0, timer: null };
  lives.set(holder, live);
  verdicts.set(rules.idOf(set, one.key), { how: 'opening', words: '' });
  follow();
  let told;
  try { told = await (set.before ? api.get('prototype', { project: set.project, place: one.place }) : api.get('design', { set: set.id, key: one.key })); } catch (error) { if (lives.get(holder) === live) became(live, error instanceof api.Down || error instanceof api.Locked ? 'down' : 'gone', error.message); return; }
  if (lives.get(holder) !== live) return; // it was closed or opened anew meanwhile
  if (told.problem) { became(live, 'gone', told.problem); return; }
  // Its address is ae's, but the browser gives it an origin of its own: no `allow-same-origin`, here or in what's sent with
  // it. What's there is ae's own page, which has the design in a frame within
  live.frame = shutFrame(told.address, thumb ? '' : `${rules.called(set, one)}, to try`, () => loaded(live), thumb && { inert: true, tabindex: '-1', 'aria-hidden': 'true', loading: 'lazy' });
  holder.prepend(live.frame);
  live.window = live.frame.contentWindow;
  follow();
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
  // ae keeps it with this version, but for one from before. What it said itself of a file, it knows already
  const kept = one.key in (setOf(set.id) || set).failed || untold.has(id);
  if (!set.before && (how === 'opened' ? kept : how !== 'gone')) pass(id, { set: set.id, key: one.key, opened: how === 'opened', words: KEPT[how] || words });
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
  if (!word) return;
  if (live.how === 'opening' || ['left', 'stopped'].includes(word.how)) became(live, word.how, word.words);
}
/** A design in the talk may not have the keyboard, or it would get what's typed to the lead. Its script can take it, though
    the frame is inert, and no rule stops that. So its card stops at once. It can still be tried by itself, as an honest one
    may begin with a field. Only giving the keyboard back isn't enough: Chrome can go on sending the keys to the design. */
let had = null; // what had the keyboard before
function keepKeys(e) {
  const el = document.activeElement, live = el?.tagName === 'IFRAME' && [...lives.values()].find((one) => one.thumb && one.frame === el);
  if (!live) { if (e?.type !== 'blur') had = el; return; } // on its way to another, nothing may have it for a moment
  takers.add(rules.idOf(live.set, live.one.key));
  close(live);
  follow();
  had?.focus({ preventScroll: true });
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
  return h('div', { class: 'ask' }, marked('·', '', head, h('div', { class: 'body' }, h('ul', { class: `trio n${list.length}` }, list), set.says && prose(set.says), h('p', { class: 'muted' }, set.pictures ? tookSome(set) : `No agent has seen ${several ? 'them' : 'it'}. On this laptop you look yourself.`))));
}
/** A note about them, in the talk. It's drawn again once what it says can no longer be done. */
export const sigOfNote = (it) => { const set = setOf(it.set); return [canPickUp(it), set?.name]; };
const canPickUp = (it) => { const its = page.kept.tasks.get(it.task), set = setOf(it.set) || (its && sets().find((one) => one.conversation === its.conversation && one.name === its.title)); return it.k === 'dropped' && rules.canPickUp(it, set && newestOf(set), page.kept.tasks.values()) && !after(it); };
/** Whether the idea was dropped once more since. Then that note is the one with the button. */
const after = (it) => { const set = setOf(it.set); return Boolean(set) && page.look(set.conversation).entries.some((one) => one.place > it.place && one.data?.how === 'dropped' && setOf(one.design_set)?.name === set.name); };
const pickUp = (given) => page.tell('pick_up', given);
export function drawDropped(it) {
  const set = setOf(it.set), name = set?.name || it.name, folder = set?.designs[0].file.replace(/\/[^/]*$/, ''), only = !set && it.version > 1, who = it.by === 'lead' ? 'The lead dropped' : 'You dropped';
  return marked('-', '', h('div', { class: 'note' }, only ? `You left version ${it.version} of "${name}". The earlier ones stay.` : `${who} "${name}"${it.on ? `, as you wrote: "${it.on.length > 80 ? `${it.on.slice(0, 80).trim()}…` : it.on}"` : ''}. Nothing was built.`, folder && [' The designs stay in ', h('code', {}, folder), '.'],
    canPickUp(it) && button(only ? 'Make it after all' : 'Pick it up again', () => pickUp({ entry: it.id }), 'plain', { 'data-f': `pick${it.id}` })));
}
export function drawPicked(it) { return marked('·', '', h('div', { class: 'note' }, `You picked "${setOf(it.set)?.name}" up again. ${it.version ? `Version ${it.version}, which was being made, is begun again.` : 'It\'s just as you left it.'}`)); }
export function drawShown(it) {
  const set = setOf(it.set), one = set && rules.designOf(set, it.key);
  return set ? marked('·', '', h('div', { class: 'note' }, `Back to version ${set.version} of "${set.name}"${set.designs.length > 1 && it.key ? `, ${rules.called(set, one)}` : `: ${rules.letters(set)}`}. The later ones stay.`, button('Open it', () => page.goDesign({ set: set.id, key: one.key }), 'plain', { 'data-f': `back${it.id}` }))) : h('div');
}
/** The lead put a version in the talk again. If they're at these designs just now, it's on their screen at once: they asked for it there. */
export function wentBack(entries) {
  const at = ui.design && setOf(ui.design.set), one = entries.findLast((each) => each.data?.how === 'shown' && at && setOf(each.design_set)?.name === at.name && each.conversation === at.conversation);
  if (!one) return;
  if (drafts[draftOf(at)]) offered = { set: one.design_set, key: one.data.key }; // they're writing about this one, so it stays
  else { offered = null; show(one.data.key, one.design_set); }
}
let offered = null;

/** What the cards say now, in place: drawing one again would open its design again. */
function drawCards() {
  for (const [holder, card] of cards) {
    const set = setOf(card.set.id) || card.set, { one } = card, wrong = wrongWith(set, one.key), took = takers.has(rules.idOf(set, one.key));
    if (!card.begun) { card.begun = true; if (!wrong && !took) { mount(holder, set, one, true); return drawCards(); } } // it comes back here
    card.head.textContent = `${toTry(set)}: ${set.name}`;
    card.under.textContent = one.line;
    card.go.textContent = wrong ? 'See what\'s wrong' : `Try ${set.designs.length > 1 ? one.key : 'it'}`;
    holder.className = wrong || took ? 'thumb gone' : 'thumb';
    if ((wrong || took) && !lives.get(holder)?.frame) holder.replaceChildren(wrong ? 'doesn\'t open' : 'It takes the keyboard, so it isn\'t shown here');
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
  if (small.matches && signing()) return [seg('Show', [['read', 'To read'], ['design', 'The design']], view.tab, (tab) => press(() => { view.tab = tab; })())]; // one thing at a time
  return [several && !two && seg('Design', set.designs.map((each) => [each.key, h('span', {}, h('b', {}, each.key), h('span', { class: 'long' }, ` ${each.name}`)), wrongWith(set, each.key) && h('span', { class: 'mark bad' }, ' !', h('span', { class: 'unseen' }, ' doesn\'t open'))]), one.key, (key) => show(key)),
    several && canStand(set) && button(view.side ? 'One at a time' : 'Side by side', press(() => { view.side = !view.side; view.sheet = false; }), 'plain', { 'data-f': 'side' }), // the same button in the same place, there and back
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
      const el = h('div', { class: 'col' }, head, h('div', { class: 'cell' }, h('figure', { class: 'mat' }, h('figcaption', {}, h('span', {}, called), h('button', { type: 'button', 'aria-label': `Start ${rules.called(set, each)} again`, onclick: anew }, 'Start it again')), screen)), h('div', { class: 'takes' }));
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
/** One that a designer made has a lead that ae tells. */
const goesOn = (set) => [set.task && 'The lead hears of it from ae.', set.designs.length > 1 && 'You can go on with the others.'].filter(Boolean).join(' ');
function drawWrong(set) {
  for (const each of set.designs) {
    const cell = cells.get(rules.idOf(set, each.key)), live = lives.get(cell.screen), how = live && !FINE.includes(live.how) ? live.how : '', words = how === 'down' ? '' : wrongWith(set, each.key)?.words;
    cell.over.hidden = !how;
    if (fresher(`wrong${each.key}`, [set.id, how, words])) redraw(cell.over, how && [h('h3', {}, how === 'down' ? 'This one can\'t be opened now' : 'This one doesn\'t open'), h('p', {}, WHY[how] || words), how === 'failed' && words && h('p', { class: 'muted' }, 'What it said itself: ', h('q', {}, words)), how !== 'down' && goesOn(set) && h('p', { class: 'muted' }, goesOn(set)), button('Try again', () => { cell.el.querySelector('figcaption button').focus(); cell.anew(); }, 'solid', // it goes, and the keyboard stays near
 { 'data-f': `again${each.key}` })]);
  }
}
/** ae's own count of pictures. What the designer made of them, ae can't tell. */
const tookSome = (set) => `ae took ${set.pictures === 1 ? 'a picture' : `${set.pictures} pictures`} of this set for the designer, and can't tell what they made of ${set.pictures === 1 ? 'it' : 'them'}. Look yourself.`;
const drawNobody = (set, one, went) => h('section', { class: 'beside nobody' }, h('h4', {}, set.pictures ? 'Look yourself' : 'No agent has seen this'), h('p', { class: 'muted' }, set.pictures ? tookSome(set) : 'On this laptop you look yourself.'),h('h4', {}, 'Look at these first'), drawLooks(rules.idOf(set, one.key), one.look, drawTrying), went?.how === 'opened' && h('p', { class: 'muted' }, 'It opened here, as far as it says itself.'));
/** One that ae doesn't keep. Nobody wrote down what's good about it, or what to look at. */
const drawBefore = (set, one) => [h('p', { class: 'muted' }, `${set.why}.`), h('p', { class: 'muted' }, 'It\'s from the project itself: ', h('code', {}, one.file), `, as commit ${one.sha.slice(0, 7)} has it. It's shown without the files beside it. What you do in it isn't kept, and changes nothing.`)];
/** Making another version, dropping the idea and saying what's wrong are for designs that a designer made. */
const ours = (set) => !set.before && Boolean(set.task);
const makingOf = (set) => (ours(set) ? rules.making(page.kept.tasks.values(), set) : null);
const versionOf = (task) => task.agreed.change?.version || 1;
const talkedOf = (set) => (ours(set) ? rules.talked(page.look(set.conversation).list, set, (id) => setOf(id)?.name) : []);
const waitsOf = (set) => (ours(set) ? page.look(set.conversation).queue.filter((one) => setOf(one.data.looking?.set)?.name === set.name) : []);
const isDropped = (set) => ours(set) && Boolean(newestOf(set).dropped);
const openAsk = (set) => (ours(set) ? rules.askedOf(page.look(set.conversation).list, set) : null);
/** Whether something they sent from here isn't answered yet. The same can't be sent twice by its button then. */
let sending = false, sent = { id: '', to: '' };
const busy = (set) => sending || waitsOf(set).length > 0 || (Boolean(sent.id) && sent.to === set.conversation && !page.look(set.conversation).entries.some((one) => one.id === sent.id)) || (talkedOf(set).length > 0 && page.look(set.conversation).working);
/** Who dropped it, as the talk has it. */
function whoDropped(set) {
  const note = page.look(set.conversation).entries.findLast((one) => one.data?.how === 'dropped' && setOf(one.design_set)?.name === set.name);
  return note ? `${note.by === 'lead' ? 'The lead' : 'You'} dropped this idea` : 'This idea was dropped';
}
/** What they last said about it from here, and what came of it. An open question can be answered here too. */
function drawTalked(set) {
  const asks = openAsk(set), found = talkedOf(set), said = asks && !found.some((one) => one.k === 'ask' && one.decision.id === asks.decision.id) ? [...found, asks] : found, queue = waitsOf(set), p = page.look(set.conversation);
  if (!said.length && !queue.length) return null;
  return h('section', { class: 'talked' }, said.map((it) => page.draw(it, p)), asks && h('p', { class: 'muted or' }, 'Or write it below.'), queue.map((one) => h('p', { class: 'muted' }, `> ${one.text}`)), !p.asks && (queue.length > 0 || p.working) && h('p', { class: 'muted' }, spin(), queue.length ? ' On its way to the lead' : ' The lead is at it'));
}
function drawStands(set) {
  const last = newestOf(set), making = makingOf(set);
  if (isDropped(set)) return h('div', { class: 'stand' }, h('p', {}, h('b', {}, whoDropped(set))), prose('Nothing was built. You can still try the designs.'), button('Pick it up again', () => pickUp({ set: last.id }), 'plain', { 'data-f': 'pickup' }));
  if (making) return h('div', { class: 'stand' }, h('p', {}, !making.held && [spin(), ' '], h('b', {}, `Version ${versionOf(making)} is ${making.held ? 'stopped' : 'being made'}`)), h('p', { class: 'muted' }, 'Go on trying this one meanwhile. It stays.'), making.held && button('See what stopped it', () => page.goDesk({ what: 'work', task: making.id, stage: '' }), 'plain', { 'data-f': 'stopped' }));
  const asked = askedOf(set), building = isBuilding(set), work = building || workOf(set, true), waits = workOf(set, false), its = asked && designIn(asked), see = (one) => button('See the work', () => seeWork(one.id), 'plain', { 'data-f': 'seework' });
  if (asked) return !signing() && h('div', { class: 'stand' }, h('p', {}, h('b', {}, `You're asked about ${which(its)}`), '. Nothing is built before you say so there.'), button(`See ${which(its)}`, () => { view.tab = 'read'; page.goDesign({ set: its.set, key: its.key, decision: asked.id }); }, 'solid', { 'data-f': 'asked' }));
  if (building) return h('div', { class: 'stand' }, h('p', {}, h('b', {}, `${which(building.agreed.design).replace(/^v/, 'V')} is ${building.held ? 'stopped' : 'being built'}`)), h('p', { class: 'muted' }, `The builder has exactly that one beside it and builds from it. The reviewers compare with it too.${last.id === building.agreed.design.set ? '' : ' What came after it changes nothing for that.'}`), see(building));
  if (waits && waits.agreed.design.set !== last.id && isOut(waits)) { const old = waits.agreed.design; return h('div', { class: 'stand' }, h('p', {}, h('b', {}, `${which(old).replace(/^v/, 'V')} isn't built`), `. Version ${last.version} came after you were asked about it, so a yes to it doesn't count any more.`), h('p', { class: 'muted' }, 'Take the one you want, and you\'re asked about exactly that.'), last !== set && button(`See version ${last.version}`, () => show(rules.designOf(last, ui.design.key).key, last.id), 'plain', { 'data-f': 'newest' })); }
  if (work && rules.isThis(work.agreed.design, set, ui.design.key)) return h('div', { class: 'stand' }, h('p', {}, h('b', {}, 'This one is built'), '. The design stays as it was.'), see(work));
  if (offered && offered.set !== set.id && setOf(offered.set)?.name === set.name && setOf(offered.set).conversation === set.conversation) return h('div', { class: 'stand' }, h('p', {}, h('b', {}, `The lead went back to version ${setOf(offered.set).version}`)), button(`See version ${setOf(offered.set).version}`, () => { const to = offered; offered = null; show(to.key, to.set); }, 'plain', { 'data-f': 'offered' }));
  return last !== set && h('div', { class: 'stand' }, h('p', {}, h('b', {}, `This is version ${set.version}`), `. Version ${last.version} is ready.`), button(`See version ${last.version}`, () => show(rules.designOf(last, ui.design.key).key, last.id)));
}
/** Whether what they were asked about, or had said yes to, isn't what they'd get any more. */
function isOut(task) {
  const its = lastAsked(task.id);
  return Boolean(its) && (its.state === 'withdrawn' ? !/switched off/.test(its.why) : its.choices?.[0] === 'yes');
}
const isReady = (set) => ours(set) && !isDropped(set) && !makingOf(set) && !isBuilding(set);
/** Whether they can tell the lead that they want this one. That builds nothing: it's how they get to the page that asks. */
const canTake = (set, one) => { const asked = askedOf(set), work = workOf(set, true); return isReady(set) && !busy(set) && !openAsk(set) && !wrongWith(set, one.key) && !(asked && rules.isThis(designIn(asked), set, one.key)) && !(work && rules.isThis(work.agreed.design, set, one.key)); };
function drawTake(set, one) {
  const last = newestOf(set), words = rules.taking(set, one.key, last);
  return canTake(set, one) && button(words, () => tellLead(words, false, one.key), set === last ? 'solid yes' : 'solid', { 'data-f': `take${one.key}` });
}
/** What they say yes or no to: this design, with everything that's said about it. */
function drawSign(set, one, asked) {
  const its = designIn(asked), loose = its.loose.filter((each) => !each.said).length, name = which(its), twice = [...page.kept.tasks.values()].find((each) => each.id !== asked.task && each.base && each.state !== 'dropped' && rules.isThis(each.agreed.design, set, one.key));
  return [h('p', { class: 'muted from' }, `${projectOf(set)}, ticket ${asked.about.ticket} · asked by the lead at ${when(Date.parse(asked.asked))}`),
    marked('●', 'you', h('h3', { class: 'head' }, `Build ${name}?`), h('p', { class: 'muted' }, 'Exactly this design, with what\'s said here: ', h('code', {}, asked.about.code), '. If either changes, you\'re asked again.')),
    asksOf(set).filter((each) => each !== asked).map((each) => h('p', { class: 'prose' }, `You're asked about ${which(designIn(each))} for ticket ${each.about.ticket} too. `, button('See that question', () => page.goDesign({ set: designIn(each).set, key: designIn(each).key, decision: each.id }), 'plain', { 'data-f': `other${each.id}` }))),
    twice && h('p', { class: 'prose' }, h('b', {}, `This one is ${twice.state === 'done' ? 'built' : 'being built'} already`), `, for ticket ${twice.ticket}. A yes builds it for ticket ${asked.about.ticket} too. `, button('See that work', () => seeWork(twice.id), 'plain', { 'data-f': 'twice' })),
    drawTalked(set),
    its.loose.length > 0 && h('section', { class: 'sec', id: 'loose' }, h('h4', {}, loose ? `Still loose: ${loose}` : 'Nothing loose any more'), looseOf(its), loose > 0 && h('p', { class: 'muted' }, 'Say nothing, and it goes by the lead\'s picks. To have one another way, write it below.')),
    drawNobody(set, one, verdicts.get(rules.idOf(set, one.key))),
    sec(`The design: ${its.called}`, prose(its.line), facts(fact('+', '', h('span', { class: 'unseen' }, 'Good: '), its.good), fact('−', '', h('span', { class: 'unseen' }, 'Bad: '), its.bad))),
    its.change && sec(`From version ${its.change.from}`, facts(fact('+', '', h('b', {}, 'Changed: '), its.change.changes), fact('=', '', h('b', {}, 'Stays: '), its.change.stays), its.change.unsure && fact('?', 'unsure', h('b', {}, 'Not sure: '), its.change.unsure))),
    drawAgreed(asked)];
}
/** How many of the loose ones aren't in sight, as nobody should say yes without knowing they're there. */
function below() {
  const el = $('below'), box = $('about'), rows = signing() ? box.querySelectorAll('.loose li[data-open="true"]') : [], shown = small.matches ? view.tab === 'read' : !view.whole;
  const last = box.getBoundingClientRect().bottom, out = [...rows].filter((one) => !shown || one.getBoundingClientRect().bottom > last + 1);
  if (fresher('below', [out.length, rows.length])) redraw(el, out.length > 0 && [h('b', {}, `${out.length}${out.length < rows.length ? ' more' : ''} still loose.`), ' ', button('Show', () => { view.tab = 'read'; drawTrying(); [...$('about').querySelectorAll('.loose li[data-open="true"]')].at(-out.length)?.scrollIntoView({ block: 'start' }); below(); }, 'plain', { 'data-f': 'below' })]);
  el.hidden = !out.length;
}
function drawAbout(set, one) {
  const asked = signing();
  if (asked) return drawSign(set, one, asked);
  const wrong = wrongWith(set, one.key), talked = drawTalked(set), change = page.kept.tasks.get(set.task)?.agreed.change, two = beside(set), others = set.designs.length - badIn(set), went = verdicts.get(rules.idOf(set, one.key));
  const goOn = !others ? '' : ` ${others === 1 ? 'The other one does' : 'The others do'}, so you can go on with ${others === 1 ? 'that' : 'those'}.`;
  return [drawStands(set), talked, !talked && change && h('section', { class: 'talked' }, changeOf(change)),
    h('h3', { class: 'head' }, rules.called(set, one), set.pick === one.key && h('span', { class: 'tag' }, 'the lead\'s pick')),
    (wrong || one.line) && prose(wrong ? `It doesn't open.${goOn}` : one.line),
    set.before ? drawBefore(set, one) : facts(fact('+', '', h('span', { class: 'unseen' }, 'Good: '), one.good), fact('−', '', h('span', { class: 'unseen' }, 'Bad: '), one.bad)),
    set.says && (!set.pick || set.pick === one.key) && h('p', { class: 'muted' }, `The lead: "${set.says}"`),
    two && h('p', { class: 'muted' }, 'About the others: ', set.designs.filter((each) => each !== one).map((each) => [button(rules.called(set, each), () => show(each.key)), ' '])),
    set.before ? went?.how === 'opened' && h('p', { class: 'muted' }, 'It opened here, as far as it says itself.') : drawNobody(set, one, went),
    !set.before && sec('Made with', h('p', { class: 'muted' }, `${projectOf(set)}'s own colours and type.`)),
    isReady(set) && h('p', { class: 'muted more_' }, !busy(set) && button(several(set) ? 'Show me three others' : 'Show me three', () => tellLead(several(set) ? 'Show me three others' : 'Show me three'), 'plain', { 'data-f': 'three' }), button('Drop the idea', async () => { if (await page.tell('drop_designs', { set: set.id })) { view.sheet = true; page.changed(); $('about').scrollTop = 0; $('about').querySelector('[data-f="pickup"]')?.focus(); } }, 'plain', { 'data-f': 'dropidea' }))];
}
const several = (set) => set.designs.length > 1;
/** Sends the lead what they wrote or pressed here, with which design is on the screen. What's in the way stands under the line. */
let wrongSaid = '';
async function tellLead(words, typed = false, key = '') {
  const { set, one } = now(), asks = typed && openAsk(set), sign = typed && !asks && signing();
  if (sending) return false;
  if (sign && likeAnAnswer(words)) { // the words in the talk never start it, so they aren't sent as if they did
    wrongSaid = /^\s*(n|no|nope)[.! ]*$/i.test(words) ? 'Then press "Not yet". It always goes by a button, so that it\'s for exactly what you see.' : `Then press "Build ${which(designIn(sign))}". A yes always goes by a button, so that it's for exactly what you see.`;
    drawTrying();
    return false;
  }
  const looking = (typed && wroteAt.get(draftOf(set))) || { set: set.id, key: key || one.key }, same = [set.conversation, words, looking.set, looking.key].join('\n');
  if (tried.same !== same) tried = { same, once: crypto.randomUUID() }; // once more, if it isn't known whether it came
  sending = true; sent = { id: '', to: '' };
  try {
    if (asks) wrongSaid = await page.answer(asks.decision, null, words) ? '' : ui.hint || 'It isn\'t sent yet. Press Enter once more.';
    else wrongSaid = await page.sendFrom(set.conversation, words, looking, tried.once, (id) => { sent = { id: id || '', to: set.conversation }; tried = {}; });
  } finally { sending = false; }
  ui.hint = '';
  if (!wrongSaid) { view.sheet = true; view.tab = 'read'; } // or on a phone nothing would show that it's sent
  page.changed();
  if (!wrongSaid) $('about').scrollTop = 0;
  return !wrongSaid;
}
/** Which design was there as they wrote what's in the line, by its draft: they can look at another before they send it. */
const wroteAt = new Map();
let tried = {};
const draftOf = (set) => `try:${set.conversation}:${set.name}`;
const grow = () => { const box = $('tsay'); box.style.height = 'auto'; box.style.height = `${box.scrollHeight}px`; };
function drawLine(set) {
  const can = ours(set) && !isDropped(set), box = $('tsay'), kept = drafts[draftOf(set)] || '';
  $('tline').hidden = !can; $('thint').hidden = !can || !wrongSaid; $('thint').textContent = wrongSaid;
  box.placeholder = several(set) ? 'Such as: B, but with A\'s list' : 'Say what you\'d change';
  if (box.value !== kept) { box.value = kept; grow(); }
}
const projectOf = (set) => { const chat = page.kept.conversations.get(set.conversation); return page.kept.projects.get(chat?.project)?.name || 'The project'; };
/** Why the yes has to wait: what they said since they were asked isn't in it yet, or they haven't even sent it. The lead can
    ask them anew with it, or say why not. Once it's done with that, the button is there again. */
function unheardIn(set, asked) {
  if (drafts[draftOf(set)]?.trim() && !likeAnAnswer(drafts[draftOf(set)])) return 'What you wrote below isn\'t in it yet. Send it or clear it first.';
  const p = page.look(set.conversation), since = p.entries.some((one) => one.by === 'owner' && one.made > asked.asked && setOf(one.data?.looking?.set)?.name === set.name)
    || [...page.kept.decisions.values()].some((one) => one.about?.designs === set.name && one.answered > asked.asked);
  return sending || waitsOf(set).length || (sent.id && sent.to === set.conversation && !p.entries.some((one) => one.id === sent.id)) || (since && p.working) ? 'The lead has to read what you said first. Then you\'re asked with it, or this button is back.' : '';
}
/** The only place where a yes to a design can be given: beside it, and with all that it's for. */
function drawSignDock(set, one, asked) {
  const missing = whoIsMissing(asked), wrong = wrongWith(set, one.key), left = one.look.length - ticksOf(rules.idOf(set, one.key)).length, unheard = unheardIn(set, asked);
  const say_ = (choice) => async () => { if (await page.answer(asked, [choice]) && ui.design) $('about').focus({ preventScroll: true }); };
  return [left > 0 && h('p', { class: 'muted' }, h('b', {}, set.pictures ? 'Look yourself.' : 'No agent has seen this.'), ' ', button(`${many(left, 'thing')} to look at`, () => { view.tab = 'read'; drawTrying(); $('about').querySelector('.nobody')?.scrollIntoView({ block: 'start' }); below(); }, 'plain', { 'data-f': 'tolook' })), unheard && h('p', {}, unheard),
    h('div', { class: 'do' }, button(wrong ? 'It doesn\'t open, so it can\'t be built' : missing ? `Choose who ${missing.role === 'builder' ? 'builds' : 'reviews'} first` : `Build ${which(designIn(asked))}`, say_('yes'), 'solid yes', { disabled: Boolean(wrong || missing || unheard || ui.down), 'data-f': 'build' }), button('Not yet', say_('no'), 'solid', { disabled: Boolean(ui.down), 'data-f': 'notyet' })),
    h('p', { class: 'muted' }, asked.options?.map((one) => one.detail && (one.id === 'yes' ? one.detail : ` Not yet: ${one.detail}`)))];
}
function drawDock(set, one) {
  const asked = signing();
  if (asked) return drawSignDock(set, one, asked);
  const take = !beside(set) && drawTake(set, one), none = isReady(set) && several(set) && newestOf(set) === set && !openAsk(set) && !busy(set) && button('None of these', () => tellLead('None of these'), 'solid', { 'data-f': 'none' });
  if (!small.matches && !beside(set)) return take || none ? [h('div', { class: 'do' }, take, none), take && h('p', { class: 'muted next_' }, 'Taking one builds nothing yet. You see what it does first.')] : null; // the rest stands beside the design
  return [h('p', { class: 'muted' }, set.before ? `${set.why}.` : isDropped(set) || makingOf(set) ? `${isDropped(set) ? whoDropped(set) : stateOf(set)}.` : `${set.pictures ? 'Look yourself.' : 'No agent has seen this.'} ${many(one.look.length, 'thing')} to look at.`), button(view.sheet ? 'Hide this' : 'About it', press(() => { view.sheet = !view.sheet; }), 'solid', { 'data-f': 'sheet', 'aria-expanded': String(view.sheet), 'aria-controls': 'about' }), take, none];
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
/** How it stands, in a few words. */
function stateOf(set) {
  const making = makingOf(set), asked = askedOf(set), building = isBuilding(set);
  return isDropped(set) ? 'Dropped' : asked ? `Build ${which(designIn(asked))}?` : building ? `${which(building.agreed.design).replace(/^v/, 'V')} is ${building.held ? 'stopped' : 'being built'}` : making ? `Version ${versionOf(making)} is ${making.held ? 'stopped' : 'being made'}` : toTry(set);
}
let signed = ''; // the question whether to build that's on the screen
function drawTrying() {
  const { set, one } = now(), asked = signing(), two = beside(set), el = $('trying');
  if (asked && asked.id !== signed) { ui.shown.set(asked.id, Date.now()); view.tab = 'read'; view.whole = false; } // so that it's there to read, and a press meant for what was there before isn't one
  signed = asked?.id || '';
  for (const [name, value] of Object.entries({ way: two ? '2' : '1', whole: String(view.whole && !small.matches), sheet: String(view.sheet), st: asked ? 'sign' : '', tab: view.tab })) el.dataset[name] = value;
  $('tryname').textContent = set.name; $('tryof').textContent = projectOf(set); $('trystate').textContent = stateOf(set);
  const wrongs = set.designs.map((each) => wrongWith(set, each.key)), making = makingOf(set), sig = [set.id, one.key, wrongs, newestOf(set).id, isDropped(set), making && [making.id, making.held], view, wide.matches, small.matches, offered, ours(set) && busy(set), isDropped(set) && whoDropped(set), askedOf(set)?.id, ours(set) && asksOf(set).map((each) => each.id), asked && [sigOfAsk(asked), ticksOf(rules.idOf(set, one.key))], [true, false].map((begun) => { const its = workOf(set, begun); return its && [its.id, its.state, its.held, its.agreed.design.set, its.agreed.design.key]; })], p = ours(set) && page.look(set.conversation);
  if (fresher('tools', sig)) redraw($('tools'), drawTools(set, one));
  drawStage(set, one);
  drawWrong(set);
  if (fresher('about', [sig, ticksOf(rules.idOf(set, one.key)), verdicts.get(rules.idOf(set, one.key)), projectOf(set), p && [talkedOf(set), waitsOf(set), p.working, p.asks?.id, ui.own, p.asks && [...ui.ticked.get(p.asks.decision?.id) || []]]])) redraw($('about'), drawAbout(set, one));
  if (fresher('sdock', [sig, p && p.asks?.id, asked && unheardIn(set, asked)])) { const dock = drawDock(set, one); redraw($('sdo'), dock); $('sdo').hidden = !dock; $('sdock').hidden = !dock && !(ours(set) && !isDropped(set)); }
  for (const each of set.designs) { const { el: { children } } = cells.get(rules.idOf(set, each.key)), take = two && drawTake(set, each); if (fresher(`take${each.key}`, [set.id, two, take && take.textContent, sig])) redraw(children[2], take); children[2].hidden = !take; }
  drawLine(set);
  fit();
  below();
}

/** What's on the screen, after anything changed. `all` once ae is back or another place was opened. */
let following = false;
export function follow(all) {
  if (following) return; // opening one changes what's said about it, and that's being drawn
  following = true;
  try {
    if (!ui.design) signed = '';
    if (!ui.design && cells.size) { empty(); $('stage').replaceChildren(); }
    sweep();
    drawCards();
    if (ui.design) drawTrying();
  } finally { following = false; }
  if (all && !ui.down) for (const { holder, set, one, thumb, how } of [...lives.values()]) if (how === 'down') mount(holder, set, one, thumb);
}

const leave = () => { wrongSaid = ''; offered = null; const { set } = now(), id = `d${set.id}`, { key, list } = ui.design; view.whole = false; page.go(set.conversation); (page.backTo(set, list) || document.querySelector(`[data-f="${id}${key}"]`) || document.querySelector(`[data-f="${id}"]`))?.focus(); };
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
  $('tsay').oninput = () => { const at = now(); draft(draftOf(at.set), $('tsay').value); wroteAt.set(draftOf(at.set), { set: at.set.id, key: at.one.key }); wrongSaid = ''; $('thint').hidden = true; grow(); if (signing()) drawTrying(); };
  $('tsay').onkeydown = (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('tline').requestSubmit(); } };
  $('tline').onsubmit = async (e) => {
    e.preventDefault();
    const words = $('tsay').value, key = draftOf(now().set);
    if (!words.trim()) return;
    if (!await tellLead(words, true)) return; // it stays in the line, and in what's kept if the page is closed meanwhile
    draft(key, (drafts[key] || '').startsWith(words) ? drafts[key].slice(words.length).trimStart() : drafts[key]); wroteAt.delete(key);
    if (ui.design) drawTrying();
  };
  addEventListener('message', hear);
  addEventListener('blur', (e) => { keepKeys(e); setTimeout(keepKeys, 0, e); }); // at once, and again as a browser may only then say who has it
  document.addEventListener('focusin', keepKeys);
  setInterval(keepKeys, KEYS); // it can also take it while you're in another window
  wide.addEventListener('change', () => { if (ui.design) drawTrying(); });
  new ResizeObserver(fit).observe($('stage'));
  new ResizeObserver(below).observe($('about'));
  $('about').onscroll = below;
}
