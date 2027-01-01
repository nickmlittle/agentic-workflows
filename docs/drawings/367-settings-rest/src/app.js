'use strict';
const KEEP = 'ae-367-v2';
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
const ICONS = { plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01', more: 'M5 12h.01M12 12h.01M19 12h.01' };
const icon = (name) => svg('svg', { class: 'ico', viewBox: '0 0 24 24', 'aria-hidden': 'true' }, svg('path', { d: ICONS[name] }));
const chev = (open) => svg('svg', { class: 'chev', viewBox: '0 0 12 12', 'aria-hidden': 'true' }, svg('path', { d: open ? 'M3 7.5L6 4.5l3 3' : 'M3 4.5L6 7.5l3-3' }));
const button = (words, onclick, cls = 'btn', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const unseen = (words) => h('span', { class: 'unseen' }, words);
const tell = (words) => { $('tell').textContent = ''; $('tell').textContent = words; };
const code = (words) => h('code', {}, words);
const hint = (...words) => h('p', { class: 'hint' }, words);
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);
const mine = (words = 'not saved') => h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), words);

/* The states that can be looked at, for index.html. [id, name, what to try] */
const CASES = [
  ['normal', '1. Work is on, with a screen', 'Under "How it\'s set up", press Change beside Checked with, type, and Save.'],
  ['more', '2. More settings, opened', 'harbor-shop: the app is from your yes, so only walkthrough pictures and terminal settings are here.'],
  ['change', '3. Changing a value where it is', 'Type another command, then Save.'],
  ['unsaved', '4. Changed, not saved', 'Save, or Put it back.'],
  ['saving', '5. Saving', ''],
  ['saved', '6. Saved, while work is on', 'It says what counts only after work is switched off and on.'],
  ['partly', '7. Partly saved: one project was wrong', 'tide-tables: give the repo as owner/name.'],
  ['wrong', '8. Couldn\'t be saved: wrong values', 'recipe-box. Put them right and Save.'],
  ['ask', '9. ae asks first: a new repo for tickets', 'Yes, and save, or No, go back.'],
  ['leave', '9. ae asks first: work may leave this laptop', 'harbor-shop, from stays here to GitHub.'],
  ['held', '9. Tickets can\'t move: work goes by them', 'harbor-shop.'],
  ['noscreen', '10. A project with no screen yet', 'The app\'s four settings are in More settings and count at once.'],
  ['never', '11. Never set up (empty)', 'Everything is in More settings.'],
  ['wasoff', '12. Work switched off', 'Every line can be changed: no yes counts now.'],
  ['noanswers', '13. No answers yet', 'Use them as they are.'],
  ['elsewhere', 'State: changed elsewhere meanwhile', 'Read them again.'],
  ['failed', 'State: ae couldn\'t save', 'Press Save again.'],
  ['down', 'State: ae isn\'t running', 'What you typed stays.'],
  ['loading', 'State: still looking', ''],
  ['nofolder', 'State: a project with no folder', 'Nothing to set.'],
  ['tools', '14. AI tools: Permissions', 'Open "Only for agents in a terminal", and change it.'],
];
/* end of cases */

const NAMES = { check_command: 'Checked with', main: 'Main branch', tickets: 'Its tickets', tickets_repo: 'The repo for its tickets', stays: 'Its work',
  page_command: 'Starts the app', page_address: 'Answers at', page_files: 'The browser gets', page_setup: 'Fetches what it needs',
  page_data: 'Which files are your data', page_listen: 'How its command takes the address and port', install_dependencies: 'Install dependencies', copy_env_files: 'Copy .env files', lead_may_merge_small_fixes: 'The lead merges small fixes', permissions: 'Claude Code: permissions' };
const HINTS = {
  main: ['Finished work goes there.'],
  check_command: ['Such as its tests. Saving it runs nothing. ae uses it only when work is switched on and the lead names no check.'],
  tickets_repo: ['As owner/name. Saving tries it, and asks you before agents use it.'],
  page_command: ['It starts the page, so agents can see and click it. It runs in a shut container that has Python, Node and git, with a copy of the files that you name below. Saving it runs nothing.', 'python3 demo.py'],
  page_address: ['On the laptop itself, with its port.', 'http://127.0.0.1:8000/'],
  page_files: ['Files and folders in the project, with a comma between them, data too. What you name goes in also where git doesn\'t track it, and nothing else of the project does. Files that usually hold secrets stay out.', 'demo.py, web, fixtures'],
  page_setup: [['Only if its page needs packages. It runs when you type ', code('ae screens set-up'), ', or when you say yes to a lead, with the internet, over what\'s committed in its main folder. What it puts in node_modules, .venv or the system is there for the page later.'], 'npm ci'],
  page_data: ['Only for a walkthrough\'s pictures. Files and folders, with a comma between them. ae pictures the page on a copy of them, so nothing real changes. Without Docker, the command also has to start the page without them, with made-up data.', 'data'],
  page_listen: ['Only for a walkthrough\'s pictures on a Mac without Docker. Options added to the command that starts its page, or settings such as PORT={port}, that make it listen on that address only.', '--host {address} --port {port}'],
};
const APP = ['page_command', 'page_address', 'page_files', 'page_setup'];
const AT_ONCE = ['tickets', 'tickets_repo', ...APP];
const PICTURES = ['page_listen', 'page_data'];
const FIXED = ['stays', 'main', 'check_command'];
const LEAVE = { head: 'Let its work go to GitHub?', rest: 'Its branches are then pushed, and pull requests are opened. What has been pushed can\'t be taken back.' };
const askTickets = (repo) => ({ head: `May AI tools read and write issues in ${repo}?`, rest: `${repo} is public, so anyone can read its tickets, and usually add their own and comment, which agents will read too. A private repo, or files, would keep them private.` });
const PROJECTS = ['harbor-shop', 'tide-tables', 'recipe-box'];
const BLANK = { stays: 'yes', main: 'main', tickets: 'files', tickets_repo: '', check_command: '', page_command: '', page_address: '', page_files: '', page_setup: '', page_listen: '', page_data: '', install_dependencies: 'yes', copy_env_files: 'no', lead_may_merge_small_fixes: 'no' };
const fresh = () => ({
  view: 'settings', asis: '', offAsk: false, tab: 'projects', project: 'harbor-shop', open: {}, editing: '', edits: {}, wrong: {}, saved: null, asking: null, state: '',
  values: {
    'harbor-shop': { ...BLANK, check_command: 'python3 check.py', page_command: 'python3 demo.py', page_address: 'http://127.0.0.1:8000/', page_files: 'demo.py, web, fixtures', page_setup: 'npm ci' },
    'tide-tables': { ...BLANK, stays: 'no', tickets: 'github', tickets_repo: 'someone/tide-tables', check_command: 'npm test' },
    'recipe-box': { ...BLANK },
    laptop: { permissions: 'ask' },
  },
  /* The owner's yes to how each is run. `on` is whether it counts now. */
  yes: {
    'harbor-shop': { on: true, lands: 'laptop', into: 'main', setup: 'npm ci', checks: 'python3 check.py', app: true, page_command: 'python3 demo.py', page_address: 'http://127.0.0.1:8000/', page_files: 'demo.py, web, fixtures', page_setup: 'npm ci' },
    'tide-tables': { on: true, lands: 'github', into: 'main', setup: 'npm ci', checks: 'npm test', app: false },
  },
  answered: { 'harbor-shop': true, 'tide-tables': true, 'recipe-box': true },
});
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept, state: ['saving', 'loading'].includes(kept.state) ? '' : kept.state }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
const ui = { focus: '', menu: false, note: '', back: '', list: false };

const down = () => S.state === 'down';
const yesOf = (p) => S.yes[p];
const onIn = (p) => (yesOf(p)?.on ? yesOf(p) : null);
const appByYes = (p) => Boolean(onIn(p)?.app);
const value = (p, f) => S.edits[p]?.[f] ?? S.values[p][f];
const edited = (p, f) => S.edits[p]?.[f] != null;
function change(p, f, v) {
  const all = { ...S.edits[p], [f]: v };
  if (v === S.values[p][f]) delete all[f];
  if (f === 'stays' && v === 'yes') delete all.lead_may_merge_small_fixes;
  if (f === 'tickets') { if (v === 'files') delete all.tickets_repo; else if (!(all.tickets_repo ?? S.values[p].tickets_repo)) all.tickets_repo = `someone/${p}`; }
  if (Object.keys(all).length) S.edits[p] = all; else delete S.edits[p];
  if (S.wrong[p]) delete S.wrong[p][f];
  S.saved = null; S.asking = null; if (!down()) S.state = '';
  draw();
}

/* ---- saving ---- */
const HELD = 'There\'s work that goes by its tickets: Gift notes on an order. Change this once that\'s done or dropped.';
const WRONG = 'fieldset[aria-invalid="true"] input:checked, input[aria-invalid="true"], select[aria-invalid="true"]';
const inWords = (p, f, v) => (f === 'stays' ? (v === 'yes' ? 'stays on this laptop' : 'goes to GitHub') : f === 'tickets' ? (v === 'github' ? 'GitHub Issues' : 'files on this laptop') : f === 'permissions' ? (v === 'auto' ? 'auto' : 'ask me') : ['install_dependencies', 'copy_env_files', 'lead_may_merge_small_fixes'].includes(f) ? v : v || 'none');
const line = (p, f, was, now) => ({ p, f, what: `${p === 'laptop' ? '' : `${p}: `}${NAMES[f]}`, was: inWords(p, f, was), now: inWords(p, f, now), shuts: f === 'stays' && now === 'yes', stops: f === 'stays' && now === 'yes' && onIn(p)?.lands === 'github', later: p !== 'laptop' && onIn(p) && FIXED.includes(f) && !(f === 'stays' && now === 'yes') ? p : '' });
const pending = () => Object.entries(S.edits).flatMap(([p, all]) => Object.entries(all).map(([f, v]) => line(p, f, S.values[p][f], v)));
function problem(f, v) {
  if (f === 'page_address' && v && !/^http:\/\/(127\.0\.0\.1|localhost):\d{1,5}(\/.*)?$/.test(v)) return 'Give an address on this laptop with its port, such as http://127.0.0.1:8000/';
  if (['page_files', 'page_data'].includes(f) && v.split(',').map((one) => one.trim().replace(/\/+$/, '')).filter(Boolean).some((one) => one.includes('\\') || one.split('/').some((part) => ['', '.', '..'].includes(part)))) return 'Name files and folders inside the project, with a comma between them, such as demo.py, web';
  if (f === 'page_listen' && v && !v.includes('{port}')) return 'Give it on one line, with {port} where the port goes.';
  if (f === 'tickets_repo' && !/^[\w.-]+\/[\w.-]+$/.test(v)) return 'Give it as owner/name, such as someone/shop.';
  return '';
}
function save(agreed = []) {
  if (down()) return;
  if (S.state === 'failing') { S.state = ''; }
  S.state = 'saving'; S.asking = null; S.wrong = {}; draw();
  setTimeout(() => {
    if (S.state !== 'saving') return;
    S.state = '';
    const done = agreed.length && S.saved ? [...S.saved] : [];
    for (const [p, all] of Object.entries(S.edits)) {
      const bad = Object.fromEntries(Object.entries(all).map(([f, v]) => [f, problem(f, v.trim?.() ?? v)]).filter(([, why]) => why));
      if (p === 'harbor-shop' && all.tickets) bad.tickets = HELD;
      if (Object.keys(bad).length) { S.wrong[p] = bad; continue; }
      const asks = p === 'laptop' ? [] : [all.stays === 'no' && LEAVE, (all.tickets_repo || all.tickets === 'github') && askTickets(all.tickets_repo ?? S.values[p].tickets_repo)].filter(Boolean);
      const ask = asks.find((one) => !agreed.includes(one.head));
      if (ask) { S.asking = { p, ...ask, agreed }; break; }
      for (const [f, v] of Object.entries(all)) { done.push(line(p, f, S.values[p][f], v)); S.values[p][f] = v; }
      delete S.edits[p];
      if (p !== 'laptop') S.answered[p] = true;
    }
    S.saved = done.length ? done : null;
    if (S.asis && !S.asking && !S.wrong[S.asis]) { S.answered[S.asis] = true; if (!done.some((one) => one.p === S.asis)) done.push(asItIs(S.asis)); S.asis = ''; S.saved = done; }
    const first = Object.keys(S.wrong)[0];
    if (first) { S.project = first === 'laptop' ? S.project : first; S.tab = first === 'laptop' ? 'tools' : 'projects'; const f = Object.keys(S.wrong[first])[0]; reveal(first, f); ui.focus = WRONG; }
    else { S.editing = ''; ui.focus = S.asking ? '.ask2 h3' : ui.back ? `[data-f="${ui.back}"], [data-f="change${ui.back}"]` : '.sethead h1'; ui.back = ''; }
    tell(S.saved ? `Saved. ${S.saved.map((one) => one.what).join('. ')}.` : first ? 'Not saved.' : '');
    draw();
  }, 500);
}
function whenItCounts(list) {
  const now = list.filter((one) => AT_ONCE.includes(one.f)), later = [...new Set(list.filter((one) => one.later && one.f !== 'check_command').map((one) => one.later))];
  const said = [list.some((one) => one.shuts) && 'Staying on this laptop counts at once: ae pushes nothing.',
    list.some((one) => one.stops) && 'Work already agreed to go to GitHub isn\'t pushed or merged.',
    now.length > 0 && `This counts at once, also for what's open: ${now.map((one) => one.what).join('; ')}.`,
    later.length > 0 && `Work is on in ${later.join(' and ')}: how it's done there counts once you switch work off and on again.`,
    list.some((one) => one.f === 'check_command') && 'The check command is used only when work is next switched on, if the lead names none.',
    list.some((one) => PICTURES.includes(one.f)) && 'Walkthrough settings are used the next time ae takes pictures.'].filter(Boolean);
  if (list.some((one) => one.f && one.f !== 'check_command' && !one.later && !one.shuts && !AT_ONCE.includes(one.f) && !PICTURES.includes(one.f))) said.push(`${said.length ? 'The rest' : 'It'} counts for what starts from now on.`);
  return said.join(' ');
}
const lines = (list) => h('ul', { class: 'changes' }, list.map((one) => h('li', {}, one.what, one.now && [': ', h('span', { class: 'muted' }, one.was), ' → ', h('b', {}, one.now)])));
/* A phone's bar keeps a long list folded, so that the form stays in sight. */
const listed = (list) => (narrow.matches && list.length > 1 ? h('details', { open: ui.list, ontoggle: (e) => { ui.list = e.target.open; } }, h('summary', {}, `${list.length} changes`), lines(list)) : lines(list));
const asItIs = (p) => ({ what: `${p}: the answers as they are` });
function goBack() { S.asking = null; ui.focus = '[data-f="Save"]'; draw(); }
function saveBar() {
  const wide = S.tab === 'projects' ? ' wide' : '';
  if (S.asking) return h('div', { class: 'savebar ask2', role: 'group', 'aria-label': S.asking.head }, h('div', { class: `in${wide}` }, h('h3', { tabindex: '-1' }, `${S.asking.p}: ${S.asking.head}`), h('p', {}, S.asking.rest),
    S.saved && h('div', { class: 'said' }, h('p', { class: 'muted' }, 'Already saved:'), listed(S.saved)),
    pending().length > 0 && h('div', { class: 'said' }, h('p', { class: 'muted' }, 'Yes saves:'), listed(pending())),
    h('div', { class: 'acts' }, button('Yes, and save', () => save([...S.asking.agreed, S.asking.head]), 'btn yes', { disabled: down() }), button('No, go back', goBack))));
  const list = pending(), faults = Object.values(S.wrong).reduce((sum, one) => sum + Object.keys(one).length, 0), how = S.state;
  const held = Object.keys(S.wrong).filter((p) => S.wrong[p].tickets);
  if (!list.length && !S.asis && !S.saved && !['elsewhere', 'down'].includes(how)) return null;
  const close = () => button('Close', () => { S.saved = null; ui.focus = '.sethead h1'; draw(); }, 'linky close');
  return h('div', { class: 'savebar' }, h('div', { class: `in${wide}` }, h('div', { class: 'said' },
    S.saved && h('div', { class: 'part' }, h('p', {}, h('b', {}, 'Saved. '), whenItCounts(S.saved), close()), listed(S.saved)),
    (list.length > 0 || S.asis || ['elsewhere', 'down'].includes(how)) && h('div', { class: 'part' },
      how === 'down' && h('p', { class: 'bad', role: 'alert' }, 'ae isn\'t running. What you changed stays here, and can be saved once it\'s back.'),
      how === 'failed' && h('p', { class: 'bad', role: 'alert' }, 'Not saved. harbor-shop: ae couldn\'t write its settings file. Look at the disk, then save again.'),
      how === 'elsewhere' && h('p', { class: 'bad', role: 'alert' }, `${S.project}: These settings were changed elsewhere since this page read them, so nothing was saved. `, button('Read them again', () => { S.state = ''; tell('Read again. What you changed is still here.'); draw(); }, 'underlined')),
      faults > 0 && h('p', { class: 'bad' }, held.length ? `Not saved. ${held.join(' and ')}: its tickets can't move yet. Why is under “Its tickets”.` : 'Not saved. Put right what\'s marked, and save again.'),
      list.length > 0 && [h('p', { class: 'muted' }, 'Not saved yet:'), listed(list)],
      !list.length && S.asis && h('p', { class: 'muted' }, `Not saved yet: ${asItIs(S.asis).what}.`))),
  (list.length > 0 || S.asis) && h('div', { class: 'acts' }, button('Put it back', () => { S.asis = ''; S.edits = {}; S.wrong = {}; S.saved = null; S.asking = null; S.editing = ''; if (!down()) S.state = ''; ui.focus = '.sethead h1'; draw(); }, 'btn quiet', { disabled: how === 'saving' }),
    button(how === 'saving' ? 'Saving...' : 'Save', () => save(), 'btn go', { disabled: how === 'saving' || down() || how === 'elsewhere', 'data-f': 'Save' }))));
}

/* ---- controls ---- */
const hinted = (p, f, ...words) => h('p', { class: 'hint', id: `hint-${p}-${f}` }, words);
const describes = (p, f) => [`hint-${p}-${f}`, S.wrong[p]?.[f] && `why-${p}-${f}`].filter(Boolean).join(' ');
const why = (p, f) => S.wrong[p]?.[f] && h('p', { class: 'wrongly', role: 'alert', id: `why-${p}-${f}` }, S.wrong[p][f]);
const faulty = (p, f) => ({ 'aria-invalid': S.wrong[p]?.[f] ? 'true' : null, 'aria-describedby': S.wrong[p]?.[f] ? `why-${p}-${f}` : null });
/* The box for a value. What's typed in is kept at each letter, without drawing the form again. */
function box(p, f, more = {}) {
  const el = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': `${p}-${f}`, placeholder: HINTS[f]?.[1], ...faulty(p, f), 'aria-describedby': describes(p, f), ...more });
  el.value = value(p, f);
  el.oninput = () => {
    const v = el.value;
    if (v === S.values[p][f]) { delete S.edits[p]?.[f]; if (S.edits[p] && !Object.keys(S.edits[p]).length) delete S.edits[p]; } else S.edits[p] = { ...S.edits[p], [f]: v };
    if (S.wrong[p]) delete S.wrong[p][f];
    S.saved = null; S.asking = null; if (!down()) S.state = '';
    $('setbar').replaceChildren(...[saveBar()].filter(Boolean)); keep();
  };
  el.onkeydown = (e) => { if (e.key === 'Enter' && !down()) { ui.back = `${p}-${f}`; save(); } };
  return el;
}
const text = (p, f) => h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES[f], edited(p, f) && mine()), box(p, f)), why(p, f), hinted(p, f, HINTS[f][0]));
function choose(name, options, now, pick, legend, ...about) {
  return h('fieldset', { class: 'set', 'aria-describedby': about.some(Boolean) ? `hint-${name}` : null }, h('legend', { class: 'name' }, legend),
    h('div', { class: 'few' }, options.map(([v, words]) => h('label', {}, h('input', { type: 'radio', name, value: v, checked: v === now, 'data-f': `${name}${v}`, onchange: () => pick(v) }), h('span', {}, words)))),
    about.filter(Boolean).length > 0 && h('div', { class: 'hint', id: `hint-${name}` }, about.filter(Boolean).map((one) => h('p', {}, one))));
}
function tick(p, f, label, about, off) {
  const on = value(p, f) === 'yes' && !off;
  return h('div', { class: 'set' }, h('label', { class: `tick${off ? ' off' : ''}` }, h('input', { type: 'checkbox', checked: on, disabled: off, 'data-f': `${p}-${f}`, 'aria-describedby': about ? `hint-${p}-${f}` : null, onchange: () => change(p, f, on ? 'no' : 'yes') }), h('span', {}, label, edited(p, f) && mine(), about && h('small', { id: `hint-${p}-${f}` }, about))));
}
function selectMain(p) {
  const el = h('select', { 'data-f': `${p}-main`, 'aria-label': NAMES.main, 'aria-describedby': describes(p, 'main'), onchange: () => change(p, 'main', el.value) }, ['main', 'next', 'release'].map((one) => h('option', { value: one }, one)));
  el.value = value(p, 'main');
  return el;
}

/* ---- how it's set up: what's on the screen already is changed where it is ---- */
/* `running` is what ae goes by now. A saved value that differs from it is shown under it, so that it isn't lost. */
function row(p, f, term, running, more) {
  if (S.state === 'nofolder') return fixed(term, running ?? S.values[p][f], more);
  const key = `${p}-${f}`, open = S.editing === key || Boolean(S.wrong[p]?.[f]) || edited(p, f);
  const saved = S.values[p][f], differs = running != null && saved !== running && (saved || f === 'check_command') && FIXED.includes(f);
  const next = differs && (f === 'check_command'
    ? h('small', { class: 'next' }, 'Saved here: ', saved ? code(saved) : 'nothing', '. Used when work is next switched on, if the lead names no check. To change it now, have the lead look again.')
    : h('small', { class: 'next' }, 'Saved for next time: ', code(saved), '. It counts once you switch work off and on again, unless the lead names another.'));
  const shown = running ?? saved;
  if (open) {
    return [h('dt', {}, term), h('dd', {}, h('div', { class: 'edit' },
      running != null && shown !== value(p, f) && h('small', {}, 'Now: ', shown ? code(shown) : 'nothing'),
      f === 'main' ? selectMain(p) : box(p, f, { 'aria-label': NAMES[f] }),
      why(p, f), hinted(p, f, HINTS[f][0]), edited(p, f) && mine(),
      button('Cancel', () => { delete S.edits[p]?.[f]; if (S.edits[p] && !Object.keys(S.edits[p]).length) delete S.edits[p]; if (S.wrong[p]) delete S.wrong[p][f]; S.editing = ''; S.saved = null; ui.focus = `[data-f="change${key}"]`; draw(); }, 'linky', { 'data-f': `cancel${key}` })))];
  }
  return [h('dt', {}, term), h('dd', {}, h('div', { class: 'val' }, shown ? code(shown) : h('span', {}, 'Nothing'),
    button('Change', () => { S.editing = key; ui.focus = `[data-f="${key}"]`; draw(); }, 'linky', { 'data-f': `change${key}`, 'aria-label': `Change: ${NAMES[f]}` })), more, next)];
}
const fixed = (term, words, more) => [h('dt', {}, term), h('dd', {}, words ? code(words) : h('span', {}, 'Nothing'), more)];
function howSetUp(p) {
  const yes = yesOf(p);
  const again = () => h('div', {}, button('Have the lead look again', stub('Looking again'), 'btn', { disabled: down() }));
  if (!yes) return section('setup', 'How it\'s set up', h('p', {}, 'Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once.'),
    h('div', {}, button('Set it up now', stub('Setting it up'), 'btn', { disabled: down() })));
  const on = yes.on, stays = value(p, 'stays') === 'yes';
  return section('setup', 'How it\'s set up',
    hint(on ? 'Work is on: ae goes by what you said yes to.' : 'Work is off, so no yes counts. Lines with Change are what\'s saved here, and the others are from your last yes.'),
    h('dl', { class: 'found' },
      stays ? row(p, 'main', 'Main branch', on ? yes.into : null) : fixed('Main branch', yes.into),
      yes.setup && fixed('Gets a copy ready', yes.setup),
      row(p, 'check_command', 'Checked with', on ? yes.checks : null, on && h('small', {}, 'Passed')),
      yes.app ? (on
        ? [fixed('Starts the app', yes.page_command), fixed('Answers at', yes.page_address), fixed('The browser gets', yes.page_files), fixed('Fetches what it needs', yes.page_setup, h('small', {}, 'These four are what you said yes to. To change them, tell the lead.'))]
        : [row(p, 'page_command', 'Starts the app', null), row(p, 'page_address', 'Answers at', null), row(p, 'page_files', 'The browser gets', null), row(p, 'page_setup', 'Fetches what it needs', null)])
        : [h('dt', {}, 'The app'), h('dd', {}, S.values[p].page_command ? 'Run as set under More settings.' : 'No screen yet. ae asks when the first one appears.')]),
    again());
}

/* ---- more settings: what's nowhere else on the screen ---- */
const moreFields = (p) => [...(!yesOf(p) ? [...(value(p, 'stays') === 'yes' ? ['main'] : []), 'check_command'] : []), ...(!yesOf(p)?.app ? APP : []), 'page_data', 'page_listen', 'install_dependencies', 'copy_env_files', 'lead_may_merge_small_fixes'];
function reveal(p, f) { if (moreFields(p).includes(f)) S.open[p] = true; }
function moreSettings(p) {
  const yes = yesOf(p), stays = value(p, 'stays') === 'yes';
  const open = S.open[p] || moreFields(p).some((f) => edited(p, f) || S.wrong[p]?.[f]);
  const unsaved = moreFields(p).some((f) => edited(p, f));
  const mainRow = () => h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES.main, edited(p, 'main') && mine()), selectMain(p)), hinted(p, 'main', HINTS.main[0]));
  return section('more', '', h('h2', {}, h('button', { type: 'button', class: 'morehead', 'data-f': 'more', 'aria-expanded': String(open), onclick: () => { S.open[p] = !open; ui.focus = '[data-f="more"]'; draw(); } }, 'More settings', unsaved && mine(), chev(open))),
    !open && hint(!yes ? 'Its check command, how its app is run, and what\'s only for a terminal.' : !yes.app ? 'How its app is run, and what\'s only for a terminal.' : 'Pictures for a walkthrough, and what\'s only for a terminal.'),
    open && h('div', { class: 'fold2' },
      !yes && [stays && mainRow(), text(p, 'check_command')],
      !yes?.app && [h('h3', {}, 'How its app is run'), hint('Counts at once. After your yes to a lead\'s way of running it, ae goes by that yes and not by these.'), APP.map((f) => text(p, f))],
      h('h3', {}, 'For a walkthrough\'s pictures'), text(p, 'page_data'), text(p, 'page_listen'),
      h('h3', {}, 'Only for agents in a terminal'), hint('No agent of this app goes by these.'),
      tick(p, 'install_dependencies', 'Install dependencies in each new worktree', yes?.setup ? ['This app gets its copies ready with ', code(yes.setup), '.'] : 'This app uses the command that you say yes to.'),
      tick(p, 'copy_env_files', 'Copy .env files into each new worktree', 'This app never does: they stay out of an agent\'s folder.'),
      tick(p, 'lead_may_merge_small_fixes', 'The lead may merge small fixes without asking you', stays ? 'While its work stays here, you approve every merge.' : 'In this app it changes nothing: here ae merges what is reviewed and checked.', stays)));
}

/* ---- the screens ---- */
const section = (id, title, ...inside) => { const el = group(title, ...inside); el.id = `at-${id}`; return el; };
const jump = (id, words) => button(words, () => $(`at-${id}`)?.scrollIntoView({ block: 'start' }), 'linky', { 'data-f': `jump${id}` });
const stub = (what) => () => { ui.note = `${what} isn't part of this drawing.`; tell(ui.note); draw(); setTimeout(() => { ui.note = ''; draw(); }, 2000); };
const standing = (p) => (S.state === 'nofolder' && p === S.project ? 'no folder' : !S.answered[p] ? 'no answers yet' : `${onIn(p) ? 'work on' : 'work off'}, ${(onIn(p) ? onIn(p).lands === 'laptop' : S.values[p].stays === 'yes') ? 'stays on this laptop' : 'goes to GitHub'}`);
const go = (tab, p) => { S.offAsk = false; S.tab = tab; if (p) S.project = p; S.editing = ''; S.saved = null; ui.focus = '.sethead h1'; draw(); $('setscroll')?.scrollTo(0, 0); };
function form(p) {
  const title = narrow.matches ? h('div', { class: 'picks', role: 'group', 'aria-label': 'Project' }, PROJECTS.map((one) => h('button', { type: 'button', 'data-f': `pick${one}`, 'aria-pressed': String(one === p), onclick: () => go('projects', one) },
    h('span', {}, one, S.edits[one] && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), unseen('not saved'))), h('small', {}, !S.answered[one] ? 'new' : onIn(one) ? 'work on' : 'work off')))) : h('h2', { class: 'pn' }, p);
  if (S.state === 'loading') return h('div', {}, title, h('p', { class: 'muted' }, 'Looking at it.'));
  const on = onIn(p);
  const health = () => group('', h('h2', { class: 'unseen' }, 'Health'), h('p', {}, button('Health: tests, time and old folders ›', stub('Health'), 'underlined')));
  const work = () => section('work', 'Work', on ? [h('p', {}, h('b', {}, 'Work is on. '), 'Agents build here what you approve.'), S.offAsk ? h('div', { class: 'sure2', role: 'group', 'aria-label': 'Switch work off?' }, h('p', {}, h('b', {}, `Switch work off in ${p}? `), 'Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it\'s on again.'),
      h('div', { class: 'acts' }, button('Never mind', neverMind), button('Switch it off', () => { S.yes[p].on = false; S.offAsk = false; S.editing = ''; tell('Work is off.'); draw(); }, 'btn', { disabled: down() })))
      : button('Switch work off', () => { S.offAsk = true; ui.focus = '[data-f="Never mind"]'; draw(); }, 'btn', { disabled: down() })]
      : [h('p', {}, h('b', {}, 'Work is off. '), 'You can talk to the lead, and nothing is built here.'), button('Have the lead ask me', stub('Asking'), 'btn', { disabled: down() })]);
  const folders = () => group('Folders the lead may read', hint('None. When the lead asks to read a folder outside the project, and you allow it for good, it\'s listed here.'));
  if (S.state === 'nofolder') return h('div', {}, title, h('p', { class: 'muted' }, 'It has no folder, or that isn\'t a repo in your projects folder. So there\'s nothing to set here: its tickets are files on this laptop, and the lead asks you about the rest.'), health(), on && work(), folders(), howSetUp(p));
  const stays = value(p, 'stays') === 'yes', github = value(p, 'tickets') === 'github';
  const tickets = choose(`${p}tickets`, [['files', 'files on this laptop'], ['github', 'GitHub Issues']], value(p, 'tickets'), (v) => change(p, 'tickets', v), ['Its tickets', edited(p, 'tickets') && mine()], 'Tickets it has now stay where they are. It counts at once.');
  if (S.wrong[p]?.tickets) { tickets.setAttribute('aria-invalid', 'true'); tickets.setAttribute('aria-describedby', `why-${p}-tickets`); }
  return h('div', {}, title,
    !S.answered[p] && h('div', { class: 'banner' }, h('p', {}, 'These have no answers from you yet. What\'s here is a suggestion.'), button('Use them as they are', () => { S.asis = p; ui.focus = '[data-f="Save"]'; draw(); }, 'btn', { disabled: down() })),
    on && h('div', { class: 'banner' }, h('p', {}, h('b', {}, 'Work is on here, and goes by what you said yes to: '), on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub', `, into ${on.into}. Changing its work, main branch or check here doesn't change that. Only “stays on this laptop” counts at once: ae then pushes nothing.`, on.lands === 'github' && ' Work agreed to go to GitHub is then not merged.')),
    h('nav', { class: 'jump', 'aria-label': 'On this page' }, 'Go to', jump('work', 'Work'), jump('setup', 'How it\'s set up'), jump('more', 'More settings')),
    group('', h('h2', { class: 'unseen' }, 'Its work and tickets'),
      choose(`${p}stays`, [['yes', 'stays on this laptop'], ['no', 'goes to GitHub']], value(p, 'stays'), (v) => change(p, 'stays', v), ['Its work', edited(p, 'stays') && mine()]),
      tickets, why(p, 'tickets'), github && text(p, 'tickets_repo')),
    health(), work(), folders(), howSetUp(p), moreSettings(p));
}
function neverMind() { S.offAsk = false; ui.focus = '[data-f="Switch work off"]'; draw(); }
function projects() {
  const p = S.project;
  if (narrow.matches) return form(p);
  return h('div', { class: 'twoup' }, h('nav', { class: 'plist', 'aria-label': 'Projects' }, h('ul', {}, PROJECTS.map((one) => h('li', {}, h('button', { type: 'button', class: `row${one === p ? ' on' : ''}`, 'data-f': `set${one}`, onclick: () => go('projects', one) },
    h('span', { class: 'name' }, one, h('small', {}, standing(one)), S.edits[one] && mine())))))), form(p));
}
function tools() {
  const open = S.open.laptop || edited('laptop', 'permissions');
  return [group('Reviews', hint('As it is today.')), group('Models and effort', hint('As it is today.')), group('Leads', hint('As it is today.')),
    group('', h('button', { type: 'button', class: 'morehead', 'data-f': 'terminal', 'aria-expanded': String(Boolean(open)), onclick: () => { S.open.laptop = !open; draw(); } }, 'Only for agents in a terminal', edited('laptop', 'permissions') && mine(), chev(open)),
      !open && hint('Claude Code\'s permissions.'),
      open && h('div', { class: 'fold2' }, hint('No agent of this app goes by these.'),
        choose('permissions', [['ask', 'ask me'], ['auto', 'auto']], value('laptop', 'permissions'), (v) => change('laptop', 'permissions', v), ['Claude Code: permissions', edited('laptop', 'permissions') && mine()], value('laptop', 'permissions') === 'auto' ? 'It decides what is safe, and asks about the rest.' : 'It asks before it changes files or runs commands.')))];
}
function settings() {
  const t = S.tab;
  const touched = (tab) => Object.keys(S.edits).some((p) => (p === 'laptop' ? tab === 'tools' : tab === 'projects'));
  return [h('header', { class: 'sethead' }, narrow.matches && h('button', { type: 'button', class: 'back', 'aria-label': 'Back', onclick: stub('Going back') }, '‹'), h('h1', { tabindex: '-1' }, narrow.matches && t === 'projects' ? S.project : 'Settings'),
    h('nav', { class: 'chattabs', 'aria-label': 'Settings' }, [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']].map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === t && 'page', onclick: () => go(id) }, words, touched(id) && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), unseen('not saved')))))),
    h('div', { class: 'scroll', id: 'setscroll' }, h('div', { class: `column2${t === 'projects' && !narrow.matches ? ' wide' : ''}` }, t === 'projects' ? projects() : t === 'tools' ? tools() : group('How ae looks', hint('General is as it is today.')))),
    h('div', { class: 'setfoot', id: 'setbar' }, saveBar())];
}
function side() {
  const row1 = (words, run, on) => h('li', {}, h('button', { type: 'button', class: `row${on ? ' on' : ''}`, onclick: run }, h('span', { class: 'name' }, words)));
  return [h('ul', { class: 'top' }, row1('+ New', stub('New')), row1('Now', stub('Now'))), PROJECTS.map((p) => h('section', {}, h('div', { class: 'headed' }, h('h3', {}, h('button', { type: 'button', class: 'pname', onclick: () => go('projects', p) }, p))),
    h('ul', {}, row1('New chat', stub('Chats'))))), h('div', { class: 'foot' }, h('ul', {}, row1('Settings', () => go('general'), S.tab === 'general')))];
}
function tabs() {
  const tab = (label, ico, run) => h('button', { type: 'button', onclick: run }, icon(ico), h('span', {}, label));
  return h('div', { class: 'bar' }, tab('Now', 'now', stub('Now')), tab('Chats', 'chats', stub('Chats')), tab('Backlog', 'backlog', stub('Backlog')), tab('More', 'more', stub('More')));
}

/* ---- drawing it ---- */
function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart, top = $('setscroll')?.scrollTop || 0;
  document.body.dataset.view = 'settings';
  const fill = (id, list) => $(id).replaceChildren(...[list].flat(9).filter(Boolean));
  fill('side', side()); fill('settings', settings()); fill('tabs', tabs()); fill('more', ui.note && h('p', { class: 'note2' }, ui.note));
  $('setscroll').scrollTop = top;
  $('setscroll').inert = S.state === 'saving';
  const want = ui.focus; ui.focus = '';
  const same = f && [...document.querySelectorAll('[data-f]')].find((e) => e.getAttribute('data-f') === f && !e.disabled);
  const target = (want && document.querySelector(want)) || same;
  target?.focus({ preventScroll: !want || want === '.sethead h1' });
  if (target && sel != null && target.setSelectionRange) target.setSelectionRange(sel, sel);
  keep();
}
function begin(id) {
  document.activeElement?.blur?.();
  S = fresh(); ui.note = '';
  const show = (selector) => setTimeout(() => document.querySelector(selector)?.scrollIntoView({ block: 'start' }), 30);
  const found = () => show('.found');
  if (id === 'more') S.open['harbor-shop'] = true;
  if (id === 'change') { S.editing = 'harbor-shop-check_command'; }
  if (['unsaved', 'saving', 'failed', 'down', 'elsewhere'].includes(id)) S.edits = { 'harbor-shop': { check_command: 'python3 check.py --all', copy_env_files: 'yes' } };
  if (['saving', 'failed', 'down', 'elsewhere', 'loading', 'nofolder'].includes(id)) S.state = id;
  if (id === 'saved') { S.values['harbor-shop'].check_command = 'python3 check.py --all'; S.values['harbor-shop'].page_data = 'data'; S.saved = [line('harbor-shop', 'check_command', 'python3 check.py', 'python3 check.py --all'), line('harbor-shop', 'page_data', '', 'data')]; }
  if (id === 'partly') { S.project = 'tide-tables'; S.values['harbor-shop'].check_command = 'python3 check.py --all'; S.saved = [line('harbor-shop', 'check_command', 'python3 check.py', 'python3 check.py --all')]; S.edits = { 'tide-tables': { tickets_repo: 'tide tables' } }; S.wrong = { 'tide-tables': { tickets_repo: 'Give it as owner/name, such as someone/shop.' } }; }
  if (id === 'wrong') { S.project = 'recipe-box'; S.open['recipe-box'] = true; S.edits = { 'recipe-box': { page_address: 'localhost 8000', page_files: '../web', page_listen: '--port 80' } }; S.wrong = { 'recipe-box': { page_address: problem('page_address', 'localhost 8000'), page_files: problem('page_files', '../web'), page_listen: problem('page_listen', '--port 80') } }; }
  if (id === 'ask') { S.project = 'tide-tables'; S.edits = { 'tide-tables': { tickets_repo: 'someone/tides' } }; S.asking = { p: 'tide-tables', ...askTickets('someone/tides'), agreed: [] }; }
  if (id === 'leave') { S.values['harbor-shop'].stays = 'yes'; S.edits = { 'harbor-shop': { stays: 'no' } }; S.asking = { p: 'harbor-shop', ...LEAVE, agreed: [] }; }
  if (id === 'held') { S.edits = { 'harbor-shop': { tickets: 'github', tickets_repo: 'someone/harbor-shop' } }; S.wrong = { 'harbor-shop': { tickets: HELD } }; }
  if (id === 'noscreen') { S.project = 'tide-tables'; S.open['tide-tables'] = true; }
  if (id === 'never') { S.project = 'recipe-box'; S.open['recipe-box'] = true; }
  if (id === 'wasoff') S.yes['harbor-shop'].on = false;
  if (id === 'noanswers') { S.project = 'recipe-box'; S.answered['recipe-box'] = false; }
  if (id === 'tools') { S.tab = 'tools'; S.open.laptop = true; }
  draw();
  if (['normal', 'change', 'unsaved', 'saved', 'saving', 'failed', 'down', 'elsewhere', 'wasoff'].includes(id)) found();
  if (['more', 'noscreen', 'never'].includes(id)) show('.morehead');
  if (['wrong', 'held', 'partly'].includes(id)) show('[aria-invalid="true"]');
}
addEventListener('message', (e) => {
  if (e.data?.look) begin(e.data.look === 'again' ? 'normal' : e.data.look);
  if (e.data?.mode) document.documentElement.dataset.mode = e.data.mode;
});
addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (S.asking) return goBack();
  if (S.offAsk) return neverMind();
  const open = e.target.closest?.('.found .edit') || (S.editing && document.querySelector('.found .edit'));
  open?.querySelector('[data-f^="cancel"]')?.click();
});
narrow.addEventListener('change', () => draw());
draw();
