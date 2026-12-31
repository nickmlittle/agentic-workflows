const KEEP = 'ae-337-v2';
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
function drawing(box, d, more = {}) {
  const svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', box); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', d);
  for (const [k, v] of Object.entries(more)) path.setAttribute(k, v);
  svg.append(path);
  return svg;
}
const icon = (name) => { const svg = drawing('0 0 24 24', ICONS[name]); svg.setAttribute('class', 'ico'); return svg; };
const chev = (open) => { const svg = drawing('0 0 10 10', 'M2 3.5l3 3 3-3'); svg.setAttribute('class', 'chev'); svg.style.rotate = open ? '0deg' : '-90deg'; return svg; };
const turning = () => drawing('0 0 12 12', 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5', { fill: 'none', stroke: 'currentColor', 'stroke-width': '1.6' });
const button = (words, onclick, cls = '', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const clone = (o) => JSON.parse(JSON.stringify(o));
const unseen = (words) => h('span', { class: 'unseen' }, words);

const GROUPS = [
  ['needs', 'Needs you'], ['progress', 'In progress'], ['ready', 'Ready'], ['idea', 'Ideas'], ['later', 'Later'], ['done', 'Done'], ['dropped', 'Dropped'],
];
const SAID = { needs: 'Needs you', progress: 'In progress', ready: 'Ready', idea: 'Idea', later: 'Later', done: 'Done', dropped: 'Dropped' };
const FOLDED = { needs: false, progress: false, ready: false, idea: false, later: true, done: true, dropped: true };
const FEW = 6; // how many ideas show before "Show all"
const PARTS = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
const HARM = 'lose work or data, expose secrets, or merge or delete the wrong thing';
const fresh = () => ({ view: 'backlog', project: 'harbor-shop', tickets: clone(START), open: '', folded: { ...FOLDED }, all: {}, find: '', asked: {}, chat: {}, about: '', receipt: null, special: '', listAt: 0 });
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
const ui = { more: false, picking: false, menu: '', note: '', focus: '', settling: false };
const timers = {};
/** Said once to a screen reader, from a region that stays. */
const tell = (words) => { $('tell').textContent = ''; $('tell').textContent = words; };

const down = () => S.special === 'down';
const tickets = () => (['empty', 'loading', 'unreadfirst'].includes(S.special) ? [] : S.tickets[S.project]);
const find1 = (id) => S.tickets[S.project].find((t) => t.id === id);
const key = (id, p = S.project) => `${p}/${id}`;
/** Where a ticket stands in the list. One with a question of its own, or a yes to give, needs the owner. */
function groupOf(t, p = S.project) {
  if (S.asked[key(t.id, p)] === 'asked' || t.status === 'needs decision') return 'needs';
  if (['done', 'dropped', 'idea', 'later', 'ready'].includes(t.status)) return t.status;
  return 'progress';
}
const needsYou = (p) => S.tickets[p].some((t) => groupOf(t, p) === 'needs');
const order = { high: 0, medium: 1, low: 2 };
const sorted = (list, group) => [...list].sort((a, b) => (group === 'done' || group === 'dropped' ? Number(b.id) - Number(a.id) : order[a.priority] - order[b.priority] || Number(a.id) - Number(b.id)));
const waiting = (t) => t.waits.map(find1).filter((one) => one && one.status !== 'done');
const cap = (s) => s[0].toUpperCase() + s.slice(1);

/** The few words beside a ticket's name. */
function words(t, group) {
  const state = S.asked[key(t.id)];
  if (group === 'needs') return h('b', {}, state === 'asked' ? 'Start it? Needs your yes' : t.question ? t.question.title : 'Needs a decision');
  if (group === 'progress') return t.stuck ? `${t.step}: ${t.stuck}` : `${t.step}${t.about ? `, ${t.about}` : ''}`;
  if (group === 'done') return `Done ${t.done}`;
  if (group === 'dropped') return t.why;
  if (state === 'asking') return 'Asking the lead…';
  if (state === 'failed') return 'Couldn\'t ask the lead';
  const bits = [t.priority === 'high' && 'High priority', t.type === 'bug' && 'Bug'];
  if (t.lined) bits.push(`Starts by itself in “${t.stream}”`);
  else if (waiting(t).length) bits.push(`Waits for ${waiting(t).map((o) => `“${o.title}”`).join(' and ')}`);
  return bits.filter(Boolean).join(' · ');
}
function row(t, group) {
  const on = S.open === t.id, state = S.asked[key(t.id)];
  const failed = state === 'failed', bad = (t.stuck && group === 'progress') || failed;
  // What still says why, also while a ticket is open beside the list.
  const why = group === 'needs' || group === 'progress' || state || t.lined || waiting(t).length > 0;
  const mark = group === 'needs' ? h('span', { class: 'needsdot', role: 'img', 'aria-label': 'needs you' }) : bad ? h('span', { class: 'bang', role: 'img', 'aria-label': failed ? 'failed' : 'stuck' }, '!') : group === 'done' ? h('span', { class: t.since ? 'tick2' : 'tick2 old', role: 'img', 'aria-label': t.since ? 'done since you left' : 'done' }, '✓') : null;
  return h('li', { class: `nr${group === 'done' || group === 'dropped' ? ' closed' : ''}` },
    h('button', { type: 'button', class: `nl line${on ? ' on' : ''}${why ? ' why' : ''}`, 'data-f': `t${t.id}`, 'data-row': t.id, 'aria-current': on ? 'true' : null, onclick: () => openTicket(t.id) },
      h('span', { class: 'nm' }, mark), h('span', { class: 'nn' }, t.title), h('span', { class: `nw${bad ? ' bad' : ''}` }, words(t, group)), h('span', { class: 'num' }, unseen('ticket '), t.id)));
}
function matches(t) {
  const q = S.find.trim().toLowerCase();
  return !q || t.id === q.replace('#', '') || [t.title, t.stream, t.text, ...t.comments].some((one) => one.toLowerCase().includes(q));
}
function groups() {
  const all = tickets().filter(matches), q = S.find.trim();
  return GROUPS.map(([id, name]) => {
    const list = sorted(all.filter((t) => groupOf(t) === id), id);
    if (!list.length) return null;
    const folded = q ? false : S.folded[id];
    const few = id === 'idea' && !q && !S.all[id] && list.length > FEW;
    const since = id === 'done' ? list.filter((t) => t.since).length : 0;
    const inside = [h('b', {}, name), ' ', h('span', { class: 'n' }, String(list.length)), since > 0 && h('span', { class: 'since' }, `${since} since you left`)];
    return h('section', { class: 'group bl' },
      h('h2', {}, q ? h('span', { class: 'gh' }, inside) : h('button', { type: 'button', class: 'gh', 'data-f': `g${id}`, 'aria-expanded': String(!folded), onclick: () => { S.folded[id] = !S.folded[id]; draw(); } }, chev(!folded), inside)),
      !folded && h('ul', { class: 'rowlist' }, (few ? list.slice(0, FEW) : list).map((t) => row(t, id))),
      !folded && few && button(`Show all ${list.length} ideas`, () => { S.all[id] = true; ui.focus = `[data-row="${list[FEW].id}"]`; draw(); }, 'showall underlined', { 'data-f': 'allideas' }));
  });
}

function header() {
  const open = Boolean(S.open) && !narrow.matches;
  return h('header', { class: 'backhead' },
    h('h1', { tabindex: '-1' }, 'Backlog', h('span', { class: 'of' }, ` · ${S.project}`)),
    h('button', { type: 'button', class: 'pickproject', 'data-f': 'pick', 'aria-haspopup': 'dialog', 'aria-expanded': String(ui.picking), onclick: () => { ui.picking = true; ui.focus = '.sheet [aria-current]'; draw(); } }, unseen('Project: '), S.project, chev(true)),
    h('span', { class: 'gap' }),
    tickets().length > 0 && h('span', { class: 'findbox' },
      h('input', { class: 'find', type: 'search', placeholder: 'Find a ticket', 'aria-label': 'Find a ticket', 'aria-keyshortcuts': '/', 'data-f': 'find', value: S.find, autocomplete: 'off',
        oninput: (e) => { S.find = e.target.value; drawList(); keep(); const n = tickets().filter(matches).length; tell(S.find.trim() ? `${n} ${n === 1 ? 'ticket matches' : 'tickets match'}` : ''); },
        onkeydown: (e) => { if (e.key === 'Escape' && S.find) { e.preventDefault(); e.stopPropagation(); S.find = ''; e.target.value = ''; drawList(); keep(); } } }),
      !S.find && h('kbd', { 'aria-hidden': 'true' }, '/')),
    // An empty backlog has this button in the middle of it.
    !(S.special === 'empty') && h('button', { type: 'button', class: 'btn talklead', 'data-f': 'talklead', 'aria-label': 'Talk to the lead', onclick: () => talk('') }, open ? 'Lead' : 'Talk to the lead'));
}
function receipt() {
  const r = S.receipt;
  return h('p', { class: 'saidline receipt2', 'data-f': 'receipt', tabindex: '-1' }, h('span', {}, h('b', {}, r.said), ` ${r.what}`), r.undo && button('Undo', undo, 'underlined'));
}
function inList() {
  const list = tickets(), shown = list.filter(matches);
  const out = [
    ui.note && h('p', { class: 'saidline' }, ui.note),
    S.receipt && !S.open && receipt(),
  ];
  if (S.special === 'loading') out.push(h('p', { class: 'muted' }, 'Reading the tickets.'));
  else if (S.special === 'unreadfirst') out.push(h('div', { class: 'nothingyet' }, h('h2', {}, 'ae couldn\'t read the tickets'), h('p', { class: 'muted' }, 'GitHub didn\'t answer. Nothing is lost: they\'re kept there.'), button('Try again', again, 'btn')));
  else if (!list.length) out.push(h('div', { class: 'nothingyet' }, h('h2', {}, 'No tickets yet'), h('p', { class: 'muted' }, 'Tell the lead what you want, and it writes them.'), button('Talk to the lead', () => talk(''), 'btn go', { 'data-f': 'emptytalk' })));
  else if (!shown.length) out.push(h('div', { class: 'nothingyet' }, h('p', { class: 'muted' }, `No ticket matches “${S.find.trim()}”, done and dropped included.`), button('Clear search', () => { S.find = ''; ui.focus = '.find'; draw(); }, 'underlined')));
  else {
    const open = list.filter((t) => !['done', 'dropped'].includes(t.status)), need = needsYou(S.project);
    out.push(
      !open.length && !S.find && h('p', { class: 'muted' }, 'All of it is done. Tell the lead what\'s next.'),
      !need && open.length > 0 && !S.find && h('p', { class: 'saidline' }, 'Nothing here needs you.'),
      groups());
  }
  return out.flat(9).filter(Boolean);
}
const drawList = () => document.querySelector('.scrolls')?.replaceChildren(...inList());
function again() { S.special = 'loading'; ui.focus = '.backhead h1'; draw(); setTimeout(() => { S.special = ''; tell('The tickets were read.'); draw(); }, 900); }
function banner() {
  if (down()) return h('div', { class: 'banner2' }, h('p', {}, h('b', {}, 'ae isn\'t running.'), ' This is how it was. Nothing can be started until it is.'));
  if (S.special === 'unread') return h('div', { class: 'banner2' }, h('p', {}, h('b', {}, 'GitHub didn\'t answer.'), ' This is how it was at 14:05.'), button('Try again', again, 'btn'));
  return null;
}
const backlog = () => [header(), banner(), h('div', { class: 'scrolls' }, inList())];

/* ---- the ticket beside ---- */
function openTicket(id) {
  if (S.receipt && S.receipt.id !== id) S.receipt = null;
  S.open = id; ui.focus = '.beside .tt'; draw();
}
function shut() {
  const had = S.open;
  S.open = '';
  if (S.view === 'backlog') ui.focus = `[data-row="${had}"]`;
  draw();
}
const link = (o) => h('button', { type: 'button', 'data-f': `to${o.id}`, onclick: () => openTicket(o.id) }, `${o.id} ${o.title}`);

function reading(t) {
  const group = groupOf(t), waits = t.waits.map(find1).filter(Boolean);
  const after = S.tickets[S.project].filter((o) => o.waits.includes(t.id) && o.status !== 'done');
  const spare = t.level !== 'risky';
  return h('div', { class: 'ticket' },
    h('h3', { class: 'tt', tabindex: '-1', 'data-f': `head${t.id}` }, t.title),
    h('p', { class: 'meta' }, [cap(t.type), `${cap(t.priority)} priority`, t.level === 'risky' && 'Risky work', t.status === 'done' ? `Done ${t.done}` : SAID[group], `Written ${t.made}`].filter(Boolean).join(' · ')),
    t.status === 'dropped' && h('p', {}, `Why it was dropped: ${t.why}`),
    group === 'progress' && h('div', { class: 'sixparts', role: 'img', 'aria-label': `Step ${t.part + 1} of 6, ${PARTS[t.part]}${t.stuck ? ', stuck' : ''}${spare ? '. The second review and the final fixes are for risky work only' : ''}` }, PARTS.map((name, i) => {
      const off = spare && (i === 3 || i === 4);
      return h('span', { class: off ? 'off' : i < t.part ? 'd' : i === t.part ? (t.stuck ? 's' : 'c') : '' }, h('i'), i === t.part && t.stuck ? `! ${name}` : name, off && h('small', {}, 'Risky only'));
    })),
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
  const why = down() && h('p', { class: 'bad', id: 'why' }, 'ae isn\'t running, so nothing can be started or answered.');
  if (why) its.prepend(why);
  if (S.receipt && S.receipt.id === t.id) its.prepend(receipt());
  return its;
}
function actions(t) {
  const state = S.asked[key(t.id)], group = groupOf(t), off = down();
  const talkBtn = () => button('Talk about it', () => talk(t.id), 'btn quiet', { 'data-f': 'talk' });
  if (state === 'asking') return h('div', { class: 'foot' },
    h('p', {}, h('span', { class: 'working', 'data-f': 'status', tabindex: '-1' }, turning(), 'Asking the lead to get it ready. Nothing has started.'), ' ', button('Cancel', () => { delete S.asked[key(t.id)]; ui.focus = '[data-f="start"]'; tell('Cancelled. Nothing was started.'); draw(); }, 'underlined')),
    h('div', { class: 'acts' }, button('Start it', null, 'btn go', { disabled: true, 'data-f': 'startoff' }), talkBtn()));
  if (state === 'asked') {
    const risky = t.level === 'risky';
    return h('div', { class: `foot asked${ui.settling ? ' settling' : ''}` }, h('h3', { class: 'q', tabindex: '-1', 'data-f': 'q' }, `Build “${t.title}”?`),
      h('dl', { class: 'who' }, h('dt', {}, 'Build and fix'), h('dd', {}, `Claude Code, ${risky ? 'Opus' : 'Sonnet'}. In a folder of its own.`), h('dt', {}, risky ? 'First review' : 'Review'), h('dd', {}, 'Codex, its usual model. Only reads.'), risky && [h('dt', {}, 'Second review'), h('dd', {}, 'Another new one, only if the first finds a way to do harm.')]),
      h('p', {}, risky ? `One review, as the ticket says that this is risky. A second only if the first finds a way to ${HARM}.` : 'One review, as the ticket says that this is everyday work.'),
      // "Not now" stands where "Start it" was, so a second press of that starts nothing.
      h('div', { class: 'acts' }, button('Not now', () => { delete S.asked[key(t.id)]; S.receipt = { id: t.id, said: 'Not now.', what: 'Nothing was started, and the ticket stays as it is.' }; ui.focus = '[data-f="receipt"]'; tell('Not now. Nothing was started.'); draw(); }, 'btn', { disabled: off }),
        talkBtn(), button('Approve and start building', () => { if (!ui.settling) approve(t); }, 'btn yes', { disabled: off })));
  }
  if (t.question && t.status === 'needs decision') return h('div', { class: 'foot asked' }, h('h3', { class: 'q', tabindex: '-1', 'data-f': 'q' }, t.question.title), h('p', {}, t.question.means), h('p', {}, h('b', {}, 'Recommended: '), t.question.why.replace('Recommended: ', '')),
    h('div', { class: 'acts' }, t.question.options.map((o, i) => button(o, () => answer(t, o), i === 0 ? 'btn yes' : 'btn', { disabled: off })), talkBtn()));
  if (t.status === 'needs decision') return h('div', { class: 'foot' }, h('p', {}, 'This needs a decision before it can be built.'), h('div', { class: 'acts' }, talkBtn()));
  if (group === 'progress') return h('div', { class: 'foot' }, h('div', { class: 'acts' }, button('Open its builder\'s chat', () => talk(t.id, true), 'btn'), talkBtn()));
  if (group === 'done' || group === 'dropped') return h('div', { class: 'foot' }, h('div', { class: 'acts' }, talkBtn()));
  if (t.lined) return h('div', { class: 'foot' }, h('p', {}, `It starts by itself in “${t.stream}”, as you agreed with that plan.`), h('div', { class: 'acts' }, talkBtn()));
  const blocked = waiting(t), soft = t.status !== 'ready';
  return h('div', { class: 'foot' },
    state === 'failed' && h('p', { class: 'bad', id: 'why' }, 'The lead couldn\'t be asked: Claude didn\'t answer. Nothing was started.'),
    blocked.length > 0 && h('p', { id: 'why' }, `It waits for ${blocked.map((o) => `${o.id} “${o.title}”`).join(' and ')}, which ${blocked.length === 1 ? 'isn\'t' : 'aren\'t'} done.`),
    h('div', { class: 'acts' },
      button(state === 'failed' ? 'Try again' : 'Start it', () => startIt(t), soft ? 'btn' : 'btn go', { disabled: off || blocked.length > 0, 'data-f': 'start', 'aria-describedby': off || blocked.length || state === 'failed' ? 'why' : null }),
      talkBtn()));
}
function startIt(t) {
  const k = key(t.id);
  S.asked[k] = 'asking'; S.receipt = null; ui.focus = '[data-f="status"]'; tell('Asking the lead. Nothing has started.'); draw();
  clearTimeout(timers[k]);
  timers[k] = setTimeout(() => {
    if (S.asked[k] !== 'asking') return;
    const fails = S.special === 'lead';
    S.asked[k] = fails ? 'failed' : 'asked';
    if (fails) S.special = '';
    tell(fails ? 'The lead couldn\'t be asked. Nothing was started.' : `Build “${t.title}”? It needs your yes.`);
    const here = S.open === t.id && key(S.open) === k;
    // For half a second the yes doesn't take a press, as on Now.
    if (here && !fails) { ui.settling = true; setTimeout(() => { ui.settling = false; draw(); }, 500); if (document.activeElement?.closest?.('.beside')) ui.focus = '.beside .q'; }
    draw();
  }, 1400);
}
function approve(t) {
  const before = { status: t.status, step: t.step, part: t.part };
  delete S.asked[key(t.id)];
  Object.assign(t, { status: 'in progress', step: 'Build', part: 0, about: 'just started' });
  S.receipt = { id: t.id, said: 'You approved it.', what: `“${t.title}” is being built.`, undo: { id: t.id, project: S.project, before, asked: 'asked' } };
  ui.focus = '[data-f="receipt"]'; tell(`You approved it. “${t.title}” is being built.`);
  draw();
}
function answer(t, choice) {
  const before = { status: t.status, comments: [...t.comments] };
  t.status = 'ready'; t.comments.push(`You chose “${choice}”.`);
  S.receipt = { id: t.id, said: `You chose “${choice}”.`, what: `“${t.title}” is ready.`, undo: { id: t.id, project: S.project, before } };
  ui.focus = '[data-f="receipt"]'; tell(`You chose “${choice}”.`);
  draw();
}
function undo() {
  const u = S.receipt.undo, t = S.tickets[u.project].find((o) => o.id === u.id);
  Object.assign(t, u.before); if (u.asked) S.asked[`${u.project}/${u.id}`] = u.asked;
  S.receipt = null; S.project = u.project; S.open = u.id; ui.focus = '.beside .tt'; tell('Undone.'); draw();
}

/* ---- the lead's chat, as far as this drawing needs it ---- */
const chatKey = () => `${S.project}${S.about.startsWith('builder:') ? S.about : ''}`;
function talk(id, builder) {
  if (S.view === 'backlog') S.listAt = narrow.matches ? scrollY : document.querySelector('.scrolls')?.scrollTop || 0;
  S.about = builder ? `builder:${id}` : id;
  S.view = 'chat';
  if (!id) S.open = '';
  const c = S.chat[chatKey()] = S.chat[chatKey()] || { said: [], draft: '', ref: '' };
  if (!builder) c.ref = id;
  ui.focus = '#chat textarea';
  draw();
  const box = $('chat').querySelector('textarea'); box.setSelectionRange(box.value.length, box.value.length);
  if (narrow.matches) scrollTo(0, 0);
}
function back() {
  S.view = 'backlog';
  ui.focus = S.open ? '.beside [data-f="talk"]' : '[data-f="talklead"]';
  draw();
}
function chat() {
  const c = S.chat[chatKey()], builder = S.about.startsWith('builder:');
  const t = builder && find1(S.about.slice(8)), ref = !builder && c.ref && find1(c.ref);
  const send = () => { const said = c.draft.trim(); if (!said || down()) return; c.said.push({ me: ref ? `About ticket ${ref.id}, “${ref.title}”: ${said}` : said }, { lead: 'Noted. In the real app the lead answers here.' }); c.draft = ''; c.ref = ''; ui.focus = '#chat textarea'; draw(); };
  const box = h('textarea', { 'aria-label': 'Message', 'data-f': 'box', placeholder: 'Say something', oninput: (e) => { c.draft = e.target.value; keep(); }, onkeydown: (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } } });
  box.value = c.draft;
  return [
    h('header', { class: 'chathead' }, h('button', { type: 'button', class: narrow.matches ? 'back' : 'underlined', 'data-f': 'back', 'aria-label': 'Back to the backlog', onclick: back }, narrow.matches ? '‹' : '‹ Backlog'), h('h1', {}, builder ? `Builder, ${t.title}` : `${S.project} lead`)),
    h('div', { class: 'talk' }, h('div', { class: 'column' },
      h('div', { class: 'reply' }, h('p', {}, builder ? `I'm working on “${t.title}”. ${t.stuck || `${t.step} is going on.`}` : 'The backlog is up to date. What shall we look at?')),
      c.said.map((one) => (one.me ? h('div', { class: 'me' }, one.me) : h('div', { class: 'reply' }, h('p', {}, one.lead)))))),
    h('div', { class: 'below' },
      down() && h('p', { class: 'saidline' }, 'ae isn\'t running. Your words are kept, and can be sent once it is.'),
      h('div', { class: 'box' },
        ref && h('p', { class: 'aboutline' }, h('span', {}, `About ${ref.id}, “${ref.title}”`), h('button', { type: 'button', 'data-f': 'noref', 'aria-label': 'Don\'t write about this ticket', onclick: () => { c.ref = ''; ui.focus = '#chat textarea'; draw(); } }, '×')),
        box, h('div', { class: 'to' }, h('span', {}, `To the ${builder ? 'builder' : 'lead'} of ${S.project}`), h('button', { type: 'button', class: 'send', 'aria-label': 'Send', disabled: down(), onclick: send }, '↑')))),
  ];
}

/* ---- the frame: the list on the left, the phone's bar and sheets ---- */
function goProject(p) { S.project = p; S.view = 'backlog'; S.open = ''; S.find = ''; S.receipt = null; S.listAt = 0; S.special = down() ? S.special : ''; ui.picking = ui.more = false; ui.menu = ''; ui.focus = narrow.matches ? '[data-f="pick"]' : `[data-f="p${p}"]`; draw(); }
const stub = (said) => () => { ui.more = false; ui.menu = ''; ui.note = `${said} isn't part of this drawing.`; tell(ui.note); draw(); clearTimeout(timers.note); timers.note = setTimeout(() => { ui.note = ''; draw(); }, 2000); };
const dot = (p) => needsYou(p) && h('span', { class: 'needsdot', role: 'img', 'aria-label': 'needs you' });
function side() {
  return [h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, h('li', {}, h('button', { type: 'button', class: 'row new' }, icon('plus'), h('span', { class: 'name' }, 'New'))), h('li', {}, h('button', { type: 'button', class: 'row gonow', 'data-f': 'now', onclick: stub('Now') }, h('span', { class: 'name' }, 'Now'), h('span', { class: 'tail' }, '2')))),
    PROJECTS.map((p) => h('section', {}, h('div', { class: 'headed' }, h('h3', {}, h('button', { type: 'button', class: 'pname', 'data-f': `p${p}`, title: `${p}: its backlog`, onclick: () => goProject(p) }, p, dot(p))),
      h('button', { type: 'button', class: 'dots', 'data-f': `menu${p}`, title: `${p} menu`, 'aria-expanded': String(ui.menu === p), onclick: () => { ui.menu = ui.menu === p ? '' : p; draw(); } }, icon('more'), unseen(`${p} menu`))),
    ui.menu === p && h('ul', { class: 'menu' }, [['New stream', stub('New stream')], ['Settings', stub('Settings')], ['Backlog', () => goProject(p)]].map(([w, run]) => h('li', {}, h('button', { type: 'button', class: 'row', onclick: run }, w)))),
    h('ul', {},
      S.project === p && h('li', {}, h('button', { type: 'button', class: 'row on', 'data-f': 'sideback', 'aria-current': 'page', onclick: () => goProject(p) }, h('span', { class: 'name' }, 'Backlog'))),
      p === 'harbor-shop' && ['Faster checkout', 'Returns'].map((s) => h('li', {}, h('button', { type: 'button', class: 'row', onclick: stub('A stream\'s chat') }, h('span', { class: 'name' }, s))))))),
    h('div', { class: 'foot' }, h('ul', {}, h('li', {}, h('button', { type: 'button', class: 'row', onclick: stub('Settings') }, h('span', { class: 'name' }, 'Settings')))), h('div', { class: 'allwork' }, h('button', { type: 'button', class: 'underlined', onclick: stub('Pause all work') }, 'Pause all work'), h('button', { type: 'button', class: 'underlined', onclick: stub('Stop all work') }, 'Stop all work')))];
}
function tabs() {
  const tab = (label, ico, on, run, more = {}) => h('button', { type: 'button', class: on ? 'on' : '', 'data-f': `tab${label}`, onclick: run, 'aria-current': on && label === 'Backlog' ? 'page' : null, ...more }, icon(ico), h('span', {}, label));
  return [h('div', { class: 'bar' }, tab('Now', 'now', false, stub('Now')), tab('Chats', 'chats', false, stub('Chats')), tab('Backlog', 'backlog', !ui.more, () => { ui.more = false; S.view = 'backlog'; S.open = ''; draw(); }), tab('More', 'more', ui.more, () => { ui.more = !ui.more; ui.focus = ui.more ? '.sheet button' : ''; draw(); }, { 'aria-expanded': String(ui.more) })),
    h('button', { type: 'button', class: 'fab', onclick: stub('New') }, icon('plus'), unseen('New'))];
}
function shutSheet() { ui.focus = ui.picking ? '[data-f="pick"]' : '[data-f="tabMore"]'; ui.more = ui.picking = false; draw(); }
function sheet() {
  const scrim = () => h('button', { type: 'button', class: 'scrim', onclick: shutSheet }, unseen('Close'));
  const box = (name, cls, ...inside) => [scrim(), h('div', { class: `sheet ${cls}`, role: 'dialog', 'aria-modal': 'true', 'aria-label': name }, inside)];
  if (ui.picking) return box('Which project', 'projects', PROJECTS.map((p) => h('button', { type: 'button', class: `row${p === S.project ? ' on' : ''}`, 'data-f': `pp${p}`, 'aria-current': p === S.project ? 'true' : null, onclick: () => goProject(p) }, h('span', { class: 'name' }, p), dot(p))));
  if (ui.more) return box('More', '', ['Decided without you', 'New project', 'Settings'].map((w) => button(w, stub(w), '')));
  return [];
}

let drawn = '';
function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart;
  const old = document.querySelector('.scrolls'), scroll = old ? old.scrollTop : S.listAt, read = document.querySelector('.beside .read')?.scrollTop || 0;
  const came = !old;
  document.body.dataset.view = S.view;
  const t = S.open && !['empty', 'loading', 'unreadfirst'].includes(S.special) && !(S.view === 'chat' && (narrow.matches || S.about.startsWith('builder:'))) && find1(S.open);
  document.body.classList.toggle('opened', Boolean(t));
  $('side').replaceChildren(...side().flat(9).filter(Boolean));
  $('main').replaceChildren(...(S.view === 'backlog' ? backlog() : []).flat(9).filter(Boolean));
  $('chat').replaceChildren(...(S.view === 'chat' ? chat() : []).flat(9).filter(Boolean));
  $('beside').replaceChildren(...(t ? [
    h('header', {}, h('button', { type: 'button', class: 'back', 'data-f': 'panelback', 'aria-label': 'Back to the backlog', onclick: shut }, '‹'), h('h2', {}, `${S.project}, ticket ${t.id}`), h('button', { type: 'button', class: 'underlined shut', 'data-f': 'shut', onclick: shut }, 'Close')),
    h('div', { class: 'read', 'data-id': t.id }, reading(t)),
    // Beside the chat it's there to be read, and the chat is what's done with it.
    S.view === 'backlog' && foot(t)] : []).filter(Boolean));
  $('tabs').replaceChildren(...tabs());
  $('more').replaceChildren(...sheet());
  const modal = ui.more || ui.picking;
  $('main').inert = $('side').inert = modal || (Boolean(t) && narrow.matches);
  $('tabs').inert = $('beside').inert = modal;
  const pane = document.querySelector('.scrolls');
  if (pane) { pane.scrollTop = scroll; if (came && narrow.matches && !t) scrollTo(0, S.listAt); }
  const r = document.querySelector('.beside .read'); if (r && drawn === S.open) r.scrollTop = read;
  // The open one's row stays in sight, also when it moved to another group.
  if (t && !narrow.matches && pane) document.querySelector(`[data-row="${t.id}"]`)?.scrollIntoView({ block: 'nearest' });
  drawn = S.open;
  const want = ui.focus; ui.focus = '';
  const same = f && [...document.querySelectorAll('[data-f]')].find((one) => one.getAttribute('data-f') === f && !one.disabled && !one.closest('[inert]'));
  const target = (want && document.querySelector(want)) || same;
  if (target) {
    target.focus({ preventScroll: true });
    // Back at the list, the row is in sight also if it moved to another group while the ticket was open.
    if (want && target.matches('[data-row]')) target.scrollIntoView({ block: 'nearest' });
    if (target === same && sel != null && target.setSelectionRange) target.setSelectionRange(sel, sel);
  } else if (f) {
    // What had the focus is gone: it goes to the heading of what's in front.
    (document.querySelector('.beside .q') || document.querySelector('.beside .tt') || document.querySelector('.backhead h1'))?.focus({ preventScroll: true });
  }
  keep();
  history_();
}

/* ---- the browser's Back closes the ticket or the chat ---- */
const layers = () => (S.view === 'chat' ? 1 : 0) + (S.open ? 1 : 0);
let pushed = history.state?.depth || 0;
function history_() {
  const want = layers();
  while (pushed < want) history.pushState({ depth: ++pushed }, '');
  if (pushed > want) { const by = want - pushed; pushed = want; history.go(by); }
}
addEventListener('popstate', (e) => {
  pushed = e.state?.depth || 0;
  if (pushed >= layers()) return;
  if (S.view === 'chat') { S.view = 'backlog'; ui.focus = S.open ? '.beside [data-f="talk"]' : '[data-f="talklead"]'; }
  if (pushed < layers() && S.open) { ui.focus = `[data-row="${S.open}"]`; S.open = ''; }
  draw();
});

/* ---- the states ---- */
function begin(id) {
  document.activeElement?.blur?.();
  S = fresh(); ui.more = ui.picking = false; ui.menu = ui.note = ''; ui.settling = false; drawn = '';
  document.querySelector('.scrolls')?.remove();
  if (id === 'question') S.open = '61';
  if (id === 'progress') S.open = '52';
  if (id === 'blocked') S.open = '72';
  if (id === 'undecided') S.open = '58';
  if (id === 'risky') { S.open = '65'; S.asked['harbor-shop/65'] = 'asked'; }
  if (id === 'closed') { S.folded = { ...FOLDED, needs: true, progress: true, ready: true, idea: true, done: false, dropped: false }; }
  if (id === 'lead') { S.open = '70'; S.asked['harbor-shop/70'] = 'failed'; S.special = 'lead'; }
  if (id === 'quiet') S.tickets['harbor-shop'] = S.tickets['harbor-shop'].filter((t) => t.status !== 'needs decision');
  if (id === 'done') S.tickets['harbor-shop'] = S.tickets['harbor-shop'].filter((t) => t.status === 'done' || t.status === 'dropped');
  if (['empty', 'loading', 'unread', 'unreadfirst', 'down'].includes(id)) S.special = id;
  if (id === 'down') S.open = '70';
  if (id === 'nomatch') S.find = 'invoices';
  if (id === 'switch') S.project = 'tide-tables';
  if (id === 'talk') { S.open = '70'; draw(); talk('70'); return; }
  draw();
}
let forced = '';
addEventListener('message', (e) => {
  if (e.data?.look) begin(e.data.look === 'again' ? 'normal' : e.data.look);
  if (e.data?.mode) { forced = e.data.mode; document.documentElement.dataset.mode = forced; }
});
addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'Escape') { if (ui.more || ui.picking) shutSheet(); else if (ui.menu) { const p = ui.menu; ui.menu = ''; ui.focus = `[data-f="menu${p}"]`; draw(); } else if (S.view === 'chat') back(); else if (S.open) shut(); return; }
  if (S.view !== 'backlog' || ui.more || ui.picking || /^(TEXTAREA|SELECT|INPUT)$/.test(e.target.tagName)) return;
  // Only from the list or the page itself, and from an open ticket for J and K. Arrows there scroll what's read.
  const onList = e.target === document.body || e.target.matches?.('[data-row]');
  const inTicket = Boolean(e.target.closest?.('.beside'));
  if (e.key === '/' && (onList || inTicket)) { const box = document.querySelector('.find'); if (box && !box.closest('[inert]')) { e.preventDefault(); box.focus(); } return; }
  const step = (onList ? { ArrowDown: 1, j: 1, ArrowUp: -1, k: -1 } : inTicket ? { j: 1, k: -1 } : {})[e.key];
  if (!step) return;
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
