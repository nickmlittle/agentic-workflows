// What Plan and backlog knows and does. It draws nothing: `ctx.draw` does, which is the page's. ae keeps where each
// ticket stands, and each change is a request that answers with the whole list anew.

import * as api from 'ae:api';
import { say } from 'ae:kit';
import { openRow, shutRow } from '../shell.jsx';

const STALE = 30000; // ms after which the list is read again while it's on the screen
const SOON = 3000; // and while the lead is at a build
const lists = new Map(); // project -> when it was asked for, and the answer
// What's picked or being typed on the screen. It isn't kept. `open` is the ticket that the address names.
const fresh = () => ({ open: '', edit: null, picked: new Set(), selecting: false, picking: null, panel: null, shown: '', receipt: null, dropped: false, answering: null, words: '', jumped: -1 });
export let ui = fresh();
const jots = new Map(); // project -> what's half typed, and its label
export let on = '';
export let ctx = null;
let busy = false, again = 0;

export const draw = () => ctx.draw();
export const answer = () => lists.get(on)?.answer || null;
export const address = (project, ticket) => `#plan/${encodeURIComponent(project)}${ticket ? `/${encodeURIComponent(ticket)}` : ''}`;

async function read(project) {
  lists.set(project, { ...lists.get(project), asked: Date.now() });
  try {
    const given = await api.get('live', { project });
    // What a press has answered since is newer than this.
    if (lists.get(project).asked !== -1) lists.set(project, { asked: Date.now(), answer: given });
  } catch (error) {
    if (!(error instanceof api.Down)) lists.set(project, { asked: Date.now(), answer: { ...(lists.get(project).answer || { builds: null }), problem: error.message } });
  }
  draw();
}

/** Read again the next time it's drawn. */
export function stale(project) {
  const had = lists.get(project);
  if (had) lists.set(project, { ...had, asked: 0 });
}

/** Leaving the screen closes what was open on it. */
export function forget() { ui = fresh(); on = ''; clearTimeout(again); again = 0; }

/** At each drawing: it's read if it's old, and soon again while the lead is at a build. */
export function show(context, project, open = '') {
  ctx = context;
  if (project !== on) { ui = fresh(); on = project; }
  if (open !== ui.open) { ui.open = open; ui.edit = null; }
  const had = lists.get(project);
  if (!ctx.down && ctx.ready && (!had || Date.now() - had.asked >= STALE)) read(project);
  const given = answer();
  // While the lead is at one, what it says shows soon.
  const looking = (look) => look === 'looking' || look === 'planning';
  if (!again && (given?.builds?.some((b) => looking(b.look) || b.checking) || given?.running?.some((b) => looking(b.review?.look)))) {
    again = setTimeout(() => { again = 0; stale(project); draw(); }, SOON);
  }
}

/** Opens a ticket beside the list, or shuts it if it's the one that's open. */
export function toggle(id) {
  if (ui.open === id) shut(); else openRow(ctx, address(on), address(on, id));
}
export const shut = () => shutRow(ctx, address(on));

export function jot(project) {
  if (!jots.has(project)) jots.set(project, { title: '', label: '' });
  return jots.get(project);
}
export const jotted = (project) => jots.set(project, { title: '', label: '' });

/** A change, which goes in at once. Whether it did. */
export async function send(name, body) {
  if (busy) return false;
  busy = true;
  const project = on;
  let done = false;
  try {
    const given = await api.post(name, { project, ...body });
    lists.set(project, { asked: Date.now(), answer: given });
    ui.receipt = { words: given.said, press: name === 'live_undo' ? '' : given.undo?.press, joined: name === 'live_move' ? body.to : '' };
    done = true;
  } catch (error) {
    // An Undo that failed can be pressed again.
    ui.receipt = { words: error instanceof api.Down ? 'ae isn\'t running. Nothing changed.' : error.message, bad: true, press: name === 'live_undo' ? body.press : '' };
    stale(project); // it may have gone on elsewhere
  }
  busy = false;
  say(ui.receipt.words);
  draw();
  return done;
}

export async function move(tickets, to, where = {}) {
  // One that was moved is shut, as the list is where it's seen to have gone. Another that was opened meanwhile stays.
  if (await send('live_move', { tickets, to, ...where })) { ui.picked.clear(); if (tickets.includes(ui.open)) shut(); else draw(); }
}

export const pause = async (body, paused) => {
  try { await api.post(paused ? 'resume' : 'pause', body); } catch (error) { ui.receipt = { words: error.message, bad: true }; }
  stale(on);
  draw();
};

/* ---- finding ---- */

const running = () => answer().running || [];
export const everyList = () => [...running().map((b) => [b.id, b.tickets]), ...answer().builds.map((b) => [b.id, b.tickets]), ['backlog', answer().backlog]];
/** Every build that a ticket can be put in. */
export const targets = () => [...running(), ...answer().builds];
export const where = (id) => everyList().find(([, tickets]) => tickets.some((t) => t.id === id))?.[0];
export const listOf = (key) => everyList().find(([one]) => one === key)?.[1] || [];

/** Before the one above, or before the one after the one below. */
export function step(id, by) {
  const key = where(id), list = listOf(key), at = list.findIndex((t) => t.id === id), to = at + by;
  if (to < 0 || to >= list.length) return;
  const before = list[by < 0 ? to : to + 1]?.id;
  move([id], key, before ? { before } : {});
}

/** The tick that selects a ticket. */
export function pick(id, yes) {
  if (yes) ui.picked.add(id); else ui.picked.delete(id);
  draw();
}
