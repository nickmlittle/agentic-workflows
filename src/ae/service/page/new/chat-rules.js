// What the chat screens show where, and what they refuse to send. No DOM here, so that it can be tried by itself.

import { likeAnAnswer } from '../rules.js';
import * as work from '../work-rules.js';
export { talk } from './now-rules.js';

export function route(hash) {
  const [view, id, plan] = hash.slice(1).split('/');
  try {
    if (view === 'chat' && id) return { view, id: decodeURIComponent(id), ...(plan && { plan: decodeURIComponent(plan) }) };
  } catch { return { view: 'now', id: '' }; }
  return { view: view === 'chats' ? view : 'now', id: '' };
}

const byMade = (a, b) => (a.made < b.made ? -1 : a.made > b.made ? 1 : 0);
const first = (conversations) => [...conversations].sort(byMade)[0];
/** The project's first conversation is its lead's own chat. */
const leadOf = (conv, conversations) => first(conversations.filter((one) => one.project === conv.project && !one.attempt));
const ofStream = (stream, conversations) => conversations.filter((one) => one.stream === stream && !one.attempt).sort(byMade);

/** The chats beside this one in the header: a stream's, without those put away. */
export function tabs(conv, conversations) {
  if (!conv.stream || conv.attempt) return [conv];
  return ofStream(conv.stream, conversations).filter((one) => !one.away || one.id === conv.id);
}

export function canPutAway(conv, conversations) {
  if (conv.attempt || leadOf(conv, conversations)?.id === conv.id) return false;
  return !conv.stream || ofStream(conv.stream, conversations)[0]?.id !== conv.id;
}

/** The questions that belong under this chat. A stream's first chat also has those from its builders. */
export function waitsHere(waits, conv, conversations) {
  const own = new Set(conv.stream && !conv.attempt ? ofStream(conv.stream, conversations).map((one) => one.id) : []);
  const main = own.size > 0 && ofStream(conv.stream, conversations)[0].id === conv.id;
  return waits.filter((w) => w.conversation === conv.id || (main && w.stream === conv.stream && !own.has(w.conversation)));
}

/** A typed "yes" isn't an answer: only a press on the answer's own button is. */
export const refusesYes = (typed, waits) => likeAnAnswer(typed) && waits.some((w) => !['work', 'tickets'].includes(w.kind));

/** Whether there's a plan, or a building, to show beside the chat. */
export const hasPane = (it) => Boolean(!it.task && (it.planAsks.length > 0 || it.shown || it.plan));

/** The plan beside a chat: the one that was `wanted` by its id, or else the chat's own. */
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

/** The steps above a builder's chat: the same ones, with the same words, as the piece of work has in today's page.
 *  `one` is its /api/work, and `more` is what `work-rules.js` needs besides. ae's runs of the tests aren't segments of
 *  their own: each that goes on, then each that failed, is told by itself. Null for work that only makes designs. */
export function steps(one, more = {}) {
  if (work.isDesign(one)) return null;
  const all = work.stepsOf(one, more).flat(), at = work.over(one) ? null : work.current(one);
  const said = (step) => { const [words = '', cls = ''] = work.under(one, step, more); return { words, cls }; };
  const runs = all.filter((step) => step.kind === 'tests');
  const told = [['going', 'cut', 'turn'], ['failed']].flatMap((hows) => runs.filter((step) => hows.includes(step.how)));
  return {
    list: all.filter((step) => step.kind !== 'tests').map((step) => ({ id: step.id, name: step.name, how: step.how, current: step.stage === at, ...said(step) })),
    tests: told.map((step) => ({ name: work.called(step), ...said(step) })),
  };
}

/** Where what's already loaded begins: what was said before it is asked for by this. */
export const firstPlace = (entries) => Math.min(...entries.map((one) => one.place));
