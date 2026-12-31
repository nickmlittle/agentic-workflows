'use strict';
const KEEP = 'ae-355-v2';
const $ = (id) => document.getElementById(id), narrow = matchMedia('(max-width: 899px)');
function h(tag, props = {}, ...inside) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === false || v == null) continue;
    if (k.startsWith('on')) el[k] = v; else if (k === 'class') el.className = v; else if (k === 'value') el.value = v; else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...inside.flat(9).filter((one) => one !== false && one != null && one !== ''));
  return el;
}
const NS = 'http://www.w3.org/2000/svg';
const svg = (tag, props, ...inside) => { const el = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(props)) el.setAttribute(k, v); el.append(...inside); return el; };
const ICONS = { plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01', more: 'M5 12h.01M12 12h.01M19 12h.01', gear: 'M12 9a3 3 0 1 0 .01 0zM12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2', pulse: 'M3 12h4l3-7 4 14 3-7h4' };
const icon = (name) => svg('svg', { class: 'ico', viewBox: '0 0 24 24', 'aria-hidden': 'true' }, svg('path', { d: ICONS[name] }));
const turning = () => svg('svg', { class: 'turn', viewBox: '0 0 12 12', 'aria-hidden': 'true' }, svg('path', { d: 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.6' }));
const button = (words, onclick, cls = 'btn', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const unseen = (words) => h('span', { class: 'unseen' }, words);
const tell = (words) => { $('tell').textContent = ''; $('tell').textContent = words; };

/* The states that can be looked at, for index.html. [id, name, what to try] */
const CASES = [
  ['normal', '1. A usual day, on Now', 'Press any piece of work. Then try the "…" beside a project.'],
  ['running', '1. A builder at work: Pause and Stop', 'Press Stop, then Carry on or End this work.'],
  ['stopped', '1. Stopped by you: carry on or end', 'End this work asks twice.'],
  ['refused', '1. You said no to the merge', 'Ask me again, or end it.'],
  ['limit', '1. Waits for Claude\'s usage limit', 'Try now, or have Codex take over.'],
  ['ending', '1. Asked a second time before it ends', ''],
  ['ended', '1. Ended', ''],
  ['turn', '2. No chat yet: waits its turn', 'What Today\'s page showed for it, here.'],
  ['nochat', '2. No chat: stopped before a builder began', 'Carry on, or end it.'],
  ['ready', '2. No chat: its copy is being got ready', ''],
  ['merged', '2. No chat: the lead merged a small fix', ''],
  ['commands', '3. The lead\'s commands', 'Type in the box, or press "/". Arrows and Enter choose.'],
  ['fresh', '3. After a new lead started', 'Open "What it was told".'],
  ['busy', '3. /fresh while the lead is at work', 'Press "/", then fresh lead.'],
  ['work', '4. Settings: work is on, with folders', 'Switch work off (asks twice), and take a folder back.'],
  ['off', '4. Work is switched off', 'Then look at the work that waits.'],
  ['offwork', '4. A piece of work while work is off', ''],
  ['alerts', '5. Alerts: off', 'Turn them on.'],
  ['alertson', '5. Alerts: on', ''],
  ['blocked', '5. Alerts: the browser blocks them', ''],
  ['nosupport', '5. Alerts: the browser has none', ''],
  ['health', '6. Health: a usual project', 'Set a limit of 60 seconds. Clear the ticked worktrees.'],
  ['slow', '6. Health: the tests got slower', '"Slow tests" also shows under the project in the list.'],
  ['looking', '6. Health: still working it out', ''],
  ['healthwrong', '6. Health: couldn\'t be worked out', 'Press Try again.'],
  ['healthempty', '6. Health: nothing to show yet', ''],
  ['cleared', '6. Health: cleared, but one stayed', ''],
  ['paused', '1. Paused by you', 'Continue, stop or end it.'],
  ['treeserror', '6. Worktrees: couldn\'t be looked at', 'Press Look again.'],
  ['treesclearing', '6. Worktrees: being cleared', ''],
  ['treessome', '6. Worktrees: some couldn\'t be looked at', ''],
  ['building', '7. While it builds: changes so far', 'Press the counts under the steps. Open a file.'],
  ['testing', '7. ae runs the tests', 'Press the test count.'],
  ['reviewing', '7. A reviewer reads it', 'The builder\'s report is there.'],
  ['fixing', '7. Fixing: findings and their ticks', 'Open a finding\'s "Why it matters".'],
  ['failed', '7. ae\'s tests failed', 'Open "What it said".'],
  ['built', '7. Built: what came of it', 'Findings, checks, files and report.'],
  ['fileslooking', '7. Changes: still looking', ''],
  ['filesgone', '7. Changes: can\'t be shown', ''],
  ['filesnone', '7. Changes: none yet', ''],
  ['filesmany', '7. Changes: too many to show', ''],
  ['nochecks', '7. A project with no checks', ''],
  ['down', 'State: ae isn\'t running', 'Nothing can be pressed that would need ae.'],
];
/* end of cases */

const PROJECTS = ['harbor-shop', 'tide-tables'];
const STREAMS = { 'harbor-shop': 'Faster checkout', 'tide-tables': 'Printing' };
const BRIEF = { gift: 'A customer can add a note to an order. It\'s printed on the packing slip.', refund: 'A refund goes back to the card that paid, without asking for it again.', address: 'Fill in the street from the postcode at checkout.', emails: 'Send one email when an order leaves, with the parcel\'s number.', stock: 'Download the stock count as a file for the accountant.', pdf: 'A receipt can be downloaded as a PDF.', typo: 'The button on the basket said "Procede".' };
const START = () => ({
  gift: { title: 'Gift notes on an order', project: 'harbor-shop', state: 'running', chat: true, n: 41 },
  refund: { title: 'Refund to the same card', project: 'harbor-shop', state: 'stopped', chat: true, n: 44 },
  address: { title: 'Address from the postcode', project: 'harbor-shop', state: 'refused', phase: 'final', chat: true, n: 38 },
  emails: { title: 'One email when it leaves', project: 'harbor-shop', state: 'limit', chat: true, n: 46 },
  stock: { title: 'Stock count as a file', project: 'harbor-shop', state: 'turn', chat: false, n: 47 },
  pdf: { title: 'Receipt as a PDF', project: 'harbor-shop', state: 'stopped', chat: false, n: 48 },
  typo: { title: 'Spelling on the basket button', project: 'harbor-shop', state: 'done', chat: false, n: 49 },
});
const KINDS = [['you', 'Something needs you', 'A question of a lead, or of someone at work.', true], ['merge', 'Work is ready to merge, or has merged', '', true], ['stuck', 'Something failed or got stuck', 'Work that can\'t go on by itself, or a lead that can\'t answer.', true], ['main', 'The tests on main broke', 'Once ae finds out, which is when it\'s about to merge something by itself.', true], ['said', 'The lead has answered', 'While you were elsewhere.', true], ['stages', 'Each step that begins or ends', '', false]];
const TREES = () => [
  { id: 'a', name: 'harbor-shop-31', about: 'Merged, with #87. Its branch goes too, here and on GitHub.', meta: 'Last changed 6 days ago · 310 MB', on: true },
  { id: 'b', name: 'harbor-shop-35', about: 'Merged, with #91. Its branch goes too, here and on GitHub.', meta: 'Last changed 3 days ago · 295 MB', on: true },
  { id: 'c', name: 'harbor-shop-40', about: 'Nothing in it yet. Its branch goes too.', meta: 'Last changed today · 12 MB', on: false },
  { id: 'd', name: 'harbor-shop-44', why: 'ae isn\'t done with it: it\'s for ticket 44.', meta: 'Last changed today · 330 MB' },
  { id: 'e', name: 'harbor-shop-try', why: 'It has 3 files that nobody committed.', meta: 'Last changed 2 weeks ago · 1.1 GB' },
];
const fresh = () => ({ panel: '', offTide: false, seen: false, bdrafts: {}, sent: {}, prev: null, trees2: '', view: 'now', task: 'gift', project: 'harbor-shop', tab: 'projects', work: START(), ending: false, off: false, offAsk: false, folders: ['~/Projects/harbor-docs', '~/Downloads/supplier-prices'], said: [], drafts: {}, about: {}, slash: false, leadBusy: false, mark: 0, alerts: { on: false, how: 'default', kinds: {} }, limit: '', trees: TREES(), clearAsk: false, came: [], health: '', pressed: '' });
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
const ui = { menu: '', more: false, open: new Set(), hint: '', closed: false, focus: '', note: '' };

const down = () => S.health === 'down';
const go = (view, more = {}) => { if (['lead', 'health', 'settings'].includes(view) && view !== S.view) S.prev = { view: S.view, task: S.task, project: S.project, tab: S.tab }; S.slash = false; S.panel = ''; Object.assign(S, { view, ending: false, offAsk: false, clearAsk: false }, more); ui.menu = ui.hint = ''; ui.more = false; ui.focus = '.backhead h1, .chathead h1, .sethead h1, .nowhead h1'; draw(); scrollTo(0, 0); };
const back = (or) => { const to = S.prev; S.prev = null; if (!to) return go(or); go(to.view, { task: to.task, project: to.project, tab: to.tab }); S.prev = null; };
const offIn = (p) => (p === 'harbor-shop' ? S.off : S.offTide);
const stateOf = (w) => (offIn(w.project) && !['done', 'ended'].includes(w.state) ? 'off' : w.state);
const slow = (p) => S.health === 'slow' && p === 'harbor-shop';
const stub = (what) => () => { ui.more = false; ui.menu = ''; ui.note = `${what} isn't part of this drawing.`; tell(ui.note); draw(); setTimeout(() => { ui.note = ''; draw(); }, 2200); };

/* ---- the list on the left, the phone's bar and sheet ---- */
const menuOf = (p) => [['New stream', 'plus', stub('New stream')], ['Settings', 'gear', () => go('settings', { tab: 'projects', project: p })], ['Health', 'pulse', () => go('health', { project: p }), slow(p) ? 'slow tests' : ''], ['Backlog', 'backlog', stub('Backlog')]];
function side() {
  const item = (words, run, more = {}) => h('li', {}, h('button', { type: 'button', class: `row${more.on ? ' on' : ''}`, 'data-f': more.f || words, onclick: run }, h('span', { class: 'name' }, words), more.tail && h('span', { class: 'tail' }, more.tail)));
  return [h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, h('li', {}, h('button', { type: 'button', class: 'row new', onclick: stub('New') }, icon('plus'), h('span', { class: 'name' }, 'New'))), h('li', {}, h('button', { type: 'button', class: `row gonow${S.view === 'now' ? ' on' : ''}`, 'data-f': 'gonow', onclick: () => go('now') }, h('span', { class: 'name' }, 'Now'), asked() > 0 && h('span', { class: 'tail' }, String(asked()))))),
    PROJECTS.map((p) => h('section', {}, h('div', { class: 'headed' }, h('h3', {}, h('button', { type: 'button', class: 'pname', onclick: stub('Backlog') }, p)),
      h('button', { type: 'button', class: 'dots', 'data-f': `menu${p}`, 'aria-expanded': String(ui.menu === p), onclick: () => { ui.menu = ui.menu === p ? '' : p; draw(); } }, icon('more'), unseen(`${p} menu`))),
    ui.menu === p && !narrow.matches && h('ul', { class: 'menu' }, menuOf(p).map(([words, , run, tail]) => item(words, run, { tail }))),
    h('ul', {},
      item(STREAMS[p], () => go('lead', { project: p }), { on: S.view === 'lead' && S.project === p, f: `s${p}` }),
      S.view === 'health' && S.project === p ? item('Health', () => go('health', { project: p }), { on: true, f: `h${p}` })
        : slow(p) && item('Health', () => go('health', { project: p }), { tail: 'slow tests', f: `h${p}` })))),
    h('div', { class: 'foot' }, h('ul', {}, item('Settings', () => go('settings', { tab: 'general' }), { on: S.view === 'settings' && S.tab === 'general', tail: S.alerts.on && S.alerts.how !== 'granted' ? 'alerts blocked' : '', f: 'gosettings' })),
      h('div', { class: 'allwork' }, button('Pause all work', stub('Pause all work'), 'underlined'), button('Stop all work', stub('Stop all work'), 'underlined')))];
}
function tabs() {
  const tab = (label, ico, on, run) => h('button', { type: 'button', class: on ? 'on' : '', 'data-f': `tab${label}`, onclick: run }, icon(ico), h('span', {}, label));
  return [h('div', { class: 'bar' }, tab('Now', 'now', S.view === 'now' && !ui.more, () => go('now')), tab('Chats', 'chats', S.view === 'chats' && !ui.more, () => go('chats')), tab('Backlog', 'backlog', false, stub('Backlog')), tab('More', 'more', ui.more, () => { ui.more = !ui.more; draw(); })),
    h('button', { type: 'button', class: 'fab', onclick: stub('New') }, icon('plus'), unseen('New'))];
}
const projectSheet = () => ui.menu && narrow.matches && [h('button', { type: 'button', class: 'scrim', onclick: () => { ui.menu = ''; draw(); } }, unseen('Close')),
  h('div', { class: 'sheet', role: 'dialog', 'aria-label': `${ui.menu} menu` }, menuOf(ui.menu).map(([words, ico, run, tail]) => h('button', { type: 'button', 'data-f': words, onclick: run }, icon(ico), h('span', {}, words), tail && h('small', {}, tail))))];
const sheet = () => ui.more && [h('button', { type: 'button', class: 'scrim', onclick: () => { ui.more = false; draw(); } }, unseen('Close')),
  h('div', { class: 'sheet', role: 'dialog', 'aria-label': 'More' }, button('Decided without you', stub('Decided without you'), ''), button('New project', stub('New project'), ''), button('Settings', () => go('settings', { tab: 'general' }), ''))];

const asked = () => Object.values(S.work).filter((w) => stateOf(w) === 'asked').length;
/* ---- Now: only the rows that lead to what's drawn ---- */
const ROW = { asked: 'Merge it?', running: 'Build, at work', paused: 'Paused by you, in Build', stopped: 'Stopped by you', refused: 'You said no to the merge', limit: 'Claude\'s limit, waits in Build until 14:30', turn: 'Waits its turn', ready: 'Getting its copy ready', off: 'Work is switched off' };
const MARK = { running: ['turn', 'at work'], ready: ['turn', 'getting ready'], paused: ['bars', 'paused'], stopped: ['bars', 'stopped'], refused: ['bars', 'not merged'], off: ['bars', 'switched off'], limit: ['ring', 'waits'], turn: ['ring', 'waits'] };
function rowMark(state) {
  if (state === 'asked') return h('span', { class: 'needsdot', role: 'img', 'aria-label': 'waits for you' });
  const [shape, word] = MARK[state] || ['ring', ''];
  return [shape === 'turn' ? turning() : svg('svg', { class: `tickmark ${shape === 'ring' ? 'todo' : 'twobars'}`, viewBox: '0 0 12 12', 'aria-hidden': 'true' }, svg('path', { d: shape === 'ring' ? 'M6 2.2a3.8 3.8 0 1 0 .01 0z' : 'M4 2.5v7M8 2.5v7' })), unseen(word)];
}
const rowWords = (w) => (stateOf(w) === 'off' ? '' : w.paused && w.state === 'running' ? 'Build, pauses after this step' : ROW[stateOf(w)]);
function now() {
  const rows = (p) => Object.entries(S.work).filter(([, w]) => w.project === p && !['done', 'ended'].includes(w.state));
  return [h('header', { class: 'nowhead' }, h('h1', { tabindex: '-1' }, asked() ? `${asked()} waits for you` : 'Nothing waits for you'), !S.seen && h('p', { class: 'asides' }, h('button', { type: 'button', class: 'quiet', 'data-f': 'done1', onclick: () => { S.seen = true; go('work', { task: 'typo' }); } }, '1 done since you left', CHEV()))),
    down() && downSaid(),
    PROJECTS.map((p) => h('section', { class: 'group' }, h('h2', {}, p), offIn(p) && h('p', { class: 'muted offline' }, 'Work is switched off. ', button('Settings', () => go('settings', { tab: 'projects', project: p }), 'underlined', { 'data-f': `offset${p}` })), h('ul', { class: 'rowlist' }, rows(p).length ? rows(p).map(([id, w]) => h('li', { class: 'nr making' }, h('button', { type: 'button', class: 'nl', 'data-f': `n${id}`, onclick: () => go('work', { task: id }) }, h('span', { class: 'nm' }, rowMark(w.paused && w.state === 'running' && stateOf(w) !== 'off' ? 'paused' : stateOf(w))), h('span', { class: 'nn' }, w.title), h('span', { class: 'nw' }, rowWords(w))), h('span', { class: 'more gap' })))
      : h('li', { class: 'muted empty' }, 'Nothing is being built.'))))];
}
const downSaid = () => h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.');
const downBanner = () => down() && h('div', { class: 'banner2', role: 'status' }, h('p', {}, h('b', {}, 'ae isn\'t running. '), 'This is how it was. It comes back by itself once ae is started again.'));

/* ---- a piece of work ---- */
const STEPS = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
function steps(w, state) {
  const on = { build: 0, tests: 0, review: 1, fix: 2, failed: 2, final: 5 }[phaseOf(w)];
  const at = { paused: on, running: on, stopped: w.chat ? on : -1, refused: 5, asked: 5, limit: 0, off: w.chat ? on : -1, turn: -1, ready: -1, done: 6, ended: -1 }[state];
  const word = { paused: 'paused', running: { tests: 'tests, 1 min', fix: 'says 2 of 3 done', final: 'getting ready' }[phaseOf(w)] || 'at work', stopped: 'stopped', refused: 'you said no', limit: 'waits for Claude until 14:30', off: 'switched off', turn: 'waits its turn', ready: 'getting ready', asked: 'needs you', ended: 'ended', done: 'merged' }[state] || '';
  const said = down() && state === 'running' ? '' : word;
  return h('div', { class: 'steps' }, h('ol', { 'aria-label': 'Steps', class: '' }, STEPS.map((name, i) => {
    const current = i === at || (at < 0 && i === 0) || (at === 6 && i === 5), how = i === 3 || i === 4 || (state === 'done' && !w.chat && i > 0 && i < 5) ? 'skipped' : i < at ? 'done' : i === at ? (state === 'refused' ? 'refused' : 'going') : 'waiting';
    return h('li', { class: `${how}${current ? ' current' : ''}`, 'aria-current': current ? 'step' : null }, h('span', { class: 'seg' }), unseen({ done: 'Done: ', going: 'Now: ', waiting: 'Not started: ', skipped: 'Left out: ', refused: 'Stopped here: ' }[how]), h('span', { class: 'label' }, h('b', {}, name), ' ', h('span', { class: `words${current && state === 'asked' ? ' you' : ''}` }, current ? said : how === 'skipped' ? 'not needed' : '')));
  })));
}
const act = (key, head, ...inside) => h('div', { class: 'act' }, h('button', { type: 'button', class: 'quiet', 'data-f': key, 'aria-expanded': String(ui.open.has(key)), onclick: () => { if (!ui.open.delete(key)) ui.open.add(key); draw(); } }, head, CHEV()), ui.open.has(key) && inside);
const stepList = (list) => h('ol', {}, list.map(([did, about]) => h('li', {}, h('b', {}, did), ' ', about)));
function workTalk(id, w, state) {
  const where = `~/Projects/harbor-shop-${w.n}`;
  if (w.chat) return [
    act(`told${id}`, 'What it was told', h('pre', {}, `Build ticket ${w.n}: ${w.title}.\n${BRIEF[id]}`)),
    h('div', { class: 'reply' }, h('p', {}, 'I\'ll read how checkout saves an order first, then add it.')),
    act(`did${id}`, 'Read 6 files, changed 3, ran 2 commands', stepList([['Read', 'shop/orders.py'], ['Changed', 'shop/orders.py'], ['Changed', 'shop/slip.html'], ['Ran', 'pytest tests/test_orders.py']])),
    h('div', { class: 'reply' }, h('p', {}, state === 'refused' || phaseOf(w) === 'final' ? 'It\'s built and reviewed, and the checks pass.' : phaseOf(w) === 'build' ? 'The order keeps it now. Next, the packing slip.' : phaseOf(w) === 'fix' ? 'I\'m putting right what the review found.' : 'It\'s built. The note is saved with the order and printed on the slip.')),
  ];
  const merged = state === 'done';
  return [h('div', { class: 'agreed' },
    h('h2', {}, merged ? 'What was done' : 'What you approved'),
    h('p', {}, BRIEF[id]),
    h('dl', { class: 'found' },
      h('dt', {}, 'Level'), h('dd', {}, 'Everyday'),
      h('dt', {}, merged ? 'Built by' : 'Who does it'), h('dd', {}, merged ? 'The lead, as a small fix' : 'Claude Code, Sonnet, builds. Codex reviews once.'),
      merged && [h('dt', {}, 'Checked'), h('dd', {}, 'ae ran the checks: 480 passed. Merged today at 09:12.')],
      state === 'ready' && [h('dt', {}, 'Now'), h('dd', {}, turning(), ' Installing what it needs', h('small', {}, `In ${where}, since 14:02`))])),
    merged && [h('h2', {}, 'What it changed'), fileList('small', [{ path: 'shop/basket.html', added: 1, removed: 1 }])],
    !merged && state !== 'ended' && h('p', { class: 'quietline' }, 'No builder has started, so there\'s no chat yet. It opens here once one does.')];
}

/* What can be done with it, above the box. None of it is indigo but a question ae waits on. */
function workFoot(id, w, state) {
  const off = down(), where = `~/Projects/harbor-shop-${w.n}`;
  const set = (to, said, next) => () => { if (w.state === 'ready') w.folder = true; w.state = to; w.paused = false; S.ending = false; tell(said); ui.focus = next || '.chathead h1'; draw(); };
  const talk = () => !w.chat && button('Talk about it', () => { S.about[w.project] = `About ${w.n}, “${w.title}”`; go('lead', { project: w.project }); ui.focus = '.box textarea'; draw(); }, 'btn quiet');
  // "Never mind" takes the very place of "End this work", so a second press there ends nothing.
  const end = () => (S.ending ? button('Never mind', () => { S.ending = false; ui.focus = '[data-f="End this work"]'; draw(); }, 'btn endslot') : button('End this work', () => { S.ending = true; ui.focus = '[data-f="Never mind"]'; draw(); }, 'btn quiet endslot', { disabled: off }));
  const stop = () => button('Stop', set('stopped', 'Stopped.', '[data-f="Carry on"]'), 'btn', { disabled: off });
  const sure = () => S.ending && h('div', { class: 'sure2 endask', role: 'group', 'aria-label': 'End this work?' }, h('p', {}, h('b', {}, 'End this work? '), w.chat ? `Nothing is merged, and its files are kept in ${where}.` : `Nothing was built. The ticket stays in the backlog.${w.folder ? ` Its folder ${where} and its branch are kept.` : ''}`),
    button('End it', set('ended', 'You ended this work.'), 'btn', { disabled: off }));
  const line = (words, ...buttons) => [sure(), h('div', { class: 'stands' }, h('p', {}, words), h('div', { class: 'acts' }, buttons, talk()))];
  if (state === 'running') return w.chat ? null : line('', end());
  if (state === 'paused') return line(h('span', {}, h('b', {}, 'Paused, as you asked. ')), button('Continue', set('running', 'It goes on.'), 'btn go', { disabled: off }), stop(), end());
  if (state === 'stopped') return line(h('span', {}, h('b', {}, 'You stopped it. '), w.chat ? 'Its files are kept.' : 'No builder had started.'), button('Carry on', set(w.chat ? 'running' : 'ready', 'It carries on.'), 'btn go', { disabled: off }), end());
  if (state === 'refused') return line(h('span', {}, h('b', {}, 'You said no, so nothing was merged. '), 'The work waits on its own branch.'), button('Ask me again', set('asked', `Merge “${w.title}”? waits for you.`, '[data-f="Yes, merge it"]'), 'btn', { disabled: off }), end());
  if (state === 'asked') return h('div', { class: 'asked2', role: 'group', 'aria-label': 'Merge it?' }, h('h2', {}, 'Merge it?'), h('p', {}, 'It\'s built and reviewed, and the checks pass. It\'s also on Now until you answer.'), h('div', { class: 'acts' }, button('Yes, merge it', set('done', 'Merged.'), 'btn yes', { disabled: off }), button('No', set('refused', 'Nothing was merged.', '[data-f="Ask me again"]'), 'btn', { disabled: off })));
  if (state === 'limit') return line('', stop(), end());
  if (state === 'turn') return line(h('span', {}, h('b', {}, 'Waits its turn. '), 'One agent is at work, which is the most you set. It starts by itself.'), stop(), end());
  if (state === 'ready') return line('', stop(), end());
  if (state === 'off') return line(h('span', {}, h('b', {}, `You switched work off in ${w.project}. `), 'Everything is kept, and it can go on once that\'s on again.'), button('Settings', () => go('settings', { tab: 'projects', project: w.project })), end());
  if (state === 'ended') return line(h('span', {}, h('b', {}, 'You ended this work. '), 'Nothing was merged.', (w.chat || w.folder) && [' Its files are kept in ', h('code', {}, where), ', on its own branch.']));
  return line(h('span', {}, 'It\'s merged.'));
}

/* The builder's box: what's typed is kept for each piece of work. */
function builderBox(id, w, state) {
  const going = state === 'running', text = () => S.bdrafts[id] || '';
  const sendIt = () => { if (!going || down() || !text().trim()) return; (S.sent[id] ||= []).push(text().trim()); S.bdrafts[id] = ''; ui.focus = '.box textarea'; draw(); };
  const box = h('textarea', { 'aria-label': 'Message', placeholder: 'Say something', 'data-f': 'bbox', oninput: (e) => { S.bdrafts[id] = e.target.value; draw(); }, onkeydown: (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!e.repeat) sendIt(); } } });
  box.value = text();
  const kept = down() ? 'What you type is kept. It can be sent once ae is back.' : !going && text() ? 'Kept here. It can be sent once the builder is at work.' : '';
  return [kept && h('p', { class: 'quietline', role: 'status' }, kept), h('div', { class: 'box' }, box, h('div', { class: 'to' }, h('span', {}, w.tool === 'codex' ? 'Builder, Codex' : 'Builder'), h('button', { type: 'button', class: 'send', 'data-f': 'bsend', disabled: !going || down() || !text().trim(), onclick: sendIt }, '↑', unseen('Send'))))];
}
function workScreen() {
  const id = S.task, w = S.work[id], state = w.paused === 'now' ? 'paused' : stateOf(w), at = state === 'running';
  const bar = strip(w, state);
  return [h('header', { class: 'chathead' }, h('button', { type: 'button', class: 'back', 'data-f': 'back', 'aria-label': 'Back to Now', onclick: () => go('now') }, '‹'),
    h('h1', { tabindex: '-1' }, !narrow.matches && h('span', { class: 'sep' }, `${STREAMS[w.project]} › `), w.title), h('span', { class: 'gap' }),
    at && h('span', { class: 'tools' }, w.paused && !narrow.matches && h('span', { class: 'muted' }, 'Pauses after this step'),
      button(w.paused ? 'Don\'t pause' : 'Pause', () => { w.paused = !w.paused; tell(w.paused ? 'Pauses after this step.' : 'It won\'t pause.'); draw(); }, 'underlined', { disabled: down(), 'data-f': 'pause' }),
      button('Stop', () => { w.state = 'stopped'; w.paused = false; tell('Stopped. Its files are kept.'); ui.focus = '[data-f="Carry on"]'; draw(); }, 'underlined', { disabled: down() }))),
    steps(w, state),
    bar && bar[0],
    downBanner(),
    state === 'limit' && h('div', { class: 'banner2' }, h('p', {}, h('b', {}, 'Claude\'s usage limit is reached until 14:30. '), 'The builder goes on by itself then, from where it was. On this laptop, ae can\'t hold Codex inside its folder.'),
      button('Try now', () => { ui.hint = 'Tried just now: still no usage, until 14:30.'; draw(); }, 'btn', { disabled: down() }), button('Have Codex take over', () => { ui.hint = ''; w.state = 'running'; w.tool = 'codex'; tell('Codex takes over.'); ui.focus = '.chathead h1'; draw(); }, 'btn', { disabled: down() })),
    h('div', { class: `workarea${bar && bar[1] ? ' showing' : ''}` },
      h('div', { class: 'workmain' },
        h('div', { class: 'talk' }, h('div', { class: 'column' }, workTalk(id, w, state),
          w.tool === 'codex' && h('p', { class: 'quietline' }, 'Codex takes over from here.'),
          (S.sent[id] || []).map((words) => h('div', { class: 'me' }, words)),
          at && w.chat && !down() && h('p', { class: 'quietline working' }, { tests: 'ae runs all the tests.', review: 'A reviewer reads it: Codex, for 3 min.', final: 'ae gets it ready to merge.' }[phaseOf(w)] || 'At work'))),
        h('div', { class: 'below' }, ui.hint && h('p', { class: 'quietline', role: 'status' }, ui.hint), workFoot(id, w, state),
          w.chat && !['ended', 'done'].includes(state) && builderBox(id, w, state))),
      bar && bar[1])];
}

/* ---- what a piece of work has to show while it builds, and after ---- */
const DIFF = {
  'shop/orders.py': ['@@ def save(order)', '     order.total = sum(line.price for line in order.lines)', '-    store.put(order.id, order.total)', '+    store.put(order.id, order.total, note=order.note)', '+    log.info("order saved", order.id)'],
  'shop/slip.html': ['@@ <section class="slip">', '   <h1>Packing slip</h1>', '+  {% if order.note %}<p class="note">{{ order.note }}</p>{% endif %}'],
  'tests/test_orders.py': ['@@ new test', '+def test_a_note_is_saved():', '+    order = an_order(note="Happy birthday")', '+    assert saved(order).note == "Happy birthday"'],
};
const FILES = [{ path: 'shop/orders.py', added: 31, removed: 6 }, { path: 'shop/slip.html', added: 4, removed: 0 }, { path: 'tests/test_orders.py', added: 13, removed: 0 }, { path: 'shop/static/note.png', binary: true }, { path: 'shop/old_slip.html', added: 0, removed: 22, how: 'deleted', cut: true }];
const FOUND = [
  { id: 'f1', weight: 'must', head: 'A long note runs off the packing slip', rest: 'Nothing limits its length, and the slip is one page.', fix: 'Stop at 200 characters, and say so under the field.', place: 'shop/slip.html:12', done: 'fixed', came: 'A note stops at 200 characters now.' },
  { id: 'f2', weight: 'should', head: 'The note is written to the log', rest: 'A note can have a name or an address in it.', fix: 'Log the order\'s number only.', place: 'shop/orders.py:41', done: 'left', came: 'Only the number was ever logged.' },
  { id: 'f3', weight: 'should', head: 'No test for an order without a note', rest: 'Most orders have none.', fix: 'Add one.', place: 'tests/test_orders.py:8', done: 'fixed', came: 'Added.' },
  { id: 'f4', weight: 'note', head: 'The field could say what it\'s for', rest: '', fix: '', place: 'shop/basket.html:30' },
];
const WEIGHT = { must: 'Must fix', should: 'Should fix', note: 'Observation' };
const PASSED = '480 passed';
const phaseOf = (w) => w.phase || 'build';
/** Which of the four there are, for this work as it stands. */
function has(w) {
  const at = phaseOf(w);
  return { files: true, found: ['fix', 'failed', 'final'].includes(at) || (at === 'review' && false), tests: true, report: at !== 'build' };
}
const toFix = (w) => ['fix', 'failed'].includes(phaseOf(w));
const ticked = (w, f) => (toFix(w) ? ['f1', 'f2'].includes(f.id) && f.done : f.done);
function mark(kind) {
  const d = { done: 'M2 6.5l2.6 2.6L10 3.5', left: 'M2.5 6h7', todo: 'M6 2.2a3.8 3.8 0 1 0 .01 0z', bad: 'M6 2v5M6 9.6v.01', none: 'M6 6h.01' }[kind];
  return svg('svg', { class: `tickmark ${kind}`, viewBox: '0 0 12 12', 'aria-hidden': 'true' }, svg('path', { d }));
}
function counts(w, state) {
  const at = phaseOf(w), live = state === 'running', files = w.files || 'there';
  const own = FOUND.filter((f) => f.weight !== 'note'), done = own.filter((f) => ticked(w, f)).length;
  const list = [];
  const small = narrow.matches;
  if (has(w).found) list.push(['found', toFix(w) ? [small ? `Fix ${done}/${own.length}` : `To fix: ${done} of ${own.length} done`] : [small ? `${own.length} findings` : `${own.length} findings, ${own.filter((f) => f.done === 'fixed').length} fixed`]]);
  list.push(['files', [files === 'looking' ? 'Changes' : files === 'none' ? 'No file changed' : files === 'gone' ? 'Changes can\'t be shown' : small ? `${FILES.length} files` : `${FILES.length} files +48 −28`]]);
  list.push(['tests', w.nochecks ? [mark('left'), 'No checks'] : at === 'tests' && live ? [turning(), small ? '212/480' : 'ae\'s tests: 212 of ~480', h('span', { class: 'minibar', 'aria-hidden': 'true' }, Object.assign(h('i'), { style: 'width:44%' }))] : at === 'failed' ? [mark('bad'), h('span', { class: 'bad' }, small ? '2 failed' : '2 tests failed')] : at === 'build' ? [live ? (small ? 'Own tests' : 'Builder\'s own tests') : (small ? 'Tests: none' : 'Tests: not run yet')] : [mark('done'), small ? 'Passed' : 'Tests passed']]);
  if (has(w).report) list.push(['report', [small ? 'Report' : 'Builder\'s report']]);
  return list;
}
const CHEV = () => svg('svg', { class: 'chev', viewBox: '0 0 12 12', 'aria-hidden': 'true' }, svg('path', { d: 'M3 4.5L6 7.5l3-3' }));
const PANELNAMES = { found: 'Findings', files: 'Changed files', tests: 'Tests', report: 'The builder\'s report' };
function strip(w, state) {
  if (!w.chat) return null;
  const list = counts(w, state), open = list.find(([id]) => id === S.panel);
  const shut = () => { ui.focus = `[data-f="count${S.panel}"]`; S.panel = ''; draw(); };
  return [h('div', { class: 'about', role: 'group', 'aria-label': 'This work so far' }, list.map(([id, words]) => h('button', { type: 'button', class: 'count', 'data-f': `count${id}`, 'aria-expanded': String(S.panel === id), 'aria-controls': 'panel', onclick: () => { S.panel = S.panel === id ? '' : id; draw(); } }, words, CHEV()))),
    open && h('aside', { class: 'panel', id: 'panel', 'aria-label': PANELNAMES[S.panel] }, h('div', { class: 'column' }, button('Close', shut, 'underlined shut2', { 'data-f': 'shut' }), PANELS[S.panel](w, state)))];
}
const fold = (key, head, words, ...inside) => h('div', { class: 'fold' }, h('button', { type: 'button', 'data-f': key, 'aria-expanded': String(ui.open.has(key)), onclick: () => { if (!ui.open.delete(key)) ui.open.add(key); draw(); } }, h('span', { class: 'fname' }, head), h('span', { class: 'open' }, words, CHEV())), ui.open.has(key) && h('div', { class: 'inside' }, inside));
const diff = (lines) => h('pre', { class: 'diff' }, lines.map((line) => h('span', { class: line.startsWith('@@') ? 'jump' : { '+': 'plus', '-': 'minus' }[line[0]] || '' }, `${line.startsWith('@@') ? line.slice(3) : line}\n`)));
function fileList(key, list, more) {
  return h('ul', { class: 'filelist' }, list.map((f) => h('li', {}, fold(`${key}${f.path}`, [h('code', {}, f.path), ' ', h('span', { class: 'muted' }, f.how === 'deleted' ? `deleted, −${f.removed}` : f.binary ? '' : `+${f.added} −${f.removed}`)], 'Changes',
    f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.') : [diff(DIFF[f.path] || ['@@ the whole file', '-<h1>Slip</h1>', '-<p>{{ order.id }}</p>']), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')]))), more && h('li', { class: 'muted' }, more));
}
const head = (words) => h('h2', {}, words);
const PANELS = {
  files: (w, state) => {
    const files = w.files || 'there', live = !['done', 'ended', 'asked', 'refused'].includes(state);
    return [head(live ? 'Its changes so far' : 'What it changed'), files === 'looking' ? h('p', { class: 'muted working' }, 'Looking at what changed.')
      : files === 'gone' ? h('p', { class: 'muted' }, 'The work isn\'t at 3f2c91a any more, so its files can\'t be shown here. You\'ll be asked again.')
        : files === 'none' ? h('p', { class: 'muted' }, 'No file is different.') : fileList('file', FILES, files === 'many' && 'And 14 more files, too many to show here.')];
  },
  found: (w, state) => {
    const todo = toFix(w), own = FOUND.filter((f) => f.weight !== 'note'), done = own.filter((f) => ticked(w, f)).length;
    return [head(todo ? `What it has to fix: the builder says that ${done} of ${own.length} are done` : 'What came of each finding'),
      h('ul', { class: 'found2' }, (todo ? own : FOUND).map((f) => {
        const tick = ticked(w, f), how = tick ? (f.done === 'fixed' ? 'done' : 'left') : f.weight === 'note' ? 'none' : 'todo';
        const came = todo ? (tick ? `The builder says ${f.done === 'fixed' ? 'it\'s fixed' : 'it leaves this as it is'}. ${f.came}` : '') : f.weight === 'note' ? 'Too small to have it fixed.' : `${f.done === 'fixed' ? 'Fixed' : 'Left as it is'}. ${f.came}`;
        return h('li', {}, h('span', { class: `weight ${f.weight}` }, WEIGHT[f.weight]), mark(how), h('span', { class: 'unseen' }, { done: 'Done: ', left: 'Left: ', todo: 'Not done: ', none: '' }[how]), h('div', {}, h('b', {}, f.head), came && h('p', { class: 'came2' }, came),
          f.rest ? fold(`why${f.id}`, h('code', {}, f.place), 'Why it matters', h('p', {}, f.rest), f.fix && h('p', {}, `What the reviewer would do: ${f.fix}`)) : h('p', {}, h('code', {}, f.place))));
      })), todo && h('p', { class: 'muted' }, 'The observation isn\'t for fixing. It\'s at the review.'), h('p', { class: 'muted' }, 'Found by Codex, in the first review.')];
  },
  tests: (w, state) => {
    const at = phaseOf(w), live = state === 'running';
    if (w.nochecks) return [head('ae checked nothing about how it works'), h('p', {}, 'This project has no checks. Only the reviewers look at it.')];
    if (at === 'build') return [head('Tests'), h('p', {}, live ? [h('b', {}, 'The builder runs tests itself, for 40 s. '), 'ae can\'t see how far those are. ae runs all of them once it\'s done.'] : 'ae runs them once the builder is done.')];
    if (at === 'tests' && live) return [head('ae\'s tests are running'), h('div', { class: 'progress', role: 'progressbar', 'aria-label': 'Tests run', 'aria-valuemin': '0', 'aria-valuemax': '480', 'aria-valuenow': '212' }, Object.assign(h('i'), { style: 'width:44%' })),
      h('p', {}, 'At least 212 of about 480 tests have run, in 1 min 12 s.'), h('p', { class: 'muted' }, 'Counted from what the tests print. How many there are is from the last run.')];
    if (at === 'failed') return [head('What failed in ae\'s tests'), h('ul', { class: 'checks' }, ['tests/test_orders.py::test_an_order_without_a_note', 'tests/test_slip.py::test_one_page'].map((t) => h('li', {}, mark('bad'), h('code', {}, t)))),
      fold('said', 'The end of the run', 'What it said', h('pre', { class: 'diff' }, 'E   assert slip.pages == 1\nE   assert 2 == 1\n\n2 failed, 478 passed in 2m 41s')), h('p', { class: 'muted' }, live ? 'The builder puts this right first. Then ae runs them again.' : 'Nothing is merged while a test fails.')];
    return [head('ae checked, for the latest commit (3f2c91a)'), h('ul', { class: 'checks' }, [`ae ran the checks: ${PASSED}`, 'Everything is committed, on its own branch', 'It still fits with main'].map((t) => h('li', {}, mark('done'), h('span', {}, t))))];
  },
  report: () => [head('What the builder says'), h('p', {}, 'A customer can write a note at checkout, and it\'s printed on the packing slip. A note stops at 200 characters.'),
    h('ul', { class: 'left' }, h('li', {}, 'The slip for a return doesn\'t show the note yet.'), h('li', {}, 'I didn\'t try it on a real printer.')), h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')],
};

/* ---- the lead's chat, with its commands ---- */
const COMMANDS = [['/where', 'Where things stand', 'Where do things stand?', 'Faster checkout: one ticket is done, one is at work, two are stopped and three wait.'], ['/more', 'The rest of the last answer', 'Give me the rest of your last answer.', 'The rest: the address lookup was built too, and you said no to merging it.'], ['/refine', 'Refine the backlog', 'Let\'s refine the backlog.', 'Gladly. Ticket 52 has only a title. What should it do?'], ['/fresh', 'Start a new lead. Everything said stays on this page', '', '']];
const draft = () => S.drafts[S.project] || '';
const offered = () => (S.slash ? COMMANDS : draft().startsWith('/') && !ui.closed ? COMMANDS.filter(([c]) => c.startsWith(draft().toLowerCase().trim())) : []);
function run([name, , words, answer]) {
  const typed = draft().startsWith('/'), used = () => { if (typed) S.drafts[S.project] = ''; S.slash = false; };
  if (down()) { ui.hint = 'It stays here. Nothing can be sent until ae is back.'; draw(); return; }
  if (name === '/fresh') {
    if (S.leadBusy) { ui.hint = 'Once it\'s finished, or after you stop it.'; used(); draw(); return; }
    S.said.push({ fresh: true });
  } else S.said.push({ me: words }, { lead: answer });
  used(); ui.hint = ''; ui.focus = '.box textarea'; draw();
  const talk = $('chat').querySelector('.talk'); talk.scrollTop = talk.scrollHeight;
}
function send() {
  const t = draft().trim(), list = offered();
  if (S.slash) return run(COMMANDS[S.mark]);
  if (!t) return;
  if (t.startsWith('/')) { if (list.length) return run(list[Math.min(S.mark, list.length - 1)]); ui.hint = `There's no ${t.split(/\s/)[0]}. There's ${COMMANDS.map((c) => c[0]).join(', ')}.`; return draw(); }
  if (down()) return;
  const ref = S.about[S.project];
  S.said.push({ me: ref ? `${ref}: ${t}` : t }, { lead: 'Noted. In the real app the lead answers here.' }); S.drafts[S.project] = ''; delete S.about[S.project]; ui.focus = '.box textarea'; draw();
}
function lead() {
  const list = offered(), p = S.project;
  const box = h('textarea', { 'aria-label': 'Message', 'data-f': 'box', 'aria-expanded': String(list.length > 0), 'aria-autocomplete': 'list', placeholder: 'Say something', 'aria-controls': list.length ? 'commandlist' : null, 'aria-activedescendant': list.length ? `command${Math.min(S.mark, list.length - 1)}` : null,
    oninput: (e) => { S.slash = false; S.drafts[S.project] = e.target.value; S.mark = 0; ui.closed = false; ui.hint = ''; draw(); },
    onkeydown: (e) => {
      if (list.length && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) { e.preventDefault(); S.mark = (S.mark + (e.key === 'ArrowDown' ? 1 : list.length - 1)) % list.length; draw(); }
      else if (list.length && e.key === 'Escape') { e.preventDefault(); ui.closed = true; S.slash = false; draw(); }
      else if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!e.repeat) send(); }
    } });
  box.value = draft();
  return [h('header', { class: 'chathead' }, h('button', { type: 'button', class: 'back', 'data-f': 'back', 'aria-label': 'Back to Now', onclick: () => back('now') }, '‹'), h('h1', { tabindex: '-1' }, STREAMS[p])),
    downBanner(),
    h('div', { class: 'talk' }, h('div', { class: 'column' },
      h('div', { class: 'me' }, 'How is the checkout going?'),
      h('div', { class: 'reply' }, h('p', {}, 'One of seven is done and one is at work. The refund is stopped, as you asked, and the address lookup waits on its branch.')),
      S.said.map((one, i) => (one.me ? h('div', { class: 'me' }, one.me) : one.lead ? h('div', { class: 'reply' }, h('p', {}, one.lead))
        : [h('p', { class: 'quietline' }, 'A new lead starts here. Everything said so far stays on this page.'), act(`fresh${i}`, 'What it was told', h('pre', {}, `Your decisions\n- Refunds go back to the card that paid.\n- Gift notes are printed, not emailed.\n\nOpen tickets\n41 to 49 in harbor-shop.\n\nThe last messages\nIt can look up the rest.`))])),
      S.leadBusy && h('p', { class: 'quietline working' }, 'At work. ', button('Stop', () => { S.leadBusy = false; draw(); }, 'underlined')))),
    h('div', { class: 'below' }, ui.hint && h('p', { class: 'quietline', role: 'status' }, ui.hint), down() && h('p', { class: 'quietline' }, 'What you type is kept. It can be sent once ae is back.'),
      list.length > 0 && h('ul', { class: 'menu commands', id: 'commandlist', role: 'listbox', 'aria-label': 'Commands' }, list.map((c, i) => h('li', { id: `command${i}`, role: 'option', 'aria-selected': String(i === Math.min(S.mark, list.length - 1)), onclick: () => run(c) }, h('b', {}, c[0]), h('span', {}, c[1])))),
      h('div', { class: 'box' }, S.about[p] && h('p', { class: 'aboutline' }, h('span', {}, S.about[p]), h('button', { type: 'button', 'data-f': 'noabout', 'aria-label': 'Don\'t write about this ticket', onclick: () => { delete S.about[p]; ui.focus = '.box textarea'; draw(); } }, '×')), box, h('div', { class: 'to' }, h('span', { class: 'who' }, h('button', { type: 'button', class: 'slash', 'data-f': 'slash', 'aria-label': 'Commands', 'aria-expanded': String(list.length > 0), onclick: () => { if (draft().startsWith('/')) S.drafts[S.project] = ''; S.slash = !list.length; S.mark = 0; ui.closed = false; ui.focus = '.box textarea'; draw(); } }, '/'), 'Lead'),
        h('button', { type: 'button', class: 'send', disabled: down() || !draft().trim(), onclick: send }, '↑', unseen('Send')))))];
}

/* ---- settings ---- */
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);
const hint = (...words) => h('p', { class: 'hint' }, words);
function alerts() {
  const a = S.alerts, on = a.on && a.how === 'granted';
  const turnOn = () => { if (a.how === 'default') a.how = 'granted'; if (a.how === 'granted') { a.on = true; ui.open.add('sent'); tell('Alerts are on.'); } else a.on = true; draw(); };
  const why = { none: 'This browser can\'t show alerts for a page.', denied: 'This browser keeps them from this page. Allow notifications for it, in the settings beside its address, and turn them on again.' }[a.how];
  return group('Alerts',
    h('div', { class: 'set' }, h('p', { class: 'name' }, on ? 'Alerts are on' : a.on ? h('span', {}, h('span', { class: 'bang' }, '! '), 'Alerts are blocked') : 'Alerts are off'),
      why ? hint(why) : hint(on ? 'They come from this page, so keep it open. It can be behind other windows. What you\'re looking at gives none.' : 'Your browser asks you to allow them. Then ae tells you what changed while you were elsewhere.'),
      a.how === 'denied' && a.on ? [button('Check again', () => { ui.open.add('still'); tell('This browser still blocks them.'); draw(); }), ui.open.has('still') && h('p', { class: 'quietline', role: 'status' }, 'Checked just now: this browser still blocks them.')]
        : a.how !== 'none' && (on ? button('Turn them off', () => { a.on = false; ui.open.delete('sent'); draw(); }) : button('Turn them on', turnOn, 'btn go')),
      on && ui.open.has('sent') && h('div', { class: 'example', role: 'status' }, h('small', {}, 'How one looks, from your computer:'), h('b', {}, 'Alerts are on'), h('span', {}, 'This is how one looks.'))),
    on && h('fieldset', { class: 'set' }, h('legend', { class: 'name' }, 'Tell me when'), KINDS.map(([id, name, about, usual]) => {
      const checked = a.kinds[id] ?? usual;
      return h('label', { class: 'tick' }, h('input', { type: 'checkbox', checked, 'data-f': `k${id}`, onchange: () => { a.kinds[id] = !checked; draw(); } }), h('span', {}, name, about && h('small', {}, about)));
    }), hint('Press one to open the chat, work or question it\'s about. An alert has the project\'s name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer\'s settings, and at do not disturb.')),
    hint('Saved at once, for this browser only.'));
}
function general() {
  return [group('How ae looks', hint('As it is today.')), alerts(), group('This laptop', hint('Agents at once and the projects folder, as they are today.'))];
}
function building(p) {
  const at = Object.values(S.work).filter((w) => w.project === p && w.state === 'running').length, off = offIn(p);
  const set = (to) => { if (p === 'harbor-shop') S.off = to; else S.offTide = to; };
  return group('Work',
    off ? [h('p', {}, h('b', {}, 'Work is off. '), 'You can talk to the lead, and nothing is built here.'),
      button('Have the lead ask me', () => { S.said.push({ me: 'I\'d like to have work built in this project. Look up how it\'s got ready and checked, and ask me to switch it on.' }, { lead: 'I\'ll look, and ask you on Now.' }); go('lead', { project: p }); })]
      : [h('p', {}, h('b', {}, 'Work is on. '), 'Agents build here what you approve.'),
        S.offAsk ? h('div', { class: 'sure2', role: 'group', 'aria-label': 'Switch work off?' }, h('p', {}, h('b', {}, `Switch work off in ${p}? `), `${at ? `${at === 1 ? 'The builder that\'s at work' : `The ${at} at work`} is stopped. ` : ''}Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again.`),
          h('div', { class: 'acts' }, button('Never mind', () => { S.offAsk = false; ui.focus = '[data-f="Switch work off"]'; draw(); }), button('Switch it off', () => { set(true); S.offAsk = false; tell('Work is off.'); ui.focus = '[data-f="Have the lead ask me"]'; draw(); }, 'btn', { disabled: down() })))
          : button('Switch work off', () => { S.offAsk = true; ui.focus = '[data-f="Never mind"]'; draw(); }, 'btn', { disabled: down() })],
    !off && p === 'harbor-shop' && hint('harbor-shop-try may still be open in a terminal. ae can\'t see what it does there, or stop it: let it finish, or close it.'),
    act('holds', 'What holds an agent, and what doesn\'t', h('ul', { class: 'holds' }, ['Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.', 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.', 'Nobody has finished an independent check of this.', 'Your .env file never gets into an agent\'s folder. So what needs it can\'t run there.'].map((one) => h('li', {}, one)))));
}
function folders(p) {
  const list = p === 'harbor-shop' ? S.folders : [];
  return group('Folders the lead may read',
    list.length ? [hint('Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut.'),
      h('ul', { class: 'folders' }, list.map((f, i) => h('li', {}, h('code', {}, f), button('Take it back', () => { S.folders = S.folders.filter((one) => one !== f); ui.open.add('took'); tell('Taken back.'); const next = S.folders[Math.min(i, S.folders.length - 1)]; ui.focus = next ? `[data-f="take${next}"]` : '.folderhead'; draw(); }, 'btn', { disabled: down(), 'data-f': `take${f}` }))))] : hint('None. When the lead asks to read a folder outside the project, and you allow it for good, it\'s listed here.'),
    p === 'harbor-shop' && ui.open.has('took') && h('p', { class: 'quietline folderhead', tabindex: '-1', role: 'status' }, 'Taken back. The lead asks again from its next look on. What it has read stays in its conversation.'));
}
function projects() {
  const p = S.project, pick = () => h('div', { class: 'picks', role: 'group', 'aria-label': 'Project' }, PROJECTS.map((one) => h('button', { type: 'button', 'data-f': `pick${one}`, 'aria-pressed': String(one === p), onclick: () => go('settings', { tab: 'projects', project: one }) }, one))),
    form = () => h('div', {}, narrow.matches ? pick() : h('h2', { class: 'pn' }, p),
    down() && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'),
    group('', h('p', {}, button('Health: tests, time and old folders ›', () => go('health', { project: p }), 'underlined'))),
    building(p), folders(p),
    group('How it\'s set up', h('dl', { class: 'found' }, h('dt', {}, 'Main branch'), h('dd', {}, h('code', {}, 'main')), h('dt', {}, 'Checked with'), h('dd', {}, h('code', {}, 'uv run pytest'), h('small', {}, 'Passed'))), button('Have the lead look again', stub('Looking again'))));
  const list = h('nav', { class: 'plist', 'aria-label': 'Projects' }, h('ul', {}, PROJECTS.map((one) => h('li', {}, h('button', { type: 'button', class: `row${one === p && !narrow.matches ? ' on' : ''}`, 'data-f': `set${one}`, onclick: () => go('settings', { tab: 'projects', project: one }) },
    h('span', { class: 'name' }, one, h('small', {}, offIn(one) ? 'work off' : 'work on, goes to GitHub')))))));
  return narrow.matches ? form() : h('div', { class: 'twoup' }, list, form());
}
function settings() {
  const t = S.tab;
  return [h('header', { class: 'sethead' }, narrow.matches && h('button', { type: 'button', class: 'back', 'data-f': 'setback', 'aria-label': 'Back', onclick: () => back('now') }, '‹'), h('h1', { tabindex: '-1' }, narrow.matches && t === 'projects' ? S.project : 'Settings'),
    h('nav', { class: 'chattabs', 'aria-label': 'Settings' }, [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']].map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === t && 'page', onclick: () => go('settings', { tab: id }) }, words)))),
    h('div', { class: 'scroll' }, h('div', { class: `column2${t === 'projects' && !narrow.matches ? ' wide' : ''}` }, t === 'projects' ? projects() : t === 'general' ? general() : group('AI tools', hint('As it is today.'))))];
}

/* ---- health ---- */
const long = (s) => (s < 90 ? `${s} s` : `${Math.floor(s / 60)} min ${s % 60} s`);
const RUNS = [41, 44, 40, 43, 39, 42, 45, 41, 43, 40, 44, 42, 41, 46, 43];
const SLOW = [41, 44, 40, 43, 39, 42, 45, 41, 43, 40, 68, 72, 70, 75, 71];
function chart(runs, limit) {
  const W = 320, H = 56, E = 5, most = Math.max(...runs, limit || 0), step = (W - 2 * E) / (runs.length - 1);
  const x = (i) => (E + i * step).toFixed(1), y = (s) => (H - E - (s / most) * (H - 2 * E)).toFixed(1);
  return svg('svg', { class: 'spark', viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `${runs.length} runs, from ${long(Math.min(...runs))} to ${long(Math.max(...runs))}. The last took ${long(runs.at(-1))}.` },
    svg('line', { class: 'floor', x1: 0, x2: W, y1: H - E, y2: H - E }), ...(limit ? [svg('line', { class: 'limit', x1: 0, x2: W, y1: y(limit), y2: y(limit) })] : []),
    svg('polyline', { points: runs.map((s, i) => `${x(i)},${y(s)}`).join(' ') }), svg('circle', { cx: x(runs.length - 1), cy: y(runs.at(-1)), r: 4 }),
    ...runs.map((s, i) => svg('rect', { class: 'hit', x: (x(i) - step / 2).toFixed(1), y: 0, width: step.toFixed(1), height: H }, svg('title', {}, `${long(s)}, run ${i + 1} of ${runs.length}`))));
}
const middle = (list) => [...list].sort((a, b) => a - b)[Math.floor(list.length / 2)];
function limitForm() {
  const limit = Number(S.limit) || 0;
  const wrong = h('p', { class: 'bad', role: 'alert' }), box = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', id: 'limit', 'data-f': 'limit' });
  box.value = S.limit;
  const set = (e) => { e.preventDefault(); const v = box.value.trim(); if (/^[1-9][0-9]{0,4}$/.test(v) && Number(v) <= 86400) { S.limit = v; tell(`The limit is ${long(Number(v))}.`); draw(); } else wrong.textContent = 'Give it in whole seconds, such as 60. A day is the most.'; };
  return h('form', { class: 'limitform', onsubmit: set }, h('label', { for: 'limit' }, 'Your limit for a run, in seconds'), box, h('button', { type: 'submit', class: 'btn', disabled: down() }, limit ? 'Change it' : 'Set it'), limit > 0 && button('No limit', () => { S.limit = ''; draw(); }, 'btn quiet'), wrong);
}
function tests() {
  const runs = S.health === 'slow' ? SLOW : RUNS, limit = Number(S.limit) || 0;
  const says = [S.health === 'slow' && [`The tests take longer: ${long(72)} now, and ${long(42)} before. `, 'That\'s the last five runs. ae can\'t tell why from what it keeps.'], limit > 0 && middle(runs.slice(-5)) > limit && [`The tests take ${long(middle(runs.slice(-5)))}, and you want ${long(limit)} at most. `, 'That\'s the middle of the last five runs.'], S.health === 'slow' && ['Tests take more time than building. ', 'That\'s so in all of the last 10 pieces of work together, and in most of them.']].filter(Boolean);
  return [says.length > 0 && group('', says.map(([a, b]) => h('p', {}, h('b', {}, a), b)),
    button('Have the lead look into it', () => { S.said.push({ me: `Look into this project's tests: they take longer than they did. Find out which are slow and why, and propose a ticket that makes them quicker, without checking less.` }, { lead: 'I\'ll look at the last runs, and propose a ticket.' }); go('lead', { project: S.project }); }, 'btn', { disabled: down() })),
  group('Tests', h('p', {}, h('b', {}, long(middle(runs))), ` is the middle of all ${runs.length} runs, and the average is `, h('b', {}, long(Math.round(runs.reduce((a, b) => a + b, 0) / runs.length))), '.'), chart(runs, limit),
      h('p', { class: 'hint' }, `First ${long(runs[0])}, last ${long(runs.at(-1))}, fastest ${long(Math.min(...runs))}, slowest ${long(Math.max(...runs))}.${limit ? ` The dashed line is your limit, ${long(limit)}.` : ''}`),
    act('runs', 'Each run', hint('Only ae\'s own runs that passed, as one that fails can end at once.'), h('ul', { class: 'runs' }, [...runs].reverse().map((s, i) => h('li', {}, h('span', {}, i ? `${i + 1} runs ago` : 'the last'), h('span', {}, long(s)))))),
    limitForm())];
}
const SHARE = [['Building', 34, '8 min'], ['Reviews', 18, '4 min'], ['Tests', 14, '3 min'], ['Waiting for you', 22, '5 min'], ['Other waiting', 4, '1 min'], ['All else', 8, '2 min']];
const SLOWSHARE = [['Building', 22, '5 min'], ['Reviews', 14, '3 min'], ['Tests', 31, '7 min'], ['Waiting for you', 21, '5 min'], ['Other waiting', 4, '1 min'], ['All else', 8, '2 min']];
const share = () => group('Where the time goes', h('p', {}, 'The last 10 merged pieces of work, from proposed to merged. They took 23 min on average.'),
  h('ul', { class: 'shares' }, (S.health === 'slow' ? SLOWSHARE : SHARE).map(([name, of, each]) => h('li', {}, h('span', {}, name), h('span', { class: 'bar2', 'aria-hidden': 'true' }, Object.assign(h('i'), { style: `width:${of}%` })), h('span', {}, `${of}%`), h('span', { class: 'muted' }, each)))),
  hint('Only work that ae kept all the times of. Each moment counts once.'));
const lookAgain = () => button('Look again', () => { S.trees2 = ''; ui.focus = '.backhead h1'; tell('Looked again.'); draw(); }, 'underlined', { disabled: down() });
function worktrees() {
  if (S.trees2 === 'error') return group('Worktrees', h('p', {}, 'They couldn\'t be looked at. GitHub didn\'t answer.'), lookAgain());
  if (S.trees2 === 'clearing') return group('Worktrees', h('p', { class: 'muted working' }, 'Clearing 2 worktrees. ae looks at each again first.'));
  const can = S.trees.filter((t) => !t.why), stay = S.trees.filter((t) => t.why), on = can.filter((t) => t.on);
  const row = (t) => h('li', {}, t.why ? h('b', {}, t.name) : h('label', { class: 'tick' }, h('input', { type: 'checkbox', checked: t.on, disabled: S.clearAsk, 'data-f': `tree${t.id}`, onchange: () => { t.on = !t.on; draw(); } }), h('b', {}, t.name)), h('small', {}, t.meta), h('small', {}, t.why || t.about));
  return group('Worktrees', S.came.length > 0 && h('ul', { class: 'came', role: 'status' }, S.came.map((one) => h('li', {}, one))),
    h('p', {}, h('b', {}, `${S.trees.length} worktrees`), `, 2.0 GB together. ${can.length ? `${can.length} can go.` : 'None can go now.'}`),
    lookAgain(),
    S.trees2 === 'some' && [h('h3', { class: 'sub' }, 'ae couldn\'t look at these'), h('ul', { class: 'trees' }, h('li', {}, h('b', {}, 'harbor-shop-22'), h('small', {}, 'git didn\'t answer for it.')))],
    can.length > 0 && [h('ul', { class: 'trees' }, can.map(row)),
      S.clearAsk ? h('div', { class: 'sure2', role: 'group', 'aria-label': 'Delete them?' }, h('p', {}, h('b', {}, `Delete ${on.length === 1 ? 'this folder' : `these ${on.length} folders`} for good? `), `${on.map((t) => t.name).join(', ')}, with all that's in ${on.length === 1 ? 'it' : 'them'}, also what git ignores. ${on.length === 1 ? 'Its branch goes' : 'Their branches go'} too${on.some((t) => t.about.includes('GitHub')) ? ', for merged ones also on GitHub' : ''}.`),
        h('div', { class: 'acts' }, button('Never mind', () => { S.clearAsk = false; ui.focus = '[data-f="clear"]'; draw(); }), button(on.length === 1 ? 'Delete it' : 'Delete them', () => { S.came = [`Cleared ${on.map((t) => t.name).join(', ')}.`]; S.trees = S.trees.filter((t) => !on.includes(t)); S.clearAsk = false; tell(S.came[0]); ui.focus = '.backhead h1'; draw(); }, 'btn', { disabled: down() })))
        : button(on.length ? `Clear the ${on.length} ticked` : 'Nothing is ticked', () => { S.clearAsk = true; ui.focus = '[data-f="Never mind"]'; draw(); }, 'btn', { disabled: down() || !on.length, 'data-f': 'clear' }),
      hint('One with a commit that isn\'t on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that\'s in there first.')],
    stay.length > 0 && [h('h3', { class: 'sub' }, 'These can\'t be cleared here'), h('ul', { class: 'trees' }, stay.map(row))]);
}
function health() {
  const p = S.project, how = S.health;
  const body = p !== 'harbor-shop' || how === 'healthempty' ? [group('Tests', h('p', { class: 'muted' }, 'ae hasn\'t run them to the end here yet, or they never passed.'), limitForm()), group('Where the time goes', h('p', { class: 'muted' }, 'Nothing was merged here yet that ae kept all the times of.')), group('Worktrees', h('p', { class: 'muted' }, 'There are none of this project in your projects folder.'))]
    : how === 'looking' ? [group('Tests', h('p', { class: 'muted working' }, 'Working it out.')), group('Worktrees', h('p', { class: 'muted working' }, 'Looking at each, and asking GitHub what\'s merged. That can take a minute.'))]
      : how === 'healthwrong' ? [group('', h('p', {}, 'It couldn\'t be worked out. ae\'s records are busy.'), button('Try again', () => { S.health = ''; draw(); }, 'btn go'))]
        : [tests(), share(), worktrees()];
  return [h('header', { class: 'backhead' }, narrow.matches && h('button', { type: 'button', class: 'back', 'data-f': 'hback', 'aria-label': 'Back', onclick: () => back('chats') }, '‹'), h('h1', { tabindex: '-1' }, narrow.matches ? ['Health', h('span', { class: 'of' }, p)] : [h('span', { class: 'of' }, `${p} › `), 'Health'])),
    downBanner(),
    h('div', { class: 'scrolls' }, h('div', { class: 'health' }, body))];
}

/* ---- drawing it ---- */
function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart;
  const kept = [...document.querySelectorAll('.scrolls, .talk, .settings .scroll, .panel')].map((e) => [e.className, e.scrollTop]);
  const view = { work: 'chat', lead: 'chat' }[S.view] || (S.view === 'health' ? 'backlog' : S.view);
  document.body.dataset.view = view;
  const fill = (id, list) => $(id).replaceChildren(...[list].flat(9).filter(Boolean));
  fill('side', side());
  fill('main', S.view === 'now' ? now() : S.view === 'health' ? health() : []);
  fill('chat', S.view === 'work' ? workScreen() : S.view === 'lead' ? lead() : []);
  fill('settings', S.view === 'settings' ? settings() : []);
  fill('tabs', tabs());
  fill('more', [projectSheet(), sheet(), ui.note && h('p', { class: 'note2' }, ui.note)]);
  for (const [cls, top] of kept) { const el = [...document.querySelectorAll('.scrolls, .talk, .settings .scroll, .panel')].find((e) => e.className === cls); if (el) el.scrollTop = top; }
  const want = ui.focus; ui.focus = '';
  const same = f && [...document.querySelectorAll('[data-f]')].find((e) => e.getAttribute('data-f') === f && !e.disabled);
  const target = (want && document.querySelector(want)) || same;
  target?.focus({ preventScroll: true });
  if (target && sel != null && target.setSelectionRange) target.setSelectionRange(target === same ? sel : target.value.length, target === same ? sel : target.value.length);
  keep();
}
function begin(id) {
  document.activeElement?.blur?.();
  S = fresh(); ui.menu = ui.hint = ui.note = ''; ui.more = ui.closed = false; ui.open = new Set();
  const work = (task, more = {}) => Object.assign(S, { view: 'work', task }, more);
  if (id === 'running') work('gift');
  if (id === 'paused') { work('gift'); S.work.gift.paused = 'now'; }
  if (['treeserror', 'treesclearing', 'treessome'].includes(id)) Object.assign(S, { view: 'health', trees2: id.slice(5) });
  if (id === 'stopped') work('refund');
  if (id === 'refused') work('address');
  if (id === 'limit') work('emails');
  if (id === 'ending') work('refund', { ending: true });
  if (id === 'ended') { work('refund'); S.work.refund.state = 'ended'; }
  if (id === 'turn') work('stock');
  if (id === 'nochat') work('pdf');
  if (id === 'ready') { work('stock'); S.work.stock.state = 'ready'; }
  if (id === 'merged') work('typo');
  if (id === 'commands') Object.assign(S, { view: 'lead', slash: true });
  if (id === 'fresh') { Object.assign(S, { view: 'lead', said: [{ fresh: true }] }); ui.open.add('fresh0'); }
  if (id === 'busy') Object.assign(S, { view: 'lead', leadBusy: true });
  if (id === 'work') Object.assign(S, { view: 'settings' });
  if (id === 'off') Object.assign(S, { view: 'settings', off: true });
  if (id === 'offwork') work('gift', { off: true });
  if (['alerts', 'alertson', 'blocked', 'nosupport'].includes(id)) {
    Object.assign(S, { view: 'settings', tab: 'general' });
    S.alerts = { kinds: {}, on: id === 'alertson' || id === 'blocked', how: { alerts: 'default', alertson: 'granted', blocked: 'denied', nosupport: 'none' }[id] };
  }
  if (['health', 'slow', 'looking', 'healthwrong', 'healthempty'].includes(id)) Object.assign(S, { view: 'health', health: id === 'health' ? '' : id });
  if (id === 'cleared') { Object.assign(S, { view: 'health', came: ['Cleared harbor-shop-31.', 'harbor-shop-35 is still there. It has 1 file that nobody committed.'] }); S.trees = S.trees.filter((t) => t.id !== 'a'); S.trees[0] = { ...S.trees[0], why: 'It has 1 file that nobody committed.' }; }
  if (id === 'down') { S.health = 'down'; work('refund'); }
  const at = { building: ['build', 'files'], testing: ['tests', 'tests'], reviewing: ['review', 'report'], fixing: ['fix', 'found'], failed: ['failed', 'tests'], built: ['final', 'found'], fileslooking: ['build', 'files'], filesgone: ['final', 'files'], filesnone: ['build', 'files'], filesmany: ['build', 'files'], nochecks: ['review', 'tests'] }[id];
  if (at) { work('gift', { panel: at[1] }); Object.assign(S.work.gift, { phase: at[0], files: { fileslooking: 'looking', filesgone: 'gone', filesnone: 'none', filesmany: 'many' }[id], nochecks: id === 'nochecks' }); }
  draw();
  if (id === 'cleared') document.querySelector('.came')?.scrollIntoView({ block: 'center' });
  if (id.startsWith('trees')) document.querySelector('.health .group2:last-child')?.scrollIntoView();
  if (id === 'commands') $('chat').querySelector('textarea')?.focus();
}
addEventListener('message', (e) => {
  if (e.data?.look) begin(e.data.look === 'again' ? 'normal' : e.data.look);
  if (e.data?.mode) document.documentElement.dataset.mode = e.data.mode;
});
addEventListener('pointerdown', (e) => {
  if (ui.menu && !narrow.matches && !e.target.closest('.menu, .dots')) { ui.menu = ''; setTimeout(draw); }
});
addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.key !== 'Escape') return;
  if (ui.more) ui.more = false; else if (ui.menu) { ui.focus = `[data-f="menu${ui.menu}"]`; ui.menu = ''; } else if (S.panel && S.view === 'work') { ui.focus = `[data-f="count${S.panel}"]`; S.panel = ''; } else if (S.ending || S.offAsk || S.clearAsk) S.ending = S.offAsk = S.clearAsk = false; else return;
  draw();
});
narrow.addEventListener('change', () => draw());
draw();
