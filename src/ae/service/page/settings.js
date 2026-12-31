// The settings: this laptop's, the AI tools' and each project's. ae keeps them in the same files as `ae setup` does.
// Nothing counts before it's saved. What the owner changed stays here until then, also while they're elsewhere on the page.

import * as api from './api.js';
import { $, button, fresher, h, redraw, say, spin, ui } from './kit.js';
import * as rules from './rules.js';
import { fetchTools } from './work.js';

let page; // what `page.js` gives
const { mode } = globalThis; // from `mode.js`, which runs before anything is drawn
export const begin = (given) => { page = given; mode.told = () => page.changed(); };

const LAPTOP = 'laptop'; // the others are projects, by their id
const TABS = [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']];
const TYPED = ['projects_folder', 'agents_at_once', 'check_command', 'tickets_repo', 'page_command', 'page_address', 'page_files', 'page_setup', 'page_listen', 'page_data']; // these aren't drawn again at each letter
const told = new Map(); // what ae has, as this page last read it
const edits = new Map(); // what the owner changed and hasn't saved, by field. Empty for answers that are fine as they are
let wrong = {}, trouble = '', failed = '', asking = null, saved = null, saving = false, elsewhere = new Map(); // `trouble` is with reading them, `failed` with saving

/* ---- what's there, and what's changed ---- */
const nameOf = (scope) => page.kept.projects.get(scope)?.name || '';
const valueOf = (scope, field) => edits.get(scope)?.[field] ?? told.get(scope)?.values[field];
const toolOf = (name) => told.get(LAPTOP).tools.find((one) => one.name === name);
const unsaved = () => edits.size > 0;
addEventListener('beforeunload', (e) => { if (unsaved()) e.preventDefault(); }); // the browser asks, as a reload would lose it

/** Whether work is on in that project, and so goes by what the owner said yes to then. */
const FIXED = ['stays', 'main', 'check_command', 'install_dependencies'];
const onIn = (id) => rules.switched(page.kept.decisions.values(), id).find((one) => rules.lastPart(one.about.repo) === page.kept.projects.get(id)?.settings);

async function read(scope) {
  try {
    told.set(scope, await (scope === LAPTOP ? api.get('settings') : api.get('project_settings', { project: scope })));
    const { why_not: none } = told.get(scope);
    elsewhere.delete(scope); trouble = none && edits.has(scope) ? `${nameOf(scope)}: ${none}` : '';
  } catch (error) { trouble = error.message || 'ae isn\'t running.'; }
  page.changed();
}
/** What's shown is read again each time, unless something in it was changed: then ae says when the file was too. */
function look() {
  const { tab, project } = ui.settings, scope = tab === 'projects' ? project : LAPTOP;
  if (scope && !edits.has(scope)) read(scope);
}
function change(scope, field, value) {
  if (saving) return; // the page doesn't take anything then either
  const now = { ...edits.get(scope), [field]: value }, at = told.get(scope);
  if (value === at.values[field]) delete now[field];
  if (field === 'stays' && value === 'yes') delete now.lead_may_merge_small_fixes; // on the laptop the owner approves every merge
  if (field === 'tickets') { // its own repo is what Setup begins with too
    if (value === 'files') delete now.tickets_repo; else if (!(now.tickets_repo ?? at.values.tickets_repo) && at.origin) now.tickets_repo = at.origin;
  }
  if (Object.keys(now).length || at.answered === false) edits.set(scope, now); else edits.delete(scope);
  if (wrong[scope]?.[field]) {
    delete wrong[scope][field];
    if (TYPED.includes(field)) { const box = $('setview').querySelector(`[data-f="${scope}${field}"]`); box.removeAttribute('aria-invalid'); box.removeAttribute('aria-describedby'); $('setview').querySelector(`[data-f="why${field}"]`)?.remove(); } // the rest stays, as they're typing
  }
  asking = null; saved = null; failed = '';
  if (TYPED.includes(field)) { drawBar(); drawTabs(); } else page.changed();
}
function putBack() {
  edits.clear(); elsewhere.clear(); wrong = {}; asking = null; saved = null; trouble = failed = '';
  forgetForm(); look(); page.changed();
  $('setname').focus({ preventScroll: true }); // the button is gone
}

/* In words, for what's to be saved and what was */
const WORK = [['everyday', 'Everyday work', 'Leads, and whoever builds. Most tickets are this.'], ['risky', 'Risky work', 'A mistake there could expose secrets, lose work or data, or merge or delete the wrong thing.'], ['reviews', 'Reviews', 'Whoever checks finished work. Left on auto, it goes by the level of the work.']];
const NAMES = { tool: 'The leads\' AI tool', projects_folder: 'Projects folder', agents_at_once: 'Agents at once', stays: 'Its work', main: 'Its main branch', tickets: 'Its tickets', tickets_repo: 'The repo for its tickets', check_command: 'Command that checks it', install_dependencies: 'Install dependencies', copy_env_files: 'Copy .env files', lead_may_merge_small_fixes: 'The lead merges small fixes', page_command: 'Command that starts its page', page_address: 'Where its page answers', page_files: 'Files its page needs', page_setup: 'Command that fetches what its page needs', page_listen: 'How its command takes the address and port', page_data: 'Which files are your data', reviewers: 'Who reviews', review_out: 'When the reviewer is out of usage' };
const OUT = { next: 'use the next one', wait: 'wait for it' };
const PERMISSIONS = { ask: 'ask me', auto: 'auto' };
function called(field) {
  if (NAMES[field]) return NAMES[field];
  const [tool, work, part] = field.split('.');
  return `${toolOf(tool)?.label || tool}: ${work === 'permissions' ? 'permissions' : `${WORK.find(([id]) => id === work)[1].toLowerCase()}, ${part}`}`;
}
function inWords(scope, field, value) {
  if (field === 'tool') return toolOf(value)?.label || value;
  if (field === 'reviewers') return value.split(',').map((one) => toolOf(one)?.label || one).join(', then ');
  if (field === 'review_out') return OUT[value] || value;
  if (field === 'stays') return value === 'yes' ? 'stays on this laptop' : told.get(scope).on_github ? 'goes to GitHub' : 'may be pushed';
  if (field === 'tickets') return value === 'github' ? 'GitHub Issues' : 'files on this laptop';
  if (field.endsWith('permissions')) return PERMISSIONS[value] || value;
  return value || 'none';
}
const line = (scope, field, was, now) => ({ field, what: `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${called(field)}`, was: inWords(scope, field, was), now: inWords(scope, field, now) });
const pending = () => [...edits].flatMap(([scope, all]) => {
  const list = Object.entries(all).map(([field, value]) => line(scope, field, told.get(scope).values?.[field] ?? '', value));
  return list.length ? list : [{ what: `${nameOf(scope)}: the answers as they are` }];
});
const drawLines = (list) => h('ul', { class: 'lines' }, list.map((one) => h('li', {}, one.what, one.now && [': ', h('span', { class: 'muted' }, one.was), ' > ', h('b', {}, one.now)])));

/* ---- saving ---- */
/** Everything that was changed. What ae has to ask first is asked, and what's wrong stays here with why. */
async function save(agreed = {}) {
  if (saving || ui.down) return;
  saving = true; asking = null; failed = ''; wrong = {};
  const done = saved?.going ? saved.list : [];
  saved = null; page.changed();
  let tools = false;
  try {
    for (const [scope, changed] of [...edits]) {
      const was = told.get(scope), given = { mark: was.mark, changed };
      const got = await (scope === LAPTOP ? api.post('save_settings', given) : api.post('save_project', { project: scope, agreed: agreed[scope] || [], ...given }));
      if (got.wrong) { wrong[scope] = got.wrong; continue; }
      if (got.elsewhere) { elsewhere.set(scope, got.elsewhere); continue; }
      if (got.asks) { asking = { scope, question: got.asks.find((one) => !(agreed[scope] || []).includes(one)), agreed }; break; }
      if (got.why_not) { failed = `${nameOf(scope)}: ${got.why_not}`; continue; }
      const values = got.now.values || {}, fields = Object.keys(values).filter((field) => values[field] !== was.values?.[field]), list = fields.map((field) => ({ ...line(scope, field, was.values?.[field] ?? '', values[field] ?? ''), later: scope !== LAPTOP && onIn(scope) && FIXED.includes(field) ? nameOf(scope) : '' }));
      done.push(...(list.length ? list : Object.keys(changed).length ? [{ same: true, what: `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}nothing was different` }] : [{ what: `${nameOf(scope)}: the answers as they are` }]));
      told.set(scope, got.now); edits.delete(scope);
      if (scope === LAPTOP) { tools = true; for (const one of [...told.keys()]) if (one !== LAPTOP && !edits.has(one)) told.delete(one); } // they may be in another folder now
    }
  } catch (error) {
    if (error instanceof api.Down || error instanceof api.Locked) { ui.ready = false; ui.down = error instanceof api.Down ? 'down' : 'locked'; }
    failed = error.message || 'ae isn\'t running.';
  }
  saving = false;
  if (done.length) saved = { list: done, going: Boolean(asking) };
  if (tools) await fetchTools(); // what's proposed can be given to another agent, with these
  forgetForm();
  const first = Object.keys(wrong)[0];
  if (first && ui.settings) ui.settings = { ...ui.settings, ...(first === LAPTOP ? { tab: /^(projects_folder|agents_at_once)$/.test(Object.keys(wrong[first])[0]) ? 'general' : 'tools' } : { tab: 'projects', project: first }) };
  if (ui.settings) look();
  page.changed();
  if (!ui.settings) return;
  page.noteAddress(true);
  if (asking) $('setbar').querySelector('h3')?.focus({ preventScroll: true });
  else if (first) $('setview').querySelector('[aria-invalid="true"]')?.focus();
  else {
    keepPlace();
    if (saved) page.say(`Saved. ${saved.list.map((one) => one.what).join('. ')}. ${whenItCounts()}`);
  }
}
/** For the keyboard, once the button that was pressed is gone or can't be pressed. */
function keepPlace() {
  const again = unsaved() && !elsewhere.size && !ui.down;
  ((again && $('setbar').querySelector('[data-f="savesettings"]')) || $('setname')).focus({ preventScroll: true });
}
const AT_ONCE = ['projects_folder', 'agents_at_once', 'tickets', 'tickets_repo', 'page_command', 'page_address', 'page_files', 'page_setup', 'page_listen', 'page_data']; // ae reads these anew each time
function whenItCounts() {
  const list = saved.list.filter((one) => !one.same), now = list.filter((one) => AT_ONCE.includes(one.field)), later = [...new Set(list.map((one) => one.later).filter(Boolean))];
  if (list.length && list.every((one) => one.field === 'reviewers' || one.field === 'review_out')) return 'It counts from the next review.';
  const rest = list.some((one) => !one.later && !AT_ONCE.includes(one.field));
  return [now.length > 0 && `This counts at once, also for what's open: ${now.map((one) => one.what).join('; ')}.`,
    later.length > 0 && `Work is on in ${later.join(' and ')}, and goes by your yes from then. What you changed about how it's done there counts once you switch work off and on again.`,
    rest && `${now.length || later.length ? 'The rest' : 'It'} counts for what starts from now on.`].filter(Boolean).join(' ');
}
const agree = () => { const { scope, question, agreed } = asking; save({ ...agreed, [scope]: [...agreed[scope] || [], question] }); };

/* ---- drawing ---- */
const forgetForm = () => { fresher('settings', Math.random()); };
const why = (scope, field) => { const words = wrong[scope]?.[field]; return words && h('p', { class: 'wrongly', role: 'alert', id: `why-${field}`, 'data-f': `why${field}` }, words); };
const faulty = (scope, field) => ({ 'aria-invalid': wrong[scope]?.[field] ? 'true' : null, 'aria-describedby': wrong[scope]?.[field] ? `why-${field}` : null });
const hint = (...words) => h('p', { class: 'muted' }, words);

function text(scope, field, label, about, more = {}) {
  const box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, oninput: () => change(scope, field, box.value) });
  box.value = valueOf(scope, field);
  return h('div', { class: 'one' }, h('label', {}, h('span', {}, label), box), why(scope, field), about && hint(about));
}
function pick(scope, field, label, options, more = {}) {
  const now = valueOf(scope, field), box = h('select', { 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, onchange: () => change(scope, field, box.value) }, options.map(([value, words]) => h('option', { value, selected: value === now }, words)));
  box.value = now;
  return h('label', {}, h('span', {}, label), box);
}
/** One of a few, all of them in sight. `options` has [value, words, whether it can't be chosen] for each. */
function choose(scope, field, label, options, ...about) {
  const now = valueOf(scope, field);
  return h('fieldset', { class: 'one', ...faulty(scope, field) }, h('legend', {}, label), h('div', { class: 'few' }, options.map(([value, words, off]) => h('label', { class: off ? 'off' : '' },
    h('input', { type: 'radio', name: `${scope}${field}`, value, checked: value === now, disabled: Boolean(off), 'data-f': `${scope}${field}${value}`, onchange: () => change(scope, field, value) }), h('span', {}, words)))), why(scope, field), about.filter(Boolean).map((one) => hint(one)));
}
function tick(scope, field, label, about, off = false) {
  const on = valueOf(scope, field) === 'yes' && !off;
  return h('div', { class: 'one' }, h('label', { class: `tick${off ? ' off' : ''}` }, h('input', { type: 'checkbox', checked: on, disabled: off, 'data-f': `${scope}${field}`, ...faulty(scope, field), onchange: () => change(scope, field, on ? 'no' : 'yes') }), h('span', { class: 'box', 'aria-hidden': 'true' }, on ? '[x]' : '[ ]'), h('span', {}, label)), why(scope, field), about && hint(about));
}
const box = (head, ...inside) => h('section', { class: 'pane' }, h('h3', {}, head), inside);
const terminalOnly = (about, ...inside) => h('div', { class: 'terminal' }, h('h4', {}, 'Only for agents in a terminal'), hint(about), inside);
const code = (words) => h('code', {}, words);

/** The one choice that isn't saved with the rest: it counts at once, and each browser keeps its own. `mode.js` has it. */
const MODES = [['dark', 'dark'], ['light', 'light'], ['system', 'like this computer']];
function looks() {
  const { chosen } = mode;
  return box('How ae looks', h('fieldset', { class: 'one' }, h('legend', {}, 'Light or dark'), h('div', { class: 'few' }, MODES.map(([value, words]) => h('label', {},
    h('input', { type: 'radio', name: 'mode', value, checked: value === chosen, 'data-f': `mode${value}`, onchange: () => mode.choose(value) }), h('span', {}, words)))),
  h('p', { class: 'muted', role: 'status' }, `${chosen === 'system' ? `It's ${mode.now()} now, as this computer is, and changes when that does.` : 'It counts at once, without saving.'} Each browser keeps its own.`)));
}
function general() {
  const { most, folder_note: note } = told.get(LAPTOP);
  return [looks(), h('div', { class: 'two' }, box('This laptop',
    text(LAPTOP, 'projects_folder', NAMES.projects_folder, ['Where your repos are. The whole path, or one that starts with ~. It counts at once, also for work that\'s going, and ae doesn\'t move your repos there.', note && ` ${note}`]),
    text(LAPTOP, 'agents_at_once', NAMES.agents_at_once, `How many pieces of work go on at once, over all projects. More than ${most} counts as ${most} here. It counts at once, and nothing that goes on is stopped. In a terminal it's for each project.`, { inputmode: 'numeric' })),
  box('What\'s elsewhere', h('dl', {},
    h('dt', {}, 'Alerts on your desktop'), h('dd', {}, 'At the top right of the first page. Each browser keeps its own.'),
    h('dt', {}, 'Whether work is on'), h('dd', {}, 'At the top of each project.'),
    h('dt', {}, 'cmux and other terminals'), h('dd', {}, 'In a terminal: ', code('ae setup'), '. It changes the same settings as these pages, but doesn\'t know Codex.'))))];
}

const isOpen = (one) => ['starting', 'ready', 'working'].includes(one.state);
/** The projects with a lead that began before now, and so keeps what it began with. */
function openLeads() {
  const last = new Map();
  for (const one of page.kept.sessions.values()) last.set(one.conversation, one);
  return [...last.values()].filter(isOpen).map((one) => nameOf(page.kept.conversations.get(one.conversation)?.project)).filter(Boolean);
}
function tools() {
  const { tools: all } = told.get(LAPTOP), leads = openLeads(), chosen = toolOf(valueOf(LAPTOP, 'tool'));
  return [h('div', { class: 'pane' }, choose(LAPTOP, 'tool', NAMES.tool, all.map((one) => [one.name, `${one.label}${one.there ? '' : ' (not on this laptop)'}`, !one.there && one !== chosen]),
    'Leads run on it, and whoever builds, unless the lead proposes another. Who reviews is set below.',
    chosen && !chosen.there && `${chosen.label} isn't on this laptop. ${chosen.install}`,
    chosen && !chosen.terminal && ['With this, ', code('ae'), ` in a terminal can't open agents: it has no ${chosen.label} yet. And saving in `, code('ae setup'), ' puts Claude Code back here.'],
    leads.length > 0 && ['It all counts for what starts from now on. ', leads.length === 1 ? 'This lead is open and keeps what it began with: ' : 'These leads are open and keep what they began with: ', h('b', {}, leads.join(', ')), '. For a new one, go there and type ', code('/fresh'), '. Work you approved keeps what you approved.'])),
  whoReviews(),
  h('div', { class: 'two' }, all.map(drawTool))];
}
/** Who reviews, in the owner's order, and what a review does when the first one is out of usage. */
function whoReviews() {
  const gone = !toolOf('codex')?.there, order = gone ? ['claude', 'codex'] : valueOf(LAPTOP, 'reviewers').split(','), out = valueOf(LAPTOP, 'review_out');
  const label = (tool) => toolOf(tool)?.label || tool, [a, b] = order.map(label);
  const swap = (tool) => {
    const next = [...order].reverse();
    say(`${label(tool)} is now ${next.indexOf(tool) + 1} of 2.`);
    change(LAPTOP, 'reviewers', next.join(','));
  };
  const rows = order.map((tool, i) => {
    const off = gone && tool === 'codex';
    const grip = !gone && h('button', { type: 'button', class: 'grip', 'data-f': `grip${tool}`, 'aria-label': `Move ${label(tool)}, ${i + 1} of 2. Drag, or press the up and down arrows.`,
      onkeydown: (e) => {
        if (e.key !== 'ArrowUp' && e.key !== 'ArrowDown') return;
        e.preventDefault();
        if ((e.key === 'ArrowUp') === (i === 1)) swap(tool);
      } }, h('span', { 'aria-hidden': 'true' }, '≡'));
    const row = h('li', { class: gone ? 'fixed' : '', onpointerdown: gone ? null : (e) => drag(row, rows.find((one) => one !== row), e, () => swap(tool)) },
      grip, h('b', {}, off ? '' : `${i + 1}. `, label(tool)), h('span', { class: 'muted' }, off ? 'not on this laptop' : i === 0 ? 'reviews' : out === 'wait' && !gone ? 'not used' : 'if it\'s out'));
    return row;
  });
  const when = choose(LAPTOP, 'review_out', NAMES.review_out, [['next', 'Use the next one', gone], ['wait', 'Wait for it', gone]],
    gone ? 'Codex isn\'t on this laptop, so Claude Code reviews, in a new session. There is no one to wait for.'
      : out === 'wait' ? `A review waits until ${a}'s usage limit resets, then goes on by itself.`
        : `${a} reviews. While its usage limit is reached, ${order[1] === 'claude' ? `a new ${b}` : b} reviews instead, one that didn't build the work, with its Reviews model and effort below. Risky work waits for ${a}.`);
  if (gone) for (const one of when.querySelectorAll('input')) one.removeAttribute('checked');
  return h('div', { class: 'pane reviewing' }, h('fieldset', { class: 'one' }, h('legend', {}, 'Who reviews, in this order'), h('ol', { class: 'order' }, rows),
    !gone && hint('Drag to change the order, or pick a row’s ≡ and press the up and down arrows.')), when);
}
/** A row is dragged over the other one. The mouse takes it anywhere, a finger only by its grip, so the page still scrolls. */
function drag(row, other, e, done) {
  if (e.button !== 0 || (e.pointerType !== 'mouse' && !e.target.closest('.grip'))) return;
  const gap = other.offsetTop - row.offsetTop, from = e.clientY;
  let past = false;
  row.setPointerCapture?.(e.pointerId);
  const move = (m) => {
    const by = Math.max(Math.min(0, gap), Math.min(Math.max(0, gap), m.clientY - from));
    past = Math.abs(by) > Math.abs(gap) / 2;
    row.classList.add('lift');
    row.style.transform = `translateY(${by}px)`;
    other.style.transform = past ? `translateY(${-gap}px)` : '';
  };
  const end = (u) => {
    row.onpointermove = row.onpointerup = row.onpointercancel = null;
    if (past && u.type === 'pointerup') return done();
    row.classList.remove('lift');
    row.style.transform = other.style.transform = '';
  };
  row.onpointermove = move;
  row.onpointerup = row.onpointercancel = end;
}
function drawTool(tool) {
  const rows = (ids) => WORK.filter(([id]) => ids.includes(id)).map(([id, label, about]) => {
    const part = (name, offered) => pick(LAPTOP, `${tool.name}.${id}.${name}`, name, [...new Set([...offered, told.get(LAPTOP).values[`${tool.name}.${id}.${name}`]])].map((one) => [one, one]));
    return h('fieldset', { class: 'one' }, h('legend', {}, label), h('div', { class: 'pair' }, part('model', tool.models), part('effort', tool.efforts)), why(LAPTOP, `${tool.name}.${id}.model`), why(LAPTOP, `${tool.name}.${id}.effort`), hint(about));
  });
  const permissions = `${tool.name}.permissions`;
  return box(`${tool.label}${tool.there ? '' : ' (not on this laptop)'}`, rows(['everyday', 'risky', 'reviews']),
    hint(`${tool.name === 'claude' ? 'With auto, everyday work gets sonnet and risky work gets opus.' : `With auto, ${tool.label} chooses itself.`}${tool.models.length === 1 ? ' ae can\'t look up which models it has, so there\'s nothing else to choose.' : ''}`),
    tool.terminal && terminalOnly('No agent of this app goes by these.',
      choose(LAPTOP, permissions, 'Permissions', [['ask', 'ask me'], ['auto', 'auto']], valueOf(LAPTOP, permissions) === 'auto' ? 'It decides what is safe, and asks about the rest.' : 'It asks before it changes files or runs commands.')));
}

function drawProjects() {
  const all = [...page.kept.projects.values()], { project } = ui.settings;
  if (!all.length) return hint('There are no projects yet.');
  return h('div', { class: 'two listed' }, h('nav', { 'aria-label': 'Projects' }, h('ul', {}, all.map((one) => h('li', {}, h('button', { type: 'button', 'data-f': `set${one.id}`, 'aria-current': one.id === project && 'true', onclick: () => goTo('projects', one.id) }, h('span', { 'aria-hidden': 'true' }, one.id === project ? '▣' : '□'), h('span', {}, one.name, edits.has(one.id) && h('small', {}, 'not saved'))))))), project ? drawProject(project) : h('p', { class: 'muted' }, 'Choose a project.'));
}
function drawProject(id) {
  const at = told.get(id), name = nameOf(id);
  if (!at) return box(name, trouble ? hint(trouble) : h('p', { class: 'muted' }, spin(), ' Looking at it.'));
  if (at.why_not) return box(name, hint(at.why_not));
  const stays = valueOf(id, 'stays') === 'yes', github = valueOf(id, 'tickets') === 'github', on = onIn(id)?.about;
  const only = stays ? 'While its work stays here, you approve every merge.' : !at.has_gh ? 'The lead can\'t merge without gh.' : 'In this app it changes nothing: here ae merges what is reviewed and checked.';
  return box(name,
    at.answered === false && h('div', { class: 'first' }, h('p', {}, 'These have no answers from you yet. What\'s here is a suggestion.'), !edits.has(id) && button('Use them as they are', () => { edits.set(id, {}); saved = null; forgetForm(); page.changed(); }, 'solid')),
    on && h('div', { class: 'first' }, h('p', {}, h('b', {}, 'Work is on here, and goes by your yes from then: '), on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub', `, into ${on.into}, `, on.checks ? ['checked with ', code(on.checks)] : 'without checks', on.setup ? [', got ready with ', code(on.setup)] : ', with nothing to get it ready', '. What you change here about its work, its main branch, its checks or its dependencies counts once you switch work off and on again, at the top of the project. Only one thing counts at once: if it stays on this laptop, ae pushes nothing.')),
    choose(id, 'stays', NAMES.stays, [['yes', 'stays on this laptop'], ['no', at.on_github ? 'goes to GitHub' : 'may be pushed', !at.may_leave]], !at.may_leave && 'It has no copy anywhere else, so it can only stay here.'),
    stays && h('div', { class: 'one' }, pick(id, 'main', NAMES.main, (at.branches.length ? at.branches : [at.values.main]).map((one) => [one, one])), why(id, 'main'), hint('Finished work goes there.', at.gone && ` It was ${at.gone}, which isn't there any more.`)),
    choose(id, 'tickets', NAMES.tickets, [['files', 'files on this laptop', !at.has_gh && github], ['github', 'GitHub Issues', !at.has_gh]], !at.has_gh && 'GitHub Issues need gh, which isn\'t on this laptop or doesn\'t run.', at.has_gh && 'Tickets it has now stay where they are. They don\'t move along. It counts at once, also for a lead that\'s open. It can\'t be changed while work or ticket changes go by the ones it has.'),
    github && text(id, 'tickets_repo', NAMES.tickets_repo, 'As owner/name. Saving tries it, and asks you before agents use it.', { placeholder: at.origin || 'someone/shop' }),
    text(id, 'check_command', NAMES.check_command, 'Such as its tests. Saving it runs nothing. The lead proposes it when it asks you to switch work on.'),
    text(id, 'page_command', NAMES.page_command, 'It starts the page, so agents can see and click it. It runs in a shut container that has Python, Node and git, with a copy of the files that you name below. Saving it runs nothing.', { placeholder: 'python3 demo.py' }),
    text(id, 'page_address', NAMES.page_address, 'On the laptop itself, with its port.', { placeholder: 'http://127.0.0.1:8000/' }),
    text(id, 'page_files', NAMES.page_files, 'Files and folders in the project, with a comma between them, data too. What you name goes in also where git doesn\'t track it, and nothing else of the project does. Files that usually hold secrets stay out.', { placeholder: 'demo.py, web, fixtures' }),
    text(id, 'page_setup', NAMES.page_setup, ['Only if its page needs packages. It runs when you type ', code('ae screens set-up'), ', or when you say yes to a lead, with the internet, over what\'s committed in its main folder. What it puts in node_modules, .venv or the system is there for the page later.'], { placeholder: 'npm ci' }),
    text(id, 'page_data', NAMES.page_data, 'Only for a walkthrough\'s pictures. Files and folders, with a comma between them. ae pictures the page on a copy of them, so nothing real changes. Without Docker, the command also has to start the page without them, with made-up data.', { placeholder: 'data' }),
    text(id, 'page_listen', NAMES.page_listen, 'Only for a walkthrough\'s pictures on a Mac without Docker. It\'s added to the command that starts its page, and has to make it listen on that address only.', { placeholder: '--host {address} --port {port}' }),
    tick(id, 'install_dependencies', 'Install dependencies in each new worktree', 'The lead proposes that too when it asks you to switch work on.'),
    terminalOnly('No agent of this app goes by these.', tick(id, 'copy_env_files', 'Copy .env files into each new worktree', 'This app never does: they stay out of an agent\'s folder.'),
      tick(id, 'lead_may_merge_small_fixes', 'The lead may merge small fixes without asking you', only, stays || !at.has_gh)));
}

function drawTabs() {
  const { tab } = ui.settings, touched = { general: false, tools: false, projects: false };
  for (const [scope, all] of edits) if (scope !== LAPTOP) touched.projects = true; else for (const field of Object.keys(all)) touched[/^(projects_folder|agents_at_once)$/.test(field) ? 'general' : 'tools'] = true;
  if (fresher('settabs', [tab, touched])) redraw($('settabs'), TABS.map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === tab && 'page', onclick: () => goTo(id) }, words, touched[id] && h('span', { class: 'dot' }, ' *', h('span', { class: 'unseen' }, 'not saved')))));
}
function drawBar() {
  const list = pending(), down = Boolean(ui.down), faults = Object.values(wrong).reduce((sum, one) => sum + Object.keys(one).length, 0);
  if (!fresher('setbar', [list, asking, saved, saving, trouble, failed, faults, down, [...elsewhere]])) return;
  if (asking) {
    const [head, ...rest] = asking.question.split('\n').sort((a, b) => b.endsWith('?') - a.endsWith('?'));
    redraw($('setbar'), h('div', { role: 'group', 'aria-label': head }, h('h3', { tabindex: '-1' }, `${nameOf(asking.scope)}: ${head}`), rest.map((one) => h('p', {}, one)),
      h('div', { class: 'do' }, button('Yes, and save', agree, 'solid yes', { disabled: down }), button('No, go back', () => { asking = null; page.changed(); keepPlace(); }, 'solid'))));
    return;
  }
  redraw($('setbar'), h('div', { class: 'said' },
    down && h('p', { class: 'bad' }, 'ae isn\'t running. What you changed stays here, and can be saved once it\'s back.'),
    failed && !down && h('p', { class: 'bad', role: 'alert' }, `Not saved. ${failed}`),
    trouble && !down && h('p', { class: 'bad', role: 'alert' }, `ae couldn't read them. ${trouble}`),
    [...elsewhere].map(([scope, words]) => h('p', { class: 'bad', role: 'alert' }, `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${words} `, button('Read them again', () => { forgetForm(); read(scope); }, 'plain', { 'data-f': `read${scope}` }))),
    faults > 0 && h('p', { class: 'bad' }, `Not saved. Put right what's marked, and save again.`),
    saved && [h('p', { role: 'status' }, h('b', {}, 'Saved.'), ` ${whenItCounts()}`), drawLines(saved.list)],
    list.length > 0 ? [h('p', { class: 'muted' }, 'Not saved yet:'), drawLines(list)] : !saved && !trouble && !failed && h('p', { class: 'muted' }, 'Nothing changed.')),
  h('div', { class: 'do' }, list.length > 0 && button('Put it back', putBack, 'plain', { disabled: saving }), button(saving ? 'Saving...' : 'Save', () => save(), 'solid yes', { disabled: saving || down || !list.length || elsewhere.size > 0, 'data-f': 'savesettings' })));
}
/** The button at the top, and all of it if it's open. */
export function draw() {
  const press = $('prefs');
  if (fresher('prefs', [unsaved(), Boolean(ui.settings)])) { press.textContent = unsaved() ? 'settings: not saved' : 'settings'; press.setAttribute('aria-current', ui.settings ? 'page' : 'false'); }
  if (!ui.settings) { saved = null; return; }
  const { tab, project } = ui.settings, scope = tab === 'projects' ? project : LAPTOP;
  $('setview').inert = saving; // what's typed while it saves would be lost
  drawTabs(); drawBar();
  const typed = (all) => Object.fromEntries(Object.entries(all || {}).filter(([field]) => !TYPED.includes(field)));
  const sig = [tab, project, told.get(scope), typed(edits.get(scope)), wrong[scope], trouble, tab === 'general' && [mode.chosen, mode.now()], tab === 'tools' && openLeads(), tab === 'projects' && [[...page.kept.projects.values()].map((one) => [one.id, one.name, edits.has(one.id)]), project && rules.switched(page.kept.decisions.values(), project).map((one) => one.id)]];
  if (!fresher('settings', sig)) return;
  redraw($('setview'), h('div', { class: 'page' }, tab === 'projects' ? drawProjects() : !told.get(LAPTOP) ? h('p', { class: 'muted' }, trouble || [spin(), ' Looking at what\'s on this laptop.']) : tab === 'tools' ? tools() : general()));
}

/* ---- going there ---- */
export function goTo(tab, project = '') {
  const known = page.kept.projects, id = tab === 'projects' ? (known.has(project) ? project : ui.settings?.project || known.keys().next().value || '') : '';
  page.goSettings({ tab: TABS.some(([one]) => one === tab) ? tab : 'general', project: id });
  look();
}
export function key(e) { if (e.key === 'Escape') { e.preventDefault(); page.leaveSettings(); } }
$('prefs').onclick = () => goTo('general');
$('setback').onclick = () => page.leaveSettings();
