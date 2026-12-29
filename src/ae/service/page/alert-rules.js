// What the browser alerts the owner to: what happened, the words for it and where a press goes. Like `rules.js`, it
// touches nothing outside itself. The words are ae's own, with the project's name and the title of the work. What a file
// or an agent says is never in one, as an alert also shows on a locked screen.

import { helperOf, inOne, inOneLine, many, trouble, tried } from './rules.js';
import { isDesign, keyOf, nameOf, quiet, whyHeld } from './work-rules.js';

/** The kinds, each with a switch of its own. `on` is how it begins. */
export const KINDS = [
  { id: 'you', name: 'Something needs you', about: 'A question of a lead, or of someone at work.', on: true },
  { id: 'merge', name: 'Work is ready to merge, or has merged', about: '', on: true },
  { id: 'stuck', name: 'Something failed or got stuck', about: 'Work that can\'t go on by itself, or a lead that can\'t answer.', on: true },
  { id: 'main', name: 'The tests on main broke', about: 'Once ae finds out, which is when it\'s about to merge something by itself.', on: true },
  { id: 'said', name: 'The lead has answered', about: 'While you were elsewhere.', on: true },
  { id: 'stages', name: 'Each stage that begins or ends', about: '', on: false },
];
export const isOn = (chosen, id) => chosen[id] ?? KINDS.find((one) => one.id === id).on;

const LONGEST = 80;
const short = (text) => { const line = inOneLine(text), all = [...line]; return all.length > LONGEST ? `${all.slice(0, LONGEST).join('').trimEnd()}…` : line; };
const named = (title) => `“${short(title)}”`;
const CANT = { missing: 'its AI tool isn\'t on this laptop', 'signed out': 'its AI tool is signed out', 'no folder': 'the project\'s folder isn\'t there', elsewhere: 'it\'s open somewhere else' };

/** Whether ae doesn't merge this by itself, though the owner lets her rip, because main is broken. The words for that are at the
 *  end of the question then: see `_how_main_is` and `Works._in_the_way`. Not if ae only can't tell how main is. */
export const mainBroke = (decision) => decision.kind === 'merge' && / is broken: .+ failed there on GitHub\. So it doesn't merge by itself\. ae looks again every \d+ minutes\.$/.test(decision.question);

/** What a question is, without any of its own words. */
function asks(decision, work, role) {
  const { kind, about } = decision, title = work ? named(work.task.title) : '', who = helperOf(decision, `the ${role || 'lead'}`).replace(/^./, (first) => first.toUpperCase());
  if (kind === 'work') return `Build ${named(about.title)}? It needs your yes.`;
  if (kind === 'merge') return mainBroke(decision) ? `The tests on main broke. ${title} waits for you.` : about.fits ? `${title} is ready to merge. It needs your yes.` : `${title} can't be merged as it is.`;
  if (kind === 'held' && isDesign(work)) return `The designer of ${title} couldn't finish, and needs you.`;
  if (kind === 'held') return whyHeld(decision, work) === 'failed' ? `${title} failed several times, and needs you.` : `${title} can't go on, and needs you.`;
  if (kind === 'skip') return `May a stage of ${title} be skipped?`;
  if (kind === 'tickets') return `The lead proposes ${many(about.changes.length, 'ticket change')}.`;
  if (kind === 'switch') return 'The lead asks whether work may be built here.';
  if (kind === 'plan') return 'The lead has a plan for you to agree to.';
  if (kind === 'trust') return 'May the lead work in this folder?';
  return `${who} ${kind === 'permission' ? 'asks whether it may do something' : 'has a question'}${title && `, in ${title}`}.`;
}

/** All that has happened so far, as it's still so now. Each has an `id` that's the same for as long as it's the same thing,
 *  and `at`, when it happened, or `rev`, the change it came with. What's `over` stays so. `works` has the work that the page has all of. */
export function happened({ projects, conversations, sessions, decisions, works, entriesOf, taskOf, roleOf }) {
  const list = [], all = [...decisions.values()];
  const add = (id, kind, talk, what, more = {}) => { if (conversations.has(talk)) list.push({ id, kind, what, talk, name: projects.get(conversations.get(talk).project)?.name || '', task: '', stage: '', key: '', open: false, over: false, ...more }); };
  for (const one of all) {
    const task = taskOf(one), work = works.get(task);
    if (one.state === 'open') {
      if ((task && !work && one.kind !== 'work') || quiet(one, work)) continue; // without its work nobody can tell yet what it is
      const beside = one.kind === 'work' ? inOne(one, all) : [];
      if (beside.length && beside[0] !== one) continue; // it's one question
      const kind = mainBroke(one) ? 'main' : { merge: one.about.fits ? 'merge' : 'stuck', held: 'stuck' }[one.kind] || 'you';
      add(`asks ${one.id}`, kind, work?.task.conversation || one.conversation, beside.length ? `Build ${beside.length} things? They need your yes.` : asks(one, work, roleOf(one)), { at: Date.parse(one.asked), task: one.kind === 'work' ? '' : task, key: keyOf(one), open: true });
    } else if (one.kind === 'switch' && one.choices?.[0] === 'yes' && tried(one) === 'failed') add(`tried ${one.id} ${one.outcome.try.at}`, 'stuck', one.conversation, 'The project\'s checks failed when ae tried them. No new work can begin.', { at: Date.parse(one.outcome.try.at) });
  }
  for (const work of works.values()) {
    const { task, stages } = work;
    const at = (when, stage = '') => ({ at: Date.parse(when), task: task.id, stage, over: true }), title = named(task.title);
    if (task.state === 'done' && !isDesign(work)) add(`merged ${task.id}`, 'merge', task.conversation, `${title} is merged.`, at(task.ended));
    for (const one of stages) {
      if (one.plan.role === 'ae') continue; // the merge has alerts of its own
      if (one.began) add(`began ${one.id}`, 'stages', task.conversation, `${title}: ${stageName(one)} has begun.`, at(one.began, one.name));
      if (one.state === 'done' && one.ended) add(`ended ${one.id}`, 'stages', task.conversation, `${title}: ${stageName(one)} is done.`, at(one.ended, one.name));
    }
  }
  for (const { id } of conversations.values()) {
    const entries = entriesOf(id), session = [...sessions.values()].findLast((one) => one.conversation === id), its = all.filter((one) => one.conversation === id);
    const wrong = trouble(entries);
    if (wrong && wrong.how !== 'limit') {
      const note = entries.findLast((one) => one.kind === 'note' && one.data.how === wrong.how);
      add(`wrong ${note.id}`, 'stuck', id, `The lead can't answer${CANT[wrong.how] ? `: ${CANT[wrong.how]}` : ''}.`, { rev: note.rev });
      continue;
    }
    const said = answer(entries, session, its);
    if (said) add(`said ${said.to}`, said.failed ? 'stuck' : 'said', id, said.failed ? 'The lead stopped before it had answered.' : 'The lead has answered.', { asks: Boolean(said.asks), rev: said.rev, over: true });
  }
  return list;
}
const stageName = (stage) => { const name = nameOf(stage.name); return name.charAt(0).toLowerCase() + name.slice(1); };

/** What the lead's last turn answered: the owner's last message, or what they chose since. There's one answer to each, so what
 *  the lead says without being asked is none. */
function answer(entries, session, decisions) {
  if (!session || ['working', 'starting'].includes(session.state)) return null;
  const asked = entries.findLast((one) => one.kind === 'message' && one.by === 'owner' && one.state === 'done');
  const chose = decisions.filter((one) => one.state === 'answered' && ['question', 'permission', 'tickets', 'plan'].includes(one.kind) && !one.outcome?.yes).sort((a, b) => a.answered.localeCompare(b.answered)).at(-1);
  const later = chose && (!asked || chose.answered > asked.made);
  if (!asked && !chose) return null;
  const since = entries.filter((one) => (later ? one.made > chose.answered : one.place > asked.place)), last = since.findLast((one) => one.by === 'lead' && one.kind === 'message' || one.kind === 'note' && one.session);
  if (!last || (last.kind === 'message' && last.state !== 'done')) return null;
  const to = later ? chose.id : asked.id, asks = decisions.some((one) => one.state === 'open' && !['merge', 'held', 'skip', 'folder'].includes(one.kind) && one.asked > (later ? chose.answered : asked.made));
  if (last.kind === 'message') return { to, asks, rev: last.rev };
  return ['failed', 'ended'].includes(last.data.how) ? { to, failed: true, rev: last.rev } : null;
}

/** Whether they want to hear of it. A lead that asks something has answered with that, so it's one alert and not two. */
export const wanted = (one, chosen) => isOn(chosen, one.kind) && !(one.asks && isOn(chosen, 'you'));

/** Whether they have that very thing in front of them. `focused` is whether they're on this page at all. */
export function looking(one, { focused, view, beside, desk }) {
  if (!focused) return false;
  if (desk) return desk.what === 'work' ? Boolean(one.task) && desk.task === one.task : Boolean(one.key) && desk.item === one.key;
  return one.task ? one.task === beside : view === one.talk;
}

const MOST = 4; // lines
/** One alert for all of these: { title, body, to }. */
export function alertOf(list) {
  const [first] = list, names = new Set(list.map((one) => one.name)), whole = new Set(list.map(place)).size === 1;
  const to = whole ? (first.task ? { task: first.task, stage: list.length === 1 ? first.stage : '' } : { talk: first.talk }) : list.some((one) => one.open) ? { inbox: true } : names.size === 1 ? { talk: first.talk } : {};
  if (list.length === 1) return { title: short(first.name), body: first.what, to };
  const lines = list.slice(0, MOST).map((one) => (names.size > 1 ? `${short(one.name)}: ${one.what}` : one.what));
  return { title: names.size > 1 ? `${list.length} things in ${names.size} projects` : `${short(first.name)}: ${list.length} things`, body: [...lines, list.length > MOST && `And ${list.length - MOST} more.`].filter(Boolean).join('\n'), to };
}
const place = (one) => one.task || one.talk;
