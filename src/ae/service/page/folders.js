// The folders outside a project that its lead may read in, as the owner opened them, and how each is taken back.

import { $, button, fresher, h, redraw, ui } from './kit.js';
import * as rules from './rules.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; };

/** The panel. Its button is beside the project's name, for as long as there's one. */
export function drawPanel(p) {
  const press = $('reads'), box = $('folders'), on = rules.opened(page.kept.decisions.values(), p.project.id), me = `reads:${p.id}`;
  if (!on.length && ui.panel === me) ui.panel = '';
  const open = ui.panel === me, off = Boolean(ui.down);
  press.hidden = !on.length; box.hidden = !open;
  if (fresher('reads', [p.id, on.length, open])) {
    press.replaceChildren(`reads: ${on.length}`, h('span', {}, ` folder${on.length === 1 ? '' : 's'}`));
    press.setAttribute('aria-expanded', String(open));
    press.setAttribute('aria-label', `reads: ${on.length} folder${on.length === 1 ? '' : 's'} outside the project`);  // on a phone it shows less
    press.onclick = () => { ui.panel = ui.panel === me ? '' : me; page.changed(); };
  }
  if (!open || !fresher('folders', [p.id, on.map((one) => one.id), off])) return;
  const close = button('Close', () => { ui.panel = ''; page.changed(); press.focus(); }, 'plain', { 'data-f': 'closefolders' });
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, 'Folders the lead may read in'), close),
    h('p', { class: 'prose' }, `You opened ${on.length === 1 ? 'this one' : 'these'} for the lead of ${p.name}. It reads there without asking you, and what it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys, by their names, stay shut then. ae asks you about whatever else it wants to do there, or refuses it. It can't change anything there without your yes.`),
    h('ul', { class: 'opened' }, on.map((one, i) => h('li', {}, h('code', {}, page.homeless(one.about.opens)), button('Take it back', async () => { await page.tell('close_folder', { project: p.project.id, folder: one.about.opens }); page.say('Taken back. The lead asks again before it reads there.'); (on.length > 1 && ui.panel === me ? box.querySelector('button') : $('say')).focus(); }, 'solid', { disabled: off, 'data-f': `close${i}` })))),
    h('p', { class: 'muted' }, 'Then the lead asks again, from its next look on. What it has read already stays in this conversation.'));
}
