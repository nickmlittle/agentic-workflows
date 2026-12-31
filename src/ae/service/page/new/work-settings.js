// A project's work and the folders its lead may read, on Settings: switching work off, which is asked twice, and taking
// a folder back. ae does both at once. What it sees of the project, such as who may be open in a terminal, is read
// each time the project is opened.

import * as api from '../api.js';
import { button, h, homeless, say } from '../kit.js';
import { opened, switched } from '../rules.js';
import { chevron } from './moves.js';
import * as setup from './setup.js';

const ASK = 'I\'d like to have work built in this project. Look up how it\'s got ready and checked, and ask me to switch it on.';

const seen = new Map(); // project -> what ae sees of it now
let page; // what `settings.js` gives
let asking = '', going = false; // the project that's being asked about, and whether something is on its way to ae
let took = null; // the folder that was taken back last, and in which project
let failed = null; // what ae couldn't do last, in which project's group, and why
let holds = false; // what holds an agent is shown
let next = null; // where the keyboard goes once what it's waiting for is drawn

export const begin = (given) => { page = given; };
/** As a project's settings are opened. */
export function look(project) {
  asking = ''; took = failed = next = null;
  api.get('building', { project }).then((told) => { seen.set(project, told); page.draw(); }).catch(() => {});
}

const onIn = (id) => switched(page.kept.decisions.values(), id);
const foldersIn = (id) => opened(page.kept.decisions.values(), id).map((one) => one.about.opens);
/** How many pieces of work have an agent at work, going by the builders' own talks. */
function atWork(id) {
  const open = [...page.kept.sessions.values()].filter((one) => ['starting', 'working'].includes(one.state));
  const tasks = open.map((one) => page.kept.tasks.get(page.kept.attempts.get(page.kept.conversations.get(one.conversation)?.attempt)?.task));
  return new Set(tasks.filter((task) => task?.project === id).map((task) => task.id)).size;
}

export const sigOf = (id) => [onIn(id).map((one) => one.id), foldersIn(id), seen.get(id), atWork(id), asking, took, failed, going, holds, page.tools];
/** Escape shuts the question, if one is open. */
export function shut() {
  if (!asking) return false;
  asking = ''; redrawn('workoff');
  return true;
}

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0]);
const press = (f, run, words, more = {}) => button(words, run, 'btn', { 'data-f': f, ...more });
const focus = (f) => document.querySelector(`[data-f="${f}"]`)?.focus();
const redrawn = (f) => { page.draw(); focus(f); };

async function send(id, part, doing, said) {
  going = true; failed = null; page.draw();
  let why = '';
  const sent = await page.tell(() => doing().catch((error) => { why = error instanceof api.Down ? 'ae isn\'t running.' : error.message; throw error; }));
  going = false;
  if (sent) say(said); else { next = null; took = null; failed = { id, part, why }; }
  page.draw();
}
const trouble = (id, part, words) => failed?.id === id && failed.part === part && h('p', { class: 'bad', role: 'alert' }, `${words} ${failed.why}`);

/** What holds an agent, and what doesn't, as it is on this laptop. */
function held(told) {
  const free = page.tools.filter((one) => one.there && one.not_held).map((one) => one.label);
  const secrets = told?.secrets || [], several = secrets.length > 1;
  return [!page.tools.length ? 'ae couldn\'t check what holds an agent here yet.' : free.length ? `Each works in a folder of its own. ae can't hold ${names(free)} in there on this laptop: it's told to stay, and nothing stops it.` : 'Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.',
    told?.not_held, 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.', 'Nobody has finished an independent check of this.',
    secrets.length > 0 && `Your ${names(secrets.length > 6 ? [...secrets.slice(0, 5), `${secrets.length - 5} more`] : secrets)} ${several ? 'files never get' : 'file never gets'} into an agent's folder. So what needs ${several ? 'them' : 'it'} can't run there.`].filter(Boolean);
}

/** `ask` is the talk in which the lead can be asked, and `asked` whether it already has a question open. */
export function work(id, name, { ask, asked, group, hint }) {
  const on = onIn(id).length > 0, told = seen.get(id), terminal = (told?.terminal || []).map((one) => one.name), one = terminal.length === 1;
  const off = page.down || going, at = atWork(id);
  const open = () => { asking = id; redrawn('nevermind'); };
  const sure = () => h('div', { class: 'sure2', role: 'group', 'aria-label': 'Switch work off?' },
    h('p', {}, h('b', {}, `Switch work off in ${name}? `), at > 0 && `${at === 1 ? 'The builder that\'s at work is' : `The ${at} at work are`} stopped. `, 'Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it\'s on again.'),
    h('div', { class: 'acts' }, press('nevermind', () => { asking = ''; redrawn('workoff'); }, 'Never mind'),
      press('workoffsure', () => { next = { id, when: () => !onIn(id).length, to: () => focus('asklead') }; asking = ''; send(id, 'work', () => api.post('switch_off', { project: id }), 'Work is off.'); }, 'Switch it off', { disabled: off })));
  return group('Work',
    on ? [h('p', {}, h('b', {}, 'Work is on. '), 'Agents build here what you approve.'), asking === id ? sure() : press('workoff', open, 'Switch work off', { disabled: off }),
      trouble(id, 'work', 'Not switched off.'),
      terminal.length > 0 && hint(`${names(terminal)} may still be open in a terminal. ae can't see what ${one ? 'it does' : 'they do'} there, or stop ${one ? 'it' : 'them'}: let ${one ? 'it' : 'them'} finish, or close ${one ? 'it' : 'them'}.`)]
      : [h('p', {}, h('b', {}, 'Work is off. '), 'You can talk to the lead, and nothing is built here.'),
        !asked && press('asklead', () => setup.tell({ tell: page.tell }, ask, ASK), 'Have the lead ask me', { disabled: off || !ask })],
    h('div', { class: 'act' }, h('button', { type: 'button', class: 'quiet', 'data-f': 'holds', 'aria-expanded': String(holds), onclick: () => { holds = !holds; page.draw(); } }, 'What holds an agent, and what doesn\'t', chevron(holds, 0)),
      holds && h('ul', { class: 'holds' }, held(told).map((words) => h('li', {}, words)))));
}

export function folders(id, { group, hint }) {
  const list = foldersIn(id);
  const back = (folder, i) => () => {
    next = { id, when: () => !foldersIn(id).includes(folder), to: () => (foldersIn(id).length ? focus(`take${Math.min(i, foldersIn(id).length - 1)}`) : document.querySelector('.folderhead')?.focus()) };
    took = { id, folder };
    send(id, 'folders', () => api.post('close_folder', { project: id, folder }), 'Taken back.');
  };
  return group('Folders the lead may read',
    list.length ? [hint('Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut.'),
      h('ul', { class: 'folders' }, list.map((folder, i) => h('li', {}, h('code', {}, homeless(folder)), press(`take${i}`, back(folder, i), 'Take it back', { disabled: page.down || going }))))]
      : hint('None. When the lead asks to read a folder outside the project, and you allow it for good, it\'s listed here.'),
    trouble(id, 'folders', 'Not taken back.'),
    took?.id === id && !list.includes(took.folder) && h('p', { class: 'quietline folderhead', tabindex: '-1', role: 'status' }, 'Taken back. The lead asks again from its next look on. What it has read stays in its conversation.'));
}

/** After the form is drawn. */
export function settle() {
  if (!next || going || !next.when()) return;
  const { to } = next; next = null; to();
}
