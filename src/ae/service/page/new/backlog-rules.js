// What the Backlog shows of a project's tickets, from /api/backlog and what Now knows. No DOM here, so that it can be
// tried by itself.

import { flight, need } from './now-rules.js';

const GROUPS = [['needs', 'Needs you'], ['progress', 'In progress'], ['ready', 'Ready'], ['idea', 'Ideas'], ['later', 'Later'], ['done', 'Done'], ['dropped', 'Dropped']];
export const SAID = { needs: 'Needs you', progress: 'In progress', ready: 'Ready', idea: 'Idea', later: 'Later', done: 'Done', dropped: 'Dropped' };
const FOLDED = { later: true, done: true, dropped: true };
const FEW = 6; // how many ideas show before "Show all"
const PARTS = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
const RANK = { high: 0, medium: 1, low: 2 };

export const closed = (t) => t.status === 'done' || t.status === 'dropped';

/** What Now knows of a project's tickets: the open question of each, its build, the stream it's lined up in, and which
 *  were done since the owner left. */
export function factsOf(project, now) {
  const its = now?.projects.find((p) => p.project === project), streams = its?.streams || [];
  const flights = [...streams.flatMap((s) => s.flight || []), ...its?.fixes?.flight || []];
  return {
    waits: new Map((now?.waits || []).filter((w) => w.project === project && w.ticket).map((w) => [w.ticket, w])),
    flights: new Map(flights.map((f) => [f.ticket, f])),
    lined: new Map(streams.filter((s) => s.state !== 'planned').flatMap((s) => (s.next || []).filter((one) => one.ticket).map((one) => [one.ticket, s.title]))),
    starts: new Map((now?.starts || []).filter((one) => one.project === project).map((one) => [one.ticket, one])),
    worked: new Set((now?.worked || []).filter((one) => one.project === project).map((one) => one.ticket)),
    since: new Set((now?.done || []).filter((one) => one.project === project).map((one) => one.ticket)),
  };
}

/** Where a ticket stands in the list. */
export function groupOf(t, facts) {
  if (closed(t)) return t.status;
  if (facts.waits.has(t.id) || t.status === 'needs decision') return 'needs';
  if (facts.flights.has(t.id) || t.status === 'in progress' || t.status === 'in review') return 'progress';
  return t.status === 'ready' || t.status === 'later' ? t.status : 'idea';
}

/** What it waits for that isn't done. */
export const waitsFor = (t, byId) => t.blocked_by.map((id) => byId.get(id)).filter((one) => one && !closed(one));

export const day = (at) => (at ? new Date(at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : '');

/** Whether it's the usual question about starting one ticket, with no design. */
export const asksToStart = (wait) => wait.kind === 'work' && !wait.about.agreed?.design;

/** Only one that nobody works on, and that isn't done or waiting for the owner, can be asked to start. */
export const canBeStarted = (t, facts) => ['ready', 'idea', 'later'].includes(groupOf(t, facts)) && !facts.lined.has(t.id) && !facts.worked.has(t.id);

/** The few words beside a ticket's name. `strong` needs them, and `bad` is stuck. */
export function words(t, facts, byId) {
  const group = groupOf(t, facts), wait = facts.waits.get(t.id), going = facts.flights.get(t.id);
  if (group === 'needs') return { says: wait ? asksToStart(wait) ? 'Start it? Needs your yes' : need(wait) : 'Needs a decision', strong: true };
  const start = facts.starts.get(t.id);
  if (start?.state === 'asking') return { says: 'Asking the lead…' };
  if (start?.state === 'failed') return { says: 'Couldn\'t ask the lead', bad: true };
  if (group === 'progress') {
    if (!going) return { says: t.status === 'in review' ? 'In review' : 'In progress' };
    const its = flight(going);
    return its.kind === 'stuck' ? { says: its.says, bad: true } : { says: its.says };
  }
  if (group === 'done') return { says: t.closed ? `Done ${day(t.closed)}` : 'Done' };
  if (group === 'dropped') {
    const why = [...t.comments].reverse().find((one) => one.startsWith('Dropped: '));
    return { says: why ? why.slice('Dropped: '.length).split('\n')[0] : '' };
  }
  const bits = [t.priority === 'high' && 'High priority', t.type === 'bug' && 'Bug'];
  const stream = facts.lined.get(t.id), blockers = waitsFor(t, byId);
  if (stream) bits.push(`Starts by itself in “${stream}”`);
  else if (blockers.length) bits.push(`Waits for ${blockers.map((one) => `“${one.title}”`).join(' and ')}`);
  return { says: bits.filter(Boolean).join(' · ') };
}

/** Whether a ticket is what was typed to find: its number, or words of its title, description, comments or stream. */
export function matches(t, find, byId) {
  const q = find.trim().toLowerCase();
  return !q || t.id === q.replace('#', '') || [t.title, t.text, byId.get(t.parent)?.title || '', ...t.comments].some((one) => one.toLowerCase().includes(q));
}

const sorted = (list, group) => [...list].sort((a, b) => (group === 'done' || group === 'dropped'
  ? b.closed.localeCompare(a.closed) || Number(b.id) - Number(a.id)
  : (RANK[a.priority] ?? 1) - (RANK[b.priority] ?? 1) || Number(a.id) - Number(b.id)));

/** The groups that have something, each with the tickets that show. An epic is a stream, so it has no row. While
 *  something is being found every group is open and whole. `folded` and `all` are what the owner changed, by group. */
export function groups(tickets, facts, { find, folded, all }) {
  const byId = new Map(tickets.map((t) => [t.id, t])), q = find.trim();
  const rows = tickets.filter((t) => t.type !== 'epic' && matches(t, find, byId));
  return GROUPS.map(([id, name]) => {
    const list = sorted(rows.filter((t) => groupOf(t, facts) === id), id);
    const shut = !q && (folded[id] ?? Boolean(FOLDED[id]));
    const few = id === 'idea' && !q && !all[id] && list.length > FEW;
    return { id, name, count: list.length, folded: shut, shown: shut ? [] : few ? list.slice(0, FEW) : list, more: !shut && few,
      since: id === 'done' ? list.filter((t) => facts.since.has(t.id)).length : 0 };
  }).filter((group) => group.count);
}

/** The steps of one that's being built, in six parts. Everyday work has no second review, so those are `off`. */
export function steps(going, level) {
  if (!going || going.of !== PARTS.length) return [];
  const stuck = going.state === 'stuck' || going.state === 'stopped';
  return PARTS.map((name, i) => ({ name, how: level !== 'risky' && (i === 3 || i === 4) ? 'off' : i < going.step - 1 ? 'done' : i === going.step - 1 ? (stuck ? 'stuck' : 'current') : 'open' }));
}

/** The chat in which the project's lead is asked: its oldest that's no stream's and no worker's. */
export function leadChat(project, conversations) {
  return conversations.filter((c) => c.project === project && !c.attempt && !c.stream && !c.away).sort((a, b) => (a.made < b.made ? -1 : 1))[0] || null;
}
