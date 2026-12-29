// The prototypes of a project: which are in play, and the archive. ae says which is where, by the tickets and by what the
// owner moved. Opening one is up to `designs.js`, also for one from before, which only the project's git has.

import * as api from './api.js';
import { $, button, fresher, h, opens, redraw, spin, ui } from './kit.js';
import { designOf } from './design-rules.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

const told = new Map(); // project -> what ae said of them, or { wrong } if it couldn't
const asking = new Map(); // project -> the last time it was asked, while it's on its way
/** The versions from before, by their id, as if ae kept them. `before` says that it doesn't. They stay while the page is open. */
export const olds = new Map();
const late = new Map(); // project -> what's new about the one that was open when it came
const BEFORE = /^before:([^:]+):/;

/** Asks ae for them. Only the last answer counts. */
function look(project) {
  const mine = api.get('prototypes', { project }).then((all) => {
    late.delete(project);
    if (asking.get(project) !== mine) return;
    const talk = [...page.kept.conversations.values()].find((one) => one.project === project)?.id;
    for (const one of all.prototypes) for (const set of one.sets) {
      const its = { ...set, conversation: talk, why: one.why };
      if (ui.design?.set === set.id && olds.has(set.id)) late.set(project, its); else olds.set(set.id, its); // the one that's open stays as it is until it's left
    }
    told.set(project, all);
  }, (error) => { if (asking.get(project) === mine) told.set(project, { wrong: error.message || 'ae isn\'t running.', away: error instanceof api.Down || error instanceof api.Locked }); })
    .then(() => { if (asking.get(project) !== mine) return; asking.delete(project); page.changed(); });
  asking.set(project, mine);
  return mine;
}
/** ae was away. What's known of them may be old by now, or that they couldn't be read. */
export const back = () => { for (const project of [...told.keys()]) if (page.kept.projects.has(project)) look(project); else told.delete(project); };
/** For an address with one from before, which only ae's list knows. Whether ae was away just then. */
export async function find(id) {
  const project = BEFORE.exec(id)?.[1];
  if (!project || olds.has(id) || !page.kept.projects.has(project)) return false;
  await look(project);
  return Boolean(told.get(project)?.away);
}

const panelOf = (talk) => `prototypes:${talk}`, archiveOf = (project) => `archive:${project}`, nameOf = (one) => `proto:${encodeURIComponent(one.id)}`, moveOf = (one) => `move:${encodeURIComponent(one.id)}`;
const newestOf = (one) => (one.kept.length ? page.kept.design_sets.get(one.kept.at(-1)) : olds.get(one.sets.at(-1)?.id));

function drawRow(p, one, off) {
  const set = newestOf(one), project = p.project.id;
  const move = async () => {
    if (!await page.tell('shelve', { project, id: one.id, archived: !one.archived })) return;
    await look(project);
    page.say(one.archived ? `${one.name} is in play again.` : `${one.name} is in the archive.`);
    const its = $('prototypes').querySelector(`[data-f="${CSS.escape(moveOf(one))}"]`), shut = !one.archived && !ui.opened.has(archiveOf(project)); // it went into the archive, which is closed
    (shut ? $('prototypes').querySelector('summary') : its)?.focus();
  };
  return h('li', {}, h('button', { type: 'button', class: 'proto', disabled: !set || off, 'data-f': nameOf(one), onclick: () => page.goDesign({ set: set.id, key: designOf(set, '').key, list: true }) },
    h('b', {}, one.name), h('small', {}, `version ${one.version} · ${one.why}`, one.by_hand && ` · You put it ${one.archived ? 'here' : 'back in play'}`)),
  button(one.archived ? 'Back in play' : 'To the archive', move, 'plain', { disabled: off, 'data-f': moveOf(one), 'aria-label': `${one.archived ? 'Back in play' : 'To the archive'}: ${one.name}` }));
}

/** The panel. Its button is beside the project's name. */
export function drawPanel(p) {
  const press = $('protos'), box = $('prototypes'), project = p.project.id, me = panelOf(p.id), mine = [...page.kept.design_sets.values()].filter((one) => one.conversation === p.id), kept = mine.map((one) => (one.dropped ? 'x' : 'o')).join('');
  const there = mine.length > 0 || p.project.folders.some((one) => one.repository), open = there && ui.panel === me, off = Boolean(ui.down);
  press.hidden = !there; box.hidden = !open;
  if (late.has(project)) { olds.set(late.get(project).id, late.get(project)); late.delete(project); }
  if (fresher('protos', [p.id, open])) {
    press.textContent = 'prototypes'; press.setAttribute('aria-expanded', String(open));
    press.onclick = () => { ui.panel = ui.panel === me ? '' : me; if (ui.panel) look(project); page.changed(); };
  }
  if (!open) return;
  const all = told.get(project);
  if (!off && !asking.has(project) && (!all || (all.kept !== undefined && all.kept !== kept))) look(project); // a new one came meanwhile
  if (all && !asking.has(project)) all.kept = kept;
  if (!fresher('prototypes', [p.id, all, !all && asking.has(project), off, ui.opened.has(archiveOf(project))])) return;
  const close = button('Close', () => { ui.panel = ''; page.changed(); press.focus(); }, 'plain', { 'data-f': 'closeprotos' });
  const some = all?.prototypes || [], play = some.filter((one) => !one.archived), old = some.filter((one) => one.archived);
  const list = (of) => h('ul', { class: 'protos' }, of.map((one) => drawRow(p, one, off)));
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, 'Prototypes'), close),
    !all ? h('p', { class: 'muted' }, spin(), ' Looking for them, and at their tickets.')
      : all.wrong ? [h('p', { class: 'prose' }, `The list couldn't be read. ${all.wrong}`), button('Try again', () => { told.delete(project); look(project); page.changed(); }, 'solid', { disabled: off, 'data-f': 'protosagain' })]
        : [all.problem && h('p', { class: 'prose' }, all.problem),
          !some.length ? h('p', { class: 'prose' }, 'None yet. What\'s made to try shows up here, also from before: ae looks in docs/drawings and drawings in the project.')
            : [h('h4', {}, 'In play'), play.length ? list(play) : h('p', { class: 'muted' }, 'Nothing is in play. What was tried is built, or in the archive.'),
              old.length > 0 && opens(archiveOf(project), `Archive: ${old.length}`, 'Show', list(old))]]);
}

/** Where the keyboard goes after trying one that was opened from the list: to its line there. One from before is only there. */
export function backTo(set, list) {
  if (!list && !set.before) return null; // it was opened in the talk
  if (set.before && ui.view === set.conversation) { ui.panel = panelOf(set.conversation); page.changed(); }
  if (ui.panel !== panelOf(set.conversation)) return null;
  const project = page.kept.conversations.get(set.conversation)?.project, one = told.get(project)?.prototypes?.find((each) => each.kept.includes(set.id) || each.id === set.before);
  if (!one) return null;
  if (one.archived && !ui.opened.has(archiveOf(project))) { ui.opened.add(archiveOf(project)); page.changed(); }
  return $('prototypes').querySelector(`[data-f="${CSS.escape(nameOf(one))}"]`);
}
