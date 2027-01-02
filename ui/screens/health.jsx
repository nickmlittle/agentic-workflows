// Health: each project's tests, where its time goes and its worktrees, as rows, with what's opened beside them.

import { useEffect, useRef } from 'react';
import { about, facts, hundredths, limitOf, PARTS, roughly, SAYS, sizeOf, WRONG_LIMIT } from 'ae:health-rules';
import * as its from 'ae:health';
import { say } from 'ae:kit';
import { many } from 'ae:plain';
import { Bang, Button, Chevron, Confirm, Group, Link, ListLayout, Pane, Row, Spinner, Tick } from '../design/react/index.js';
import { BAR, down, openRow, SIDE, shutRow } from './shell.jsx';

const NAMES = { tests: 'Tests', time: 'Where the time goes', trees: 'Worktrees' };
const address = (project, part) => `#health/${encodeURIComponent(project)}${part ? `/${part}` : ''}`;

const muted = (words) => <p className="muted">{words}</p>;
const working = (words) => <p className="muted"><Spinner /> {words}</p>;

/* ---- the rows ---- */

function testsRow({ all }, isDown) {
  if (!all) return { why: isDown ? 'ae isn\'t running.' : 'Working it out.', mark: isDown ? null : <Spinner /> };
  if (all.wrong) return { why: 'It couldn\'t be worked out.', mark: <Bang /> };
  if (all.says?.length) return { why: SAYS[all.says[0].what](all.says[0], all, its.took)[0], mark: <Bang label="slow tests" />, tone: 'bad' };
  return { why: all.runs.length ? `${its.took(all.middle)} in the middle of the last ${many(all.runs.length, 'run')}` : 'Not run to the end here yet' };
}

function timeRow({ all }) {
  const whole = all && !all.wrong ? Object.values(all.share).reduce((sum, one) => sum + one, 0) : 0;
  if (!all || all.wrong) return { why: '' };
  if (!all.pieces || !whole) return { why: 'Nothing merged here yet' };
  const percent = hundredths(PARTS.map(([part]) => all.share[part]), whole);
  return { why: PARTS.map(([, name], i) => [name, percent[i]]).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([name, of]) => `${name} ${of}%`).join(', ') };
}

function treesRow({ trees, clearing }) {
  if (clearing) return { why: `Clearing ${many(clearing, 'worktree')}.`, mark: <Spinner /> };
  if (!trees) return { why: 'Open to look' };
  if (trees.wrong) return { why: 'They couldn\'t be looked at.', mark: <Bang /> };
  const can = trees.worktrees.filter((one) => !one.why).length;
  return { why: trees.worktrees.length ? `${many(trees.worktrees.length, 'worktree')}, ${can} can go` : 'None' };
}

const ROWS = { tests: testsRow, time: timeRow, trees: treesRow };

/* ---- tests ---- */

const WIDE = 320, HIGH = 56, EDGE = 5;
/** From the oldest run to the newest, with nothing at the bottom, so that twice as high is twice as long. */
function Chart({ runs, limit }) {
  const secs = runs.map((one) => one.seconds), most = Math.max(...secs, limit || 0) || 1, step = (WIDE - 2 * EDGE) / Math.max(1, runs.length - 1);
  const x = (i) => (EDGE + (runs.length > 1 ? i * step : WIDE - 2 * EDGE)).toFixed(1), y = (s) => (HIGH - EDGE - (s / most) * (HIGH - 2 * EDGE)).toFixed(1);
  return (
    <svg className="spark" viewBox={`0 0 ${WIDE} ${HIGH}`} role="img" aria-label={`${many(runs.length, 'run')}, from ${its.took(Math.min(...secs))} to ${its.took(Math.max(...secs))}. The last took ${its.took(secs.at(-1))}.`}>
      <line className="floor" x1="0" x2={WIDE} y1={HIGH - EDGE} y2={HIGH - EDGE} />
      {limit > 0 && <line className="limit" x1="0" x2={WIDE} y1={y(limit)} y2={y(limit)} />}
      <polyline points={secs.map((s, i) => `${x(i)},${y(s)}`).join(' ')} />
      <circle cx={x(runs.length - 1)} cy={y(secs.at(-1))} r="4" />
      {secs.map((s, i) => <rect key={i} className="hit" x={(x(i) - step / 2).toFixed(1)} y="0" width={Math.min(step, WIDE).toFixed(1)} height={HIGH}><title>{`${its.took(s)}, run ${i + 1} of ${runs.length}`}</title></rect>)}
    </svg>
  );
}

function LimitForm({ context, project, limit, typed }) {
  const value = typed ?? (limit || '');
  return (
    <form className="inline-form" onSubmit={(e) => {
      e.preventDefault();
      const seconds = limitOf(String(value).trim());
      if (seconds) its.setLimit(project, seconds); else { its.ui.limitWrong = project; say(WRONG_LIMIT); context.draw(); }
    }}>
      <label htmlFor="testlimit">Your limit for a run, in seconds</label>
      <input className="field" type="text" inputMode="numeric" autoComplete="off" id="testlimit" data-f="testlimit" value={value} onChange={(e) => { its.type(project, e.target.value); context.draw(); }} />
      <Button type="submit" disabled={context.down}>{limit ? 'Change it' : 'Set it'}</Button>
      {limit > 0 && <Button variant="quiet" data-f="nolimit" disabled={context.down} onClick={() => its.setLimit(project, 0)}>No limit</Button>}
      {its.ui.limitWrong === project && <p className="trouble" role="alert">{WRONG_LIMIT}</p>}
    </form>
  );
}

function Tests({ context, project, all, typed }) {
  const { runs, limit } = all, secs = runs.map((one) => one.seconds), open = its.ui.shownRuns === project;
  return (
    <>
      {all.says?.length > 0 && <div className="lp-says">
        {all.says.map((one) => { const [strong, rest] = SAYS[one.what](one, all, its.took); return <p key={one.what}><b>{strong}</b>{rest}</p>; })}
        <Button data-f="askhealth" disabled={context.down} onClick={() => its.haveLookedInto(project, all)}>Have the lead look into it</Button>
      </div>}
      {!runs.length ? muted('ae hasn\'t run them to the end here yet, or they never passed.') : <>
        <p><b>{its.took(all.middle)}</b>{` is the middle of the last ${many(runs.length, 'run')}, and the average is `}<b>{its.took(all.average)}</b>.</p>
        <Chart runs={runs} limit={limit} />
        {muted(`First ${its.took(secs[0])}, last ${its.took(secs.at(-1))}, fastest ${its.took(Math.min(...secs))}, slowest ${its.took(Math.max(...secs))}.${limit ? ` The dashed line is your limit, ${its.took(limit)}.` : ''}`)}
        <div>
          <Link muted data-f="eachrun" aria-expanded={open} onClick={() => { its.ui.shownRuns = open ? '' : project; context.draw(); }}>Each run<Chevron /></Link>
          {open && <>{muted('Only ae\'s own runs that passed, as one that fails can end at once.')}<ul className="runs">{[...secs].reverse().map((s, i) => <li key={i}><span>{i ? `${i + 1} runs ago` : 'the last'}</span><span>{its.took(s)}</span></li>)}</ul></>}
        </div>
      </>}
      <LimitForm context={context} project={project} limit={limit} typed={typed} />
    </>
  );
}

function Share({ all: { share: of, pieces } }) {
  const whole = Object.values(of).reduce((sum, one) => sum + one, 0);
  if (!pieces || !whole) return muted('Nothing was merged here yet that ae kept all the times of.');
  const percent = hundredths(PARTS.map(([part]) => of[part]), whole);
  return (
    <>
      <p>{pieces > 1 ? `The last ${pieces} merged pieces of work, from proposed to merged. They took ${roughly(whole / pieces)} on average.` : `The one merged piece of work, from proposed to merged. It took ${roughly(whole)}.`}</p>
      <ul className="shares">{PARTS.map(([part, name], i) => (
        <li key={part}><span>{name}</span><span className="meter" aria-hidden="true"><i style={{ width: `${(of[part] / whole) * 100}%` }} /></span><span>{`${percent[i]}%`}</span><span className="muted">{roughly(of[part] / pieces)}</span></li>
      ))}</ul>
      {muted('Only work that ae kept all the times of. Each moment counts once.')}
    </>
  );
}

/* ---- worktrees ---- */

function Tree({ context, project, one, on, looking }) {
  const small = <><small>{facts(one)}</small><small id={`about-${one.id}`}>{one.why || about(one)}</small></>;
  if (one.why) return <li><b>{one.name}</b>{small}</li>;
  return (
    <li>
      <Tick data-f={`tree${one.id}`} aria-describedby={`about-${one.id}`} checked={on.has(one.id)} disabled={context.down || its.ui.sure === project || looking}
        onChange={(yes) => its.tick(project, one, yes)}><b>{one.name}</b></Tick>
      {small}
    </li>
  );
}

/** The second yes: what goes, by name. */
function Sure({ context, project, going }) {
  const one = going.length === 1, branches = going.filter((tree) => tree.branch_goes), origin = going.some((tree) => tree.origin_goes);
  const also = !branches.length ? '' : ` ${one ? 'Its branch goes' : branches.length < going.length ? 'The branches named above as going go' : 'Their branches go'} too${origin ? ', for merged ones also on GitHub' : ''}.`;
  return (
    <Confirm label="Delete them?">
      <p><b>{`Delete ${one ? 'this folder' : `these ${going.length} folders`} for good? `}</b>{`${going.map((tree) => tree.name).join(', ')}, with all that's in ${one ? 'it' : 'them'}, also what git ignores.${also}`}</p>
      <div className="acts">
        <Button data-f="nevermind" onClick={() => { its.ui.sure = ''; context.draw(); its.focus('cleartrees'); }}>Never mind</Button>
        <Button data-f="clearsure" disabled={context.down} onClick={() => its.clear(project, going.map((tree) => tree.id))}>{one ? 'Delete it' : 'Delete them'}</Button>
      </div>
    </Confirm>
  );
}

function Trees({ context, project, trees: all, looking, clearing, came, ticked: on }) {
  const lines = came && <ul className="bullets">{came.map((line) => <li key={line}>{line}</li>)}</ul>;
  if (clearing) return working(`Clearing ${many(clearing, 'worktree')}. ae looks at each again first.`);
  if (!all) return <>{lines}{working('Looking at each, and asking GitHub what\'s merged. That can take a minute.')}</>;
  const again = looking ? working('Looking again.') : <p><Link data-f="treesagain" disabled={context.down} onClick={() => its.lookAgain(project)}>Look again</Link></p>;
  if (all.wrong) return <>{lines}<p>{`They couldn't be looked at. ${all.wrong}`}</p>{again}</>;
  const { worktrees: list, problems } = all, can = list.filter((one) => !one.why), stay = list.filter((one) => one.why);
  const size = list.reduce((sum, one) => sum + one.size, 0), whole = list.every((one) => one.whole), going = can.filter((one) => on.has(one.id));
  const row = (one) => <Tree key={one.id} context={context} project={project} one={one} on={on} looking={looking} />;
  return (
    <>
      {lines}
      <p>{list.length ? <><b>{many(list.length, 'worktree')}</b>{`, ${sizeOf(size, whole)}${whole || size >= 1e6 ? ' together' : ''}. ${can.length ? `${can.length} can go.` : 'None can go now.'}`}</> : problems.length ? 'ae could look at none of them.' : 'There are none of this project in your projects folder.'}</p>
      {list.length + problems.length > 0 && again}
      {problems.length > 0 && <><h3 className="sub">ae couldn't look at these</h3><ul className="removable">{problems.map((one) => <li key={one.name}><b>{one.name}</b><small>{one.why}</small></li>)}</ul></>}
      {can.length > 0 && <>
        <ul className="removable">{can.map(row)}</ul>
        {its.ui.sure === project && going.length
          ? <Sure context={context} project={project} going={going} />
          : <p><Button data-f="cleartrees" disabled={context.down || !going.length || looking} onClick={() => { its.ui.sure = project; context.draw(); its.focus('nevermind'); }}>{going.length ? `Clear the ${going.length} ticked` : 'Nothing is ticked'}</Button></p>}
        {muted('One with a commit that isn\'t on main, or a change that nobody committed, stays. ae only knows of agents that it opened itself, so close any other that\'s in there first.')}
      </>}
      {stay.length > 0 && <><h3 className="sub">These can't be cleared here</h3><ul className="removable">{stay.map(row)}</ul></>}
    </>
  );
}

/* ---- the screen ---- */

export function Health({ context, at, back }) {
  const named = context.kept.projects.get(at.project);
  const projects = [...context.kept.projects.values()].filter((one) => its.withRepo(one) || one.id === at.project);
  const part = named && NAMES[at.open] ? at.open : '';
  // Looked for at each drawing, as it may have gone stale: the worktrees only for the project that's looked at.
  if (named) queueMicrotask(() => its.wanted(at.project, true));
  const list = at.project ? address(at.project) : '#health';
  const shut = () => shutRow(context, list);
  // Leaving the worktrees takes back a first yes to clearing them.
  if (part !== 'trees') its.ui.sure = '';
  // Opened for one project, from its menu, say: its rows are brought into view. Not when something is shut, as the
  // reader stays where they were.
  const had = useRef(null);
  useEffect(() => {
    if (!named) return;
    const before = had.current;
    had.current = { project: at.project, part };
    if (!part && !before?.part && before?.project !== at.project) document.querySelector(`#screens [data-row="${at.project}/trees"]`)?.scrollIntoView?.({ block: 'nearest' });
  }, [at.project, part, Boolean(named)]);
  const open = part && its.of(at.project);
  let beside = null;
  if (part) {
    const { all } = open;
    const body = part === 'trees' ? <Trees context={context} project={at.project} {...open} />
      : context.down && (!all || all.wrong) ? muted('ae isn\'t running.')
        : !all ? working('Working it out.')
          : all.wrong ? <><p>{`It couldn't be worked out. ${all.wrong}`}</p><Button variant="go" data-f="healthagain" disabled={context.down} onClick={() => its.again(at.project)}>Try again</Button></>
            : part === 'tests' ? <Tests context={context} project={at.project} all={all} typed={open.typed} /> : <Share all={all} />;
    beside = <Pane key={`${at.project}/${part}`} title={NAMES[part]} aside={named.name} onClose={shut}>{context.hinted && <p className="trouble" role="alert">{context.hinted}</p>}{body}</Pane>;
  }
  return (
    <ListLayout name="health" side={SIDE} bar={BAR} kind="health" usual="half" banner={down(context)} opened={beside}
      head={<><button type="button" className="back narrow-only" data-f="hback" aria-label="Back" onClick={back}>‹</button><h1 tabIndex={-1}>Health</h1></>}>
      {!named && at.project && context.ready && muted('This project isn\'t here.')}
      {!part && context.hinted && <p className="trouble" role="alert">{context.hinted}</p>}
      {projects.map((project) => {
        const what = its.of(project.id);
        return (
          <Group key={project.id} title={project.name}>
            {Object.entries(NAMES).map(([key, name]) => {
              const row = ROWS[key](what, context.down);
              return <Row key={key} id={`${project.id}/${key}`} name={name} why={row.why} tone={row.tone || 'muted'} mark={row.mark} data-f={`health:${project.id}:${key}`}
                current={project.id === at.project && key === part} onOpen={() => openRow(context, list, address(project.id, key))} />;
            })}
          </Group>
        );
      })}
    </ListLayout>
  );
}
