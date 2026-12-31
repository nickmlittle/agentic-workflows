const KEEP = 'ae-336-v3';
const $ = (id) => document.getElementById(id), narrow = matchMedia('(max-width: 899px)');
function h(tag, props = {}, ...inside) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === false || v == null) continue;
    if (k.startsWith('on')) el[k] = v; else if (k === 'class') el.className = v; else if (k === 'value') el.value = v; else if (k === 'checked') el.checked = v; else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...inside.flat(9).filter((one) => one !== false && one != null && one !== ''));
  return el;
}
const ICONS = { plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01', more: 'M5 12h.01M12 12h.01M19 12h.01' };
function icon(name) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('class', 'ico'); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', ICONS[name]); svg.append(path);
  return svg;
}
const button = (words, onclick, cls = '', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const clone = (o) => JSON.parse(JSON.stringify(o));

const fresh = () => ({ place: 'settings', tab: 'general', project: '', laptop: clone(LAPTOP), projects: clone(Object.fromEntries(Object.entries(PROJECTS).map(([k, v]) => [k, v.values]))), answered: {}, edits: {}, wrong: {}, asking: null, saved: null, saving: false, trouble: '', failed: '', elsewhere: false, special: '', open: {} });
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept, saving: false }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
const ui = { menu: '', more: false, side: false };
let drawn = '';

/* ---- what's there, and what's changed ---- */
const L = 'laptop';
const told = (scope) => (scope === L ? S.laptop : S.projects[scope]);
const valueOf = (scope, field) => S.edits[scope]?.[field] ?? told(scope)[field];
const unsaved = () => Object.keys(S.edits).length > 0;
const down = () => S.special === 'down';
const noCodex = () => S.special === 'nocodex';
function change(scope, field, value) {
  const now = { ...S.edits[scope], [field]: value };
  if (value === told(scope)[field]) delete now[field];
  if (Object.keys(now).length || (scope !== L && PROJECTS[scope].at.first && S.answered[scope] === 'asis')) S.edits[scope] = now; else delete S.edits[scope];
  if (S.wrong[scope]) delete S.wrong[scope][field];
  S.asking = null; S.saved = null; S.failed = '';
  draw();
}

const NAMES = { tool: 'The leads\' AI tool', reviewers: 'Reviews by', review_out: 'When the reviewer is out of usage', projects_folder: 'Projects folder', agents_at_once: 'Agents at once', look_at_screens: 'How agents look at a screen', stays: 'Its work', main: 'Its main branch', tickets: 'Its tickets', tickets_repo: 'The repo for its tickets', check_command: 'Command that checks it', page_command: 'Command that starts its page', page_address: 'Where its page answers', page_files: 'Files its page needs', page_setup: 'Command that fetches what its page needs', install_dependencies: 'Install dependencies', copy_env_files: 'Copy .env files', lead_may_merge_small_fixes: 'The lead merges small fixes' };
function called(field) {
  if (NAMES[field]) return NAMES[field];
  const [tool, work, part] = field.split('.');
  return `${TOOLS[tool].label}: ${work === 'permissions' ? 'permissions' : `${WORK.find(([id]) => id === work)[1].toLowerCase()}, ${part}`}`;
}
function inWords(scope, field, value) {
  if (field === 'tool') return TOOLS[value].label;
  if (field === 'reviewers') return TOOLS[value.split(',')[0]].label;
  if (field === 'review_out') return value === 'next' ? 'use the next one' : 'wait for it';
  if (field === 'stays') return value === 'yes' ? 'stays on this laptop' : PROJECTS[scope].at.on_github ? 'goes to GitHub' : 'may be pushed';
  if (field === 'tickets') return value === 'github' ? 'GitHub Issues' : 'files on this laptop';
  if (field === 'look_at_screens') return SCREENS.find(([one]) => one === value)[1];
  if (field.endsWith('permissions')) return value === 'ask' ? 'ask me' : 'auto';
  return value || 'none';
}
const line = (scope, field, was, now) => ({ what: `${scope === L ? '' : `${scope}: `}${called(field)}`, was: inWords(scope, field, was), now: inWords(scope, field, now), field, scope });
const pending = () => Object.entries(S.edits).flatMap(([scope, all]) => {
  const list = Object.entries(all).map(([field, value]) => line(scope, field, told(scope)[field], value));
  return list.length ? list : [{ what: `${scope}: the answers as they are` }];
});
const lines = (list) => h('ul', { class: 'changes' }, list.map((one) => h('li', {}, one.what, one.now && [': ', h('span', { class: 'muted' }, one.was), ' → ', h('b', {}, one.now)])));

/* ---- saving ---- */
function problems(scope, all) {
  const wrong = {};
  for (const [field, v] of Object.entries(all)) {
    if (field === 'agents_at_once' && !(/^\d{1,3}$/.test(v) && Number(v) > 0)) wrong[field] = 'Give a whole number, 1 or more.';
    if (field === 'projects_folder' && !/^(\/|~)/.test(v.trim())) wrong[field] = 'Give the whole path, or start it with ~.';
    if (field === 'tickets_repo' && !/^[\w.-]+\/[\w.-]+$/.test(v.trim())) wrong[field] = 'Give it as owner/name, such as someone/shop.';
    if (field === 'page_address' && v && !/^http:\/\/(127\.0\.0\.1|localhost):\d+/.test(v)) wrong[field] = 'Give an address on this laptop, with its port, such as http://127.0.0.1:8000/.';
  }
  return wrong;
}
function questionFor(scope, all) {
  const out = [], at = PROJECTS[scope].at;
  if (all.stays === 'no') out.push([`Let its work ${at.on_github ? 'go to GitHub' : 'be pushed'}?`, `${at.on_github ? 'Its branches are then pushed, and pull requests are opened.' : 'It may then be pushed to where the repo came from.'} What has been pushed can't be taken back.`]);
  if (all.tickets === 'github') out.push([`May AI tools read and write issues in ${all.tickets_repo || S.projects[scope].tickets_repo || `someone/${scope}`}?`, '']);
  return out;
}
function whenItCounts(list) {
  const AT_ONCE = ['projects_folder', 'agents_at_once', 'tickets', 'tickets_repo', 'look_at_screens', 'page_command', 'page_address', 'page_files', 'page_setup'];
  if (list.every((o) => o.field === 'reviewers' || o.field === 'review_out')) return 'It counts from the next review.';
  const now = list.filter((o) => AT_ONCE.includes(o.field)), later = [...new Set(list.filter((o) => o.scope !== L && PROJECTS[o.scope]?.at.on && ['stays', 'main', 'check_command', 'install_dependencies'].includes(o.field)).map((o) => o.scope))];
  const rest = list.some((o) => !AT_ONCE.includes(o.field) && !later.includes(o.scope));
  return [now.length && `This counts at once, also for what's open: ${now.map((o) => o.what).join('; ')}.`, later.length && `Work is on in ${later.join(' and ')}, and goes by your yes from then. What you changed about how it's done there counts once you switch work off and on again.`, rest && `${now.length || later.length ? 'The rest' : 'It'} counts for what starts from now on.`].filter(Boolean).join(' ');
}
function after(list) {
  const did = (f) => list.some((o) => o.field === f), tool = list.find((o) => o.field === 'tool');
  return [did('agents_at_once') && 'Nothing that goes on is stopped.', did('projects_folder') && 'ae doesn\'t move your repos there.', did('tickets') && 'Tickets it has now stay where they are.',
    tool && 'These leads are open and keep what they began with: harbor-shop, tide-tables. For a new one, go there and type /fresh. Work you approved keeps what you approved.',
    tool?.now === 'Codex' && 'ae in a terminal can\'t open agents with Codex yet, and saving in ae setup puts Claude Code back.'].filter(Boolean).join(' ');
}
function save(agreed = []) {
  if (S.saving || down()) return;
  S.saving = true; S.asking = null; S.saved = null; S.failed = ''; S.wrong = {}; draw();
  setTimeout(() => {
    S.saving = false;
    const done = [];
    for (const [scope, all] of Object.entries(clone(S.edits))) {
      const wrong = problems(scope, all);
      if (Object.keys(wrong).length) { S.wrong[scope] = wrong; continue; }
      if (scope !== L) {
        const q = questionFor(scope, all).find(([head]) => !agreed.includes(head));
        if (q) { S.asking = { scope, q, agreed }; break; }
      }
      const list = Object.entries(all).map(([field, value]) => line(scope, field, told(scope)[field], value));
      done.push(...(list.length ? list : [{ what: `${scope}: the answers as they are` }]));
      Object.assign(told(scope), all); delete S.edits[scope];
      if (scope !== L) S.answered[scope] = 'saved';
    }
    if (done.length) S.saved = { list: done };
    const first = Object.keys(S.wrong)[0];
    if (first) go(first === L ? (/projects_folder|agents_at_once|look_at/.test(Object.keys(S.wrong[first])[0]) ? 'general' : 'tools') : 'projects', first === L ? '' : first);
    else draw();
    if (S.asking) document.querySelector('.savebar h3')?.focus();
    else if (first) document.querySelector('[aria-invalid="true"]')?.focus();
    else if (S.saved) $('tell').textContent = `Saved. ${S.saved.list.map((o) => o.what).join('. ')}.`;
  }, 700);
}
function putBack() { S.edits = {}; S.wrong = {}; S.asking = null; S.saved = null; S.failed = ''; S.elsewhere = false; draw(); document.querySelector('.settings h1')?.focus(); }

/* ---- controls ---- */
const why = (scope, field) => { const words = S.wrong[scope]?.[field]; return words && h('p', { class: 'wrongly', role: 'alert', id: `why-${field}` }, words); };
const faulty = (scope, field) => ({ 'aria-invalid': S.wrong[scope]?.[field] ? 'true' : null, 'aria-describedby': S.wrong[scope]?.[field] ? `why-${field}` : null });
const hint = (...words) => h('p', { class: 'hint' }, words);
const changed = (scope, field) => S.edits[scope]?.[field] != null && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), 'not saved');
function text(scope, field, about, more = {}) {
  const box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, oninput: () => change(scope, field, box.value) });
  box.value = valueOf(scope, field);
  return h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES[field], changed(scope, field)), box), why(scope, field), about && hint(about));
}
function choose(scope, field, options, about, label = NAMES[field]) {
  const now = valueOf(scope, field);
  return h('fieldset', { class: 'set', ...faulty(scope, field) }, h('legend', { class: 'name' }, label, changed(scope, field)),
    h('div', { class: 'few' }, options.map(([value, words, off]) => h('label', { class: off ? 'off' : '' }, h('input', { type: 'radio', name: `${scope}${field}`, value, checked: value === now, disabled: off || false, 'data-f': `${scope}${field}${value}`, onchange: () => (field === 'mode' ? looks(value) : change(scope, field, value)) }), h('span', {}, words)))), why(scope, field), [about].flat().filter(Boolean).map((one) => hint(one)));
}
function tick(scope, field, label, about, off = false) {
  const on = valueOf(scope, field) === 'yes' && !off;
  return h('div', { class: 'set' }, h('label', { class: `tick${off ? ' off' : ''}` }, h('input', { type: 'checkbox', checked: on, disabled: off, 'data-f': `${scope}${field}`, onchange: () => change(scope, field, on ? 'no' : 'yes') }), h('span', {}, label, changed(scope, field))), why(scope, field), about && hint(about));
}
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);
const code = (t) => h('code', {}, t);
function looks(value) { S.laptop.mode = value; showMode(); draw(); }
const computer = matchMedia('(prefers-color-scheme: light)');
let forced = ''; // the index's Light and Dark button
const showMode = () => { document.documentElement.dataset.mode = forced || (S.laptop.mode === 'system' ? (computer.matches ? 'light' : 'dark') : S.laptop.mode); };

/* ---- the three tabs ---- */
function reviews() {
  const gone = noCodex(), list = gone ? ['claude', 'codex'] : valueOf(L, 'reviewers').split(','), out = valueOf(L, 'review_out'), [a, b] = list.map((t) => TOOLS[t].label);
  const who = gone ? 'claude,codex' : valueOf(L, 'reviewers');
  return [h('fieldset', { class: 'set' }, h('legend', { class: 'name' }, NAMES.reviewers, changed(L, 'reviewers')), h('div', { class: 'few' }, [['codex,claude', gone ? 'Codex (not on this laptop)' : 'Codex', gone], ['claude,codex', 'Claude Code']].map(([value, words, off]) => h('label', { class: off ? 'off' : '' }, h('input', { type: 'radio', name: 'reviewers', value, checked: value === who, disabled: off || false, 'data-f': `reviewers${value}`, onchange: () => change(L, 'reviewers', value) }), h('span', {}, words))))),
    choose(L, 'review_out', [['next', 'Use the next one', gone], ['wait', 'Wait for it', gone]], gone ? 'Only Claude Code is here, so there is no one to wait for.' : out === 'wait' ? `Reviews wait for ${a}, then go on by themselves.` : `${b} reviews instead. Risky work waits for ${a}.`)];
}
const USUAL = { claude: { everyday: { model: 'sonnet', effort: 'medium' }, risky: { model: 'opus', effort: 'high' } } };
function autoReads(tool, work, part) {
  if (work === 'reviews') return 'auto (by level)';
  return `auto (${USUAL[tool]?.[work]?.[part] || 'its own'})`;
}
function pick(tool, work, part, label) {
  const field = `${tool}.${work}.${part}`;
  const box = h('select', { 'aria-label': `${TOOLS[tool].label}, ${label}, ${part}`, 'data-f': `${L}${field}`, class: S.edits[L]?.[field] != null ? 'edited' : '', onchange: () => change(L, field, box.value) }, TOOLS[tool][`${part}s`].map((o) => h('option', { value: o }, o === 'auto' ? autoReads(tool, work, part) : o)));
  box.value = valueOf(L, field);
  return box;
}
function models() {
  const names = Object.keys(TOOLS).filter((t) => !(noCodex() && t === 'codex'));
  return names.map((t) => {
    const chooses = TOOLS[t].models.length > 1;
    return h('div', { class: 'tool' }, h('h3', {}, TOOLS[t].label),
      h('div', { class: 'grid' }, h('span', { class: 'col' }), h('span', { class: 'col' }, chooses && 'model'), h('span', { class: 'col' }, 'effort'),
        WORK.map(([id, label, about]) => [h('span', { class: 'name' }, label, (changed(L, `${t}.${id}.model`) || changed(L, `${t}.${id}.effort`))), chooses ? pick(t, id, 'model', label) : h('span', { class: 'none' }), pick(t, id, 'effort', label), t === 'claude' && h('p', { class: 'hint under' }, about)])),
      !chooses && hint(`ae can't list ${TOOLS[t].label}'s models, so it picks its own.`));
  });
}
function aiTools() {
  const gone = noCodex();
  return [group('Reviews', reviews()),
    group('Models and effort', models()),
    group('Leads', choose(L, 'tool', [['claude', 'Claude Code'], ['codex', gone ? 'Codex (not on this laptop)' : 'Codex', gone]], 'Leads and builders run on it.'))];
}
function general() {
  return [group('How ae looks', choose(L, 'mode', [['dark', 'dark'], ['light', 'light'], ['system', 'like this computer']], S.laptop.mode === 'system' ? `${computer.matches ? 'Light' : 'Dark'} now, as this computer is. Counts at once.` : 'Counts at once. Each browser keeps its own.', 'Light or dark')),
    group('This laptop',
      text(L, 'agents_at_once', 'Over all projects. 6 at most.', { inputmode: 'numeric', class: 'short' }),
      choose(L, 'look_at_screens', SCREENS, 'Only works on a Mac with Docker.'),
      text(L, 'projects_folder', 'Where your repos are. A whole path, or one starting with ~.'))];
}
const projectNames = () => (S.special === 'noprojects' ? [] : Object.keys(PROJECTS));
function standing(id) {
  const { at } = PROJECTS[id], goes = (lands) => (lands === 'laptop' || lands === 'yes' ? 'stays on this laptop' : at.on_github ? 'goes to GitHub' : 'may be pushed');
  if (at.why_not) return 'no folder';
  if (at.first && !S.answered[id]) return 'no answers yet';
  return at.on ? `work on, ${goes(at.on.lands)}` : `work off, ${goes(S.projects[id].stays)}`;
}
function projectList() {
  return h('nav', { class: 'plist', 'aria-label': 'Projects' }, h('ul', {}, projectNames().map((id) => h('li', {}, h('button', { type: 'button', 'data-f': `set${id}`, class: `row${id === S.project && !narrow.matches ? ' on' : ''}`, 'aria-current': id === S.project && 'true', onclick: () => go('projects', id) }, h('span', { class: 'name' }, id, h('small', {}, standing(id))), S.edits[id] && h('span', { class: 'tail mine' }, h('i', { 'aria-hidden': 'true' }), 'not saved'), narrow.matches && h('span', { class: 'fwd', 'aria-hidden': 'true' }, '›'))))));
}
function projectForm(id) {
  const { at } = PROJECTS[id];
  if (S.special === 'loading') return h('div', { class: 'form' }, h('h2', { class: 'pn' }, id), h('p', { class: 'muted' }, 'Looking at it.'));
  if (at.why_not) return h('div', { class: 'form' }, h('h2', { class: 'pn' }, id), h('p', { class: 'muted' }, at.why_not));
  const stays = valueOf(id, 'stays') === 'yes', github = valueOf(id, 'tickets') === 'github', on = at.on;
  return h('div', { class: 'form' }, !narrow.matches && h('h2', { class: 'pn' }, id),
    at.first && !S.answered[id] && h('div', { class: 'banner' }, h('p', {}, 'These have no answers from you yet. What\'s here is a suggestion.'), button('Use them as they are', () => { S.edits[id] = S.edits[id] || {}; S.answered[id] = 'asis'; draw(); }, 'btn')),
    on && h('div', { class: 'banner' }, h('p', {}, h('b', {}, 'Work is on here, and goes by your yes from then: '), on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub', `, into ${on.into}, checked with `, code(on.checks), ', got ready with ', code(on.setup), '. What you change here about its work, its main branch, its checks or its dependencies counts once you switch work off and on again, at the top of the project. Only one thing counts at once: if it stays on this laptop, ae pushes nothing.')),
    group('', text(id, 'check_command', 'Such as its tests. Saving it runs nothing.'),
      choose(id, 'stays', [['yes', 'stays on this laptop'], ['no', at.on_github ? 'goes to GitHub' : 'may be pushed', !at.may_leave]], !at.may_leave && 'It has no copy anywhere else.'),
      stays && h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES.main), h('select', { 'data-f': `${id}main`, onchange: (e) => change(id, 'main', e.target.value) }, ['main', 'release'].map((b) => h('option', { value: b, selected: b === valueOf(id, 'main') }, b)))), hint('Finished work goes there.')),
      choose(id, 'tickets', [['files', 'files on this laptop'], ['github', 'GitHub Issues']], ''),
      github && text(id, 'tickets_repo', 'As owner/name.', { placeholder: `someone/${id}` }),
      tick(id, 'install_dependencies', 'Install dependencies in each new worktree')),
    group('Its page, so agents can see it',
      text(id, 'page_command', 'Starts the page in a shut container. Saving it runs nothing.', { placeholder: 'python3 demo.py' }),
      text(id, 'page_address', 'On this laptop, with its port.', { placeholder: 'http://127.0.0.1:8000/' }),
      text(id, 'page_files', 'With commas, untracked data too. Files that usually hold secrets stay out.', { placeholder: 'demo.py, web, fixtures' }),
      text(id, 'page_setup', ['For packages. Runs with the internet when you type ', code('ae screens set-up'), '.'], { placeholder: 'npm ci' })));
}
function projects() {
  if (!projectNames().length) return h('p', { class: 'muted' }, 'There are no projects yet.');
  if (narrow.matches) return S.project ? projectForm(S.project) : projectList();
  if (!S.project) S.project = projectNames()[0];
  return h('div', { class: 'twoup' }, projectList(), projectForm(S.project));
}

/* ---- the page ---- */
const TABS = [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']];
function touched(tab) {
  return Object.entries(S.edits).some(([scope, all]) => (scope !== L ? tab === 'projects' : Object.keys(all).some((f) => (/projects_folder|agents_at_once|look_at/.test(f) ? 'general' : 'tools') === tab)));
}
function saveBar() {
  if (S.asking) {
    const { scope, q: [head, rest], agreed } = S.asking;
    return h('div', { class: 'savebar ask2', role: 'group', 'aria-label': head }, h('div', { class: 'in' }, h('h3', { tabindex: '-1' }, `${scope}: ${head}`), rest && h('p', {}, rest),
      h('div', { class: 'acts' }, button('Yes, and save', () => save([...agreed, head]), 'btn yes', { disabled: down() }), button('No, go back', () => { S.asking = null; draw(); }, 'btn'))));
  }
  const list = pending(), faults = Object.values(S.wrong).reduce((n, o) => n + Object.keys(o).length, 0);
  if (!list.length && !S.saved && !S.trouble && !S.failed && !S.elsewhere && !down()) return null;
  return h('div', { class: 'savebar' }, h('div', { class: 'in' }, h('div', { class: 'said' },
    down() && h('p', { class: 'bad' }, 'ae isn\'t running. What you changed stays here, and can be saved once it\'s back.'),
    S.failed && !down() && h('p', { class: 'bad', role: 'alert' }, `Not saved. ${S.failed}`),
    S.trouble && !down() && h('p', { class: 'bad', role: 'alert' }, `ae couldn't read them. ${S.trouble}`),
    S.elsewhere && h('p', { class: 'bad', role: 'alert' }, 'These settings were changed elsewhere since this page read them, so nothing was saved. ', button('Read them again', () => { S.elsewhere = false; S.edits = {}; draw(); }, 'underlined')),
    faults > 0 && h('p', { class: 'bad' }, 'Not saved. Put right what\'s marked, and save again.'),
    S.saved && [h('p', { role: 'status' }, h('b', {}, 'Saved.'), ` ${whenItCounts(S.saved.list.filter((o) => o.field))} ${after(S.saved.list)}`), lines(S.saved.list)],
    list.length > 0 && [h('p', { class: 'muted' }, 'Not saved yet:'), lines(list)]),
  list.length > 0 && h('div', { class: 'acts' }, button('Put it back', putBack, 'btn quiet', { disabled: S.saving }), button(S.saving ? 'Saving...' : 'Save', () => save(), 'btn go', { disabled: S.saving || down() || S.elsewhere, 'data-f': 'save' }))));
}
function settings() {
  const deep = narrow.matches && S.tab === 'projects' && S.project;
  const body = S.special === 'loading' && S.tab !== 'projects' ? h('p', { class: 'muted' }, 'Looking at what\'s on this laptop.') : S.tab === 'tools' ? aiTools() : S.tab === 'general' ? general() : projects();
  return h('div', { class: 'settings' },
    h('header', { class: 'sethead' },
      narrow.matches && h('button', { type: 'button', class: 'back', 'aria-label': deep ? 'Back to the projects' : 'Back', onclick: () => (deep ? go('projects', '') : leave()) }, '‹'),
      h('h1', { tabindex: '-1' }, deep ? S.project : 'Settings'),
      !deep && h('nav', { class: 'chattabs', 'aria-label': 'Settings' }, TABS.map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === S.tab && 'page', onclick: () => go(id, '') }, words, touched(id) && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), h('span', { class: 'unseen' }, 'not saved')))))),
    h('div', { class: 'scroll', inert: S.saving }, h('div', { class: `column2 ${S.tab === 'projects' && !narrow.matches ? 'wide' : ''}` }, body)),
    saveBar());
}
function go(tab, project = S.project) { S.place = 'settings'; S.tab = tab; S.project = tab === 'projects' ? project : ''; if (S.tab === 'projects' && !narrow.matches && !S.project) S.project = projectNames()[0] || ''; ui.more = ui.side = false; ui.menu = ''; draw(); }
function leave() { S.place = 'now'; S.saved = null; draw(); }

/* ---- the frame: the list, the phone's bar ---- */
const settingsRow = (cls) => h('button', { type: 'button', class: cls, 'data-f': 'settings', 'aria-current': S.place === 'settings' ? 'page' : null, onclick: () => go(S.tab, S.project) }, h('span', { class: 'name' }, 'Settings'), unsaved() && h('span', { class: 'tail mine' }, h('i', { 'aria-hidden': 'true' }), 'not saved'));
function menu(key, label, items) {
  const open = ui.menu === key;
  return [h('button', { type: 'button', class: 'dots', title: label, 'aria-expanded': String(open), 'data-f': `menu${key}`, onclick: () => { ui.menu = open ? '' : key; draw(); } }, icon('more'), h('span', { class: 'unseen' }, label)), open && h('ul', { class: 'menu' }, items.map((i) => h('li', {}, i)))];
}
const stub = (words) => button(words, () => { $('tell').textContent = `${words} isn't part of this drawing.`; ui.menu = ''; draw(); }, 'row');
function side() {
  const names = projectNames();
  return [h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, h('li', {}, h('button', { type: 'button', class: 'row new' }, icon('plus'), h('span', { class: 'name' }, 'New'))), h('li', {}, h('button', { type: 'button', class: `row gonow${S.place === 'now' ? ' on' : ''}`, 'data-f': 'gonow', onclick: leave }, h('span', { class: 'name' }, 'Now')))),
    names.map((id) => { const [dots, list] = menu(id, `${id} menu`, [stub('New stream'), button('Settings', () => go('projects', id), 'row'), stub('Backlog')]); return h('section', {}, h('div', { class: 'menubox' }, h('div', { class: 'headed' }, h('h3', {}, h('button', { type: 'button', class: 'pname' }, id)), dots), list)); }),
    h('div', { class: 'foot' }, h('ul', {}, h('li', {}, settingsRow(`row${S.place === 'settings' ? ' on' : ''}`))), h('div', { class: 'menubox' }, h('div', { class: 'headed' }, h('div', { class: 'allwork' }, h('button', { type: 'button', class: 'underlined' }, 'Pause all work'), h('button', { type: 'button', class: 'underlined' }, 'Stop all work')), menu('foot', 'Projects menu', [stub('New project'), stub('Backlog and the rest')])))) ];
}
function tabs() {
  const tab = (label, ico, on, run, mark) => h('button', { type: 'button', class: on ? 'on' : '', 'data-f': `p${label}`, onclick: run }, icon(ico), h('span', {}, label), mark && h('i', { class: 'undot', 'aria-hidden': 'true' }), mark && h('span', { class: 'unseen' }, ', Settings not saved'));
  return [h('div', { class: 'bar' }, tab('Now', 'now', !ui.more && !ui.side, () => { ui.side = false; leave(); }), tab('Chats', 'chats', ui.side && !ui.more, () => { ui.side = true; ui.more = false; S.place = 'now'; draw(); }), tab('Backlog', 'backlog', false, () => {}), tab('More', 'more', ui.more, () => { ui.more = !ui.more; draw(); }, unsaved())), h('button', { type: 'button', class: 'fab' }, icon('plus'), h('span', { class: 'unseen' }, 'New'))];
}
const sheet = () => ui.more && [h('button', { type: 'button', class: 'scrim', onclick: () => { ui.more = false; draw(); } }, h('span', { class: 'unseen' }, 'Close')), h('div', { class: 'sheet', role: 'dialog', 'aria-label': 'More' }, button('Decided without you', () => {}, ''), button('New project', () => {}, ''), settingsRow(''), button('Backlog and the rest', () => {}, ''))];
const nowScreen = () => [h('header', { class: 'nowhead' }, h('h1', {}, 'Nothing waits for you')), h('p', { class: 'muted' }, 'Nothing is under way.')];

function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart, scroll = document.querySelector('.settings .scroll')?.scrollTop || 0;
  const where = `${S.place}${S.tab}${S.project}`;
  document.body.dataset.view = ui.side && narrow.matches ? 'chats' : S.place === 'settings' ? 'settings' : 'now';
  $('side').replaceChildren(...side().flat(9).filter(Boolean));
  $('main').replaceChildren(...[S.place === 'settings' ? settings() : nowScreen()].flat(9).filter(Boolean));
  $('tabs').replaceChildren(...tabs());
  $('more').replaceChildren(...[sheet()].flat(9).filter(Boolean));
  const pane = document.querySelector('.settings .scroll'); if (pane && where === drawn) pane.scrollTop = scroll;
  drawn = where;
  if (f) { const el = [...document.querySelectorAll('[data-f]')].find((one) => one.getAttribute('data-f') === f && !one.disabled); el?.focus({ preventScroll: true }); if (el && sel != null && el.type === 'text') el.setSelectionRange(sel, sel); }
  keep();
}

/* ---- the states ---- */
function start(id) {
  S = fresh(); ui.menu = ''; ui.more = ui.side = false; drawn = '';
  const sh = 'harbor-shop';
  if (['projects', 'nofolder', 'first', 'noprojects'].includes(id)) { S.tab = 'projects'; S.project = { nofolder: 'house-move', first: 'bread-times', noprojects: '' }[id] ?? (narrow.matches ? '' : sh); }
  else if (['tools', 'changed', 'saving', 'down', 'saved', 'unread', 'nocodex'].includes(id)) S.tab = 'tools';
  else if (id === 'now') S.place = 'now';
  if (['changed', 'saving', 'down', 'wrong'].includes(id)) { S.edits = { laptop: { 'claude.everyday.effort': 'high', reviewers: 'claude,codex' }, 'tide-tables': { check_command: 'python3 check.py --all' } }; }
  if (id === 'saving') S.saving = true;
  if (id === 'saved' || id === 'partly') S.saved = { list: [line(L, 'reviewers', 'codex,claude', 'claude,codex'), line(L, 'claude.everyday.effort', 'medium', 'high')] };
  if (id === 'saved') { S.laptop.reviewers = 'claude,codex'; S.laptop['claude.everyday.effort'] = 'high'; }
  if (id === 'partly') { S.laptop.reviewers = 'claude,codex'; S.edits = { 'harbor-shop': { check_command: 'npm run check' } }; S.tab = 'projects'; S.project = sh; S.failed = `${sh}: There's work that goes by its tickets: Saved addresses. Change this once that's done or dropped.`; }
  if (id === 'ask') { S.tab = 'projects'; S.project = 'bread-times'; S.edits = { 'bread-times': { stays: 'no' } }; S.asking = { scope: 'bread-times', q: questionFor('bread-times', { stays: 'no' })[0], agreed: [] }; }
  if (id === 'askgh') { S.tab = 'projects'; S.project = 'tide-tables'; S.edits = { 'tide-tables': { tickets: 'github', tickets_repo: 'someone/tide-tables' } }; S.asking = { scope: 'tide-tables', q: questionFor('tide-tables', S.edits['tide-tables'])[0], agreed: [] }; }
  if (id === 'wrong') { S.tab = 'general'; S.edits = { laptop: { agents_at_once: 'lots', projects_folder: 'Projects' } }; S.wrong = { laptop: problems(L, S.edits.laptop) }; }
  if (id === 'elsewhere') { S.edits = { laptop: { agents_at_once: '4' } }; S.tab = 'general'; S.elsewhere = true; }
  if (id === 'unread') { S.trouble = 'ae took too long to answer.'; S.tab = 'tools'; }
  if (['down', 'loading', 'nocodex'].includes(id)) S.special = id;
  if (id === 'noprojects') S.special = id;
  draw();
}
addEventListener('message', (e) => {
  if (e.data?.look) start(e.data.look === 'again' ? 'general' : e.data.look);
  if (e.data?.mode) { forced = e.data.mode; showMode(); }
});
addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (ui.menu || ui.more) { ui.menu = ''; ui.more = false; draw(); } else if (S.place === 'settings') leave(); } });
narrow.addEventListener('change', () => draw());
computer.addEventListener('change', () => { showMode(); draw(); });
showMode();
draw();
