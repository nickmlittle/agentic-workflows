// What a chat and the screen of a piece of work show of how it stands, with what can be done: the line above the box, the
// header's Pause and Stop, and the banners. What's said when is in `standing-rules.js`.

import * as api from '../api.js';
import { clock, h, homeless, say } from '../kit.js';
import { pauses } from './chat-rules.js';
import { settingsOf } from './now-rules.js';
import { standing } from './standing-rules.js';

const NAMES = { claude: 'Claude', codex: 'Codex' };
let ending = ''; // the piece of work that they're asked about a second time
let tried = ''; // and the one that was just tried again at its limit
let followed = ''; // the one whose next try's chat is to open in place of this one, once it has begun
export const follows = (task) => followed === task;
export const arrived = () => { followed = ''; };

const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const focus = (selector) => document.querySelector(selector)?.focus({ preventScroll: true });
const waitsOf = (one, ctx) => (ctx.now?.waits || []).filter((w) => w.task === one.task.id);
export const stateOf = (one, ctx) => (one ? standing(one, waitsOf(one, ctx))?.state || '' : '');
/** The states in which nobody is at it, so that what's typed to its builder is kept until somebody is. */
export const IDLE = ['stopped', 'refused', 'off', 'turn', 'ready', 'limit', 'paused'];

/** Escape takes back "End this work". */
export function never() {
  if (!ending) return false;
  ending = '';
  return true;
}

/** What ending it does, as it's said where it's asked a second time. */
export const endWords = (task) => (task.base
  ? `Nothing is merged, and its files are kept in ${homeless(task.worktree)}.`
  : `Nothing was built. The ticket stays in the backlog.${task.worktree ? ` Its folder ${homeless(task.worktree)} and its branch are kept.` : ''}`);

/** Does something with the work, then shows how it stands now, with the keyboard on what comes next. */
async function act(ctx, task, doing, said, next) {
  if (!await ctx.tell(doing)) return;
  await ctx.refresh(task);
  ctx.draw();
  say(said);
  if (next) focus(next);
}

/** Does something that may give the work to a new try, whose chat is another. */
const onIt = (ctx, task, name, said, next) => () => { if (name === 'carry_on' || name === 'resume') followed = task; return act(ctx, task, () => api.post(name, { task }), said, next); };

/** The line above the box. `chatless` says that there's no builder's chat, so no header of one has Stop. `talk` opens
 *  the lead's chat about it, where that's offered. */
export function line(one, ctx, { chatless = false, talk = null } = {}) {
  const its = one && standing(one, waitsOf(one, ctx));
  if (!its || (its.state === 'running' && !chatless) || its.state === 'pausing') return null;
  const { task } = one, id = task.id, buttons = its.state === 'running' ? ['end'] : its.buttons;
  const carried = 'It carries on.';
  const button = (f, words, run, cls = 'btn') => h('button', { type: 'button', class: cls, 'data-f': f, disabled: ctx.down, onclick: run }, words);
  // "Never mind" takes the very place of "End this work", so a second press there ends nothing.
  const end = () => (ending === id
    ? press('nevermind', () => { ending = ''; ctx.draw(); focus('[data-f="end"]'); }, 'btn endslot', 'Never mind')
    : button('end', 'End this work', () => { ending = id; ctx.draw(); focus('[data-f="nevermind"]'); }, 'btn quiet endslot'));
  const made = {
    carry: () => button('carry', 'Carry on', onIt(ctx, id, 'carry_on', carried, '#chat header h1'), 'btn go'),
    again: () => button('askagain', 'Ask me again', onIt(ctx, id, 'carry_on', `Merge “${task.title}”? waits for you.`, '#chat header h1')),
    continue: () => button('continue', 'Continue', onIt(ctx, id, 'resume', 'It goes on.', '#chat header h1'), 'btn go'),
    stop: () => button('stopline', 'Stop', onIt(ctx, id, 'hold', 'Stopped.', '[data-f="carry"]')),
    settings: () => press('worksettings', () => { location.hash = settingsOf(task.project); }, 'btn', 'Settings'),
    end,
  };
  const off = its.state === 'off' && ctx.kept.projects.get(task.project)?.name;
  const bold = off ? `You switched work off in ${off}.` : its.bold;
  const at = its.state === 'ended' && task.worktree && homeless(task.worktree);
  const words = off ? 'Everything is kept, and it can go on once that\'s on again.' : at ? ['Nothing was merged. Its files are kept in ', h('code', {}, at), ', on its own branch.'] : its.words;
  const asked = ending === id && buttons.includes('end') && h('div', { class: 'sure2 endask', role: 'group', 'aria-label': 'End this work?' },
    h('p', {}, h('b', {}, 'End this work? '), endWords(task)),
    button('endit', 'End it', () => { ending = ''; act(ctx, id, () => api.post('drop', { task: id }), 'You ended this work.', '#chat header h1'); }));
  return [asked, h('div', { class: 'stands' },
    h('p', {}, bold && h('b', {}, `${bold} `), words),
    h('div', { class: 'acts' }, buttons.map((name) => made[name]()), talk && its.state !== 'ended' && press('talkit', talk, 'btn quiet', 'Talk about it')))];
}

/** A header's Pause and Stop while somebody is at it. */
export function tools(one, ctx) {
  const state = stateOf(one, ctx);
  if (!['running', 'pausing'].includes(state)) return [];
  const { task } = one, id = task.id;
  const pause = pauses(task, ctx.kept.streams.get(task.stream), ctx.now?.stopped);
  return [
    (pause.note || state === 'pausing') && h('span', { class: 'muted' }, pause.note || 'Pauses after this step'),
    !ctx.down && pause.press && press('pausetask', onIt(ctx, id, pause.press === 'Continue' ? 'resume' : 'pause', pause.press === 'Continue' ? 'It won\'t pause.' : 'Pauses after this step.'), 'underlined', pause.press === 'Continue' ? 'Don\'t pause' : 'Pause'),
    h('button', { type: 'button', class: 'underlined', 'data-f': 'stopwork', disabled: ctx.down, onclick: onIt(ctx, id, 'hold', 'Stopped. Its files are kept.', '[data-f="carry"]') }, 'Stop'),
  ];
}

/** ae isn't running, or the builder's AI tool is out of usage. */
export function banners(one, ctx) {
  const down = ctx.down && h('div', { class: 'banner2', role: 'status' }, h('p', {}, h('b', {}, 'ae isn\'t running. '), 'This is how it was. It comes back by itself once ae is started again.'));
  const wait = one && waitsOf(one, ctx).find((w) => w.quiet === 'limit');
  if (!wait || stateOf(one, ctx) !== 'limit') return [down];
  const task = one.task.id, stage = one.stages.find((each) => each.state !== 'done' && each.state !== 'skipped');
  const tool = one.attempts.at(-1)?.tool, name = NAMES[tool] || tool;
  const flight = ctx.now.projects.flatMap((p) => [...p.streams, p.fixes || {}]).flatMap((s) => s.flight || []).find((f) => f.task === task);
  const until = flight?.until ? clock(flight.until * 1000) : '';
  const other = wait.options.find((each) => each.id.startsWith('use '));
  const free = other && ctx.tools.find((each) => each.name === other.id.slice(4) && each.not_held);
  const note = free && `On this laptop, ae can't hold ${free.label} inside its folder.`;
  return [down, h('div', { class: 'banner2' },
    h('p', {}, h('b', {}, `${name}'s usage limit is reached${until && ` until ${until}`}. `), `The ${stage?.plan.role || 'builder'} goes on by itself then, from where it was. `, note),
    h('button', { type: 'button', class: 'btn', 'data-f': 'trynow', disabled: ctx.down, onclick: async () => { tried = ''; followed = task; if (await ctx.tell(() => api.post('carry_on', { task }))) { tried = task; await ctx.refresh(task); ctx.draw(); } } }, 'Try now'),
    other && h('button', { type: 'button', class: 'btn', 'data-f': 'takeover', disabled: ctx.down, onclick: () => { followed = task; return act(ctx, task, () => api.post('answer', { decision: wait.decision, choices: [other.id] }), `${NAMES[other.id.slice(4)] || other.id.slice(4)} takes over.`, '#chat header h1'); } }, `Have ${NAMES[other.id.slice(4)] || other.id.slice(4)} take over`),
    tried === task && h('p', { class: 'quietline', role: 'status' }, `Tried just now: still no usage${until && `, until ${until}`}.`))];
}

/** That another AI tool has this try at it than had the one before. */
export function takenOver(one, attempt) {
  if (!one || !attempt) return '';
  const before = one.attempts.filter((each) => each.stage === attempt.stage && each.role === attempt.role && each.number < attempt.number).at(-1);
  return before && before.tool !== attempt.tool ? `${NAMES[attempt.tool] || attempt.tool} takes over from here.` : '';
}
