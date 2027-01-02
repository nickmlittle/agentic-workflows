// What the chat screens show where, and what they refuse to send. No DOM here, so that it can be tried by itself.

import { answered, likeAnAnswer } from '../rules.js';
import * as work from '../work-rules.js';
export { agent, merging, piece, talk } from './now-rules.js';
import { flightsOf } from './now-rules.js';

export function route(hash) {
  const [view, id, plan, at] = hash.slice(1).split('/');
  try {
    if (view === 'chat' && id) return { view, id: decodeURIComponent(id), ...(plan && { plan: decodeURIComponent(plan) }), ...(at && { at: decodeURIComponent(at) }) };
    // `#plan/<project>/<ticket>`: Plan and backlog, and the ticket that's opened beside it.
    if (view === 'plan' && id) return { view, project: decodeURIComponent(id), ...(plan && { open: decodeURIComponent(plan) }) };
    // `#health`, or `#health/<project>/<tests, time or trees>`, and `#decided/<id>`: with what's opened beside the list.
    if (view === 'health') return { view, project: id ? decodeURIComponent(id) : '', ...(plan && { open: decodeURIComponent(plan) }) };
    if (view === 'decided' && id) return { view, id: decodeURIComponent(id) };
    if (view === 'work' && id) return { view, id: decodeURIComponent(id), ...(plan && { step: decodeURIComponent(plan) }) };
    if (view === 'now' && id) return { view, id: decodeURIComponent(id) };
    // `#settings` is the list. `#settings/general`, `/tools`, `/phone` and `/projects/<id>` are what's opened beside it.
    if (view === 'settings') {
      const project = id === 'projects' && plan ? decodeURIComponent(plan) : '';
      return { view, id: ['general', 'tools', 'phone'].includes(id) || project ? id : '', project };
    }
  } catch { return { view: 'now', id: '' }; }
  return { view: view === 'chats' || view === 'decided' || view === 'new' ? view : 'now', id: '' };
}

/** Where an address of the page that was here before leads now, so that an old link or bookmark still does. `chat` says
 *  whether ae has a chat by that id. Any other is left as it is, and `route` takes what it can. */
export function newAddress(hash, chat) {
  const [first = '', second = ''] = hash.slice(1).split('/');
  if (first === 'inbox') return second.startsWith('work-') ? `#work/${second.slice(5)}` : second ? `#now/${second}` : '#now';
  // The Backlog page, which Plan and backlog took the place of.
  if (first === 'backlog' && second) return `#plan/${second}`;
  if (first && chat(first)) return second ? `#work/${second}` : `#chat/${first}`;
  return hash;
}

const byMade = (a, b) => (a.made < b.made ? -1 : a.made > b.made ? 1 : 0);

/** The streams that have chats under them in the list: a dropped one isn't listed. */
const listedOf = (streams) => new Set(streams.filter((one) => one.state !== 'dropped').map((one) => one.id));

/** The name of each chat that's under no listed stream, by its id. Where an older chat of the project has the name
 *  already, a number goes after it, so no two are called the same. */
export function namesApart(conversations, streams = []) {
  const names = new Map(), taken = new Set(), shown = listedOf(streams);
  for (const one of conversations.filter((c) => !c.attempt && !shown.has(c.stream)).sort(byMade)) {
    const name = one.title || 'New chat';
    let its = name;
    for (let n = 2; taken.has(`${one.project}\n${its}`); n++) its = `${name} ${n}`;
    taken.add(`${one.project}\n${its}`);
    names.set(one.id, its);
  }
  return names;
}
const ofStream = (stream, conversations) => conversations.filter((one) => one.stream === stream && !one.attempt).sort(byMade);

/** The chat that a stream's links go to: the one it was planned in. Without a plan that's on record in one of its chats,
 *  its first. */
export function mainChat(stream, conversations, plans = []) {
  const own = ofStream(stream, conversations);
  const made = plans.filter((one) => one.stream === stream).sort(byMade).reverse();
  return made.map((plan) => own.find((one) => one.id === plan.conversation)).find(Boolean) || own[0];
}

/** The chats beside this one in the header: a stream's, without those put away. Its main one comes first. */
export function tabs(conv, conversations, plans = []) {
  if (!conv.stream || conv.attempt) return [conv];
  const main = mainChat(conv.stream, conversations, plans);
  return [main, ...ofStream(conv.stream, conversations).filter((one) => one !== main)].filter((one) => !one.away || one.id === conv.id);
}

export function canPutAway(conv, conversations, plans = []) {
  if (conv.attempt) return false;
  return !conv.stream || mainChat(conv.stream, conversations, plans)?.id !== conv.id;
}

/** The chats that aren't under a stream in the list: the quick ones, those in which a new stream is being planned, and
 *  those put away. No project has a chat that stands for it. A dropped stream isn't listed, so its chats are quick ones
 *  again, and one with a question that's waiting isn't hidden. */
export function loose(conversations, streams, plans, waits) {
  const shown = listedOf(streams);
  const waiting = new Set(waits.map((w) => w.conversation));
  const all = conversations.filter((one) => !one.attempt).sort(byMade);
  const away = all.filter((one) => one.away && (shown.has(one.stream) || !waiting.has(one.id)));
  const quick = [], planning = [];
  for (const chat of all) {
    if (shown.has(chat.stream) || away.includes(chat)) continue;
    // A new stream has no record until the plan is agreed to, so till then its chat is all there is of it.
    const plan = plans.find((one) => one.conversation === chat.id && !one.stream);
    if (plan) planning.push({ chat, name: plan.content.outcome || chat.title || 'New chat' });
    else quick.push(chat);
  }
  return { quick, planning, away };
}

/** The questions that belong under this chat. A stream's main chat also has those from its builders, and a builder's
 *  chat has those about its piece of work, `task`, also where they're put in the lead's talk. */
export function waitsHere(waits, conv, conversations, plans = [], task = '') {
  const own = new Set(conv.stream && !conv.attempt ? ofStream(conv.stream, conversations).map((one) => one.id) : []);
  const main = own.size > 0 && mainChat(conv.stream, conversations, plans).id === conv.id;
  return waits.filter((w) => w.conversation === conv.id || (Boolean(conv.attempt && task) && w.task === task) || (main && w.stream === conv.stream && !own.has(w.conversation)));
}

/** The questions to pin in the pane, of the stream `shown` in it: those waiting `here` that are its own or no stream's.
 *  Read for another stream than the chat's, it has that one's, wherever they're asked. */
export function pinned(waits, here, conv, shown) {
  if (shown && shown !== conv.stream) return waits.filter((w) => w.stream === shown);
  return here.filter((w) => !w.stream || w.stream === shown);
}

/** How many wait behind a phone's plan tab: the plan's own questions, and the lead's pinned with it. A piece of work
 *  to start, or another yes, isn't a question. */
export const planCount = (planAsks, beside) => new Set([...planAsks, ...beside.filter((w) => w.kind === 'question')].map((w) => w.decision)).size;

/** A typed "yes" isn't an answer: only a press on the answer's own button is. */
export const refusesYes = (typed, waits) => likeAnAnswer(typed) && waits.some((w) => !['work', 'tickets'].includes(w.kind));

/** Whether there's a plan, or a building, to show beside the chat. */
export const hasPane = (it) => Boolean(!it.task && it.flow?.kind !== 'feature' && (it.planAsks.length > 0 || it.planSaid?.length > 0 || it.shown || it.plan));

/** A chat and the plans as the list has them: one of a dropped stream is a quick chat again, and that stream's plan isn't
 *  its own any more, unless the address names it. */
export function asListed(conv, streams, plans, wanted = '') {
  const dropped = new Set(streams.filter((one) => one.state === 'dropped').map((one) => one.id));
  return {
    conv: !conv.attempt && dropped.has(conv.stream) ? { ...conv, stream: null } : conv,
    plans: plans.filter((one) => !dropped.has(one.stream) || one.id === wanted),
  };
}

/** The stream that a chat is read for: that of the plan the address names, as two streams can open one chat. */
export const selected = (conv, plan, wanted = '') => (wanted && plan?.id === wanted && plan.stream) || conv.stream;

/** The plan beside a chat:the one that was `wanted` by its id, or else the chat's own. */
export function planFor(conv, plans, wanted = '') {
  if (conv.attempt) return null;
  return plans.find((one) => one.id === wanted && one.project === conv.project)
    || plans.find((one) => (conv.stream ? one.stream === conv.stream : one.conversation === conv.id)) || null;
}

/** The plans' own questions that go beside a chat: those waiting `here`, and that of the `wanted` plan, wherever it's asked. */
export function planQuestions(waits, here, conv, wanted = '') {
  if (conv.attempt) return [];
  return waits.filter((w) => w.kind === 'plan' && (here.some((one) => one.decision === w.decision) || (wanted && w.about.plan === wanted)));
}

/** The one of the plans waiting here that's beside the chat. Only that one can be agreed to. With a `wanted` plan, another
 *  one's question isn't put there until it's `picked`. */
export const asked = (planAsks, picked, wanted = '') => planAsks.find((one) => one.decision === picked)
  || (wanted ? planAsks.find((one) => one.about.plan === wanted) : planAsks[0]) || null;

/** The button and the words of a builder's header. A Continue here ends only the piece of work's own pause. */
export function pauses(task, stream, stopped) {
  if (['done', 'dropped'].includes(task.state)) return { press: '', note: '' };
  const note = stopped ? 'Paused with all work' : stream?.state === 'paused' ? 'Paused with its stream' : '';
  return { press: task.paused ? 'Continue' : note ? '' : 'Pause', note };
}

/** How a stream's items are getting on, by /api/now: its row, or what there is of it once it's done. */
export const progress = (now, stream) => [...now.projects.flatMap((p) => p.streams), ...now.over].find((s) => s.id === stream);

export const finished = (attempt) => attempt?.state === 'finished';

/** What the talk shows, with the yeses to starting work that follow each other as one: each that has the same answer
 *  as the one before goes into its `also`. */
export function inShort(list) {
  const out = [];
  const given = (it) => (it.decision?.kind === 'work' && it.decision.state === 'answered' ? answered(it.decision) : null);
  for (const it of list) {
    const before = out.at(-1);
    if (before && given(it) !== null && given(it) === given(before)) before.also = [...before.also || [], it.decision];
    else out.push({ ...it });
  }
  return out;
}

const of = (d) => (d.kind === 'plan' ? d.about.outcome : (d.kind === 'work' && d.about.title) || d.question);

/** An answered question as one plain line: what was chosen, and of what. `also` are more that got the same answer. */
export function answeredLine(d, also = []) {
  // A quick bug fix, which ae made and started itself: there was no question to choose anything at.
  if (d.outcome?.flow) return `ae started the fix, as you asked: ${of(d)}`;
  const said = !d.choices?.length && d.words.trim() ? `You wrote “${d.words.trim()}”` : `You chose “${answered(d)}”`;
  const more = also.length ? ` for ${also.length + 1}` : '';
  return `${said}${more}: ${[d, ...also].map(of).join(', ')}`;
}

/** The steps above a builder's chat: the same ones, with the same words, as `work-rules.js` has for the piece of work.
 *  `one` is its /api/work, and `more` is what `work-rules.js` needs besides. ae's runs of the tests aren't segments of
 *  their own: each that goes on, then each that failed, is told by itself. Null for work that only makes designs. */
export function steps(one, more = {}) {
  if (work.isDesign(one)) return null;
  const all = work.stepsOf(one, more).flat(), at = work.over(one) ? null : work.current(one);
  const said = (step) => { const [words = '', cls = ''] = work.under(one, step, more); return { words, cls }; };
  // As drawn: a step that's done says how long it took, and one still to come how long it took last time.
  const timed = (step) => {
    const took = step.kind !== 'merge' && ['done', 'unsure'].includes(step.how) ? work.spent(one, step.stage) : 0;
    const last = step.how === 'waiting' ? one.last_times?.[step.stage?.name] : 0;
    if (took) return { words: work.about(took), cls: '' };
    return last ? { words: `last time ${work.about(last)}`, cls: '' } : said(step);
  };
  const runs = all.filter((step) => step.kind === 'tests');
  const told = [['going', 'cut', 'turn'], ['failed']].flatMap((hows) => runs.filter((step) => hows.includes(step.how)));
  return {
    list: all.filter((step) => step.kind !== 'tests').map((step) => ({
      id: step.id, name: step.name, how: step.how, current: step.stage === at, stage: step.stage?.id, key: step.stage?.name, role: step.stage?.plan.role, ...timed(step),
    })),
    tests: told.map((step) => ({ name: work.called(step), ...said(step) })),
  };
}

/** The chat of whoever was last at a stage of the work, or '' if nobody has been: a merge is ae's own. `one` is its /api/work. */
export function agentOf(one, stage) {
  const tries = one.attempts.filter((each) => each.stage === stage && each.role !== 'ae').sort((a, b) => b.number - a.number);
  return tries.map((each) => one.worker_conversations?.find((c) => c.attempt === each.id)?.id).find(Boolean) || '';
}

const ROLES = { builder: 'developer', reviewer: 'reviewer', designer: 'designer' };
export const roleOf = (role) => ROLES[role] || role;

/** What a step says when it's tapped and nobody has been at it. `last` is how long it took last time, in seconds. */
export const noAgent = (step, last) => (step.how === 'skipped' ? `Left out: ${step.words}.` : `Not started.${last ? ` Last time ${work.about(last)} here.` : ''}`);

/** Where what's already loaded begins: what was said before it is asked for by this. */
export const firstPlace = (entries) => Math.min(...entries.map((one) => one.place));

/** What the card of a held start says. `now` is in seconds, and `writing` that something is typed in the chat's box. */
export function heldCard(held, now, writing) {
  const parts = held.parts.map((one) => ({ title: one.title, out: one.out, task: one.task, problem: one.problem, kind: one.screen ? 'drawn first' : 'fix' }));
  const left = Math.min(HOLD, Math.max(0, Math.ceil(held.at - now)));
  const count = writing ? 'Waits while you type.' : `Starts in ${left} s.`;
  const outs = parts.filter((one) => one.out).map((one) => one.title);
  const words = held.state === 'dropped' ? NOT_STARTED[held.why] || '' : held.state === 'starting' ? 'Starting.'
    : held.state === 'started' && outs.length ? `Left out: ${outs.join(', ')}.` : '';
  return {
    parts, count, words, again: held.state === 'dropped' && ['you', 'stopped', 'late'].includes(held.why),
    started: held.state === 'started' ? parts.filter((one) => !one.out) : [],
  };
}
const HOLD = 10;
const NOT_STARTED = {
  you: 'Not started. Nothing was changed.', late: 'Not started: ae was off when it was due.', more: 'Not started: you added something.',
  stopped: 'Not started: you stopped all work.', replaced: 'Not started: there\'s a newer one below.',
};

/** The piece of work among those that go on, by /api/now. */
export const flightOf = (now, task) => now.projects.flatMap((p) => flightsOf(p)).find((f) => f.task === task);

/* ---- the lead's commands ---- */

/** Each with what the list says of it, and the words that it sends to the lead. `/fresh` sends none: it starts a new one. */
export const COMMANDS = [
  ['/where', 'Where things stand', 'Where do things stand?'],
  ['/more', 'The rest of the last answer', 'Give me the rest of your last answer.'],
  ['/refine', 'Refine the backlog', 'Let\'s refine the backlog.'],
  ['/fresh', 'Start a new lead. Everything said stays on this page', ''],
];
export const noCommand = (typed) => `There's no ${typed.split(/\s/)[0]}. There's ${COMMANDS.map(([name]) => name).join(', ')}.`;

/** The chat in which the project's lead is asked: its oldest that's no stream's and no worker's. */
export function leadChat(project, conversations) {
  return conversations.filter((c) => c.project === project && !c.attempt && !c.stream && !c.away).sort((a, b) => (a.made < b.made ? -1 : 1))[0] || null;
}
