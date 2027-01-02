// Settings: this laptop's, the AI tools' and each project's. ae keeps them in the same files as `ae setup` does. Nothing
// counts before it's saved, and what the owner changed stays here until then, also while they're on another screen.
// What's saved is only what was changed, so what isn't on this screen stays as it was. This is what it knows and does:
// `ui/screens/settings` draws it.

import * as api from '../api.js';
import { say } from '../kit.js';
import { lastPart, seeing, switched, tried } from '../rules.js';
import { route } from './chat-rules.js';
import * as says from './now-rules.js';
import * as phone from './phone-settings.js';
import * as setup from './setup.js';
import * as allowed from './work-settings.js';

export const LAPTOP = 'laptop'; // the others are projects, by their id
export const LIST = '#settings';
export const SECTIONS = { general: 'General', tools: 'AI tools', phone: 'Phone' };
const GENERAL = /^(projects_folder|agents_at_once)$/;
export const APP = ['page_command', 'page_address', 'page_files', 'page_setup']; // how its app is run: your yes covers them
export const TERMINAL = ['install_dependencies', 'copy_env_files', 'lead_may_merge_small_fixes'];
export const PICTURES = ['page_listen', 'page_data'];
/** What's said under a box, and what stands in it while it's empty. */
export const HINTS = {
  main: ['Finished work goes there.'],
  check_command: ['Such as its tests. Saving it runs nothing. ae uses it only when work is switched on and the lead names no check.'],
  tickets_repo: ['As owner/name. Saving tries it, and asks you before agents use it.'],
  page_command: ['It starts the page, so agents can see and click it. It runs in a shut container that has Python, Node and git, with a copy of the files that you name below. Saving it runs nothing.', 'python3 demo.py'],
  page_address: ['On the laptop itself, with its port.', ['http', '127.0.0.1:8000/'].join('://')], // joined, as the page's files name no address
  page_files: ['Files and folders in the project, with a comma between them, data too. What you name goes in also where git doesn\'t track it, and nothing else of the project does. Files that usually hold secrets stay out.', 'demo.py, web, fixtures'],
  page_setup: [['Only if its page needs packages. It runs when you type ', { code: 'ae screens set-up' }, ', or when you say yes to a lead, with the internet, over what\'s committed in its main folder. What it puts in node_modules, .venv or the system is there for the page later.'], 'npm ci'],
  page_data: ['Only for a walkthrough\'s pictures. Files and folders, with a comma between them. ae pictures the page on a copy of them, so nothing real changes. Without Docker, the command also has to start the page without them, with made-up data.', 'data'],
  page_listen: ['Only for a walkthrough\'s pictures on a Mac without Docker. Options added to the command that starts its page, or settings such as PORT={port}, that make it listen on that address only.', '--host {address} --port {port}'],
};
export const WORK = [['everyday', 'Everyday work', 'Leads, and whoever builds. Most tickets are this.'], ['risky', 'Risky work', 'A mistake there could expose secrets, lose work or data, or merge or delete the wrong thing.'], ['reviews', 'Reviews', 'Whoever checks finished work. Left on auto, it goes by the level of the work.']];
/** What `auto` gets you, as `ae.settings.USUAL` has it. Other tools choose for themselves. */
export const USUAL = { claude: { everyday: { model: 'sonnet', effort: 'medium' }, risky: { model: 'opus', effort: 'high' } } };

export const told = new Map(); // what ae has, as this page last read it
export const edits = new Map(); // what the owner changed and hasn't saved, by field. Empty for answers that are fine as they are
const moved = new Map(); // how often each was changed or saved, so that a read that began before doesn't count
export const unfolded = new Set(); // what's folded away and was opened: a project's id, or the laptop for its terminal agents
// `editing` is the line that's being changed, `listOpen` a phone's list of changes, and `chooses` that the owner asked to
// choose models themselves. `trouble` is with reading them, `failed` with saving.
export const ui = { editing: '', listOpen: false, chooses: false, wrong: {}, trouble: '', failed: '', asking: null, saved: null, saving: false, elsewhere: new Map() };
let back = null; // the box Enter was pressed in
let page; // what `page.js` gives
let shown = '';

/** The screen's own element, once it's drawn. */
const q = (what) => document.getElementById('screens')?.querySelector(what);
const marked = (f) => q(`[data-f="${f}"]`);
const heading = () => q('.screen > .head h1');
export const unsaved = () => edits.size > 0;
/** Escape takes back what's open, if anything is: a question, or a line that's being changed. */
export function shutAsk() {
  if (ui.saving) return true; // what's on its way stays as it was typed
  if (ui.asking) { goBack(); return true; }
  if (allowed.shut()) return true;
  const key = document.activeElement?.closest?.('.edit')?.getAttribute('data-key') || ui.editing;
  if (!key || !marked(`cancel${key}`)) return false;
  cancel(...key.split('|'));
  return true;
}
addEventListener('beforeunload', (e) => { if (unsaved()) e.preventDefault(); }); // the browser asks, as a reload would lose it
export const narrow = () => matchMedia('(max-width: 899px)').matches;

/* ---- what's there, and what's changed ---- */
export const nameOf = (scope) => page.kept.projects.get(scope)?.name || '';
export const valueOf = (scope, field) => edits.get(scope)?.[field] ?? told.get(scope)?.values[field];
export const toolOf = (name) => told.get(LAPTOP).tools.find((one) => one.name === name);
const codexGone = () => !toolOf('codex')?.there;
export const labelOf = (name) => toolOf(name)?.label || name;
/** The owner's yes under which work is on in that project, if it is. */
export const onIn = (id) => {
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
    ui.elsewhere.delete(scope);
    if (!quiet) ui.trouble = none && edits.has(scope) ? `${nameOf(scope)}: ${none}` : '';
  } catch (error) { if (!quiet) ui.trouble = error.message || 'ae isn\'t running.'; }
  reading.delete(scope);
  page.draw();
}

/** What's shown is read again as it's opened, unless something in it was changed: then ae says when the file was too.
 *  The list says how each project stands, so all of them are read. */
function look(section, project) {
  const scope = section === 'projects' ? project : LAPTOP;
  if (scope && !edits.has(scope)) read(scope);
  if (project) allowed.look(project);
  if (scope !== LAPTOP && !told.has(LAPTOP)) read(LAPTOP, true);
  for (const id of page.kept.projects.keys()) if (id !== project && !edits.has(id)) read(id, true);
}

/** Takes it as it is: ae has no answers yet, and what's suggested is fine. */
export function asIs(id) { touch(id); edits.set(id, {}); ui.saved = null; page.draw(); }
/** Opens a line of a yes to change it. */
export function opens(id, field) { ui.editing = `${id}|${field}`; page.draw(); marked(`${id}${field}`)?.focus(); }

export function change(scope, field, value) {
  if (ui.saving) return; // the page doesn't take anything then either
  touch(scope);
  const now = { ...edits.get(scope), [field]: value }, at = told.get(scope);
  if (value === at.values[field]) delete now[field];
  if (field === 'stays' && value === 'yes') delete now.lead_may_merge_small_fixes; // on the laptop the owner approves every merge
  if (field === 'tickets') { // its own repo is what Setup begins with too
    if (value === 'files') delete now.tickets_repo; else if (!(now.tickets_repo ?? at.values.tickets_repo) && at.origin) now.tickets_repo = at.origin;
  }
  if (Object.keys(now).length || at.answered === false && edits.has(scope)) edits.set(scope, now); else edits.delete(scope);
  if (ui.wrong[scope]) delete ui.wrong[scope][field];
  ui.asking = null; ui.saved = null; ui.failed = '';
  page.draw();
}

/** One line that was opened is as it was again. */
export function cancel(scope, field) {
  const now = { ...edits.get(scope) };
  delete now[field];
  if (Object.keys(now).length) edits.set(scope, now); else if (told.get(scope).answered !== false) edits.delete(scope);
  touch(scope);
  if (ui.wrong[scope]) delete ui.wrong[scope][field];
  ui.editing = ''; ui.asking = null; ui.saved = null; ui.failed = '';
  page.draw();
  marked(`change${scope}|${field}`)?.focus();
}
// The top of what you're in: what's opened, and the list's own heading only with nothing opened.
const toTop = () => (marked('setitle') || heading())?.focus({ preventScroll: true });
export function putBack() {
  ui.editing = '';
  edits.clear(); ui.elsewhere.clear(); ui.wrong = {}; ui.asking = null; ui.saved = null; ui.trouble = ui.failed = '';
  shown = ''; // read again
  page.draw();
  toTop(); // the button is gone
}
export function closeSaved() { ui.saved = null; page.draw(); toTop(); }
export const readAgain = read;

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
export const pending = () => [...edits].flatMap(([scope, all]) => {
  const list = Object.entries(all).map(([field, value]) => line(scope, field, told.get(scope).values?.[field] ?? '', value));
  return list.length ? list : [{ what: `${nameOf(scope)}: the answers as they are` }];
});
const AT_ONCE = ['projects_folder', 'agents_at_once', 'tickets', 'tickets_repo', ...APP]; // ae reads these anew each time
const FIXED = ['stays', 'main', 'check_command']; // where work is on, these go by the yes
/** What a saved change means for work that's on. */
function counts(scope, field, now) {
  const yes = scope !== LAPTOP && onIn(scope)?.about, shuts = field === 'stays' && now === 'yes';
  return { shuts, stops: shuts && yes?.lands === 'github', later: yes && FIXED.includes(field) && !shuts ? nameOf(scope) : '' };
}
export function whenItCounts(list) {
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
export function besides(list) {
  const did = (field) => list.some((one) => one.field === field), tool = list.find((one) => one.field === 'tool'), leads = tool ? openLeads() : [];
  const here = tool && told.get(LAPTOP).tools.find((one) => one.label === tool.now);
  return [did('agents_at_once') && 'Nothing that goes on is stopped.', did('projects_folder') && 'ae doesn\'t move your repos there.', did('tickets') && 'Tickets it has now stay where they are.',
    leads.length > 0 && `${leads.length === 1 ? 'This lead is open and keeps what it began with' : 'These leads are open and keep what they began with'}: ${leads.join(', ')}. For a new one, go there and type /fresh. Work you approved keeps what you approved.`,
    here && !here.terminal && `ae in a terminal can't open agents with ${here.label} yet, and saving in ae setup puts Claude Code back.`].filter(Boolean).join(' ');
}

/* ---- saving ---- */
/** Everything that was changed. What ae has to ask first is asked, and what's wrong stays here with why. */
export async function save(agreed = {}) {
  if (ui.saving || page.down) return;
  ui.saving = true; ui.asking = null; ui.failed = ''; ui.wrong = {};
  const done = ui.saved?.going ? ui.saved.list : [];
  ui.saved = null; page.draw();
  let laptopToo = false;
  try {
    for (const [scope, changed] of [...edits]) {
      const was = told.get(scope), given = { mark: was.mark, changed };
      if (scope !== LAPTOP && onIn(scope)?.about.page_command && APP.some((field) => field in changed)) { // a yes came while they typed
        ui.failed = `${nameOf(scope)}: Your yes covers its app now, so what you typed for it can't be saved. Tell the lead, or press Put it back.`;
        continue;
      }
      const got = await (scope === LAPTOP ? api.post('save_settings', given) : api.post('save_project', { project: scope, agreed: agreed[scope] || [], ...given }));
      if (got.wrong) { ui.wrong[scope] = got.wrong; continue; }
      if (got.elsewhere) { ui.elsewhere.set(scope, got.elsewhere); continue; }
      if (got.asks) { ui.asking = { scope, question: got.asks.find((one) => !(agreed[scope] || []).includes(one)), agreed }; break; }
      if (got.why_not) { ui.failed = `${nameOf(scope)}: ${got.why_not}`; continue; }
      const values = got.now.values || {}, fields = Object.keys(values).filter((field) => values[field] !== was.values?.[field]);
      const list = fields.map((field) => ({ ...line(scope, field, was.values?.[field] ?? '', values[field] ?? ''), ...counts(scope, field, values[field]) }));
      done.push(...(list.length ? list : [{ what: Object.keys(changed).length ? `${scope === LAPTOP ? '' : `${nameOf(scope)}: `}nothing was different` : `${nameOf(scope)}: the answers as they are` }]));
      told.set(scope, got.now); edits.delete(scope); touch(scope);
      if (scope === LAPTOP) { laptopToo = true; for (const one of [...told.keys()]) if (one !== LAPTOP && !edits.has(one)) told.delete(one); } // they may be in another folder now
    }
  } catch (error) { ui.failed = error.message || 'ae isn\'t running.'; }
  ui.saving = false;
  if (done.length) ui.saved = { list: done, going: Boolean(ui.asking) };
  if (laptopToo) page.tools(); // what's proposed can be given to another agent, with these
  const first = Object.keys(ui.wrong)[0];
  const to = first && (first === LAPTOP ? (GENERAL.test(Object.keys(ui.wrong[first])[0]) ? '#settings/general' : '#settings/tools') : `#settings/projects/${encodeURIComponent(first)}`);
  const at = route(location.hash), entered = back;
  back = null;
  if (!first && !ui.asking) ui.editing = '';
  if (at.view !== 'settings') { page.draw(); return; }
  if (to) goTo(to);
  else if (laptopToo) look(at.id, at.project); // the projects may be others now
  page.draw();
  if (ui.asking) q('.savebar h3')?.focus({ preventScroll: true });
  else if (first) q('[aria-invalid="true"]')?.focus();
  else {
    if (entered) (marked(`${entered.scope}${entered.field}`) || marked(`change${entered.scope}|${entered.field}`))?.focus({ preventScroll: true });
    else if (document.activeElement === document.body) keepFocus();
    if (ui.saved) say(`Saved. ${ui.saved.list.map((one) => one.what).join('. ')}.`);
  }
}
/** Enter in a box saves, as Save does, and leaves the keyboard there. */
export function enter(scope, field) { back = { scope, field }; save(); }
/** To what's wrong. What's open takes the other's place, so that back still leads to the list. */
function goTo(to) {
  if (location.hash === to) return;
  if (location.hash === LIST) { location.hash = to; history.replaceState({ list: LIST }, ''); } else history.replaceState(history.state, '', to);
}
const keepFocus = () => (marked('savesettings') || marked('setitle') || heading())?.focus({ preventScroll: true });
export function goBack() { ui.asking = null; page.draw(); keepFocus(); }
export const agree = () => { const { scope, question, agreed } = ui.asking; save({ ...agreed, [scope]: [...agreed[scope] || [], question] }); };

export function standing(id) {
  const at = told.get(id);
  if (!at) return '';
  if (at.why_not) return 'no folder';
  if (at.answered === false) return 'no answers yet';
  const on = onIn(id)?.about, goes = (stays) => (stays ? 'stays on this laptop' : at.on_github ? 'goes to GitHub' : 'may be pushed');
  const yes = onIn(id), seen = askedOf(id) ? ', waits for your yes' : yes && seeing(yes) === 'failed' ? ', can\'t be seen' : '';
  return `${on ? `work on, ${goes(on.lands === 'laptop')}` : `work off, ${goes(at.values.stays === 'yes')}`}${seen}`;
}
/** The question about its set-up that waits for an answer. */
export const askedOf = (id) => [...page.kept.decisions.values()].find((one) => one.kind === 'switch' && one.project === id && one.state === 'open');
/** The last yes there, also one that was switched off since. */
export const lastYes = (id) => [...page.kept.decisions.values()].filter((one) => one.kind === 'switch' && one.project === id && one.state === 'answered' && one.choices[0] === 'yes')
  .sort((a, b) => a.asked.localeCompare(b.asked)).at(-1) || page.wasOn.get(id);
/** The chat with the project's lead: the one that the last yes was given in, or its first. */
export const leadOf = (id, yes) => yes?.conversation || [...page.kept.conversations.values()].filter((one) => one.project === id && !one.attempt).sort((a, b) => (a.made < b.made ? -1 : 1))[0]?.id;

export const trying = (yes) => seeing(yes) === 'going' || tried(yes) === 'going';
/** Whether the yes is shown line by line. While it isn't, what would be changed there is under More settings. */
export const inLines = (id) => { const on = onIn(id), yes = on || lastYes(id); return Boolean(yes) && !askedOf(id) && !(on && (trying(on) || seeing(on) === 'failed')); };

export function moreFields(id) {
  const lines = inLines(id), yes = onIn(id) || lastYes(id), stays = valueOf(id, 'stays') === 'yes';
  const covered = onIn(id)?.about.page_command || lines && yes.about.page_command; // its app's lines are above
  return [...(lines ? [] : [...(stays && !told.get(id).gone ? ['main'] : []), 'check_command']), ...(covered ? [] : APP), ...PICTURES, ...TERMINAL];
}
/** Whether the owner chose any model or effort themselves, or has asked to. */
export const chosenThemselves = () => ui.chooses || told.get(LAPTOP).tools.some((tool) => WORK.some(([work]) => ['model', 'effort'].some((part) => {
  const field = `${tool.name}.${work}.${part}`, value = valueOf(LAPTOP, field);
  return value !== undefined && value !== 'auto' && !(work === 'reviews' && value === 'high') && !(work === 'risky' && part === 'effort' && value === 'high');
})));
export function byLevel() {
  for (const tool of told.get(LAPTOP).tools) for (const [work] of WORK) for (const part of ['model', 'effort']) {
    const field = `${tool.name}.${work}.${part}`, usual = work === 'risky' && part === 'effort' ? 'high' : 'auto';
    if (told.get(LAPTOP).values[field] !== undefined) change(LAPTOP, field, usual);
  }
  ui.chooses = false;
  page.draw();
}
export function chooseMyself() { ui.chooses = true; page.draw(); }
export function fold(key, open) { if (open) unfolded.delete(key); else unfolded.add(key); page.draw(); }

/* ---- the screen ---- */
/** Before the screen is drawn: what it shows is read as it's opened. */
export function draw(given) {
  page = given;
  const at = route(location.hash);
  if (at.view !== 'settings') { shown = ''; ui.saved = null; ui.editing = ''; return; }
  const project = page.kept.projects.has(at.project) ? at.project : '';
  allowed.begin({ kept: page.kept, tell: page.tell, draw: page.draw, down: page.down, tools: page.forCards('').tools });
  if (!page.ready) return;
  const where = `${at.id}/${project}`;
  if (shown !== where) { shown = where; ui.trouble = ''; ui.editing = ''; if (at.id === 'phone') phone.look(page); else look(at.id, project); }
}
/** After it's drawn. */
export const drawn = () => { if (route(location.hash).view === 'settings') allowed.settle(); };

/** ae went away and came back, so what was read may be old. */
export const forget = () => { shown = ''; };
