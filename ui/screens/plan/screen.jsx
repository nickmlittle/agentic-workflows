// Plan and backlog of one project: one list, most wanted first, with builds cut from the top, and the ticket that's
// opened beside it. Text from tickets only ever goes in as text.

import { talk } from 'ae:lead';
import * as says from 'ae:rules';
import { useReducer } from 'react';
import { Banner, Button, Chevron, Empty, Link, ListLayout, Menu, NeedsDot, Row, SelectionBar, StateMark } from '../../design/react/index.js';
import { BAR, down, phone, SIDE } from '../shell.jsx';
import { Build, reviewNew, RunningBuild, TicketList } from './build.jsx';
import { Field } from './parts.jsx';
import { address, answer, ctx, draw, everyList, jot as jotOf, jotted, listOf, move, send, shut, stale, targets, toggle, ui, where } from './store.js';
import { find, TicketPane } from './ticket.jsx';

/** A title, and a label if they like. It joins the end of the backlog. */
function Adder({ project }) {
  const again = useReducer((n) => n + 1, 0)[1];
  const jot = jotOf(project);
  return (
    <form className="lp-adder" onSubmit={async (e) => {
      e.preventDefault();
      const title = jot.title.trim();
      if (!title) { document.querySelector('[data-f="newticket"]')?.focus(); return; }
      if (!await send('live_add', { title, ...(jot.label && { label: jot.label }) })) return;
      jotted(project);
      draw();
    }}>
      <div className="add-line">
        <Field into={jot} name="title" f="newticket" placeholder="Jot an idea" aria-label="New ticket" onWords={again} />
        <Button data-f="addticket" type="submit">Add</Button>
      </div>
      <div className="lp-labels" role="group" aria-label="Label, if you like" hidden={!jot.title}>
        {Object.entries(says.LABELS).map(([type, name]) => (
          <Button key={type} data-f={`new:${type}`} aria-pressed={jot.label === type} onClick={() => { jot.label = jot.label === type ? '' : type; draw(); }}>{name}</Button>
        ))}
      </div>
    </form>
  );
}

/** What can be done with what's ticked. */
function Selected() {
  // In the order they stand on the page.
  const order = answer()?.builds ? everyList().flatMap(([, tickets]) => tickets).filter((t) => ui.picked.has(t.id)) : [];
  const ids = order.map((t) => t.id), from = ids.length ? where(ids[0]) : '';
  const news = !from || from === 'backlog' ? [] : listOf(from).filter((t) => t.type === 'feature');
  return (
    <SelectionBar count={order.length} said={`${order.length} selected`}>
      {order.length > 0 && <>
        <Button data-f="selnew" variant="go" onClick={() => move(ids, 'new', from === 'backlog' ? {} : { after: from })}>{from === 'backlog' ? 'Make a new build' : 'Move to a follow-up'}</Button>
        {targets().filter((b) => ids.some((id) => where(id) !== b.id)).map((b) => <Button key={b.id} data-f={`sel-to:${b.id}`} onClick={() => move(ids, b.id)}>{`To ${b.name}`}</Button>)}
        {ids.some((id) => where(id) !== 'backlog') && <Button data-f="selback" onClick={() => move(ids, 'backlog', { top: true })}>To backlog</Button>}
        {news.some((t) => !ui.picked.has(t.id)) && <Link data-f="selallnew" onClick={() => { news.forEach((t) => ui.picked.add(t.id)); draw(); }}>{`Select all ${news.length} new features`}</Link>}
        <Link data-f="selclear" onClick={() => { ui.picked.clear(); draw(); }}>Clear</Link>
      </>}
    </SelectionBar>
  );
}

/** The ones that are over, with what merged. */
function Finished({ done }) {
  if (!done.length) return null;
  return (
    <section className="group">
      {done.map((f) => (
        <div key={f.id} data-build={f.id}>
          <button type="button" className="group-head" data-f={`done:${f.id}`} aria-expanded={ui.shown === f.id} onClick={() => { ui.shown = ui.shown === f.id ? '' : f.id; draw(); }}>{`${f.name}, finished. ${f.note}`}</button>
          {ui.shown === f.id && (
            <ul>{f.tickets.map((t) => (
              <Row key={t.id} id={t.id} name={t.title} data-f={`t:${t.id}`} mark={<StateMark state="done" />} why={says.state({ ...t, state: 'merged' }, f)} tone="muted" current={ui.open === t.id} onOpen={() => toggle(t.id)} />
            ))}</ul>
          )}
        </div>
      ))}
    </section>
  );
}

function Lists() {
  const given = answer();
  const running = given.running || [];
  const done = given.finished || [];
  if (!given.builds.length && !running.length && !given.backlog.length && !given.dropped.length && !done.length) {
    return <Empty title="Nothing in the backlog">Jot an idea, or tell the lead what you want.</Empty>;
  }
  return (
    <>
      {running.map((b) => <RunningBuild key={`running-${b.id}`} b={b} />)}
      {given.builds.map((b, index) => <Build key={`build-${b.id}`} b={b} index={index} />)}
      <section key="backlog" className="group" aria-label="Backlog" data-build="backlog">
        <div className="section-head"><h2>Backlog</h2><span className="lp-count">{`${says.plural(given.backlog.length)}, most wanted first`}</span></div>
        <p className="lp-hint">Not in a build. Nothing here starts by itself.</p>
        <TicketList tickets={given.backlog} list="backlog" none="Nothing waits here." />
      </section>
      <Finished key="finished" done={done} />
      {given.dropped.length > 0 && (
        <section key="dropped" className="group">
          <button type="button" className="group-head" data-f="dropped" aria-expanded={ui.dropped} onClick={() => { ui.dropped = !ui.dropped; draw(); }}>{`Dropped, ${given.dropped.length}`}</button>
          {ui.dropped && (
            <ul>{given.dropped.map((t) => (
              <li key={t.id} className="lp-dropped"><span>{t.title}</span><Link data-f={`back:${t.id}`} onClick={() => send('live_put_back', { ticket: t.id })}>Put back</Link></li>
            ))}</ul>
          )}
        </section>
      )}
    </>
  );
}

/** To each build that waits for the owner, one press after another. */
function Waits() {
  const given = answer(), found = says.waiting(given.builds, given.running || []);
  if (!found.length) return null;
  return (
    <Button data-f="waits" variant="quiet" onClick={() => {
      ui.jumped = (ui.jumped + 1) % found.length;
      draw();
      document.getElementById('screens')?.querySelector(`[data-build="${found[ui.jumped].id}"]`)?.scrollIntoView?.({ block: 'start' });
    }}><NeedsDot />{` ${found.length} ${found.length === 1 ? 'waits' : 'wait'} for you`}</Button>
  );
}

/** A phone has no list of projects beside the screen, so its name picks another. */
function Project({ project, name, needs }) {
  if (!phone()) return <h1>{name}</h1>;
  const items = [...ctx.kept.projects.values()].map((p) => ({
    label: p.name, href: address(p.id), 'data-f': `pick:${p.id}`, 'aria-current': p.id === project ? 'true' : undefined,
    icon: needs(p.id) ? <NeedsDot label="needs you" /> : undefined,
  }));
  return <h1><Menu label={`Project: ${name}`} items={items} className="lp-pick" data-f="pick">{name}<Chevron /></Menu></h1>;
}

export function Screen({ project, needs }) {
  const name = ctx.kept.projects.get(project)?.name || '';
  const given = answer(), receipt = ui.receipt;
  const ready = Boolean(given?.builds);
  const talkToLead = () => talk(project, ctx);
  const found = ready && ui.open ? find(ui.open) : null;
  // One that was dropped, split or put elsewhere meanwhile has nothing to show.
  if (ready && ui.open && !found) queueMicrotask(() => { if (ui.open && answer()?.builds && !find(ui.open)) shut(); });
  return (
    <ListLayout name={`plan:${project}`} side={SIDE} bar={BAR} kind="ticket"
      head={<>
        <Project project={project} name={name} needs={needs} />
        <span className="aside">Plan and backlog</span>
        <span className="spacer" />
        {ready && (given.builds.length > 0 || given.backlog.length > 0) && <Link data-f="select" onClick={() => { ui.selecting = !ui.selecting; ui.picked.clear(); draw(); }}>{ui.selecting ? 'Done' : 'Select'}</Link>}
        {ready && <Waits />}
        <Button data-f="talklead" aria-label="Talk to the lead" onClick={talkToLead}>{phone() ? 'Lead' : 'Talk to the lead'}</Button>
      </>}
      banner={(ctx.down || receipt) && <>
        {down(ctx)}
        {receipt && (
          <Banner action={receipt.press ? <Link data-f="undo" onClick={() => send('live_undo', { press: receipt.press })}>Undo</Link> : null}>
            {receipt.bad ? <b className="trouble">{receipt.words}</b> : <span>{receipt.words}</span>}
            {receipt.joined && reviewNew(given?.running?.find((b) => b.id === receipt.joined) || {})}
          </Banner>
        )}
      </>}
      foot={<Selected />}
      opened={found ? <TicketPane key={found.t.id} found={found} project={name} talk={talkToLead} /> : null}>
      {given?.problem && <p className="trouble"><span>{given.problem} <Link data-f="again" onClick={() => { stale(project); draw(); }}>Try again</Link></span></p>}
      {ready ? <><Adder project={project} /><Lists /></> : !given && <p className="muted">Reading the tickets.</p>}
    </ListLayout>
  );
}
