// "Let her rip": whether it's on in a project, what that means, and the one press that turns it on or off.

import { $, button, fresher, h, marked, opens, redraw, ui } from './kit.js';
import * as rules from './rules.js';
import * as switches from './switch.js';
import { fact, facts, sec } from './work.js';
import { refusedIn } from './work-rules.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

/** What the lead may do then. `told` is what ae sees now, such as whether it has a sandbox for a lead's commands. */
const looks = (told) => (!told ? 'It reads files, opens web pages and searches without asking you.' : told.lead_held ? 'It reads files, opens web pages, searches and runs commands without asking you. Its commands run in ae\'s sandbox: they can read and use the network, and change nothing of yours.' : 'It reads files, opens web pages and searches without asking you, and runs commands that surely only look. ae can\'t hold its other commands here, so it refuses those.');

/** What nobody was asked about since it was last turned on: a line for the lead and for each piece of work. */
const drawRefused = (all) => sec('What was refused since you let her rip', all.map((one) => marked('-', '', opens(`refused-${one.id}`, refusedIn(one), 'Show',
  [one.count > one.steps.length && h('p', { class: 'muted' }, `The last ${one.steps.length} of them:`), facts(one.steps.map((step) => fact('-', '', h('pre', { class: 'exact' }, step.about), h('span', { class: 'muted' }, step.why))))]))));

/** At the top of every screen: in which projects it's on. */
export const inWords = (all) => { const on = all.filter((p) => rules.ripping(page.kept.decisions.values(), p.project.id)); return on.length ? `, let her rip: on in ${on.length > 2 ? on.length : on.map((p) => p.name).join(' and ')}` : ''; };

/** The panel. Its button is beside "work: on", in every project and all the time. */
export function drawPanel(p) {
  const press = $('rips'), box = $('ripping'), on = rules.ripping(page.kept.decisions.values(), p.project.id), me = `rips:${p.id}`, open = ui.panel === me, off = Boolean(ui.down);
  press.hidden = false; box.hidden = !open;
  if (fresher('rips', [p.id, Boolean(on), open])) {
    press.replaceChildren(h('span', {}, 'let her '), `rip: ${on ? 'on' : 'off'}`);
    press.className = on ? 'on' : ''; press.setAttribute('aria-expanded', String(open));
    press.setAttribute('aria-label', `let her rip: ${on ? 'on' : 'off'}`);  // on a phone it shows less
    press.onclick = () => { ui.panel = ui.panel === me ? '' : me; if (ui.panel) switches.look(p.project.id, true); page.changed(); };
  }
  if (!open) return;
  const told = switches.look(p.project.id);
  if (!fresher('ripping', [p.id, on?.id, told?.lead_held, told?.refused, off, [...ui.opened]])) return;
  const close = button('Close', () => { ui.panel = ''; page.changed(); press.focus(); }, 'plain', { 'data-f': 'closerips' });
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, on ? `She rips in ${p.name}` : `Let her rip in ${p.name}?`), close),
    h('p', { class: 'prose' }, on ? 'You turned this on, so nearly everything goes on without asking you.' : 'For a project that only you use. Nearly everything then goes on without asking you.'),
    told?.refused?.length > 0 && drawRefused(told.refused),
    sec(on ? 'What goes by itself' : 'What goes by itself then', facts(
      fact('-', '', h('b', {}, 'The lead looks around. '), looks(told)),
      fact('-', '', h('b', {}, 'No command is a question. '), 'What can\'t go by itself is refused, and the agent goes on with the rest. You see here what that was, but not of a helper\'s own steps.'),
      fact('-', '', h('b', {}, 'Builders run the project\'s own tests, '), 'also where no sandbox holds them, as with Claude Code on Windows. Nothing there keeps a test from changing files outside the project.'),
      fact('-', '', h('b', {}, 'Your yes in the conversation is enough. '), 'The lead then makes the tickets and starts the work, without a press. It says what it started, and one press there stops it. ae can\'t tell whether your words were a yes. That\'s up to the lead.'),
      fact('-', '', h('b', {}, 'The lead writes the project\'s notes. '), 'Only that one file, and ae keeps each version before.'),
      fact('-', '', h('b', {}, 'Builders and reviewers use the network. '), 'What they and the lead read can be sent out, and goes to the company of their AI tool.'),
      fact('-', '', h('b', {}, 'Work that you agreed to is merged. '), 'Only once its reviews are done, nothing that must be fixed is open, and the checks passed on exactly that commit. Otherwise you\'re asked.'))),
    sec('What stays', facts(
      fact('✓', '', 'Only what you agreed to begins. How work is set up here, and whether it may leave this laptop, still takes your press.'),
      fact('✓', '', 'Files that usually hold secrets stay shut, by their names. Not all in your other projects do: a builder can read one there such as key.pem.'),
      fact('✓', '', 'Apart from those notes, nobody may change or delete anything outside the project, or force push.'),
      fact('✓', '', 'Nothing is merged by itself while main is broken.'))),
    h('div', { class: 'do' }, button(on ? 'Turn it off' : 'Let her rip', () => page.tell('let_rip', { project: p.project.id, on: !on, seen: rules.lastPress(page.kept.decisions.values(), p.project.id) }), 'solid', { disabled: off, 'data-f': 'letrip' })),
    h('p', { class: 'muted' }, on ? 'That counts from the next step on, also for a merge that hasn\'t begun. An agent that\'s at work keeps the network until its step is over.' : 'It\'s for this project only, and stays on until you turn it off here. Nobody else can turn it on. A merge that you\'re asked about already still waits for you.'));
}
