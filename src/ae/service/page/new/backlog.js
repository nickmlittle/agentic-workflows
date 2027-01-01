// The Backlog of one project: its tickets grouped by status, one of them open beside the list, and the way to the
// lead's chat about it. What it says is in `backlog-rules.js`. Text from tickets only ever goes in as text.

import * as api from '../api.js';
import { $, clock, draft, drafts, h, prose, say } from '../kit.js';
import * as asking from './ask.js';
import * as says from './backlog-rules.js';
import { talk as chatOf } from './now-rules.js';
import { chevron } from './moves.js';

const STALE = 30000; // ms after which the list is read again while it's on the screen
const EMPTY = { asked: 0, answer: null };
const lists = new Map(); // project -> what was asked for and when
const chosen = new Map(); // project -> what the owner changed: `find`, `folded` groups and groups shown `all`
const places = new Map(); // project -> how far the list was read
const state = { picking: false, talking: null, focus: '', asking: new Set(), starting: new Set(), had: '', told: new Map() };

const of = (project) => {
  if (!chosen.has(project)) chosen.set(project, { find: '', folded: {}, all: {} });
  return chosen.get(project);
};
export const address = (project, ticket = '') => `#backlog/${[project, ...(ticket ? [ticket] : [])].map(encodeURIComponent).join('/')}`;
const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const link = (href, f, cls, ...inside) => h('a', { href, 'data-f': f, class: cls }, ...inside);
const unseen = (words) => h('span', { class: 'unseen' }, words);
const narrow = () => matchMedia('(max-width: 899px)').matches;

/* ---- reading ---- */

async function read(project, ctx) {
  if (state.asking.has(project)) return;
  state.asking.add(project);
  lists.set(project, { ...(lists.get(project) || EMPTY), asked: Date.now() });
  try {
    lists.set(project, { asked: Date.now(), answer: await api.get('backlog', { project }) });
  } catch (error) {
    // While ae isn't running the page says so, and keeps what it had.
    if (!(error instanceof api.Down)) lists.set(project, { asked: Date.now(), answer: { ...lists.get(project).answer, tickets: lists.get(project).answer?.tickets ?? null, problem: error.message } });
  }
  state.asking.delete(project);
  ctx.draw();
}

/** Read again the next time it's drawn: after coming to it, or answering something there. */
export function stale(project) {
  const had = lists.get(project);
  if (had) lists.set(project, { ...had, asked: 0 });
}

function listed(project, ctx) {
  const had = lists.get(project);
  if (!ctx.down && ctx.ready && (!had || Date.now() - had.asked >= STALE)) read(project, ctx);
  return lists.get(project)?.answer || null;
}

const again = (project, ctx) => () => { read(project, ctx); say('Reading the tickets.'); };

/* ---- "Start it" ---- */

const WHAT_HAPPENED = {
  asking: () => 'Asking the lead. Nothing has started.',
  failed: () => 'The lead couldn\'t be asked. Nothing was started.',
  answered: () => 'The lead replied without asking for your yes. Nothing has started.',
  yes: (t) => `Build “${t.title}”? It needs your yes.`,
};

/** Asks the lead to get it ready. Nothing starts before the yes that comes of it. */
async function start(t, project, ctx) {
  if (state.starting.has(t.id)) return;
  state.starting.add(t.id);
  state.focus = 'status';
  await ctx.tell(() => api.post('start_ticket', { project, ticket: t.id, once: crypto.randomUUID() }));
  state.starting.delete(t.id);
}

async function cancel(entry, ctx) {
  state.focus = 'start';
  if (await ctx.tell(() => api.post('cancel_start', { entry }))) say('Cancelled. Nothing was started.');
}

/** Said aloud once, as it happens. */
function readOut(t, facts) {
  const wait = facts.waits.get(t.id), now = wait && says.asksToStart(wait) ? 'yes' : facts.starts.get(t.id)?.state || '';
  const had = state.told.get(t.id);
  state.told.set(t.id, now);
  if (had !== undefined && had !== now && WHAT_HAPPENED[now]) say(WHAT_HAPPENED[now](t));
}

/* ---- the lead's chat ---- */

/** Where "Talk about it" goes. `ticket` is put over the box, to go with what the owner writes: nothing is sent. */
export async function talk(project, ctx, ticket = null) {
  let chat = says.leadChat(project, [...ctx.kept.conversations.values()]);
  // One `once` per project, so there's one first chat however it was asked for.
  if (!chat && !await ctx.tell(async () => { chat = await api.post('new_chat', { project, once: `first-${project}` }); ctx.merge({ conversations: [chat] }); })) return;
  draft(`about:${chat.id}`, ticket ? JSON.stringify({ project, ticket: ticket.id, title: ticket.title }) : '');
  state.talking = { conversation: chat.id, project, ticket: ticket?.id || '' };
  location.hash = chatOf(chat.id);
}

/** The ticket that the message being written in a chat is about, if it's about one. */
export function about(conversation) {
  try { return JSON.parse(drafts[`about:${conversation}`] || 'null'); } catch { return null; }
}

/** The way back to the backlog from a chat that was opened from it. */
export const back = (conversation) => (state.talking?.conversation === conversation ? address(state.talking.project, state.talking.ticket) : '');

/** A builder's chat of a ticket was opened from here, so it has the way back too. */
export const fromHere = (conversation, project, ticket) => { state.talking = { conversation, project, ticket }; };

/* ---- the list ---- */

function row(t, group, facts, byId, project, open) {
  const its = says.words(t, facts, byId), on = open === t.id;
  const wait = facts.waits.get(t.id);
  const mark = group === 'needs' ? h('span', { class: 'needsdot', role: 'img', 'aria-label': 'needs you' })
    : its.bad ? h('span', { class: 'bang', role: 'img', 'aria-label': 'stuck' }, '!')
      : group === 'done' ? h('span', { class: facts.since.has(t.id) ? 'tick2' : 'tick2 old', role: 'img', 'aria-label': facts.since.has(t.id) ? 'done since you left' : 'done' }, '✓') : null;
  // What still says why, also while a ticket is open beside the list.
  const why = group === 'needs' || group === 'progress' || wait || facts.lined.has(t.id) || ['asking', 'failed'].includes(facts.starts.get(t.id)?.state) || says.waitsFor(t, byId).length > 0;
  return h('li', { class: `nr${says.closed(t) ? ' closed' : ''}` },
    h('a', { class: `nl line${on ? ' on' : ''}${why ? ' why' : ''}`, href: address(project, t.id), 'data-f': `t:${t.id}`, 'data-row': t.id, 'aria-current': on ? 'true' : null,
      // Going from one to another takes its place, so that Back closes what's open.
      onclick: (e) => { if (!open) return; e.preventDefault?.(); location.replace(address(project, t.id)); } },
      h('span', { class: 'nm' }, mark), h('span', { class: 'nn' }, t.title),
      h('span', { class: `nw${its.bad ? ' bad' : ''}` }, its.strong ? h('b', {}, its.says) : its.says),
      h('span', { class: 'num' }, unseen('ticket '), t.id)));
}

function sections(project, ctx, tickets, open) {
  const mine = of(project), facts = says.factsOf(project, ctx.now), byId = new Map(tickets.map((t) => [t.id, t]));
  return says.groups(tickets, facts, mine).map((group) => {
    const inside = [h('b', {}, group.name), ' ', h('span', { class: 'n' }, String(group.count)), group.since > 0 && h('span', { class: 'since' }, `${group.since} since you left`)];
    const flip = () => { mine.folded[group.id] = !group.folded; ctx.draw(); };
    return h('section', { class: 'group bl' },
      h('h2', {}, mine.find.trim() ? h('span', { class: 'gh' }, inside)
        : h('button', { type: 'button', class: 'gh', 'data-f': `g:${group.id}`, 'aria-expanded': String(!group.folded), onclick: flip }, chevron(!group.folded), inside)),
      !group.folded && h('ul', { class: 'rowlist' }, group.shown.map((t) => row(t, group.id, facts, byId, project, open))),
      group.more && press(`all:${group.id}`, () => { mine.all[group.id] = true; ctx.draw(); }, 'showall underlined', `Show all ${group.count} ideas`));
  });
}

/** All that's in the list's own scroll. */
function inList(project, ctx, answer, open) {
  const mine = of(project), tickets = answer?.tickets;
  const said = (cls, ...words) => h('p', { class: cls }, ...words);
  if (!tickets) {
    if (!answer?.problem) return [said('muted', 'Reading the tickets.')];
    return [h('div', { class: 'nothingyet' }, h('h2', {}, 'ae couldn\'t read the tickets'), said('muted', answer.problem), press('again', again(project, ctx), 'btn', 'Try again'))];
  }
  const rows = tickets.filter((t) => t.type !== 'epic');
  if (!rows.length) {
    return [h('div', { class: 'nothingyet' }, h('h2', {}, 'No tickets yet'), said('muted', 'Tell the lead what you want, and it writes them.'),
      press('talklead', () => talk(project, ctx), 'btn go', 'Talk to the lead'))];
  }
  const found = sections(project, ctx, tickets, open), open_ = rows.filter((t) => !says.closed(t)), find = mine.find.trim();
  if (!found.length) {
    return [h('div', { class: 'nothingyet' }, said('muted', `No ticket matches “${find}”, done and dropped included.`),
      press('clear', () => { mine.find = ''; state.focus = 'find'; ctx.draw(); }, 'underlined', 'Clear search'))];
  }
  const facts = says.factsOf(project, ctx.now);
  for (const one of rows) readOut(one, facts);
  const answeredHere = !open && (ctx.now?.pressed || []).some((w) => rows.some((one) => one.id === w.ticket))
    && asking.receipt({ now: ctx.now, tell: ctx.tell, draw: ctx.draw, down: ctx.down, words: (w) => w.title, undone: () => stale(project) });
  return [answeredHere, !find && !open_.length && said('muted', 'All of it is done. Tell the lead what\'s next.'),
    !find && open_.length > 0 && !open_.some((t) => says.groupOf(t, facts) === 'needs') && said('saidline', 'Nothing here needs you.'),
    ...found];
}

const matching = (project, tickets) => {
  const byId = new Map(tickets.map((t) => [t.id, t]));
  return tickets.filter((t) => t.type !== 'epic' && says.matches(t, of(project).find, byId)).length;
};

function header(project, ctx, answer, open) {
  const name = ctx.kept.projects.get(project)?.name || '', mine = of(project), tickets = answer?.tickets || [];
  const some = tickets.some((t) => t.type !== 'epic');
  const box = some && h('input', { class: 'find', type: 'search', placeholder: 'Find a ticket', 'aria-label': 'Find a ticket', 'aria-keyshortcuts': '/', 'data-f': 'find', autocomplete: 'off' });
  if (box) {
    box.value = mine.find;
    box.oninput = () => {
      mine.find = box.value;
      // Only the list is drawn again, so that the cursor stays where it is.
      $('main').querySelector('div.scrolls')?.replaceChildren(...inList(project, ctx, answer, open).filter(Boolean));
      const n = matching(project, tickets);
      say(mine.find.trim() ? `${n} ${n === 1 ? 'ticket matches' : 'tickets match'}` : '');
    };
    box.onkeydown = (e) => {
      if (e.key !== 'Escape' || !box.value) return;
      e.preventDefault(); e.stopPropagation();
      box.value = ''; box.oninput();
    };
  }
  return h('header', { class: 'backhead' },
    h('h1', { tabindex: '-1', 'data-f': 'title' }, 'Backlog', h('span', { class: 'of' }, ` · ${name}`)),
    h('button', { type: 'button', class: 'pickproject', 'data-f': 'pick', 'aria-haspopup': 'dialog', 'aria-expanded': String(state.picking), onclick: () => { state.picking = true; state.focus = 'pick:on'; ctx.draw(); } }, unseen('Project: '), name, chevron(false)),
    h('span', { class: 'gap' }),
    box && h('span', { class: 'findbox' }, box, !mine.find && h('kbd', { 'aria-hidden': 'true' }, '/')),
    // An empty backlog has this button in the middle of it.
    !(answer?.tickets && !some) && h('button', { type: 'button', class: 'btn talklead', 'data-f': 'talklead', 'aria-label': 'Talk to the lead', onclick: () => talk(project, ctx) }, open && !narrow() ? 'Lead' : 'Talk to the lead'));
}

function banner(project, ctx, answer) {
  if (ctx.down) return h('div', { class: 'banner2' }, h('p', {}, h('b', {}, 'ae isn\'t running.'), ' This is how it was.'));
  if (!answer?.tickets || !answer.problem) return null;
  return h('div', { class: 'banner2' }, h('p', {}, h('b', {}, 'The tickets couldn\'t be read.'), ` ${answer.problem} This is how it was at ${clock(answer.at)}.`),
    press('again', again(project, ctx), 'btn', 'Try again'));
}

export function screen(ctx, at) {
  const answer = listed(at.project, ctx);
  return [header(at.project, ctx, answer, at.id), banner(at.project, ctx, answer), h('div', { class: 'scrolls' }, inList(at.project, ctx, answer, at.id).filter(Boolean)),
    ctx.hinted && h('p', { class: 'trouble' }, ctx.hinted)];
}

/* ---- the ticket beside ---- */

function reading(t, ctx, project, tickets) {
  const facts = says.factsOf(project, ctx.now), byId = new Map(tickets.map((one) => [one.id, one]));
  const group = says.groupOf(t, facts), going = facts.flights.get(t.id), parent = byId.get(t.parent);
  const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : '');
  const links = (list) => list.map((one) => link(address(project, one.id), `to:${one.id}`, 'underlined', `${one.id} ${one.title}`));
  const waits = t.blocked_by.map((id) => byId.get(id)).filter(Boolean);
  const after = tickets.filter((one) => one.blocked_by.includes(t.id) && !says.closed(one));
  const steps = says.steps(going, t.level);
  const stuck = going && steps.some((one) => one.how === 'stuck') ? going.why : '';
  return h('div', { class: 'ticket' },
    h('h3', { class: 'tt', tabindex: '-1', 'data-f': 'head' }, t.title),
    h('p', { class: 'meta' }, [cap(t.type), t.priority && `${cap(t.priority)} priority`, t.level === 'risky' && 'Risky work',
      t.status === 'done' && t.closed ? `Done ${says.day(t.closed)}` : says.SAID[group], t.made && `Written ${says.day(t.made)}`].filter(Boolean).join(' · ')),
    t.status === 'dropped' && h('p', {}, `Why it was dropped: ${says.words(t, facts, byId).says}`),
    steps.length > 0 && h('div', { class: 'sixparts', role: 'img', 'aria-label': `Step ${going.step} of 6, ${going.name}${stuck ? ', stuck' : ''}${t.level === 'risky' ? '' : '. The second review and the final fixes are for risky work only'}` },
      steps.map((one) => h('span', { class: { done: 'd', current: 'c', stuck: 's', off: 'off' }[one.how] || '' }, h('i'), one.how === 'stuck' ? `! ${one.name}` : one.name, one.how === 'off' && h('small', {}, 'Risky only')))),
    stuck && h('p', { class: 'bad' }, stuck),
    t.text ? prose(t.text, { headings: true }) : h('p', {}, 'Only the title so far. The lead can fill it in.'),
    parent && h('p', { class: 'meta' }, `Part of “${parent.title}”`),
    waits.length > 0 && h('p', { class: 'meta links' }, 'Waits for ', links(waits)),
    after.length > 0 && h('p', { class: 'meta links' }, 'Needed by ', links(after)),
    t.comments.length > 0 && [h('h4', {}, `${t.comments.length} ${t.comments.length === 1 ? 'comment' : 'comments'}`), h('ul', { class: 'comments' }, t.comments.map((c) => h('li', { class: 'c' }, prose(c, { headings: true }))))]);
}

/** The same card as beside Now for a question about it: what's read of it, and what's pinned under that. */
function asked(t, ctx, project) {
  const wait = says.factsOf(project, ctx.now).waits.get(t.id);
  if (!wait) return null;
  const toStart = says.asksToStart(wait);
  const [question, answers] = asking.card(wait, ctx.forCards('backlog', { panel: true, hinted: ctx.hinted, sending() {}, answered: () => stale(project), lost() {},
    bare: toStart, said: toStart ? (id) => ({ yes: 'You approved it', no: 'Not now' })[id] : null }));
  return { question: question.querySelector('div.asked'), answers, toStart, decision: wait.decision };
}

/** What can be done with it, at the panel's foot. */
function foot(t, ctx, project, card) {
  const facts = says.factsOf(project, ctx.now), going = facts.flights.get(t.id);
  const talkIt = () => press('talk', () => talk(project, ctx, t), 'btn quiet', 'Talk about it');
  // What was just answered about it, with Undo.
  const answered = (ctx.now?.pressed || []).some((w) => w.ticket === t.id) && asking.receipt({ now: ctx.now, tell: ctx.tell, draw: ctx.draw, down: ctx.down, words: (w) => w.title, undone: () => stale(project) });
  if (card) {
    const buttons = card.answers.querySelector('div.do');
    if (card.toStart && buttons) return startAsked(card, buttons, talkIt());
    buttons?.append(talkIt());
    return card.answers;
  }
  const lined = facts.lined.get(t.id);
  const builder = going?.chat && (() => { fromHere(going.chat, project, t.id); location.hash = chatOf(going.chat); });
  if (says.canBeStarted(t, facts)) return toStart(t, ctx, project, facts, answered, talkIt());
  return h('div', { class: 'foot' },
    answered,
    ctx.down && h('p', { class: 'bad' }, 'ae isn\'t running, so nothing can be answered.'),
    t.status === 'needs decision' && h('p', {}, 'This needs a decision before it can be built.'),
    facts.worked.has(t.id) && !lined && !going && !answered && h('p', {}, 'Work on it is lined up already.'),
    lined && h('p', {}, `It starts by itself in “${lined}”, as you agreed with that plan.`),
    h('div', { class: 'acts' }, builder && press('builder', builder, 'btn', 'Open its builder\'s chat'), talkIt()));
}

/** The usual yes, as it's asked here. "Not now" stands where "Start it" was, so a second press of that starts nothing. */
function startAsked(card, buttons, talkIt) {
  const its = (id) => buttons.querySelector(`[data-f="${card.decision}:${id}"]`);
  const yes = its('yes'), no = its('no');
  if (no) no.textContent = 'Not now';
  if (yes && !yes.disabled) yes.textContent = 'Approve and start building';
  const rest = [...buttons.children].filter((one) => one !== yes && one !== no);
  buttons.replaceChildren(...[no, talkIt, yes, ...rest].filter(Boolean));
  return card.answers;
}

/** The foot of one that nobody works on: "Start it", and what has come of pressing it. */
function toStart(t, ctx, project, facts, answered, talkIt) {
  const asked = facts.starts.get(t.id), byId = new Map((lists.get(project)?.answer?.tickets || []).map((one) => [one.id, one]));
  const waits = says.waitsFor(t, byId), asking = asked?.state === 'asking', failed = asked?.state === 'failed';
  const off = Boolean(ctx.down) || waits.length > 0 || asking;
  const why = ctx.down ? h('p', { class: 'bad', id: 'why' }, 'ae isn\'t running, so nothing can be started or answered.')
    : waits.length > 0 ? h('p', { id: 'why' }, `It waits for ${waits.map((one) => `${one.id} “${one.title}”`).join(' and ')}, which ${waits.length === 1 ? 'isn\'t' : 'aren\'t'} done.`)
      : failed ? h('p', { class: 'bad', id: 'why' }, `The lead couldn't be asked: ${asked.why} Nothing was started.`)
        : asked?.state === 'answered' ? h('p', { id: 'why' }, 'The lead replied without asking for your yes. Nothing has started. ',
          link(chatOf(asked.conversation), 'reply', 'underlined', 'Read it'))
          : null;
  const go = h('button', { type: 'button', class: `btn${t.status === 'ready' ? ' go' : ''}`, 'data-f': 'start', disabled: off, 'aria-describedby': why ? 'why' : null,
    onkeydown: (e) => { if (e.repeat) e.preventDefault(); }, onclick: () => start(t, project, ctx) }, failed ? 'Try again' : 'Start it');
  return h('div', { class: 'foot' },
    answered,
    asking && h('p', {}, h('span', { class: 'working', 'data-f': 'status', tabindex: '-1' }, 'Asking the lead to get it ready. Nothing has started.'), ' ',
      press('cancel', () => cancel(asked.entry, ctx), 'underlined', 'Cancel')),
    why,
    ctx.hinted && h('p', { class: 'bad' }, ctx.hinted),
    h('div', { class: 'acts' }, go, talkIt));
}

/** The open ticket, for beside the list, or beside the chat that's about it. Nothing if none is open. */
export function panel(ctx, at) {
  const talking = at.view === 'chat' && state.talking?.conversation === at.id && !narrow() ? state.talking : null;
  const project = talking ? talking.project : at.view === 'backlog' ? at.project : '', id = talking ? talking.ticket : at.view === 'backlog' ? at.id : '';
  if (!project || !id) return [];
  const tickets = lists.get(project)?.answer?.tickets || [], t = tickets.find((one) => one.id === id);
  if (!t) return [];
  const card = !talking && asked(t, ctx, project);
  const up = address(project), shut = (e) => { if (talking) { e.preventDefault?.(); state.talking.ticket = ''; ctx.draw(); } };
  const name = ctx.kept.projects.get(project)?.name || '';
  return [
    h('header', {}, h('a', { class: 'back', href: up, 'data-f': 'panelback', 'aria-label': 'Back to the backlog', onclick: shut }, '‹'),
      h('h2', {}, `${name}, ticket ${t.id}`), h('a', { class: 'underlined shut', href: up, 'data-f': 'panelshut', onclick: shut }, 'Close')),
    h('div', { class: 'read', tabindex: '-1', 'data-id': `ticket:${t.id}` }, reading(t, ctx, project, tickets), card && card.question),
    // Beside the chat it's there to be read, and the chat is what's done with it.
    !talking && foot(t, ctx, project, card),
  ].filter(Boolean);
}

/* ---- picking a project on a phone ---- */

export const picking = () => state.picking;
export function shutPicker(ctx) {
  state.picking = false;
  state.focus = 'pick';
  ctx.draw();
}
export function picker(ctx, at, dot) {
  if (!state.picking || at.view !== 'backlog') return [];
  return [press('scrim', () => shutPicker(ctx), 'scrim', unseen('Close')),
    h('div', { class: 'sheet projects', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Which project' },
      [...ctx.kept.projects.values()].map((p) => h('a', { class: `row${p.id === at.project ? ' on' : ''}`, href: address(p.id), 'data-f': p.id === at.project ? 'pick:on' : `pick:${p.id}`, 'aria-current': p.id === at.project ? 'true' : null, onclick: () => { state.picking = false; } },
        h('span', { class: 'name' }, p.name), dot(p.id))))];
}

/* ---- around a drawing: where the list was, and where the keyboard goes ---- */

/** Called before the page is drawn again, and gives what to call after. */
export function keeping(at) {
  const pane = () => $('main').querySelector('div.scrolls'), box = () => $('main').querySelector('input.find');
  const drawn = $('main').querySelector('div.scrolls')?.getAttribute('data-project');
  if (drawn) places.set(drawn, narrow() ? (state.had ? places.get(drawn) : scrollY) : pane().scrollTop);
  const typing = box() && document.activeElement === box() ? [box().selectionStart, box().selectionEnd] : null;
  return () => {
    const opened = at.view === 'backlog' ? at.id : '', was = state.had;
    state.had = opened;
    if (at.view !== 'backlog') return;
    const now = pane();
    now?.setAttribute('data-project', at.project);
    if (now && !narrow()) now.scrollTop = places.get(at.project) || 0;
    if (typing) box()?.setSelectionRange(...typing);
    const find = (f) => [$('main'), $('beside'), $('more')].map((one) => one.querySelector(`[data-f="${CSS.escape(f)}"]`)).find(Boolean);
    let target = state.focus && find(state.focus);
    if (opened && opened !== was) target = $('beside').querySelector('h3.tt');
    else if (!opened && was) target = find(`t:${was}`) || find('title');
    else if (!document.activeElement || document.activeElement === document.body) target ||= opened ? $('beside').querySelector('h3.tt') : null;
    if (target) { state.focus = ''; target.focus({ preventScroll: true }); }
    // On a phone the list stands where it was once the ticket is shut.
    if (!opened && was && narrow()) scrollTo(0, places.get(at.project) || 0);
    if (opened !== was && !narrow()) find(`t:${opened || was}`)?.scrollIntoView({ block: 'nearest' });
  };
}

/** J and K, or the arrows, go from row to row, "/" goes to Find, and Esc shuts what's open. */
export function keys(e, ctx, at) {
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'Escape') {
    if (state.picking) shutPicker(ctx);
    else if (at.id) location.hash = address(at.project);
    return;
  }
  if (/^(TEXTAREA|SELECT|INPUT)$/.test(e.target.tagName) || state.picking) return;
  if (e.key === '/') {
    const box = $('main').querySelector('input.find');
    if (box) { e.preventDefault(); box.focus(); }
    return;
  }
  // The arrows scroll an open ticket, so there only J and K go on to the next one.
  const inTicket = Boolean(e.target.closest?.('#beside'));
  const step = (inTicket ? { j: 1, k: -1 } : { ArrowDown: 1, j: 1, ArrowUp: -1, k: -1 })[e.key];
  if (!step) return;
  const rows = [...$('main').querySelectorAll('a.line')], here = at.id || document.activeElement?.dataset?.row;
  const i = rows.findIndex((one) => one.dataset.row === here), next = rows[i < 0 ? 0 : (i + step + rows.length) % rows.length];
  if (!next) return;
  e.preventDefault();
  if (at.id) location.replace(address(at.project, next.dataset.row)); else next.focus();
}
