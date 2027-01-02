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
import * as phone from './phone-settings.js';
import * as setup from './setup.js';
import { chevron } from './moves.js';
import * as allowed from './work-settings.js';

const LAPTOP = 'laptop'; // the others are projects, by their id
const TABS = [['general', 'General'], ['tools', 'AI tools'], ['projects', 'Projects'], ['phone', 'Phone']];
const GENERAL = /^(projects_folder|agents_at_once)$/;
const APP = ['page_command', 'page_address', 'page_files', 'page_setup']; // how its app is run: your yes covers them
const TERMINAL = ['install_dependencies', 'copy_env_files', 'lead_may_merge_small_fixes'];
const PICTURES = ['page_listen', 'page_data'];
const TYPED = ['projects_folder', 'agents_at_once', 'check_command', 'tickets_repo', ...APP, ...PICTURES]; // the form isn't drawn again at each letter
/** What's said under a box, and what stands in it while it's empty. */
const HINTS = {
  main: ['Finished work goes there.'],
  check_command: ['Such as its tests. Saving it runs nothing. ae uses it only when work is switched on and the lead names no check.'],
  tickets_repo: ['As owner/name. Saving tries it, and asks you before agents use it.'],
  page_command: ['It starts the page, so agents can see and click it. It runs in a shut container that has Python, Node and git, with a copy of the files that you name below. Saving it runs nothing.', 'python3 demo.py'],
  page_address: ['On the laptop itself, with its port.', ['http', '127.0.0.1:8000/'].join('://')], // joined, as the page's files name no address
  page_files: ['Files and folders in the project, with a comma between them, data too. What you name goes in also where git doesn\'t track it, and nothing else of the project does. Files that usually hold secrets stay out.', 'demo.py, web, fixtures'],
  page_setup: [['Only if its page needs packages. It runs when you type ', h('code', {}, 'ae screens set-up'), ', or when you say yes to a lead, with the internet, over what\'s committed in its main folder. What it puts in node_modules, .venv or the system is there for the page later.'], 'npm ci'],
  page_data: ['Only for a walkthrough\'s pictures. Files and folders, with a comma between them. ae pictures the page on a copy of them, so nothing real changes. Without Docker, the command also has to start the page without them, with made-up data.', 'data'],
  page_listen: ['Only for a walkthrough\'s pictures on a Mac without Docker. Options added to the command that starts its page, or settings such as PORT={port}, that make it listen on that address only.', '--host {address} --port {port}'],
};
const WORK = [['everyday', 'Everyday work', 'Leads, and whoever builds. Most tickets are this.'], ['risky', 'Risky work', 'A mistake there could expose secrets, lose work or data, or merge or delete the wrong thing.'], ['reviews', 'Reviews', 'Whoever checks finished work. Left on auto, it goes by the level of the work.']];
/** What `auto` gets you, as `ae.settings.USUAL` has it. Other tools choose for themselves. */
const USUAL = { claude: { everyday: { model: 'sonnet', effort: 'medium' }, risky: { model: 'opus', effort: 'high' } } };

let chooses = false; // the owner asked to choose models themselves
const told = new Map(); // what ae has, as this page last read it
const edits = new Map(); // what the owner changed and hasn't saved, by field. Empty for answers that are fine as they are
const moved = new Map(); // how often each was changed or saved, so that a read that began before doesn't count
const unfolded = new Set(); // what's folded away and was opened: a project's id, or the laptop for its terminal agents
let editing = '', back = null, listOpen = false; // the line that's being changed, the box Enter was pressed in, and a phone's list of changes
let page; // what `page.js` gives
let shown = '', wrong = {}, trouble = '', failed = '', asking = null, saved = null, saving = false, elsewhere = new Map(); // `trouble` is with reading them, `failed` with saving

export const unsaved = () => edits.size > 0;
/** Escape takes back what's open, if anything is: a question, or a line that's being changed. */
export function shutAsk() {
  if (saving) return true; // what's on its way stays as it was typed
  if (asking) { goBack(); return true; }
  if (allowed.shut()) return true;
  const key = document.activeElement?.closest?.('.edit')?.getAttribute('data-key') || editing;
  if (!key || !$('setscroll').querySelector(`[data-f="cancel${key}"]`)) return false;
  cancel(...key.split('|'));
  return true;
}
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
  if (field === 'stays' && value === 'yes') delete now.lead_may_merge_small_fixes; // on the laptop the owner approves every merge
  if (field === 'tickets') { // its own repo is what Setup begins with too
    if (value === 'files') delete now.tickets_repo; else if (!(now.tickets_repo ?? at.values.tickets_repo) && at.origin) now.tickets_repo = at.origin;
  }
  if (Object.keys(now).length || at.answered === false && edits.has(scope)) edits.set(scope, now); else edits.delete(scope);
  if (wrong[scope]) delete wrong[scope][field];
  asking = null; saved = null; failed = '';
  page.draw();
}

/** One line that was opened is as it was again. */
function cancel(scope, field) {
  const now = { ...edits.get(scope) };
  delete now[field];
  if (Object.keys(now).length) edits.set(scope, now); else if (told.get(scope).answered !== false) edits.delete(scope);
  touch(scope);
  if (wrong[scope]) delete wrong[scope][field];
  editing = ''; asking = null; saved = null; failed = '';
  page.draw();
  $('setscroll').querySelector(`[data-f="change${scope}|${field}"]`)?.focus();
}
function putBack() {
  editing = '';
  edits.clear(); elsewhere.clear(); wrong = {}; asking = null; saved = null; trouble = failed = '';
  shown = ''; // read again
  page.draw();
  $('sethead').querySelector('h1')?.focus({ preventScroll: true }); // the button is gone
}

/* ---- in words, for what's to be saved and what was ---- */
const NAMES = { tool: 'The leads\' AI tool', reviewers: 'Reviews by', review_out: 'When the reviewer is out of usage', projects_folder: 'Projects folder', agents_at_once: 'Agents at once', stays: 'Its work', main: 'Main branch', tickets: 'Its tickets', tickets_repo: 'The repo for its tickets', check_command: 'Checked with', page_command: 'Starts the app', page_address: 'Answers at', page_files: 'The browser gets', page_setup: 'Fetches what it needs', page_data: 'Which files are your data', page_listen: 'How its command takes the address and port', install_dependencies: 'Install dependencies', copy_env_files: 'Copy .env files', lead_may_merge_small_fixes: 'The lead merges small fixes' };
function called(field) {
  if (NAMES[field]) return NAMES[field];
  const [tool, work, part] = field.split('.');
  if (work === 'permissions') return `${labelOf(tool)}: permissions`;
  return `${labelOf(tool)}: ${WORK.find(([id]) => id === work)[1].toLowerCase()}, ${part}`;
}
function inWords(scope, field, value) {
  if (field === 'tool') return labelOf(value);
  if (field === 'reviewers') return labelOf(value.split(',')[0]);
  if (field === 'review_out') return value === 'next' ? 'use the next one' : 'wait for it';
  if (field === 'stays') return value === 'yes' ? 'stays on this laptop' : told.get(scope).on_github ? 'goes to GitHub' : 'may be pushed';
  if (field === 'tickets') return value === 'github' ? 'GitHub Issues' : 'files on this laptop';
  if (field.endsWith('.permissions')) return value === 'auto' ? 'auto' : 'ask me';
  return value || 'none';
}
const line = (scope, field, was, now) => ({ scope, field, what: `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${called(field)}`, was: inWords(scope, field, was), now: inWords(scope, field, now) });
const pending = () => [...edits].flatMap(([scope, all]) => {
  const list = Object.entries(all).map(([field, value]) => line(scope, field, told.get(scope).values?.[field] ?? '', value));
  return list.length ? list : [{ what: `${nameOf(scope)}: the answers as they are` }];
});
const drawLines = (list) => h('ul', { class: 'changes' }, list.map((one) => h('li', {}, one.what, one.now && [': ', h('span', { class: 'muted' }, one.was), ' → ', h('b', {}, one.now)])));
/** A phone's bar keeps a long list folded, so that the form stays in sight. */
const listed = (list) => (narrow() && list.length > 1 ? h('details', { open: listOpen, ontoggle: (e) => { listOpen = e.target.open; } }, h('summary', {}, `${list.length} changes`), drawLines(list)) : drawLines(list));

const AT_ONCE = ['projects_folder', 'agents_at_once', 'tickets', 'tickets_repo', ...APP]; // ae reads these anew each time
const FIXED = ['stays', 'main', 'check_command']; // where work is on, these go by the yes
/** What a saved change means for work that's on. */
function counts(scope, field, now) {
  const yes = scope !== LAPTOP && onIn(scope)?.about, shuts = field === 'stays' && now === 'yes';
  return { shuts, stops: shuts && yes?.lands === 'github', later: yes && FIXED.includes(field) && !shuts ? nameOf(scope) : '' };
}
function whenItCounts(list) {
  const fields = list.filter((one) => one.field);
  if (fields.length && fields.every((one) => one.field === 'reviewers' || one.field === 'review_out')) return 'It counts from the next review.';
  const now = fields.filter((one) => AT_ONCE.includes(one.field)), later = [...new Set(fields.filter((one) => one.later && one.field !== 'check_command').map((one) => one.later))];
  const said = [fields.some((one) => one.shuts) && 'Staying on this laptop counts at once: ae pushes nothing.',
    fields.some((one) => one.stops) && 'Work already agreed to go to GitHub isn\'t pushed or merged.',
    now.length > 0 && `This counts at once, also for what's open: ${now.map((one) => one.what).join('; ')}.`,
    later.length > 0 && `Work is on in ${later.join(' and ')}: how it's done there counts once you switch work off and on again.`,
    fields.some((one) => one.field === 'check_command') && 'The check command is used only when work is next switched on, if the lead names none.',
    fields.some((one) => PICTURES.includes(one.field)) && 'Walkthrough settings are used the next time ae takes pictures.'].filter(Boolean);
  if (fields.some((one) => !one.later && !one.shuts && ![...AT_ONCE, ...PICTURES, 'check_command'].includes(one.field))) said.push(`${said.length ? 'The rest' : 'It'} counts for what starts from now on.`);
  return said.join(' ');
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
      if (scope !== LAPTOP && onIn(scope)?.about.page_command && APP.some((field) => field in changed)) { // a yes came while they typed
        failed = `${nameOf(scope)}: Your yes covers its app now, so what you typed for it can't be saved. Tell the lead, or press Put it back.`;
        continue;
      }
      const got = await (scope === LAPTOP ? api.post('save_settings', given) : api.post('save_project', { project: scope, agreed: agreed[scope] || [], ...given }));
      if (got.wrong) { wrong[scope] = got.wrong; continue; }
      if (got.elsewhere) { elsewhere.set(scope, got.elsewhere); continue; }
      if (got.asks) { asking = { scope, question: got.asks.find((one) => !(agreed[scope] || []).includes(one)), agreed }; break; }
      if (got.why_not) { failed = `${nameOf(scope)}: ${got.why_not}`; continue; }
      const values = got.now.values || {}, fields = Object.keys(values).filter((field) => values[field] !== was.values?.[field]);
      const list = fields.map((field) => ({ ...line(scope, field, was.values?.[field] ?? '', values[field] ?? ''), ...counts(scope, field, values[field]) }));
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
  const at = route(location.hash), entered = back;
  back = null;
  if (!first && !asking) editing = '';
  if (at.view !== 'settings') { page.draw(); return; }
  if (to) location.hash = to;
  else if (laptopToo) look(at.id, at.id === 'projects' ? at.project || (narrow() ? '' : firstProject()) : ''); // the projects may be others now
  page.draw();
  if (asking) $('setbar').querySelector('h3')?.focus({ preventScroll: true });
  else if (first) $('setscroll').querySelector('[aria-invalid="true"]')?.focus();
  else {
    if (entered) ($('setscroll').querySelector(`[data-f="${entered.scope}${entered.field}"]`) || $('setscroll').querySelector(`[data-f="change${entered.scope}|${entered.field}"]`))?.focus({ preventScroll: true });
    else if (document.activeElement === document.body) ($('setbar').querySelector('[data-f="savesettings"]') || $('sethead').querySelector('h1'))?.focus({ preventScroll: true });
    if (saved) say(`Saved. ${saved.list.map((one) => one.what).join('. ')}.`);
  }
}
const keepFocus = () => ($('setbar').querySelector('[data-f="savesettings"]') || $('sethead').querySelector('h1'))?.focus({ preventScroll: true });
function goBack() { asking = null; page.draw(); keepFocus(); }
const agree = () => { const { scope, question, agreed } = asking; save({ ...agreed, [scope]: [...agreed[scope] || [], question] }); };

/* ---- controls ---- */
const why = (scope, field) => { const words = wrong[scope]?.[field]; return words && h('p', { class: 'wrongly', role: 'alert', id: `why-${field}` }, words); };
const faulty = (scope, field) => ({ 'aria-invalid': wrong[scope]?.[field] ? 'true' : null, 'aria-describedby': wrong[scope]?.[field] ? `why-${field}` : null });
const hint = (...words) => h('p', { class: 'hint' }, words);
const mine = (words = 'not saved') => h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), words);
const isChanged = (scope, field) => edits.get(scope)?.[field] != null;
const changed = (scope, field) => isChanged(scope, field) && mine();
const code = (words) => h('code', {}, words);
const group = (title, ...inside) => h('section', { class: 'group2' }, title && h('h2', {}, title), inside);

/** The box for a value. Enter saves, as Save does. */
function input(scope, field, more = {}) {
  const described = [HINTS[field] && `hint-${field}`, wrong[scope]?.[field] && `why-${field}`].filter(Boolean).join(' ');
  const box = h('input', { type: 'text', autocomplete: 'off', spellcheck: 'false', 'data-f': `${scope}${field}`, placeholder: HINTS[field]?.[1] ?? null, ...faulty(scope, field), ...more,
    'aria-describedby': described || null, oninput: () => change(scope, field, redraw.live(box).value),
    onkeydown: (e) => { if (e.key === 'Enter' && !page.down) { e.preventDefault?.(); back = { scope, field }; save(); } } });
  box.value = valueOf(scope, field) ?? '';
  return box;
}
const under = (field, about) => about && h('p', { class: 'hint', id: `hint-${field}` }, about);
function text(scope, field, about = HINTS[field]?.[0], more = {}) {
  return h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES[field], changed(scope, field)), input(scope, field, more)), why(scope, field), under(field, about));
}
/** One of a few, all of them in sight. `options` has [value, words, whether it can't be chosen] for each. */
function choose(scope, field, options, about, { label = NAMES[field], now = valueOf(scope, field), pick = (value) => change(scope, field, value) } = {}) {
  return h('fieldset', { class: 'set', ...faulty(scope, field) }, h('legend', { class: 'name' }, label, changed(scope, field)),
    h('div', { class: 'few' }, options.map(([value, words, off]) => h('label', { class: off ? 'off' : '' },
      h('input', { type: 'radio', name: `${scope}${field}`, value, checked: value === now, disabled: Boolean(off), 'data-f': `${scope}${field}${value}`, onchange: () => pick(value) }), h('span', {}, words)))),
    why(scope, field), [about].flat().filter(Boolean).map((one) => hint(one)));
}
function select(scope, field, options, more = {}) {
  const box = h('select', { 'data-f': `${scope}${field}`, ...faulty(scope, field), ...more, onchange: () => change(scope, field, redraw.live(box).value) },
    options.map(([value, words]) => h('option', { value, selected: value === valueOf(scope, field) }, words)));
  box.value = valueOf(scope, field);
  return box;
}
function tick(scope, field, label, about, off = false) {
  const on = valueOf(scope, field) === 'yes' && !off;
  return h('div', { class: 'set' }, h('label', { class: `tick${off ? ' off' : ''}` },
    h('input', { type: 'checkbox', checked: on, disabled: off, 'data-f': `${scope}${field}`, ...faulty(scope, field), ...(about && { 'aria-describedby': `hint-${field}` }), onchange: () => change(scope, field, on ? 'no' : 'yes') }),
    h('span', {}, label, changed(scope, field), about && h('small', { id: `hint-${field}` }, about))), why(scope, field));
}
/** A heading that opens and shuts what's under it. */
function fold(key, title, open, unsaved, f) {
  return h('button', { type: 'button', class: 'morehead', 'data-f': f, 'aria-expanded': String(open), onclick: () => { if (open) unfolded.delete(key); else unfolded.add(key); page.draw(); } },
    title, unsaved && mine(), chevron(open, 0));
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
      ['Leads and builders run on it.', !toolOf(chosen)?.there && toolOf(chosen)?.install])),
    terminalAgents()];
}
/** Their permissions, which no agent of this app goes by. */
function terminalAgents() {
  const all = told.get(LAPTOP).tools.map((tool) => [tool, `${tool.name}.permissions`]).filter(([, field]) => told.get(LAPTOP).values[field] !== undefined);
  if (!all.length) return null;
  const touchedHere = all.some(([, field]) => isChanged(LAPTOP, field)), open = unfolded.has(LAPTOP) || touchedHere || all.some(([, field]) => wrong[LAPTOP]?.[field]);
  return group('', h('h2', {}, fold(LAPTOP, 'Only for agents in a terminal', open, touchedHere, 'terminal')),
    !open && hint(`${all.map(([tool]) => tool.label).join(' and ')}'s permissions.`),
    open && h('div', { class: 'fold2' }, hint('No agent of this app goes by these.'), all.map(([tool, field]) => choose(LAPTOP, field, [['ask', 'ask me'], ['auto', 'auto']],
      valueOf(LAPTOP, field) === 'auto' ? 'It decides what is safe, and asks about the rest.' : 'It asks before it changes files or runs commands.', { label: `${tool.label}: permissions` }))));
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
    h('span', { class: 'name' }, one.name, h('small', {}, standing(one.id)), edits.has(one.id) && mine()))))));
/** A phone has no list beside the form, so it picks the project above it. */
const picks = (project) => h('div', { class: 'picks', role: 'group', 'aria-label': 'Project' }, [...page.kept.projects.values()].map((one) => h('button', { type: 'button', 'data-f': `set${one.id}`, 'aria-pressed': String(one.id === project), onclick: () => go('projects', one.id) },
  h('span', {}, one.name, edits.has(one.id) && h('span', { class: 'mine' }, h('i', { 'aria-hidden': 'true' }), h('span', { class: 'unseen' }, 'not saved'))),
  h('small', {}, briefly(one.id)))));
const briefly = (id) => { const at = told.get(id); return !at ? '' : at.why_not ? 'no folder' : at.answered === false ? 'new' : onIn(id) ? 'work on' : 'work off'; };

/** The question about its set-up that waits for an answer. */
const askedOf = (id) => [...page.kept.decisions.values()].find((one) => one.kind === 'switch' && one.project === id && one.state === 'open');
/** The last yes there, also one that was switched off since. */
const lastYes = (id) => [...page.kept.decisions.values()].filter((one) => one.kind === 'switch' && one.project === id && one.state === 'answered' && one.choices[0] === 'yes')
  .sort((a, b) => a.asked.localeCompare(b.asked)).at(-1) || page.wasOn.get(id);
/** The chat with the project's lead: the one that the last yes was given in, or its first. */
const leadOf = (id, yes) => yes?.conversation || [...page.kept.conversations.values()].filter((one) => one.project === id && !one.attempt).sort((a, b) => (a.made < b.made ? -1 : 1))[0]?.id;

const theirsToChange = 'what you said yes to. To change them, tell the lead.';
const trying = (yes) => seeing(yes) === 'going' || tried(yes) === 'going';
/** Whether the yes is shown line by line. While it isn't, what would be changed there is under More settings. */
const inLines = (id) => { const on = onIn(id), yes = on || lastYes(id); return Boolean(yes) && !askedOf(id) && !(on && (trying(on) || seeing(on) === 'failed')); };

/** One line of it. A value that can be changed is changed here; `running` is what ae goes by now, if a yes counts. */
function row(id, field, running, more) {
  const term = NAMES[field], key = `${id}|${field}`, kept = told.get(id).values[field] ?? '';
  const open = editing === key || Boolean(wrong[id]?.[field]) || isChanged(id, field), shown = running ?? kept;
  const differs = running != null && kept !== running && (kept || field === 'check_command') && FIXED.includes(field);
  const next = differs && h('small', { class: 'next' }, ...(field === 'check_command'
    ? ['Saved here: ', kept ? code(kept) : 'nothing', '. Used when work is next switched on, if the lead names no check. To change it now, have the lead look again.']
    : ['Saved for next time: ', code(kept), '. It counts once you switch work off and on again, unless the lead names another.']));
  if (open) {
    const value = valueOf(id, field);
    return [h('dt', {}, term), h('dd', {}, h('div', { class: 'edit', 'data-key': key },
      running != null && shown !== value && h('small', {}, 'Now: ', shown ? code(shown) : 'nothing'),
      field === 'main' ? mainSelect(id) : input(id, field, { 'aria-label': term }),
      why(id, field), under(field, HINTS[field][0]), changed(id, field),
      button('Cancel', () => cancel(id, field), 'linky', { 'data-f': `cancel${key}` })))];
  }
  const opens = () => { editing = key; page.draw(); $('setscroll').querySelector(`[data-f="${id}${field}"]`)?.focus(); };
  return [h('dt', {}, term), h('dd', {}, h('div', { class: 'val' }, shown ? code(shown) : h('span', {}, 'Nothing'),
    button('Change', opens, 'linky', { 'data-f': `change${key}`, 'aria-label': `Change: ${term}` })), more, next)];
}
const fixed = (term, words, more) => [h('dt', {}, term), h('dd', {}, words ? code(words) : h('span', {}, 'Nothing'), more)];
function mainSelect(id) {
  const at = told.get(id);
  const described = ['hint-main', wrong[id]?.main && 'why-main'].filter(Boolean).join(' ');
  return select(id, 'main', (at.branches.length ? at.branches : [at.values.main]).map((one) => [one, one]), { 'aria-label': NAMES.main, 'aria-describedby': described });
}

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
  const covered = on && about.page_command && hint(`Its app's command, address, files and fetch command are ${theirsToChange}`);
  if (on && trying(yes)) return [line('ae is trying it now.'), covered, open('See how it goes')];
  if (on && app === 'failed') return [h('p', {}, h('b', {}, '! Agents can\'t see this app. '), see.why, ' Planning here waits.'), covered, h('div', { class: 'acts' }, open('See what to do', 'btn go'), go('tryagain', () => page.tell(() => api.post('retry', { decision: yes.id, part: 'try' })), 'btn', 'Try again'))];
  const ran = { passed: 'Passed', failed: 'Didn\'t pass when ae tried it', anyway: 'Didn\'t pass, and you said to go on' }[checks];
  const theirs = about.own?.length > 0 && h('small', {}, `${about.own.join(', ')} is your own data.`);
  const editable = !at.why_not, stays = editable && valueOf(id, 'stays') === 'yes' && !at.gone;
  const appLines = () => {
    if (!about.page_command) return [h('dt', {}, 'The app'), h('dd', {}, at.values?.page_command ? 'Run as set under More settings.' : 'No screen yet. ae asks when the first one appears.')];
    if (on || !editable) {
      return [fixed(NAMES.page_command, about.page_command), fixed(NAMES.page_address, about.page_address), fixed(NAMES.page_files, about.page_files, theirs),
        fixed(NAMES.page_setup, about.page_setup, on && h('small', {}, `These four are ${theirsToChange}`))];
    }
    return APP.map((field) => row(id, field, null));
  };
  return [
    editable && hint(on ? 'Work is on: ae goes by what you said yes to.' : 'Work is off, so no yes counts. Lines with Change are what\'s saved here, and the others are from your last yes.'),
    h('dl', { class: 'found' },
      stays ? row(id, 'main', on ? about.into : null) : fixed(NAMES.main, about.into),
      about.setup && fixed('Gets a copy ready', about.setup),
      editable ? row(id, 'check_command', on ? about.checks : null, on && about.checks && h('small', {}, ran)) : fixed(NAMES.check_command, about.checks, about.checks && h('small', {}, ran)),
      appLines()),
    app === 'cant' ? line(h('b', {}, 'No agent can look at it on this laptop. '), 'Planning goes on.')
      : app === 'passed' && [setup.picture(see, ctx.draw, true), h('p', { class: 'hint' }, `Seen ${when(see.at)}. ae looks again each time planning starts.`)],
    h('div', {}, go('lookagain', look, 'btn', 'Have the lead look again')),
  ];
}

/* ---- more settings: what's nowhere else on the screen ---- */
function moreFields(id) {
  const lines = inLines(id), yes = onIn(id) || lastYes(id), stays = valueOf(id, 'stays') === 'yes';
  const covered = onIn(id)?.about.page_command || lines && yes.about.page_command; // its app's lines are above
  return [...(lines ? [] : [...(stays && !told.get(id).gone ? ['main'] : []), 'check_command']), ...(covered ? [] : APP), ...PICTURES, ...TERMINAL];
}
function moreSettings(id) {
  const at = told.get(id), fields = moreFields(id), yes = onIn(id) || lastYes(id), stays = valueOf(id, 'stays') === 'yes';
  const unsaved = fields.some((field) => isChanged(id, field)), open = unfolded.has(id) || unsaved || fields.some((field) => wrong[id]?.[field]);
  const shut = fields.includes('check_command') ? 'Its check command, how its app is run, and what\'s only for a terminal.'
    : fields.includes('page_command') ? 'How its app is run, and what\'s only for a terminal.' : 'Pictures for a walkthrough, and what\'s only for a terminal.';
  const heading = (words) => h('h3', {}, words);
  return group('', h('h2', {}, fold(id, 'More settings', open, unsaved, `${id}more`)),
    !open && hint(shut),
    open && h('div', { class: 'fold2' },
      fields.includes('main') && h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES.main, changed(id, 'main')), mainSelect(id)), why(id, 'main'), under('main', HINTS.main[0])),
      fields.includes('check_command') && text(id, 'check_command'),
      fields.includes('page_command') && [heading('How its app is run'), hint('Counts at once. After your yes to a lead\'s way of running it, ae goes by that yes and not by these.'), APP.map((field) => text(id, field))],
      heading('For a walkthrough\'s pictures'), text(id, 'page_data'), text(id, 'page_listen'),
      heading('Only for agents in a terminal'), hint('No agent of this app goes by these.'),
      tick(id, 'install_dependencies', 'Install dependencies in each new worktree', yes?.about.setup ? ['This app gets its copies ready with ', code(yes.about.setup), '.'] : 'This app uses the command that you say yes to.'),
      tick(id, 'copy_env_files', 'Copy .env files into each new worktree', 'This app never does: they stay out of an agent\'s folder.'),
      tick(id, 'lead_may_merge_small_fixes', 'The lead may merge small fixes without asking you', stays ? 'While its work stays here, you approve every merge.' : !at.has_gh ? 'The lead can\'t merge without gh.' : 'In this app it changes nothing: here ae merges what is reviewed and checked.', stays || !at.has_gh)));
}
const part = (name, el) => { if (el) el.setAttribute('id', `at-${name}`); return el; };
const jump = (name, words) => button(words, () => document.querySelector(`#at-${name}`)?.scrollIntoView({ block: 'start' }), 'linky', { 'data-f': `jump${name}` });

const healthLink = (id) => group('', h('h2', { class: 'unseen' }, 'Health'), h('p', {}, button('Health: tests, time and old folders ›', () => { location.hash = health.address(id); }, 'underlined', { 'data-f': 'tohealth' })));

/** Its work, where there is something to build on, and the folders its lead may read. */
function allowedIn(id, at) {
  const yes = onIn(id), more = { group, hint };
  return [(!at.why_not || yes) && part('work', allowed.work(id, nameOf(id), { ...more, ask: leadOf(id, yes), asked: Boolean(askedOf(id)) })), allowed.folders(id, more)];
}

function projectForm(id) {
  const at = told.get(id), title = narrow() ? picks(id) : h('h2', { class: 'pn' }, nameOf(id));
  if (!at) return h('div', {}, title, h('p', { class: 'muted' }, trouble || 'Looking at it.'));
  if (at.why_not) return h('div', {}, title, h('p', { class: 'muted' }, at.why_not), healthLink(id), allowedIn(id, at), group('How it\'s set up', howSetUp(id, at)));
  const stays = valueOf(id, 'stays') === 'yes', github = valueOf(id, 'tickets') === 'github', on = onIn(id)?.about;
  return h('div', {}, title,
    at.answered === false && h('div', { class: 'banner' }, h('p', {}, 'These have no answers from you yet. What\'s here is a suggestion.'),
      !edits.has(id) && button('Use them as they are', () => { touch(id); edits.set(id, {}); saved = null; page.draw(); }, 'btn', { 'data-f': 'asis' })),
    on && h('div', { class: 'banner' }, h('p', {}, h('b', {}, 'Work is on here, and goes by what you said yes to: '), on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub', `, into ${on.into}. Changing its work, main branch or check here doesn't change that. Only “stays on this laptop” counts at once: ae then pushes nothing.`, on.lands === 'github' && ' Work agreed to go to GitHub is then not merged.')),
    h('nav', { class: 'jump', 'aria-label': 'On this page' }, 'Go to', jump('work', 'Work'), jump('setup', 'How it\'s set up'), jump('more', 'More settings')),
    group('', h('h2', { class: 'unseen' }, 'Its work and tickets'),
      choose(id, 'stays', [['yes', 'stays on this laptop'], ['no', at.on_github ? 'goes to GitHub' : 'may be pushed', !at.may_leave]], !at.may_leave && 'It has no copy anywhere else.'),
      at.gone && stays && h('div', { class: 'set' }, h('label', {}, h('span', { class: 'name' }, NAMES.main, changed(id, 'main')), mainSelect(id)),
        why(id, 'main'), hint(h('b', {}, `It was ${at.gone}, which isn't there any more. Choose where finished work goes.`))),
      choose(id, 'tickets', [['files', 'files on this laptop', !at.has_gh && github], ['github', 'GitHub Issues', !at.has_gh]], [!at.has_gh && 'GitHub Issues need gh, which isn\'t on this laptop or doesn\'t run.', 'Tickets it has now stay where they are. It counts at once.']),
      github && text(id, 'tickets_repo')),
    healthLink(id),
    allowedIn(id, at),
    part('setup', group('How it\'s set up', howSetUp(id, at))),
    part('more', moreSettings(id)));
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
  const column = `in${route(location.hash).id === 'projects' ? ' wide' : ''}`; // the projects' form stands beside their list
  if (asking) {
    const [head, ...rest] = asking.question.split('\n').sort((a, b) => b.endsWith('?') - a.endsWith('?'));
    const left = pending();
    return h('div', { class: 'savebar ask2', role: 'group', 'aria-label': head }, h('div', { class: column }, h('h3', { tabindex: '-1' }, `${nameOf(asking.scope)}: ${head}`), rest.map((one) => h('p', {}, one)),
      saved && h('div', { class: 'said' }, h('p', { class: 'muted' }, 'Already saved:'), listed(saved.list)),
      left.length > 0 && h('div', { class: 'said' }, h('p', { class: 'muted' }, 'Yes saves:'), listed(left)),
      h('div', { class: 'acts' }, button('Yes, and save', agree, 'btn yes', { disabled: page.down, 'data-f': 'agree' }), button('No, go back', goBack, 'btn', { 'data-f': 'goback' }))));
  }
  const list = pending(), faults = Object.values(wrong).reduce((sum, one) => sum + Object.keys(one).length, 0), down = page.down;
  if (!list.length && !saved && !trouble && !failed && !elsewhere.size) return null;
  const held = Object.keys(wrong).filter((scope) => wrong[scope].tickets?.includes('Change this once')).map(nameOf);
  const close = () => button('Close', () => { saved = null; page.draw(); $('sethead').querySelector('h1')?.focus({ preventScroll: true }); }, 'linky close', { 'data-f': 'closesaved' });
  const rest = down || failed || trouble || elsewhere.size > 0 || faults > 0 || list.length > 0;
  return h('div', { class: 'savebar' }, h('div', { class: column }, h('div', { class: 'said' },
    saved && h('div', { class: 'part' }, h('p', {}, h('b', {}, 'Saved.'), ` ${whenItCounts(saved.list)} ${besides(saved.list)}`, close()), listed(saved.list)),
    rest && h('div', { class: 'part' },
      down && h('p', { class: 'bad', role: 'alert' }, 'ae isn\'t running. What you changed stays here, and can be saved once it\'s back.'),
      failed && !down && h('p', { class: 'bad', role: 'alert' }, `Not saved. ${failed}`),
      trouble && !down && h('p', { class: 'bad', role: 'alert' }, `ae couldn't read them. ${trouble}`),
      [...elsewhere].map(([scope, words]) => h('p', { class: 'bad', role: 'alert' }, `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}${words} `, button('Read them again', () => read(scope), 'underlined', { 'data-f': `read${scope}` }))),
      faults > 0 && h('p', { class: 'bad' }, held.length ? `Not saved. ${held.join(' and ')}: its tickets can't move yet. Why is under “Its tickets”.` : 'Not saved. Put right what\'s marked, and save again.'),
      list.length > 0 && [h('p', { class: 'muted' }, 'Not saved yet:'), listed(list)])),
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
  if (at.view !== 'settings') { shown = ''; saved = null; editing = ''; return; }
  parts();
  const tab = at.id, first = firstProject();
  const project = tab !== 'projects' ? '' : page.kept.projects.has(at.project) ? at.project : first;
  allowed.begin({ kept: page.kept, tell: page.tell, draw: page.draw, down: page.down, tools: page.forCards('').tools });
  if (page.ready) {
    const where = `${tab}/${project}`;
    if (shown !== where) { shown = where; trouble = ''; editing = ''; if (tab === 'phone') phone.look(page); else look(tab, project); }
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

  const bar = [tab, pending(), asking, saved, saving, trouble, failed, wrong, page.down, [...elsewhere]];
  if (fresher('settings:bar', bar)) redraw($('setbar'), saveBar());

  const typed = (all) => Object.entries(all || {}).map(([field, value]) => (TYPED.includes(field) ? field : [field, value]));
  const sig = [tab, project, editing, [...unfolded], narrow(), page.down, told.get(project || LAPTOP), told.has(LAPTOP), typed(edits.get(project || LAPTOP)), wrong, trouble, saving && 'saving',
    tab === 'general' && [globalThis.mode.chosen, globalThis.mode.now(), alerts.sig()],
    tab === 'projects' && [[...page.kept.projects.values()].map((one) => [one.id, one.name, edits.has(one.id), standing(one.id)]), project && [switched(page.kept.decisions.values(), project).map((one) => [one.id, one.rev]), askedOf(project)?.id, setup.fetched(), allowed.sigOf(project)]],
    tab === 'tools' && chooses, tab === 'phone' && phone.sig()];
  if (!fresher('settings:form', sig)) { allowed.settle(); return; }
  const none = tab !== 'phone' && page.down && !told.has(tab === 'projects' ? project : LAPTOP) && (page.kept.projects.size || tab !== 'projects');
  const body = none ? h('p', { class: 'muted' }, 'ae isn\'t running.') : tab === 'phone' ? phone.screen(page) : tab === 'projects' ? projects(project) : !told.get(LAPTOP) ? h('p', { class: 'muted' }, trouble || 'Looking at what\'s on this laptop.') : tab === 'tools' ? aiTools() : general();
  redraw(scroll, h('div', { class: `column2${tab === 'projects' && !narrow() ? ' wide' : ''}`, 'data-f': `settings:${tab}/${project}` }, body));
  allowed.settle();
}

/** ae went away and came back, so what was read may be old. */
export const forget = () => { shown = ''; };
