// What was decided without the owner, one thing at a time: to keep, to undo or to talk about. Text from agents only ever
// goes in as text.

import * as api from '../api.js';
import { h } from '../kit.js';
import * as says from './now-rules.js';

// Of this visit, for the words at the end. ae holds what was kept and undone.
const looked = { kept: 0, undone: 0 };
let shown = null; // the one on the screen, and since when

/** Call when the screen is left. */
export function leave() { looked.kept = looked.undone = 0; shown = null; }

export function screen({ now, kept, tell, down }) {
  const left = now.decided, one = left[0];
  if (one && shown?.id !== one.id) shown = { id: one.id, since: Date.now() };
  // A second press of the last one's button mustn't count for this one, and neither must a held key.
  const meant = () => !down && says.settled(shown.since, Date.now());
  const again = (e) => { if (e.repeat && (e.key === 'Enter' || e.key === ' ')) e.preventDefault(); };
  const look = (items, how) => () => {
    if (!meant()) return;
    shown.since = Date.now();
    tell(async () => {
      for (const it of items) {
        await api.post('look_over', { decided: it.id, how });
        looked[how] += 1;
      }
    });
  };
  const button = (f, cls, words, run) => h('button', { type: 'button', class: cls, 'data-f': f, disabled: down, onkeydown: again, onclick: run }, words);
  const top = h('header', {},
    h('a', { class: 'back', href: '#now', 'data-f': 'back', 'aria-label': 'Back to Now' }, '‹'),
    h('h1', {}, 'Decided without you'),
    one && h('span', { class: 'quiet' }, `${left.length} left`));
  if (!one) {
    const done = looked.kept + looked.undone;
    return [top, h('section', { class: 'did' },
      h('h2', {}, done ? 'That was all of it' : 'Nothing to look over'),
      done > 0 && h('p', {}, `${looked.kept} kept, ${looked.undone} undone.`),
      looked.undone > 0 && h('p', { class: 'muted' }, 'The lead was asked to undo them, in the chat of each.'),
      h('div', { class: 'acts' }, h('a', { class: 'btn', href: '#now', 'data-f': 'home' }, 'Back to Now')))];
  }
  return [top, h('section', { class: 'did' },
    h('p', { class: 'muted' }, kept.projects.get(one.project)?.name || ''),
    h('h2', {}, one.what),
    h('dl', {},
      h('dt', {}, 'Why'), h('dd', {}, one.why),
      one.changed && [h('dt', {}, 'What it changed'), h('dd', {}, one.changed)],
      h('dt', {}, 'To undo it'), h('dd', {}, one.back)),
    h('div', { class: 'acts' },
      button(`keep:${one.id}`, 'btn yes', 'Keep', look([one], 'kept')),
      one.undo && button(`undo:${one.id}`, 'btn', 'Undo', look([one], 'undone')),
      one.chat && h('a', { class: 'btn', href: says.talk(one.chat), 'data-f': `talk:${one.id}` }, 'Talk about it')),
    h('p', { class: 'muted' }, one.undo ? 'Undo asks the lead to, and deletes nothing itself.'
      : 'ae doesn\'t offer Undo here, as work or data could be lost.'),
    left.length > 1 && h('div', {}, button('keepAll', 'underlined', `Keep all ${left.length}`, look(left, 'kept'))))];
}
