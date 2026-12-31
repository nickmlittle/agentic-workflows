// The screen of a piece of work that has no builder's chat: one that waits its turn or gets ready, one that was stopped
// before a builder began, or a small fix that the lead merged. Once a builder has a chat, that opens in its place.

import * as api from '../api.js';
import { clock, h, homeless, prose, redraw, when } from '../kit.js';
import * as work from '../work-rules.js';
import * as asking from './ask.js';
import { talk as leadChat } from './backlog.js';
import * as chat from './chat.js';
import { talk } from './now-rules.js';
import { working } from './moves.js';
import * as stands from './standing.js';

let id = '', ctx = null;
let changed = null; // what's different in the files of a merged one, once it has been asked for
const open = new Set();

/** The chat of whoever builds or draws it, if one has begun. */
export function builderChat(kept, task, more = []) {
  const builds = (a) => a?.task === task && ['builder', 'designer'].includes(a.role); // not a reviewer's
  return [...kept.conversations.values(), ...more].filter((c) => c.attempt && builds(kept.attempts.get(c.attempt))).sort((a, b) => (a.made < b.made ? -1 : 1)).at(-1);
}

export function show(task, context) {
  if (task !== id) { changed = null; open.clear(); asking.stir(); }
  id = task;
  ctx = context;
  chat.watch(task, context);
  draw();
}

export function leave() {
  if (!id) return;
  id = '';
  chat.watch('');
}

const fold = (key, head, words, ...inside) => h('div', { class: 'fold' },
  h('button', { type: 'button', 'data-f': key, 'aria-expanded': String(open.has(key)), onclick: () => { if (!open.delete(key)) open.add(key); draw(); } }, h('span', { class: 'fname' }, head), h('span', { class: 'open' }, words)),
  open.has(key) && h('div', { class: 'inside' }, inside));

/** The files of a merged one, each of which opens its changes. */
function files() {
  if (changed === null) {
    const task = id;
    changed = {};
    api.get('files', { task }).then((told) => { if (task === id) { changed = told; draw(); } }, () => { if (task === id) { changed = { problem: 'ae couldn\'t look at what changed.' }; draw(); } });
  }
  const { files: list, problem, more } = changed;
  if (problem) return h('p', { class: 'muted' }, problem);
  if (!list) return h('p', { class: 'muted' }, 'Looking at what changed.');
  return h('ul', { class: 'filelist' }, list.map((f) => h('li', {}, fold(`file:${f.path}`,
    [h('code', {}, f.path), ' ', h('span', { class: 'muted' }, f.how === 'deleted' ? `deleted, −${f.removed}` : f.binary ? '' : `+${f.added} −${f.removed}`)], 'Changes',
    f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.')
      : [h('pre', { class: 'diff' }, work.diffOf(f.text || '').map((each) => h('span', { class: each.k }, `${each.text}\n`))), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')]))),
  more > 0 && h('li', { class: 'muted' }, `And ${more} more, too many to show here.`));
}

const cap = (words) => (words ? words[0].toUpperCase() + words.slice(1) : '');

/** Who builds and who reviews, in the drawing's words where the ticket has it as everyday work. */
function who({ workflow, agreed }) {
  const [build, review] = work.whoDoes(workflow);
  if (agreed?.level !== 'everyday' || !workflow.some((one) => one.name === 'build') || !review) return work.whoLine(workflow, agreed);
  const model = build.model && build.model !== 'auto' ? `, ${cap(build.model)},` : '';
  return `${work.toolName(build.tool)}${model} builds. ${work.toolName(review.tool)} reviews once.`;
}

/** What the owner approved, or what was done, and what it waits for. */
function agreed(one) {
  const { task } = one, done = task.state === 'done';
  const approval = one.decisions.findLast((each) => each.kind === 'work');
  const asked = approval?.about || {}, since = approval?.answered;
  const built = one.stages.some((each) => each.name === 'build');
  const ran = one.evidence.findLast((each) => each.kind === 'checks');
  const state = stands.stateOf(one, ctx);
  const rows = [
    ['Level', cap(task.agreed.level)],
    [done ? 'Built by' : 'Who does it', done ? (built ? '' : 'The lead, as a small fix') : asked.workflow && who(asked)],
    done && ['Checked', [ran && `ae ran the checks: ${work.gave(ran)}.`, task.ended && `Merged ${when(Date.parse(task.ended))}.`].filter(Boolean).join(' ')],
    state === 'ready' && ['Now', [working(), ` ${one.doing || 'Getting its copy ready'}`, task.worktree && h('small', {}, `In ${homeless(task.worktree)}${since ? `, since ${clock(Date.parse(since))}` : ''}`)]],
  ].filter((row) => row && row[1]);
  return [h('div', { class: 'agreed' },
    h('h2', {}, done ? 'What was done' : 'What you approved'),
    prose(task.agreed.what),
    h('dl', { class: 'found' }, rows.map(([name, value]) => [h('dt', {}, name), h('dd', {}, value)]))),
  done && task.base && [h('h2', {}, 'What it changed'), files()],
  !done && task.state !== 'dropped' && h('p', { class: 'quietline' }, 'No builder has started, so there\'s no chat yet. It opens here once one does.')];
}

export function draw() {
  if (!id) return;
  const one = chat.works.get(id);
  const made = one && builderChat(ctx.kept, id, one.worker_conversations);
  if (made) { queueMicrotask(() => { if (id) location.replace(talk(made.id)); }); return; }
  const box = document.getElementById('chat');
  box.className = 'chat';
  const task = one?.task;
  const stream = task && ctx.kept.streams.get(task.stream);
  const head = h('header', { class: 'chathead' },
    h('a', { class: 'back', href: '#now', 'data-f': 'back', 'aria-label': 'Back to Now' }, '‹'),
    h('h1', { tabindex: '-1', class: 'placed' }, stream && [h('span', { class: 'sep in' }, stream.title), h('span', { class: 'sep', 'aria-hidden': 'true' }, '\u00a0›\u00a0')], h('span', {}, task ? task.title : one === null ? 'ae couldn\'t show this work' : '')),
    h('span', { class: 'gap' }),
    one && h('span', { class: 'tools' }, stands.tools(one, context())));
  const steps = h('div', { class: one && !one.attempts.length ? 'steps unbegun' : 'steps' });
  if (one) chat.stepsInto(steps, task.id);
  const waits = (ctx.now?.waits || []).filter((w) => w.task === id && !w.quiet);
  const answered = [...ctx.now?.pressed || [], ...ctx.now?.settled || []];
  const here = ctx.forCards('', { phone: matchMedia('(max-width: 899px)').matches });
  redraw(box, head, steps, one && stands.banners(one, context()),
    h('div', { class: 'talk' }, h('div', { class: 'column' }, one && agreed(one),
      one && asking.cards(waits, (w) => w.task === id && answered.includes(w), here))),
    h('div', { class: 'below' }, ctx.hinted && h('p', { class: 'trouble' }, ctx.hinted), one && chat.waitingFor({ task }),
      one && stands.line(one, context(), { chatless: true, talk: task.ticket && (() => leadChat(task.project, ctx, { id: task.ticket, title: task.title })) })));
  asking.drawn();
}

const context = () => chat.context();
