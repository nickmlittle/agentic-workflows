// "Stop all work" and "Continue all work", and the one place that knows how ae does it. ae has no single call for it, so
// this pauses each stream and piece of work that Now lists and switches "let her rip" off. Ticket 262 changes both calls.

import * as api from '../api.js';
import { lastPress, ripping } from '../rules.js';
import { stillToStop, toContinue } from './now-rules.js';

const KEPT = 'ae-new-stopped'; // what the press paused, so that Continue leaves alone what was paused before it
const read = () => { try { return JSON.parse(localStorage.getItem(KEPT)) || []; } catch { return []; } };
const keep = (stopped) => { try { localStorage.setItem(KEPT, JSON.stringify(stopped)); } catch { /* a private window: it forgets */ } };

/** What there still is to continue of what a press stopped. */
export const stopped = (now) => toContinue(now, read());
export const toStop = (now) => stillToStop(now, read());

export async function stopAll(now) {
  const paused = read();
  try {
    for (const one of toStop(now)) { await api.post('pause', one); paused.push(one); }
    const state = await api.get('state'), presses = [...state.decisions, ...state.rips];
    for (const { id } of state.projects) {
      if (ripping(presses, id)) await api.post('let_rip', { project: id, on: false, seen: lastPress(presses, id) });
    }
  } finally { keep(paused); }
}

/** "Let her rip" stays off: turning it on is the owner's own press. */
export async function continueAll(now) {
  for (const one of stopped(now)) await api.post('resume', one);
  keep([]);
}
