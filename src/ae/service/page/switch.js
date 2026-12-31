// Whether work can be built in a project: the question about it in the talk, and the panel above the box that says
// how it is now. What ae sees of the project itself, such as who may be open in a terminal, is asked for each time.

import * as api from './api.js';
import * as asks from './asks.js';
import { $, button, fresher, h, marked, opens, redraw, spin, ui } from './kit.js';
import * as rules from './rules.js';
import { begunIn, fact, facts, sec, toolsThere } from './work.js';
import { long } from './work-rules.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

const seen = new Map(); // project -> what ae sees of it now
export const clear = () => { seen.clear(); };
/** Once for each time that it comes on screen. */
export function look(project, again = false) {
  if (seen.has(project) && !again) return seen.get(project);
  if (!seen.has(project)) seen.set(project, null);
  api.get('building', { project }).then((told) => { seen.set(project, told); page.changed(); }).catch(() => { if (!seen.get(project)) seen.delete(project); });
  return seen.get(project);
}
export const sigOf = (project) => [seen.get(project), toolsThere(), begunIn(project)];

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0]);
const command = (words, text) => h('div', {}, h('span', { class: 'muted' }, words), h('pre', { class: 'exact' }, text));

/** How a copy is got ready and checked, and what it means where that's little. */
function how(about) {
  return [about.setup && command('Gets a fresh copy ready:', about.setup), about.checks && command('Checks it:', about.checks),
    about.page_command && command('Starts the app, for agents to see it:', `${about.page_command}  at ${about.page_address}`),
    about.page_command && about.page_setup && command('Gets the app ready, with the internet:', about.page_setup),
    about.page_command && command('The browser gets:', about.page_files), facts(
    about.own?.length > 0 && fact('!', 'unsure', h('b', {}, 'Your own data goes in. '), `${about.own.join(', ')}: not in git, and agents will see what's in it.`),
    !about.checks && fact('?', 'unsure', h('b', {}, 'It has no checks. '), 'Only the reviewers can see that something broke, and ae can\'t. You\'re told so again before each merge.'),
    about.leaves_out && fact('?', 'unsure', h('b', {}, 'The checks leave something out. '), about.leaves_out, h('span', { class: 'muted' }, ' It stands under "Nobody checked" before each merge.')),
    about.lands === 'laptop' ? fact('-', '', h('b', {}, 'It stays on this laptop. '), `Work goes into ${about.into} here, and ae pushes nothing.`)
      : fact('-', '', h('b', {}, 'It goes to GitHub. '), `ae pushes each piece of work as you, and opens a pull request for ${about.into}.`))];
}
function holds(told) {
  const free = toolsThere().filter((one) => one.there && one.not_held);
  return sec('What holds an agent, and what doesn\'t', facts(
    fact('-', '', free.length ? `Each works in a folder of its own. ae can't hold ${names(free.map((one) => one.label))} in there on this laptop: it's told to stay, and nothing stops it.` : 'Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.'),
    told?.not_held && fact('!', 'unsure', told.not_held),
    fact('!', 'unsure', 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.'),
    fact('?', 'unsure', h('b', {}, 'Nobody has finished an independent check of this. '), 'If there\'s something sensitive in this project or on this laptop, that\'s yours to weigh.')));
}
function around(told) {
  const { secrets = [], terminal = [] } = told || {};
  return [secrets.length > 0 && fact('-', '', `Your ${names(secrets.length > 6 ? [...secrets.slice(0, 5), `${secrets.length - 5} more`] : secrets)} ${secrets.length > 1 ? 'files never get' : 'file never gets'} into an agent's folder. So what needs ${secrets.length > 1 ? 'them' : 'it'} can't run there.`),
    terminal.length > 0 && fact('!', 'unsure', h('b', {}, `${names(terminal.map((one) => one.name))} may still be open in a terminal. `), 'This page can\'t see what they do, and both could change the same thing. Let them finish or close them: type ', h('code', {}, 'ae'), ' in a terminal to go there. Their folders and branches stay as they are.')].filter(Boolean);
}
const tail = (said) => said.trim().split('\n').slice(-8).join('\n');

/** How the try of the checks went, with what can be done about it. */
function tried(yes, state) {
  const how = yes.outcome.try || {}, off = Boolean(ui.down);
  if (state === 'going') return h('p', { class: 'prose' }, spin(), ` ae tries that once now${how.step === 'setup' ? ', and is getting a copy ready' : how.step === 'checks' ? ', and is running the checks' : ''}. Nothing new is begun before it's over.`);
  if (state === 'passed') return how.state && h('p', { class: 'muted' }, `ae tried that once, and it passed${how.seconds ? ` in ${long(how.seconds)}` : ''}.`);
  return [h('p', { class: 'prose' }, `ae tried that once, before anything was changed, and it didn't pass. ${how.why || ''}`), how.said?.trim() && h('pre', { class: 'exact' }, tail(how.said)),
    state === 'anyway' ? h('p', { class: 'muted' }, 'You said to use it as it is. Work can fail on this too.') : h('p', { class: 'muted' }, 'Nothing new is begun until this is settled. The lead knows, and can find out why.'),
    h('div', { class: 'do' }, button('Try it again', () => page.tell('retry', { decision: yes.id, part: 'try' }), 'solid', { disabled: off, 'data-f': `${yes.id}again` }), state === 'failed' && button('Use it as it is', () => page.tell('anyway', { decision: yes.id }), 'solid', { disabled: off, 'data-f': `${yes.id}anyway` }))];
}

/** The question, and what became of it. */
export function draw(it) {
  const { decision } = it, { about } = decision;
  if (decision.state === 'withdrawn') return marked('-', '', opens(it.id, `Not answered: ${decision.question}`, 'Show', h('div', { class: 'did' }, how(about), h('p', { class: 'muted' }, decision.why))));
  if (decision.state === 'open') {
    const told = look(decision.project), more = around(told), off = Boolean(ui.down);
    const on = rules.switched(page.kept.decisions.values(), decision.project).some((one) => one.about.repo === about.repo);
    const begun = begunIn(decision.project), waits = about.lands === 'laptop' && begun.includes('github');
    return h('div', { class: 'ask asks', role: 'group', 'aria-label': decision.question }, marked('●', 'you', h('h3', {}, decision.question), h('div', { class: 'body' },
      h('p', { class: 'prose' }, on ? 'It\'s for what\'s proposed from now on. Work that has begun keeps what you approved.' : 'Agents then build here what you approve, a few at once over all your projects. It\'s merged by itself once its reviews are done, nothing that must be fixed is open and the checks pass. Otherwise you\'re asked.'),
      sec('How it\'s done here', how(about)), !on && holds(told), more.length > 0 && sec('In this project now', facts(more)),
      h('p', { class: 'prose' }, about.setup || about.checks ? 'After a yes, ae tries this once in a folder of its own. Nothing new is begun before it has passed.' : 'There\'s nothing to try first.', !on && begun.length > 0 && ' Work that had begun here goes on at once, as you approved it. If you had said yes to a merge, that happens too.', waits && ' What you agreed for GitHub waits, until the lead proposes it again for this laptop.'),
      asks.answers(decision.id, decision.options.map((one) => ({ id: one.id, words: one.label, detail: one.detail, off, then: () => page.answer(decision, [one.id]) })), { about: [about, on], box: Boolean(ui.view) }),
      h('p', { class: 'muted' }, on ? 'Or tell the lead what should be different.' : 'It\'s for this project only, and you can switch it off again at the top. Or tell the lead what should be different.'))));
  }
  const yes = decision.choices[0] === 'yes', counts = yes && rules.switched(page.kept.decisions.values(), decision.project).some((one) => one.id === decision.id), state = rules.tried(decision);
  if (!yes) return marked('-', '', opens(it.id, `${decision.question} ${rules.answered(decision)}`, 'Show', h('div', { class: 'did' }, how(about))));
  if (!counts) return marked('-', '', opens(it.id, `You switched work on in ${about.repo}. That doesn't count any more`, 'Show', h('div', { class: 'did' }, how(about))));
  if (state === 'passed' || state === 'anyway') return marked(state === 'passed' && about.checks ? '✓' : '-', '', opens(it.id, `Work is on in ${about.repo}${state === 'anyway' ? ', with checks that didn\'t pass' : about.checks ? ', and its checks passed' : ', without checks'}`, 'Show', h('div', { class: 'did' }, how(about), tried(decision, state))));
  return h('div', { class: 'ask' }, marked(state === 'going' ? spin() : '!', state === 'going' ? '' : 'bad', h('h3', {}, state === 'going' ? `Trying ${about.repo} once` : `Nothing new can begin in ${about.repo} yet`), h('div', { class: 'body' }, tried(decision, state))));
}

/* The panel. Its button is beside the project's name */
export function drawPanel(p) {
  const press = $('switch'), box = $('building'), there = p.project.folders.some((one) => one.repository);
  const on = rules.switched(page.kept.decisions.values(), p.project.id), bad = on.some((one) => rules.tried(one) === 'failed'), open = there && ui.panel === p.id;
  press.hidden = !there; box.hidden = !open;
  if (fresher('switch', [p.id, on.length, bad, open])) {
    press.textContent = bad ? 'work: stuck' : on.length ? 'work: on' : 'work: off';
    press.className = bad ? 'bad' : ''; press.setAttribute('aria-expanded', String(open));
    press.onclick = () => { ui.panel = ui.panel === p.id ? '' : p.id; if (ui.panel) look(p.project.id, true); page.changed(); };
  }
  if (!open) return;
  const told = look(p.project.id), more = around(told), off = Boolean(ui.down), asked = p.list.some((it) => it.decision?.kind === 'switch' && it.decision.state === 'open');
  if (!fresher('building', [p.id, on, told, toolsThere(), off, asked, [...ui.opened]])) return;
  const close = button('Close', () => { ui.panel = ''; page.changed(); press.focus(); }, 'plain', { 'data-f': 'closepanel' });
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, on.length ? `Work is on in ${p.name}` : `Work is off in ${p.name}`), close),
    on.length ? on.map((one) => h('section', { class: 'sec' }, on.length > 1 && h('h4', {}, one.about.repo), how(one.about), tried(one, rules.tried(one))))
      : h('p', { class: 'prose' }, asked ? 'The lead has asked you above. Nothing is built here before you say yes.' : 'You can talk to the lead, and nothing is built here. To have that, the lead looks up how the project is checked, and then asks you.'),
    more.length > 0 && sec('In this project now', facts(more)), holds(told),
    h('div', { class: 'do' }, on.length ? button('Switch it off', () => page.tell('switch_off', { project: p.project.id }), 'solid', { disabled: off, 'data-f': 'switchoff' })
      : !asked && button('Have the lead ask me', async () => { if (await page.send('I\'d like to have work built in this project. Look up how it\'s got ready and checked, and ask me to switch it on.')) { ui.panel = ''; page.changed(); } }, 'solid', { disabled: off, 'data-f': 'askswitch' })),
    on.length > 0 && h('p', { class: 'muted' }, 'Then whoever is at work here is stopped, and nothing more is built or merged. Folders, branches and what was agreed all stay, and it can go on once it\'s on again.'));
}
