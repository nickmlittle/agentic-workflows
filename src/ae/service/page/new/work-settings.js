// A project's work and the folders its lead may read, on Settings: switching work off, which is asked twice, and taking
// a folder back. ae does both at once. What it sees of the project, such as who may be open in a terminal, is read
// each time the project is opened. `ui/screens/settings` draws it.

import * as api from '../api.js';
import { say } from '../kit.js';
import { opened, switched } from '../rules.js';
import * as setup from './setup.js';

const ASK = 'I\'d like to have work built in this project. Look up how it\'s got ready and checked, and ask me to switch it on.';

const seen = new Map(); // project -> what ae sees of it now
let page; // what `settings.js` gives
// `asking` is the project that's being asked about, `going` whether something is on its way to ae, `took` the folder
// that was taken back last and in which project, `failed` what ae couldn't do last and why, and `holds` whether what
// holds an agent is shown.
export const ui = { asking: '', going: false, took: null, failed: null, holds: false };
let next = null; // where the keyboard goes once what it's waiting for is drawn

export const begin = (given) => { page = given; };
/** As a project's settings are opened. */
export function look(project) {
  ui.asking = ''; ui.took = ui.failed = next = null;
  api.get('building', { project }).then((told) => { seen.set(project, told); page.draw(); }).catch(() => {});
}

export const onIn = (id) => switched(page.kept.decisions.values(), id).length > 0;
export const foldersIn = (id) => opened(page.kept.decisions.values(), id).map((one) => one.about.opens);
/** How many pieces of work have an agent at work, going by the builders' own talks. */
export function atWork(id) {
  const open = [...page.kept.sessions.values()].filter((one) => ['starting', 'working'].includes(one.state));
  const tasks = open.map((one) => page.kept.tasks.get(page.kept.attempts.get(page.kept.conversations.get(one.conversation)?.attempt)?.task));
  return new Set(tasks.filter((task) => task?.project === id).map((task) => task.id)).size;
}
/** Those who may be working on it in a terminal. */
export const terminal = (id) => (seen.get(id)?.terminal || []).map((one) => one.name);

const focus = (f) => document.querySelector(`[data-f="${f}"]`)?.focus();
const redrawn = (f) => { page.draw(); focus(f); };

/** Escape shuts the question, if one is open. */
export function shut() {
  if (!ui.asking) return false;
  ui.asking = ''; redrawn('workoff');
  return true;
}
export const ask = (id) => { ui.asking = id; redrawn('nevermind'); };
export const holds = () => { ui.holds = !ui.holds; page.draw(); };
export const askLead = (conversation) => setup.tell({ tell: page.tell }, conversation, ASK);

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0]);
export { names };

async function send(id, part, doing, said) {
  ui.going = true; ui.failed = null; page.draw();
  let why = '';
  const sent = await page.tell(() => doing().catch((error) => { why = error instanceof api.Down ? 'ae isn\'t running.' : error.message; throw error; }));
  ui.going = false;
  if (sent) say(said); else { next = null; ui.took = null; ui.failed = { id, part, why }; }
  page.draw();
}

export function switchOff(id) {
  next = { id, when: () => !onIn(id), to: () => focus('asklead') };
  ui.asking = '';
  send(id, 'work', () => api.post('switch_off', { project: id }), 'Work is off.');
}

export function takeBack(id, folder, i) {
  next = { id, when: () => !foldersIn(id).includes(folder), to: () => (foldersIn(id).length ? focus(`take${Math.min(i, foldersIn(id).length - 1)}`) : document.querySelector('.folderhead')?.focus()) };
  ui.took = { id, folder };
  send(id, 'folders', () => api.post('close_folder', { project: id, folder }), 'Taken back.');
}

/** What holds an agent, and what doesn't, as it is on this laptop. */
export function held(id) {
  const told = seen.get(id);
  const free = page.tools.filter((one) => one.there && one.not_held).map((one) => one.label);
  const secrets = told?.secrets || [], several = secrets.length > 1;
  return [!page.tools.length ? 'ae couldn\'t check what holds an agent here yet.' : free.length ? `Each works in a folder of its own. ae can't hold ${names(free)} in there on this laptop: it's told to stay, and nothing stops it.` : 'Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.',
    told?.not_held, 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.', 'Nobody has finished an independent check of this.',
    secrets.length > 0 && `Your ${names(secrets.length > 6 ? [...secrets.slice(0, 5), `${secrets.length - 5} more`] : secrets)} ${several ? 'files never get' : 'file never gets'} into an agent's folder. So what needs ${several ? 'them' : 'it'} can't run there.`].filter(Boolean);
}

/** After the screen is drawn. */
export function settle() {
  if (!next || ui.going || !next.when()) return;
  const { to } = next; next = null; to();
}
