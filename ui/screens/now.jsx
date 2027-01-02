// Now: what waits for the owner, then each project with its streams and who is at what, and the question that's opened
// beside it. What it says is in `now-rules.js`. Text from agents and tickets only ever goes in as text.
//
// The rows that lead somewhere are links with the shared class names: the design system's `Row` is a button, which
// can't be opened in another tab.

import * as api from 'ae:api';
import * as asking from 'ae:ask';
import { arrivals } from 'ae:moves';
import * as says from 'ae:now';
import { hasDraft } from 'ae:sheet';
import { builderChat } from 'ae:work';
import { Bang, CountEnd, Draft, Finding, Findings, Group, ListLayout, NeedsDot, Pane, Question, Spinner } from '../design/react/index.js';
import { asReact } from './card.jsx';
import { BAR, phone, SIDE } from './shell.jsx';

const SETTLES = 500; // ms in which the answers of a newly opened one show that they aren't ready
let opened = { id: '', at: 0 };
let work = null; // the question about a piece of work that was open, as it may be asked anew

const builder = (context, task) => {
  const its = builderChat(context.kept, task);
  return its ? says.talk(its.id) : says.piece(task);
};
const agentAt = (context, f) => says.opens(f, builder(context, f.task));

/** A piece of work that's done: it opens its builder's chat, or else the chat that asked for it, or the work. */
function DoneLink({ context, one, f }) {
  if (!one.task) return one.title;
  // Where tidying left its folder, the chat that asked for it doesn't say why. The work's own screen does.
  const left = !['', 'yes', 'kept', undefined].includes(context.kept.tasks.get(one.task)?.tidied);
  const chat = one.chat || (!left && one.conversation);
  return <a className="link" href={chat ? says.talk(chat) : says.piece(one.task)} data-f={f}>{one.title}</a>;
}

/* ---- rows ---- */

// A row's mark by how the work stands, with that in words for a screen reader.
const TURNS = { running: 'at work', ready: 'getting ready', pausing: 'pausing' };
const BARS = { paused: 'paused', stopped: 'stopped', refused: 'not merged', off: 'switched off' };
const WAITS = { limit: 'waits', turn: 'waits' };
const drawing = (cls, d) => <svg className={cls} viewBox="0 0 12 12" aria-hidden="true"><path d={d} /></svg>;

function standsMark(stands) {
  if (TURNS[stands]) return <Spinner label={TURNS[stands]} />;
  if (BARS[stands]) return <>{drawing('state-mark', 'M4 2.5v7M8 2.5v7')}<span className="unseen">{BARS[stands]}</span></>;
  if (WAITS[stands]) return <>{drawing('state-mark todo', 'M6 2.2a3.8 3.8 0 1 0 .01 0z')}<span className="unseen">{WAITS[stands]}</span></>;
  return null;
}
const mark = (wait, stuck, stands) => (stuck || wait?.kind === 'held' ? <Bang /> : wait ? <NeedsDot /> : standsMark(stands));

/** One line: its mark, name and why. With `href` it leads there, and otherwise `onPress` does something. */
function Line({ f, mark: its, name, why, num, tone, current, href, onPress, sub, children, end, ...more }) {
  const Tag = href ? 'a' : 'button';
  return (
    <li className={['line-item', sub && 'sub', num !== undefined && 'timed'].filter(Boolean).join(' ')}>
      <Tag className="line" data-f={f} {...(href ? { href } : { type: 'button', onClick: onPress })} aria-current={current ? 'true' : undefined} {...more}>
        <span className="mark">{its}</span><span className="name">{name}</span><span className={tone ? `why ${tone}` : 'why'}>{why}</span>{num && <span className="num">{num}</span>}{children}
      </Tag>
      {end}
    </li>
  );
}

/** One thing that waits, as a line that opens it. */
function WaitLine({ view, row: { wait: w, name, projectName } }) {
  const lost = view.ui.lost.has(w.decision);
  const told = [name && projectName, says.waitSays(w, view.needs(w))].filter(Boolean).join(' · ');
  const why = <>{lost ? 'Your answer didn\'t get through. ' : ''}{told}</>;
  return (
    <Line f={`line:${w.decision}`} data-line={w.decision} href={`#now/${w.decision}`} current={view.ui.shown === w.decision} mark={mark(w)}
      name={name || projectName} tone={lost ? 'bad' : ''} why={hasDraft(w) ? <Draft>{why}</Draft> : why} />
  );
}

/** An agent at work, as a row that opens its chat. */
function AgentLine({ context, row }) {
  return (
    <Line sub={row.sub} f={`t:${row.flight.task}`} href={agentAt(context, row.flight)} mark={mark(null, row.stuck, row.stands)} name={row.name}
      tone={row.stuck ? 'bad' : 'muted'} why={[row.projectName, row.says].filter(Boolean).join(' · ')} num={row.time || ''} />
  );
}

/** The small bar and count at a row's end. Pressed, it shows what's lined up and done there, and Pause. */
function Count({ view, id, label, done, total }) {
  return <CountEnd data-f={id} done={done} total={total} label={total ? label : `${label}: what's lined up`} open={view.ui.open.has(id)} onOpen={() => view.toggle(id)} />;
}

/** The rows of what's lined up in a `list`, with what was just added lit up. Called also while the list is shut, so
 *  that what's added meanwhile isn't taken for new when it's opened later. */
function queued(list, next) {
  const key = (one) => one.ticket || one.title, since = arrivals(`next:${list}`, next.map(key));
  return next.map((one) => {
    const added = since(key(one));
    return <li key={key(one)} className={added === null ? undefined : 'just'} data-since={added === null ? undefined : Date.now() - added}>{one.title}</li>;
  });
}

/** What a stream's count opens. */
function Inside({ context, view, s, next }) {
  // What was done since they left also has the chat that asked for it, for a piece that has no builder's chat.
  const since = new Map((context.now.done || []).map((one) => [one.task, one]));
  const done = (s.finished || []).map((one) => ({ ...since.get(one.task), ...one }));
  const paused = s.state === 'paused';
  return (
    <li className="inside">
      {s.next.length > 0 && <><h3>{`${s.next.length} ${s.state === 'planned' ? 'not started' : 'lined up'}`}</h3><ul>{next}</ul></>}
      {done.length > 0 && <><h3>Done</h3><ul>{done.map((one) => <li key={one.ticket}><DoneLink context={context} one={one} f={`was:${one.ticket}`} /></li>)}</ul></>}
      {!context.down && s.state !== 'planned' && <p className="acts">
        <button type="button" className="btn" data-f={`pause:${s.id}`} onClick={() => context.tell(() => api.post(paused ? 'resume' : 'pause', { stream: s.id }))}>{paused ? 'Continue' : 'Pause'}</button>
        {says.finishing(s) && <button type="button" className="btn" data-f={`stopnow:${s.id}`} onClick={() => context.tell(() => api.post('pause', { stream: s.id, now: true }))}>Stop now</button>}
      </p>}
    </li>
  );
}

/** A stream or the small fixes as a row, and what stands under it. */
function ListRow({ context, view, group, row }) {
  if (row.type === 'agent') return <AgentLine context={context} row={row} />;
  const why = { why: row.says, tone: 'muted' };
  if (row.type === 'planning') {
    return <Line f={`planning:${group.project}`} href={says.talk(row.conversation)} mark={mark(null, row.stuck)} name={row.name} {...why} end={<CountEnd />} />;
  }
  if (row.type === 'fixes') {
    const its = row.fixes, id = `in:fixes:${group.project}`, open = view.ui.open.has(id);
    const next = queued(`fixes:${group.project}`, its.next); // also while it's shut, so that nothing is new later
    return (
      <>
        <Line f={`next:fixes:${group.project}`} aria-expanded={open} onPress={() => view.toggle(id)} mark={mark(null, row.stuck, row.stands)} name={row.name} {...why}
          end={<Count view={view} id={id} label={row.name} done={0} total={0} />} />
        {open && <li className="inside">
          {its.next.length > 0 && <><h3>{`${its.next.length} lined up`}</h3><ul>{next}</ul></>}
          {its.done_since > 0 && <p>{`${its.done_since} done since you left`}</p>}
        </li>}
      </>
    );
  }
  const s = row.stream, id = `in:${s.id}`;
  const next = s.planned ? [] : queued(s.id, s.next);
  const { chat, plan } = context.now.opens[s.id] || {};
  const to = view.isBuild(s.id) ? view.planAt(group.project) : chat ? says.talk(chat, plan) : '';
  return (
    <>
      <Line f={`open:${s.id}`} href={to || undefined} onPress={to ? undefined : () => view.firstChat(group.project, s.id)} mark={mark(null, false, row.stands)} name={row.name} {...why}
        end={s.planned ? <CountEnd /> : <Count view={view} id={id} label={s.title} done={s.done} total={s.total} />} />
      {!s.planned && view.ui.open.has(id) && <Inside context={context} view={view} s={s} next={next} />}
    </>
  );
}

/* ---- the headline ---- */

const receipt = (context, view) => asReact(() => asking.receipt({ now: context.now, tell: context.tell, draw: context.draw, down: context.down, words: view.lineWords, undone: view.undone }));

function Headline({ context, view }) {
  const { now } = context, words = says.heading(now);
  // To the first question, or to the chat of the first that's stuck where there's no question.
  const first = says.needs(now, [...context.kept.projects.values()]).find((row) => row.type === 'wait'), stuck = says.stuckAgents(now)[0];
  const jump = first ? `#now/${first.wait.decision}` : stuck ? agentAt(context, stuck.flight) : '#now';
  return (
    <div className="page-head">
      <h1 className="headline">{says.waiting(now) ? <a data-f="jump" className="jump" href={jump}><NeedsDot />{words}</a> : words}</h1>
      {receipt(context, view)}
      <p className="asides">
        {now.done.length > 0 && <button type="button" data-f="since" className="link muted" aria-expanded={view.ui.open.has('since')} onClick={() => view.toggle('since')}>{`${now.done.length} done since you left`}</button>}
        {now.decided.length > 0 && <a className="link muted" href="#decided" data-f="decided">{`${now.decided.length} decided without you`}</a>}
      </p>
    </div>
  );
}

/* ---- the opened question ---- */

// What's pinned under a question, as the design system's card: what stands by the buttons, the buttons, your own words.
// What stands by the buttons keeps ae's own look, as the design system has no part for all of it.
const pinned = ({ over, answers, boxes }) => (
  <Question stacked answers={answers} own={boxes.length > 0 && boxes}>{over.flat().some(Boolean) && <div className="ae-look">{over}</div>}</Question>
);

// The weight is the word before it. What came of it is in the mark, and in the words.
const found = (list) => (
  <Findings>{list.map(({ f, word, head, said }) => (
    <Finding key={f.id} title={head} weight={word} must={f.weight === 'must fix'} state={f.state === 'fixed' ? 'done' : f.state === 'open' ? 'todo' : 'paused'}
      label={f.state === 'fixed' ? 'Fixed' : f.state === 'open' ? 'Not fixed' : 'Left as it is'}>{' '}{said}</Finding>
  ))}</Findings>
);

/** The question that the address names, once it's there. One whose work was asked anew takes that one's place. */
function shownWait(context, view) {
  const { ui } = view, { now } = context;
  if (!ui.shown) return null;
  const w = now.waits.find((one) => one.decision === ui.shown);
  // When who does a piece of work changes, its question is asked anew: that one takes its place.
  const anew = !w && work?.shown === ui.shown && now.waits.find((one) => one.kind === 'work' && one.task === work.task);
  if (anew) {
    const had = work.shown;
    queueMicrotask(() => { if (ui.shown === had) location.replace(`#now/${anew.decision}`); });
    return null;
  }
  if (w?.kind === 'work') work = { shown: ui.shown, task: w.task };
  // One that was answered elsewhere, or that's gone, has no pane. One whose answer is on its way is left to `answered`.
  if (!w && ui.answering !== ui.shown) {
    queueMicrotask(() => { if (ui.shown && !context.now.waits.some((one) => one.decision === ui.shown) && /^#now\//.test(location.hash)) location.replace('#now'); });
  }
  return w || null;
}

function opening(context, view, w) {
  if (opened.id !== w.decision) {
    opened = { id: w.decision, at: Date.now() };
    setTimeout(context.draw, SETTLES);
  }
  // For half a second the answers show that they aren't ready, as a press then isn't taken.
  const settling = Date.now() - opened.at < SETTLES ? 'settling' : undefined;
  const name = context.kept.projects.get(w.project)?.name || '';
  const [read, foot] = asReact(() => asking.card(w, { ...view.forPanel(), pinned, found: (list) => found(list) }));
  // A phone's pane is the whole screen, so what was just answered is told here too.
  const its = phone() && receipt(context, view), told = its && its.props.children ? its : null;
  return (
    <Pane key={w.decision} title={[name, w.title].filter(Boolean).join(', ')} onClose={() => { location.hash = '#now'; }} foot={<div className={settling}>{foot}</div>}>
      {told}
      <div className="ae-look">{read}</div>
      {/* A phone has no list beside the screen, so the way to a merge's steps is here. */}
      {w.kind === 'merge' && w.task && <a className="link" href={says.merging(w.task)} data-f="mergesteps">Read its steps</a>}
    </Pane>
  );
}

/* ---- the screen ---- */

export function Now({ context, view }) {
  const { now, kept, down } = context, { ui } = view;
  const projects = [...kept.projects.values()], top = says.needs(now, projects), w = shownWait(context, view);
  if (!w) opened = { id: '', at: 0 }; // the same one opened again is new again
  // A project with no small fixes yet is told of too, so that its first one is new.
  for (const p of now.projects) if (!p.fixes) arrivals(`next:fixes:${p.project}`, []);
  const held = says.held(now);
  return (
    <ListLayout name="now" side={SIDE} bar={BAR} kind="now" usual="half" opened={w && opening(context, view, w)} head={<h1>Now</h1>}>
      {down && <p className="trouble" role="alert">{ui.refused || 'ae isn\'t running. This is how it was.'}</p>}
      <Headline context={context} view={view} />
      {!down && held && <p className="held" role="status">{held}</p>}
      {ui.problem && ui.problem !== ui.refused && <p className="trouble">{ui.problem}</p>}
      {ui.hint && !ui.shown && <p className="trouble" role="alert">{ui.hint}</p>}
      {ui.open.has('since') && <div className="since-list">
        {says.doneBy(now).map((group) => <section key={group.name}><h3>{group.name}</h3><ul>{group.done.map((one) => <li key={one.task}><DoneLink context={context} one={one} f={`pop:${one.task}`} /></li>)}</ul></section>)}
      </div>}
      {top.length > 0 && <Group title="Waits for you">
        {top.map((row) => (row.type === 'wait' ? <WaitLine key={row.wait.decision} view={view} row={row} /> : <AgentLine key={row.flight.task} context={context} row={row} />))}
      </Group>}
      {says.rows(now, projects).map((group) => <Group key={group.project} title={group.name}>
        {group.rows.map((row) => <ListRow key={`${row.type}:${row.stream?.id || row.flight?.task || row.conversation || ''}`} context={context} view={view} group={group} row={row} />)}
      </Group>)}
      {!kept.projects.size
        ? <div className="empty"><h2>A project is where work begins.</h2><button type="button" className="btn" data-f="firstproject" onClick={context.newProject}>New project</button></div>
        : !now.projects.length && !now.waits.length && !now.planned.length && <p className="muted">Nothing is under way.</p>}
    </ListLayout>
  );
}
