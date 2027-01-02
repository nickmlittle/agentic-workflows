// This laptop's own: General, with how ae looks and its alerts, and the AI tools.

import { Fragment } from 'react';
import * as alerts from 'ae:alerts';
import * as its from 'ae:settings';
import * as setup from 'ae:setup';
import { Button, Tick } from '../../design/react/index.js';
import { changed, Choose, Fold, Hint, isChanged, Part, Select, Text, Why } from './parts.jsx';

const { LAPTOP, WORK, USUAL } = its;

/** The one choice that isn't saved with the rest: it counts at once, and each browser keeps its own. `mode.js` has it. */
function Looks() {
  const { mode } = globalThis;
  return (
    <Part title="How ae looks">
      <Choose scope="" field="mode" label="Light or dark" options={[['dark', 'dark'], ['light', 'light'], ['system', 'like this computer']]} now={mode.chosen} pick={(value) => mode.choose(value)}
        about={mode.chosen === 'system' ? `${mode.now() === 'light' ? 'Light' : 'Dark'} now, as this computer is. Counts at once.` : 'Counts at once. Each browser keeps its own.'} />
    </Part>
  );
}

function Alerts() {
  const { on, shut, how, why, still, example, kinds } = alerts.shownNow();
  return (
    <Part title="Alerts">
      <div className="set">
        <p className="label">{on ? 'Alerts are on' : shut ? <><span className="words-bad">! </span>Alerts are blocked</> : 'Alerts are off'}</p>
        <Hint>{why}</Hint>
        {shut && how === 'denied'
          ? <><Button data-f="alertscheck" onClick={alerts.check}>Check again</Button>{still && <p className="hint" role="status">Checked just now: this browser still blocks them.</p>}</>
          : how !== 'none' && (on ? <Button data-f="alertsoff" onClick={alerts.turnOff}>Turn them off</Button> : <Button variant="go" data-f="alertson" onClick={alerts.turnOn}>Turn them on</Button>)}
        {example && <div className="note-box" role="status"><small>How one looks, from your computer:</small><b>Alerts are on</b><span>This is how one looks.</span></div>}
      </div>
      {on && <fieldset className="set">
        <legend className="label">Tell me when</legend>
        {kinds.map(({ id, name, about, checked }) => <Tick key={id} checked={checked} data-f={`alert${id}`} hint={about} onChange={() => alerts.flip(id)}>{name}</Tick>)}
        <Hint>Press one to open the chat, work or question it's about. An alert has the project's name, the title of the work and what happened. None just now? Look at the notifications of this browser in your computer's settings, and at do not disturb.</Hint>
      </fieldset>}
      <Hint>Saved at once, for this browser only.</Hint>
    </Part>
  );
}

/** Said on a laptop that can't take pictures at all. */
const Cant = () => (
  <div className="note-box">
    <p><b>{setup.CANT.title}</b>{setup.CANT.what}</p>
    <details><summary>{setup.CANT.how}</summary><ol className="numbered">{setup.CANT.steps.map((one) => <li key={one}>{one}</li>)}</ol></details>
  </div>
);

export function General({ context }) {
  const { most, folder_note: note, screens_note: screens } = its.told.get(LAPTOP);
  return (
    <>
      <Looks />
      <Alerts />
      <Part title="This laptop">
        <Text context={context} scope={LAPTOP} field="agents_at_once" label="Agents at once" about={`Over all projects. ${most} at most.`} inputMode="numeric" short />
        <Text context={context} scope={LAPTOP} field="projects_folder" label="Projects folder" about={`Where your repos are. A whole path, or one starting with ~.${note ? ` ${note}` : ''}`} />
        {screens && <Cant />}
      </Part>
    </>
  );
}

function Reviews() {
  const gone = !its.toolOf('codex')?.there, who = gone ? 'claude,codex' : its.valueOf(LAPTOP, 'reviewers'), out = its.valueOf(LAPTOP, 'review_out');
  const [a, b] = who.split(',').map(its.labelOf);
  return (
    <Part title="Reviews">
      <Choose scope={LAPTOP} field="reviewers" label="Reviews by" now={who} options={[['codex,claude', gone ? 'Codex (not on this laptop)' : its.labelOf('codex'), gone], ['claude,codex', its.labelOf('claude')]]} />
      <Choose scope={LAPTOP} field="review_out" label="When the reviewer is out of usage" options={[['next', 'Use the next one', gone], ['wait', 'Wait for it', gone]]}
        about={gone ? 'Only Claude Code is here, so there is no one to wait for.' : out === 'wait' ? `Reviews wait for ${a}, then go on by themselves.` : `${b} reviews instead. Risky work waits for ${a}.`} />
    </Part>
  );
}

function model(tool, work, part, label) {
  const field = `${tool.name}.${work}.${part}`, usual = work === 'reviews' ? 'by level' : USUAL[tool.name]?.[work]?.[part] || 'its own';
  const options = [...new Set([...tool[`${part}s`], its.told.get(LAPTOP).values[field]])]; // one put in the file by hand is shown too
  return <Select scope={LAPTOP} field={field} options={options.map((one) => [one, one === 'auto' ? `auto (${usual})` : one])}
    aria-label={`${tool.label}, ${label}, ${part}`} className={isChanged(LAPTOP, field) ? 'edited' : ''} />;
}

function Models() {
  return its.told.get(LAPTOP).tools.filter((one) => one.there || one.name !== 'codex').map((tool) => {
    const chooses = WORK.some(([work]) => new Set([...tool.models, its.told.get(LAPTOP).values[`${tool.name}.${work}.model`]]).size > 1);
    return (
      <div className="set" key={tool.name}>
        <h4 className="label">{`${tool.label}${tool.there ? '' : ' (not on this laptop)'}`}</h4>
        <div className="matrix">
          <span className="col-head" /><span className="col-head">{chooses && 'model'}</span><span className="col-head">effort</span>
          {WORK.map(([work, label, about]) => (
            <Fragment key={work}>
              <span className="label">{label}{changed(LAPTOP, `${tool.name}.${work}.model`) || changed(LAPTOP, `${tool.name}.${work}.effort`)}</span>
              {chooses ? model(tool, work, 'model', label) : <span className="none" />}
              {model(tool, work, 'effort', label)}
              {['model', 'effort'].map((part) => its.ui.wrong[LAPTOP]?.[`${tool.name}.${work}.${part}`] && <div className="under" key={part}><Why scope={LAPTOP} field={`${tool.name}.${work}.${part}`} /></div>)}
              {tool.name === 'claude' && <p className="hint under">{about}</p>}
            </Fragment>
          ))}
        </div>
        {!chooses && <Hint>{`ae can't list ${tool.label}'s models, so it picks its own.`}</Hint>}
      </div>
    );
  });
}

function ModelsAndEffort() {
  return (
    <Part title="Models and effort">
      {its.chosenThemselves()
        ? <><Models /><Button data-f="bylevel" onClick={its.byLevel}>Go back to by level</Button></>
        : <><p>ae picks them by the level of each ticket. Risky work gets the stronger model and more effort.</p><Button data-f="choosemodels" onClick={its.chooseMyself}>Choose them myself</Button></>}
    </Part>
  );
}

/** Their permissions, which no agent of this app goes by. */
function TerminalAgents() {
  const all = its.told.get(LAPTOP).tools.map((tool) => [tool, `${tool.name}.permissions`]).filter(([, field]) => its.told.get(LAPTOP).values[field] !== undefined);
  if (!all.length) return null;
  const touched = all.some(([, field]) => isChanged(LAPTOP, field)), open = its.unfolded.has(LAPTOP) || touched || all.some(([, field]) => its.ui.wrong[LAPTOP]?.[field]);
  return (
    <Part>
      <Fold f="terminal" id={LAPTOP} title="Only for agents in a terminal" open={open} unsaved={touched} />
      {!open && <Hint>{`${all.map(([tool]) => tool.label).join(' and ')}'s permissions.`}</Hint>}
      {open && <>
        <Hint>No agent of this app goes by these.</Hint>
        {all.map(([tool, field]) => <Choose key={field} scope={LAPTOP} field={field} label={`${tool.label}: permissions`} options={[['ask', 'ask me'], ['auto', 'auto']]}
          about={its.valueOf(LAPTOP, field) === 'auto' ? 'It decides what is safe, and asks about the rest.' : 'It asks before it changes files or runs commands.'} />)}
      </>}
    </Part>
  );
}

export function Tools() {
  const chosen = its.valueOf(LAPTOP, 'tool');
  return (
    <>
      <Reviews />
      <ModelsAndEffort />
      <Part title="Leads">
        <Choose scope={LAPTOP} field="tool" label="The leads' AI tool" options={its.told.get(LAPTOP).tools.map((one) => [one.name, `${one.label}${one.there ? '' : ' (not on this laptop)'}`, !one.there && one.name !== chosen])}
          about={['Leads and builders run on it.', !its.toolOf(chosen)?.there && its.toolOf(chosen)?.install]} />
      </Part>
      <TerminalAgents />
    </>
  );
}
