// The page: draws what ae keeps, and passes on what the owner says and chooses.

import * as api from './api.js';
import * as rules from './rules.js';
import { many } from './rules.js';

const $ = (id) => document.getElementById(id);
const small = matchMedia('(max-width: 699px)');
const FIRST = 100; // entries of each conversation
const JUST_SHOWN = 400; // ms, in which a click was meant for what was there before

/* What ae told us, by id */
const kept = { projects: new Map(), conversations: new Map(), sessions: new Map(), decisions: new Map() };
const talks = new Map(); // conversation -> { entries: Map, earlier, more }
let rev = 0, problem = '';

/* What only this page knows */
const ui = { view: '', stuck: true, news: 0, placed: '', opened: new Set(), hint: '', down: '', trying: '', ready: false, adding: false, other: '', typed: '', folders: [], ticked: new Map(), shown: new Map(), own: '' };
const DRAFTS = 'ae-drafts';
let drafts = {};
try { drafts = JSON.parse(localStorage.getItem(DRAFTS)) || {}; } catch { /* a private window: it forgets */ }

/* ---- what's there ---- */
const chats = () => [...kept.conversations.values()];
const entriesOf = (id) => [...(talks.get(id)?.entries.values() || [])].sort((a, b) => a.place - b.place);
const sessionOf = (id) => [...kept.sessions.values()].findLast((one) => one.conversation === id);
const homeless = (path) => path.replace(/^\/(Users|home)\/[^/]+(?=\/|$)/, '~').replace(/^[A-Z]:\\Users\\[^\\]+(?=\\|$)/i, '~');

/** All about one conversation, worked out once for each time the page is drawn. */
function look(id) {
  const chat = kept.conversations.get(id), project = kept.projects.get(chat.project), entries = entriesOf(id), session = sessionOf(id);
  const list = rules.items(entries, kept.decisions, session?.state === 'working' && !ui.down);
  // It can't say so itself any more. Once it's back, its own note takes the place of this one.
  if (ui.down === 'down' && session?.state === 'working' && !rules.open(list)) list.push({ id: 'cut', k: 'note', how: 'ae stopped', text: '', at: Date.now(), place: Infinity });
  const folder = project.folders[0] ? homeless(project.folders[0].path) : '';
  const trust = [...kept.decisions.values()].filter((one) => one.conversation === id && one.kind === 'trust').at(-1);
  const p = { id, chat, project, name: project.name, folder, entries, session, list, trouble: ui.down ? null : rules.trouble(entries), refused: trust?.state === 'answered' && trust.choices[0] === 'no', trust };
  p.queue = rules.waiting(entries);
  p.asks = rules.open(list);
  p.working = session?.state === 'working' && !ui.down;
  p.starting = !p.working && !p.trouble && !ui.down && session?.state === 'starting';
  p.s = rules.standing({ entries, list, session: ui.down ? null : session, seen: chat.seen, here: ui.view === id, folder });
  return p;
}

function merge(changes) {
  rev = changes.rev;
  for (const name of ['projects', 'conversations', 'sessions', 'decisions']) for (const one of changes[name]) kept[name].set(one.id, one);
  for (const one of changes.entries || []) {
    if (!talks.has(one.conversation)) talks.set(one.conversation, { entries: new Map(), earlier: 0, more: false });
    talks.get(one.conversation).entries.set(one.id, one);
  }
}

async function load() {
  const state = await api.get('state');
  for (const all of Object.values(kept)) all.clear();
  talks.clear();
  merge(state);
  problem = state.problem;
  await Promise.all(chats().map((one) => fetchPart(one.id)));
  if (!kept.projects.size) await findFolders();
}
async function fetchPart(id, before) {
  const part = await api.get('conversation', { id, most: FIRST, ...(before && { before }) });
  const talk = talks.get(id) || { entries: new Map() };
  for (const one of part.entries) if (!talk.entries.has(one.id)) talk.entries.set(one.id, one);
  for (const one of part.decisions) if (!kept.decisions.has(one.id) || kept.decisions.get(one.id).rev < one.rev) kept.decisions.set(one.id, one);
  talks.set(id, Object.assign(talk, { earlier: part.earlier, more: part.more }));
}

/** Hears of every change, for as long as the page is open. */
let round = 0;
async function listen() {
  const mine = ++round;
  while (mine === round) {
    try {
      if (!ui.ready) { await load(); ui.ready = true; if (ui.down) { ui.down = ''; say('It\'s back.'); } if (!kept.conversations.has(ui.view)) go(fromAddress(), true); else changed(true); }
      const before = rev, changes = await api.get('changes', { after: rev });
      if (mine !== round) return;
      if (changes.rev !== before) { announce(changes); merge(changes); changed(); }
    } catch (error) {
      if (mine !== round) return;
      ui.ready = false;
      const down = error instanceof api.Down ? 'down' : error instanceof api.Locked ? 'locked' : 'down';
      if (ui.down !== down) { ui.down = down; changed(); }
      await new Promise((then) => { setTimeout(then, 1500); });
    }
  }
}
function announce(changes) {
  for (const one of changes.decisions) if (one.state === 'open' && !kept.decisions.has(one.id) && one.conversation === ui.view) say(`The lead asks: ${rules.heading(one)}`);
  for (const one of changes.sessions) if (one.conversation === ui.view && one.state === 'ready' && kept.sessions.get(one.id)?.state === 'working') say('The lead has answered.');
}
const say = (words) => { $('tell').textContent = words; };

/** Asks ae for something. Says in the hint what went wrong. */
async function tell(name, given) {
  try { return await api.post(name, given); } catch (error) {
    if (error instanceof api.Down || error instanceof api.Locked) { ui.ready = false; ui.down = error instanceof api.Down ? 'down' : 'locked'; }
    hint(error.message || 'ae isn\'t running.');
    changed();
    return null;
  }
}

/* ---- what the owner does ---- */
const COMMANDS = [
  ['/where', 'Where things stand', () => send('Where do things stand?')],
  ['/refine', 'Go through the backlog together', () => send('Let\'s refine the backlog.')],
  ['/fresh', 'Start the lead afresh. It keeps what it knows', async () => { if (look(ui.view).working) hint('Once it\'s finished, or after you stop it.'); else { ui.stuck = true; await tell('fresh', { conversation: ui.view }); } return true; }],
];
async function send(words) {
  const p = look(ui.view), typed = words.trim();
  if (!typed) return true;
  if (typed.startsWith('/')) {
    const one = COMMANDS.find(([name]) => name === typed.toLowerCase());
    if (!one) { hint(`There's no ${typed.split(/\s/)[0]}. There's ${COMMANDS.map(([name]) => name).join(', ')}.`); return false; }
    return one[2]();
  }
  if (!canSend(p)) { hint(`It stays here. Nothing can be sent until ${ui.down ? 'ae is' : 'the lead is'} back.`); return false; }
  if (p.asks && rules.likeAnAnswer(typed)) { hint('That doesn\'t answer the question above. Use its own choices, so that a yes can\'t land on something else.'); place(true); return false; }
  ui.stuck = true; ui.news = 0;
  return Boolean(await tell('say', { conversation: p.id, text: words, once: crypto.randomUUID() }));
}
const canSend = (p) => !ui.down && (!p.trouble || p.trouble.how === 'limit');
function answer(decision, choices, words = '') {
  if (Date.now() - (ui.shown.get(decision.id) || 0) < JUST_SHOWN) return;
  ui.stuck = true;
  tell('answer', { decision: decision.id, ...(choices && { choices }), words }).then((done) => { if (done) { kept.decisions.set(decision.id, done.decision); ui.own = ''; changed(); } });
  toBox();
}
async function again() {
  if (ui.trying) return;
  const p = ui.view && look(ui.view);
  ui.trying = ui.down || p?.trouble?.how || 'again';
  changed();
  if (ui.down) { ui.ready = false; listen(); } else for (const one of chats()) if (one.id === ui.view || (!ui.view && look(one.id).trouble)) await tell('again', { conversation: one.id });
  setTimeout(() => { ui.trying = ''; changed(); }, 1500);
}
function carryOn() { ui.stuck = true; tell('say', { conversation: ui.view, text: 'Carry on where you stopped.', once: crypto.randomUUID() }); toBox(); }
async function takeBack(entry) {
  if (!await tell('take_back', { entry: entry.id })) return;
  const box = $('say');
  box.value = box.value ? `${entry.text}\n${box.value}` : entry.text;
  typed(); box.focus();
}
async function addProject(name, folder) {
  name = name.trim();
  if (!name) return 'It needs a name.';
  if ([...kept.projects.values()].some((one) => one.name.toLowerCase() === name.toLowerCase())) return `There's already a ${name}.`;
  try {
    const made = await api.post('project', { name, folders: folder ? [folder] : [], once: crypto.randomUUID() });
    kept.projects.set(made.project.id, made.project); kept.conversations.set(made.conversation.id, made.conversation);
    talks.set(made.conversation.id, { entries: new Map(), earlier: 0, more: false });
    ui.adding = false; ui.other = ''; ui.typed = '';
    go(made.conversation.id);
    return '';
  } catch (error) { return error.message || 'ae isn\'t running.'; }
}
async function findFolders() { try { ui.folders = (await api.get('folders')).folders; } catch { ui.folders = []; } }

/* ---- going to a project ---- */
const fromAddress = () => { const id = decodeURIComponent(location.hash.slice(1)); return kept.conversations.has(id) ? id : ''; };
function go(id, stay) {
  ui.view = id; ui.placed = ''; ui.opened = new Set(); ui.stuck = true; ui.hint = ''; ui.own = '';
  if (id) {
    const { seen } = kept.conversations.get(id), entries = entriesOf(id);
    ui.news = seen ? entries.find((one) => one.place > seen && rules.isNews(one))?.place || 0 : 0;
    if (!ui.down) tell('opened', { conversation: id });
  }
  if (!stay && fromAddress() !== id) history.pushState(null, '', id ? `#${id}` : location.pathname);
  changed(true);
  if (!id) return;
  $('say').value = drafts[id] || ''; grow();
  (small.matches ? $('name') : $('say')).focus({ preventScroll: true });
}
addEventListener('popstate', () => { const id = fromAddress(); if (id !== ui.view) go(id, true); });

/** What's really on the screen has been seen. ae keeps how far. */
function noteSeen() {
  const chat = kept.conversations.get(ui.view), last = entriesOf(ui.view).at(-1)?.place || 0;
  if (!chat || document.hidden || ui.down || last <= chat.seen) return;
  chat.seen = last;
  api.post('seen', { conversation: chat.id, place: last }).catch(() => {});
}

/* ---- drawing. Whatever an agent wrote goes in as text, never as HTML ---- */
function h(tag, props = {}, ...inside) {
  const el = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (name.startsWith('on')) el[name] = value; else if (value === true) el.setAttribute(name, ''); else if (value !== false && value != null) el.setAttribute(name, value);
  }
  el.append(...inside.flat(9).filter((one) => one || one === 0));
  return el;
}
const button = (name, press, cls = 'plain', more = {}) => h('button', { type: 'button', class: cls, 'data-f': name, onclick: press, ...more }, name);
const spin = () => h('span', { class: 'spin', 'aria-hidden': 'true' });
const marked = (mark, cls, ...words) => h('div', { class: 'said' }, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('div', {}, words));
const inline = (parts) => parts.map((one) => (one.code ? h('code', {}, one.code) : one.bold ? h('strong', {}, one.bold) : one.text));
const prose = (text) => h('div', { class: 'prose' }, rules.prose(text).map((part) => (part.list ? h('ul', {}, part.list.map((one) => h('li', {}, h('span', {}, inline(one))))) : h('p', {}, inline(part.words)))));
const DAY = 86400000;
const midnight = (when) => new Date(when).setHours(0, 0, 0, 0);
const day = (when) => { const gone = Math.round((midnight(Date.now()) - midnight(when)) / DAY); return gone < 1 ? 'Today' : gone === 1 ? 'Yesterday' : new Date(when).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); };
const shortDay = (when) => (day(when) === 'Today' ? clock(when) : day(when) === 'Yesterday' ? 'Yesterday' : new Date(when).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }).replace(',', ''));
const clock = (when) => new Date(when).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
const until = (trouble) => (trouble?.until ? clock(trouble.until * 1000) : '');

/** A line that opens for more, and stays open when it's drawn again. */
function opens(key, head, words, inside) {
  const el = h('details', { open: ui.opened.has(key) }, h('summary', { 'data-f': key }, h('span', {}, head), h('span', { class: 'more' }, h('span', { class: 'shut' }, words), h('span', { class: 'open' }, 'Close'))), inside);
  el.ontoggle = () => { if (el.open) ui.opened.add(key); else ui.opened.delete(key); if (el.isConnected) measure(); };
  return el;
}

const NOTES = { interrupted: ['-', 'You stopped it.'], failed: ['!', 'Claude Code stopped before it had answered. What you wrote is kept.'], 'ae stopped': ['!', 'Cut off when ae stopped. What you wrote is kept.'], ended: ['!', 'Claude Code closed before it had answered. What you wrote is kept.'], limit: ['-', 'Cut off by the usage limit. It carries on from here afterwards.'] };
const DRAW = {
  day: (it) => h('div', { class: 'day' }, it.text),
  new: () => h('div', { class: 'new' }, 'New'),
  earlier: (it) => h('div', { class: 'note' }, it.n ? `${many(it.n, 'earlier message')}.` : 'There\'s more before this.', button(`Show ${it.n ? Math.min(it.n, 60) : 60} more`, () => earlier()), it.n > 60 && button('From the beginning', () => earlier(true))),
  empty: (it) => h('div', {}, banner(), h('div', { class: 'prose' }, h('p', {}, it.text))),
  me: (it) => h('div', { class: 'said me', title: clock(it.at) }, h('span', { class: 'mark', 'aria-hidden': 'true' }, '>'), h('div', { class: 'words' }, h('span', { class: 'unseen' }, 'You: '), it.text)),
  lead: (it) => h('div', { class: 'said', title: clock(it.at) }, h('span'), prose(it.text)),
  act(it) {
    const last = it.steps.at(-1), mark = h('span', { class: 'mark', 'aria-hidden': 'true' }, it.live ? spin() : '✓');
    if (!last) return h('div', { class: 'said' }, mark, h('div', { class: 'note' }, 'Thinking'));
    const head = it.live ? `${rules.DOING[last.what] || 'Using'} ${rules.oneLine(last.about).slice(0, 200)}` : `${rules.sumUp(it.steps)}${it.secs ? `, ${it.secs}\u00a0s` : ''}`;
    return h('div', { class: 'said' }, mark, h('div', {}, opens(it.id, head, 'Show', h('ol', { class: 'did' }, it.steps.map((one) => h('li', {}, h('span', {}, rules.DID[one.what] || 'Used'), h('div', {}, one.about, one.state === 'failed' && h('span', { class: 'res bad' }, ' · didn\'t work'), one.out && h('pre', {}, one.out))))))));
  },
  note(it, p) {
    const [mark, usual] = NOTES[it.how] || NOTES.failed, words = p.session?.tool === 'codex' ? usual.replace('Claude Code', 'Codex') : usual;
    return marked(mark, mark === '!' ? 'bad' : '', h('div', { class: 'note' }, words, it.text && it.how !== 'interrupted' && ` ${it.text}`, rules.canCarryOn(p.list, it) && !p.working && !p.queue.length && canSend(p) && button('Carry on', carryOn)));
  },
  fresh: (it) => marked('-', '', opens(it.id, 'A fresh lead took over, with everything on record', 'What it was told', h('div', { class: 'brief' }, it.told.split('\n\n').map((part) => { const [head, ...rest] = part.split('\n'); return rest.length ? h('section', {}, h('h3', {}, head), prose(rest.join('\n'))) : h('p', {}, head); })))),
  kept: ({ id, decision }) => marked('✓', '', opens(id, `Written down: ${decision.question}`, 'Show', h('div', { class: 'did' }, h('p', {}, 'You said, without being asked:'), h('pre', {}, decision.words)))),
  ask: drawAsk,
  set: drawSet,
};
const banner = () => h('pre', { class: 'banner', 'aria-hidden': 'true' }, '  __ _  ___\n / _` |/ _ \\\n| (_| |  __/\n \\__,_|\\___|');

function drawAsk(it, p) {
  const { decision } = it, { kind, about } = decision, head = rules.heading(decision), folder = kind === 'trust' ? about.folders.map(homeless).join(', ') : p.folder;
  const where = kind === 'trust' ? 'Say yes if you know where everything in it came from. You\'re asked once for each folder.' : kind !== 'permission' ? '' : about.what === 'edit' ? `In the folder ae keeps for ${p.name}. Nothing else changes.` : `It runs in ${folder || `the folder ae keeps for ${p.name}`}, as you. It can read and change files there.`;
  const exact = kind === 'trust' ? folder : kind === 'permission' ? rules.inPlace(decision.question) : '';
  const replaced = decision.replaces && kept.decisions.get(decision.replaces);
  const before = decision.replaces && h('p', { class: 'muted' }, replaced ? `Now it's: ${replaced.question} ${rules.answered(replaced)}. ` : 'This would change something you decided before. ', `Why change it: ${decision.replaces_why}`);
  if (decision.state === 'withdrawn') return marked('-', '', opens(it.id, `Not answered: ${exact || head}`, 'Show', h('div', { class: 'did' }, h('p', {}, head), h('p', { class: 'muted' }, decision.why))));
  if (decision.state === 'answered') {
    const no = decision.choices?.[0] === 'no';
    if (kind === 'trust' && no) return marked('-', '', h('div', { class: 'note' }, `You don't trust ${folder}, so there's no lead here. What you write is kept.`, p.trust === decision && button('Ask me again', again)));
    const line = kind === 'trust' ? `You trust ${folder}` : kind === 'permission' ? `${{ yes: 'Yes', always: 'Yes, and always here', no: 'No' }[decision.choices[0]]}: ${rules.oneLine(exact)}` : `${head} ${rules.answered(decision)}`;
    return marked(no ? '-' : '✓', '', opens(it.id, line, 'Show', h('div', { class: 'did' }, h('p', {}, head), exact && h('pre', {}, exact), about.detail && h('pre', {}, about.detail), decision.words && h('p', {}, `You wrote: ${decision.words}`), before, decision.pick_why && h('p', { class: 'muted' }, `Its reason for its pick: ${decision.pick_why}`), where && h('p', { class: 'muted' }, where))));
  }
  const writes = about.what === 'edit', line = (one) => h('span', { class: { '+': 'plus', '-': 'minus' }[one[0]] }, one.replace(/^[-+]/, '') || ' ');
  const small_ = { always: about.always && `Any command that starts with ${about.always}, in this project only.`, no: kind === 'permission' && (about.what === 'edit' ? 'It stays in this conversation.' : 'It carries on without.') };
  const detail = (one) => (decision.kind === 'question' ? one.detail : small_[one.id]);
  const label = (one) => (kind === 'permission' ? { yes: about.what === 'edit' ? 'Yes, write it' : 'Yes, this once' }[one.id] || one.label : one.label);
  const choose = decision.many ? drawTicks(decision) : h('div', { class: 'choices' }, decision.options.map((one) => h('button', { type: 'button', 'data-f': `${decision.id}${one.id}`, onclick: () => answer(decision, [one.id]) }, h('span', {}, label(one), decision.pick.includes(one.id) && h('span', { class: 'pick' }, ' · the lead\'s pick'), detail(one) && h('small', {}, detail(one)), decision.pick.includes(one.id) && decision.pick_why && h('small', {}, decision.pick_why)))),
    kind === 'question' && !decision.replaces && decision.options.length > 0 && h('button', { type: 'button', 'data-f': `${decision.id}own`, 'aria-expanded': String(ui.own === decision.id), onclick: () => { ui.own = ui.own === decision.id ? '' : decision.id; ui.typed = ''; changed(); tail()?.querySelector('.field input')?.focus(); } }, h('span', {}, 'Something else')));
  const words = kind === 'question' && !decision.replaces && (ui.own === decision.id || !decision.options.length) && field('Your answer', 'Answer', (text) => { if (!text) return 'There\'s no answer in that.'; answer(decision, null, text); return ''; });
  return h('div', { class: 'ask', role: 'group', 'aria-label': head }, marked('●', 'you', h('h3', {}, head), h('div', { class: 'body' }, exact && h('pre', { class: 'exact' }, exact, writes && about.detail && [`\n`, about.detail.split('\n').map(line)]), kind === 'permission' && !writes && about.detail && h('p', { class: 'prose' }, about.detail), kind === 'trust' && h('p', { class: 'prose' }, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'), before, where && h('p', { class: 'muted' }, where), choose, words)));
}
const ticks = (decision) => { if (!ui.ticked.has(decision.id)) ui.ticked.set(decision.id, new Set(decision.pick)); return ui.ticked.get(decision.id); };
function tickBox(decision, id, ...words) {
  const on = ticks(decision), box = h('input', { type: 'checkbox', checked: on.has(id), 'data-f': `${decision.id}${id}`, onchange: () => { if (box.checked) on.add(id); else on.delete(id); changed(); } });
  return h('label', {}, box, h('span', { class: 'box', 'aria-hidden': 'true' }, on.has(id) ? '[x]' : '[ ]'), h('span', { class: 'what' }, words));
}
function drawTicks(decision) {
  const on = ticks(decision);
  return [h('ul', { class: 'changes' }, decision.options.map((one) => h('li', { class: on.has(one.id) ? '' : 'off' }, tickBox(decision, one.id, h('b', {}, one.label)), one.detail && h('div', { class: 'rest muted' }, one.detail)))), decision.pick_why && h('p', { class: 'muted' }, `The lead ticked its own pick: ${decision.pick_why}`),
    h('div', { class: 'do' }, button(on.size ? `Choose ${on.size === 1 ? 'this one' : `these ${on.size}`}` : 'Nothing is ticked', () => answer(decision, decision.options.map((one) => one.id).filter((id) => on.has(id))), 'solid yes', { disabled: !on.size, 'data-f': `${decision.id}yes` }), button('None of them', () => answer(decision, []), 'solid'))];
}
function drawSet(it, p) {
  const { decision } = it, set = rules.set(decision), on = ticks(decision), open = set.state === 'open', busy = p.working || Boolean(ui.down);
  const result = (row) => (row.res === 'made' ? ['✓', '', ''] : row.res === 'failed' ? ['!', 'bad', ` · not made, ${row.problem.replace(/\.$/, '')}`] : row.res ? ['', '', ''] : ['-', '', ' · left as it was']);
  const line = (row) => { const [mark, cls, words] = result(row); return [h('span', { class: `box mark ${cls}`, 'aria-hidden': 'true' }, ' ', mark || spin()), h('span', { class: 'what' }, h('b', {}, row.what), ` ${row.title}`, h('span', { class: `res ${cls}` }, words, row.made.length > 0 && ` · it's ${row.made.join(', ')}`))]; };
  const list = h('ul', { class: 'changes' }, set.rows.map((row) => h('li', { class: open ? (on.has(row.id) ? '' : 'off') : row.chosen ? '' : 'off' }, open ? tickBox(decision, row.id, h('b', {}, row.what), ` ${row.title}`) : line(row), h('div', { class: 'rest' }, opens(`${it.id}${row.id}+`, row.why, 'Exact change', h('dl', { class: 'was' }, h('dt', {}, 'Now'), h('dd', {}, row.now), h('dt', {}, 'Then'), h('dd', {}, row.then)))))));
  const all = set.rows.length;
  if (open) return h('div', { class: 'ask', role: 'group', 'aria-label': set.name }, marked('●', 'you', h('h3', {}, `${set.name}: ${many(all, 'ticket change')}`), h('div', { class: 'body' }, set.why && h('p', { class: 'prose' }, set.why), list, h('div', { class: 'do' }, button(!on.size ? 'Nothing is ticked' : on.size === all ? (all === 1 ? 'Approve it' : `Approve all ${all}`) : `Approve ${on.size}, leave ${all - on.size}`, () => answer(decision, set.rows.map((row) => row.id).filter((id) => on.has(id))), 'solid yes', { disabled: !on.size || busy, 'data-f': `${decision.id}yes` }), button('None of them', () => answer(decision, []), 'solid', { disabled: Boolean(ui.down) })), h('p', { class: 'muted' }, 'Or say what to change, such as "leave out 12". Only what you approve is made.'))));
  if (set.state === 'none') return marked('-', '', opens(it.id, `${set.name}: none of them. Nothing changed`, 'Show', list));
  if (set.state === 'replaced') return marked('-', '', opens(it.id, `${set.name}: replaced by a newer set. Nothing changed`, 'Show', list));
  if (set.state === 'making') return h('div', { class: 'ask' }, marked(spin(), '', h('h3', {}, `${set.name}: making ${many(set.chosen, 'change')}`), h('div', { class: 'body' }, list)));
  if (!set.failed) return marked('✓', '', opens(it.id, `${set.name}: ${set.made === all ? `all ${all}` : `${set.made} of ${all}`} made`, 'Show', list));
  const retry = async () => { for (const row of set.rows) if (row.res === 'failed') await tell('retry', { decision: decision.id, part: row.id }); };
  return h('div', { class: 'ask' }, marked('!', 'bad', h('h3', {}, `${set.name}: ${set.made} made, ${set.failed} not`), h('div', { class: 'body' }, list, h('div', { class: 'do' }, button(set.failed === 1 ? 'Try that one again' : `Make the other ${set.failed}`, retry, 'solid', { disabled: busy })))));
}
function field(label, name, take) {
  const wrong = h('p', { role: 'alert' }), box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': 'field', oninput: () => { ui.typed = box.value; } });
  box.value = ui.typed;
  return h('form', { class: 'field', onsubmit: async (e) => { e.preventDefault(); wrong.textContent = await take(box.value.trim()); } }, h('label', {}, label, box), h('button', { type: 'submit', class: 'solid' }, name), wrong);
}

/* What's in the way. [mark, heading, words, button] */
const WRONG = {
  down: () => ['bad', 'ae isn\'t running', ['What you see is saved, and so is what you write. To start it again, type ', h('code', {}, 'ae app'), ' in a terminal. This page carries on by itself once it\'s back.'], 'Try again'],
  locked: () => ['bad', 'ae was started again', ['This page is from before that. Type ', h('code', {}, 'ae app'), ' in a terminal. It opens a new page, and this one carries on too.'], 'Try again'],
  missing: () => ['bad', 'Claude Code isn\'t on this laptop', ['The lead needs it to answer. Install it from claude.com/claude-code, then check again. What was said before is all here.'], 'Check again'],
  'signed out': () => ['bad', 'Claude Code is signed out', ['Type ', h('code', {}, 'claude'), ' in a terminal and sign in there. ae never sees your password.'], 'Check again'],
  limit: (one) => ['', `Claude's usage limit is reached${until(one) && ` until ${until(one)}`}`, [`You can go on writing. It waits here and goes ${until(one) ? `at ${until(one)}` : 'once that\'s over'}, and so does what was cut off.`], 'Try now'],
  'no folder': (one) => ['bad', 'The project\'s folder isn\'t there', [one.text], 'Check again'],
  elsewhere: (one) => ['bad', 'This lead is open somewhere else', [one.text], 'Check again'],
  "can't start": (one) => ['bad', 'The lead can\'t start', [one.text], 'Try again'],
};
function wrong(how) {
  const [cls, head, words, press] = WRONG[how.how](how);
  return h('section', { class: 'wrong' }, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, cls ? '!' : '-'), h('div', {}, h('h3', {}, head), h('p', {}, words), button(ui.trying ? 'Trying...' : press, again, 'solid', { disabled: Boolean(ui.trying), 'data-f': 'again' })));
}

let sigs = {};
const fresher = (key, what) => { const sig = JSON.stringify(what); if (sigs[key] === sig) return false; sigs[key] = sig; return true; };
/** Draws again without losing where the keyboard is. */
function redraw(box, ...inside) {
  const f = box.contains(document.activeElement) && document.activeElement.dataset.f;
  box.replaceChildren(...inside.flat(9).filter(Boolean));
  if (f) box.querySelector(`[data-f="${CSS.escape(f)}"]`)?.focus({ preventScroll: true });
}

function drawPlaces(all) {
  const you = all.filter((p) => p.s.you).length, others = all.filter((p) => p.s.you && p.id !== ui.view).length;
  document.title = you ? `ae (${you})` : 'ae';
  const how = ui.down ? { how: ui.down } : all.map((p) => p.trouble).find((one) => one && ['missing', 'signed out', 'limit'].includes(one.how));
  if (!fresher('places', [all.map((p) => [p.id, p.name, p.folder, p.s, p.s.at && shortDay(p.s.at), Boolean(drafts[p.id])]), ui.view, how, ui.adding, ui.other, ui.trying, ui.folders, ui.ready, problem])) return;
  $('count').replaceChildren(!ui.ready && !all.length ? '' : all.length ? many(all.length, 'project') : 'no projects yet', ...(you ? [' · ', h('b', {}, `${you} need${you === 1 ? 's' : ''} you`)] : []));
  $('back').textContent = others ? `< ${others} need${others === 1 ? 's' : ''} you` : '< Projects';
  $('back').classList.toggle('you', others > 0);
  const state = (p) => { const { s } = p; return h('span', { class: `state ${s.you ? 'you' : s.fresh ? 'fresh' : ''}` }, s.work && [spin(), ' '], s.you && '● ', s.you ? 'Needs you' : s.work || (s.fresh ? `${s.fresh} new` : s.at ? shortDay(s.at) : 'Nothing said yet'), drafts[p.id] && p.id !== ui.view && ' · draft'); };
  redraw($('places').firstElementChild, banner(), how && wrong(how), problem && h('p', { class: 'muted' }, problem), all.length > 0 && h('h2', {}, 'Talk to a lead'),
    h('ul', {}, all.map((p, i) => h('li', {}, h('button', { type: 'button', class: 'place', 'data-f': p.id, 'aria-current': p.id === ui.view && 'page', onclick: () => go(p.id) }, h('span', { class: 'n', 'aria-hidden': 'true' }, i < 9 ? i + 1 : ''), h('span', { class: 'name' }, p.name, !p.project.folders.some((one) => one.repository) && h('small', {}, 'no repository')), state(p), h('span', { class: `last ${p.s.you ? 'wants' : ''}` }, p.s.about))))),
    ui.ready && h('div', { id: 'add' }, ui.adding || !all.length ? drawAdd(all.length) : button('Add a project', async () => { await findFolders(); ui.adding = true; changed(); $('places').querySelector('.choices button')?.focus(); })));
}
function drawAdd(some) {
  const turn = (to) => () => { ui.other = ui.other === to ? '' : to; ui.typed = ''; changed(); $('places').querySelector('.field input')?.focus(); };
  const wrongAdd = h('p', { class: 'muted', role: 'alert' });
  return [h('h2', {}, some ? 'Add a project' : 'What would you like to work on?'), !some && h('div', { class: 'prose' }, h('p', {}, `Each project has a lead: someone to think with, who knows where things stand and keeps what you agree.${ui.folders.length ? ' These folders are on this laptop.' : ''}`)),
    h('div', { class: 'choices' }, ui.folders.map(({ name, path }) => h('button', { type: 'button', 'data-f': `add${path}`, onclick: async () => { wrongAdd.textContent = await addProject(name, path); } }, h('span', {}, name, h('small', {}, homeless(path))))),
      h('button', { type: 'button', 'data-f': 'addfolder', 'aria-expanded': String(ui.other === 'folder'), onclick: turn('folder') }, h('span', {}, 'Another folder'))), wrongAdd,
    ui.other === 'folder' && field('Where it is, such as ~/Projects/my-app', 'Add it', (path) => (/^(~|\/|[a-z]:[\\/])/i.test(path) && rules.lastPart(path) !== '~' && rules.lastPart(path) ? addProject(rules.lastPart(path), path) : 'Start it with ~/ or /, and end it with the folder.')),
    h('div', { class: 'choices' }, h('button', { type: 'button', 'data-f': 'addname', 'aria-expanded': String(ui.other === 'name'), onclick: turn('name') }, h('span', {}, 'Something without a folder', h('small', {}, 'A move, a report, a trip. It needs no code.')))),
    ui.other === 'name' && field('What it\'s called', 'Add it', (name) => addProject(name, '')),
    some > 0 && button('Never mind', () => { ui.adding = false; ui.other = ''; changed(); })];
}

/* The conversation: only what changed is drawn again */
let drawn = new Map();
const scroll = $('scroll');
function rows(p) {
  const talk = talks.get(p.id), list = [];
  if (talk?.more) list.push({ id: 'earlier', k: 'earlier', n: talk.earlier });
  let was = '', news = false;
  for (const it of p.list) {
    const d = ['thinking', 'cut'].includes(it.id) ? was || day(Date.now()) : day(it.at);
    if (d !== was) list.push({ id: `day${d}`, k: 'day', text: d });
    was = d;
    if (ui.news && !news && it.place >= ui.news) { news = true; list.push({ id: 'new', k: 'new' }); }
    list.push(it);
  }
  if (!p.list.length && ui.ready) list.push({ id: 'empty', k: 'empty', text: `Nothing said yet. Tell the lead what ${p.name} is for, or just start with what's on your mind.` });
  return list;
}
function drawLog(p, all) {
  if (all) { drawn = new Map(); $('log').replaceChildren(); }
  const list = rows(p), keep = new Set(list.map((it) => it.id)), end = p.list.at(-1);
  let grew = all, before = null;
  for (const [key, one] of drawn) if (!keep.has(key)) { one.el.remove(); drawn.delete(key); grew = true; }
  for (const it of list) {
    const ask = it.decision?.state === 'open', sig = JSON.stringify([it, it === end, p.refused, p.working, p.queue.length > 0, ui.down, p.trouble?.how, ask && ui.own, ask && [...ticks(it.decision)]]), had = drawn.get(it.id);
    if (ask && !ui.shown.has(it.decision.id)) ui.shown.set(it.decision.id, Date.now());
    if (!had) {
      const el = h('li', { class: it.k === 'day' ? 'day' : null }, it.k === 'day' ? it.text : DRAW[it.k](it, p));
      if (before) before.after(el); else $('log').prepend(el);
      drawn.set(it.id, { el, sig }); grew = true; before = el;
      continue;
    }
    if (before ? before.nextSibling !== had.el : $('log').firstChild !== had.el) { if (before) before.after(had.el); else $('log').prepend(had.el); }
    if (had.sig !== sig) {
      const old = it.k === 'lead' && had.el.querySelector('.prose');
      if (old) patch(old, prose(it.text)); else redraw(had.el, DRAW[it.k](it, p));
      had.sig = sig; grew = true;
    }
    before = had.el;
  }
  if (grew) place();
}
/** While words come in, only the last part changes, so what's selected above it stays selected. */
function patch(old, fresh) {
  const a = [...old.children], b = [...fresh.children];
  b.forEach((el, i) => { if (!a[i]) old.append(el); else if (!a[i].isEqualNode(el)) a[i].replaceWith(el); });
  a.slice(b.length).forEach((el) => el.remove());
}
let current = null; // the project on screen, as last drawn
const tail = () => (current?.asks ? drawn.get(current.asks.id)?.el : null);
/** Keeps to the end while they're there. A question taller than the window is shown from its top, once. */
function place(force) {
  if (!ui.stuck && !force) { measure(); return; }
  const el = tail(), key = el && current.asks.id, news = ui.news && drawn.get('new')?.el;
  if (el && el.offsetHeight > scroll.clientHeight - 60) { if (force || ui.placed !== key) scroll.scrollTop = el.offsetTop - 14; ui.placed = key; }
  else if (news && ui.placed !== 'new' && scroll.scrollHeight - news.offsetTop > scroll.clientHeight) { scroll.scrollTop = news.offsetTop - 14; ui.placed = 'new'; }
  else if (!(news && ui.placed === 'new')) scroll.scrollTop = scroll.scrollHeight;
  measure();
}
function measure() {
  const el = tail(), near = scroll.scrollHeight - scroll.scrollTop - scroll.clientHeight < 80, box = el?.getBoundingClientRect(), view = scroll.getBoundingClientRect();
  const seen = box && box.top < view.bottom - 80 && box.bottom > view.top + 40, you = Boolean(el && !seen);
  ui.stuck = near || Boolean(seen);
  if (near && ui.placed === 'new') ui.placed = '';
  $('latest').hidden = you ? false : near || Boolean(seen);
  $('latest').textContent = you ? 'It needs you' : 'Back to the latest';
  $('latest').classList.toggle('you', you);
}
scroll.addEventListener('scroll', measure, { passive: true });
$('latest').onclick = () => { ui.stuck = true; ui.placed = ''; ui.news = 0; const el = tail(); scroll.scrollTop = el ? el.offsetTop - 14 : scroll.scrollHeight; measure(); toBox(); };
async function earlier(whole) {
  const id = ui.view, talk = talks.get(id), from = scroll.scrollHeight - scroll.scrollTop;
  try { do await fetchPart(id, Math.min(...[...talk.entries.values()].map((one) => one.place))); while (whole && talk.more && ui.view === id); } catch { return; }
  if (ui.view !== id) return;
  ui.stuck = false;
  changed();
  scroll.scrollTop = scroll.scrollHeight - from;
  $('log').querySelector('button')?.focus({ preventScroll: true });
}

const STATES = { down: 'not running', locked: 'not running', missing: 'can\'t start', 'signed out': 'signed out', 'no folder': 'can\'t start', elsewhere: 'open elsewhere', "can't start": 'can\'t start' };
function drawDock(p) {
  const how = ui.down ? { how: ui.down } : p.trouble, limit = how?.how === 'limit', asks = Boolean(p.asks);
  const state = how ? STATES[how.how] || (until(how) ? `waits until ${until(how)}` : 'waits') : asks ? 'waits for you' : p.starting ? 'getting ready' : p.working ? 'working' : !p.refused && ['ready', 'working'].includes(p.session?.state) ? 'ready' : 'not started';
  if (fresher('head', [p.id, p.name, state, p.folder])) {
    $('name').textContent = p.name;
    const last = p.folder.search(/[\\/][^\\/]*$/); // what's before it gives way when there's no room
    $('kind').title = p.folder;
    $('kind').replaceChildren(...(last > 0 ? [h('span', {}, p.folder.slice(0, last)), h('span', {}, p.folder.slice(last))] : [h('span', {}, p.folder || 'no repository')]));
    $('lead').replaceChildren(...[(p.working && !asks) || p.starting ? [spin(), ' '] : [], small.matches ? '' : 'lead: ', state].flat());
    $('lead').className = how && !limit ? 'bad' : asks && !how ? 'you' : '';
  }
  const goes = limit ? (until(how) ? `goes at ${until(how)}` : 'goes when that\'s over') : how ? 'goes once that\'s put right' : p.trust?.state === 'open' || p.refused ? 'waits for a yes to the folder' : p.starting || !p.working ? 'goes when it\'s ready' : asks ? 'goes after your answer' : 'goes when it\'s finished';
  const freshens = p.starting && p.list.at(-1)?.k === 'fresh';
  if (fresher('above', [p.id, how, ui.trying, p.queue.map((one) => one.id), goes, p.starting, freshens])) redraw($('above'), how && wrong(how), p.starting && !p.queue.length && h('div', { class: 'waits' }, h('span', {}, freshens ? 'A fresh lead is reading what\'s on record. You can go on writing.' : 'The lead is getting ready. You can already write.')),
    p.queue.map((one) => h('div', { class: 'waits' }, h('span', {}, `> ${one.text}`), h('span', {}, goes), button('Take it back', () => takeBack(one), 'plain', { 'data-f': one.id }))));
  const can = canSend(p);
  $('stop').hidden = !p.working || Boolean(ui.down);
  $('send').disabled = !can;
  $('say').placeholder = !can ? (small.matches ? 'Can\'t be sent yet' : 'You can write. It can\'t be sent yet') : asks ? (small.matches ? 'Or say something else' : 'Say something else, and answer above') : small.matches ? 'Say anything' : `Say anything to ${p.name}'s lead`;
  if (fresher('keys', [ui.hint, p.working && !asks, p.id, small.matches])) redraw($('keys'), ui.hint && h('p', { id: 'hint', class: 'loud', role: 'status' }, ui.hint), COMMANDS.map(([name, words, run]) => button(name, () => { hint(''); run().then(() => changed()); }, '', { title: words })), !ui.hint && h('span', { id: 'hint' }, p.working && !asks ? 'Esc stops it' : 'Shift+Enter for a new line'));
}
function hint(words) { ui.hint = words; }

function changed(all) {
  const every = chats().map((one) => look(one.id));
  current = every.find((p) => p.id === ui.view) || null;
  $('app').dataset.view = current ? 'talk' : 'home';
  $('talk').hidden = !current;
  drawPlaces(every);
  if (current) { drawDock(current); drawLog(current, all); noteSeen(); }
}

/* ---- the box and the keys ---- */
const box = $('say');
const grow = () => { box.style.height = 'auto'; box.style.height = `${box.scrollHeight}px`; if (ui.stuck) place(); };
function typed() {
  if (box.value) drafts[ui.view] = box.value; else delete drafts[ui.view];
  try { localStorage.setItem(DRAFTS, JSON.stringify(drafts)); } catch { /* a private window */ }
  grow();
}
const toBox = () => { if (!matchMedia('(pointer: coarse)').matches) box.focus({ preventScroll: true }); };
box.oninput = () => { typed(); if (ui.hint) { hint(''); drawDock(current); } };
$('line').onsubmit = async (e) => {
  e.preventDefault();
  const words = box.value, id = ui.view;
  hint('');
  box.value = ''; typed();
  if (!await send(words)) { // it stays in the box, also if they went elsewhere meanwhile
    if (ui.view === id) { box.value = box.value ? `${words}\n${box.value}` : words; typed(); } else drafts[id] = words;
  }
  changed();
};
const stop = () => { tell('stop', { conversation: ui.view }); toBox(); };
$('stop').onclick = stop;
const choices = () => [...(tail()?.querySelectorAll('.choices button, .changes input, .field input, .do button:not(:disabled)') || [])];
box.onkeydown = (e) => {
  if (e.isComposing) return;
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('line').requestSubmit(); } else if (e.key === 'ArrowUp' && !box.value && choices().length) { e.preventDefault(); choices().at(-1).focus(); }
};
document.addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
  const el = document.activeElement, inBox = el.tagName === 'TEXTAREA' || (el.tagName === 'INPUT' && el.type === 'text'), move = { ArrowUp: -1, ArrowDown: 1 }[e.key];
  if (!current) {
    if (inBox) { if (e.key === 'Escape') { ui.other = ''; changed(); } return; }
    const list = [...$('places').querySelectorAll('button:not(:disabled)')], nth = /^[1-9]$/.test(e.key) && chats()[e.key - 1];
    if (nth) { e.preventDefault(); go(nth.id); } else if (move) { e.preventDefault(); list[(list.indexOf(el) + (list.includes(el) ? move : move > 0 ? 1 : 0) + list.length) % list.length]?.focus(); }
    return;
  }
  if (e.key === 'Escape') { if (current.working) stop(); toBox(); return; }
  const list = choices(), i = list.indexOf(el);
  if (move && i >= 0) { e.preventDefault(); (list[i + move] || (move > 0 ? box : el)).focus(); return; }
  if (e.key.length === 1 && e.key !== ' ' && !inBox) box.focus({ preventScroll: true }); // typing always lands in the box
});
$('home').onclick = () => go('');
$('back').onclick = () => go('');
small.addEventListener('change', () => { sigs = {}; changed(); });
document.addEventListener('visibilitychange', () => { if (!document.hidden) changed(); });
new ResizeObserver(() => { if (ui.stuck) place(); else measure(); }).observe(scroll);

api.onKey(() => { ui.ready = false; listen(); });
changed();
api.unlock().catch(() => {}).then(listen);
