// A chat: its header with tabs, the talk, what's asked under it and the box. The parts are made once and filled again,
// so that what's being typed stays. Whatever an agent wrote goes in as text, never as HTML.

import * as api from '../api.js';
import { about } from './lead-chat.js';
import * as built from './built.js';
import { clock, draft, drafts, h, homeless, prose, redraw, when } from '../kit.js';
import * as rules from '../rules.js';
import * as screens from './built/screens.js';
import { many } from '../rules.js';
import { flat, landingNow, over, testsBeside } from '../work-rules.js';
import * as says from './chat-rules.js';
import { tryIt } from './design.js';
import * as flows from './flow.js';
import * as oneline from './oneline.js';
import * as flowSays from './flow-rules.js';
import * as setup from './setup.js';
import { bring, chevron, working } from './moves.js';
import { need, waiting as waitingNow } from './now-rules.js';
import * as asking from './ask.js';
import { pane } from './plan.js';
import * as stands from './standing.js';
import { builderChat } from './work.js';
import { isLong } from './sheet.js';

const MOST = 100; // entries fetched at a time
const talks = new Map(); // conversation -> what was said in it
const once = new Map(); // conversation -> the key of what's being sent, so that a second try isn't a second message
const open = new Set();
export const works = new Map(); // task -> /api/work of it, or null if it couldn't be had
const fetching = new Map(), stale = new Set(); // the tasks asked for now, and those that changed meanwhile
const shots = new Map(); // task and picture -> its address, '' if it's gone, null while it's fetched
let watched = ''; // the piece of work whose own screen is open, which has no chat
let gone = ''; // a chat that ae couldn't give
let ctx = null, id = '', parts = null, seenAt = new Map(), sheet = false, picked = '', wanted = ''; // `wanted`: the plan the address names
let ahead = ''; // a step that nobody is at, that was tapped to look at
let tried = null, trying = false; // the review that was just tried again, with how often it had met a limit, and whether a press is on its way
let onPage = null; // a phone's "Page" tab, of a builder's chat. null until it's known whether there's a picture to open on
// The long question that was picked to be read beside the talk, and whether a phone has it in the talk's place.
let reading = '', onRead = false;
let counted = ''; // which of a builder's counts is open beside the talk
// The list of commands: whether the button opened it, whether Escape shut it, and the marked one.
const list = { slash: false, shut: false, mark: 0 };

/** The newest picture ae took of the page that a builder is making, if there's one. */
const shotOf = (it) => (it?.task && works.get(it.task.id)?.pictures?.at(-1)) || null;

/** What the page draws itself inside what React draws: `build` runs once that's on the screen. */
const host = (name, build, cls = 'ae-look hosted') => h('ae-host', { name, class: cls, build });
/** A turning mark, and an arrow that opens. */
const turning = () => host('turning', working, 'ae-look inline');
const arrow = (shown) => host('arrow', () => chevron(shown), 'ae-look inline');
/** An agent's words, which may still be arriving. */
const reply = (text, options, who) => h('ae-reply', { who }, host('words', () => [...prose(text, options).childNodes], 'prose'));

const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);

/* ---- what was said ---- */

async function fetchTalk(conversation, before) {
  const talk = talks.get(conversation) || { entries: new Map(), decisions: new Map(), earlier: 0, more: false, there: false };
  talks.set(conversation, talk); // before it's asked for, so that nothing said meanwhile is lost
  const part = await api.get('conversation', { id: conversation, most: MOST, ...(before && { before }) });
  for (const one of part.entries) if (!talk.entries.has(one.id)) talk.entries.set(one.id, one);
  // Whose a worker's chat is, which the page doesn't have once the work is over.
  for (const [name, rows] of Object.entries(part.of || {})) for (const one of rows) if (!ctx.kept[name].has(one.id)) ctx.kept[name].set(one.id, one);
  for (const one of part.decisions) hear(talk, one);
  Object.assign(talk, { earlier: part.earlier, more: part.more, there: true });
}
const hear = (talk, one) => { const had = talk.decisions.get(one.id); if (!had || !(had.rev > one.rev)) talk.decisions.set(one.id, one); };

export function merge(changes) {
  for (const one of [...changes.entries || [], ...changes.worker_entries || []]) talks.get(one.conversation)?.entries.set(one.id, one);
  for (const one of [...changes.decisions || [], ...changes.switches || [], ...changes.opened || []]) { const talk = talks.get(one.conversation); if (talk) hear(talk, one); }
  const task = watched || (id && look()?.task?.id);
  if (task) fetchWork(task);
}
/** The screen of a piece of work is open, or with no `task` none is. */
export function watch(task, context) {
  watched = task;
  if (context) ctx = context;
  if (task) fetchWork(task);
}
/** What the line and the buttons of a piece of work go by. */
export const context = () => ({ kept: ctx.kept, now: ctx.now, down: ctx.down, tell: ctx.tell, draw: ctx.draw, refresh: fetchWork, tools: ctx.forCards('').tools });
/** After ae was away, what was said meanwhile is fetched again. */
export function forget() { talks.clear(); works.clear(); built.forget(); gone = ''; }

/** Has what was said in a chat, also where it isn't the one on screen. */
export const load = (conversation) => ctx.tell(() => fetchTalk(conversation));
export const said = (conversation) => [...talks.get(conversation)?.entries.values() || []].sort((a, b) => a.place - b.place);

/* ---- the steps of a builder's work ---- */

export function fetchWork(task) {
  if (fetching.has(task)) { stale.add(task); return fetching.get(task); }
  const done = fetchNow(task);
  fetching.set(task, done);
  return done;
}
async function fetchNow(task) {
  const had = works.get(task)?.pictures?.at(-1)?.picture, said = JSON.stringify(works.get(task)?.review);
  try {
    do { stale.delete(task); works.set(task, { ...flat(await api.get('work', { id: task })), asked: Date.now() }); } while (stale.has(task));
  } catch {
    if (!works.has(task)) works.set(task, null); // the next change asks again
  }
  fetching.delete(task);
  if (watched === task || !id) { ctx.draw(); return; }
  // A builder's chat that's just been opened, with no picture: its talk it is, also once one comes.
  const undecided = onPage === null && look()?.task?.id === task;
  if (undecided) onPage = Boolean(works.get(task)?.pictures?.length);
  // A first or a newer picture changes the tabs too, and news of the review changes the talk and what's under it.
  if (undecided || works.get(task)?.pictures?.at(-1)?.picture !== had || JSON.stringify(works.get(task)?.review) !== said || look()?.task?.id === task) draw();
}

/** `pick` makes each step a button: `viewed` is the stage that's on screen, and `press` is given the step. */
export function stepsOf(task, trouble, counted = false, pick = null) {
  const one = task && works.get(task);
  const question = one && ctx.now?.waits.filter((w) => w.task === task && !w.quiet && (w.kind !== 'work' || one.task.base)).at(-1);
  const until = trouble?.how === 'limit' && trouble.until ? clock(trouble.until * 1000) : '';
  const shown = one ? says.steps(one, { down: ctx.down, question, until, clock: when }) : null;
  const skipped = shown?.list.filter((step) => step.how === 'skipped') || [];
  // What a screen reader hears before a step's name, as its bar says it to the eye.
  const stands = (step) => ({ done: 'Done: ', unsure: 'Done: ', waiting: 'Not started: ', skipped: 'Left out: ', going: 'Now: ' })[step.how] || '';
  // Done or dropped work is at no step.
  const still = shown && !shown.list.some((step) => step.current);
  return shown && [
    h('ol', { 'aria-label': 'Steps', class: still ? 'still' : '' }, shown.list.map((step) => {
      const viewed = pick?.viewed === step.stage;
      const inside = [h('span', { class: 'seg', 'aria-hidden': 'true' }),
        h('span', { class: 'unseen' }, stands(step)),
        h('span', { class: 'label' }, h('b', {}, step.name), ' ', h('span', { class: `words ${step.cls}` }, step.words || ''))];
      return h('li', { class: `${step.how}${step.current ? ' current' : ''}${viewed ? ' viewed' : ''}`, 'aria-current': step.current ? 'step' : null },
        pick ? h('button', { type: 'button', 'data-f': `step:${step.id}`, 'aria-pressed': String(viewed), onclick: () => pick.press(step) }, inside) : inside);
    })),
    // A phone has room for one step's words under the bar. With one, the skipped ones are named by themselves, and
    // without one, every step is listed with how it went.
    still && h('div', { class: 'went', 'aria-hidden': 'true' }, shown.list.map((step) => h('p', {},
      `${step.name}: `, h('span', { class: `words ${step.cls}` }, step.words || (step.how === 'waiting' ? 'not started' : 'done'))))),
    !still && skipped.length > 0 && h('p', { class: 'skips', 'aria-hidden': 'true' }, skipped.map((step) => `${step.name} ${step.words}`).join(' · ')),
    !counted && shown.tests.map((run) => h('p', { class: `words ${run.cls}` }, `${run.name}: ${run.words}`)),
  ];
}

/** Goes to who was at a step: their chat, or the merge's screen. One that nobody was at only says so. */
export function toStep(task, step, here) {
  const one = works.get(task);
  const to = step.role === 'ae' ? says.merging(task) : one && says.agentOf(one, step.stage);
  ahead = to ? '' : step.stage;
  if (to && to !== here) location.replace(step.role === 'ae' ? to : says.talk(to));
  else ctx.draw();
}
/** The stage that was tapped and has nobody, with what's said of it. Once somebody is at it, theirs opens. */
export function looking(task) {
  const one = ahead && works.get(task);
  const begun = one && says.agentOf(one, ahead);
  if (begun) { ahead = ''; queueMicrotask(() => location.replace(says.talk(begun))); return null; }
  const step = one && says.steps(one, { down: ctx.down })?.list.find((each) => each.stage === ahead);
  return step ? { stage: ahead, words: says.noAgent(step, one.last_times?.[step.key]) } : null;
}
const drawSteps = (it) => {
  const task = it?.task?.id;
  const pick = task && { viewed: looking(task)?.stage || it.attempt?.stage, press: (step) => toStep(task, step, it.conv.id) };
  redraw(parts.steps, stepsOf(task, it?.trouble, it?.attempt?.role === 'builder', pick || null)); // a builder's counts say how the tests are
};

/* ---- a review that isn't simply the first one's ---- */

/** Why, as ae words it, and whether it waits: nothing once the work is over, or while ae isn't running. */
function reviewOf(it) {
  const one = it.task && works.get(it.task.id);
  return one && !ctx.down && !over(one) && one.review?.line ? one.review : null;
}

/** While it waits: try whoever it waits for now, or have the other tool do it, if there is one. */
export function waitingFor(it) {
  const review = reviewOf(it);
  if (!review?.waits) return null;
  const task = it.task.id, hand = { claude: 'Claude', codex: 'Codex' }[review.other];
  const until = /waits until (.+)$/.exec(review.step)?.[1];
  const ask = (act, given, after) => async () => {
    trying = true; tried = null; draw();
    const done = await ctx.tell(() => api.post(act, given));
    trying = false; tried = done ? after : null;
    fetchWork(task);
    draw();
  };
  const choice = (f, run, words) => h('button', { type: 'button', class: 'btn', 'data-f': f, disabled: trying, onclick: run }, words);
  const again = tried?.stage === review.stage && review.tries > tried.tries; // only once the new try has met a limit too
  return [again && h('p', { class: 'quiet-line', role: 'status' }, `Tried just now: still no usage${until ? `, until ${until}` : ''}.`),
    h('div', { class: 'do' }, choice('trynow', ask('try_now', { task }, { stage: review.stage, tries: review.tries }), 'Try now'),
      hand && choice('handover', ask('review_with', { task, tool: review.other, stage: review.stage }, null), `Have ${hand} review this one`))];
}

// What ae itself is doing isn't kept, so nothing tells of it: it's asked.
setInterval(() => {
  const it = id && ctx && !ctx.down && !document.hidden && look(), task = watched || it?.task?.id, one = task && ctx && !ctx.down && !document.hidden && works.get(task);
  if (!one) return;
  if (landingNow(one) || (!over(one) && (!['owner', 'running'].includes(one.next.do) || testsBeside(one)))) fetchWork(task);
  else if (!over(one) && it) drawSteps(it); // how long it has taken
}, 2000);

/* ---- opening and leaving ---- */

/** Shows the question `at` which the chat was opened, and puts the keyboard there. */
function point(at) {
  if (!at) return;
  if (ctx.now?.waits.some((w) => w.decision === at && w.kind === 'plan')) showPlan(at);
  const el = document.querySelector(`[data-ask="${CSS.escape(at)}"]`) || document.querySelector(`[data-brief="${CSS.escape(at)}"]`);
  el?.scrollIntoView({ block: 'center' });
  el?.focus({ preventScroll: true });
}

export async function show(conversation, context, plan = '', at = '') {
  ctx = context;
  const changed = conversation !== id;
  if (changed) Object.assign(list, { slash: false, shut: false, mark: 0 });
  if (changed || plan !== wanted) { sheet = false; onPage = null; picked = tried = reading = counted = ahead = ''; onRead = false; built.shut(); asking.stir(); }
  id = conversation;
  wanted = plan;
  if (at) reading = at; // a long one is opened beside the talk, and a phone shows the talk where it's asked
  if (!changed && talks.get(id)?.there) {
    const task = look()?.task;
    if (task) fetchWork(task.id);
    draw();
    return point(at);
  }
  if (changed) {
    build();
    oldDraft(id);
    parts.box.value = drafts[keyOf(id)] || '';
    grow();
  }
  draw();
  if (!talks.get(id)?.there) {
    if (!await ctx.tell(() => fetchTalk(conversation))) gone = conversation;
    if (!ctx.down) api.post('opened', { conversation: id }).catch(() => {});
  }
  if (id !== conversation) return;
  draw();
  const task = look()?.task;
  if (task) fetchWork(task.id);
  toFoot();
  point(at);
}

export function leave() {
  id = wanted = '';
  parts = null;
  screens.chat(null);
}

/* ---- the frame of it, made once per chat ---- */

let narrow = null;

/** Whether the pane is on the screen, to have the stream's open questions at its bottom. A phone's is once its tab is
 *  pressed. */
const paned = (it) => says.hasPane(it) && (!narrow.matches || sheet);

function build() {
  const box = h('textarea', { rows: '1', 'data-f': 'box', 'aria-label': 'Message' });
  box.addEventListener('input', () => { Object.assign(list, { slash: false, shut: false, mark: 0 }); draft(keyOf(id), box.value); once.delete(id); if (ctx.hinted) ctx.hint(''); grow(); foot(); });
  box.addEventListener('keydown', (e) => {
    if (e.isComposing) return;
    const some = offered().length, move = { ArrowDown: 1, ArrowUp: -1 }[e.key];
    if (some && move) { e.preventDefault(); list.mark = (marked(some) + move + some) % some; return foot(); }
    if (some && e.key === 'Escape') { e.preventDefault(); Object.assign(list, { slash: false, shut: true }); return foot(); }
    if (e.key !== 'Enter' || e.shiftKey || (!some && matchMedia('(max-width: 899px)').matches)) return;
    e.preventDefault();
    if (!e.repeat) send();
  });
  box.addEventListener('blur', () => { if (document.activeElement !== box && offered().length) { Object.assign(list, { slash: false, shut: true }); foot(); } });
  parts = { host: h('div', { class: 'ds' }), steps: h('div', { class: 'steps' }), counts: h('div', { class: 'countsrow' }), banner: h('div', { class: 'banners' }), flow: h('div', { class: 'flowtop' }), writeup: h('section', { class: 'writeup' }), pictured: h('div', {}), about: h('div', {}), kept: h('div', {}), commands: h('div', {}), box, foot: h('div', { class: 'to' }) };
  // The box is made once and kept, so that nothing typed in it is lost.
  parts.composer = h('div', { class: 'composer box' }, parts.about, box, parts.foot);
  // A phone's plan takes the talk's place, so what's asked goes elsewhere there.
  if (!narrow) {
    narrow = matchMedia('(max-width: 899px)');
    narrow.addEventListener?.('change', draw);
    addEventListener('resize', () => sheet && draw()); // the header above a phone's plan may wrap anew
  }
  const chat = document.getElementById('chat');
  chat.className = 'chat';
  chat.replaceChildren(parts.host);
}
/** The talk, which scrolls, once it's drawn. */
const talkBox = () => parts?.host.querySelector('.talk');
const toFoot = () => { const talk = talkBox(); if (talk) talk.scrollTop = talk.scrollHeight; };
function grow() {
  parts.box.style.height = 'auto';
  parts.box.style.height = `${Math.min(parts.box.scrollHeight, 160)}px`;
}

/* ---- what's true of the chat now ---- */

function look() {
  const had = ctx.kept.conversations.get(id);
  if (!had) return null;
  const { conv, plans: allPlans } = says.asListed(had, [...ctx.kept.streams.values()], [...ctx.kept.plans.values()], wanted);
  const talk = talks.get(id);
  const entries = [...talk?.entries.values() || []].sort((a, b) => a.place - b.place);
  const decisions = talk?.decisions || new Map();
  const attempt = conv.attempt && ctx.kept.attempts.get(conv.attempt);
  const task = attempt && ctx.kept.tasks.get(attempt.task);
  const session = [...ctx.kept.sessions.values()].filter((one) => one.conversation === id).at(-1);
  const flight = task && ctx.now?.projects.flatMap((p) => [...p.streams, p.fixes || {}]).flatMap((s) => s.flight || []).find((f) => f.task === task.id);
  // A builder's own chat goes by its own agent: the work may be at another's step by now.
  const working = !ctx.down && (session?.state === 'working' || (!conv.attempt && flight?.state === 'working'));
  const conversations = [...ctx.kept.conversations.values()];
  const asks = (ctx.now?.waits || []).filter((w) => !w.quiet);
  const waits = ctx.now ? says.waitsHere(asks, conv, conversations, allPlans, task?.id) : [];
  const answered = ctx.now ? [...ctx.now.pressed, ...ctx.now.settled] : [];
  const plan = says.planFor(conv, allPlans, wanted);
  const headed = says.selected(conv, plan, wanted);
  const stream = headed && ctx.kept.streams.get(headed);
  // A builder's chat isn't tied to a stream: its piece of work is.
  const home = task?.stream && ctx.kept.streams.get(task.stream);
  // How the building goes, beside the chat: of the stream the plan is of, which the chat may not be tied to.
  const of = plan?.stream || conv.stream;
  const shown = of && ctx.now && says.progress(ctx.now, of);
  const planAsks = says.planQuestions(ctx.now?.waits || [], waits, conv, wanted);
  // And those of the plan that were just answered, whose line stays where the question was pinned.
  const answeredHere = says.waitsHere(answered, conv, conversations, allPlans, task?.id);
  const planSaid = says.planQuestions(answered, answeredHere, conv, wanted);
  const asked = says.asked(planAsks, picked, wanted && plan?.id);
  // Whose questions the pane has: the stream of the plan that's on the screen in it.
  const onScreen = asked ? allPlans.find((one) => one.id === asked.about.plan) : plan;
  const of_ = onScreen ? onScreen.stream : conv.stream;
  const others = (list, here) => says.pinned(list, here, conv, of_).filter((w) => !planAsks.includes(w));
  return {
    conv, flow: ctx.now?.flows?.find((one) => one.conversation === id) || null, talk, entries, decisions, task, attempt, flight, working, stream, home, shown, conversations, waits, plan, allPlans,
    trouble: rules.trouble(entries),
    list: rules.items(entries, decisions, working),
    // The plan's own question and the stream's others are pinned beside the talk, the rest are under it.
    planAsks, planSaid, asked, answeredHere,
    pinned: others(asks, waits).filter((w) => !isLong(w)),
    long: [...new Set([...waits, ...others(asks, waits)])].filter(isLong),
    pinnedSaid: others(answered, answeredHere),
    /** Whether a line about an answer is the plan's own. */
    isPlans: (w) => w.kind === 'plan' && (w.about.plan === plan?.id || w.conversation === (planAsks[0] || planSaid[0])?.conversation),
  };
}

/** What's typed to a builder is kept with the piece of work, as each try of it has a chat of its own. */
function keyOf(conversation) {
  const attempt = ctx.kept.attempts.get(ctx.kept.conversations.get(conversation)?.attempt);
  return attempt?.role === 'builder' ? `task:${attempt.task}` : conversation;
}
/** The page before kept what was typed to whoever is at a step under the step's own name. */
function oldDraft(conversation) {
  const old = `w-${ctx.kept.attempts.get(ctx.kept.conversations.get(conversation)?.attempt)?.stage}`;
  if (!drafts[old]) return;
  draft(keyOf(conversation), [drafts[keyOf(conversation)], drafts[old]].filter(Boolean).join('\n'));
  draft(old, '');
}
/** A later try of the work has this builder's place. */
const superseded = (it) => it.attempt?.role === 'builder' && [...ctx.kept.attempts.values()].some((one) => one.task === it.attempt.task && one.role === 'builder' && one.number > it.attempt.number);
const closed = (it) => Boolean(it.task) && ['ended', 'merged'].includes(stands.stateOf(works.get(it.task.id), context()));

/** Nobody is at the builder's work, so what's typed to it is kept until somebody is. */
const idle = (it) => Boolean(it.task) && stands.IDLE.includes(stands.stateOf(works.get(it.task.id), context()));
const canSend = (it) => !ctx.down && !says.finished(it.attempt) && !superseded(it) && !closed(it) && !idle(it) && (!it.trouble || it.trouble.how === 'limit');

/* ---- the header ---- */

const atWork = (conversation) => !ctx.down && [...ctx.kept.sessions.values()].filter((one) => one.conversation === conversation).at(-1)?.state === 'working';

/** What the header has: its title, where it's from, the other chats and what can be done. */
function header(it) {
  const { conv } = it;
  // The tabs are of the chat's own stream, so there are none while it's read for another.
  const tabs = it.stream && it.stream.id !== conv.stream ? [] : says.tabs(conv, it.conversations, it.allPlans);
  // A chat in which a new stream is being planned goes by the plan's outcome, as in the list.
  const name = it.task ? it.task.title : it.stream ? it.stream.title : (it.plan && !it.plan.stream && it.plan.content.outcome) || says.namesApart(it.conversations, [...ctx.kept.streams.values()]).get(conv.id) || conv.title || 'New chat';
  const one = it.task && works.get(it.task.id);
  const came = ctx.backFrom('chat', '#chats');
  const up = it.home && { href: says.talk(says.mainChat(it.home.id, it.conversations, it.allPlans)?.id || id), 'data-f': 'crumb' };
  // The open chat says it in its talk.
  const label = (one, n) => [one.id !== id && atWork(one.id) && [turning(), h('span', { class: 'unseen' }, 'At work: ')], n === 0 ? 'Main' : one.title || 'Side chat'];
  const links = tabs.length > 1 && tabs.map((one, n) => h('a', { href: says.talk(one.id), 'data-f': `tab:${one.id}`, 'aria-current': one.id === id ? 'page' : null }, label(one, n)));
  const nav = (inside) => h('nav', { class: 'chattabs', 'aria-label': 'Chats of this stream' }, inside);
  // On a phone the one "+" says nothing more, as the tabs stand beside it.
  // A feature's chat keeps to its steps, as drawn, so no side chat is started from it.
  const plus = it.stream && !it.task && !ctx.down && it.flow?.kind !== 'feature' && press('plus', () => ctx.start(conv.project, it.stream.id), 'plus', h('span', { 'aria-hidden': 'true' }, '+'),
    links || narrow.matches ? h('span', { class: 'unseen' }, 'Another chat about this') : h('span', {}, ' Side chat'));
  const planOpen = (cls, ...words) => h('button', { type: 'button', 'data-f': 'planopen', class: cls, 'aria-current': narrow.matches && sheet ? 'page' : null, onclick: () => { sheet = true; onPage = false; asking.stir(); draw(); } }, ...words);
  const flow = it.flow;
  const kind = flow && `${flowSays.kindOf(flow)}, ${ctx.kept.projects.get(conv.project)?.name || ''}`;
  // After its interview a feature says which end it is, and that opens where it says why and can be changed.
  const which = flow?.kind === 'feature' && flow.face && flow.at !== 'interview' && press('which', () => flows.open(flow, 'interview', draw), 'underlined which', flow.face === 'back' ? 'Back end only' : 'Front end');
  const holds = flow?.at && !ctx.down && press('pauseflow', () => flows.pause(flow, ctx), 'underlined holds', flow.paused ? 'Continue' : 'Pause');
  const tools = [
    ...(one ? stands.tools(one, context()) : []),
    says.canPutAway(conv, it.conversations, it.allPlans) && !ctx.down && press('away', () => ctx.tell(() => api.post('put_away', { conversation: id, away: !conv.away })), 'underlined', conv.away ? 'Bring back' : 'Put away'),
  ].filter(Boolean);
  const back = () => { ctx.wentBack(); location.hash = came; };
  if (narrow.matches) {
    // How many wait, what can be done, and the tabs. The tab of this chat goes back to its talk from the plan or the page.
    const waiting = ctx.now ? waitingNow(ctx.now) : 0;
    const asks = says.planCount(it.planAsks, it.pinned);
    const shot = shotOf(it), viewing = sheet || onRead || counted || (onPage && shot);
    const toTalk = (e) => {
      if (!viewing) return;
      e.preventDefault();
      sheet = onPage = onRead = false;
      counted = '';
      asking.stir();
      draw();
      if (shot) toFoot();
    };
    const tab = (one, words) => h('a', { href: says.talk(one), 'data-f': `tab:${one}`, 'aria-current': one === id && !viewing ? 'page' : null, onclick: one === id ? toTalk : null }, words);
    const readTab = it.long.length > 0 && !says.hasPane(it) && h('button', { type: 'button', 'data-f': 'toanswer', 'aria-current': onRead ? 'page' : null, onclick: () => { onRead = true; onPage = false; counted = ''; asking.stir(); draw(); } }, 'To answer');
    const opener = says.hasPane(it) && planOpen('planopen', asks > 0 && h('span', { class: 'reddot', 'aria-hidden': 'true' }), h('span', {}, asks ? `Plan, ${many(asks, 'question')}` : 'Plan'));
    const pageTab = shot && h('button', { type: 'button', 'data-f': 'page', 'aria-current': onPage ? 'page' : null, onclick: () => { onPage = true; counted = ''; asking.stir(); draw(); } }, 'Page');
    return {
      title: name, onBack: back,
      from: (up || kind) && [up && h('a', { class: 'link up', ...up }, it.home.title), kind && h('span', { class: 'kind' }, kind), which],
      tabs: (links || plus || shot || opener || readTab) && h('nav', { class: 'tabs', 'aria-label': 'Chats of this stream' }, links ? tabs.map((one, n) => tab(one.id, label(one, n))) : tab(id, 'Talk'), pageTab, readTab),
      actions: [plus, opener, waiting > 0 && h('a', { class: 'link needs nwait', href: '#now', 'data-f': 'waiting' }, h('span', { class: 'reddot', 'aria-hidden': 'true' }), h('span', {}, `${waiting} wait`)), holds, tools],
    };
  }
  return {
    title: [up && [h('a', { class: 'crumb', ...up }, it.home.title), h('span', { class: 'sep', 'aria-hidden': 'true' }, ' › ')], name],
    from: (kind || which) && [kind && h('span', { class: 'kind' }, kind), which],
    tabs: links && h('nav', { class: 'tabs', 'aria-label': 'Chats of this stream' }, links),
    actions: [plus, says.hasPane(it) && planOpen('underlined planopen', 'The plan'), holds, tools],
  };
}

/** Opens the pane on the plan that was asked for. */
function showPlan(decision) {
  picked = decision;
  sheet = true;
  asking.stir();
  draw();
}

/* ---- the talk ---- */

const toggle = (key) => () => { if (!open.delete(key)) open.add(key); draw(); };
/** Has the lead look again at what's in its way. */
const again = (words) => !ctx.down && h('button', { type: 'button', class: 'btn', 'data-f': 'again', onclick: () => ctx.tell(() => api.post('again', { conversation: id })) }, words);

function question(it, one, ask) {
  const d = one.decision;
  const about = d.kind === 'plan' ? d.about.outcome : d.question;
  // Just answered: its line with Undo, where the question stands in the talk.
  const [lines] = asking.cards([], (w) => w.decision === d.id, ask({ named: d.kind === 'question' && d.question }));
  // A plan from a plain chat that was started as a new feature goes on in a chat of its own.
  const on = d.outcome?.feature && h('a', { class: 'underlined', href: says.talk(d.outcome.feature), 'data-f': `feature:${d.id}` }, 'Open it');
  if (lines.length) return on ? [...lines, h('p', { class: 'quiet-line' }, on)] : lines;
  if (d.state === 'open') {
    if (ctx.now?.waits.some((w) => w.decision === d.id && w.quiet)) return null;
    if (!it.waits.some((w) => w.decision === d.id)) return h('p', { class: 'quiet-line' }, about, ' · waits for you');
    const planned = d.kind === 'plan' && !it.task;
    const atSide = paned(it) && [...it.pinned, ...it.planAsks].some((w) => w.decision === d.id);
    // On a laptop a long one is opened from here, as a plan can have the place beside the talk.
    const long = !narrow.matches && it.long.find((w) => w.decision === d.id);
    return h('p', { class: 'quiet-line' }, about, ' · ', planned ? press(`needs:${d.id}`, () => showPlan(d.id), 'link needs underlined', 'needs you')
      : long ? press(`read:${d.id}`, openIt(long), 'link needs underlined', 'waits beside') : atSide ? 'waits beside' : 'waits below');
  }
  if (d.state === 'withdrawn') return h('p', { class: 'quiet-line' }, `Not answered: ${about}`);
  // Where they said no to the folder, there's no lead until they're asked again.
  const refused = d.kind === 'trust' && d.choices?.[0] === 'no' && [...it.decisions.values()].filter((each) => each.kind === 'trust').sort((a, b) => (a.asked < b.asked ? -1 : 1)).at(-1) === d;
  if (refused) return h('div', { class: 'trouble' }, h('p', {}, `You don't trust ${d.about.folders.map(homeless).join(', ')}, so there's no lead here. What you write is kept.`), again('Ask me again'));
  const answered = h('p', { class: 'quiet-line said' }, says.answeredLine(d, one.also), on && [' · ', on]);
  if (d.kind !== 'switch' || !d.about.page_command || !rules.switched(it.decisions.values(), d.project).some((yes) => yes.id === d.id)) return answered;
  return [answered, host(`setup:${d.id}`, () => setup.card(d, { down: ctx.down, tell: ctx.tell, draw }))];
}

/** What came of a step. Where ae kept a file shut, that's said in ae's words, whatever was printed. */
function cameOf(step) {
  const kept = rules.keptShut(step);
  if (!kept) return step.out && h('pre', {}, step.out);
  return h('p', {}, 'Read nothing. ae kept ', h('code', {}, kept), ' shut. By its name it may hold sign-ins or keys. ae doesn\'t let the lead read such files in a folder that you opened for it.');
}

function item(it, one, ask) {
  if (one.k === 'me') return h('div', { class: 'me' }, h('p', {}, one.text));
  if (one.k === 'lead') return reply(one.text, { live: one.live, copy: one.id });
  if (one.k === 'act') {
    const last = one.steps.at(-1);
    const head = one.live ? (last ? `${rules.DOING[last.what] || 'Using'} ${rules.oneLine(last.about).slice(0, 80)}` : 'Thinking') : rules.sumUp(one.steps);
    const shown = open.has(one.id);
    return h('div', { class: 'steps-line' },
      h('button', { type: 'button', class: 'quiet', 'data-f': `act:${one.id}`, 'aria-expanded': String(shown), onclick: toggle(one.id) }, head),
      shown && h('ol', {}, one.steps.map((step) => h('li', {}, h('b', {}, rules.DID[step.what] || 'Used'), ' ', step.about, cameOf(step)))));
  }
  if (['ask', 'set', 'kept', 'work'].includes(one.k)) return question(it, one, ask);
  if (one.k === 'held') return [reply(one.text, {}), host(`held:${one.held.id}`, () => oneline.card(one.held, ctx))];
  if (['designs', 'shown', 'dropped', 'picked'].includes(one.k)) {
    const set = ctx.kept.design_sets.get(one.set);
    return h('p', { class: 'quiet-line' }, one.k === 'designs' ? 'There are designs to try.' : `Designs ${one.k === 'picked' ? 'picked up' : one.k}.`, ' ',
      set && press(`designs:${one.id}`, () => tryIt(set, one.key), 'underlined', set.designs.length > 1 ? 'Try them' : 'Try it'));
  }
  if (one.k === 'asked') { // a worker's brief, which is long: shut until it's asked for
    const shown = open.has(one.id);
    return h('div', { class: 'steps-line' }, h('button', { type: 'button', class: 'quiet', 'data-f': `asked:${one.id}`, 'aria-expanded': String(shown), onclick: toggle(one.id) }, 'What it was told'), shown && h('pre', {}, one.text));
  }
  if (one.k === 'fresh') {
    const shown = open.has(one.id);
    return [h('p', { class: 'quiet-line' }, 'A new lead starts here. Everything said so far stays on this page.'),
      one.told && h('div', { class: 'steps-line' }, h('button', { type: 'button', class: 'quiet', 'data-f': `told:${one.id}`, 'aria-expanded': String(shown), onclick: toggle(one.id) }, 'What it was told', arrow(shown)), shown && h('pre', {}, one.told))];
  }
  // What a developer of a flow's step says is kept with the line that says what came of it.
  if (one.k === 'flow' && one.said) return [h('p', { class: 'quiet-line' }, one.text), reply(one.said, undefined, one.who || 'Developer')];
  return h('p', { class: 'quiet-line' }, one.text || (one.how === 'interrupted' ? 'You stopped it.' : one.how === 'ae stopped' ? 'Cut off when ae stopped.' : 'It stopped before it had answered.'));
}

/** What was found as planning began here, each where it happened in the talk. */
function lookedAt(it) {
  const yeses = rules.switched(ctx.kept.decisions.values(), it.conv.project);
  const found = yeses.filter((yes) => yes.about.page_command && yes.outcome.see?.planning === id)
    .map((yes) => ({ at: Date.parse(yes.outcome.see.since), block: host(`planning:${yes.id}`, () => setup.planning(yes, { down: ctx.down, tell: ctx.tell, draw })) }));
  if (it.plan && ctx.now?.noscreen?.includes(it.conv.project)) {
    found.push({ at: Date.parse(it.plan.made), block: host('noscreen', () => setup.noScreen()) });
  }
  return found;
}

/** Each part of the talk is named for what it shows, so that an update keeps what's scrolled or opened in it. */
const called = (name, block) => h('ae-block', { name }, block);

function inTalk(it, ask) {
  const all = says.inShort(it.list).map((one) => ({ at: one.at, block: called(`said:${one.id}`, item(it, one, ask)) }));
  for (const one of lookedAt(it)) {
    const later = all.findIndex((each) => each.at > one.at);
    all.splice(later < 0 ? all.length : later, 0, { at: one.at, block: called(`seen:${one.at}`, one.block) });
  }
  return all.map((one) => one.block);
}

function talkOf(it, ask) {
  const waiting = rules.waiting(it.entries);
  const reads = !ctx.down && flowSays.atWork(it.flow);
  const later = it.task && looking(it.task.id);
  if (later) return h('p', { class: 'quiet-line' }, later.words);
  return [
    it.talk?.more && press('earlier', () => ctx.tell(() => fetchTalk(id, says.firstPlace(it.entries))), 'underlined', 'Earlier'),
    !it.talk?.there && h('p', { class: 'quiet-line' }, ctx.down ? 'ae isn\'t running.' : ''),
    inTalk(it, ask),
    reviewOf(it) && h('p', { class: 'quiet-line' }, h('b', {}, reviewOf(it).line)),
    it.task && stands.takenOver(works.get(it.task.id), it.attempt) && h('p', { class: 'quiet-line' }, stands.takenOver(works.get(it.task.id), it.attempt)),
    it.attempt?.role === 'builder' && host('after', () => built.after(works.get(it.task?.id), ctx, draw)),
    it.trouble && h('div', { class: 'trouble' }, h('p', {}, it.trouble.text), !it.task && again({ limit: 'Try now', "can't start": 'Try again' }[it.trouble.how] || 'Check again')),
    it.list.length > 0 && rules.canCarryOn(it.list, it.list.at(-1)) && !it.working && !waiting.length && canSend(it)
      && h('p', {}, press('goon', () => ctx.tell(() => api.post('say', { conversation: id, text: 'Carry on where you stopped.', once: crypto.randomUUID() })), 'btn', 'Carry on')),
    waiting.map((entry) => h('div', { class: 'me queued', 'data-f': `waiting:${entry.id}` }, h('p', {}, entry.text),
      // A developer who reads for a flow's step has it as soon as they begin, so it can't be taken back then.
      h('span', { class: 'quiet-line' }, entry.data.developer ? 'Waiting for the lead. The developer has it.'
        : ['Waiting to be read. ', press(`take:${entry.id}`, () => takeBack(entry), 'underlined', 'Take back')]))),
    reads && h('p', { class: 'quiet-line' }, turning(), reads),
    it.working && !ctx.down && h('p', { class: 'quiet-line' }, turning(), 'At work. ', press('stop', () => ctx.tell(() => api.post('stop', { conversation: id })), 'underlined', 'Stop'))];
}

async function takeBack(entry) {
  const at = id;
  if (!await ctx.tell(() => api.post('take_back', { entry: entry.id }))) return;
  talks.get(at)?.entries.delete(entry.id);
  const words = [entry.text, drafts[keyOf(at)]].filter(Boolean).join('\n');
  draft(keyOf(at), words);
  if (at === id) { parts.box.value = words; grow(); }
  draw();
}

/* ---- the box ---- */

/** Only the project's lead takes commands: not a builder, and not a developer who reads for a flow. */
const commanded = (it) => Boolean(it) && !it.task && !flowSays.box(it.flow)?.to;
/** The commands that are listed now. */
function offered() {
  if (!commanded(look())) return [];
  if (list.slash) return says.COMMANDS;
  const names = !list.shut && rules.commandsFor(parts.box.value, says.COMMANDS.map(([name]) => name));
  return names ? says.COMMANDS.filter(([name]) => names.includes(name)) : [];
}
const marked = (some) => Math.min(list.mark, some - 1);

/** Asks the lead what one of them stands for. What was typed to get it goes, and a half-typed message stays. */
async function run([name, , words]) {
  // Only what was typed to get it: a path, or another message that begins with "/", is the owner's.
  const it = look(), at = id, typed = rules.commandsFor(parts.box.value, says.COMMANDS.map(([one]) => one))?.length ? parts.box.value : '';
  const used = () => {
    Object.assign(list, { slash: false, shut: false, mark: 0 });
    if (typed && drafts[keyOf(at)] === typed) draft(keyOf(at), '');
    if (typed && at === id && parts.box.value === typed) { parts.box.value = ''; grow(); }
  };
  if (!it || sending) return;
  if (name === '/fresh' ? ctx.down : !canSend(it)) {
    list.slash = false;
    ctx.hint(`It stays here. Nothing can be sent until ${ctx.down ? 'ae is' : 'the lead is'} back.`);
    return draw();
  }
  if (name === '/fresh' && it.working) { used(); ctx.hint('Once it\'s finished, or after you stop it.'); return draw(); }
  sending = true;
  const done = await ctx.tell(() => (name === '/fresh' ? api.post('fresh', { conversation: at }) : api.post('say', { conversation: at, text: words, once: crypto.randomUUID() })));
  sending = false;
  if (done) { used(); toFoot(); }
  draw();
}

function openList() {
  const listed = offered().length > 0;
  Object.assign(list, { slash: !listed, shut: listed, mark: 0 });
  ctx.hint('');
  parts.box.focus();
  draw();
}

function drawCommands(some) {
  const at = marked(some.length);
  redraw(parts.commands, some.length > 0 && h('ul', { class: 'commands', id: 'commandlist', role: 'listbox', 'aria-label': 'Commands', onmousedown: (e) => e.preventDefault() }, some.map((one, i) => h('li', { id: `command${i}`, role: 'option', 'aria-selected': String(i === at), onclick: () => run(one) }, h('b', {}, one[0]), h('span', {}, one[1])))));
  parts.box.setAttribute('aria-expanded', String(some.length > 0));
  parts.box.setAttribute('aria-autocomplete', 'list');
  if (some.length) { parts.box.setAttribute('aria-controls', 'commandlist'); parts.box.setAttribute('aria-activedescendant', `command${at}`); } else { parts.box.removeAttribute('aria-controls'); parts.box.removeAttribute('aria-activedescendant'); }
}

let sending = false;
async function send() {
  const it = look(), typed = parts.box.value.trim(), at = id, some = offered();
  if (commanded(it) && (list.slash || typed.startsWith('/'))) {
    const one = some.length ? some[marked(some.length)] : says.COMMANDS.find(([name]) => name === typed.toLowerCase());
    if (one) return run(one);
    ctx.hint(says.noCommand(typed));
    return draw();
  }
  if (!it || !typed || sending || !canSend(it)) return;
  if (says.refusesYes(typed, [...it.waits, ...it.planAsks, ...it.pinned])) { ctx.hint('A typed yes isn\'t taken as an answer. Press the answer\'s own button.'); return draw(); }
  const ref = about(at);
  const text = ref ? `About ticket ${ref.ticket}, “${ref.title}”: ${typed}` : typed;
  // The same key for the same words, so that a second try isn't a second message.
  if (once.get(at)?.[0] !== text) once.set(at, [text, crypto.randomUUID()]);
  sending = true;
  const pin = flows.openPin(it.flow); // then it's about that spot of a walkthrough, and not to the lead
  const sent = await ctx.tell(() => (pin ? api.post('flow_pin_say', { flow: it.flow.flow, pin, text: typed, once: once.get(at)[1] })
    : api.post('say', { conversation: at, text, once: once.get(at)[1] })));
  sending = false;
  if (!sent) return;
  once.delete(at);
  if (ref && about(at)?.ticket === ref.ticket) draft(`about:${at}`, '');
  if (drafts[keyOf(at)]?.trim() === typed) draft(keyOf(at), '');
  if (at === id && parts.box.value.trim() === typed) { parts.box.value = ''; grow(); toFoot(); }
  draw();
}

function foot() {
  const it = look();
  if (!it) return;
  parts.composer.hidden = closed(it) || Boolean(it.task && looking(it.task.id));
  const reader = flowSays.box(it.flow, flows.openPin(it.flow));
  const role = it.task && it.attempt && says.roleOf(it.attempt.role);
  const to = role ? `To the ${role}` : reader?.to || 'Lead';
  const hint = reader?.hint || (role ? `Say something to the ${role}` : 'Say something');
  parts.box.placeholder = canSend(it) ? hint : ctx.down || idle(it) ? reader?.hint || 'Say something' : says.finished(it.attempt) ? 'This agent is done. Tell the lead instead' : 'You can write. It can\'t be sent yet';
  const ref = about(id);
  redraw(parts.about, ref && h('p', { class: 'about-line' }, h('span', {}, `About ${ref.ticket}, “${ref.title}”`),
    h('button', { type: 'button', 'data-f': 'noabout', 'aria-label': 'Don\'t write about this ticket', onclick: () => { draft(`about:${id}`, ''); foot(); parts.box.focus(); } }, '×')));
  const kept = ctx.down ? 'What you type is kept. It can be sent once ae is back.' : idle(it) && parts.box.value.trim() && !says.finished(it.attempt) ? `Kept here. It can be sent once the ${role || 'builder'} is at work.` : '';
  redraw(parts.kept, kept && h('p', { class: 'quiet-line', role: 'status' }, kept));
  const some = offered();
  drawCommands(some);
  const slash = commanded(it) && h('button', { type: 'button', class: 'square-btn slash', 'data-f': 'slash', 'aria-label': 'Commands', 'aria-expanded': String(some.length > 0), onmousedown: (e) => e.preventDefault(), onclick: openList }, '/');
  redraw(parts.foot, h('div', { class: 'who' }, slash, h('span', {}, to)), press('send', send, 'send', h('span', { 'aria-hidden': 'true' }, '↑'), h('span', { class: 'unseen' }, 'Send')));
  // A command that's typed out can be pressed also while nothing else can be sent: it says why.
  parts.foot.querySelector('button.send').disabled = !parts.box.value.trim() || !(canSend(it) || (commanded(it) && parts.box.value.startsWith('/') && !ctx.down));
}

/* ---- the plan, and how the building goes ---- */

function planPane(it, long) {
  const has = says.hasPane(it) && !long && (!narrow.matches || sheet);
  if (!has) return null;
  const other = it.asked && it.plan && it.asked.about.plan !== it.plan.id; // picked: the building is of another plan's stream
  // A line about an answer stands in the talk, if it was asked there. A phone's pane takes the talk's place, so it has its own.
  const talked = narrow.matches ? new Set() : talkedIn(it);
  redraw(parts.plan ||= h('div', { id: 'plan', class: 'plan open' }), pane({
    plan: it.plan, stream: (!other && it.shown) || null, waits: it.planAsks, shown: it.asked, here: id,
    mine: (w) => it.isPlans(w) && !talked.has(w.decision),
    streams: paned(it) ? { waits: it.pinned, said: (w) => it.pinnedSaid.includes(w) && !it.isPlans(w) && !talked.has(w.decision) } : null,
  }, ctx.forCards('', { phone: narrow.matches, shut: () => { sheet = false; asking.stir(); draw(); }, pick: showPlan })));
  return { key: 'plan', className: 'plan-host', nodes: parts.plan, size: 'narrow' };
}

const talkedIn = (it) => new Set(it.list.map((one) => one.decision?.id));

/* ---- a builder's page, on a phone ---- */

/** The picture that takes the talk's place while "Page" is the tab. Says whether it does. */
function drawPicture(it) {
  const shot = shotOf(it), shown = Boolean(narrow.matches && onPage && shot);
  if (!shown) { redraw(parts.pictured); return false; }
  const task = it.task.id, key = `${task} ${shot.picture}`;
  if (!shots.has(key)) {
    shots.set(key, null); // asked once
    api.get('picture', { task, name: shot.picture }).then(({ url }) => { shots.set(key, url); draw(); }, () => shots.delete(key));
  }
  const url = shots.get(key), size = `${shot.width}×${shot.height} of ${shot.path}`;
  redraw(parts.pictured,
    url ? h('img', { src: url, alt: `The page, ${size}` }) : h('p', { class: 'quiet-line' }, url === '' ? 'ae doesn\'t have this picture any more.' : 'Getting the picture.'),
    h('p', { class: 'quiet-line' }, `ae's newest picture of it: ${size}.`));
  return true;
}

/* ---- what's long, beside the talk ---- */

/** The long question that's open beside the talk: the one that was picked, or else the first, where nothing else has
 *  that place. A phone's is only there once it's asked for. */
function opened(it) {
  const one = it.long.find((w) => w.decision === reading) || (!says.hasPane(it) && !it.flow && it.long[0]) || null;
  return narrow.matches && !onRead ? null : one;
}

const openIt = (w) => () => { reading = w.decision; onRead = true; onPage = false; counted = ''; asking.stir(); draw(); };

/** A few words of it under the talk, with the way to where it's read and answered: on a laptop only a line, as that's
 *  beside the talk. */
function brief(w) {
  const builder = Boolean(ctx.kept.conversations.get(w.conversation)?.attempt);
  const words = need(w, { builder, tools: ctx.forCards(id).tools });
  if (!narrow.matches) return h('p', { class: 'quiet-line', 'data-brief': w.decision }, w.title ? `${w.title}: ${words}` : words, ' · ', press(`read:${w.decision}`, openIt(w), 'link needs underlined', 'waits beside'));
  return h('div', { class: 'ae-look' }, h('div', { class: 'asked', 'data-brief': w.decision, role: 'group', 'aria-label': w.question },
    h('div', { class: 'what' }, h('p', {}, h('span', { class: 'needsdot', 'aria-hidden': 'true' }), ' ', h('b', {}, w.title ? `${w.title}: ${words}` : words))),
    h('div', { class: 'do' }, press(`read:${w.decision}`, openIt(w), 'btn', 'Read and answer'),
      w.conversation !== id && h('a', { class: 'btn quiet', href: says.talk(w.conversation, '', w.decision), 'data-f': `talk:${w.decision}` }, 'Talk about it'))));
}

function answering(it, w, ask) {
  const shut = (words, run) => press('readshut', () => { run(); asking.stir(); draw(); }, 'underlined', words);
  const back = narrow.matches ? shut('‹ Talk', () => { onRead = false; })
    : says.hasPane(it) || it.flow ? shut('Close', () => { reading = ''; }) : h('a', { class: 'link underlined', href: '#now', 'data-f': 'readback' }, 'Back to Now');
  // As on Now: what's read scrolls, and what answers it stands at the pane's foot.
  const [read, foot] = asking.card(w, ask({ panel: true, full: false }));
  return { shut: back, read: h('div', { class: 'ae-look' }, read), foot };
}

/* ---- a builder's counts, under its steps ---- */

function shutCounts() {
  const was = counted;
  counted = '';
  asking.stir();
  draw();
  document.querySelector(`[data-f="count:${was}"]`)?.focus({ preventScroll: true });
}

/** Draws the row of counts, and says what's open of it: what's to be shown beside the talk, or null. */
function drawCounts(it) {
  const one = it.attempt?.role === 'builder' && it.task && works.get(it.task.id);
  if (!one) { counted = ''; redraw(parts.counts); return null; }
  const files = built.filesOf(one, it.entries, ctx.down, draw);
  const pick = (name) => {
    counted = name;
    if (name) onPage = onRead = false;
    if (name === 'files') built.stale(it.task.id); // a builder can have written more, with nothing said
    asking.stir();
    draw();
  };
  const row = built.row(one, files, { narrow: narrow.matches, down: ctx.down, shown: counted, pick });
  redraw(parts.counts, row);
  if (counted && !parts.counts.querySelector(`[data-f="count:${counted}"]`)) counted = '';
  return counted ? built.panel(counted, one, { files, down: ctx.down, entries: it.entries, draw, shut: shutCounts }) : null;
}

/* ---- a flow ---- */

/** What's beside the talk, and whether a phone has it in the talk's place: a builder's open count, then a long question
 *  that's open, then a flow's write-up. With a plan to show, that keeps its own pane. */
function besideOf(it, long, panel) {
  const flow = it.flow, steps = Boolean(flow) && !says.hasPane(it);
  redraw(parts.flow, flow ? flows.top(flow, ctx, draw, narrow.matches && steps) : []);
  // A builder's count scrolls as one, and a flow's write-up has its header and foot stand.
  parts.writeup.className = panel ? 'writeup counting' : 'writeup';
  if (panel) {
    redraw(parts.writeup, panel);
    return [{ key: 'count', className: 'writeup-host', nodes: parts.writeup, size: 'half' }, narrow.matches];
  }
  if (long) return [{ key: 'answering', size: 'half', long }, narrow.matches];
  if (steps) {
    redraw(parts.writeup, flows.writeup(flow, ctx));
    const on = narrow.matches && flows.onPane(flow);
    return [(!narrow.matches || on) && { key: 'writeup', className: 'writeup-host', nodes: parts.writeup, size: flows.wide(flow) ? 'wide' : flows.soFar(flow) ? 'narrow' : 'half' }, on];
  }
  const plan = planPane(it, long);
  return [plan, narrow.matches && Boolean(plan)];
}

/* ---- drawing it ---- */

export function draw() {
  if (!id || !parts) return;
  const it = look();
  if (!it) {
    // A finished worker's chat is only known once it has been fetched.
    screens.chat(parts.host, () => ({
      name: id, title: ctx.now && (gone === id || talks.get(id)?.there) ? 'This chat isn\'t here' : '',
      onBack: () => { location.hash = '#chats'; }, banner: [], top: [], talk: [], asks: null, box: [], beside: null,
    }));
    return;
  }
  // Carry on gives the work to a new try, which talks in a chat of its own. That one opens here.
  if (it.attempt && it.task && stands.follows(it.task.id)) {
    const next = builderChat(ctx.kept, it.task.id);
    if (next && ctx.kept.attempts.get(next.attempt).number > it.attempt.number) {
      stands.arrived();
      queueMicrotask(() => location.replace(says.talk(next.id)));
    }
  }
  const talk = talkBox(), stuck = talk && talk.scrollHeight - talk.scrollTop - talk.clientHeight < 40;
  if (onPage === null && shotOf(it)) onPage = true; // fetched before, so it opens on it at once
  drawSteps(it);
  redraw(parts.banner, it.task && works.get(it.task.id) ? stands.banners(works.get(it.task.id), context()) : stands.banners(null, context()));
  const pictured = drawPicture(it);
  const panel = drawCounts(it);
  const long = panel ? null : opened(it);
  foot();
  // The page's own parts are built first, as inside the chat's React build everything is React's.
  const [beside, on] = besideOf(it, long, panel);
  const covering = on && !pictured, onPlan = beside?.key === 'plan';
  screens.chat(parts.host, (pinned) => {
    const ask = (more) => ctx.forCards(id, { phone: narrow.matches, pinned, ...more });
    // Over the box are only those without a place in a pane. What was just answered stands in the talk, if it was asked there.
    const talked = talkedIn(it), atSide = !long && paned(it);
    const linked = new Set(it.list.filter((one) => one.decision?.state === 'open').map((one) => one.decision.id));
    const head = header(it);
    return {
      ...head, name: id, banner: parts.banner, top: [parts.steps, parts.counts, parts.flow], pictured: pictured && parts.pictured,
      talk: talkOf(it, ask),
      asks: h('div', { class: 'over-box' }, ctx.hinted && h('p', { class: 'trouble' }, ctx.hinted), waitingFor(it), it.task && works.get(it.task.id) && host('line', () => stands.line(works.get(it.task.id), context())),
        // On a laptop, one that the talk already has a way to needs no second one.
        it.long.filter((w) => narrow.matches || !linked.has(w.decision)).map(brief), asking.cards(
          it.waits.filter((w) => !isLong(w) && !it.planAsks.includes(w) && !(atSide && it.pinned.includes(w))),
          (w) => it.answeredHere.includes(w) && !talked.has(w.decision) && !(atSide && (it.isPlans(w) || it.pinnedSaid.includes(w))),
          ask())),
      box: [parts.kept, parts.commands, parts.composer], onPane: on || pictured,
      beside: beside && (beside.long ? { ...beside, answering: answering(it, beside.long, ask) } : beside),
    };
  });
  const plan = onPlan && parts.plan.querySelector(':scope > .planned');
  if (plan) bring(plan, matchMedia('(prefers-reduced-motion: reduce)').matches);
  asking.drawn();
  if (stuck || (!talk && talks.get(id)?.there)) toFoot();
  const last = it.entries.at(-1)?.place || 0;
  // Not read while the plan or the page is in the talk's place, or while it isn't known yet whether the page will be.
  const covered = pictured || covering || (narrow.matches && onPlan) || (narrow.matches && it.task && onPage === null);
  if (last > (seenAt.get(id) ?? it.conv.seen) && !covered && !document.hidden && !ctx.down) {
    seenAt.set(id, last);
    api.post('seen', { conversation: id, place: last }).catch(() => {});
  }
}

/** The phone's plan or page is in the talk's place. */
export function shutPlan() {
  if (counted) { shutCounts(); return true; }
  if (!sheet && !onPage && !onRead) return false;
  sheet = onPage = onRead = false; asking.stir(); draw();
  return true;
}