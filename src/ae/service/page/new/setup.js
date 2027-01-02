// Setting a project up so that agents can see its app: what the one question holds, what ae does after the yes, and the
// picture of it, or why there's none. The words are the signed-off drawing's (ticket 303). What a command or a log said
// only ever goes in as text.

import * as api from '../api.js';
import { h, when } from '../kit.js';
import * as rules from '../rules.js';
import { talk } from './now-rules.js';

const code = (words) => h('code', {}, words);
const fact = (name, ...inside) => [h('dt', {}, name), h('dd', {}, inside)];
const press = (f, run, cls, words, more = {}) => h('button', { type: 'button', class: cls, 'data-f': f, onclick: run, ...more }, words);

/** A message to the project's lead, from a button, and the chat that it's in. */
export async function tell(ctx, conversation, words) {
  const sent = await ctx.tell(() => api.post('say', { conversation, text: words, once: crypto.randomUUID() }));
  if (sent) location.hash = talk(conversation);
  return sent;
}

const files = (about) => about.page_files.split(',').map((one) => one.trim()).filter(Boolean);
const port = (about) => about.page_address.match(/:(\d+)/)?.[1] || about.page_address;

/** What would run and what goes into the browser: all that a yes covers. */
export function found(about) {
  const ready = about.page_setup || about.setup, own = about.own || [];
  return h('dl', { class: 'found' },
    about.setup && fact('Gets a copy ready', code(about.setup), h('small', {}, 'Runs with the internet, and runs the code of the packages it fetches.')),
    about.checks && fact('Checks it', code(about.checks)),
    fact('Starts the app', code(about.page_command), ' on port ', port(about)),
    ready && ready !== about.setup && fact('Gets the app ready', code(ready), h('small', {}, 'Runs with the internet, and runs the code of the packages it fetches.')),
    fact('The browser gets', files(about).map((one, i) => [i > 0 && ', ', code(one)]),
      h('small', {}, own.length > 0 && h('b', {}, `${own.join(', ')} ${own.length > 1 ? 'are' : 'is'} your own data, not in git: agents will see what's in it. `), 'Files that usually hold secrets stay out.')),
    fact('Finished work', 'goes into ', code(about.into), about.lands === 'laptop' ? ' and stays on this laptop' : ' on GitHub, as a pull request'));
}

/** What a changed start command was. What it would be is in `found`, under this. */
export const changed = (about) => h('dl', { class: 'found' },
  fact('Was', h('s', {}, code(about.was.page_command))), fact('Now', code(about.page_command)),
  about.was.page_files !== about.page_files && fact('The browser got', code(about.was.page_files)));

const seen = new Map(); // task and picture -> its address, '' if it's gone, null while it's fetched
/** The picture's address: '' if it's gone, and null while it's fetched. */
export function pictureUrl(see, draw) {
  const key = `${see.task}/${see.picture}`;
  if (!seen.has(key)) {
    seen.set(key, null);
    api.get('picture', { task: see.task, name: see.picture }).then(({ url }) => { seen.set(key, url || ''); draw(); }, () => { seen.delete(key); });
  }
  return seen.get(key);
}
export const noPicture = (url) => (url === '' ? 'The picture is gone.' : 'Fetching the picture.');
export function picture(see, draw, small = false) {
  const url = pictureUrl(see, draw);
  return url ? h('figure', { class: `shot${small ? ' small' : ''}` }, h('img', { src: url, width: see.width, height: see.height, alt: 'Picture of the app' })) : h('p', { class: 'muted' }, noPicture(url));
}

/** How far ae is: its steps, and which it's at. */
function progress(repo, yes) {
  const see = yes.outcome.see || {}, app = rules.seeing(yes) === 'going';
  const at = app ? (see.step === 'picture' ? 1 : 0) : 3;
  const steps = ['Fetching what it needs', 'Starting the app', 'Taking a picture', yes.about.checks && 'Running its checks'].filter(Boolean);
  return h('div', { class: 'did' }, h('h2', {}, `Trying it in ${repo}`),
    h('ol', { class: 'tries', 'aria-live': 'polite' }, steps.map((one, i) => h('li', { class: i < at ? 'done' : i === at ? 'now' : '' },
      h('span', { 'aria-hidden': 'true' }, i < at ? '✓' : i === at ? '◌' : '·'), one, h('span', { class: 'unseen' }, i < at ? ', done' : i === at ? ', under way' : ', to come')))),
    h('p', { class: 'muted' }, 'The first time can take a few minutes. You can leave this.'));
}

/** Why there's no picture, and what to do about it. */
export function fails(see, about) {
  const ready = about.page_setup || about.setup;
  return {
    nostart: ['It looks like a file it needs isn\'t among those sent in.',
      ['Have the lead look. It reads the message, finds what\'s missing and asks you again if the files or command change.', ['To see it yourself, run ', code(about.page_command), ' in the project\'s folder.']]],
    nodocker: ['ae runs the app in Docker so it can\'t reach your files or the internet.',
      ['Open Docker Desktop and wait until it says it\'s running.', 'Then press Try again. ae makes what it needs the first time.']],
    nofetch: ['This step needs the internet.',
      ['Check the internet connection, or a proxy or VPN that may block it.', ready && ['To see it yourself, run ', code(ready), ' in the project\'s folder.']].filter(Boolean)],
  }[see.kind] || ['', ['Have the lead look, and press Try again.']];
}

/** Said on a laptop that can't take pictures at all. */
export const CANT = {
  title: 'Agents can\'t look at screens on this laptop. ',
  what: 'ae needs Docker on a Mac for that. Planning and building go on. Each merge that changes a screen says that no agent has seen it, so try those yourself.',
  how: 'How to set it up',
  steps: ['On a Mac, install and start Docker Desktop.', 'On Windows there is no way yet. Nothing for you to do.'],
};
/** The warning with it. `again` is the button, where there's something to check. */
export const warning = (again) => h('div', { class: 'banner' },
  h('p', {}, h('b', {}, CANT.title), CANT.what),
  h('details', {}, h('summary', {}, CANT.how), h('ol', { class: 'how' }, CANT.steps.map((one) => h('li', {}, one)), again && h('li', {}, 'Then press Check again. ae does the rest.'))),
  again);

/** Why there's no picture: what it said, what to do, and the two ways on. `talk` is the chat that hears of it. */
function failure(yes, ctx, again, talk) {
  const { about, outcome } = yes, repo = about.repo, see = outcome.see, [why, how] = fails(see, about);
  return h('div', { class: 'did failed', role: 'group', 'aria-label': `Agents can't see ${repo}` },
    h('h2', {}, `! Agents can't see ${repo}'s app`), h('p', {}, h('b', {}, see.why), why && ` ${why}`),
    see.said && h('details', {}, h('summary', {}, 'What it said'), h('pre', {}, see.said.trim().split('\n').slice(-8).join('\n'))),
    h('div', {}, h('p', { class: 'muted' }, 'What to do'), h('ol', { class: 'how' }, how.map((one) => h('li', {}, one)))),
    h('p', {}, h('b', {}, 'Planning waits until a picture is taken. '), 'You can still talk to the lead.'),
    h('div', { class: 'acts' }, again('Try again', 'btn go'),
      see.kind !== 'nodocker' && press(`${yes.id}lead`, () => tell(ctx, talk, 'Please find out why the app can\'t be seen.'), 'btn', 'Have the lead fix it', { disabled: ctx.down })));
}

const tryAgain = (yes, ctx) => (words = 'Try again', cls = 'btn') =>
  press(`${yes.id}again`, () => ctx.tell(() => api.post('retry', { decision: yes.id, part: 'try' })), cls, words, { disabled: ctx.down });

const unfolded = new Set(); // the checks that passed whose picture is open

/** What stands in the chat that planning began in, for the picture that was taken again then. */
export function planning(yes, ctx) {
  const see = yes.outcome.see || {}, app = rules.seeing(yes), again = tryAgain(yes, ctx);
  if (!see.planning) return null;
  if (app === 'cant') return warning(again('Check again'));
  if (app === 'failed') return failure(yes, ctx, again, see.planning);
  if (app === 'going') return h('p', { class: 'quietline' }, 'Checking that agents can see the app.');
  const open = unfolded.has(yes.id);
  const turn = () => { if (!unfolded.delete(yes.id)) unfolded.add(yes.id); ctx.draw(); };
  return h('div', { class: 'act' },
    press(`${yes.id}seen`, turn, 'quiet', ['Checked that the app can be seen', h('span', { 'aria-hidden': 'true' }, open ? ' ▴' : ' ▾')], { 'aria-expanded': String(open) }),
    open && [picture(see, ctx.draw, true), h('p', { class: 'quietline' }, `Taken ${when(see.at)}, as planning began.`)]);
}

export const noScreen = () => h('p', { class: 'quietline' }, 'No screen in this project yet, so there is nothing to look at. ae sets that up when the first one appears.');

/** What stands where the question was, once it's answered with a yes that has an app and counts. */
export function card(yes, ctx) {
  const { about, outcome } = yes, repo = about.repo, see = outcome.see || {}, app = rules.seeing(yes), checks = rules.tried(yes);
  const again = tryAgain(yes, ctx);
  // A picture that was taken as planning began is told of there, not a second time here.
  if (see.planning && checks !== 'going' && !(app === 'passed' && checks === 'failed')) return null;
  if (app === 'going' || checks === 'going') return progress(repo, yes);
  if (app === 'cant') return warning(again('Check again'));
  if (app === 'failed') return failure(yes, ctx, again, yes.conversation);
  if (app !== 'passed') return null;
  const partly = checks === 'failed', how = outcome.try || {};
  return h('div', { class: 'did' },
    h('h2', {}, partly ? 'Agents can see it. Its checks didn\'t pass.' : `Agents can see ${repo}`),
    picture(see, ctx.draw),
    h('p', { class: 'muted' }, `Taken ${when(see.at)}, ${see.width} × ${see.height}${about.checks && !partly ? ' · checks passed' : ''}.`),
    partly && h('p', {}, code(about.checks), ': ', how.why || 'didn\'t pass.', ' The lead can see what they said.'),
    h('div', { class: 'acts' },
      partly && press(`${yes.id}fix`, () => tell(ctx, yes.conversation, 'Please look at the checks that didn\'t pass.'), 'btn go', 'Have the lead fix them', { disabled: ctx.down }),
      partly && again(),
      press(`${yes.id}not`, () => tell(ctx, yes.conversation, 'That picture isn\'t my app.'), 'underlined', 'That\'s not my app', { disabled: ctx.down })));
}
