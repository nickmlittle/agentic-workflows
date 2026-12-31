const KEEP = 'ae-303-v1';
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
const button = (words, onclick, cls = 'btn', more = {}) => h('button', { type: 'button', class: cls, onclick, 'data-f': words, ...more }, words);
const code = (t) => h('code', {}, t);
const ICONS = { plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01', more: 'M5 12h.01M12 12h.01M19 12h.01' };
function icon(name) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('class', 'ico'); svg.setAttribute('aria-hidden', 'true'); path.setAttribute('d', ICONS[name]); svg.append(path);
  return svg;
}

/* ---- what there is ---- */
// at: what the setup of paint-planner has come to. kind: the question's shape. why: what stopped it.
const fresh = () => ({ place: 'chat', tab: 'general', project: P, at: 'ask', kind: 'all', why: '', msgs: [], stays: 'yes', tickets: 'files', main: 'main', own: false, models: {}, pending: {}, saved: '', open: {}, draft: '', step: 0 });
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
let timer = 0, forced = '';
const computer = matchMedia('(prefers-color-scheme: light)');
const showMode = () => { document.documentElement.dataset.mode = forced || (computer.matches ? 'light' : 'dark'); };
const cantHere = () => S.at === 'cant';
function go(place, more = {}) { Object.assign(S, { place }, more); draw(); }
function tellLead(words) { S.msgs.push(['me', words], ['lead', 'I\'ll look again and ask you if anything should change.']); }

/* ---- trying it: get ready, start, picture, checks ---- */
const STEPS = () => ['Fetching what it needs', 'Starting the app', 'Taking a picture', S.kind === 'all' && 'Running its checks'].filter(Boolean);
function run() {
  S.at = 'trying'; S.step = 0; S.why = ''; draw(); tick();
}
function tick() {
  clearTimeout(timer);
  timer = setTimeout(() => {
    if (S.at !== 'trying') return;
    S.step += 1;
    if (S.step >= STEPS().length) S.at = 'passed'; else tick();
    draw();
    if (S.at === 'passed') $('tell').textContent = `Agents can see ${P}.`;
  }, 1100);
}

/* ---- the made-up app, as the picture shows it ---- */
const picture = (small) => h('figure', { class: `shot${small ? ' small' : ''}`, role: 'img', 'aria-label': 'Picture of the app: a list of rooms with their colours' },
  h('div', { class: 'app' }, h('p', { class: 'apphead' }, 'Paint planner'),
    [['Hall', '#8fa58c', 'Sage', '2 tins'], ['Kitchen', '#d8c7a3', 'Oat', '3 tins'], ['Back bedroom', '#7b8fa8', 'Slate blue', '2 tins'], ['Stairs', '#e9e4da', 'Chalk', '1 tin']].map(([room, c, name, tins]) => h('p', { class: 'approw' }, h('i', { style: `background:${c}` }), h('b', {}, room), h('span', {}, name), h('em', {}, tins)))));

/* ---- the question and what comes of it ---- */
const fact = (name, ...inside) => [h('dt', {}, name), h('dd', {}, inside)];
const fileList = () => h('span', {}, FOUND.files.map((f, i) => [i > 0 && ', ', code(f)]));
function found(all) {
  return h('dl', { class: 'found' },
    all && fact('Gets a copy ready', code(FOUND.ready), h('small', {}, 'Runs with the internet, and runs the code of the packages it fetches.')),
    all && fact('Checks it', code(FOUND.check)),
    fact('Starts the app', code(FOUND.run), ' on port ', FOUND.port),
    !all && fact('Gets the app ready', code(FOUND.ready), h('small', {}, 'Runs with the internet.')),
    fact('The browser gets', fileList(), h('small', {}, h('b', {}, `${FOUND.mine} is your own data, not in git: agents will see what's in it. `), 'Files that usually hold secrets stay out.')),
    all && fact('Finished work', 'goes into ', code('main'), ' and stays on this laptop'));
}
function question() {
  const all = S.kind === 'all', changed = S.kind === 'changed';
  const open = S.open.change;
  return h('div', { class: 'asked whole', role: 'group', 'aria-label': changed ? 'Use the new way to start the app?' : 'Set it up?' },
    h('div', { class: 'what' },
      h('h3', {}, changed ? `Start ${P}'s app the new way?` : all ? `Set up ${P}?` : `Let agents see ${P}'s app?`),
      h('p', {}, changed ? ['The app no longer starts with ', code('npm run demo'), '. Agents can\'t see it until this is settled.'] : 'So agents can check their screens, they run the app in a shut container with no internet.'),
      changed ? h('dl', { class: 'found' }, fact('Was', h('s', {}, code('npm run demo'))), fact('Now', code('npm run preview'), h('small', {}, 'The same files go in.'))) : found(all),
      h('p', {}, h('b', {}, 'Recommended: yes'), changed ? ', it is what the project\'s own README now says.' : ': its README and package.json say so. ae tries it at once and shows you a picture. ', !changed && h('span', { class: 'muted' }, 'You\'re asked once.'))),
    h('div', { class: 'do' },
      button(changed ? 'Yes, use it from now' : 'Yes, set it up', run, 'btn yes'),
      button('Change something first', () => { S.open.change = !open; draw(); }, 'btn', { 'aria-expanded': String(Boolean(open)) }),
      button('Talk about it', () => { $('chat').querySelector('textarea')?.focus(); }, 'btn quiet')),
    open && h('div', { class: 'own' }, h('label', {}, 'What should be different?', h('textarea', { rows: '2', 'data-f': 'changetext', oninput: (e) => { S.draft = e.target.value; keep(); } }, S.draft)),
      button('Send to the lead', () => { if (!S.draft.trim()) return; tellLead(S.draft.trim()); S.draft = ''; S.open.change = false; draw(); })));
}
function progress() {
  return h('div', { class: 'did' }, h('h2', {}, `Trying it in ${P}`),
    h('ol', { class: 'tries', 'aria-live': 'polite' }, STEPS().map((one, i) => h('li', { class: i < S.step ? 'done' : i === S.step ? 'now' : '' }, h('span', { 'aria-hidden': 'true' }, i < S.step ? '✓' : i === S.step ? '◌' : '·'), one, h('span', { class: 'unseen' }, i < S.step ? ', done' : i === S.step ? ', under way' : ', to come')))),
    h('p', { class: 'quietline' }, 'The first time can take a few minutes. You can leave this.'));
}
function seen(partly) {
  return h('div', { class: 'did' },
    h('h2', {}, partly ? 'Agents can see it. Its checks didn\'t pass.' : `Agents can see ${P}`),
    picture(),
    h('p', { class: 'quietline' }, `Taken just now, 1200 × 800${partly ? '' : ' · checks passed'}. Planning goes on.`),
    partly && h('p', {}, code('npm test'), ': 2 of 48 failed, in ', code('rooms.test.js'), '. The lead can see what they said and will deal with it first.'),
    h('div', { class: 'acts' },
      partly && button('Have the lead fix them', () => { tellLead('Please look at the two failing checks.'); draw(); }, 'btn go'),
      partly && button('Try again', run),
      button('That\'s not my app', () => { S.msgs.push(['me', 'That picture isn\'t my app.'], ['lead', 'Then I started the wrong thing. What should be on the first screen? I\'ll find how it starts and ask you again.']); draw(); }, 'underlined')));
}
const FAILS = {
  nostart: ['The app didn\'t start: nothing answered on port 8000.',
    ['Error: Cannot find module \'./web/server.js\'', '    at Module._resolveFilename (node:internal/modules/cjs/loader)', 'npm error Lifecycle script `demo` failed'],
    'It looks like a file it needs isn\'t among those sent in.',
    ['Have the lead look. It reads the message, finds what\'s missing and asks you again if the files or command change.', ['To see it yourself, run ', 'npm run demo', ' in the project\'s folder.']]],
  nodocker: ['Docker isn\'t running, so no browser can be started.', null,
    'ae runs the app in Docker so it can\'t reach your files or the internet.',
    ['Open Docker Desktop and wait until it says it\'s running.', ['Then press Try again. ae makes what it needs the first time.']]],
  nofetch: ['Its packages couldn\'t be fetched.', ['npm error network request to the registry failed', 'npm error code ENOTFOUND'],
    'This step needs the internet.',
    ['Check the internet connection, or a proxy or VPN that may block it.', ['To see it yourself, run ', 'npm ci', ' in the project\'s folder.']]],
};
function failure() {
  const [what, said, why, how] = FAILS[S.why];
  return h('div', { class: 'did failed', role: 'group', 'aria-label': `Agents can't see ${P}` },
    h('h2', {}, h('span', { class: 'bang', 'aria-hidden': 'true' }, '! '), `Agents can't see ${P}'s app`),
    h('p', {}, h('b', {}, what), ` ${why}`),
    said && h('details', { ontoggle: (e) => { S.open.said = e.target.open; keep(); }, open: S.open.said }, h('summary', {}, 'What it said'), h('pre', {}, said.join('\n'))),
    h('div', {}, h('p', { class: 'muted' }, 'What to do'), h('ol', { class: 'how' }, how.map((one) => h('li', {}, Array.isArray(one) ? one.map((x, i) => (i === 1 ? code(x) : x)) : one)))),
    h('p', {}, h('b', {}, 'Planning waits until a picture is taken. '), 'You can still talk to the lead.'),
    h('div', { class: 'acts' },
      button('Try again', run, 'btn go'),
      S.why !== 'nodocker' && button('Have the lead fix it', () => { tellLead('Please find out why the app can\'t be seen.'); draw(); })));
}
function warning() {
  return h('div', { class: 'banner' },
    h('p', {}, h('b', {}, 'Agents can\'t look at screens on this laptop. '), 'ae needs Docker on a Mac for that. Planning and building go on. Each merge that changes a screen says that no agent has seen it, so try those yourself.'),
    h('details', {}, h('summary', {}, 'How to set it up'), h('ol', { class: 'how' }, h('li', {}, 'On a Mac, install and start Docker Desktop.'), h('li', {}, 'On Windows there is no way yet. Nothing for you to do.'), h('li', {}, 'Then press Check again. ae does the rest.'))),
    button(S.open.checked ? 'Still can\'t. Check again' : 'Check again', () => { S.open.checked = true; draw(); }));
}
const stepLine = (words, more) => h('div', { class: 'act' }, h('button', { type: 'button', class: 'quiet', 'data-f': 'stepline', 'aria-expanded': String(Boolean(S.open.line)), onclick: () => { S.open.line = !S.open.line; draw(); } }, words, more && h('span', { class: 'chevron', 'aria-hidden': 'true' }, S.open.line ? ' ▴' : ' ▾')), more && S.open.line && more);

/* ---- the lead's chat and the plan beside it ---- */
function thread() {
  const at = S.at;
  return [
    h('div', { class: 'me' }, h('p', {}, at === 'noscreen' ? 'Let\'s plan an export of the room list to a file.' : 'Let\'s plan a way to total the tins I need per room.')),
    at === 'checked' && stepLine('Checked that the app can be seen', [picture(true), h('p', { class: 'quietline' }, 'Taken just now, as planning began.')]),
    at === 'noscreen' && h('p', { class: 'quietline' }, 'No screen in this project yet, so there is nothing to look at. ae sets that up when the first one appears.'),
    ['ask', 'trying', 'nostart', 'nodocker', 'nofetch'].includes(at) || S.kind === 'changed' && at === 'ask' ? h('div', { class: 'reply' }, h('p', {}, at === 'ask' ? 'Before I plan, agents have to be able to see the app. I\'ve read the project and found how.' : 'Before I plan, I\'m making sure agents can see the app.')) : null,
    cantHere() && warning(),
    at === 'ask' && question(),
    ['trying', 'passed', 'partly', 'nostart', 'nofetch'].includes(at) && h('p', { class: 'quietline said' }, 'You said yes to setting it up.'),
    at === 'trying' && progress(),
    (at === 'passed' || at === 'partly') && seen(at === 'partly'),
    FAILS[S.why] && at === S.why && failure(),
    ['passed', 'checked', 'noscreen', 'cant'].includes(at) && h('div', { class: 'reply' }, h('p', {}, at === 'noscreen' ? 'Two tickets. The plan is beside this.' : 'Three tickets. The plan is beside this.')),
    S.msgs.map(([who, words]) => h('div', { class: who === 'me' ? 'me' : 'reply' }, h('p', {}, words))),
  ];
}
const ready = () => ['passed', 'partly', 'checked', 'noscreen', 'cant'].includes(S.at);
function planSide() {
  const tickets = S.at === 'noscreen' ? ['Write the list to a file', 'Say where it went'] : ['Work out tins from wall size', 'Show the total for each room', 'Let you change the coverage of a tin'];
  return [h('header', {}, h('h2', {}, 'Plan'), narrow.matches && button('Close', () => { $('plan').classList.remove('open'); }, 'underlined shut')),
    h('div', { class: 'planned' }, h('p', { class: 'outcome' }, S.at === 'noscreen' ? 'You can take the room list with you.' : 'You see how many tins to buy, per room.'),
      h('ul', { class: 'points tickets' }, tickets.map((t) => h('li', {}, t))),
      button(S.agreed ? 'Started' : `Agree and start ${tickets.length} tickets`, () => { S.agreed = true; draw(); }, ready() ? 'btn yes' : 'btn', { disabled: !ready() || S.agreed }),
      !ready() && h('p', { class: 'muted' }, 'Can be started once agents can see the app.'))];
}
function chat() {
  const box = h('textarea', { placeholder: 'Write to the lead', 'aria-label': 'Write to the lead', 'data-f': 'say', oninput: (e) => { S.say = e.target.value; keep(); } });
  box.value = S.say || '';
  const send = () => { if (!(S.say || '').trim()) return; S.msgs.push(['me', S.say.trim()], ['lead', 'Noted. (This drawing has no real lead.)']); S.say = ''; draw(); };
  return [h('header', { class: 'chathead' }, narrow.matches && h('button', { type: 'button', class: 'back', 'aria-label': 'Back to Now', onclick: () => go('now') }, '‹'), h('h1', {}, P), h('nav', { class: 'chattabs', 'aria-label': 'Chats of this stream' }, h('button', { type: 'button', 'aria-current': 'page' }, 'Main')), h('span', { class: 'gap' }),
    narrow.matches && button('Plan', () => $('plan').classList.add('open'), 'underlined')),
    h('div', { class: 'talk' }, h('div', { class: 'column' }, thread())),
    h('div', { class: 'below' }, h('div', { class: 'box' }, box, h('div', { class: 'to' }, h('span', {}, 'To the lead'), h('button', { type: 'button', class: 'send', onclick: send }, h('span', { 'aria-hidden': 'true' }, '↑'), h('span', { class: 'unseen' }, 'Send')))))];
}

/* ---- Now ---- */
function nowScreen() {
  const row = (mark, name, words, open) => h('div', { class: 'nr' }, h('button', { type: 'button', class: 'nl', 'data-f': `now${name}${words}`, onclick: open }, h('span', { class: 'nm' }, mark), h('span', { class: 'nn' }, name), h('span', { class: 'nw' }, words)));
  const dot = h('span', { class: 'needsdot' }, h('span', { class: 'unseen' }, 'Needs you')), bang = h('span', { class: 'bang' }, '!');
  const fails = Boolean(FAILS[S.why]) && S.at === S.why;
  return [h('header', { class: 'nowhead' }, h('h1', {}, S.at === 'ask' ? '1 waits for you' : 'Nothing waits for you')),
    h('section', { class: 'group' }, h('h2', {}, P),
      S.at === 'ask' && row(dot, 'Setup', S.kind === 'changed' ? 'Start the app the new way?' : 'Set up the project?', () => go('chat')),
      fails && row(bang, 'Planning', 'Waits: agents can\'t see the app', () => go('chat')),
      S.at === 'trying' && row('◌', 'Setup', 'ae is trying it', () => go('chat')),
      cantHere() && row('·', 'Planning', 'Goes on, though no agent can look at screens here', () => go('chat')),
      ready() && !cantHere() && row('·', 'A plan', 'To agree, 3 tickets', () => go('chat')))];
}

/* ---- settings ---- */
const SETAT = { passed: 'ok', partly: 'ok', checked: 'ok', noscreen: 'noscreen', cant: 'cant', trying: 'trying', ask: 'asked', none: 'none', nostart: 'failed', nodocker: 'failed', nofetch: 'failed', main: 'ok' };
function howSetUp() {
  const at = SETAT[S.at], look = () => { tellLead('Please look at how the project is set up again.'); go('chat'); };
  const again = button('Have the lead look again', look);
  const line = (...words) => h('p', {}, words);
  if (at === 'none') return [line('Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once.'), button('Set it up now', () => { S.at = 'ask'; S.kind = 'all'; go('chat'); }, 'btn')];
  if (at === 'asked') return [line('The lead has found how. ', h('b', {}, 'It waits for your yes.')), button('Read and answer', () => go('chat'), 'btn yes')];
  if (at === 'trying') return [line('ae is trying it now.'), button('See how it goes', () => go('chat'))];
  if (at === 'failed') return [h('p', {}, h('span', { class: 'bang' }, '! '), h('b', {}, 'Agents can\'t see this app. '), FAILS[S.why][0], ' Planning here waits.'), h('div', { class: 'acts' }, button('See what to do', () => go('chat'), 'btn go'), button('Try again', () => { run(); go('chat'); }))];
  const noscreen = at === 'noscreen', cant = at === 'cant';
  return [
    h('dl', { class: 'found' },
      fact('Main branch', S.at === 'main' ? h('span', {}, h('select', { 'aria-label': 'Main branch', 'data-f': 'mainsel', onchange: (e) => { S.pending.main = e.target.value; S.saved = ''; draw(); } }, ['', 'trunk', 'release'].map((b) => h('option', { value: b, selected: b === (S.pending.main || '') }, b || 'Choose one'))), h('small', {}, h('b', { class: 'bad' }, 'It was main, which isn\'t there any more. Finished work waits until you choose.'))) : code(S.main)),
      fact('Gets a copy ready', code(FOUND.ready)),
      fact('Checked with', code(FOUND.check), h('small', {}, S.at === 'partly' ? '2 of 48 failed, today at 10:12' : 'Passed today at 10:12')),
      noscreen ? fact('The app', 'No screen yet. ae asks when the first one appears.') : [fact('Starts the app', code(FOUND.run), ' on port ', FOUND.port), fact('The browser gets', fileList(), h('small', {}, `${FOUND.mine} is your own data.`))]),
    cant ? line(h('b', {}, 'No agent can look at it on this laptop. '), 'Planning goes on. ', button('How to set it up', () => go('chat'), 'underlined'))
      : !noscreen && [picture(true), h('p', { class: 'hint' }, 'Seen today at 10:12. ae looks again each time planning starts.')],
    h('div', {}, again, h('p', { class: 'hint' }, 'To change anything here, tell the lead. It asks, and your yes counts from then.')),
  ];
}
const hint = (...w) => h('p', { class: 'hint' }, w);
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);
function choose(label, field, value, options, about, waits = true) {
  const now = S.pending[field] ?? value;
  return h('fieldset', { class: 'set' }, h('legend', { class: 'name' }, label, S.pending[field] != null && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), 'not saved')),
    h('div', { class: 'few' }, options.map(([v, words]) => h('label', {}, h('input', { type: 'radio', name: field, value: v, checked: v === now, 'data-f': field + v, onchange: () => { if (v === value) delete S.pending[field]; else S.pending[field] = v; S.saved = ''; S.asking = false; draw(); } }), h('span', {}, words)))), about && hint(about));
}
function projectForm() {
  const id = S.project, mine = id === P;
  if (!mine) return h('div', {}, !narrow.matches && h('h2', { class: 'pn' }, id), group('', hint('This one isn\'t part of the drawing. Pick paint-planner.')));
  return h('div', {}, !narrow.matches && h('h2', { class: 'pn' }, id),
    group('', choose('Its work', 'stays', S.stays, [['yes', 'stays on this laptop'], ['no', 'goes to GitHub']]),
      choose('Its tickets', 'tickets', S.tickets, [['files', 'files on this laptop'], ['github', 'GitHub Issues']], (S.pending.tickets || S.tickets) === 'github' && 'In someone/paint-planner, where the repo came from.')),
    group('How it\'s set up', howSetUp()));
}
const projectList = () => h('nav', { class: 'plist', 'aria-label': 'Projects' }, h('ul', {}, [P, ...OTHERS].map((id) => h('li', {}, h('button', { type: 'button', 'data-f': `set${id}`, class: `row${id === S.project && !narrow.matches ? ' on' : ''}`, onclick: () => go('settings', { project: id }) },
  h('span', { class: 'name' }, id, h('small', {}, id === P ? `${S.stays === 'yes' ? 'stays on this laptop' : 'goes to GitHub'}${SETAT[S.at] === 'failed' ? ', can\'t be seen' : SETAT[S.at] === 'asked' ? ', waits for your yes' : SETAT[S.at] === 'none' ? ', not set up yet' : ''}` : 'goes to GitHub')), narrow.matches && h('span', { 'aria-hidden': 'true' }, '›'))))));
const USUAL = { 'Claude Code': [['Everyday work', 'sonnet', 'medium'], ['Risky work', 'opus', 'high'], ['Reviews', 'by level', 'by level']], Codex: [['Everyday work', null, 'its own'], ['Risky work', null, 'high'], ['Reviews', null, 'medium']] };
function models() {
  if (!S.own) return group('Models and effort', h('p', {}, 'ae picks them by the level of each ticket. Risky work gets the stronger model and more effort.'), button('Choose them myself', () => { S.own = true; draw(); }));
  return group('Models and effort', Object.entries(USUAL).map(([tool, rows]) => h('div', { class: 'tool' }, h('h3', {}, tool), h('div', { class: 'grid' }, h('span', { class: 'col' }), h('span', { class: 'col' }, tool === 'Codex' ? '' : 'model'), h('span', { class: 'col' }, 'effort'),
    rows.map(([work, model, effort]) => {
      const pick = (part, usual, opts) => h('select', { 'aria-label': `${tool}, ${work}, ${part}`, 'data-f': tool + work + part, onchange: (e) => { S.models[tool + work + part] = e.target.value; draw(); } }, ['auto', ...opts].map((o) => h('option', { value: o, selected: o === (S.models[tool + work + part] || 'auto') }, o === 'auto' ? `auto (${usual})` : o)));
      return [h('span', { class: 'name' }, work), model ? pick('model', model, ['opus', 'sonnet', 'haiku']) : h('span', { class: 'none' }), pick('effort', effort, ['low', 'medium', 'high'])];
    })))), button('Go back to by level', () => { S.own = false; S.models = {}; draw(); }));
}
function general() {
  return [group('How ae looks', hint('Light or dark, as in Settings today.')),
    group('This laptop', h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, 'Agents at once'), h('input', { type: 'text', class: 'short', 'data-f': 'atonce', value: S.atonce || '3', oninput: (e) => { S.atonce = e.target.value; keep(); } }))),
      h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, 'Projects folder'), h('input', { type: 'text', 'data-f': 'folder', value: S.folder || '~/Projects', oninput: (e) => { S.folder = e.target.value; keep(); } }))),
      S.at === 'cant' && warning())];
}
function saveBar() {
  const keys = Object.keys(S.pending);
  if (S.asking) return h('div', { class: 'savebar ask2' }, h('div', { class: 'in' }, h('h3', {}, `${P}: Let its work go to GitHub?`), h('p', {}, 'Its branches are then pushed, and pull requests are opened. What has been pushed can\'t be taken back.'), h('div', { class: 'acts' }, button('Yes, and save', () => commit(true), 'btn yes'), button('No, go back', () => { S.asking = false; draw(); }))));
  if (!keys.length) return S.saved && h('div', { class: 'savebar' }, h('div', { class: 'in' }, h('div', { class: 'said' }, h('p', { role: 'status' }, h('b', {}, 'Saved.'), ' It counts from now.'))));
  return h('div', { class: 'savebar' }, h('div', { class: 'in' }, h('div', { class: 'said' }, h('p', { class: 'muted' }, 'Not saved yet.')), h('div', { class: 'acts' }, button('Put it back', () => { S.pending = {}; S.asking = false; draw(); }, 'btn quiet'), button('Save', () => commit(false), 'btn go', { disabled: S.pending.main === '' }))));
}
function commit(agreed) {
  if (S.pending.stays === 'no' && !agreed) { S.asking = true; draw(); return; }
  if (S.pending.main) S.at = 'passed';
  Object.assign(S, S.pending); S.pending = {}; S.asking = false; S.saved = 'yes'; draw();
}
function settings() {
  const deep = narrow.matches && S.tab === 'projects' && S.project;
  const body = S.tab === 'general' ? general() : S.tab === 'tools' ? [group('Reviews', hint('As in Settings today.')), models()] : narrow.matches ? (S.project ? projectForm() : projectList()) : h('div', { class: 'twoup' }, projectList(), projectForm());
  return [h('header', { class: 'sethead' }, narrow.matches && h('button', { type: 'button', class: 'back', 'aria-label': 'Back', onclick: () => (deep ? go('settings', { project: '' }) : go('now')) }, '‹'), h('h1', {}, deep ? S.project : 'Settings'),
    !deep && h('nav', { class: 'chattabs', 'aria-label': 'Settings' }, [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']].map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === S.tab && 'page', onclick: () => go('settings', { tab: id, project: id === 'projects' && !narrow.matches ? S.project || P : '' }) }, words)))),
    h('div', { class: 'scroll' }, h('div', { class: `column2${S.tab === 'projects' && !narrow.matches ? ' wide' : ''}` }, body)), h('div', { class: 'setfoot' }, S.tab === 'projects' && saveBar())];
}

/* ---- the frame ---- */
const toSettings = () => go('settings', { tab: 'projects', project: narrow.matches ? '' : P });
function side() {
  return [h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, h('li', {}, h('button', { type: 'button', class: 'row new' }, icon('plus'), h('span', { class: 'name' }, 'New'))), h('li', {}, h('button', { type: 'button', class: `row${S.place === 'now' ? ' on' : ''}`, 'data-f': 'gonow', onclick: () => go('now') }, h('span', { class: 'name' }, 'Now')))),
    [P, ...OTHERS].map((id) => h('section', {}, h('h3', {}, h('button', { type: 'button', class: 'pname', 'data-f': `side${id}`, onclick: () => id === P && go('chat') }, id)))),
    h('div', { class: 'foot' }, h('ul', {}, h('li', {}, h('button', { type: 'button', class: `row${S.place === 'settings' ? ' on' : ''}`, 'data-f': 'settings', onclick: toSettings }, h('span', { class: 'name' }, 'Settings')))))];
}
function tabs() {
  const tab = (label, ico, on, run_) => h('button', { type: 'button', class: on ? 'on' : '', 'data-f': `bar${label}`, onclick: run_ }, icon(ico), h('span', {}, label));
  return [h('div', { class: 'bar' }, tab('Now', 'now', S.place === 'now', () => go('now')), tab('Chats', 'chats', false, () => go('chat')), tab('Backlog', 'backlog', false, () => {}), tab('Settings', 'more', false, toSettings))];
}
function draw() {
  const at = document.activeElement, f = at?.getAttribute?.('data-f'), sel = at?.selectionStart, scroll = document.querySelector('.settings .scroll, .talk')?.scrollTop;
  const where = `${S.place}${S.tab}${S.project}${S.at}`, planOpen = $('plan').classList.contains('open');
  document.body.dataset.view = S.place === 'chat' ? 'chat' : S.place === 'settings' ? 'settings' : 'now';
  document.body.classList.toggle('planned', S.place === 'chat');
  const fill = (id, list) => $(id).replaceChildren(...[list].flat(9).filter(Boolean));
  fill('side', side()); fill('main', S.place === 'now' ? nowScreen() : []); fill('settings', S.place === 'settings' ? settings() : []);
  fill('chat', S.place === 'chat' ? chat() : []); fill('plan', S.place === 'chat' ? planSide() : []); fill('tabs', tabs());
  $('plan').classList.toggle('open', planOpen && S.place === 'chat');
  const pane = document.querySelector('.settings .scroll, .talk');
  if (pane && where === drawn && scroll != null) pane.scrollTop = scroll;
  else if (pane && S.place === 'chat') {
    // As a chat does, it shows the newest. Something taller than the room shows from its top.
    const last = [...pane.querySelectorAll('.asked, .did')].pop();
    pane.scrollTop = last && last.offsetHeight > pane.clientHeight ? pane.scrollTop + last.getBoundingClientRect().top - pane.getBoundingClientRect().top - 8 : pane.scrollHeight;
  }
  drawn = where;
  if (f) { const el = [...document.querySelectorAll('[data-f]')].find((one) => one.getAttribute('data-f') === f && !one.disabled); el?.focus({ preventScroll: true }); if (el && sel != null && 'selectionStart' in el && el.type !== 'radio') el.setSelectionRange?.(sel, sel); }
  keep();
}
let drawn = '';

/* ---- the states ---- */
function start(id) {
  clearTimeout(timer); S = fresh(); drawn = ''; $('plan').classList.remove('open');
  if (['nostart', 'nodocker', 'nofetch'].includes(id)) { S.at = S.why = id; }
  else if (['passed', 'partly', 'checked', 'noscreen', 'cant', 'trying'].includes(id)) S.at = id;
  else if (id === 'ask-app') S.kind = 'app';
  else if (id === 'changed') S.kind = 'changed';
  if (id === 'trying') S.step = 1;
  if (id === 'now') S.place = 'now';
  if (id.startsWith('set') || ['general', 'general-cant', 'tools'].includes(id)) {
    S.place = 'settings'; S.tab = id === 'tools' ? 'tools' : id.startsWith('general') ? 'general' : 'projects';
    S.at = { set: 'passed', 'set-none': 'none', 'set-asked': 'ask', 'set-trying': 'trying', 'set-failed': 'nostart', 'set-cant': 'cant', 'set-noscreen': 'noscreen', 'set-main': 'main', 'general-cant': 'cant' }[id] || 'passed';
    if (id === 'set-failed') S.why = 'nostart';
  }
  draw();
}
addEventListener('message', (e) => { if (e.data?.look) start(e.data.look === 'again' ? 'ask' : e.data.look); if (e.data?.mode) { forced = e.data.mode; showMode(); } });
narrow.addEventListener('change', () => draw());
computer.addEventListener('change', () => { showMode(); draw(); });
showMode(); draw();
if (S.at === 'trying') tick();
