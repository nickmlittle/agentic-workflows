// A build: one that hasn't started, or one that was, with its questions and panels.

import { tryIt } from 'ae:design';
import { clock } from 'ae:kit';
import { talk } from 'ae:lead';
import { talk as talkOf } from 'ae:now';
import * as says from 'ae:rules';
import { Button, Confirm, Link, NeedsDot, Tick } from '../../design/react/index.js';
import { byFocus, Field, menu } from './parts.jsx';
import { answer, ctx, draw, move, on, pause, send, targets, ui } from './store.js';
import { dragged, gripped, RunningRow, TicketRow } from './ticket.jsx';

export function TicketList({ tickets, list, none }) {
  return (
    <ul className="lp-rows" aria-label="Tickets" ref={gripped} onDragOver={(e) => e.preventDefault()}
      onDragStart={(e) => {
        // A drag by the grip, which is beside the row's button.
        if (!e.target.classList?.contains('grip')) return;
        const row = e.target.closest('[data-row]');
        e.dataTransfer.setData('text/plain', `ticket:${row.dataset.row}`);
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setDragImage?.(row, 0, 0);
      }}
      onDrop={(e) => {
        e.preventDefault();
        // On a row's grip it goes before that row, and beside the rows to the end.
        const from = dragged(e), before = e.target.closest?.('[data-row]')?.dataset.row;
        if (from && from !== before) move([from], list, before ? { before } : {});
      }}>
      {tickets.length ? tickets.map((t) => <TicketRow key={t.id} t={t} list={list} />) : <li className="muted">{none}</li>}
    </ul>
  );
}

const shut = () => { ui.panel = null; draw(); };
const keep = (f) => <Button data-f={f} variant="quiet" onClick={shut}>Keep it as it is</Button>;
const whereTo = (follow) => [['backlog', 'to the top of the backlog'], ['follow', follow]].map(([value, words]) => (
  <Tick key={value} radio name="lp-to" data-f={`to:${value}`} checked={ui.panel.to === value} onChange={() => { ui.panel.to = value; draw(); }}>{words}</Tick>
));

function CancelPanel({ b }) {
  const p = ui.panel, n = says.plural(b.tickets.length);
  return (
    <Confirm>
      <h3>{`Cancel ${b.name}?`}</h3>
      <p>{`Nothing has merged. ${n} not started.`}</p>
      <div><p className="muted">{`What's left, ${n}, goes`}</p>{whereTo('into a follow-up build')}</div>
      <div className="acts">
        <Button data-f="dofinish" variant="go" onClick={async () => { if (await send('live_cancel', { build: b.id, to: p.to })) shut(); }}>Cancel the build</Button>
        {keep('keepit')}
      </div>
    </Confirm>
  );
}

function FinishPanel({ b }) {
  const p = ui.panel, count = (state) => b.tickets.filter((t) => t.state === state).length;
  const merged = count('merged'), going = count('building'), rest = b.tickets.length - merged - going;
  return (
    <Confirm>
      <h3>{merged ? `Finish ${b.name} here?` : `Cancel ${b.name}?`}</h3>
      <p>{[merged ? `${says.plural(merged)} merged, and stay merged.` : 'Nothing has merged.', going ? `${says.plural(going)} being built ${going === 1 ? 'is' : 'are'} stopped, with the work kept.` : '', rest ? `${says.plural(rest)} not started.` : ''].filter(Boolean).join(' ')}</p>
      <div><p className="muted">{`What's left, ${says.plural(going + rest)}, goes`}</p>{whereTo(b.design ? 'into a follow-up build, on the same design' : 'into a follow-up build')}</div>
      <p className="muted">This can't be undone.</p>
      <div className="acts">
        <Button data-f="dofinish" variant="go" onClick={async () => { if (await send('live_finish', { build: b.id, to: p.to })) shut(); }}>{merged ? 'Finish here' : 'Cancel the build'}</Button>
        {keep('keepit')}
      </div>
    </Confirm>
  );
}

function Renaming({ b }) {
  const edit = ui.edit;
  return (
    <Confirm onSubmit={async (e) => {
      e.preventDefault();
      if (await send('live_rename', { build: b.id, name: edit.name, outcome: edit.outcome })) { ui.edit = null; draw(); }
    }}>
      <Field into={edit} name="name" f="edit:name" aria-label="Build's name" />
      <Field into={edit} name="outcome" f="edit:outcome" aria-label="What it delivers" placeholder="What it delivers" />
      <div className="acts">
        <Button data-f="renok" variant="go" type="submit">Save</Button>
        <Button data-f="renno" variant="quiet" onClick={() => { ui.edit = null; draw(); }}>Not now</Button>
      </div>
    </Confirm>
  );
}

/** Several at once, ticked in the backlog. */
function Picker({ b }) {
  const backlog = answer().backlog;
  const look = b.review ? b.review.look : b.look;
  if (!backlog.length || look === 'looking' || look === 'planning') return null;
  if (ui.picking?.build !== b.id) return <p className="lp-addmore"><Link data-f={`pick:${b.id}`} onClick={() => { ui.picking = { build: b.id, ids: new Set() }; draw(); }}>+ Add from the backlog</Link></p>;
  const ids = ui.picking.ids;
  return (
    <div className="lp-picker">
      <ul>{backlog.map((t) => (
        <li key={t.id}>
          <Tick data-f={`p:${t.id}`} checked={ids.has(t.id)} onChange={(yes) => { if (yes) ids.add(t.id); else ids.delete(t.id); draw(); }}>
            <span>{t.title}</span>{t.type && <span className="muted"> {says.LABELS[t.type]}</span>}
          </Tick>
        </li>
      ))}</ul>
      <div className="acts">
        <Button data-f="pickadd" variant="go" onClick={() => {
          const chosen = backlog.filter((t) => ids.has(t.id)).map((t) => t.id);
          ui.picking = null;
          if (chosen.length) move(chosen, b.id); else draw();
        }}>{ids.size ? `Add ${ids.size}` : 'Add'}</Button>
        <Button data-f="pickno" variant="quiet" onClick={() => { ui.picking = null; draw(); }}>Not now</Button>
      </div>
    </div>
  );
}

/** The one next step of a build that hasn't started. */
function nextStep(b, index) {
  const first = !index && !answer().running?.length;
  const ask = () => send('live_review', { build: b.id });
  if (b.look === 'ready') return <Button data-f={`start:${b.id}`} variant={first ? 'needs' : undefined} onClick={() => send('live_start', { build: b.id, once: `${b.id}-${Date.now()}` })}>Start building</Button>;
  if (b.look === 'draft') return <Button data-f={`review:${b.id}`} variant="go" onClick={ask}>Ask for review</Button>;
  if (b.look === 'plan') return <Button data-f={`plan:${b.id}`} variant="needs" onClick={ask}>Plan it</Button>;
  if (b.look === 'failed') return <Button data-f={`retry:${b.id}`} onClick={ask}>Try now</Button>;
  if (b.look === 'question') return <Button data-f={`answer:${b.id}`} variant="needs" onClick={() => { ui.answering = b.id; ui.words = ''; draw(); byFocus(`reply:${b.id}`)?.focus(); }}>Answer</Button>;
  return null;
}

function AnswerBox({ b }) {
  if (b.look !== 'question' || ui.answering !== b.id) return null;
  return (
    <form className="lp-jot lp-reply" onSubmit={async (e) => {
      e.preventDefault();
      const words = ui.words.trim();
      if (!words) { byFocus(`reply:${b.id}`)?.focus(); return; }
      if (await send('live_answer', { build: b.id, words })) { ui.answering = null; ui.words = ''; draw(); }
    }}>
      <Field into={ui} name="words" f={`reply:${b.id}`} aria-label="Your answer" placeholder="Your answer" />
      <Button data-f={`send:${b.id}`} type="submit">Send</Button>
    </form>
  );
}

const openTheDesign = (b) => () => { const set = ctx.kept.design_sets.get(b.design.set); if (set) tryIt(set, b.design.key); };
const changeDesign = (b) => b.redraw && !b.redesign && ['Change the design', () => { ui.panel = { build: b.id, design: true }; }, `des:${b.id}`];
const openChat = (chat, key) => <Link data-f={key} onClick={() => { location.hash = talkOf(chat); }}>Open its chat</Link>;

const WAITS = 'The design is being changed. This build waits for your sign-off.';
const waitsForDesign = (b) => b.redesign && <p className="muted">{WAITS} {openChat(b.design_chat, `signat:${b.id}`)}</p>;

function DesignPanel({ b }) {
  if (ui.panel?.build !== b.id || !ui.panel.design) return null;
  const same = targets().filter((each) => each.design_chat === b.design_chat);
  return (
    <Confirm>
      <h3>Change the design?</h3>
      <p>{says.redesign(same)}</p>
      <div className="acts">
        <Button data-f={`redo:${b.id}`} onClick={async () => { if (await send('live_redesign', { build: b.id })) shut(); }}>Change the design</Button>
        <Button data-f={`keepdes:${b.id}`} variant="quiet" onClick={shut}>Keep the design</Button>
      </div>
    </Confirm>
  );
}

/** After something was taken out that the outcome names. */
function OutcomeQuestion({ b }) {
  if (!b.gone?.length) return null;
  const words = says.without(b);
  // Where the one that was taken out is next built, if that's soon.
  const next = b.gone.length === 1 && answer().builds.some((each, index) => (index === 0 || each.name === b.follow) && each.tickets.some((t) => t.id === b.gone[0].id));
  const change = async (outcome) => { if (await send('live_outcome', { build: b.id, outcome })) { ui.edit = null; draw(); } };
  const edit = ui.edit?.gone === b.id ? ui.edit : null;
  return (
    <Confirm>
      <h3><NeedsDot /> {words.asks}</h3>
      <p>{words.agreed}</p>
      {b.without && <p><b>Recommended: change the outcome </b>{`to “${b.without.replace(/\.$/, '')}”${next ? `, and build ${b.gone[0].title} next.` : '.'}`}</p>}
      {edit ? (
        <form onSubmit={(e) => { e.preventDefault(); change(edit.outcome); }}>
          <Field into={edit} name="outcome" f="edit:outcome" aria-label="What it delivers" />
          <div className="acts">
            <Button data-f={`newok:${b.id}`} variant="go" type="submit">Save</Button>
            <Button data-f={`newno:${b.id}`} variant="quiet" onClick={() => { ui.edit = null; draw(); }}>Not now</Button>
          </div>
        </form>
      ) : (
        <div className="acts">
          <Button data-f={`newout:${b.id}`} variant="needs" onClick={() => { if (b.without) change(b.without); else { ui.edit = { gone: b.id, outcome: b.outcome }; draw(); } }}>Change the outcome</Button>
          <Button data-f={`putback:${b.id}`} onClick={() => send('live_put_into', { build: b.id })}>Put it back</Button>
          <Button data-f={`talko:${b.id}`} variant="quiet" onClick={() => talk(on, ctx)}>Talk about it</Button>
        </div>
      )}
    </Confirm>
  );
}

/** The one question about time: asked only when a running build gets much longer. */
function TimeQuestion({ b }) {
  if (!b.ask) return null;
  const held = b.tickets.filter((t) => t.state === 'held'), next = answer().builds[0];
  return (
    <Confirm>
      <h3><NeedsDot /> {`${b.name} takes ${says.duration(b.ask.longer)} longer. Keep it all in this build?`}</h3>
      <p>{`${says.plural(held.length)} more than you agreed to: ${held.map((t) => t.title).join(', ')}. The rest carries on meanwhile.`}</p>
      <div className="acts">
        <Button data-f={`keep:${b.id}`} variant="needs" onClick={() => send('live_keep', { build: b.id })}>{`Keep, about ${says.duration(b.ask.total)}`}</Button>
        <Button data-f={`putnext:${b.id}`} onClick={() => move(held.map((t) => t.id), next ? next.id : 'new', next ? { top: true } : { after: b.id })}>{next ? 'Put them in the next build' : 'Put them in a follow-up'}</Button>
        <Button data-f={`talkq:${b.id}`} variant="quiet" onClick={() => talk(on, ctx)}>Talk about it</Button>
      </div>
    </Confirm>
  );
}

const Waiting = ({ b }) => (b.look === 'question' || b.look === 'plan') && <NeedsDot />;

export function Build({ b, index }) {
  const rename = ui.edit?.build === b.id;
  return (
    <section className="group" aria-label={b.name} data-build={b.id}>
      <div className="section-head">
        {!rename && <h2>{b.name}</h2>}
        <span className="lp-count"><Waiting b={b} /> {says.status(b, index, clock)}</span>
        <div className="acts">
          {b.look === 'ready' && !b.redesign && b.design && <Link data-f={`design:${b.id}`} onClick={openTheDesign(b)}>Design</Link>}
          {!b.redesign && nextStep(b, index)}
          {menu(`b:${b.id}`, `More for ${b.name}`, [
            ['Rename', () => { ui.edit = { build: b.id, name: b.name, outcome: b.outcome }; }, `ren:${b.id}`],
            changeDesign(b),
            ['Cancel build', () => { ui.panel = { build: b.id, to: 'backlog' }; }, `fin:${b.id}`],
          ])}
        </div>
      </div>
      {rename ? <Renaming b={b} /> : (b.why || b.outcome) && <p className="lp-outcome">{says.reason(b)}</p>}
      {waitsForDesign(b)}
      <AnswerBox b={b} />
      <DesignPanel b={b} />
      {ui.panel?.build === b.id && !ui.panel.design && <CancelPanel b={b} />}
      <TicketList tickets={b.tickets} list={b.id} none="No tickets." />
      <Picker b={b} />
    </section>
  );
}

export const reviewNew = (b) => b.review?.look === 'draft' && <Button data-f={`review:${b.id}`} variant="go" onClick={() => send('live_review', { build: b.id })}>{`Review ${b.review.new} new`}</Button>;

export function RunningBuild({ b }) {
  // What the lead is asked or says of the new ones reads as it does on a build that hasn't started.
  const asked = { id: b.id, look: b.review?.look, why: b.review?.why, tries: b.review?.tries };
  const merged = b.tickets.some((t) => t.state === 'merged');
  return (
    <section className="group" aria-label={b.name} data-build={b.id}>
      <div className="section-head">
        <h2>{b.name}</h2>
        <span className="lp-count">{says.running(b)}</span>
        <div className="acts">
          {b.why && <Button data-f={`restart:${b.id}`} onClick={() => send('live_start', { build: b.id, once: `${b.id}-${Date.now()}` })}>Try again</Button>}
          {reviewNew(b) || (['question', 'plan', 'failed'].includes(asked.look) && nextStep(asked, 0))}
          {!b.review?.new && !b.redesign && b.stream && <Button data-f={`pause:${b.id}`} onClick={() => pause({ stream: b.stream }, b.paused)}>{b.paused ? 'Continue' : 'Pause'}</Button>}
          {menu(`b:${b.id}`, `More for ${b.name}`, [
            b.review?.new && b.stream && [b.paused ? 'Continue' : 'Pause', () => pause({ stream: b.stream }, b.paused), `pause:${b.id}`],
            ctx.now?.opens[b.stream]?.chat && ['Open its chat', () => { location.hash = talkOf(ctx.now.opens[b.stream].chat); }, `chat:${b.id}`],
            b.design && ['Open the design', openTheDesign(b), `open:${b.id}`],
            changeDesign(b),
            [merged ? 'Finish here' : 'Cancel build', () => { ui.panel = { build: b.id, to: 'backlog' }; }, `fin:${b.id}`],
          ])}
        </div>
      </div>
      {(b.why || b.outcome) && <p className="lp-outcome">{b.why || b.outcome}</p>}
      {asked.why && <p className="lp-outcome">{says.reason(asked)}</p>}
      {waitsForDesign(b)}
      <AnswerBox b={asked} />
      <DesignPanel b={b} />
      {ui.panel?.build === b.id && !ui.panel.design && <FinishPanel b={b} />}
      <OutcomeQuestion b={b} />
      {!b.gone?.length && <TimeQuestion b={b} />}
      <ul className="lp-rows" aria-label="Tickets">{b.tickets.map((t) => <RunningRow key={t.id} t={t} b={b} />)}</ul>
      <Picker b={b} />
    </section>
  );
}
