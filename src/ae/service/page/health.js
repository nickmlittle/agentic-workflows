// The health of a project: how long its tests take and what the time of its work goes to. ae works it out from what it
// keeps anyway, and says what's worth saying: see `ae.rules.health`. Here it only gets words.

import * as api from './api.js';
import { $, button, fresher, h, opens, redraw, spin, ui, when } from './kit.js';
import { many } from './rules.js';
import { long } from './work-rules.js';
import { sec } from './work.js';
import * as trees from './worktrees.js';

let page; // what `page.js` gives
export const begin = (given) => { page = given; trees.begin(given); };

const told = new Map(); // project -> what ae said of it, or { wrong } if it couldn't
const asking = new Map(); // project -> the last time it was asked, while it's on its way
const typed = new Map(); // project -> a limit that isn't set yet
const stale = new Set(); // projects in which tests ended or work was merged since
export const clear = () => { told.clear(); asking.clear(); stale.clear(); trees.clear(); };
/** Once all of it is kept. */
export function follow({ tasks, evidence }) {
  for (const one of tasks) if (one.state === 'done') stale.add(one.project);
  for (const one of evidence) if (one.kind === 'checks' && page.kept.tasks.has(one.task)) stale.add(page.kept.tasks.get(one.task).project);
}

/** Asks ae for it. Only the last answer counts. */
function look(project) {
  stale.delete(project);
  const mine = api.get('health', { project }).catch((error) => ({ wrong: error.message || 'ae isn\'t running.' }))
    .then((all) => { if (asking.get(project) !== mine) return; asking.delete(project); told.set(project, all); page.changed(); });
  asking.set(project, mine);
  return mine;
}

/* Drawn by hand, as the page takes no styles from a script */
const svg = (tag, props, ...inside) => { const el = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [name, value] of Object.entries(props)) el.setAttribute(name, value); el.append(...inside); return el; };
const WIDE = 320, HIGH = 56, EDGE = 5;
/** A line from the oldest run to the newest, with nothing at the bottom, so that twice as high is twice as long. */
function drawLine({ runs, limit }) {
  const most = Math.max(...runs.map((one) => one.seconds), limit || 0) || 1, step = (WIDE - 2 * EDGE) / Math.max(1, runs.length - 1);
  const x = (i) => (EDGE + (runs.length > 1 ? i * step : WIDE - 2 * EDGE)).toFixed(1), y = (secs) => (HIGH - EDGE - (secs / most) * (HIGH - 2 * EDGE)).toFixed(1);
  const over = (one, i) => svg('rect', { class: 'hit', x: (x(i) - step / 2).toFixed(1), y: 0, width: Math.min(step, WIDE).toFixed(1), height: HIGH }, svg('title', {}, `${long(one.seconds)}, ${when(Date.parse(one.ended))}`));
  const least = Math.min(...runs.map((one) => one.seconds)), top = Math.max(...runs.map((one) => one.seconds));
  return svg('svg', { class: 'line', viewBox: `0 0 ${WIDE} ${HIGH}`, role: 'img', 'aria-label': `${many(runs.length, 'run')}, from ${long(least)} to ${long(top)}. The last took ${long(runs.at(-1).seconds)}.` },
    svg('line', { class: 'floor', x1: 0, x2: WIDE, y1: HIGH - EDGE, y2: HIGH - EDGE }), ...(limit ? [svg('line', { class: 'limit', x1: 0, x2: WIDE, y1: y(limit), y2: y(limit) })] : []),
    svg('polyline', { points: runs.map((one, i) => `${x(i)},${y(one.seconds)}`).join(' ') }), svg('circle', { cx: x(runs.length - 1), cy: y(runs.at(-1).seconds), r: 4 }), ...runs.map(over));
}

const SAYS = {
  slower: (one) => [h('b', {}, `The tests take longer: ${long(one.now)} now, and ${long(one.was)} before. `), one.busy ? 'Other tests ran on this laptop at the same time as most of the last five runs, so it may be that, and not these tests.' : 'That\'s the last five runs. ae can\'t tell why from what it keeps.'],
  limit: (one, all) => [h('b', {}, `The tests take ${long(one.now)}, and you want ${long(all.limit)} at most. `), 'That\'s the middle of the last five runs.'],
  share: () => [h('b', {}, 'Tests take more time than building. '), 'That\'s so in all of the last 10 pieces of work together, and in most of them.'],
};
const ASKS = { slower: (one) => `they take ${long(one.now)} now, and took ${long(one.was)} before`, limit: (one, all) => `they take ${long(one.now)}, and I want ${long(all.limit)} at most`, share: () => 'they take more of the time than building does' };
function drawSays(all, off) {
  if (!all.says.length) return null;
  const ask = async () => { if (await page.send(`Look into this project's tests: ${all.says.map((one) => ASKS[one.what](one, all)).join('. Also, ')}. Find out which are slow and why, and propose a ticket that makes them quicker, without checking less.`)) { ui.panel = ''; page.changed(); } };
  return h('section', { class: 'sec' }, all.says.map((one) => h('p', { class: 'prose' }, SAYS[one.what](one, all))), h('div', { class: 'do' }, button('Have the lead look into it', ask, 'solid', { disabled: off, 'data-f': 'askhealth' })));
}

function drawLimit(project, all, off) {
  const wrong = h('p', { role: 'alert' }), box = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', 'data-f': 'testlimit', oninput: () => { typed.set(project, box.value); } });
  box.value = typed.get(project) ?? (all.limit || '');
  const set = async (seconds) => { const was = typed.get(project); if (!await page.tell('test_limit', { project, seconds })) return; if (typed.get(project) === was) typed.delete(project); await look(project); page.say(seconds ? `The limit is ${long(seconds)}.` : 'There\'s no limit any more.'); };
  return h('form', { class: 'field', onsubmit: (e) => { e.preventDefault(); const secs = box.value.trim(); if (/^[1-9][0-9]{0,4}$/.test(secs) && secs <= 86400) set(Number(secs)); else wrong.textContent = 'Give it in whole seconds, such as 60. A day is the most.'; } },
    h('label', {}, 'Your limit for a run, in seconds', box), h('button', { type: 'submit', class: 'solid', disabled: off }, all.limit ? 'Change it' : 'Set it'), all.limit && button('No limit', () => set(0), 'plain', { disabled: off, 'data-f': 'nolimit' }), wrong);
}
function drawTests(project, all, off) {
  const { runs } = all;
  return sec('Tests', !runs.length ? h('p', { class: 'muted' }, 'ae hasn\'t run them to the end here yet, or they never passed.')
    : [h('p', { class: 'prose' }, h('b', {}, long(all.middle)), ' is the middle of the last ', many(runs.length, 'run'), ', and the average is ', h('b', {}, long(all.average)), '.'), drawLine(all),
      opens(`runs:${project}`, 'Only ae\'s own runs that passed, as one that fails can end at once', 'Each run', h('ul', { class: 'runs' }, [...runs].reverse().map((one) => h('li', {}, h('span', {}, when(Date.parse(one.ended))), h('span', {}, long(one.seconds), one.busy && h('span', { class: 'muted' }, ' · beside other tests'))))))],
  drawLimit(project, all, off));
}

/** "45 s", "24 min", "9 h 5 min": a piece of work can have waited all night. */
const roughly = (secs) => { const mins = Math.round(secs / 60); return secs < 59.5 ? `${Math.round(secs)} s` : mins < 90 ? `${mins} min` : `${Math.floor(mins / 60)} h${mins % 60 ? ` ${mins % 60} min` : ''}`; };
/** Of a hundred, so that they add up to it: what's left after rounding down goes to those that lost most by that. */
function hundredths(parts, whole) {
  const exact = parts.map((one) => one / whole * 100), found = exact.map(Math.floor), left = 100 - found.reduce((sum, one) => sum + one, 0);
  exact.map((one, i) => [one - found[i], i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(([, i]) => { found[i] += 1; });
  return found;
}
const PARTS = [['building', 'Building'], ['reviews', 'Reviews'], ['tests', 'Tests'], ['owner', 'Waiting for you'], ['waiting', 'Other waiting'], ['rest', 'All else']];
function drawShare({ share, pieces }) {
  const whole = Object.values(share).reduce((sum, one) => sum + one, 0);
  if (!pieces || !whole) return sec('Where the time goes', h('p', { class: 'muted' }, 'Nothing was merged here yet that ae kept all the times of.'));
  const of = hundredths(PARTS.map(([part]) => share[part]), whole), bar = (part) => svg('svg', { class: 'bar', viewBox: '0 0 100 8', preserveAspectRatio: 'none', 'aria-hidden': 'true' }, svg('rect', { class: 'of', width: 100, height: 8 }), svg('rect', { width: (part * 100).toFixed(1), height: 8 }));
  return sec('Where the time goes', h('p', { class: 'prose' }, pieces > 1 ? `The last ${pieces} merged pieces of work, from proposed to merged. They took ${roughly(whole / pieces)} on average.` : `The one merged piece of work, from proposed to merged. It took ${roughly(whole)}.`),
    h('ul', { class: 'shares' }, PARTS.map(([part, name], i) => h('li', {}, h('span', {}, name), bar(share[part] / whole), h('span', {}, `${of[i]}%`), h('span', { class: 'muted' }, roughly(share[part] / pieces))))),
    h('p', { class: 'muted' }, 'Only work that ae kept all the times of. Each moment counts once. An agent\'s own tests count as tests. Tests beside a review count as the review, as they cost no time of their own. All else is getting ready, pushing, merging and tidying up.'));
}

/** The panel. Its button is beside the project's name. */
export function drawPanel(p) {
  const press = $('health'), box = $('healthy'), project = p.project.id, me = `health:${p.id}`;
  const there = p.project.folders.some((one) => one.repository || !one.there), open = there && ui.panel === me, off = Boolean(ui.down);
  press.hidden = !there; box.hidden = !open;
  if (!there) return;
  const all = told.get(project);
  if (!off && !asking.has(project) && (!all || stale.has(project))) look(project); // also when it isn't open, as its button says it too
  const slow = Boolean(all?.says?.length);
  if (fresher('health', [p.id, slow, open])) {
    press.textContent = slow ? 'health: slow tests' : 'health'; press.setAttribute('aria-expanded', String(open));
    press.onclick = () => { ui.panel = ui.panel === me ? '' : me; if (ui.panel) { look(project); trees.look(project); } page.changed(); };
  }
  if (open) trees.need(project);
  if (!open || !fresher('healthy', [p.id, all, off, ui.opened.has(`runs:${project}`), trees.sigOf(project)])) return;
  const close = button('Close', () => { ui.panel = ''; page.changed(); press.focus(); }, 'plain', { 'data-f': 'closehealth' });
  redraw(box, h('div', { class: 'stagehead' }, h('h3', {}, `The health of ${p.name}`), close),
    !all ? h('p', { class: 'muted' }, spin(), ' Working it out.')
      : all.wrong ? [h('p', { class: 'prose' }, `It couldn't be worked out. ${all.wrong}`), button('Try again', () => { look(project); }, 'solid', { disabled: off, 'data-f': 'healthagain' })]
        : [drawSays(all, off), drawTests(project, all, off), drawShare(all)], trees.draw(project));
}
