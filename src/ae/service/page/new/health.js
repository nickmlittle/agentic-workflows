// A project's health: how long its tests take, what the time of its work goes to, and the worktrees that can be cleared.
// This keeps what ae said of them and does what's pressed; `ui/screens/health.jsx` draws it. ae works it out, and looks
// at each worktree again before it clears one: see `ae.service.health` and `clearing`.

import * as api from '../api.js';
import { ask } from '../health-rules.js';
import { say } from '../kit.js';
import { long } from '../work-rules.js';
import { leadChat } from './chat-rules.js';
import * as setup from './setup.js';

const told = new Map(); // project -> what ae said of it, or { wrong } if it couldn't
const asking = new Map(); // project -> the last time it was asked, while it's on its way
const stale = new Set(); // projects in which tests ended or work was merged since
const typed = new Map(); // project -> a limit that isn't set yet
const trees = new Map(); // project -> what ae said of its worktrees, or { wrong }
const looking = new Map(); // as `asking`, for the worktrees
const ticked = new Map(); // project -> the ids that are ticked
const left = new Map(); // project -> the names that the owner unticked: those stay so, also in a newer list
const clearing = new Map(); // project -> how many are being cleared
const came = new Map(); // project -> what came of clearing, in lines, until it's opened again
/** What's pressed or shown on the screen: the project for which clearing was pressed once, the one whose limit was
 *  refused, and the one whose runs are listed. */
export const ui = { sure: '', limitWrong: '', shownRuns: '' };
let page; // what `page.js` gives

/** A run's time, as this screen says it: in seconds up to a minute and a half, as the limit is typed. */
export const took = (secs) => (Math.round(secs) < 90 ? `${Math.round(secs)} s` : long(secs));

export const address = (project) => `#health/${encodeURIComponent(project)}`;
export const begin = (given) => { page = given; };
/** ae went away and came back, so what was read may be old. */
export const forget = () => { for (const map of [told, asking, trees, looking, ticked]) map.clear(); stale.clear(); ui.sure = ''; };

/** Once all of it is kept. */
export function follow({ tasks = [], evidence = [] }) {
  for (const one of tasks) if (one.state === 'done') stale.add(one.project);
  for (const one of evidence) if (one.kind === 'checks' && page.kept.tasks.has(one.task)) stale.add(page.kept.tasks.get(one.task).project);
}

/** Asks ae. Only the last answer counts. A try that didn't get there is kept as one that failed, or it would be made
 *  again at once, but never in place of what was read before. */
function fetched(name, project, asked, kept, after = () => {}) {
  const mine = api.get(name, { project }).catch((error) => (error instanceof api.Down ? { wrong: 'ae isn\'t running.', down: true } : { wrong: error.message })).then((all) => {
    if (asked.get(project) !== mine) return;
    asked.delete(project);
    if (!all.down || !kept.has(project)) { kept.set(project, all); after(all); }
    page.draw();
  });
  asked.set(project, mine);
  return mine;
}
const look = (project) => { stale.delete(project); return fetched('health', project, asking, told); };
const lookTrees = (project) => ((ui.sure = ''), fetched('worktrees', project, looking, trees, (all) => {
  ui.sure = ''; // the list is another one, so the yes is asked for again
  ticked.set(project, new Set((all.worktrees || []).filter((one) => one.ticked && !left.get(project)?.has(one.name)).map((one) => one.id)));
}));

export const withRepo = (project) => project.folders.some((one) => one.repository || !one.there);

/** For the marks in the list, also while the screen itself is shut. */
export function need(down) {
  if (down) return;
  for (const one of page.kept.projects.values()) if (withRepo(one) && !asking.has(one.id) && (!told.has(one.id) || stale.has(one.id))) look(one.id);
}
/** For each time that the screen is opened. */
export function open(project) {
  ui.sure = ui.limitWrong = ui.shownRuns = '';
  if (clearing.has(project)) return;
  came.delete(project);
  // The drawing that came before may have asked already.
  if (!asking.has(project)) look(project);
  if (!looking.has(project)) lookTrees(project);
}
export const slow = (project) => Boolean(told.get(project)?.says?.length);

/* ---- what the screen reads ---- */

export const of = (project) => ({
  all: told.get(project), trees: trees.get(project), looking: looking.has(project), clearing: clearing.get(project),
  came: came.get(project), ticked: ticked.get(project) || new Set(), typed: typed.get(project),
});

/** For each part that's opened: what hasn't been asked for yet is. */
export function wanted(project, worktrees) {
  if (page.down) return;
  if ((!told.has(project) || stale.has(project)) && !asking.has(project)) look(project);
  if (worktrees && !trees.has(project) && !looking.has(project) && !clearing.has(project)) lookTrees(project);
}

export function again(project) { told.delete(project); look(project); page.draw(); }
export const type = (project, words) => { typed.set(project, words); };

/* ---- what's pressed ---- */

export async function setLimit(project, seconds) {
  const was = typed.get(project);
  ui.limitWrong = '';
  if (!await page.tell(() => api.post('test_limit', { project, seconds }))) return;
  if (typed.get(project) === was) typed.delete(project);
  await look(project);
  say(seconds ? `The limit is ${took(seconds)}.` : 'There\'s no limit any more.');
}

export function haveLookedInto(project, all) {
  const lead = leadChat(project, [...page.kept.conversations.values()]);
  return lead ? setup.tell(page, lead.id, ask(all)) : page.start(project, undefined, { words: ask(all) });
}

const byName = (f) => document.getElementById('screens')?.querySelector(`[data-f="${f}"]`);
export const focus = (f) => byName(f)?.focus({ preventScroll: true });

export async function lookAgain(project) {
  const asked = lookTrees(project);
  page.draw();
  await asked;
  if (document.activeElement === document.body) focus('treesagain');
}

export async function clear(project, ids) {
  ui.sure = '';
  clearing.set(project, ids.length); came.delete(project); page.draw();
  let done;
  await page.tell(async () => { done = await api.post('clear', { project, ids }); });
  clearing.delete(project);
  if (done) {
    came.set(project, [done.gone.length > 0 && `Cleared ${done.gone.map((one) => one.name).join(', ')}.`, ...done.stuck.map((one) => `${one.name} is still there. ${one.why}`), ...done.notes].filter(Boolean));
    say(came.get(project).join(' '));
  }
  trees.delete(project); // also after it was refused, as then the list is an old one
  await lookAgain(project);
}

export function tick(project, one, yes) {
  const on = ticked.get(project);
  if (!left.has(project)) left.set(project, new Set());
  if (yes) { on.add(one.id); left.get(project).delete(one.name); } else { on.delete(one.id); left.get(project).add(one.name); }
  page.draw();
}
