// A project's health: how long its tests take, what the time of its work goes to, and the worktrees that can be cleared.
// ae works it out, and looks at each worktree again before it clears one: see `ae.service.health` and `clearing`.

import * as api from '../api.js';
import { about, ask, facts, hundredths, limitOf, PARTS, roughly, SAYS, sizeOf, WRONG_LIMIT } from '../health-rules.js';
import { h, redraw, say } from '../kit.js';
import { many } from '../rules.js';
import { long } from '../work-rules.js';
import { leadChat } from './chat-rules.js';
import { chevron } from './moves.js';
import * as setup from './setup.js';

const told = new Map(); // project -> what ae said of it, or { wrong } if it couldn't
const asking = new Map(); // project -> the last time it was asked, while it's on its way
const stale = new Set(); // projects in which tests ended or work was merged since
const typed = new Map(); // project -> a limit that isn't set yet
const trees = new Map(); // project -> what ae said of its worktrees, or { wrong }
const looking = new Map(); // as `asking`, for the worktrees
const ticked = new Map(); // project -> the ids that are ticked
const left = new Map(); // project -> the names that the owner unticked: those stay so, also in a newer list
const clearing = new Map(); // project -> how many are being cleared
const came = new Map(); // project -> what came of clearing, in lines, until it's opened again
let sure = ''; // the project for which clearing was pressed once
let limitWrong = ''; // the project whose limit was refused
let shownRuns = ''; // the project whose runs are listed
let turned = 0; // when the list of runs was last opened or shut, for its chevron
let page; // what `page.js` gives

/** A run's time, as this screen says it: in seconds up to a minute and a half, as the limit is typed. */
const took = (secs) => (Math.round(secs) < 90 ? `${Math.round(secs)} s` : long(secs));

export const address = (project) => `#health/${encodeURIComponent(project)}`;
export const begin = (given) => { page = given; };
/** ae went away and came back, so what was read may be old. */
export const forget = () => { for (const map of [told, asking, trees, looking, ticked]) map.clear(); stale.clear(); sure = ''; };

/** Once all of it is kept. */
export function follow({ tasks = [], evidence = [] }) {
  for (const one of tasks) if (one.state === 'done') stale.add(one.project);
  for (const one of evidence) if (one.kind === 'checks' && page.kept.tasks.has(one.task)) stale.add(page.kept.tasks.get(one.task).project);
}

/** Asks ae. Only the last answer counts. A try that didn't get there is kept as one that failed, or it would be made
 *  again at once, but never in place of what was read before. */
function fetched(name, project, asked, kept, after = () => {}) {
  const mine = api.get(name, { project }).catch((error) => (error instanceof api.Down ? { wrong: 'ae isn\'t running.', down: true } : { wrong: error.message })).then((all) => {
    if (asked.get(project) !== mine) return;
    asked.delete(project);
    if (!all.down || !kept.has(project)) { kept.set(project, all); after(all); }
    page.draw();
  });
  asked.set(project, mine);
  return mine;
}
const look = (project) => { stale.delete(project); return fetched('health', project, asking, told); };
const lookTrees = (project) => ((sure = ''), fetched('worktrees', project, looking, trees, (all) => {
  sure = ''; // the list is another one, so the yes is asked for again
  ticked.set(project, new Set((all.worktrees || []).filter((one) => one.ticked && !left.get(project)?.has(one.name)).map((one) => one.id)));
}));

const withRepo = (project) => project.folders.some((one) => one.repository || !one.there);

/** For the marks in the list, also while the screen itself is shut. */
export function need(down) {
  if (down) return;
  for (const one of page.kept.projects.values()) if (withRepo(one) && !asking.has(one.id) && (!told.has(one.id) || stale.has(one.id))) look(one.id);
}
/** For each time that the screen is opened. */
export function open(project) {
  sure = limitWrong = shownRuns = '';
  if (clearing.has(project)) return;
  came.delete(project);
  look(project);
  lookTrees(project);
}
export const slow = (project) => Boolean(told.get(project)?.says?.length);

/* ---- parts ---- */

const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);
const hint = (...words) => h('p', { class: 'hint' }, words);
const working = (words) => h('p', { class: 'muted working' }, words);
const press = (f, run, cls, words, more = {}) => h('button', { type: 'button', class: cls, 'data-f': f, onclick: run, ...more }, words);
const focus = (what, preventScroll = true) => document.getElementById('main').querySelector(what)?.focus({ preventScroll });

/* ---- tests ---- */

const svg = (tag, props, ...inside) => { const el = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [name, value] of Object.entries(props)) el.setAttribute(name, value); el.append(...inside); return el; };
const WIDE = 320, HIGH = 56, EDGE = 5;
/** From the oldest run to the newest, with nothing at the bottom, so that twice as high is twice as long. */
function chart(runs, limit) {
  const secs = runs.map((one) => one.seconds), most = Math.max(...secs, limit || 0) || 1, step = (WIDE - 2 * EDGE) / Math.max(1, runs.length - 1);
  const x = (i) => (EDGE + (runs.length > 1 ? i * step : WIDE - 2 * EDGE)).toFixed(1), y = (s) => (HIGH - EDGE - (s / most) * (HIGH - 2 * EDGE)).toFixed(1);
  return svg('svg', { class: 'spark', viewBox: `0 0 ${WIDE} ${HIGH}`, role: 'img', 'aria-label': `${many(runs.length, 'run')}, from ${took(Math.min(...secs))} to ${took(Math.max(...secs))}. The last took ${took(secs.at(-1))}.` },
    svg('line', { class: 'floor', x1: 0, x2: WIDE, y1: HIGH - EDGE, y2: HIGH - EDGE }), ...(limit ? [svg('line', { class: 'limit', x1: 0, x2: WIDE, y1: y(limit), y2: y(limit) })] : []),
    svg('polyline', { points: secs.map((s, i) => `${x(i)},${y(s)}`).join(' ') }), svg('circle', { cx: x(runs.length - 1), cy: y(secs.at(-1)), r: 4 }),
    ...secs.map((s, i) => svg('rect', { class: 'hit', x: (x(i) - step / 2).toFixed(1), y: 0, width: Math.min(step, WIDE).toFixed(1), height: HIGH }, svg('title', {}, `${took(s)}, run ${i + 1} of ${runs.length}`))));
}

async function setLimit(project, seconds) {
  const was = typed.get(project);
  limitWrong = '';
  if (!await page.tell(() => api.post('test_limit', { project, seconds }))) return;
  if (typed.get(project) === was) typed.delete(project);
  await look(project);
  say(seconds ? `The limit is ${took(seconds)}.` : 'There\'s no limit any more.');
}
function limitForm(project, limit) {
  const box = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', id: 'testlimit', 'data-f': 'testlimit', oninput: () => { typed.set(project, redraw.live(box).value); } });
  box.value = typed.get(project) ?? (limit || '');
  const set = (e) => {
    e.preventDefault();
    const seconds = limitOf(redraw.live(box).value.trim());
    if (seconds) setLimit(project, seconds); else { limitWrong = project; say(WRONG_LIMIT); page.draw(); }
  };
  return h('form', { class: 'limitform', onsubmit: set }, h('label', { for: 'testlimit' }, 'Your limit for a run, in seconds'), box,
    h('button', { type: 'submit', class: 'btn', disabled: page.down }, limit ? 'Change it' : 'Set it'),
    limit > 0 && press('nolimit', () => setLimit(project, 0), 'btn quiet', 'No limit', { disabled: page.down }),
    limitWrong === project && h('p', { class: 'bad', role: 'alert' }, WRONG_LIMIT));
}

function said(project, all) {
  if (!all.says?.length) return null;
  const lead = leadChat(project, [...page.kept.conversations.values()]);
  return group('', all.says.map((one) => { const [strong, rest] = SAYS[one.what](one, all, took); return h('p', {}, h('b', {}, strong), rest); }),
    press('askhealth', () => (lead ? setup.tell(page, lead.id, ask(all)) : page.start(project, undefined, { words: ask(all) })), 'btn', 'Have the lead look into it', { disabled: page.down }));
}
function tests(project, all) {
  const { runs, limit } = all, secs = runs.map((one) => one.seconds), open = shownRuns === project;
  return group('Tests', !runs.length ? h('p', { class: 'muted' }, 'ae hasn\'t run them to the end here yet, or they never passed.') : [
    h('p', {}, h('b', {}, took(all.middle)), ` is the middle of the last ${many(runs.length, 'run')}, and the average is `, h('b', {}, took(all.average)), '.'),
    chart(runs, limit),
    hint(`First ${took(secs[0])}, last ${took(secs.at(-1))}, fastest ${took(Math.min(...secs))}, slowest ${took(Math.max(...secs))}.${limit ? ` The dashed line is your limit, ${took(limit)}.` : ''}`),
    h('div', { class: 'act' }, press('eachrun', () => { shownRuns = open ? '' : project; turned = Date.now(); page.draw(); }, 'quiet', ['Each run', chevron(open, turned)], { 'aria-expanded': String(open) }),
      open && [hint('Only ae\'s own runs that passed, as one that fails can end at once.'), h('ul', { class: 'runs' }, [...secs].reverse().map((s, i) => h('li', {}, h('span', {}, i ? `${i + 1} runs ago` : 'the last'), h('span', {}, took(s)))))])],
  limitForm(project, limit));
}
function share({ share: of, pieces }) {
  const whole = Object.values(of).reduce((sum, one) => sum + one, 0);
  if (!pieces || !whole) return group('Where the time goes', h('p', { class: 'muted' }, 'Nothing was merged here yet that ae kept all the times of.'));
  const percent = hundredths(PARTS.map(([part]) => of[part]), whole);
  return group('Where the time goes', h('p', {}, pieces > 1 ? `The last ${pieces} merged pieces of work, from proposed to merged. They took ${roughly(whole / pieces)} on average.` : `The one merged piece of work, from proposed to merged. It took ${roughly(whole)}.`),
    h('ul', { class: 'shares' }, PARTS.map(([part, name], i) => {
      const bar = h('i');
      bar.style.width = `${(of[part] / whole) * 100}%`;
      return h('li', {}, h('span', {}, name), h('span', { class: 'bar2', 'aria-hidden': 'true' }, bar), h('span', {}, `${percent[i]}%`), h('span', { class: 'muted' }, roughly(of[part] / pieces)));
    })),
    hint('Only work that ae kept all the times of. Each moment counts once.'));
}

/* ---- worktrees ---- */

async function lookAgain(project) {
  const asked = lookTrees(project);
  page.draw();
  await asked;
  if (document.activeElement === document.body) focus('[data-f="treesagain"]');
}
async function clear(project, ids) {
  sure = '';
  clearing.set(project, ids.length); came.delete(project); page.draw();
  let done;
  await page.tell(async () => { done = await api.post('clear', { project, ids }); });
  clearing.delete(project);
  if (done) {
    came.set(project, [done.gone.length > 0 && `Cleared ${done.gone.map((one) => one.name).join(', ')}.`, ...done.stuck.map((one) => `${one.name} is still there. ${one.why}`), ...done.notes].filter(Boolean));
    say(came.get(project).join(' '));
  }
  trees.delete(project); // also after it was refused, as then the list is an old one
  await lookAgain(project);
  focus('h1');
}

function row(one, on, project) {
  const small = [h('small', {}, facts(one)), h('small', { id: `about-${one.id}` }, one.why || about(one))];
  if (one.why) return h('li', {}, h('b', {}, one.name), small);
  const box = h('input', { type: 'checkbox', checked: on.has(one.id), disabled: page.down || sure === project || looking.has(project), 'data-f': `tree${one.id}`, 'aria-describedby': `about-${one.id}`, onchange: () => {
    if (!left.has(project)) left.set(project, new Set());
    if (redraw.live(box).checked) { on.add(one.id); left.get(project).delete(one.name); } else { on.delete(one.id); left.get(project).add(one.name); }
    page.draw();
  } });
  return h('li', {}, h('label', { class: 'tick' }, box, h('b', {}, one.name)), small);
}

/** The second yes: what goes, by name. */
function confirm(project, going) {
  const one = going.length === 1, branches = going.filter((tree) => tree.branch_goes), origin = going.some((tree) => tree.origin_goes);
  const also = !branches.length ? '' : ` ${one ? 'Its branch goes' : branches.length < going.length ? 'The branches named above as going go' : 'Their branches go'} too${origin ? ', for merged ones also on GitHub' : ''}.`;
  return h('div', { class: 'sure2', role: 'group', 'aria-label': 'Delete them?' },
    h('p', {}, h('b', {}, `Delete ${one ? 'this folder' : `these ${going.length} folders`} for good? `), `${going.map((tree) => tree.name).join(', ')}, with all that's in ${one ? 'it' : 'them'}, also what git ignores.${also}`),
    h('div', { class: 'acts' },
      press('nevermind', () => { sure = ''; page.draw(); focus('[data-f="cleartrees"]'); }, 'btn', 'Never mind'),
      press('clearsure', () => clear(project, going.map((tree) => tree.id)), 'btn', one ? 'Delete it' : 'Delete them', { disabled: page.down })));
}

function worktrees(project) {
  const all = trees.get(project), waits = clearing.get(project), result = came.get(project);
  const lines = result && h('ul', { class: 'came' }, result.map((line) => h('li', {}, line)));
  if (waits) return group('Worktrees', working(`Clearing ${many(waits, 'worktree')}. ae looks at each again first.`));
  if (!all) return group('Worktrees', lines, working('Looking at each, and asking GitHub what\'s merged. That can take a minute.'));
  const again = looking.has(project) ? working('Looking again.') : press('treesagain', () => lookAgain(project), 'underlined', 'Look again', { disabled: page.down });
  if (all.wrong) return group('Worktrees', lines, h('p', {}, `They couldn't be looked at. ${all.wrong}`), again);
  const { worktrees: list, problems } = all, can = list.filter((one) => !one.why), stay = list.filter((one) => one.why), on = ticked.get(project);
  const size = list.reduce((sum, one) => sum + one.size, 0), whole = list.every((one) => one.whole), going = can.filter((one) => on.has(one.id));
  return group('Worktrees', lines,
    h('p', {}, list.length ? [h('b', {}, many(list.length, 'worktree')), `, ${sizeOf(size, whole)}${whole || size >= 1e6 ? ' together' : ''}. ${can.length ? `${can.length} can go.` : 'None can go now.'}`] : problems.length ? 'ae could look at none of them.' : 'There are none of this project in your projects folder.'),
    list.length + problems.length > 0 && again,
    problems.length > 0 && [h('h3', { class: 'sub' }, 'ae couldn\'t look at these'), h('ul', { class: 'trees' }, problems.map((one) => h('li', {}, h('b', {}, one.name), h('small', {}, one.why))))],
    can.length > 0 && [h('ul', { class: 'trees' }, can.map((one) => row(one, on, project))),
      sure === project && going.length ? confirm(project, going)
        : press('cleartrees', () => { sure = project; page.draw(); focus('[data-f="nevermind"]', false); }, 'btn', going.length ? `Clear the ${going.length} ticked` : 'Nothing is ticked', { disabled: page.down || !going.length || looking.has(project) }),
      hint('One with a commit that isn\'t on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that\'s in there first.')],
    stay.length > 0 && [h('h3', { class: 'sub' }, 'These can\'t be cleared here'), h('ul', { class: 'trees' }, stay.map((one) => row(one, on, project)))]);
}

/* ---- the screen ---- */

/** `back` goes to where this was opened from. */
export function screen(project, back) {
  const name = page.kept.projects.get(project)?.name;
  if (!name) return page.ready ? [h('header', { class: 'backhead' }, h('h1', { tabindex: '-1' }, 'This project isn\'t here'))] : [];
  if (!page.down) {
    if ((!told.has(project) || stale.has(project)) && !asking.has(project)) look(project);
    if (!trees.has(project) && !looking.has(project) && !clearing.has(project)) lookTrees(project);
  }
  const all = told.get(project);
  const body = page.down && (!all || all.wrong) ? [h('p', { class: 'muted' }, 'ae isn\'t running.')]
    : !all ? [group('Tests', working('Working it out.')), worktrees(project)]
      : all.wrong ? [group('', h('p', {}, `It couldn't be worked out. ${all.wrong}`), press('healthagain', () => { told.delete(project); look(project); page.draw(); }, 'btn go', 'Try again', { disabled: page.down }))]
        : [said(project, all), tests(project, all), share(all), worktrees(project)];
  return [
    h('header', { class: 'backhead' },
      h('button', { type: 'button', class: 'back', 'data-f': 'hback', 'aria-label': 'Back', onclick: back }, '‹'),
      h('h1', { tabindex: '-1' }, h('span', { class: 'of wideonly' }, `${name} › `), 'Health', h('span', { class: 'of narrowonly' }, name))),
    page.down && all && h('div', { class: 'banner2', role: 'status' }, h('p', {}, h('b', {}, 'ae isn\'t running. '), 'This is how it was. It comes back by itself once ae is started again.')),
    h('div', { class: 'scrolls', 'data-f': `health:${project}` }, page.hinted && h('p', { class: 'trouble', role: 'alert' }, page.hinted), h('div', { class: 'health' }, body)),
  ];
}
