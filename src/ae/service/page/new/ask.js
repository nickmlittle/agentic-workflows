// The one way a question is put and answered, on Now, under a chat and beside it. An answer is only ever sent by the
// owner's own press on its button, and never by one that was meant for what was there before.

import * as api from '../api.js';
import { h } from '../kit.js';
import { many } from '../rules.js';
import { covered } from './covered.js';
import * as says from './now-rules.js';

const LATE = 4000; // ms that it says what became of an answer that was pressed
const born = new Map(), before = new Map(), placed = new Map(), sending = new Set(), ticked = new Map();
const opened = new Set(); // the questions whose "Why" is open
// By press: what was pressed here in this page's words, and until when by this page's clock something is shown.
const told = new Map(), ends = new Map();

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

/** `cost` stands where what a yes means is told. */
function facts(w, cost) {
  const { kind, about } = w;
  const permits = kind === 'permission';
  return [
    permits && w.title && h('p', { class: 'muted' }, `For: ${w.title}`),
    permits && about.helper && h('p', { class: 'muted' }, 'A helper started it for: ', h('code', {}, about.helper)),
    permits && about.detail && h('p', {}, `Its reason: “${about.detail}”`),
    permits && about.always && w.options.some((one) => one.id === 'always') && h('p', { class: 'muted' }, `Always here: any command that starts with ${about.always}, in this project only.`),
    kind === 'trust' && h('p', {}, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'),
    cost,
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

/** Whether less than `ms` have gone since this was first asked about `key`. The page is drawn again once they have. */
function still(key, ms, draw) {
  if (!ends.has(key)) {
    ends.set(key, Date.now() + ms);
    setTimeout(draw, ms);
  }
  return Date.now() < ends.get(key);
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
  const take = () => tell(() => api.post('take_answer_back', { decision: w.decision, press: w.press }));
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
  const take = async () => { if (await tell(() => api.post('take_answer_back', { decision: last.decision, press: last.press }))) undone?.(last.decision); };
  return h('p', { class: 'receipt', role: 'status' }, h('span', {}, h('b', {}, said), ` · ${words(last)}`),
    h('button', { type: 'button', class: 'underlined', 'data-f': `undo:${last.decision}`, disabled: down, onkeydown: held, onclick: take }, 'Undo'));
}

/** A question as a card. `tell` does what's asked of ae and draws again. `here` is the chat it's drawn in, if any, and
 *  `full` says that all of a plan is on the screen beside it. With `panel`, it's opened beside Now: what's to be read and
 *  what's pinned under it come apart. */
export function card(w, ctx) {
  const { down, tell, draw, here = '', full = false, tools = [], panel = false } = ctx;
  if (w.kind === 'plan' && !here && !full && !panel) return planToAgree(w);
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
    const order = ctx.sending?.(w);
    const sent = await tell(async () => {
      const { decision } = await api.post('answer', { decision: w.decision, choices: press.choices, undoable: true });
      told.set(decision.pressed, [press.said, w.title || w.question]);
    });
    sending.delete(w.decision);
    if (sent) ctx.answered?.(w, order); else ctx.lost?.(w);
  };
  // What it means for them, what happens otherwise and what's recommended are one paragraph. In a chat, where there's
  // room, each choice's detail is told by itself.
  // In a chat on a phone (`phone`) a question is as short as on Now, and the rest of it is under "Why".
  const folded = Boolean(ctx.phone && here && answers) && w.kind === 'question';
  const short = ((!here && !panel) || folded) && answers ? says.consequences(w) : { words: w.about.means, rest: w.options.filter((one) => one.detail) };
  const rest = answers && !ticks ? short.rest.map((one) => h('p', { class: 'muted' }, `${one.label}: ${one.detail}`)) : [];
  const reason = folded && pick ? says.reasonUnderWhy(w, short.rest) : '';
  const advised = pick && answers && [h('b', {}, `Recommended: ${pick.label}`), !reason && w.pick_why && `, ${w.pick_why}`];
  const cost = (short.words || advised) && h('p', {}, short.words, short.words && advised && ' ', advised);
  const more = folded && Boolean(w.about.background || rest.length || reason), shut = more && !opened.has(w.decision);
  const why = () => { if (!opened.delete(w.decision)) opened.add(w.decision); draw(); };
  const what = [
    h('h3', {}, exact ? 'May it do this?' : w.question),
    exact && h('pre', {}, w.question),
    facts(shut ? { ...w, about: { ...w.about, background: '' } } : w, panel ? short.words && h('p', {}, short.words) : cost),
    all,
    !panel && !shut && rest,
    !shut && reason && h('p', { class: 'muted' }, `Why ${pick.label}: ${reason}`),
    busy && h('p', { class: 'muted' }, 'They can be approved once the lead has finished.'),
  ];
  const talkTo = ctx.talkHref ? ctx.talkHref(w) : says.talk(w.conversation, '', w.decision);
  const link = w.kind === 'plan' && panel
    ? h('a', { class: 'btn', href: talkTo, 'data-f': `look:${w.decision}` }, 'Read and agree')
    : h('a', { class: 'btn', href: says.lookAt(w), 'data-f': `look:${w.decision}` }, 'Look and answer');
  const buttons = h('div', { class: 'do' },
    answers
      ? presses(w, ticks, busy).map((one) => h('button', { type: 'button', class: `btn${one.yes ? ' yes' : ''}`, 'data-f': `${w.decision}:${one.id}`, disabled: down || one.off, onkeydown: held, onclick: answer(one) }, one.label))
      : link,
    // In a chat, where they've come to talk it over, as words of their own are given in today's page.
    answers && here && says.takesWords(w) && h('a', { class: 'btn quiet', href: says.lookAt(w), 'data-f': `own:${w.decision}` }, 'Something else'),
    w.conversation !== here && h('a', { class: 'btn quiet', href: talkTo, 'data-f': `talk:${w.decision}` }, 'Talk about it'),
    more && h('button', { type: 'button', class: 'underlined why', 'data-f': `why:${w.decision}`, 'aria-expanded': String(!shut), onclick: why }, shut ? 'Why' : 'Less'));
  const named = { 'data-ask': w.decision, role: 'group', 'aria-label': w.question };
  if (panel) {
    return [
      h('div', { class: 'read', tabindex: '-1', 'data-f': `read:${w.decision}`, 'data-id': w.decision }, h('div', { class: 'asked whole', role: 'group', 'aria-label': w.question }, h('div', { class: 'what' }, what))),
      h('div', { class: 'foot asked whole', ...named },
        ctx.hinted && h('p', { class: 'trouble', role: 'alert' }, ctx.hinted),
        advised && h('p', {}, advised),
        rest,
        buttons),
    ];
  }
  return h('div', { class: all ? 'asked whole' : 'asked', tabindex: '-1', 'data-f': `card:${w.decision}`, ...named }, h('div', { class: 'what' }, what), buttons);
}

/** These questions, and what was just answered of those that `here` picks. */
export function cards(waits, here, ctx) {
  // Pressed here or in another page: ae lists them all.
  return [
    [...ctx.now?.pressed || [], ...ctx.now?.settled || []].filter(here).map((w) => line(w, ctx)).filter(Boolean),
    waits.map((w) => card(w, ctx)),
  ];
}
