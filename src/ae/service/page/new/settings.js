// Settings on the new screens: this laptop's, the AI tools' and each project's. ae keeps them in the same files as
// `ae setup` does. Nothing counts before it's saved, and what the owner changed stays here until then, also while they're
// on another screen. What's saved is only what was changed, so what isn't on this screen stays as it was.

import * as api from '../api.js';
import * as alerts from './alerts.js';
import { $, button, fresher, h, redraw, say, when } from '../kit.js';
import { lastPart, seeing, switched, tried } from '../rules.js';
import { route } from './chat-rules.js';
import * as health from './health.js';
import * as says from './now-rules.js';
import * as setup from './setup.js';
import * as allowed from './work-settings.js';

const LAPTOP = 'laptop'; // the others are projects, by their id
const TABS = [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects']];
const GENERAL = /^(projects_folder|agents_at_once)$/;
const TYPED = ['projects_folder', 'agents_at_once']; // the form isn't drawn again at each letter
const WORK = [['everyday', 'Everyday work', 'Leads, and whoever builds. Most tickets are this.'], ['risky', 'Risky work', 'A mistake there could expose secrets, lose work or data, or merge or delete the wrong thing.'], ['reviews', 'Reviews', 'Whoever checks finished work. Left on auto, it goes by the level of the work.']];
/** What `auto` gets you, as `ae.settings.USUAL` has it. Other tools choose for themselves. */
const USUAL = { claude: { everyday: { model: 'sonnet', effort: 'medium' }, risky: { model: 'opus', effort: 'high' } } };

let chooses = false; // the owner asked to choose models themselves
const told = new Map(); // what ae has, as this page last read it
const edits = new Map(); // what the owner changed and hasn't saved, by field. Empty for answers that are fine as they are
const moved = new Map(); // how often each was changed or saved, so that a read that began before doesn't count
let page; // what `page.js` gives
let shown = '', wrong = {}, trouble = '', failed = '', asking = null, saved = null, saving = false, elsewhere = new Map(); // `trouble` is with reading them, `failed` with saving

export const unsaved = () => edits.size > 0;
export const shutAsk = () => allowed.shut();
addEventListener('beforeunload', (e) => { if (unsaved()) e.preventDefault(); }); // the browser asks, as a reload would lose it
const narrow = () => matchMedia('(max-width: 899px)').matches;

/* ---- what's there, and what's changed ---- */
const nameOf = (scope) => page.kept.projects.get(scope)?.name || '';
const valueOf = (scope, field) => edits.get(scope)?.[field] ?? told.get(scope)?.values[field];
const toolOf = (name) => told.get(LAPTOP).tools.find((one) => one.name === name);
const codexGone = () => !toolOf('codex')?.there;
const labelOf = (name) => toolOf(name)?.label || name;
/** The owner's yes under which work is on in that project, if it is. */
const onIn = (id) => {
  const all = switched(page.kept.decisions.values(), id), named = page.kept.projects.get(id)?.settings;
  return named ? all.find((one) => lastPart(one.about.repo) === named) : all.find((one) => one.about.page_command) || all[0];
};

const touch = (scope) => moved.set(scope, (moved.get(scope) || 0) + 1);
const reading = new Set();
async function read(scope, quiet = false) {
  if (reading.has(scope)) return;
  reading.add(scope);
  const was = moved.get(scope);
  try {
    const got = await (scope === LAPTOP ? api.get('settings') : api.get('project_settings', { project: scope }));
    if (moved.get(scope) !== was) { reading.delete(scope); return; } // it would move what the change was made on
    told.set(scope, got);
    const { why_not: none } = got;
    elsewhere.delete(scope);
    if (!quiet) trouble = none && edits.has(scope) ? `${nameOf(scope)}: ${none}` : '';
  } catch (error) { if (!quiet) trouble = error.message || 'ae isn\'t running.'; }
  reading.delete(scope);
  page.draw();
}

/** What's shown is read again as it's opened, unless something in it was changed: then ae says when the file was too. */
function look(tab, project) {
  const scope = tab === 'projects' ? project : LAPTOP;
  if (scope && !edits.has(scope)) read(scope);
  if (tab !== 'projects') return;
  if (project) allowed.look(project);
  if (!told.has(LAPTOP)) read(LAPTOP, true);
  for (const id of page.kept.projects.keys()) if (id !== project && !edits.has(id)) read(id, true); // how each stands
}

function change(scope, field, value) {
  if (saving) return; // the page doesn't take anything then either
  touch(scope);
  const now = { ...edits.get(scope), [field]: value }, at = told.get(scope);
  if (value === at.values[field]) delete now[field];
  if (field === 'tickets') { // its own repo is what Setup begins with too
    if (value === 'files') delete now.tickets_repo; else if (!(now.tickets_repo ?? at.values.tickets_repo) && at.origin) now.tickets_repo = at.origin;
  }
  if (Object.keys(now).length || at.answered === false && edits.has(scope)) edits.set(scope, now); else edits.delete(scope);
  if (wrong[scope]) delete wrong[scope][field];
  asking = null; saved = null; failed = '';
  page.draw();
}

function putBack() {
  edits.clear(); elsewhere.clear(); wrong = {}; asking = null; saved = null; trouble = failed = '';
  shown = ''; // read again
  page.draw();
  $('sethead').querySelector('h1')?.focus({ preventScroll: true }); // the button is gone
}

/* ---- in words, for what's to be saved and what was ---- */
const NAMES = { tool: 'The leads\' AI tool', reviewers: 'Reviews by', review_out: 'When the reviewer is out of usage', projects_folder: 'Projects folder', agents_at_once: 'Agents at once', stays: 'Its work', main: 'Its main branch', tickets: 'Its tickets', tickets_repo: 'The repo for its tickets', install_dependencies: 'Install dependencies', copy_env_files: 'Copy .env files', lead_may_merge_small_fixes: 'The lead merges small fixes' }; // the last two aren't on the screen, but a save can move them
function called(field) {
  if (NAMES[field]) return NAMES[field];
  const [tool, work, part] = field.split('.');
  return `${labelOf(tool)}: ${WORK.find(([id]) => id === work)[1].toLowerCase()}, ${part}`;
}
function inWords(scope, field, value) {
  if (field === 'tool') return labelOf(value);
  if (field === 'reviewers') return labelOf(value.split(',')[0]);
  if (field === 'review_out') return value === 'next' ? 'use the next one' : 'wait for it';
  if (field === 'stays') return value === 'yes' ? 'stays on this laptop' : told.get(scope).on_github ? 'goes to GitHub' : 'may be pushed';
  if (field === 'tickets') return value === 'github' ? 'GitHub Issues' : 'files on this laptop';
  return value || 'none';
}
const line = (scope, field, was, now) => ({ scope, field, what: `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${called(field)}`, was: inWords(scope, field, was), now: inWords(scope, field, now) });
const pending = () => [...edits].flatMap(([scope, all]) => {
  const list = Object.entries(all).map(([field, value]) => line(scope, field, told.get(scope).values?.[field] ?? '', value));
  return list.length ? list : [{ what: `${nameOf(scope)}: the answers as they are` }];
});
const drawLines = (list) => h('ul', { class: 'changes' }, list.map((one) => h('li', {}, one.what, one.now && [': ', h('span', { class: 'muted' }, one.was), ' → ', h('b', {}, one.now)])));

const AT_ONCE = ['projects_folder', 'agents_at_once', 'tickets', 'tickets_repo']; // ae reads these anew each time
const FIXED = ['stays', 'main']; // where work is on, these go by the yes
function whenItCounts(list) {
  const fields = list.filter((one) => one.field);
  if (fields.length && fields.every((one) => one.field === 'reviewers' || one.field === 'review_out')) return 'It counts from the next review.';
  const now = fields.filter((one) => AT_ONCE.includes(one.field)), later = [...new Set(fields.map((one) => one.later).filter(Boolean))];
  const rest = fields.some((one) => !one.later && !AT_ONCE.includes(one.field));
  return [now.length > 0 && `This counts at once, also for what's open: ${now.map((one) => one.what).join('; ')}.`,
    later.length > 0 && `Work is on in ${later.join(' and ')}, and goes by your yes from then. What you changed about how it's done there counts once you switch work off and on again.`,
    rest && `${now.length || later.length ? 'The rest' : 'It'} counts for what starts from now on.`].filter(Boolean).join(' ');
}

/** The projects with a lead that began before now, and so keeps what it began with. */
function openLeads() {
  const last = new Map();
  for (const one of page.kept.sessions.values()) {
    const talk = page.kept.conversations.get(one.conversation);
    if (talk && !talk.attempt) last.set(one.conversation, one);
  }
  const open = [...last.values()].filter((one) => ['starting', 'ready', 'working'].includes(one.state));
  return [...new Set(open.map((one) => nameOf(page.kept.conversations.get(one.conversation).project)).filter(Boolean))];
}
/** What else there is to say about what was saved. */
function besides(list) {
  const did = (field) => list.some((one) => one.field === field), tool = list.find((one) => one.field === 'tool'), leads = tool ? openLeads() : [];
  const here = tool && told.get(LAPTOP).tools.find((one) => one.label === tool.now);
  return [did('agents_at_once') && 'Nothing that goes on is stopped.', did('projects_folder') && 'ae doesn\'t move your repos there.', did('tickets') && 'Tickets it has now stay where they are.',
    leads.length > 0 && `${leads.length === 1 ? 'This lead is open and keeps what it began with' : 'These leads are open and keep what they began with'}: ${leads.join(', ')}. For a new one, go there and type /fresh. Work you approved keeps what you approved.`,
    here && !here.terminal && `ae in a terminal can't open agents with ${here.label} yet, and saving in ae setup puts Claude Code back.`].filter(Boolean).join(' ');
}

/* ---- saving ---- */
/** Everything that was changed. What ae has to ask first is asked, and what's wrong stays here with why. */
async function save(agreed = {}) {
  if (saving || page.down) return;
  saving = true; asking = null; failed = ''; wrong = {};
  const done = saved?.going ? saved.list : [];
  saved = null; page.draw();
  let laptopToo = false;
  try {
    for (const [scope, changed] of [...edits]) {
      const was = told.get(scope), given = { mark: was.mark, changed };
      const got = await (scope === LAPTOP ? api.post('save_settings', given) : api.post('save_project', { project: scope, agreed: agreed[scope] || [], ...given }));
      if (got.wrong) { wrong[scope] = got.wrong; continue; }
      if (got.elsewhere) { elsewhere.set(scope, got.elsewhere); continue; }
      if (got.asks) { asking = { scope, question: got.asks.find((one) => !(agreed[scope] || []).includes(one)), agreed }; break; }
      if (got.why_not) { failed = `${nameOf(scope)}: ${got.why_not}`; continue; }
      const values = got.now.values || {}, fields = Object.keys(values).filter((field) => values[field] !== was.values?.[field]);
      const list = fields.map((field) => ({ ...line(scope, field, was.values?.[field] ?? '', values[field] ?? ''), later: scope !== LAPTOP && onIn(scope) && FIXED.includes(field) ? nameOf(scope) : '' }));
      done.push(...(list.length ? list : [{ what: Object.keys(changed).length ? `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}nothing was different` : `${nameOf(scope)}: the answers as they are` }]));
      told.set(scope, got.now); edits.delete(scope); touch(scope);
      if (scope === LAPTOP) { laptopToo = true; for (const one of [...told.keys()]) if (one !== LAPTOP && !edits.has(one)) told.delete(one); } // they may be in another folder now
    }
  } catch (error) { failed = error.message || 'ae isn\'t running.'; }
  saving = false;
  if (done.length) saved = { list: done, going: Boolean(asking) };
  if (laptopToo) page.tools(); // what's proposed can be given to another agent, with these
  const first = Object.keys(wrong)[0];
  const to = first && (first === LAPTOP ? (GENERAL.test(Object.keys(wrong[first])[0]) ? '#settings' : '#settings/tools') : `#settings/projects/${encodeURIComponent(first)}`);
  const at = route(location.hash);
  if (at.view !== 'settings') { page.draw(); return; }
  if (to) location.hash = to;
  else if (laptopToo) look(at.id, at.id === 'projects' ? at.project || (narrow() ? '' : firstProject()) : ''); // the projects may be others now
  page.draw();
  if (asking) $('setbar').querySelector('h3')?.focus({ preventScroll: true });
  else if (first) $('setscroll').querySelector('[aria-invalid="true"]')?.focus();
  else {
    if (document.activeElement === document.body) ($('setbar').querySelector('[data-f="savesettings"]') || $('sethead').querySelector('h1'))?.focus({ preventScroll: true });
    if (saved) say(`Saved. ${saved.list.map((one) => one.what).join('. ')}.`);
  }
}
const agree = () => { const { scope, question, agreed } = asking; save({ ...agreed, [scope]: [...agreed[scope] || [], question] }); };

/* ---- controls ---- */
const why = (scope, field) => { const words = wrong[scope]?.[field]; return words && h('p', { class: 'wrongly', role: 'alert', id: `why-${field}` }, words); };
const faulty = (scope, field) => ({ 'aria-invalid': wrong[scope]?.[field] ? 'true' : null, 'aria-describedby': wrong[scope]?.[field] ? `why-${field}` : null });
const hint = (...words) => h('p', { class: 'hint' }, words);
const mine = (words = 'not saved') => h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), words);
const changed = (scope, field) => edits.get(scope)?.[field] != null && mine();
const code = (words) => h('code', {}, words);
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);

function text(scope, field, about, more = {}) {
  const box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, oninput: () => change(scope, field, box.value) });
  box.value = valueOf(scope, field) ?? '';
  return h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES[field], changed(scope, field)), box), why(scope, field), about && hint(about));
}
/** One of a few, all of them in sight. `options` has [value, words, whether it can't be chosen] for each. */
function choose(scope, field, options, about, { label = NAMES[field], now = valueOf(scope, field), pick = (value) => change(scope, field, value) } = {}) {
  return h('fieldset', { class: 'set', ...faulty(scope, field) }, h('legend', { class: 'name' }, label, changed(scope, field)),
    h('div', { class: 'few' }, options.map(([value, words, off]) => h('label', { class: off ? 'off' : '' },
      h('input', { type: 'radio', name: `${scope}${field}`, value, checked: value === now, disabled: Boolean(off), 'data-f': `${scope}${field}${value}`, onchange: () => pick(value) }), h('span', {}, words)))),
    why(scope, field), [about].flat().filter(Boolean).map((one) => hint(one)));
}
function select(scope, field, options, more = {}) {
  const box = h('select', { 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, onchange: () => change(scope, field, box.value) },
    options.map(([value, words]) => h('option', { value, selected: value === valueOf(scope, field) }, words)));
  box.value = valueOf(scope, field);
  return box;
}
function tick(scope, field, label) {
  const on = valueOf(scope, field) === 'yes';
  return h('div', { class: 'set' }, h('label', { class: 'tick' }, h('input', { type: 'checkbox', checked: on, 'data-f': `${scope}${field}`, onchange: () => change(scope, field, on ? 'no' : 'yes') }), h('span', {}, label, changed(scope, field))), why(scope, field));
}

/* ---- the three tabs ---- */
/** The one choice that isn't saved with the rest: it counts at once, and each browser keeps its own. `mode.js` has it. */
function looks() {
  const { mode } = globalThis;
  return group('How ae looks', choose('', 'mode', [['dark', 'dark'], ['light', 'light'], ['system', 'like this computer']],
    mode.chosen === 'system' ? `${mode.now() === 'light' ? 'Light' : 'Dark'} now, as this computer is. Counts at once.` : 'Counts at once. Each browser keeps its own.',
    { label: 'Light or dark', now: mode.chosen, pick: (value) => mode.choose(value) }));
}
function general() {
  const { most, folder_note: note, screens_note: screens } = told.get(LAPTOP);
  return [looks(), alerts.section(group, hint), group('This laptop',
    text(LAPTOP, 'agents_at_once', `Over all projects. ${most} at most.`, { inputmode: 'numeric', class: 'short' }),
    text(LAPTOP, 'projects_folder', ['Where your repos are. A whole path, or one starting with ~.', note && ` ${note}`]),
    screens && setup.warning())];
}

function reviews() {
  const gone = codexGone(), who = gone ? 'claude,codex' : valueOf(LAPTOP, 'reviewers'), out = valueOf(LAPTOP, 'review_out');
  const [a, b] = who.split(',').map(labelOf);
  return group('Reviews',
    choose(LAPTOP, 'reviewers', [['codex,claude', gone ? 'Codex (not on this laptop)' : labelOf('codex'), gone], ['claude,codex', labelOf('claude')]], '', { now: who }),
    choose(LAPTOP, 'review_out', [['next', 'Use the next one', gone], ['wait', 'Wait for it', gone]],
      gone ? 'Only Claude Code is here, so there is no one to wait for.' : out === 'wait' ? `Reviews wait for ${a}, then go on by themselves.` : `${b} reviews instead. Risky work waits for ${a}.`));
}
function model(tool, work, part, label) {
  const field = `${tool.name}.${work}.${part}`, usual = work === 'reviews' ? 'by level' : USUAL[tool.name]?.[work]?.[part] || 'its own';
  const options = [...new Set([...tool[`${part}s`], told.get(LAPTOP).values[field]])]; // one put in the file by hand is shown too
  return select(LAPTOP, field, options.map((one) => [one, one === 'auto' ? `auto (${usual})` : one]),
    { 'aria-label': `${tool.label}, ${label}, ${part}`, class: edits.get(LAPTOP)?.[field] != null ? 'edited' : '' });
}
function models() {
  return told.get(LAPTOP).tools.filter((one) => one.there || one.name !== 'codex').map((tool) => {
    const chooses = WORK.some(([work]) => new Set([...tool.models, told.get(LAPTOP).values[`${tool.name}.${work}.model`]]).size > 1);
    return h('div', { class: 'tool' }, h('h3', {}, `${tool.label}${tool.there ? '' : ' (not on this laptop)'}`),
      h('div', { class: 'grid' }, h('span', { class: 'col' }), h('span', { class: 'col' }, chooses && 'model'), h('span', { class: 'col' }, 'effort'),
        WORK.map(([work, label, about]) => [h('span', { class: 'name' }, label, changed(LAPTOP, `${tool.name}.${work}.model`) || changed(LAPTOP, `${tool.name}.${work}.effort`)),
          chooses ? model(tool, work, 'model', label) : h('span', { class: 'none' }), model(tool, work, 'effort', label),
          ['model', 'effort'].map((part) => wrong[LAPTOP]?.[`${tool.name}.${work}.${part}`] && h('div', { class: 'under' }, why(LAPTOP, `${tool.name}.${work}.${part}`))),
          tool.name === 'claude' && h('p', { class: 'hint under' }, about)])),
      !chooses && hint(`ae can't list ${tool.label}'s models, so it picks its own.`));
  });
}
/** Whether the owner chose any model or effort themselves, or has asked to. */
const chosenThemselves = () => chooses || told.get(LAPTOP).tools.some((tool) => WORK.some(([work]) => ['model', 'effort'].some((part) => {
  const field = `${tool.name}.${work}.${part}`, value = valueOf(LAPTOP, field);
  return value !== undefined && value !== 'auto' && !(work === 'reviews' && value === 'high') && !(work === 'risky' && part === 'effort' && value === 'high');
})));
function byLevel() {
  for (const tool of told.get(LAPTOP).tools) for (const [work] of WORK) for (const part of ['model', 'effort']) {
    const field = `${tool.name}.${work}.${part}`, usual = work === 'risky' && part === 'effort' ? 'high' : 'auto';
    if (told.get(LAPTOP).values[field] !== undefined) change(LAPTOP, field, usual);
  }
  chooses = false;
  page.draw();
}
function modelsAndEffort() {
  if (!chosenThemselves()) {
    return group('Models and effort', h('p', {}, 'ae picks them by the level of each ticket. Risky work gets the stronger model and more effort.'),
      button('Choose them myself', () => { chooses = true; page.draw(); }, 'btn', { 'data-f': 'choosemodels' }));
  }
  return group('Models and effort', models(), button('Go back to by level', byLevel, 'btn', { 'data-f': 'bylevel' }));
}
function aiTools() {
  const chosen = valueOf(LAPTOP, 'tool');
  return [reviews(), modelsAndEffort(),
    group('Leads', choose(LAPTOP, 'tool', told.get(LAPTOP).tools.map((one) => [one.name, `${one.label}${one.there ? '' : ' (not on this laptop)'}`, !one.there && one.name !== chosen]),
      ['Leads and builders run on it.', !toolOf(chosen)?.there && toolOf(chosen)?.install]))];
}

function standing(id) {
  const at = told.get(id);
  if (!at) return '';
  if (at.why_not) return 'no folder';
  if (at.answered === false) return 'no answers yet';
  const on = onIn(id)?.about, goes = (stays) => (stays ? 'stays on this laptop' : at.on_github ? 'goes to GitHub' : 'may be pushed');
  const yes = onIn(id), seen = askedOf(id) ? ', waits for your yes' : yes && seeing(yes) === 'failed' ? ', can\'t be seen' : '';
  return `${on ? `work on, ${goes(on.lands === 'laptop')}` : `work off, ${goes(at.values.stays === 'yes')}`}${seen}`;
}
const projectList = (project) => h('nav', { class: 'plist', 'aria-label': 'Projects' }, h('ul', {}, [...page.kept.projects.values()].map((one) => h('li', {},
  h('button', { type: 'button', 'data-f': `set${one.id}`, class: `row${one.id === project ? ' on' : ''}`, 'aria-current': one.id === project && 'true', onclick: () => go('projects', one.id) },
    h('span', { class: 'name' }, one.name, h('small', {}, standing(one.id))), edits.has(one.id) && h('span', { class: 'tail' }, mine()))))));
/** A phone has no list beside the form, so it picks the project above it. */
const picks = (project) => h('div', { class: 'picks', role: 'group', 'aria-label': 'Project' }, [...page.kept.projects.values()].map((one) => h('button', { type: 'button', 'data-f': `set${one.id}`, 'aria-pressed': String(one.id === project), onclick: () => go('projects', one.id) },
  one.name, edits.has(one.id) && mine())));

/** The question about its set-up that waits for an answer. */
const askedOf = (id) => [...page.kept.decisions.values()].find((one) => one.kind === 'switch' && one.project === id && one.state === 'open');
/** The last yes there, also one that was switched off since. */
const lastYes = (id) => [...page.kept.decisions.values()].filter((one) => one.kind === 'switch' && one.project === id && one.state === 'answered' && one.choices[0] === 'yes')
  .sort((a, b) => a.asked.localeCompare(b.asked)).at(-1) || page.wasOn.get(id);
/** The chat with the project's lead: the one that the last yes was given in, or its first. */
const leadOf = (id, yes) => yes?.conversation || [...page.kept.conversations.values()].filter((one) => one.project === id && !one.attempt).sort((a, b) => (a.made < b.made ? -1 : 1))[0]?.id;

/** How it's set up, as the yes that counts has it: what was found, how it went and the way to have it looked at again. */
function howSetUp(id, at) {
  const on = onIn(id), yes = on || lastYes(id), asked = askedOf(id), lead = leadOf(id, yes), ctx = { tell: page.tell, down: page.down, draw: () => page.draw() };
  const look = () => setup.tell(ctx, lead, 'Please look at how the project is set up again.');
  const line = (...words) => h('p', {}, words);
  const go = (f, run, cls, words) => h('button', { type: 'button', class: cls, 'data-f': f, disabled: page.down || !lead, onclick: run }, words);
  const open = (words, cls = 'btn') => go('openchat', () => { location.hash = says.talk(asked?.conversation || yes.outcome.see?.planning || yes.conversation); }, cls, words);
  if (asked) return [line('The lead has found how. ', h('b', {}, 'It waits for your yes.')), open('Read and answer', 'btn yes')];
  if (!yes) return [line('Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once.'), go('setup', () => setup.tell(ctx, lead, 'I\'d like to set this project up. Look up how it\'s run and checked, and ask me.'), 'btn', 'Set it up now')];
  const { about, outcome } = yes, app = seeing(yes), checks = tried(yes), see = outcome.see || {};
  if (on && (app === 'going' || checks === 'going')) return [line('ae is trying it now.'), open('See how it goes')];
  if (on && app === 'failed') return [h('p', {}, h('b', {}, '! Agents can\'t see this app. '), see.why, ' Planning here waits.'), h('div', { class: 'acts' }, open('See what to do', 'btn go'), go('tryagain', () => page.tell(() => api.post('retry', { decision: yes.id, part: 'try' })), 'btn', 'Try again'))];
  const ran = { passed: 'Passed', failed: 'Didn\'t pass when ae tried it', anyway: 'Didn\'t pass, and you said to go on' }[checks];
  return [
    h('dl', { class: 'found' },
      h('dt', {}, 'Main branch'), h('dd', {}, code(about.into)),
      about.setup && [h('dt', {}, 'Gets a copy ready'), h('dd', {}, code(about.setup))],
      h('dt', {}, 'Checked with'), h('dd', {}, about.checks ? [code(about.checks), h('small', {}, ran)] : 'Nothing'),
      about.page_command ? [h('dt', {}, 'Starts the app'), h('dd', {}, code(about.page_command), ' on port ', about.page_address.match(/:(\d+)/)?.[1]),
        h('dt', {}, 'The browser gets'), h('dd', {}, code(about.page_files), about.own?.length > 0 && h('small', {}, `${about.own.join(', ')} is your own data.`))]
        : [h('dt', {}, 'The app'), h('dd', {}, 'No screen yet. ae asks when the first one appears.')]),
    app === 'cant' ? line(h('b', {}, 'No agent can look at it on this laptop. '), 'Planning goes on.')
      : app === 'passed' && [setup.picture(see, ctx.draw, true), h('p', { class: 'hint' }, `Seen ${when(see.at)}. ae looks again each time planning starts.`)],
    h('div', {}, go('lookagain', look, 'btn', 'Have the lead look again'), hint('To change anything here, tell the lead. It asks, and your yes counts from then.')),
  ];
}

const healthLink = (id) => group('', h('p', {}, button('Health: tests, time and old folders ›', () => { location.hash = health.address(id); }, 'underlined', { 'data-f': 'tohealth' })));

/** Its work, where there is something to build on, and the folders its lead may read. */
function allowedIn(id, at) {
  const yes = onIn(id), more = { group, hint };
  return [(!at.why_not || yes) && allowed.work(id, nameOf(id), { ...more, ask: leadOf(id, yes), asked: Boolean(askedOf(id)) }), allowed.folders(id, more)];
}

function projectForm(id) {
  const at = told.get(id), title = narrow() ? picks(id) : h('h2', { class: 'pn' }, nameOf(id));
  if (!at) return h('div', {}, title, h('p', { class: 'muted' }, trouble || 'Looking at it.'));
  if (at.why_not) return h('div', {}, title, h('p', { class: 'muted' }, at.why_not), healthLink(id), allowedIn(id, at), group('How it\'s set up', howSetUp(id, at)));
  const stays = valueOf(id, 'stays') === 'yes', github = valueOf(id, 'tickets') === 'github', on = onIn(id)?.about;
  return h('div', {}, title,
    at.answered === false && h('div', { class: 'banner' }, h('p', {}, 'These have no answers from you yet. What\'s here is a suggestion.'),
      !edits.has(id) && button('Use them as they are', () => { touch(id); edits.set(id, {}); saved = null; page.draw(); }, 'btn', { 'data-f': 'asis' })),
    on && h('div', { class: 'banner' }, h('p', {}, h('b', {}, 'Work is on here, and goes by your yes from then: '), on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub', `, into ${on.into}. What you change here about its work or its main branch counts once you switch work off and on again. Only one thing counts at once: if it stays on this laptop, ae pushes nothing.`)),
    group('', choose(id, 'stays', [['yes', 'stays on this laptop'], ['no', at.on_github ? 'goes to GitHub' : 'may be pushed', !at.may_leave]], !at.may_leave && 'It has no copy anywhere else.'),
      at.gone && stays && h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES.main, changed(id, 'main')), select(id, 'main', (at.branches.length ? at.branches : [at.values.main]).map((one) => [one, one]))),
        why(id, 'main'), hint(h('b', {}, `It was ${at.gone}, which isn't there any more. Choose where finished work goes.`))),
      choose(id, 'tickets', [['files', 'files on this laptop', !at.has_gh && github], ['github', 'GitHub Issues', !at.has_gh]], [!at.has_gh && 'GitHub Issues need gh, which isn\'t on this laptop or doesn\'t run.', github && `In ${at.values.tickets_repo || at.origin}, where the repo came from.`]),
      why(id, 'tickets_repo')),
    healthLink(id),
    allowedIn(id, at),
    group('How it\'s set up', howSetUp(id, at)));
}
function projects(project) {
  if (!page.kept.projects.size) return h('p', { class: 'muted' }, 'There are no projects yet.');
  if (narrow()) return projectForm(project);
  return h('div', { class: 'twoup' }, projectList(project), projectForm(project));
}

/* ---- the screen ---- */
const hashOf = (tab, project) => `#settings${tab === 'general' ? '' : `/${tab}`}${project ? `/${encodeURIComponent(project)}` : ''}`;
function go(tab, project = '') { location.hash = hashOf(tab, project); }

const touched = (tab) => [...edits].some(([scope, all]) => (scope !== LAPTOP ? tab === 'projects' : Object.keys(all).some((field) => (GENERAL.test(field) ? 'general' : 'tools') === tab)));

function saveBar() {
  if (asking) {
    const [head, ...rest] = asking.question.split('\n').sort((a, b) => b.endsWith('?') - a.endsWith('?'));
    return h('div', { class: 'savebar ask2', role: 'group', 'aria-label': head }, h('div', { class: 'in' }, h('h3', { tabindex: '-1' }, `${nameOf(asking.scope)}: ${head}`), rest.map((one) => h('p', {}, one)),
      h('div', { class: 'acts' }, button('Yes, and save', agree, 'btn yes', { disabled: page.down, 'data-f': 'agree' }), button('No, go back', () => { asking = null; page.draw(); ($('setbar').querySelector('[data-f="savesettings"]') || $('sethead').querySelector('h1'))?.focus({ preventScroll: true }); }, 'btn', { 'data-f': 'goback' }))));
  }
  const list = pending(), faults = Object.values(wrong).reduce((sum, one) => sum + Object.keys(one).length, 0), down = page.down;
  if (!list.length && !saved && !trouble && !failed && !elsewhere.size) return null;
  return h('div', { class: 'savebar' }, h('div', { class: 'in' }, h('div', { class: 'said' },
    down && h('p', { class: 'bad' }, 'ae isn\'t running. What you changed stays here, and can be saved once it\'s back.'),
    failed && !down && h('p', { class: 'bad', role: 'alert' }, `Not saved. ${failed}`),
    trouble && !down && h('p', { class: 'bad', role: 'alert' }, `ae couldn't read them. ${trouble}`),
    [...elsewhere].map(([scope, words]) => h('p', { class: 'bad', role: 'alert' }, `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${words} `, button('Read them again', () => read(scope), 'underlined', { 'data-f': `read${scope}` }))),
    faults > 0 && h('p', { class: 'bad' }, 'Not saved. Put right what\'s marked, and save again.'),
    saved && [h('p', { role: 'status' }, h('b', {}, 'Saved.'), ` ${whenItCounts(saved.list)} ${besides(saved.list)}`), drawLines(saved.list)],
    list.length > 0 && [h('p', { class: 'muted' }, 'Not saved yet:'), drawLines(list)]),
  list.length > 0 && h('div', { class: 'acts' }, button('Put it back', putBack, 'btn quiet', { disabled: saving, 'data-f': 'putback' }),
    button(saving ? 'Saving...' : 'Save', () => save(), 'btn go', { disabled: saving || down || elsewhere.size > 0, 'data-f': 'savesettings' }))));
}

/** Its three parts stay as they are, so that drawing one again doesn't lose how far the others were read. */
function parts() {
  const box = $('settings');
  if (box.firstChild) return;
  box.append(h('header', { id: 'sethead', class: 'sethead' }), h('div', { id: 'setscroll', class: 'scroll' }), h('div', { id: 'setbar', class: 'setfoot' }));
}

const firstProject = () => page.kept.projects.keys().next().value || '';

export function draw(given) {
  page = given;
  const at = route(location.hash);
  if (at.view !== 'settings') { shown = ''; saved = null; return; }
  parts();
  const tab = at.id, first = firstProject();
  const project = tab !== 'projects' ? '' : page.kept.projects.has(at.project) ? at.project : first;
  allowed.begin({ kept: page.kept, tell: page.tell, draw: page.draw, down: page.down, tools: page.forCards('').tools });
  if (page.ready) {
    const where = `${tab}/${project}`;
    if (shown !== where) { shown = where; trouble = ''; look(tab, project); }
  }
  const scroll = $('setscroll'), named = narrow() && project ? nameOf(project) : ''; // a phone's heading says which project
  scroll.inert = saving; // what's typed while it saves would be lost

  if (fresher('settings:head', [tab, named, TABS.map(([id]) => touched(id)), narrow()])) {
    redraw($('sethead'),
      narrow() && h('button', { type: 'button', class: 'back', 'data-f': 'setback', 'aria-label': 'Back', onclick: () => { page.wentBack(); location.hash = page.backFrom('settings', '#now'); } }, '‹'),
      h('h1', { tabindex: '-1' }, named || 'Settings'),
      h('nav', { class: 'chattabs', 'aria-label': 'Settings' }, TABS.map(([id, words]) => h('button', { type: 'button', 'data-f': `tab${id}`, 'aria-current': id === tab && 'page', onclick: () => go(id) },
        words, touched(id) && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), h('span', { class: 'unseen' }, 'not saved'))))));
  }

  const bar = [pending(), asking, saved, saving, trouble, failed, wrong, page.down, [...elsewhere]];
  if (fresher('settings:bar', bar)) redraw($('setbar'), saveBar());

  const typed = (all) => Object.entries(all || {}).map(([field, value]) => (TYPED.includes(field) ? field : [field, value]));
  const sig = [tab, project, narrow(), page.down, told.get(project || LAPTOP), told.has(LAPTOP), typed(edits.get(project || LAPTOP)), wrong, trouble, saving && 'saving',
    tab === 'general' && [globalThis.mode.chosen, globalThis.mode.now(), alerts.sig()],
    tab === 'projects' && [[...page.kept.projects.values()].map((one) => [one.id, one.name, edits.has(one.id), standing(one.id)]), project && [switched(page.kept.decisions.values(), project).map((one) => [one.id, one.rev]), askedOf(project)?.id, setup.fetched(), allowed.sigOf(project)]],
    tab === 'tools' && chooses];
  if (!fresher('settings:form', sig)) { allowed.settle(); return; }
  const none = page.down && !told.has(tab === 'projects' ? project : LAPTOP) && (page.kept.projects.size || tab !== 'projects');
  const body = none ? h('p', { class: 'muted' }, 'ae isn\'t running.') : tab === 'projects' ? projects(project) : !told.get(LAPTOP) ? h('p', { class: 'muted' }, trouble || 'Looking at what\'s on this laptop.') : tab === 'tools' ? aiTools() : general();
  redraw(scroll, h('div', { class: `column2${tab === 'projects' && !narrow() ? ' wide' : ''}` }, body));
  allowed.settle();
}

/** ae went away and came back, so what was read may be old. */
export const forget = () => { shown = ''; };
