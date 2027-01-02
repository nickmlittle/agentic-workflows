// Settings, as rows: this laptop's three and each project. What's opened stands beside the list, and what isn't saved
// yet stands at the foot of it, or of the list where nothing is opened.

import * as alerts from 'ae:alerts';
import * as its from 'ae:settings';
import { Group, Link, ListLayout, Pane, Row, Button } from '../../design/react/index.js';
import { down, openRow, ownSize, SIDE, shutRow } from '../shell.jsx';
import { General, Tools } from './laptop.jsx';
import { Mine } from './parts.jsx';
import { Phone } from './phone.jsx';
import { Project } from './project.jsx';

const { LAPTOP, LIST } = its;
const address = (section, project) => `${LIST}/${section}${project ? `/${encodeURIComponent(project)}` : ''}`;

/* ---- what's to be saved ---- */

const lines = (list) => <ul>{list.map((one, i) => <li key={i}>{one.what}{one.now && <>: <span className="muted">{one.was}</span> → <b>{one.now}</b></>}</li>)}</ul>;
/** A phone's bar keeps a long list folded, so that the form stays in sight. */
const listed = (list) => (its.narrow() && list.length > 1
  ? <details open={its.ui.listOpen} onToggle={(e) => { its.ui.listOpen = e.target.open; }}><summary>{`${list.length} changes`}</summary>{lines(list)}</details>
  : lines(list));
const bad = (words) => <p className="trouble" role="alert">{words}</p>;

function saveBar(context) {
  const { asking, saved, saving, trouble, failed, wrong, elsewhere } = its.ui, isDown = context.down;
  if (asking) {
    const [head, ...rest] = asking.question.split('\n').sort((a, b) => b.endsWith('?') - a.endsWith('?'));
    const left = its.pending();
    return (
      <div className="savebar" role="group" aria-label={head}>
        <div className="confirm">
          <h3 tabIndex={-1}>{`${its.nameOf(asking.scope)}: ${head}`}</h3>
          {rest.map((one) => <p key={one}>{one}</p>)}
          {saved && <div><p className="muted">Already saved:</p>{listed(saved.list)}</div>}
          {left.length > 0 && <div><p className="muted">Yes saves:</p>{listed(left)}</div>}
          <div className="acts"><Button variant="needs" data-f="agree" disabled={isDown} onClick={its.agree}>Yes, and save</Button><Button data-f="goback" onClick={its.goBack}>No, go back</Button></div>
        </div>
      </div>
    );
  }
  const list = its.pending(), faults = Object.values(wrong).reduce((sum, one) => sum + Object.keys(one).length, 0);
  if (!list.length && !saved && !trouble && !failed && !elsewhere.size) return null;
  const held = Object.keys(wrong).filter((scope) => wrong[scope].tickets?.includes('Change this once')).map(its.nameOf);
  const rest = isDown || failed || trouble || elsewhere.size > 0 || faults > 0 || list.length > 0;
  return (
    <div className="savebar">
      <div className="in">
        <div className="said">
          {saved && <div><p><b>Saved.</b>{` ${its.whenItCounts(saved.list)} ${its.besides(saved.list)}`} <Link data-f="closesaved" onClick={its.closeSaved}>Close</Link></p>{listed(saved.list)}</div>}
          {rest && <div>
            {isDown && bad('ae isn\'t running. What you changed stays here, and can be saved once it\'s back.')}
            {failed && !isDown && bad(`Not saved. ${failed}`)}
            {trouble && !isDown && bad(`ae couldn't read them. ${trouble}`)}
            {[...elsewhere].map(([scope, words]) => <p key={scope} className="trouble" role="alert">{`${scope === LAPTOP ? '' : `${its.nameOf(scope)}: `}${words} `}<Link data-f={`read${scope}`} onClick={() => its.readAgain(scope)}>Read them again</Link></p>)}
            {faults > 0 && <p className="trouble">{held.length ? `Not saved. ${held.join(' and ')}: its tickets can't move yet. Why is under “Its tickets”.` : 'Not saved. Put right what\'s marked, and save again.'}</p>}
            {list.length > 0 && <><p className="muted">Not saved yet:</p>{listed(list)}</>}
          </div>}
        </div>
        {list.length > 0 && <div className="acts">
          <Button variant="quiet" data-f="putback" disabled={saving} onClick={its.putBack}>Put it back</Button>
          <Button variant="go" data-f="savesettings" disabled={saving || isDown || elsewhere.size > 0} onClick={() => its.save()}>{saving ? 'Saving...' : 'Save'}</Button>
        </div>}
      </div>
    </div>
  );
}

/* ---- the screen ---- */

const touched = (section) => [...its.edits].some(([scope, all]) => scope === LAPTOP
  && Object.keys(all).some((field) => (/^(projects_folder|agents_at_once)$/.test(field) ? 'general' : 'tools') === section));

/** What a row of this laptop says of itself. */
function about(section) {
  if (section === 'general') return alerts.trouble() ? `Light or dark, ${alerts.trouble()}, this laptop` : 'Light or dark, alerts, this laptop';
  if (section === 'phone') return 'Use ae from your phone';
  const at = its.told.get(LAPTOP);
  if (!at) return '';
  const reviews = its.toolOf('codex')?.there ? its.valueOf(LAPTOP, 'reviewers').split(',')[0] : 'claude';
  return `${its.labelOf(its.valueOf(LAPTOP, 'tool'))} builds, ${its.labelOf(reviews)} reviews`;
}

function body(context, at) {
  if (at.id === 'projects') return context.down && !its.told.has(at.project) ? <p className="muted">ae isn't running.</p> : <Project context={context} id={at.project} />;
  if (at.id === 'phone') return <Phone context={context} />;
  if (!its.told.get(LAPTOP)) return <p className="muted">{context.down ? 'ae isn\'t running.' : its.ui.trouble || 'Looking at what\'s on this laptop.'}</p>;
  return at.id === 'tools' ? <Tools /> : <General context={context} />;
}

export function Settings({ context, at, back }) {
  const projects = [...context.kept.projects.values()];
  const shut = () => shutRow(context, LIST);
  const bar = saveBar(context);
  const row = (key, f, name, why, unsaved, item) => (
    <Row key={key} id={key} name={name} why={unsaved ? `${why ? `${why} · ` : ''}not saved` : why} tone="muted" data-f={f}
      mark={unsaved ? <i className="dot-unsaved" aria-hidden="true" /> : undefined} current={item === location.hash} onOpen={() => openRow(context, LIST, item)} />
  );
  let beside = null;
  if (at.id) {
    const known = at.id !== 'projects' || context.kept.projects.has(at.project);
    const name = at.id === 'projects' ? its.nameOf(at.project) : its.SECTIONS[at.id];
    const unsaved = at.id === 'projects' ? its.edits.has(at.project) : touched(at.id);
    beside = (
      <Pane key={`${at.id}/${at.project}`} label={name || 'Settings'} title={<span tabIndex={-1} data-f="setitle">{name || 'Settings'}</span>} aside={unsaved && <Mine />} onClose={shut} foot={bar}>
        <div className="lp-form" data-f={`settings:${at.id}/${at.project}`} inert={its.ui.saving}>
          {known ? body(context, at) : context.ready && <p className="muted">This project isn't here.</p>}
        </div>
      </Pane>
    );
  }
  return (
    <ListLayout name="settings" side={SIDE} kind={ownSize('settings')} banner={down(context)} opened={beside} foot={!beside && bar}
      head={<><button type="button" className="back narrow-only" data-f="setback" aria-label="Back" onClick={back}>‹</button><h1 tabIndex={-1}>Settings</h1></>}>
      <Group title="This laptop">
        {Object.entries(its.SECTIONS).map(([section, name]) => row(section, `sec:${section}`, name, about(section), touched(section), address(section)))}
      </Group>
      <Group title="Projects">
        {projects.map((one) => row(`project:${one.id}`, `set${one.id}`, one.name, its.standing(one.id), its.edits.has(one.id), address('projects', one.id)))}
      </Group>
      {!projects.length && context.ready && <p className="muted">There are no projects yet.</p>}
    </ListLayout>
  );
}
