// The row of counts under a builder's steps, and what each opens beside the talk: the findings, the changed files,
// ae's tests and the builder's report. What it says comes from `built-rules.js`. Whatever an agent wrote goes in as text.

import * as api from '../api.js';
import { h, homeless, prose } from '../kit.js';
import { drawLooks } from '../looked.js';
import { which } from '../rules.js';
import * as work from '../work-rules.js';
import * as says from './built-rules.js';
import { tryIt } from './design.js';
import { chevron, working } from './moves.js';

const NAMES = { found: 'Findings', files: 'Changed files', tests: 'Tests', report: 'The builder\'s report' };
const MARKS = { done: 'M2 6.5l2.6 2.6L10 3.5', kept: 'M2.5 6h7', todo: 'M6 2.2a3.8 3.8 0 1 0 .01 0z', bad: 'M6 2v5M6 9.6v.01', none: 'M6 6h.01' };
const SAID = { done: 'Done: ', kept: 'Left: ', todo: 'Not done: ', none: '' };
const open = new Set(); // what's unfolded
const SIGNS = { plus: '+', minus: '-', '': ' ', jump: '' }; // added and removed aren't told by colour alone

const had = new Map(); // task -> what's different in its files, and after how much work that was asked

/** What's different in the work's files, asked again once something was done on it. Null until it's known. */
export function filesOf(one, entries, down, then) {
  const task = one.task.id, last = one.attempts.at(-1);
  const sig = [one.attempts.length, last?.state, one.evidence.length, one.task.rev, one.task.state,
    entries.filter((each) => each.kind === 'activity' && each.state !== 'going').length].join(' ');
  let its = had.get(task);
  if (!down && its?.sig !== sig) {
    const next = its = { sig, told: its?.told || null };
    had.set(task, next);
    api.get('files', { task }).then((told) => { next.told = told; then(); }, (error) => {
      if (error instanceof api.Down || error instanceof api.Locked) had.delete(task);
      else { next.told = { files: [], problem: error.message }; then(); }
    });
  }
  return its?.told || null;
}
export const forget = () => had.clear();
/** Has them asked again the next time. What was known shows until then. */
export const stale = (task) => { const its = had.get(task); if (its) its.sig = ''; };
/** Folds everything again, as what's shown is of other work. */
export const shut = () => open.clear();

function mark(kind) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 12 12');
  svg.setAttribute('class', `tickmark ${kind}`);
  svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', MARKS[kind]);
  svg.append(path);
  return svg;
}
const unseen = (words) => words && h('span', { class: 'unseen' }, words);
const bar = (part) => Object.assign(h('i'), { style: `width:${Math.round(part * 100)}%` });

/** The row. `shown` is which of them is open, and `pick` opens or shuts one. */
export function row(one, files, { narrow, down, shown, pick }) {
  const list = says.counts(one, files, { narrow, down, now: Date.now() });
  return list.length > 0 && h('div', { class: 'counts', role: 'group', 'aria-label': 'This work so far' }, list.map((each) => h('button', {
    type: 'button', class: 'count', 'data-f': `count:${each.id}`, 'aria-expanded': String(shown === each.id), onclick: () => pick(shown === each.id ? '' : each.id),
  },
  each.mark === 'working' ? working() : each.mark && mark(each.mark),
  h('span', { class: each.mark === 'bad' ? 'bad' : '' }, each.words),
  each.mark === 'working' && each.bar !== null && h('span', { class: 'minibar', 'aria-hidden': 'true' }, bar(each.bar)),
  chevron(shown === each.id))));
}

/** A line that opens what's behind it, and stays open when it's drawn again. `draw` draws it again. */
export function fold(key, head, words, draw, ...inside) {
  return h('div', { class: 'fold' },
    h('button', { type: 'button', 'data-f': key, 'aria-expanded': String(open.has(key)), onclick: () => { if (!open.delete(key)) open.add(key); draw(); } },
      h('span', { class: 'fname' }, head), h('span', { class: 'open' }, words, chevron(open.has(key)))),
    open.has(key) && h('div', { class: 'inside' }, inside));
}

/** The files that are different, each of which opens its changes. */
export function fileList(key, told, draw) {
  if (told?.problem) return h('p', { class: 'muted' }, told.problem);
  if (!told?.files) return h('p', { class: 'muted' }, working(), ' Looking at what changed.');
  if (!told.files.length) return h('p', { class: 'muted' }, 'No file is different.');
  return h('ul', { class: 'filelist' }, told.files.map((f) => h('li', {}, fold(`${key}${f.path}`,
    [h('code', {}, f.path), ' ', h('span', { class: 'muted' }, f.how === 'deleted' ? `deleted, −${f.removed}` : f.binary ? '' : `+${f.added} −${f.removed}`)], 'Changes', draw,
    f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.')
      : [h('pre', { class: 'diff' }, work.diffOf(f.text || '').map((each) => h('span', { class: each.k }, `${SIGNS[each.k] ?? ''}${each.text}\n`))), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')]))),
  told.more > 0 && h('li', { class: 'muted' }, `And ${told.more} more, too many to show here.`));
}

function findings(one, down, draw) {
  const its = says.found(one, { down }), list = its.todo ? its.own : its.list, notes = its.list.length - its.own.length;
  return [
    h('h2', {}, its.todo ? `What it has to fix: the builder says that ${its.done} of ${its.own.length} ${its.done === 1 ? 'is' : 'are'} done` : 'What came of each finding'),
    h('ul', { class: 'found2' }, list.map((f) => {
      const [head, rest] = work.halves(f.text), came = says.came(one, f, its.todo), [word, weight] = work.weightOf(f.weight);
      return h('li', {}, h('span', { class: `weight ${weight}` }, word), mark(came.how), unseen(SAID[came.how]), h('div', {}, h('b', {}, head),
        came.words && h('p', { class: 'came2' }, came.words),
        rest || f.fix ? fold(`why:${f.id}`, h('code', {}, f.place), 'Why it matters', draw, rest && h('p', {}, rest), f.fix && h('p', {}, `What the reviewer would do: ${f.fix}`))
          : h('p', {}, h('code', {}, f.place))));
    })),
    its.todo && notes === 1 && h('p', { class: 'muted' }, 'The observation isn\'t for fixing. It\'s at the review.'),
    its.todo && notes > 1 && h('p', { class: 'muted' }, `The ${notes} observations aren't for fixing. They're at the review.`),
    says.foundBy(one, its.list).map((words) => h('p', { class: 'muted' }, words)),
  ];
}

function testing(one, down, entries, draw) {
  const its = says.tests(one, { down }), title = (words) => h('h2', {}, words);
  if (its.kind === 'nochecks') return [title('ae checked nothing about how it works'), h('p', {}, 'This project has no checks. Only the reviewers look at it.')];
  if (its.kind === 'running') {
    const far = work.far(one, Date.now());
    return [title('ae\'s tests are running'),
      far.part !== null && h('div', { class: 'progress', role: 'progressbar', 'aria-label': 'Tests run', 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': String(Math.round(far.part * 100)) }, bar(far.part)),
      h('p', {}, far.long), h('p', { class: 'muted' }, far.by)];
  }
  if (its.kind === 'waits') return [title('Tests'), h('p', {}, work.waitsIn(one, true) || 'They wait their turn.')];
  if (its.kind === 'building') {
    const since = work.ownTests(one.attempts.at(-1), entries);
    return [title('Tests'), h('p', {}, since ? [h('b', {}, `The builder runs tests itself, for ${work.about((Date.now() - since) / 1000)}. `), 'ae can\'t see how far those are. ae runs all of them once it\'s done.'] : 'ae runs them once the builder is done.')];
  }
  if (its.kind === 'none') return [title('Tests'), h('p', {}, work.over(one) ? 'ae didn\'t run them on this.' : 'ae runs them once the builder is done.')];
  if (its.kind === 'cut') return [title('Tests'), h('p', {}, 'ae\'s tests were stopped halfway, so they say nothing.')];
  if (its.kind === 'failed') {
    const names = work.brokenIn(its.last), out = String(its.last.data.said || its.last.data.why || '').trim().split('\n').slice(-12).join('\n');
    return [title('What failed in ae\'s tests'),
      names.length ? h('ul', { class: 'checks' }, names.map((name) => h('li', {}, mark('bad'), h('code', {}, name)))) : h('p', {}, `ae ran the checks: ${work.gave(its.last)}`),
      out && fold('said', 'The end of the run', 'What it said', draw, h('pre', { class: 'diff' }, out)),
      h('p', { class: 'muted' }, says.atWork(one, down) ? 'The builder puts this right first. Then ae runs them again.' : 'Nothing is merged while a test fails.')];
  }
  const checked = says.checkedList(one, its.last);
  return [title(checked.head), h('ul', { class: 'checks' }, checked.rows.map((words) => h('li', {}, mark('done'), h('span', {}, words))))];
}

function report(one) {
  const said = says.report(one);
  return said && [h('h2', {}, 'What the builder says'), prose(said.summary),
    said.left?.length > 0 && h('ul', { class: 'undone' }, said.left.map((words) => h('li', {}, words))),
    h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')];
}

/** The one that's open. `entries` is what the chat has of the builder's talk, and `shut` closes it. */
export function panel(name, one, { files, down, entries, draw, shut }) {
  const live = !work.over(one) && work.current(one).plan.role !== 'ae';
  const inside = name === 'found' ? findings(one, down, draw) : name === 'tests' ? testing(one, down, entries, draw) : name === 'report' ? report(one)
    : [h('h2', {}, live ? 'Its changes so far' : 'What it changed'), fileList('file:', files, draw)];
  return h('aside', { class: 'read panel', 'data-f': `panel:${one.task.id}:${name}`, 'data-id': name, 'aria-label': NAMES[name] }, h('button', { type: 'button', class: 'underlined shut2', 'data-f': 'shutpanel', onclick: shut }, 'Close'), inside);
}

/* ---- once it's merged: what only the owner can check, and what's left behind ---- */

const LOOKS = { claimed: ['An agent says that it saw how it looks', 'ae can\'t tell whether it did, so look yourself.'], nobody: ['No agent has seen this', 'On this laptop you look yourself.'] };

/** Design work that merged by itself: what to look at, with a tick for each, and what the agents say differs. */
function toCheck(one, kept, draw) {
  const look = work.toLookAt(one), design = one.task.agreed.design;
  if (!look.length) return null;
  const [head, why] = LOOKS[work.isClaimed(one) ? 'claimed' : 'nobody'], set = kept.design_sets.get(design.set);
  const differs = work.differsIn(one), before = work.differsIn(one, true);
  const list = (items) => h('ul', {}, items.map((it) => h('li', {}, it.head && h('b', {}, `${it.head} `), it.text, h('span', { class: 'muted' }, ` ${it.by.includes(' and ') ? 'Say' : 'Says'} ${it.by}.`))));
  return [
    h('h2', {}, head), h('p', { class: 'muted' }, `${why} It's merged by itself, so look at these now:`), drawLooks(`built/${one.task.id}`, look, draw),
    h('h2', {}, 'Different from what you chose'),
    differs.length ? list(differs) : h('p', {}, before.length ? 'The last reviewer names nothing.' : 'Nothing, as far as the agents say.'),
    before.length > 0 && [h('p', { class: 'muted' }, 'Said before the last review, so it may have been put right since:'), list(before)],
    h('p', { class: 'muted' }, 'The agents compared the code of both. Nobody has seen them side by side, so there may be more. ',
      set && h('button', { type: 'button', class: 'underlined', 'data-f': 'aftersee', onclick: () => tryIt(set, design.key) }, `See ${which(design)}`)),
  ];
}

/** Why the folder of merged work is still there. While ae asks whether to keep it, the question says so. */
function leftOver(one, waits) {
  const { task } = one;
  if (['', 'yes', 'kept'].includes(task.tidied) || waits.some((w) => w.task === task.id && w.kind === 'folder')) return null;
  return [h('h2', {}, 'Its folder is still there'), h('p', {}, h('code', {}, homeless(task.worktree))), h('p', {}, `The work is merged. ${task.tidied}`)];
}

export function after(one, { kept, now }, draw) {
  if (!one || one.task.state !== 'done') return null;
  const parts = [toCheck(one, kept, draw), leftOver(one, now?.waits || [])].filter(Boolean);
  return parts.length > 0 && h('div', { class: 'after' }, parts);
}
