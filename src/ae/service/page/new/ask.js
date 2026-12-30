// The one way a question is put and answered, on Now, under a chat and beside it. An answer is only ever sent by the
// owner's own press on its button, and never by one that was meant for what was there before.

import * as api from '../api.js';
import { h } from '../kit.js';
import { covered } from './covered.js';
import * as says from './now-rules.js';

const TOLD = 6000; // ms that what was just answered stays
const LATE = 4000; // and that it says it can't be taken back any more
const born = new Map(), before = new Map(), placed = new Map(), sending = new Set(), told = new Map(), ticked = new Map();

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

function facts(w) {
  const { kind, about } = w;
  const permits = kind === 'permission';
  return [
    permits && w.title && h('p', { class: 'muted' }, `For: ${w.title}`),
    permits && about.helper && h('p', { class: 'muted' }, 'A helper started it for: ', h('code', {}, about.helper)),
    permits && about.detail && h('p', {}, `Its reason: “${about.detail}”`),
    permits && about.always && w.options.some((one) => one.id === 'always') && h('p', { class: 'muted' }, `Always here: any command that starts with ${about.always}, in this project only.`),
    kind === 'trust' && h('p', {}, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'),
    about.means && h('p', {}, about.means),
    about.background && h('p', { class: 'muted' }, about.background),
    permits && about.where && h('p', { class: 'muted' }, `In ${about.where}`),
    permits && about.note && h('p', { class: 'muted' }, about.note),
    kind === 'trust' && h('pre', {}, (about.folders || []).join('\n')),
    kind === 'held' && about.why && h('p', {}, about.why),
    kind === 'folder' && h('pre', {}, says.fileNames(about).join('\n')),
  ];
}

/** The ticks of a set of ticket changes. All are ticked until the owner takes one off. */
function ticksOf(w, draw) {
  if (!ticked.has(w.decision)) ticked.set(w.decision, new Set(w.options.map((one) => one.id)));
  const on = ticked.get(w.decision);
  return { on, turn: (id) => { if (!on.delete(id)) on.add(id); draw(); } };
}

/** What can be pressed under a question, each with what it sends. A set of changes goes by its ticks, and waits while
 *  the lead is still at it. */
function presses(w, ticks, busy) {
  if (w.kind !== 'tickets') {
    return [...w.options].sort((a, b) => w.pick.includes(b.id) - w.pick.includes(a.id))
      .map((one) => ({ id: one.id, label: one.label, yes: w.pick.includes(one.id), choices: [one.id], said: `You chose “${one.label}”` }));
  }
  const chosen = w.options.map((one) => one.id).filter((id) => ticks.on.has(id));
  const all = w.options.length, left = all - chosen.length;
  const approve = !chosen.length ? 'Nothing is ticked' : !left ? (all === 1 ? 'Approve it' : `Approve all ${all}`) : `Approve ${chosen.length}, leave ${left} out`;
  return [
    { id: '+yes', label: approve, yes: true, off: !chosen.length || busy, choices: chosen, said: `You approved ${chosen.length} of ${all}` },
    { id: '+none', label: 'None of them', choices: [], said: 'You chose “None of them”' },
  ];
}

/** What was just answered stays a while. It can be taken back for as long as ae says, and then says that it can't. */
function answered(w, words, seconds, draw) {
  const one = { wait: w, words, undo: seconds > 0, late: false };
  told.set(w.decision, one);
  const later = (ms, then) => setTimeout(() => { if (told.get(w.decision) === one) { then(); draw(); } }, ms);
  const gone = () => told.delete(w.decision);
  if (!one.undo) return later(TOLD, gone);
  later(seconds * 1000, () => { one.undo = false; one.late = true; later(LATE, gone); });
}

/** The line that stands where the card was, with Undo while nothing has acted on the answer. */
function line({ wait, words, undo, late }, { down, tell }) {
  const take = () => tell(async () => {
    await api.post('take_answer_back', { decision: wait.decision });
    told.delete(wait.decision);
  });
  return h('p', { class: 'answered' }, words,
    undo && [' ', h('button', { type: 'button', class: 'underlined', 'data-f': `undo:${wait.decision}`, disabled: down, onkeydown: held, onclick: take }, 'Undo')],
    late && ' ae has it now, so it can\'t be taken back.');
}

/** A question as a card. `tell` does what's asked of ae and draws again. `here` is the chat it's drawn in, if any, and
 *  `full` says that all of a plan is on the screen beside it. */
export function card(w, ctx) {
  const { down, tell, draw, here = '', full = false, tools = [] } = ctx;
  const exact = w.kind === 'permission';
  const answers = says.answersHere(w, tools) || (full && w.kind === 'plan' && !w.many && w.options.length > 0);
  since(w, answers);
  const ticks = answers && w.kind === 'tickets' && ticksOf(w, draw);
  const all = answers && !full && covered(w, ctx, ticks);
  const busy = Boolean(ticks) && [...ctx.kept.sessions.values()].filter((one) => one.conversation === w.conversation).at(-1)?.state === 'working';
  const pick = !ticks && w.options.find((one) => w.pick.includes(one.id));
  const answer = (press) => async (e) => {
    const it = born.get(w.decision);
    if (down || sending.has(w.decision) || !it || !says.settled(it.at, Date.now()) || !inSight(e.currentTarget)) return;
    sending.add(w.decision);
    await tell(async () => {
      const { seconds } = await api.post('answer', { decision: w.decision, choices: press.choices, undoable: true });
      answered(w, `${press.said}: ${w.title || w.question}`, seconds, draw);
    });
    sending.delete(w.decision);
  };
  return h('div', { class: all ? 'asked whole' : 'asked', 'data-ask': w.decision, tabindex: '-1', role: 'group', 'aria-label': w.question },
    h('div', { class: 'what' },
      h('h3', {}, exact ? 'May it do this?' : w.question),
      exact && h('pre', {}, w.question),
      facts(w),
      pick && answers && h('p', {}, h('b', {}, `Recommended: ${pick.label}`), w.pick_why && `, ${w.pick_why}`),
      all,
      answers && !ticks && w.options.filter((one) => one.detail).map((one) => h('p', { class: 'muted' }, `${one.label}: ${one.detail}`)),
      busy && h('p', { class: 'muted' }, 'They can be approved once the lead has finished.')),
    h('div', { class: 'do' },
      answers
        ? presses(w, ticks, busy).map((one) => h('button', { type: 'button', class: `btn${one.yes ? ' yes' : ''}`, 'data-f': `${w.decision}:${one.id}`, disabled: down || one.off, onkeydown: held, onclick: answer(one) }, one.label))
        : h('a', { class: 'btn', href: says.lookAt(w), 'data-f': `look:${w.decision}` }, 'Look and answer'),
      answers && says.takesWords(w) && h('a', { class: 'btn quiet', href: says.lookAt(w), 'data-f': `own:${w.decision}` }, 'Something else'),
      answers && w.conversation !== here && h('a', { class: 'btn quiet', href: says.talk(w.conversation), 'data-f': `talk:${w.decision}` }, 'Talk about it')));
}

/** These questions, and what was just answered of those that `here` picks. */
export function cards(waits, here, ctx) {
  // Pressed before this page was loaded, or in another one.
  const elsewhere = (ctx.now?.pressed || []).filter((w) => !told.has(w.decision))
    .map((w) => ({ wait: w, words: `You answered: ${w.title || w.question}`, undo: true }));
  return [
    [...told.values(), ...elsewhere].filter((one) => here(one.wait)).map((one) => line(one, ctx)),
    waits.filter((w) => !told.has(w.decision)).map((w) => card(w, ctx)),
  ];
}
