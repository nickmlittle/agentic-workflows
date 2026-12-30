// What was decided without the owner, one thing at a time: to keep, to undo or to talk about. Text from agents only ever
// goes in as text.

import * as api from '../api.js';
import { draft, drafts, h } from '../kit.js';
import * as says from './now-rules.js';

// Of this visit, for the words at the end and the way back. ae holds what was kept and undone.
const looked = { kept: 0, undone: 0 };
const trail = []; // the ids that were kept, the latest last
let wanted = ''; // the one that they went back to
let shown = null; // the one on the screen, and since when

/** Call when the screen is left. */
export function leave() { looked.kept = looked.undone = trail.length = 0; wanted = ''; shown = null; }

export function screen({ now, kept, tell, down, start }) {
  const left = now.decided, one = left.find((d) => d.id === wanted) || left[0];
  if (one && shown?.id !== one.id) shown = { id: one.id, since: Date.now() };
  // A second press of the last one's button mustn't count for this one, and neither must a held key.
  const meant = () => !down && (!shown || says.settled(shown.since, Date.now()));
  const again = (e) => { if (e.repeat && (e.key === 'Enter' || e.key === ' ')) e.preventDefault(); };
  const press = (run) => () => {
    if (!meant()) return;
    if (shown) shown.since = Date.now();
    tell(run);
  };
  const look = (items, how) => press(async () => {
    for (const it of items) {
      await api.post('look_over', { decided: it.id, how });
      looked[how] += 1;
      if (how === 'kept') trail.push(it.id);
    }
  });
  const goBack = press(async () => {
    const id = trail[trail.length - 1];
    await api.post('look_over', { decided: id, how: 'again' });
    trail.pop();
    looked.kept -= 1;
    wanted = id;
  });
  const button = (f, cls, words, run) => h('button', { type: 'button', class: cls, 'data-f': f, disabled: down, onkeydown: again, onclick: run }, words);
  const back = trail.length > 0 && button('oneBack', 'underlined', 'Back to the one before', goBack);
  const top = h('header', { class: 'looked' },
    h('a', { class: 'back', href: '#now', 'data-f': 'back', 'aria-label': 'Back to Now' }, '‹'),
    h('h1', {}, 'Decided without you'),
    one && h('span', { class: 'quiet' }, `${left.length} left`));
  if (!one) {
    const done = looked.kept + looked.undone;
    return [top, h('section', { class: 'did' },
      h('h2', {}, done ? 'That was all of it' : 'Nothing to look over'),
      done > 0 && h('p', {}, `${looked.kept} kept, ${looked.undone} undone.`),
      h('div', { class: 'acts' }, h('a', { class: 'btn', href: '#now', 'data-f': 'home' }, 'Back to Now')),
      back && h('div', {}, back))];
  }
  const change = says.preview(now, one);
  // One whose Undo didn't finish is only kept by its own button.
  const settled = left.filter((d) => !d.undoing);
  return [top, h('section', { class: 'did' },
    h('p', { class: 'muted' }, kept.projects.get(one.project)?.name || ''),
    h('h2', {}, one.what),
    h('dl', {},
      h('dt', {}, 'Why'), h('dd', {}, one.why),
      h('dt', {}, 'What it changed'), h('dd', {}, one.changed || 'ae didn\'t note this.'),
      h('dt', {}, 'To undo it'), h('dd', {}, one.back)),
    change && h('div', { class: 'change' },
      h('p', { class: 'quiet' }, `Next in ${change.title}`),
      h('ol', {}, change.tickets.map((t) => h('li', { class: t.added ? 'added' : '' }, t.title, t.added && h('em', {}, 'added'))))),
    h('div', { class: 'acts' },
      button(`keep:${one.id}`, 'btn yes', 'Keep', look([one], 'kept')),
      one.undo && button(`undo:${one.id}`, 'btn', 'Undo', look([one], 'undone')),
      one.chat ? h('a', {
        class: 'btn', href: says.talk(one.chat), 'data-f': `talk:${one.id}`,
        onclick: () => draft(one.chat, says.aboutDecided(one.what, drafts[one.chat])),
      }, 'Talk about it')
        // With no chat to take it to, one is started: in its stream, or else in no stream.
        : button(`talk:${one.id}`, 'btn', 'Talk about it', () => {
          if (!meant()) return;
          if (shown) shown.since = Date.now();
          start(one.project, now.opens[one.stream] ? one.stream : undefined, { words: says.aboutDecided(one.what) });
        })),
    one.undoing && h('p', {}, `Undo didn't finish, so work on this ticket waits. ${one.undo ? 'Press Undo again, or Keep.' : 'Keep lets it go on.'}`),
    h('p', { class: 'muted' }, one.undo ? 'Nothing is deleted: a dropped ticket keeps its text.'
      : 'ae can\'t undo this one safely by itself. Talk about it to change it.'),
    (settled.length > 1 || back) && h('div', { class: 'acts' },
      settled.length > 1 && button('keepAll', 'underlined', `Keep all ${settled.length}`, look(settled, 'kept')), back))];
}
