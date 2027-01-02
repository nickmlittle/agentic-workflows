// What was decided without the owner, as rows, with the one that's opened beside them: to keep, to undo or to talk
// about. Text from agents only ever goes in as text.

import * as api from 'ae:api';
import { draft, drafts } from 'ae:kit';
import * as says from 'ae:now';
import { Button, Group, Link, ListLayout, Pane, Row } from '../design/react/index.js';
import { BAR, down, openRow, ownSize, phone, SIDE, shutRow } from './shell.jsx';

// Of this visit, for the words at the end and the way back. ae holds what was kept and undone.
const looked = { kept: 0, undone: 0 };
const trail = []; // the ids that were kept, the latest last
let shown = null; // the one on the screen, and since when
let coming = ''; // the one that's taken back, until ae's list has it again

const LIST = '#decided';
const address = (id) => `${LIST}/${encodeURIComponent(id)}`;

/** Call when the screen is left. */
export function leave() { looked.kept = looked.undone = trail.length = 0; shown = null; coming = ''; }

export function Decided({ context, at }) {
  const { now, kept } = context, isDown = context.down;
  const left = now?.decided || [], one = left.find((d) => d.id === at.id);
  if (one?.id === coming) coming = '';
  if (one && shown?.id !== one.id) shown = { id: one.id, since: Date.now() };
  // One that was looked over elsewhere, or that's gone, has nothing to show.
  if (at.id && at.id !== coming && now && !one) queueMicrotask(() => { if (context.now && !context.now.decided.some((d) => d.id === at.id) && location.hash === address(at.id)) shutRow(context, LIST); });

  // A second press of the last one's button mustn't count for this one, and neither must a held key.
  const meant = () => !isDown && (!shown || says.settled(shown.since, Date.now()));
  const again = (e) => { if (e.repeat && (e.key === 'Enter' || e.key === ' ')) e.preventDefault(); };
  const press = (run) => () => {
    if (!meant()) return;
    if (shown) shown.since = Date.now();
    context.tell(run);
  };
  const open = (id) => openRow(context, LIST, address(id));
  /** Keeps or undoes, and goes on to the next one, so that one after another is a press each. */
  const look = (items, how) => press(async () => {
    const order = left.map((d) => d.id), from = order.indexOf(items[0].id);
    for (const it of items) {
      await api.post('look_over', { decided: it.id, how });
      looked[how] += 1;
      if (how === 'kept') trail.push(it.id);
    }
    if (!at.id || location.hash !== address(at.id)) return;
    const gone = new Set(items.map((it) => it.id));
    const next = [...order.slice(from + 1), ...order.slice(0, from)].find((id) => !gone.has(id));
    if (next) open(next); else shutRow(context, LIST);
  });
  const goBack = press(async () => {
    const id = trail[trail.length - 1];
    await api.post('look_over', { decided: id, how: 'again' });
    trail.pop();
    looked.kept -= 1;
    coming = id;
    open(id);
  });
  const button = (f, variant, words, run) => <Button data-f={f} variant={variant} disabled={isDown} onKeyDown={again} onClick={run}>{words}</Button>;
  const back = trail.length > 0 && <Link data-f="oneBack" disabled={isDown} onKeyDown={again} onClick={goBack}>Back to the one before</Link>;

  // One whose Undo didn't finish is only kept by its own button.
  const settled = left.filter((d) => !d.undoing);
  const done = looked.kept + looked.undone;

  let beside = null;
  if (one) {
    const change = says.preview(now, one);
    const project = kept.projects.get(one.project)?.name || '';
    const talk = one.chat
      ? <a className="btn" href={says.talk(one.chat)} data-f={`talk:${one.id}`} onClick={() => draft(one.chat, says.aboutDecided(one.what, drafts[one.chat]))}>Talk about it</a>
      // With no chat to take it to, one is started: in its stream, or else in no stream.
      : button(`talk:${one.id}`, undefined, 'Talk about it', () => {
        if (!meant()) return;
        if (shown) shown.since = Date.now();
        context.start(one.project, now.opens[one.stream] ? one.stream : undefined, { words: says.aboutDecided(one.what) });
      });
    beside = (
      <Pane key={one.id} title={one.what} onClose={() => shutRow(context, LIST)}
        foot={<div className="acts">{button(`keep:${one.id}`, 'needs', 'Keep', look([one], 'kept'))}{one.undo && button(`undo:${one.id}`, undefined, 'Undo', look([one], 'undone'))}{talk}</div>}>
        {context.hinted && <p className="trouble" role="alert">{context.hinted}</p>}
        <p className="muted">{project}</p>
        <h3 className="lp-what">{one.what}</h3>
        <dl className="pairs">
          <dt>Why</dt><dd>{one.why}</dd>
          <dt>What it changed</dt><dd>{one.changed || 'ae didn\'t note this.'}</dd>
          <dt>To undo it</dt><dd>{one.back}</dd>
        </dl>
        {change && <div className="report">
          <p className="muted">{`Next in ${change.title}`}</p>
          <ol>{change.tickets.map((t, i) => <li key={i} className={t.added ? 'added' : undefined}>{t.title}{t.added && <em>added</em>}</li>)}</ol>
        </div>}
        {one.undoing && <p>{`Undo didn't finish, so work on this ticket waits. ${one.undo ? 'Press Undo again, or Keep.' : 'Keep lets it go on.'}`}</p>}
        <p className="muted">{one.undo ? 'Nothing is deleted: a dropped ticket keeps its text.' : 'ae can\'t undo this one safely by itself. Talk about it to change it.'}</p>
      </Pane>
    );
  }
  return (
    <ListLayout name="decided" side={SIDE} bar={BAR} kind={ownSize('decided')} banner={down(context)} opened={beside}
      head={<><a className="back narrow-only" href="#now" data-f="back" aria-label="Back to Now">‹</a><h1>Decided without you</h1></>}>
      {context.hinted && !(phone() && one) && <p className="trouble" role="alert">{context.hinted}</p>}
      {left.length > 0
        ? <Group title={`${left.length} left`}>{left.map((d) => (
          <Row key={d.id} id={d.id} name={d.what} why={kept.projects.get(d.project)?.name || ''} tone="muted" data-f={`decided:${d.id}`} current={d.id === at.id} onOpen={() => open(d.id)} />
        ))}</Group>
        : now && <div className="empty">
          <h2>{done ? 'That was all of it' : 'Nothing to look over'}</h2>
          {done > 0 && <p>{`${looked.kept} kept, ${looked.undone} undone.`}</p>}
          <a className="btn" href="#now" data-f="home">Back to Now</a>
        </div>}
      <p className="lp-under">{settled.length > 1 && <Link data-f="keepAll" disabled={isDown} onKeyDown={again} onClick={look(settled, 'kept')}>{`Keep all ${settled.length}`}</Link>}{back}</p>
    </ListLayout>
  );
}
