// The screen of a piece of work that has no builder's chat: one that waits its turn or gets ready, one that was stopped
// before a builder began, or a small fix that the lead merged. Once a builder has a chat, that opens in its place. It's
// drawn as a chat is, on the design system's layout of a talk (`ui/screens/chat.jsx`).

import * as api from '../api.js';
import { clock, draft, drafts, h, homeless, prose, when, working } from '../kit.js';
import * as screens from './built/screens.js';
import * as work from '../work-rules.js';
import { after, fileList, fold, shut } from './built.js';
import * as asking from './ask.js';
import { talk as leadChat } from './lead-chat.js';
import * as chat from './chat.js';
import { merging, refusesYes } from './chat-rules.js';
import { talk } from './now-rules.js';
import * as stands from './standing.js';

let id = '', ctx = null, merge = false; // `merge`: it's the screen of its merge
let host = null, topped = null; // what it's drawn into, new each time it's opened, and the one that's been put at its top
let sending = false; // what's typed to the lead about a merge is on its way
const sent = new Map(); // task -> what was said of its merge from here, each with the chat and place it has there
let changed = null; // what's different in the files of a merged one, once it has been asked for

/** The chat of whoever builds or draws it, if one has begun. */
export function builderChat(kept, task, more = []) {
  const builds = (a) => a?.task === task && ['builder', 'designer'].includes(a.role); // not a reviewer's
  return [...kept.conversations.values(), ...more].filter((c) => c.attempt && builds(kept.attempts.get(c.attempt))).sort((a, b) => (a.made < b.made ? -1 : 1)).at(-1);
}

export function show(task, context, step = '') {
  if (task !== id || merge !== (step === 'merge')) { changed = null; host = null; shut(); asking.stir(); }
  merge = step === 'merge';
  id = task;
  ctx = context;
  chat.watch(task, context);
  draw();
}

export function leave() {
  if (!id) return;
  id = '';
  host = null;
  screens.chat(null);
  chat.watch('');
}

/** The files of a merged one, each of which opens its changes. */
function files() {
  if (changed === null) {
    const task = id;
    changed = {};
    api.get('files', { task }).then((told) => { if (task === id) { changed = told; draw(); } }, () => { if (task === id) { changed = { problem: 'ae couldn\'t look at what changed.' }; draw(); } });
  }
  return fileList('file:', changed.files || changed.problem ? changed : null, draw);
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

/* ---- the merge, step by step, and what's said of it ---- */

const HOWS = { done: 'done', going: 'now', failed: 'failed', halfway: 'cut off', waiting: 'not yet', skipped: 'left out' };

function mergeSteps(one) {
  const list = work.landingOf(one, { down: ctx.down });
  if (!list.length) {
    const done = one.task.state === 'done';
    const last = one.last_times?.[one.stages.at(-1)?.name];
    return h('p', { class: 'quietline' }, done ? `Merged ${when(Date.parse(one.task.ended))}.` : `Not started.${last ? ` Last time ${work.about(last)} here.` : ''}`);
  }
  const asks = (ctx.now?.waits || []).some((w) => w.task === one.task.id && w.kind === 'merge');
  const ran = one.evidence.findLast((each) => each.kind === 'checks');
  const out = String(ran?.data.said || '').trim();
  return [
    h('ul', { class: 'mergesteps' }, list.map((step) => h('li', { class: step.how },
      h('span', {}, h('b', {}, step.name), step.words ? `, ${step.words}` : '', ' ', h('span', { class: 'muted' }, step.id === 'yes' && asks ? 'waits for you' : HOWS[step.how])),
      h('span', { class: 'muted' }, work.lasted(one, step, Date.now()))))),
    out && fold('mergesaid', 'What the checks said', 'Open', draw, h('pre', { class: 'diff' }, out.split('\n').slice(-40).join('\n'))),
  ];
}

const keyOf = (task) => `merge:${task}`;

/** Merging is ae's own, so what's typed here goes to the lead: to the chat that the work came from. */
async function tellLead(one) {
  const { task } = one, typed = (drafts[keyOf(task.id)] || '').trim(), waits = (ctx.now?.waits || []).filter((w) => w.task === task.id);
  if (!typed || sending || ctx.down) return;
  if (refusesYes(typed, waits)) { ctx.hint('A typed yes isn\'t taken as an answer. Press the answer\'s own button.'); draw(); return; }
  sending = true;
  let entry;
  const done = await ctx.tell(async () => { ({ entry } = await api.post('say', { conversation: task.conversation, text: `About the merge of “${task.title}”: ${typed}`, once: crypto.randomUUID() })); });
  sending = false;
  if (!done) return;
  sent.set(task.id, [...sent.get(task.id) || [], { typed, place: entry.place }]);
  draft(keyOf(task.id), '');
  await chat.load(task.conversation);
  draw();
}

/** What they wrote, and what the lead has answered to each since. */
function saidHere(one) {
  const mine = sent.get(one.task.id) || [];
  const replies = mine.length ? chat.said(one.task.conversation) : [];
  return mine.flatMap((each, i) => [h('div', { class: 'me' }, h('p', {}, each.typed)),
    replies.filter((r) => r.by === 'lead' && r.kind === 'message' && r.place > each.place && !(mine[i + 1] && r.place > mine[i + 1].place))
      .map((r) => h('div', { class: 'reply' }, prose(r.text)))])
    .concat(mine.length ? h('p', { class: 'quietline' }, h('a', { class: 'underlined', href: talk(one.task.conversation), 'data-f': 'leadchat' }, 'Open the lead\'s chat')) : []);
}

function toLead(one) {
  const key = keyOf(one.task.id), words = drafts[key] || '';
  const box = h('textarea', { rows: '1', 'data-f': 'mergebox', 'aria-label': 'Message', placeholder: 'Say something about this merge', value: words,
    oninput: (e) => { draft(key, e.currentTarget.value); draw(); },
    onkeydown: (e) => {
      if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent?.isComposing || e.isComposing || matchMedia('(max-width: 899px)').matches) return;
      e.preventDefault();
      if (!e.repeat) tellLead(chat.works.get(id));
    } });
  const send = h('button', { type: 'button', class: 'send', 'data-f': 'mergesend', disabled: ctx.down || !words.trim(), onclick: () => tellLead(chat.works.get(id)) },
    h('span', { 'aria-hidden': 'true' }, '↑'), h('span', { class: 'unseen' }, 'Send'));
  return h('div', { class: 'box' }, box, h('div', { class: 'to' }, h('div', { class: 'who' }, h('span', {}, 'To the lead')), send));
}

/** Where it's drawn: an element of its own in place of the chat's. */
function hosted() {
  if (host) return host;
  host = h('div', { class: 'ds' });
  const screen = document.getElementById('chat');
  screen.className = 'chat';
  screen.replaceChildren(host);
  return host;
}

export function draw() {
  if (!id) return;
  const one = chat.works.get(id);
  const made = !merge && one && builderChat(ctx.kept, id, one.worker_conversations);
  if (made) { queueMicrotask(() => { if (id) location.replace(talk(made.id)); }); return; }
  screens.chat(hosted(), (pinned) => view(one, pinned));
  asking.drawn();
  if (one) atTop();
}

/** It's read from its top, though the design system's talk starts at its foot: it goes there once it's too long for its
 *  window, which can be as it's drawn or only later, as its files arrive. These watch after the talk's own do, so they
 *  have the last word, that once. */
function atTop() {
  if (topped === host) return;
  topped = host;
  const talk = host.querySelector('.talk');
  if (!talk || !globalThis.ResizeObserver) return;
  const top = () => {
    if (talk.scrollHeight <= talk.clientHeight) return;
    talk.scrollTop = 0;
    for (const each of watching) each.disconnect();
  };
  const watching = [new ResizeObserver(top), new MutationObserver(top)];
  watching[0].observe(talk);
  watching[1].observe(talk, { childList: true, subtree: true });
  globalThis.requestAnimationFrame?.(top);
}

/** What the screen has, as a chat's has it. */
function view(one, pinned) {
  const task = one?.task;
  const stream = task && ctx.kept.streams.get(task.stream);
  const wrap = (inside) => h('div', { class: 'ae-look hosted' }, inside);
  const stage = one?.stages.find((each) => each.plan.role === 'ae')?.id;
  const steps = h('div', { class: one && !one.attempts.length ? 'steps unbegun' : 'steps' },
    one && chat.stepsOf(task.id, null, false, { viewed: chat.looking(task.id)?.stage || (merge ? stage : ''), press: (step) => chat.toStep(task.id, step, merge ? merging(task.id) : '') }));
  const later = one && chat.looking(task.id);
  const waits = (ctx.now?.waits || []).filter((w) => w.task === id && !w.quiet);
  const answered = [...ctx.now?.pressed || [], ...ctx.now?.settled || []];
  const here = ctx.forCards('', { phone: matchMedia('(max-width: 899px)').matches, pinned });
  const tools = (one ? stands.tools(one, context()) : []).filter(Boolean);
  return {
    name: `work:${id}${merge ? ':merge' : ''}`,
    title: [stream && [h('span', { class: 'sep in' }, stream.title), h('span', { class: 'sep', 'aria-hidden': 'true' }, '\u00a0›\u00a0')], h('span', {}, task ? task.title : one === null ? 'ae couldn\'t show this work' : '')],
    actions: tools.length ? tools : null, // none leaves no row for them on a phone
    onBack: () => { location.hash = '#now'; },
    banner: one && stands.banners(one, context()), top: steps,
    talk: wrap([later ? h('p', { class: 'quietline' }, later.words)
      : one && [merge ? [mergeSteps(one), one.doing && h('p', { class: 'quietline' }, working(), ` ${one.doing}`), saidHere(one)] : agreed(one), after(one, ctx, draw),
        asking.cards(waits, (w) => w.task === id && answered.includes(w), here)]]),
    asks: wrap([ctx.hinted && h('p', { class: 'trouble' }, ctx.hinted), one && chat.waitingFor({ task }),
      one && stands.line(one, context(), { chatless: !merge, talk: !merge && task.ticket && (() => leadChat(task.project, ctx, { id: task.ticket, title: task.title })) }),
      merge && !later && one && task.conversation && toLead(one)]),
    box: null, beside: null,
  };
}

const context = () => chat.context();
