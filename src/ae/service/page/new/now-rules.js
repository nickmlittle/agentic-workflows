// What Now says, from the answer of /api/now. No page in here: see `tests/test_page_now.py`.

import { whoDoes } from '../work-rules.js';

const NAMES = 8; // of files that a yes would delete, that fit in a question
const SETTLES = 500; // ms in which a press was meant for what was there before

const open = (stream) => stream.total - stream.done;
const busy = (p) => p.streams.some((s) => open(s) > 0 || s.flight.length) || Boolean(p.fixes && (p.fixes.flight.length || p.fixes.next.length));

export function heading({ waits, projects }) {
  if (waits.length) return `${waits.length} ${waits.length === 1 ? 'waits' : 'wait'} for you`;
  return projects.length && !projects.some(busy) ? 'All of it is done' : 'Nothing waits for you';
}

export function left(seconds) {
  if (seconds == null) return '';
  const minutes = Math.max(1, Math.round(seconds / 60));
  return minutes < 60 ? `${minutes} min left` : `${Math.round(minutes / 60)} h left`;
}

/** What the chat's box holds to talk a decision over: it's named first, and what was typed there already stays. */
export function aboutDecided(what, had = '') {
  const about = `About “${what}”: `;
  return had.startsWith(about) ? had : about + had;
}

/**
 * The stream that a decided ticket is still lined up in, with what's lined up there, to show what the decision changed.
 * Null for a decision that added no ticket, and once there's work on it or it's gone.
 */
export function preview({ projects }, { ticket, project, stream }) {
  const its = ticket && projects.find((p) => p.project === project)?.streams.find((s) => s.id === stream);
  if (!its || !its.next.some((t) => t.ticket === ticket)) return null;
  return { title: its.title, tickets: its.next.map((t) => ({ title: t.title, added: t.ticket === ticket })) };
}

const PHASES = { plan: 'Plan', design: 'Design', build: 'Build', qa: 'QA', uat: 'UAT' };
const ended = (words) => (/[.!?…]["”')]*$/.test(words) ? words : `${words}.`);

/**
 * What a question's line on Now says before what's recommended: what it costs, and what happens otherwise. That is a
 * choice's detail: of two choices the only one there is, or else that of the one that isn't recommended. `rest` are the
 * choices whose detail isn't in the line.
 */
export function consequences({ kind, many, about, options, pick }) {
  const detailed = options.filter((one) => one.detail);
  const two = kind === 'question' && !many && options.length === 2;
  const other = two && (detailed.length === 1 ? detailed[0] : pick.length === 1 && detailed.find((one) => !pick.includes(one.id)));
  // "If not, …" says by itself which choice it's about.
  const told = other && (/^if\b/i.test(other.detail) ? other.detail : `${other.label}: ${other.detail}`);
  return { words: [about.means, told].filter(Boolean).map(ended).join(' '), rest: detailed.filter((one) => one !== other) };
}

/** In a chat on a phone, what's recommended stands with its reason, and "Why" holds what else there is: the background,
 *  and the `rest` of the choices' details. With neither, the reason is what "Why" holds, so that there always is one. */
export const reasonUnderWhy = ({ about, pick_why }, rest) => (about.background || rest.length ? '' : pick_why || '');

/** The parts of a stream's line: its phase, how far it is, and how long still. */
export function line(s) {
  const paused = s.state === 'paused';
  return [paused ? 'Paused' : s.state === 'done' ? 'Finished' : PHASES[s.phase] || s.phase, `${s.done} of ${s.total}`, s.added > 0 && `${s.added} added`, paused ? '' : left(s.left)].filter(Boolean);
}

/** One for each ticket of a stream: done before, done since the owner was here, or still open. */
export function strips(s) {
  const since = Math.min(s.done_since, s.done);
  return Array.from({ length: s.total }, (_, i) => (i < s.done - since ? 'done' : i < s.done ? 'since' : 'open'));
}

/** A stream's Pause lets the step that's running finish. While one still is, the stream can be stopped at once. */
export const finishing = (s) => s.state === 'paused' && Boolean(s.flight?.some((f) => f.state === 'working'));

export function flight(f) {
  const kind = f.state === 'stuck' || f.state === 'stopped' ? f.state : '';
  const why = f.state === 'waits' ? 'Waits for you' : f.why;
  // What goes on names its step itself, also while it's finishing one before a pause. Anything else is told after it.
  const says = f.state === 'working' ? why || f.name : `${f.name} · ${why}`;
  const at = f.step - 1 + (f.state === 'working' ? 0.5 : 0);
  return { says, kind, along: Math.round((at / f.of) * 100) };
}

export const fileNames = (about) => (about.files || []).map((file) => file.name ?? file);

/** Who has something to do in a piece of work. Everyday work has no second review. */
export const doing = ({ workflow, agreed }) => whoDoes(workflow).filter((row) => agreed.level !== 'everyday' || row.role !== 'second review');

// What `covered.js` shows of what's agreed for a piece of work. `drawn` is only ae's own note of earlier designs. With
// anything else in there, such as a design, the card doesn't have all of it.
const SHOWN = new Set(['what', 'right', 'not', 'know', 'changed', 'into', 'lands', 'repo', 'setup', 'checks', 'leaves_out', 'designs', 'level', 'sensitive', 'branch', 'drawn']);

/** All of it, and every AI tool that would do something is on this laptop. Another one is chosen in today's page. */
function allOfWork({ agreed, workflow }, tools) {
  if (!agreed || !workflow?.length || !Object.keys(agreed).every((key) => SHOWN.has(key)) || (agreed.designs && agreed.designs !== 'none')) return false;
  return doing({ agreed, workflow }).every((row) => tools.some((one) => one.name === row.tool && one.there));
}

/** Each change in full, and each with a choice of its own. */
function allOfChanges({ about, options }) {
  const rows = about.changes;
  return Array.isArray(rows) && rows.length > 0 && rows.length === options.length
    && rows.every((row) => options.some((one) => one.id === row.id) && ['what', 'title', 'now', 'then'].every((part) => typeof row[part] === 'string'));
}

/** All of it, and the text of each ticket. A plan has none for a ticket that was there already, so what it covers isn't here. */
const allOfPlan = (about) => typeof about.outcome === 'string' && ['agreed', 'tickets', 'open'].every((part) => Array.isArray(about[part]))
  && about.tickets.every((one) => typeof one.text === 'string' && one.text.length > 0);

/** Whether all that a yes would cover is in what /api/now says, with `tools` from /api/tools. Otherwise it's answered in
 *  today's page, which shows it. */
export function answersHere(wait, tools = []) {
  if (!wait.options.length || wait.about.designs) return false;
  if (wait.kind === 'tickets') return allOfChanges(wait);
  if (wait.many || wait.options.some((one) => one.id === 'keep' && wait.kind === 'question')) return false;
  if (wait.kind === 'work') return allOfWork(wait.about, tools);
  if (wait.kind === 'plan') return allOfPlan(wait.about);
  if (wait.kind === 'folder') return fileNames(wait.about).length <= NAMES;
  const { what, opens, may_show: shows, plainly } = wait.about;
  if (wait.kind === 'permission' && (what === 'edit' || opens || shows || plainly?.outside?.length)) return false;
  return ['question', 'permission', 'trust', 'held', 'skip'].includes(wait.kind);
}

/** Whether the owner can answer in words of their own too, which is done in today's page. */
export const takesWords = (wait) => wait.kind === 'question' && !wait.many && wait.options.length > 0;

/** Whether a press at `at` can have been meant for a card that has been where it is since `since`. */
export const settled = (since, at) => at - since >= SETTLES;

/** The controls all work has. While it's held: `continue`, and `stop` for what's still running. Otherwise `pause` and
 *  `stop` while there's something listed or running, or none. */
export function allWork({ stopped, running, projects }) {
  if (stopped) return running ? ['continue', 'stop'] : ['continue'];
  return running || projects.some((p) => p.streams.length || p.fixes) ? ['pause', 'stop'] : [];
}

/** What the page says while all work is held: whether ae can be closed yet. */
export function held({ stopped, running }) {
  if (!stopped) return '';
  return running ? 'Finishing what\'s running. Nothing new begins.' : 'Nothing is running. It\'s safe to close and update ae.';
}

/** Asks `ask` as often as it's called. An answer that was asked for before one that's already in may be older than that
 *  one, so it's null. */
export function newest(ask) {
  let asked = 0, had = 0;
  return async () => {
    const mine = ++asked, answer = await ask();
    if (mine < had) return null;
    had = mine;
    return answer;
  };
}

/** What was done since they were last here, by stream. */
export function doneBy({ projects, done }) {
  const names = new Map(projects.flatMap((p) => p.streams.map((s) => [s.id, s.title])));
  const found = new Map();
  for (const one of done) {
    const name = names.get(one.stream) || `${projects.find((p) => p.project === one.project)?.name || ''}, ${one.stream ? 'another stream' : 'small fixes'}`;
    if (!found.has(name)) found.set(name, []);
    found.get(name).push(one);
  }
  return [...found].map(([name, its]) => ({ name, done: its }));
}

/** A chat's own screen, with a `plan` to show beside it if it isn't just the chat's own. */
export const talk = (conversation, plan) => `#chat/${encodeURIComponent(conversation)}${plan ? `/${encodeURIComponent(plan)}` : ''}`;
/** Today's page, for what isn't drawn here yet. */
export const today = (conversation = '') => `../index.html${conversation ? `#${encodeURIComponent(conversation)}` : ''}`;
/** Today's page opens only a lead's talk by its own id, so a worker's goes by its piece of work. */
export const work = (task) => `../index.html#work/${encodeURIComponent(task)}`;
/** A project's settings, in today's page. */
export const settingsOf = (project) => `../index.html#settings/projects/${encodeURIComponent(project)}`;
/** Today's page has no list of a project's backlog. This goes to the project's first chat there, whose lead can be asked.
 *  Nothing for a project that has no chat yet. */
export function backlogOf(project, conversations) {
  const first = conversations.filter((c) => c.project === project && !c.attempt).sort((a, b) => (a.made < b.made ? -1 : 1))[0];
  return first ? today(first.id) : '';
}
/** The current project once a `view` shows, where `of` is the project of its chat. Now is of no one project, so going there
 *  ends it. Chats and what else lies over a chat keep it. */
export const projectAt = (view, of, had) => (view === 'now' ? '' : of || had);
/** Whose backlog the phone's tab opens: the current project, or else the first of the list. */
export const currentProject = (last, projects) => (projects.includes(last) ? last : projects[0] || '');
/** Why a new project can't be called this, or nothing. */
export function refusedName(name, projects) {
  if (!name.trim()) return 'It needs a name.';
  return projects.some((one) => one.name.toLowerCase() === name.trim().toLowerCase()) ? `There's already a ${name.trim()}.` : '';
}
/** Where a question with no shape here is answered: in today's page. */
// Work that's only proposed has no screen of its own there yet: its question is in the lead's talk.
export const lookAt = (wait) => (wait.task && wait.kind !== 'work' ? work(wait.task) : today(wait.conversation));
