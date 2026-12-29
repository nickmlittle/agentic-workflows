// What the chat screens show where, and what they refuse to send. No DOM here, so that it can be tried by itself.

import { likeAnAnswer } from '../rules.js';
export { talk } from './now-rules.js';

export function route(hash) {
  const [view, id] = hash.slice(1).split('/');
  try {
    if (view === 'chat' && id) return { view, id: decodeURIComponent(id) };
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
export const hasPane = (it) => Boolean(!it.task && (it.planAsks.length > 0 || it.shown || (it.plan && (!it.stream || it.stream.state !== 'done'))));

export function planFor(conv, plans) {
  if (conv.attempt) return null;
  return plans.find((one) => (conv.stream ? one.stream === conv.stream : one.conversation === conv.id)) || null;
}
