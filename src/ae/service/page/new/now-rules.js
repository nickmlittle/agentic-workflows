// What Now says, from the answer of /api/now. No page in here: see `tests/test_page_now.py`.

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

/** The parts of a stream's line: its phase, how far it is, and how long still. */
export function line(s) {
  const paused = s.state === 'paused';
  return [paused ? 'Paused' : s.phase, `${s.done} of ${s.total}`, paused ? '' : left(s.left)].filter(Boolean);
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
  const says = f.state === 'waits' ? 'Waits for you' : f.why || f.name;
  const at = f.step - 1 + (f.state === 'working' ? 0.5 : 0);
  return { says, kind, along: Math.round((at / f.of) * 100) };
}

export const fileNames = (about) => (about.files || []).map((file) => file.name ?? file);

/** Whether all that a yes would cover is in what /api/now says. Otherwise it's answered in today's page, which shows it. */
export function answersHere(wait) {
  if (wait.many || !wait.options.length || wait.about.designs || wait.options.some((one) => one.id === 'keep' && wait.kind === 'question')) return false;
  if (wait.kind === 'folder') return fileNames(wait.about).length <= NAMES;
  const { what, opens, may_show: shows, plainly } = wait.about;
  if (wait.kind === 'permission' && (what === 'edit' || opens || shows || plainly?.outside?.length)) return false;
  return ['question', 'permission', 'trust', 'held', 'skip'].includes(wait.kind);
}

/** Whether the owner can answer in words of their own too, which is done in today's page. */
export const takesWords = (wait) => wait.kind === 'question' && !wait.many && wait.options.length > 0;

/** Whether a press at `at` can have been meant for a card that has been where it is since `since`. */
export const settled = (since, at) => at - since >= SETTLES;

/** Which control all work has: `continue` when the owner stopped it, `stop` while there's something listed, or none. */
export function allWork({ stopped, projects }) {
  if (stopped) return 'continue';
  return projects.some((p) => p.streams.length || p.fixes) ? 'stop' : '';
}

/** What was done since they were last here, by stream. */
export function doneBy({ projects, done }) {
  const names = new Map(projects.flatMap((p) => p.streams.map((s) => [s.id, s.title])));
  const found = new Map();
  for (const one of done) {
    const name = names.get(one.stream) || `${projects.find((p) => p.project === one.project)?.name || ''}, ${one.stream ? 'another stream' : 'small fixes'}`;
    if (!found.has(name)) found.set(name, []);
    found.get(name).push(one.title);
  }
  return [...found].map(([name, titles]) => ({ name, titles }));
}

/** A chat's own screen. */
export const talk = (conversation) => `#chat/${encodeURIComponent(conversation)}`;
/** Today's page, for what isn't drawn here yet. */
export const today = (conversation = '') => `../index.html${conversation ? `#${encodeURIComponent(conversation)}` : ''}`;
/** Today's page opens only a lead's talk by its own id, so a worker's goes by its piece of work. */
export const work = (task) => `../index.html#work/${encodeURIComponent(task)}`;
/** Where a question with no shape here is answered: in today's page. */
// Work that's only proposed has no screen of its own there yet: its question is in the lead's talk.
export const lookAt = (wait) => (wait.task && wait.kind !== 'work' ? work(wait.task) : today(wait.conversation));
