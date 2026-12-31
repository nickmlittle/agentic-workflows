const KEEP = 'ae-337-v1';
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
const ICONS = { plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01', more: 'M5 12h.01M12 12h.01M19 12h.01' };
function icon(name) {
  const svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('class', 'ico'); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', ICONS[name]); svg.append(path);
  return svg;
}
function chev(open) {
  const svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 10 10'); svg.setAttribute('class', 'chev'); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', 'M2 3.5l3 3 3-3'); svg.append(path);
  if (!open) svg.style.rotate = '-90deg'; else svg.style.rotate = '0deg';
  return svg;
}
function turning() {
  const svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 12 12'); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5'); path.setAttribute('fill', 'none'); path.setAttribute('stroke', 'currentColor'); path.setAttribute('stroke-width', '1.6'); svg.append(path);
  return svg;
}
const button = (words, onclick, cls = '', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const clone = (o) => JSON.parse(JSON.stringify(o));

const GROUPS = [
  ['needs', 'Needs you'], ['progress', 'In progress'], ['ready', 'Ready'], ['idea', 'Ideas'], ['later', 'Later'], ['done', 'Done'], ['dropped', 'Dropped'],
];
const FOLDED = { needs: false, progress: false, ready: false, idea: false, later: true, done: true, dropped: true };
const FEW = 6; // how many ideas show before "Show all"
const PARTS = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
const fresh = () => ({ view: 'backlog', project: 'harbor-shop', tickets: clone(START), open: '', folded: { ...FOLDED }, all: {}, find: '', asked: {}, chat: {}, about: '', receipt: null, special: '' });
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
const ui = { more: false, picking: false, side: false, menu: '' };
const timers = {};

const down = () => S.special === 'down';
const tickets = () => (['empty', 'loading', 'unread'].includes(S.special) ? [] : S.tickets[S.project]);
const find1 = (id) => S.tickets[S.project].find((t) => t.id === id);
const key = (id) => `${S.project}/${id}`;
/** Where a ticket stands in the list. One with a question of its own, or a yes to give, needs the owner. */
function groupOf(t) {
  if (t.status === 'done' || t.status === 'dropped' || t.status === 'idea' || t.status === 'later') return S.asked[key(t.id)] === 'asked' ? 'needs' : t.status;
  if (t.status === 'needs decision' || S.asked[key(t.id)] === 'asked') return 'needs';
  return t.status === 'ready' ? 'ready' : 'progress';
}
const order = { high: 0, medium: 1, low: 2 };
const sorted = (list, group) => [...list].sort((a, b) => (group === 'done' || group === 'dropped' ? Number(b.id) - Number(a.id) : order[a.priority] - order[b.priority] || Number(a.id) - Number(b.id)));
const waiting = (t) => t.waits.map(find1).filter((one) => one && one.status !== 'done');
const cap = (s) => s[0].toUpperCase() + s.slice(1);

/** The few words beside a ticket's name. */
function words(t, group) {
  if (group === 'needs') return S.asked[key(t.id)] === 'asked' ? h('b', {}, 'Start it? Needs your yes') : t.question ? h('b', {}, t.question.title) : h('b', {}, 'Needs a decision');
  if (group === 'progress') return t.stuck ? `${t.step}: ${t.stuck}` : `${t.step}${t.about ? `, ${t.about}` : ''}`;
  if (group === 'done') return `Done ${t.done}`;
  if (group === 'dropped') return t.why;
  if (S.asked[key(t.id)] === 'asking') return 'Asking the lead…';
  const bits = [t.priority === 'high' && 'High priority', t.type === 'bug' && 'Bug'];
  if (t.lined) bits.push(`Starts by itself in “${t.stream}”`);
  else if (waiting(t).length) bits.push(`Waits for ${waiting(t).map((o) => o.id).join(', ')}`);
  return bits.filter(Boolean).join(' · ');
}
function row(t, group) {
  const on = S.open === t.id;
  const mark = group === 'needs' ? h('span', { class: 'needsdot', role: 'img', 'aria-label': 'needs you' }) : t.stuck && group === 'progress' ? h('span', { class: 'bang', role: 'img', 'aria-label': 'stuck' }, '!') : group === 'done' ? h('span', { 'aria-label': 'done', role: 'img' }, '✓') : null;
  return h('li', { class: `nr${group === 'done' || group === 'dropped' ? ' closed' : ''}` },
    h('button', { type: 'button', class: `nl line${on ? ' on' : ''}`, 'data-f': `t${t.id}`, 'data-row': t.id, 'aria-current': on ? 'true' : null, onclick: () => openTicket(t.id) },
      h('span', { class: 'nm' }, mark), h('span', { class: 'nn' }, t.title), h('span', { class: `nw${t.stuck && group === 'progress' ? ' bad' : ''}` }, words(t, group)), h('span', { class: 'num' }, t.id)));
}
function matches(t) {
  const q = S.find.trim().toLowerCase();
  return !q || t.title.toLowerCase().includes(q) || t.id === q.replace('#', '') || t.stream.toLowerCase().includes(q);
}
function groups() {
  const all = tickets().filter(matches), q = S.find.trim();
  return GROUPS.map(([id, name]) => {
    const list = sorted(all.filter((t) => groupOf(t) === id), id);
    if (!list.length) return null;
    const folded = q ? false : S.folded[id];
    const few = id === 'idea' && !q && !S.all[id] && list.length > FEW;
    return h('section', { class: 'group bl' },
      h('h2', {}, h('button', { type: 'button', class: 'gh', 'data-f': `g${id}`, 'aria-expanded': String(!folded), onclick: () => { if (!q) { S.folded[id] = !S.folded[id]; draw(); } } }, chev(!folded), h('b', {}, name), h('span', { class: 'n' }, String(list.length)))),
      !folded && h('ul', { class: 'rowlist' }, (few ? list.slice(0, FEW) : list).map((t) => row(t, id))),
      !folded && few && button(`Show all ${list.length} ideas`, () => { S.all[id] = true; draw(); }, 'showall underlined', { 'data-f': 'allideas' }));
  });
}

function header() {
  return h('header', { class: 'backhead' },
    h('h1', { tabindex: '-1' }, 'Backlog', h('span', { class: 'of' }, ` · ${S.project}`)),
    h('button', { type: 'button', class: 'pickproject', 'data-f': 'pick', 'aria-haspopup': 'dialog', onclick: () => { ui.picking = true; draw(); } }, S.project, chev(true)),
    h('span', { class: 'gap' }),
    tickets().length > 0 && h('input', { class: 'find', type: 'search', placeholder: 'Find a ticket', 'aria-label': 'Find a ticket', 'data-f': 'find', value: S.find, autocomplete: 'off', oninput: (e) => { S.find = e.target.value; draw(); } }),
    button('Talk to the lead', () => talk(''), 'btn talklead', { disabled: down() }));
}
const receipt = () => h('p', { class: 'saidline', role: 'status' }, h('span', {}, h('b', {}, S.receipt.said), ` ${S.receipt.what}`), S.receipt.undo && button('Undo', undo, 'underlined'));
function backlog() {
  const list = tickets(), shown = list.filter(matches);
  let body;
  if (S.special === 'loading') body = h('p', { class: 'muted' }, 'Reading the tickets.');
  else if (S.special === 'unread') body = h('div', { class: 'nothingyet' }, h('h2', {}, 'ae couldn\'t read the tickets'), h('p', { class: 'muted' }, 'GitHub didn\'t answer. Nothing is lost: they\'re kept there.'), button('Try again', () => { S.special = 'loading'; draw(); setTimeout(() => { S.special = ''; draw(); }, 900); }, 'btn'));
  else if (!list.length) body = h('div', { class: 'nothingyet' }, h('h2', {}, 'No tickets yet'), h('p', { class: 'muted' }, 'Tell the lead what you want, and it writes them.'), button('Talk to the lead', () => talk(''), 'btn go', { 'data-f': 'emptytalk' }));
  else if (!shown.length) body = h('div', { class: 'nothingyet' }, h('p', { class: 'muted' }, `Nothing matches “${S.find.trim()}”, also not among done and dropped.`), button('Show all of them', () => { S.find = ''; draw(); }, 'underlined'));
  else {
    const open = list.filter((t) => !['done', 'dropped'].includes(t.status));
    const need = list.filter((t) => groupOf(t) === 'needs').length;
    body = [
      !open.length && !S.find && h('p', { class: 'muted' }, 'All of it is done. Tell the lead what\'s next.'),
      !need && open.length > 0 && !S.find && h('p', { class: 'saidline' }, 'Nothing here needs you.'),
      groups(),
    ];
  }
  return [header(),
    h('div', { class: 'scrolls' },
      down() && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'),
      ui.note && h('p', { class: 'saidline' }, ui.note),
      S.receipt && receipt(),
      body)];
}

/* ---- the ticket beside ---- */
function openTicket(id) { S.open = id; if (groupOf(find1(id)) && narrow.matches) scrollTo(0, 0); draw(); document.querySelector('.beside .read')?.focus({ preventScroll: true }); }
function shut() { const had = S.open; S.open = ''; draw(); document.querySelector(`[data-row="${had}"]`)?.focus({ preventScroll: true }); }
const link = (o) => h('button', { type: 'button', 'data-f': `to${o.id}`, onclick: () => openTicket(o.id) }, `${o.id} ${o.title}`);

function reading(t) {
  const group = groupOf(t), waits = t.waits.map(find1).filter(Boolean);
  const after = S.tickets[S.project].filter((o) => o.waits.includes(t.id) && o.status !== 'done');
  return h('div', { class: 'ticket' },
    h('h3', { class: 'tt' }, t.title),
    h('p', { class: 'meta' }, [cap(t.type), `${cap(t.priority)} priority`, t.level === 'risky' && 'Risky work', t.status === 'done' ? `Done ${t.done}` : t.status === 'dropped' ? 'Dropped' : cap(t.status), `Written ${t.made}`].filter(Boolean).join(' · ')),
    t.status === 'dropped' && h('p', {}, `Why it was dropped: ${t.why}`),
    group === 'progress' && h('div', { class: 'sixparts', role: 'img', 'aria-label': `Step ${t.part + 1} of 6, ${PARTS[t.part]}` }, PARTS.map((name, i) => h('span', { class: i < t.part ? 'd' : i === t.part ? (t.stuck ? 's' : 'c') : '' }, h('i'), name))),
    t.stuck && h('p', { class: 'bad' }, t.stuck),
    h('p', {}, t.text || 'Only the title so far. The lead can fill it in.'),
    t.stream && h('p', { class: 'meta' }, `Part of “${t.stream}”`),
    waits.length > 0 && h('p', { class: 'meta links' }, 'Waits for ', waits.map(link)),
    after.length > 0 && h('p', { class: 'meta links' }, 'Needed by ', after.map(link)),
    t.comments.length > 0 && [h('h4', {}, `${t.comments.length} ${t.comments.length === 1 ? 'comment' : 'comments'}`), h('ul', {}, t.comments.map((c) => h('li', { class: 'c' }, c)))]);
}

/* What stands at the panel's foot: what can be done with it. */
function foot(t) {
  const its = actions(t);
  if (down()) its.prepend(h('p', { class: 'bad', role: 'alert' }, 'ae isn\'t running. Nothing can be started or answered until it is.'));
  return its;
}
function actions(t) {
  const state = S.asked[key(t.id)], group = groupOf(t), off = down();
  const talkBtn = (cls = 'btn') => button('Talk about it', () => talk(t.id), cls, { disabled: off, 'data-f': 'talk' });
  if (state === 'asking') return h('div', { class: 'foot' }, h('p', { class: 'working', role: 'status' }, turning(), 'Asking the lead to get it ready. Nothing has started.'), h('div', { class: 'acts' }, talkBtn('btn quiet')));
  if (state === 'asked') return h('div', { class: 'foot asked' }, h('h3', { class: 'q' }, `Build “${t.title}”?`),
    h('dl', { class: 'who' }, h('dt', {}, 'Build and fix'), h('dd', {}, 'Claude Code, Sonnet. In a folder of its own.'), h('dt', {}, 'Review'), h('dd', {}, 'Codex, its usual model. Only reads.')),
    h('p', {}, 'One review, as the ticket says that this is everyday work.'),
    h('div', { class: 'acts' }, button('Approve it', () => approve(t), 'btn yes', { disabled: off }), button('Not now', () => { delete S.asked[key(t.id)]; S.receipt = { said: 'Not now.', what: 'Nothing was started, and the ticket stays as it is.' }; draw(); }, 'btn', { disabled: off }), talkBtn('btn quiet')));
  if (t.question && t.status === 'needs decision') return h('div', { class: 'foot asked' }, h('h3', { class: 'q' }, t.question.title), h('p', {}, t.question.means), h('p', {}, h('b', {}, 'Recommended: '), t.question.why.replace('Recommended: ', '')),
    h('div', { class: 'acts' }, t.question.options.map((o, i) => button(o, () => answer(t, o), i === 0 ? 'btn yes' : 'btn', { disabled: off })), talkBtn('btn quiet')));
  if (group === 'progress') return h('div', { class: 'foot' }, h('div', { class: 'acts' }, button('Open its builder\'s chat', () => talk(t.id, true), 'btn go', { disabled: off }), talkBtn()));
  if (group === 'done' || group === 'dropped') return h('div', { class: 'foot' }, h('div', { class: 'acts' }, talkBtn('btn')));
  if (t.lined) return h('div', { class: 'foot' }, h('p', {}, `It starts by itself in “${t.stream}”, as you agreed with that plan.`), h('div', { class: 'acts' }, talkBtn('btn go')));
  const blocked = waiting(t), soft = t.status !== 'ready';
  return h('div', { class: 'foot' },
    state === 'failed' && h('p', { class: 'bad', role: 'alert' }, 'The lead couldn\'t be asked: Claude didn\'t answer. Nothing was started.'),
    blocked.length > 0 && h('p', {}, `It waits for ${blocked.map((o) => `${o.id} “${o.title}”`).join(' and ')}, which ${blocked.length === 1 ? 'isn\'t' : 'aren\'t'} done.`),
    h('div', { class: 'acts' },
      button(state === 'failed' ? 'Try again' : 'Start it', () => startIt(t), soft ? 'btn' : 'btn go', { disabled: off || blocked.length > 0, 'data-f': 'start' }),
      talkBtn(soft ? 'btn go' : 'btn')));
}
function startIt(t) {
  S.asked[key(t.id)] = 'asking'; S.receipt = null; draw();
  clearTimeout(timers[key(t.id)]);
  const k = key(t.id);
  timers[k] = setTimeout(() => { if (S.asked[k] === 'asking') { S.asked[k] = S.special === 'lead' ? 'failed' : 'asked'; if (S.special === 'lead') S.special = ''; draw(); } }, 1400);
}
function approve(t) {
  const before = { status: t.status, step: t.step, part: t.part };
  delete S.asked[key(t.id)];
  Object.assign(t, { status: 'in progress', step: 'Build', part: 0, about: 'just started' });
  S.receipt = { said: 'You approved it.', what: `“${t.title}” is being built.`, undo: { id: t.id, project: S.project, before, asked: 'asked' } };
  draw();
}
function answer(t, choice) {
  const before = { status: t.status, comments: [...t.comments] };
  t.status = 'ready'; t.comments.push(`You chose “${choice}”.`);
  S.receipt = { said: `You chose “${choice}”.`, what: `“${t.title}” is ready.`, undo: { id: t.id, project: S.project, before } };
  draw();
}
function undo() {
  const u = S.receipt.undo, t = S.tickets[u.project].find((o) => o.id === u.id);
  Object.assign(t, u.before); if (u.asked) S.asked[`${u.project}/${u.id}`] = u.asked;
  S.receipt = null; S.project = u.project; S.open = u.id; draw();
}

/* ---- the lead's chat, as far as this drawing needs it ---- */
const chatKey = () => `${S.project}${S.about.startsWith('builder:') ? S.about : ''}`;
function talk(id, builder) {
  const t = id && find1(id);
  S.about = builder ? `builder:${id}` : id;
  S.view = 'chat';
  S.chat[chatKey()] = S.chat[chatKey()] || { said: [], draft: '' };
  const c = S.chat[chatKey()];
  if (t && !builder) { const about = `About ticket ${t.id}, “${t.title}”: `; if (!c.draft.startsWith(about)) c.draft = about + c.draft; }
  draw();
  const box = $('chat').querySelector('textarea'); box.focus(); box.setSelectionRange(box.value.length, box.value.length);
}
function chat() {
  const c = S.chat[chatKey()], builder = S.about.startsWith('builder:');
  const t = builder && find1(S.about.slice(8));
  const send = () => { const words = c.draft.trim(); if (!words || down()) return; c.said.push({ me: words }, { lead: 'Noted. In the real app the lead answers here.' }); c.draft = ''; draw(); };
  const box = h('textarea', { 'aria-label': 'Message', 'data-f': 'box', placeholder: 'Say something', oninput: (e) => { c.draft = e.target.value; keep(); }, onkeydown: (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } } });
  box.value = c.draft;
  return [
    h('header', { class: 'chathead' }, h('button', { type: 'button', class: narrow.matches ? 'back' : 'underlined', 'data-f': 'back', 'aria-label': 'Back to the backlog', onclick: () => { S.view = 'backlog'; draw(); } }, narrow.matches ? '‹' : '‹ Backlog'), h('h1', {}, builder ? `Builder, ${t.title}` : `${S.project} lead`)),
    h('div', { class: 'talk' }, h('div', { class: 'column' },
      h('div', { class: 'reply' }, h('p', {}, builder ? `I'm working on “${t.title}”. ${t.stuck || `${t.step} is going on.`}` : 'The backlog is up to date. What shall we look at?')),
      c.said.map((one) => (one.me ? h('div', { class: 'me' }, one.me) : h('div', { class: 'reply' }, h('p', {}, one.lead)))))),
    h('div', { class: 'below' }, h('div', { class: 'box' }, box, h('div', { class: 'to' }, h('span', {}, `To the ${builder ? 'builder' : 'lead'} of ${S.project}`), h('button', { type: 'button', class: 'send', 'aria-label': 'Send', disabled: down(), onclick: send }, '↑')))),
  ];
}

/* ---- the frame: the list on the left, the phone's bar and sheets ---- */
function goProject(p) { S.project = p; S.view = 'backlog'; S.open = ''; S.find = ''; S.receipt = null; S.special = ['down'].includes(S.special) ? S.special : ''; ui.picking = ui.more = ui.side = false; draw(); }
const stub = (words) => () => { ui.more = false; ui.note = `${words} isn't part of this drawing.`; $('tell').textContent = ui.note; draw(); clearTimeout(timers.note); timers.note = setTimeout(() => { ui.note = ''; draw(); }, 2000); };
function side() {
  return [h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, h('li', {}, h('button', { type: 'button', class: 'row new' }, icon('plus'), h('span', { class: 'name' }, 'New'))), h('li', {}, h('button', { type: 'button', class: 'row gonow', onclick: stub('Now') }, h('span', { class: 'name' }, 'Now'), h('span', { class: 'tail' }, '2')))),
    PROJECTS.map((p) => h('section', {}, h('div', { class: 'headed' }, h('h3', {}, h('button', { type: 'button', class: `pname${S.project === p ? ' on' : ''}`, 'data-f': `p${p}`, 'aria-current': S.project === p ? 'page' : null, title: `${p}: its backlog`, onclick: () => goProject(p) }, p)),
      h('button', { type: 'button', class: 'dots', title: `${p} menu`, onclick: () => goProject(p) }, icon('more'), h('span', { class: 'unseen' }, `${p} menu`))),
    p === 'harbor-shop' && h('ul', {}, ['Faster checkout', 'Returns'].map((s) => h('li', {}, h('button', { type: 'button', class: 'row', onclick: stub('A stream\'s chat') }, h('span', { class: 'name' }, s))))))),
    h('div', { class: 'foot' }, h('ul', {}, h('li', {}, h('button', { type: 'button', class: 'row', onclick: stub('Settings') }, h('span', { class: 'name' }, 'Settings')))), h('div', { class: 'allwork' }, h('button', { type: 'button', class: 'underlined', onclick: stub('Pause all work') }, 'Pause all work'), h('button', { type: 'button', class: 'underlined', onclick: stub('Stop all work') }, 'Stop all work')))];
}
function tabs() {
  const tab = (label, ico, on, run) => h('button', { type: 'button', class: on ? 'on' : '', 'data-f': `tab${label}`, onclick: run }, icon(ico), h('span', {}, label));
  return [h('div', { class: 'bar' }, tab('Now', 'now', false, stub('Now')), tab('Chats', 'chats', false, stub('Chats')), tab('Backlog', 'backlog', !ui.more, () => { ui.more = false; S.view = 'backlog'; S.open = ''; draw(); }), tab('More', 'more', ui.more, () => { ui.more = !ui.more; draw(); })),
    h('button', { type: 'button', class: 'fab', onclick: stub('New') }, icon('plus'), h('span', { class: 'unseen' }, 'New'))];
}
function sheet() {
  const scrim = () => h('button', { type: 'button', class: 'scrim', onclick: () => { ui.more = ui.picking = false; draw(); } }, h('span', { class: 'unseen' }, 'Close'));
  if (ui.picking) return [scrim(), h('div', { class: 'sheet projects', role: 'dialog', 'aria-label': 'Which project' }, PROJECTS.map((p) => h('button', { type: 'button', class: `row${p === S.project ? ' on' : ''}`, 'aria-current': p === S.project ? 'true' : null, onclick: () => goProject(p) }, h('span', { class: 'name' }, p))))];
  if (ui.more) return [scrim(), h('div', { class: 'sheet', role: 'dialog', 'aria-label': 'More' }, ['Decided without you', 'New project', 'Settings'].map((w) => button(w, stub(w), '')))];
  return [];
}

let drawn = '';
function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart;
  const scroll = document.querySelector('.scrolls')?.scrollTop || 0, read = document.querySelector('.beside .read')?.scrollTop || 0;
  document.body.dataset.view = S.view;
  const t = S.view === 'backlog' && S.open && !['empty', 'loading', 'unread'].includes(S.special) && find1(S.open);
  document.body.classList.toggle('opened', Boolean(t));
  $('side').replaceChildren(...side().flat(9).filter(Boolean));
  $('main').replaceChildren(...(S.view === 'backlog' ? backlog() : []).flat(9).filter(Boolean));
  $('chat').replaceChildren(...(S.view === 'chat' ? chat() : []).flat(9).filter(Boolean));
  $('beside').replaceChildren(...(t ? [
    h('header', {}, h('button', { type: 'button', class: 'back', 'aria-label': 'Back to the backlog', onclick: shut }, '‹'), h('h2', {}, `${S.project}, ticket ${t.id}`), h('button', { type: 'button', class: 'underlined shut', 'data-f': 'shut', onclick: shut }, 'Close')),
    h('div', { class: 'read', tabindex: '-1', 'data-id': t.id }, narrow.matches && S.receipt && receipt(), reading(t)),
    foot(t)] : []));
  $('main').inert = $('side').inert = Boolean(t) && narrow.matches;
  $('tabs').replaceChildren(...tabs());
  $('more').replaceChildren(...sheet());
  const pane = document.querySelector('.scrolls'); if (pane) pane.scrollTop = scroll;
  const r = document.querySelector('.beside .read'); if (r && drawn === S.open) r.scrollTop = read;
  drawn = S.open;
  if (f) { const el = [...document.querySelectorAll('[data-f]')].find((one) => one.getAttribute('data-f') === f && !one.disabled); el?.focus({ preventScroll: true }); if (el && sel != null && el.setSelectionRange && el.type !== 'search') el.setSelectionRange(sel, sel); else if (el?.type === 'search') { el.value = ''; el.value = S.find; } }
  keep();
}

/* ---- the states ---- */
function begin(id) {
  S = fresh(); ui.more = ui.picking = false; drawn = '';
  if (id === 'question') S.open = '61';
  if (id === 'progress') S.open = '52';
  if (id === 'blocked') S.open = '72';
  if (id === 'closed') { S.folded = { ...FOLDED, needs: true, progress: true, ready: true, idea: true, done: false, dropped: false }; }
  if (id === 'lead') { S.open = '70'; S.special = 'lead'; S.asked['harbor-shop/70'] = 'failed'; }
  if (id === 'quiet') S.tickets['harbor-shop'] = S.tickets['harbor-shop'].filter((t) => t.status !== 'needs decision');
  if (id === 'done') S.tickets['harbor-shop'] = S.tickets['harbor-shop'].filter((t) => t.status === 'done' || t.status === 'dropped');
  if (['empty', 'loading', 'unread', 'down'].includes(id)) S.special = id;
  if (id === 'down') S.open = '70';
  if (id === 'nomatch') S.find = 'invoices';
  if (id === 'switch') S.project = 'tide-tables';
  if (id === 'talk') { S.open = '70'; talk('70'); return; }
  draw();
}
let forced = '';
const showMode = () => { if (forced) document.documentElement.dataset.mode = forced; };
addEventListener('message', (e) => {
  if (e.data?.look) begin(e.data.look === 'again' ? 'normal' : e.data.look);
  if (e.data?.mode) { forced = e.data.mode; showMode(); }
});
addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { if (ui.more || ui.picking) { ui.more = ui.picking = false; draw(); } else if (S.view === 'chat') { S.view = 'backlog'; draw(); } else if (S.open) shut(); return; }
  const step = { ArrowDown: 1, j: 1, ArrowUp: -1, k: -1 }[e.key];
  if (!step || S.view !== 'backlog' || /^(TEXTAREA|SELECT|INPUT)$/.test(e.target.tagName)) return;
  const rows = [...document.querySelectorAll('[data-row]')], here = S.open || document.activeElement?.dataset?.row;
  const i = rows.findIndex((one) => one.dataset.row === here), next = rows[i < 0 ? 0 : (i + step + rows.length) % rows.length];
  if (!next) return;
  e.preventDefault();
  if (S.open) openTicket(next.dataset.row); else next.focus();
});
narrow.addEventListener('change', () => draw());
// What was being asked for when the page was closed is asked for again.
for (const [k, v] of Object.entries(S.asked)) if (v === 'asking') S.asked[k] = 'asked';
draw();
