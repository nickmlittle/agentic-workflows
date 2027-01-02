// The screen that "+ New" opens: a box for one's own words, which starts a plain chat, and beside it the flows that can
// be started, each with its one question.

import * as api from 'ae:api';
import { draft, drafts, say } from 'ae:kit';
import { route } from 'ae:chat-rules';
import { talk } from 'ae:now';
import { Button, Composer, Pane, TalkLayout, TextField, Tick } from '../design/react/index.js';
import { down, phone, SIDE } from './shell.jsx';

// What's kept until it's sent: the words, the project that was picked last, and the id of each try that ae hasn't
// answered, by what was asked. So the same again, also after a reload, makes no second chat and sends no second
// message, and anything else makes a chat of its own.
const WORDS = 'new', WHERE = 'new:where', TRIES = 'new:tries';
// And of a flow's form: what goes wrong or what it should do, its project, and what happens when a fix is made.
const FOR = 'new:for', MODE = 'new:mode';
// Each flow that can be started: its one question, and what's said if it isn't answered.
const FLOWS = {
  feature: { ask: 'What should people be able to do?', hint: 'One line is enough. The lead asks the rest.', none: 'Say what people should be able to do.', words: 'new:idea',
    steps: 'Interview, Design (or a worked example, if it\'s back end only), Can it be built, then a build on Plan and backlog' },
  bug: { ask: 'What goes wrong?', hint: 'What you did, and what you saw', none: 'Say what goes wrong.', words: 'new:what',
    steps: 'Investigate, Fix, Review, Your check' },
  walk: { ask: 'Which part? (optional)', hint: 'Checkout, from the basket to the receipt', words: 'new:part', otherwise: 'The whole app',
    steps: 'Walk through, Your pick, Tickets' },
};
const KINDS = [
  ['Shape', [['feature', 'New feature', 'Talk it through, approve a design, then it\'s built.']]],
  ['Improve', [['walk', 'App walkthrough', 'Point at what\'s wrong with your app, and pick what to change.'], ['repo', 'Repo review', 'Find old history the repo doesn\'t need, and pick what goes.']]],
  ['Fix', [['bug', 'Quick bug fix', 'Find why, fix it, try it.']]],
  ['Steer', []],
];
// Which flow's form is open, what each says is missing, which of them was sent last (what ae couldn't do is said
// there), and on a phone whether the flows show rather than the box.
let busy = false, open = '', empty = false, missing = '', pressed = '', onFlows = false;

/** Asks ae for a chat, and goes to it. */
async function start(context, name, asked, tried, sent) {
  busy = true;
  context.draw(); // before the wait, so that it can't be pressed again
  const key = JSON.stringify(tried), once = drafts[TRIES]?.[key] || crypto.randomUUID();
  draft(TRIES, { ...drafts[TRIES], [key]: once });
  let made;
  const started = await context.tell(async () => {
    made = await api.post(name, { ...asked, once });
    context.merge({ conversations: [made] });
  });
  busy = false;
  if (started) {
    // Only its own: another that wasn't answered may have been saved, and is sent again as the same one.
    const { [key]: answered, ...others } = drafts[TRIES] || {};
    draft(TRIES, Object.keys(others).length ? others : '');
    sent();
  }
  context.draw();
  // Only if they're still here: they aren't taken away from what they went to meanwhile.
  if (started && route(location.hash).view === 'new') location.hash = talk(made.id);
}

const where = (context) => (context.kept.projects.has(drafts[WHERE]) ? drafts[WHERE] : [...context.kept.projects.keys()][0] || '');

/** The box for one's own words: a plain chat. */
async function send(context) {
  const words = String(drafts[WORDS] || '').trim(), project = where(context);
  if (busy || !project) return;
  pressed = 'words';
  empty = !words;
  if (empty) { context.draw(); say('There\'s nothing in it yet.'); focus(); return; }
  draft(WHERE, project); // or after a reload it could be another one
  await start(context, 'start_chat', { project, words }, [project, words], () => draft(WORDS, ''));
}

async function begin(context, kind) {
  const words = String(drafts[FLOWS[kind].words] || '').trim() || FLOWS[kind].otherwise || '';
  const project = context.kept.projects.has(drafts[FOR]) ? drafts[FOR] : '', mode = kind === 'bug' ? drafts[MODE] || 'prove' : 'prove';
  if (busy) return;
  pressed = kind;
  missing = (!project && 'Choose a project.') || (!words && FLOWS[kind].none) || '';
  if (missing) { context.draw(); say(missing); document.getElementById(`new-${project ? 'what' : 'project'}-${kind}`)?.focus(); return; }
  await start(context, 'start_flow', { project, kind, words, mode }, kind === 'bug' ? [kind, mode, project, words] : [kind, project, words], () => {
    draft(FLOWS[kind].words, '');
    draft(FOR, '');
    open = '';
  });
}

/** A flow's one question, with its project. */
function Setup({ context, kind, told }) {
  const flow = FLOWS[kind], mode = drafts[MODE] || 'prove';
  const of = context.kept.projects.has(drafts[FOR]) ? drafts[FOR] : '';
  const way = (value, name, more) => (
    <Tick radio name="new-mode" value={value} hint={more} checked={mode === value} disabled={busy} onChange={() => { draft(MODE, value); context.draw(); }}>{name}</Tick>
  );
  return (
    <form className="setup" onSubmit={(e) => { e.preventDefault(); begin(context, kind); }}>
      <label htmlFor={`new-project-${kind}`}>Project</label>
      <select className="field" id={`new-project-${kind}`} value={of} disabled={busy} onChange={(e) => { draft(FOR, e.target.value); missing = ''; context.draw(); }}>
        <option value="">Choose a project</option>
        {[...context.kept.projects.values()].map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
      </select>
      <label htmlFor={`new-what-${kind}`}>{flow.ask}</label>
      <TextField rows={2} id={`new-what-${kind}`} placeholder={flow.hint} value={drafts[flow.words] || ''} readOnly={busy}
        onChange={(words) => { draft(flow.words, words); missing = ''; context.draw(); }}
        // As in a chat's box: Enter sends, but not on a phone, where it's the only way to a new line.
        onKeyDown={(e) => { if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent?.isComposing || phone()) return; e.preventDefault(); if (!e.repeat) begin(context, kind); }} />
      {kind === 'bug' && <fieldset><legend>When it's fixed</legend>{way('prove', 'Prove it to me', 'You see what was wrong, and try the fix before it merges.')}{way('merge', 'Merge it', 'It merges once review and tests pass.')}</fieldset>}
      <p className="muted">{`Steps: ${flow.steps}.`}</p>
      {told && <p className="trouble" role="alert">{told}</p>}
      <div className="acts"><Button type="submit" variant="go" aria-disabled={busy}>Start</Button></div>
    </form>
  );
}

export function New({ context, back }) {
  const projects = [...context.kept.projects.values()];
  const told = context.hinted || (context.down ? 'ae isn\'t running. What you wrote is kept.' : '');
  const inSetup = Boolean(open) && pressed === open;
  const wrong = (empty && 'There\'s nothing in it yet.') || (inSetup ? '' : told);
  const flows = (
    <Pane title="Flows">
      {KINDS.map(([kind, list]) => (
        <section key={kind} className="kind-row"><h2>{kind}</h2><div>
          {list.length ? list.map(([key, name, what]) => (
            <div key={key}>
              <button type="button" className="choice" data-f={`flow:${key}`} disabled={!(key in FLOWS) || !projects.length} aria-expanded={key in FLOWS ? open === key : undefined}
                onClick={() => { open = open === key ? '' : key; missing = ''; context.draw(); }}>
                <b>{name}{!(key in FLOWS) && <em className="muted"> Later</em>}</b><span>{what}</span>
              </button>
              {open === key && <Setup context={context} kind={key} told={pressed === key ? missing || (inSetup ? told : '') : ''} />}
            </div>
          )) : <p className="muted">No flow here yet. Say it in your own words.</p>}
        </div></section>
      ))}
    </Pane>
  );
  return (
    <TalkLayout name="new" side={SIDE} title="New" kind="writeup" onBack={back} banner={down(context)} pane={flows}
      paneNames={['Say it', 'Pick a flow']} onPane={onFlows} onTurn={(on) => { onFlows = on; context.draw(); }}
      below={({ size }) => <>
        {/* At Full the flows take the talk's place, so what's wrong is said over the box. */}
        {size === 'full' && (context.now ? wrong : told) && <p className="trouble" role="alert">{context.now ? wrong : told}</p>}
        {context.now && (projects.length > 0 ? (
        // The box says nothing of an empty send, so that's heard here.
        <div onSubmit={() => { if (!String(drafts[WORDS] || '').trim()) send(context); }}>
          <Composer label="Or say it in your own words" placeholder="the app loses my timer when i go to the next step" value={drafts[WORDS] || ''} disabled={busy}
            onChange={(words) => { if (busy) return; draft(WORDS, words); empty = false; context.draw(); }} onSend={() => send(context)}
            to={<select className="field bare" aria-label="Where it goes" id="start-where" value={where(context)} disabled={busy} onChange={(e) => { draft(WHERE, e.target.value); context.draw(); }}>{projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</select>} />
        </div>
      ) : (
        <div className="empty"><p>A chat needs a project. Add one first.</p><Button onClick={() => context.newProject()}>New project</Button></div>
      ))}
      </>}>
      <h1 className="headline">What do you want done?</h1>
      {!context.now && <p className="trouble">{told}</p>}
      <p className="muted">Say it in your own words below, or pick a flow.</p>
      <p className="muted">Whatever you choose, anything touching data, money or sign-in still asks you first.</p>
      {wrong && <p className="trouble" role="alert">{wrong}</p>}
    </TalkLayout>
  );
}

/** When the screen is left. */
export function leave() { open = ''; empty = false; onFlows = false; missing = pressed = ''; }

export const focus = () => document.getElementById('screens')?.querySelector('.composer textarea')?.focus({ preventScroll: true });
