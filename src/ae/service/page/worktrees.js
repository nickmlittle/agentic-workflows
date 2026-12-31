// The worktrees of a project, in its health: how many, how old and how big, and clearing those that can go. ae says which can:
// see `ae.service.clearing`. It looks at each again before it clears one, so what's shown here can be old.

import * as api from './api.js';
import { about, facts, sizeOf } from './health-rules.js';
import { $, button, h, spin, ui } from './kit.js';
import { many } from './rules.js';
import { sec } from './work.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

const told = new Map(); // project -> what ae said of them, or { wrong } if it couldn't
const asking = new Map(); // project -> the last time it was asked, while it's on its way
const ticked = new Map(); // project -> the ids that are ticked
const left = new Map(); // project -> the names that the owner unticked: those stay so, also in a newer list
const busy = new Map(); // project -> how many are being cleared
const came = new Map(); // project -> what came of clearing, in lines, until the panel is opened again

/** Asks ae for them, which can take a while: it asks GitHub too. Only the last answer counts. */
function ask(project) {
  const mine = api.get('worktrees', { project }).catch((error) => ({ wrong: error.message || 'ae isn\'t running.' })).then((all) => {
    if (asking.get(project) !== mine) return;
    asking.delete(project); told.set(project, all);
    ticked.set(project, new Set((all.worktrees || []).filter((one) => one.ticked && !left.get(project)?.has(one.name)).map((one) => one.id)));
    page.changed();
  });
  asking.set(project, mine);
  return mine;
}
/** After a press on a button that isn't there while ae looks. Whoever went somewhere else meanwhile stays there. */
async function askAgain(project) {
  const asked = ask(project); page.changed(); await asked;
  if (document.activeElement === document.body) $('healthy').querySelector('[data-f="treesagain"]')?.focus({ preventScroll: true });
}
/** For each time that the panel is opened. */
export function look(project) { if (busy.has(project)) return; came.delete(project); ask(project); }
/** For as long as it's open: ae may have started again meanwhile, and then what it said before counts no more. */
export function need(project) { if (!told.has(project) && !asking.has(project) && !busy.has(project)) ask(project); }
export const clear = () => { told.clear(); asking.clear(); ticked.clear(); };
export const sigOf = (project) => [told.get(project), asking.has(project), [...ticked.get(project) || []], busy.get(project), came.get(project)];

async function clearThem(project, ids) {
  busy.set(project, ids.length); came.delete(project); page.changed();
  const done = await page.tell('clear', { project, ids });
  busy.delete(project);
  if (done) {
    came.set(project, [done.gone.length > 0 && `Cleared ${done.gone.map((one) => one.name).join(', ')}.`, ...done.stuck.map((one) => `${one.name} is still there. ${one.why}`), ...done.notes].filter(Boolean));
    page.say(came.get(project).join(' '));
  }
  await askAgain(project); // also after it was refused, as then the list is an old one
}

function drawRow(one, on, off, kept) {
  const rest = h('div', { class: 'rest' }, h('p', { class: 'muted' }, facts(one)), h('p', { id: `about-${one.id}` }, one.why || about(one)));
  if (one.why) return h('li', { class: 'stays' }, h('b', {}, one.name), rest);
  const box = h('input', { type: 'checkbox', checked: on.has(one.id), disabled: off, 'data-f': `tree${one.id}`, 'aria-describedby': `about-${one.id}`, onchange: () => { if (box.checked) { on.add(one.id); kept.delete(one.name); } else { on.delete(one.id); kept.add(one.name); } page.changed(); } });
  return h('li', { class: on.has(one.id) ? '' : 'off' }, h('label', {}, box, h('span', { class: 'box', 'aria-hidden': 'true' }, on.has(one.id) ? '[x]' : '[ ]'), h('span', { class: 'what' }, h('b', {}, one.name))), rest);
}

export function draw(project) {
  const all = told.get(project), off = Boolean(ui.down), result = came.get(project), waits = busy.get(project);
  const lines = result && h('ul', { class: 'came' }, result.map((line) => h('li', {}, line)));
  if (waits) return sec('Worktrees', h('p', { class: 'muted' }, spin(), ` Clearing ${many(waits, 'worktree')}. ae looks at each again first.`));
  if (!all) return sec('Worktrees', lines, h('p', { class: 'muted' }, spin(), ' Looking at each, and asking GitHub what\'s merged. That can take a minute.'));
  if (all.wrong) return sec('Worktrees', lines, h('p', { class: 'prose' }, `They couldn't be looked at. ${all.wrong}`), button('Look again', () => askAgain(project), 'solid', { disabled: off, 'data-f': 'treesagain' }));
  const { worktrees, problems } = all, can = worktrees.filter((one) => !one.why), stay = worktrees.filter((one) => one.why), on = ticked.get(project);
  if (!left.has(project)) left.set(project, new Set());
  const kept = left.get(project);
  const size = worktrees.reduce((sum, one) => sum + one.size, 0), whole = worktrees.every((one) => one.whole);
  const again = asking.has(project) ? h('p', { class: 'muted' }, spin(), ' Looking again.') : button('Look again', () => askAgain(project), 'plain', { disabled: off, 'data-f': 'treesagain' });
  return sec('Worktrees', lines,
    h('p', { class: 'prose' }, worktrees.length ? [h('b', {}, many(worktrees.length, 'worktree')), `, ${sizeOf(size, whole)}${whole || size >= 1e6 ? ' together' : ''}. ${can.length ? `${can.length} can go.` : 'None can go now.'}`] : problems.length ? 'ae could look at none of them.' : 'There are none of this project in your projects folder.'), again,
    can.length > 0 && [h('ul', { class: 'changes trees' }, can.map((one) => drawRow(one, on, off, kept))),
      h('div', { class: 'do' }, button(on.size ? `Clear the ${on.size} ticked` : 'Nothing is ticked', () => clearThem(project, [...on]), 'solid', { disabled: off || !on.size || asking.has(project), 'data-f': 'cleartrees' })),
      h('p', { class: 'muted' }, 'Clearing deletes the folder with all that\'s in it, also what git ignores, such as what was installed. One with a commit that isn\'t on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that\'s in there first.')],
    stay.length > 0 && [h('h5', {}, 'These can\'t be cleared here'), h('ul', { class: 'changes trees' }, stay.map((one) => drawRow(one, on, off)))],
    problems.length > 0 && [h('h5', {}, 'ae couldn\'t look at these'), h('ul', { class: 'changes trees' }, problems.map((one) => h('li', { class: 'stays' }, h('b', {}, one.name), h('div', { class: 'rest' }, h('p', {}, one.why)))))]);
}
