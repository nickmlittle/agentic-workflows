// One ticket: its row in a build that waits, in the backlog or in a build that was started, and what opens beside.

import * as says from 'ae:rules';
import { Bang, Button, Pane, Row, Spinner, StateMark } from '../../design/react/index.js';
import { Field, menu } from './parts.jsx';
import { answer, draw, listOf, move, pause, pick, send, shut, step, targets, toggle, ui } from './store.js';

const drag = (id) => (e) => { e.dataTransfer.setData('text/plain', `ticket:${id}`); e.dataTransfer.effectAllowed = 'move'; };
export const dragged = (e) => { const [what, id] = String(e.dataTransfer.getData('text/plain')).split(':'); return what === 'ticket' ? id : ''; };
/** The grips can be dragged too. */
export const gripped = (list) => list?.querySelectorAll('.grip').forEach((one) => one.setAttribute('draggable', 'true'));
const over = (e, on) => e.currentTarget.parentNode.classList[on ? 'add' : 'remove']('drop-here');

const picking = (t) => ({ picked: ui.picked.has(t.id), onPick: (yes) => pick(t.id, yes), pickLabel: `Select ${t.title}` });

export function TicketRow({ t, list }) {
  const build = list === 'backlog' ? null : answer().builds.find((b) => b.id === list);
  const places = [...targets().map((b) => [b.name, () => move([t.id], b.id), `add:${t.id}:${b.id}`]), ['A new build', () => move([t.id], 'new'), `add:${t.id}:new`]];
  const quick = !build && !ui.selecting && !t.minutes && (targets().length
    ? menu(`add:${t.id}`, `Add ${t.title} to a build`, places, 'Add to…')
    : <Button data-f={`start:${t.id}`} onClick={() => move([t.id], 'new')}>Start a build</Button>);
  return (
    <Row id={t.id} name={t.title} mark={<StateMark state="todo" />} data-f={`t:${t.id}`}
      why={[says.LABELS[t.type], t.stopped && 'stopped part-way'].filter(Boolean).join(' · ')} tone="muted"
      num={t.minutes ? says.duration(t.minutes) : undefined} end={quick || undefined}
      grip={!ui.selecting} {...(ui.selecting && picking(t))}
      current={ui.open === t.id}
      onOpen={() => { if (ui.selecting) pick(t.id, !ui.picked.has(t.id)); else toggle(t.id); }}
      draggable
      onDragStart={drag(t.id)}
      onDragOver={(e) => { e.preventDefault(); over(e, true); }}
      onDragLeave={(e) => over(e, false)}
      onDrop={(e) => { e.preventDefault(); e.stopPropagation(); over(e, false); const from = dragged(e); if (from && from !== t.id) move([from], list, { before: t.id }); }}
      onKeyDown={(e) => { if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); step(t.id, e.key === 'ArrowUp' ? -1 : 1); } }} />
  );
}

const MARKS = { merged: <StateMark state="done" />, building: <Spinner />, held: <Bang /> };

export function RunningRow({ t, b }) {
  return (
    <Row id={t.id} name={t.title} data-f={`t:${t.id}`}
      mark={t.paused ? <StateMark state="paused" /> : MARKS[t.state] || <StateMark state="todo" />}
      why={[says.state(t, b), says.LABELS[t.type]].filter(Boolean).join(' · ')} tone="muted"
      end={t.state === 'merged' && !t.tried ? <Button data-f={`try:${t.id}`} onClick={() => { if (ui.open !== t.id) toggle(t.id); }}>Try it</Button> : undefined}
      {...(ui.selecting && t.state !== 'merged' && t.state !== 'building' && picking(t))}
      current={ui.open === t.id} onOpen={() => toggle(t.id)} />
  );
}

export const TryActs = ({ t }) => !t.tried && (
  <div className="acts">
    <Button data-f={`right:${t.id}`} onClick={() => send('live_tried', { ticket: t.id, right: true })}>Looks right</Button>
    <Button data-f={`wrong:${t.id}`} onClick={() => send('live_tried', { ticket: t.id, right: false })}>Not right</Button>
  </div>
);

/* ---- what opens beside the list ---- */

const editing = (t) => (mode, name, text) => () => { ui.edit = { ticket: t.id, mode, name, text, was: { title: t.title, text: t.text } }; draw(); };

const labels = (t) => Object.entries(says.LABELS).filter(([type]) => type !== t.type).map(([type, name]) => [`Label: ${name}`, () => send('live_edit', { ticket: t.id, label: type }), `lb:${type}`]);

/** What a ticket that waits offers: in a build that hasn't started, or in the backlog. */
function waiting(t, key, build) {
  const list = listOf(key), at = list.findIndex((one) => one.id === t.id), below = build ? list.slice(at).map((one) => one.id) : [];
  const others = targets().filter((b) => b.id !== key);
  const last = build && answer().builds.at(-1) === build;
  const places = [
    ...others.map((b) => [b.name, () => move([t.id], b.id), `to:${b.id}`]),
    build && last && list.length > 1 && ['A follow-up build', () => move([t.id], 'new', { after: key }), 'tonext'],
    !build && ['A new build', () => move([t.id], 'new'), 'tonew'],
    build && ['Backlog', () => move([t.id], 'backlog', { top: true }), 'toback'],
  ];
  const edit = editing(t);
  return {
    words: t.stopped && <p className="muted">Stopped part-way. The half-built code is kept. For now, building it again starts afresh.</p>,
    more: [
      at > 0 && ['Move to top', () => move([t.id], key, { top: true }), 'top'],
      at > 0 && ['Move up', () => step(t.id, -1), 'up'],
      at < list.length - 1 && ['Move down', () => step(t.id, 1), 'down'],
      ['Split in two', edit('split', `${t.title}: first part`, `${t.title}: the rest`), 'split'],
      build && at > 0 && below.length > 1 && [`Split the build here (${below.length} go on)`, () => move(below, 'new', { after: key }), 'here'],
      ...labels(t),
      ['Drop', () => send('live_drop', { ticket: t.id }), 'drop'],
    ],
    acts: <>
      <Button data-f={`editw:${t.id}`} onClick={edit('edit', t.title, t.text)}>Edit</Button>
      {menu(`v:${t.id}`, `Move ${t.title}`, places, build ? 'Move' : 'Add to')}
    </>,
  };
}

/** What's offered in a build that was started goes by how far it got. */
function started(t, b) {
  const edit = editing(t);
  const held = t.held && <p className="muted">{t.held}</p>;
  if (t.state === 'merged') {
    return { words: <>{held}<p className="muted">Merged, so it can't be taken out. If it's wrong, say “Not right” and it becomes a fix.</p></>, more: [], acts: t.tried ? null : <TryActs t={t} /> };
  }
  if (t.state === 'building') {
    return {
      words: <>{held}<p className="muted">Work has begun. Stopping it keeps the half-built code, but building it again starts afresh.</p></>,
      more: [
        [t.paused ? 'Continue' : 'Pause', () => pause({ task: t.task }, t.paused), 'pause'],
        ['Edit words', edit('edit', t.title, t.text), 'editw'],
      ],
      acts: <Button data-f={`stop:${t.id}`} onClick={() => send('live_stop', { build: b.id, ticket: t.id })}>{`Stop and move to ${b.follow}`}</Button>,
    };
  }
  const places = [
    ...targets().filter((each) => each.id !== b.id).map((each) => [each.name, () => move([t.id], each.id), `to:${each.id}`]),
    ['A follow-up build', () => move([t.id], 'new', { after: b.id }), 'tonext'],
    ['Backlog', () => move([t.id], 'backlog', { top: true }), 'toback'],
  ];
  const here = b.tickets.findIndex((each) => each.id === t.id);
  const below = b.tickets.slice(here).filter((each) => ['waiting', 'new', 'held'].includes(each.state)).map((each) => each.id);
  return {
    words: held,
    more: [
      ['Split in two', edit('split', `${t.title}: first part`, `${t.title}: the rest`), 'split'],
      here > 0 && below.length > 1 && [`Split the build here (${below.length} go on)`, () => move(below, 'new', { after: b.id }), 'here'],
      ...labels(t),
      ['Drop', () => send('live_drop', { ticket: t.id }), 'drop'],
    ],
    acts: <>
      <Button data-f={`editw:${t.id}`} onClick={edit('edit', t.title, t.text)}>Edit</Button>
      {menu(`v:${t.id}`, `Move ${t.title}`, places, 'Move')}
    </>,
  };
}

/** The ticket that the address names, wherever it stands now, or nothing if it isn't here any more. */
export function find(id) {
  const given = answer();
  for (const b of given.running || []) { const t = b.tickets.find((one) => one.id === id); if (t) return { t, running: b, where: b.name }; }
  for (const b of given.builds) { const t = b.tickets.find((one) => one.id === id); if (t) return { t, build: b, key: b.id, where: b.name }; }
  const t = given.backlog.find((one) => one.id === id);
  if (t) return { t, key: 'backlog', where: 'Backlog' };
  for (const f of given.finished || []) { const done = f.tickets.find((one) => one.id === id); if (done) return { t: done, finished: f, where: f.name }; }
  return null;
}

export function TicketPane({ found, project, talk }) {
  const { t, running, build, key, finished } = found;
  const editor = ui.edit?.ticket === t.id;
  const its = finished
    ? { words: <p className="muted">{says.state({ ...t, state: 'merged' }, finished)}</p>, more: [], acts: t.tried ? null : <TryActs t={t} /> }
    : running ? started(t, running) : waiting(t, key, build);
  return (
    <Pane title={t.title} onClose={shut} actions={!editor && its.more.some(Boolean) ? menu(`m:${t.id}`, `More for ${t.title}`, its.more) : null}
      foot={!editor && <div className="acts">{its.acts}<Button variant="quiet" data-f="talkpane" onClick={talk}>Talk to the lead</Button></div>}>
      <div className="reading">
        <p className="meta">{project} · {found.where}</p>
        {editor ? <Editor t={t} /> : <><p>{t.text || 'No words yet.'}</p>{its.words}</>}
      </div>
    </Pane>
  );
}

function Editor({ t }) {
  const split = ui.edit.mode === 'split', edit = ui.edit;
  const ok = async (e) => {
    e.preventDefault();
    const name = edit.name.trim(), text = edit.text.trim();
    if (!name || (split && !text)) { ui.receipt = { words: split ? 'Both parts need a title.' : 'A ticket needs a title.', bad: true }; draw(); return; }
    // Only what they changed from what they opened, so that what changed elsewhere meanwhile stays.
    const changed = split ? null : { ...(name !== edit.was.title && { title: name }), ...(text !== edit.was.text.trim() && { text }) };
    if (changed && !Object.keys(changed).length) { ui.edit = null; draw(); return; }
    const done = await send(split ? 'live_split' : 'live_edit', { ticket: t.id, ...(split ? { first: name, second: text } : changed) });
    if (done) { ui.edit = null; draw(); }
  };
  // A phone's pane covers the screen's own receipt, so what's wrong is said here too.
  return (
    <form className="lp-more" onSubmit={ok}>
      <label><span className="muted">{split ? 'First part' : 'Title'}</span><Field into={edit} name="name" f="edit:name" /></label>
      <label><span className="muted">{split ? 'Second part' : 'What it does'}</span>
        <Field into={edit} name="text" f="edit:text" rows={split ? undefined : 3} />
      </label>
      {ui.receipt?.bad && <p className="trouble" role="alert">{ui.receipt.words}</p>}
      <div className="acts">
        <Button data-f="editok" variant="go" type="submit">{split ? 'Split' : 'Save'}</Button>
        <Button data-f="editno" variant="quiet" onClick={() => { ui.edit = null; draw(); }}>Not now</Button>
      </div>
    </form>
  );
}
