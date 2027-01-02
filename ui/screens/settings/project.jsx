// One project's own: where its work goes, what's built here and may be read, and how it's set up.

import { Fragment } from 'react';
import * as api from 'ae:api';
import * as health from 'ae:health';
import { homeless, when } from 'ae:kit';
import * as says from 'ae:now';
import * as its from 'ae:settings';
import { seeing, tried } from 'ae:plain';
import * as setup from 'ae:setup';
import * as allowed from 'ae:work-settings';
import { Button, Chevron, Confirm, Link } from '../../design/react/index.js';
import { Box, changed, Choose, Fold, Hint, isChanged, Part, Select, Text, Under, Why, YesNo } from './parts.jsx';

const theirsToChange = 'what you said yes to. To change them, tell the lead.';
const LABELS = { main: 'Main branch', check_command: 'Checked with', page_command: 'Starts the app', page_address: 'Answers at', page_files: 'The browser gets', page_setup: 'Fetches what it needs', page_data: 'Which files are your data', page_listen: 'How its command takes the address and port', tickets_repo: 'The repo for its tickets' };

/* ---- its work and the folders its lead may read ---- */

function Work({ context, id, name, ask, asked }) {
  const { ui } = allowed, on = allowed.onIn(id), terminal = allowed.terminal(id), one = terminal.length === 1;
  const off = context.down || ui.going, at = allowed.atWork(id);
  const trouble = (part, words) => ui.failed?.id === id && ui.failed.part === part && <p className="trouble" role="alert">{`${words} ${ui.failed.why}`}</p>;
  return (
    <Part title="Work" id="at-work">
      {on ? <>
        <p><b>Work is on. </b>Agents build here what you approve.</p>
        {ui.asking === id ? (
          <Confirm label="Switch work off?">
            <p><b>{`Switch work off in ${name}? `}</b>{at > 0 && `${at === 1 ? 'The builder that\'s at work is' : `The ${at} at work are`} stopped. `}Nothing more is built or merged. Folders, branches and what was agreed all stay, and it goes on once it's on again.</p>
            <div className="acts">
              <Button data-f="nevermind" onClick={allowed.shut}>Never mind</Button>
              <Button data-f="workoffsure" disabled={off} onClick={() => allowed.switchOff(id)}>Switch it off</Button>
            </div>
          </Confirm>
        ) : <Button data-f="workoff" disabled={off} onClick={() => allowed.ask(id)}>Switch work off</Button>}
        {trouble('work', 'Not switched off.')}
        {terminal.length > 0 && <Hint>{`${allowed.names(terminal)} may still be open in a terminal. ae can't see what ${one ? 'it does' : 'they do'} there, or stop ${one ? 'it' : 'them'}: let ${one ? 'it' : 'them'} finish, or close ${one ? 'it' : 'them'}.`}</Hint>}
      </> : <>
        <p><b>Work is off. </b>You can talk to the lead, and nothing is built here.</p>
        {!asked && <Button data-f="asklead" disabled={off || !ask} onClick={() => allowed.askLead(ask)}>Have the lead ask me</Button>}
      </>}
      <div>
        <Link muted data-f="holds" aria-expanded={ui.holds} onClick={allowed.holds}>What holds an agent, and what doesn't<Chevron /></Link>
        {ui.holds && <ul className="bullets">{allowed.held(id).map((words) => <li key={words}>{words}</li>)}</ul>}
      </div>
    </Part>
  );
}

function Folders({ context, id }) {
  const { ui } = allowed, list = allowed.foldersIn(id);
  return (
    <Part title="Folders the lead may read">
      {list.length ? <>
        <Hint>Outside the project. You opened these for its lead, which reads there without asking you. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys stay shut.</Hint>
        <ul className="holdings">{list.map((folder, i) => (
          <li key={folder}><code>{homeless(folder)}</code><Button data-f={`take${i}`} disabled={context.down || ui.going} onClick={() => allowed.takeBack(id, folder, i)}>Take it back</Button></li>
        ))}</ul>
      </> : <Hint>None. When the lead asks to read a folder outside the project, and you allow it for good, it's listed here.</Hint>}
      {ui.failed?.id === id && ui.failed.part === 'folders' && <p className="trouble" role="alert">{`Not taken back. ${ui.failed.why}`}</p>}
      {ui.took?.id === id && !list.includes(ui.took.folder) && <p className="hint folderhead" tabIndex={-1} role="status">Taken back. The lead asks again from its next look on. What it has read stays in its conversation.</p>}
    </Part>
  );
}

/* ---- how it's set up ---- */

const code = (words) => <code>{words}</code>;

/** One line of it. A value that can be changed is changed here; `running` is what ae goes by now, if a yes counts. */
function line(context, id, field, running, more) {
  const term = LABELS[field], key = `${id}|${field}`, kept = its.told.get(id).values[field] ?? '';
  const open = its.ui.editing === key || Boolean(its.ui.wrong[id]?.[field]) || isChanged(id, field), shown = running ?? kept;
  const differs = running != null && kept !== running && (kept || field === 'check_command') && ['main', 'check_command'].includes(field);
  const next = differs && (field === 'check_command'
    ? <small className="next">Saved here: {kept ? code(kept) : 'nothing'}. Used when work is next switched on, if the lead names no check. To change it now, have the lead look again.</small>
    : <small className="next">Saved for next time: {code(kept)}. It counts once you switch work off and on again, unless the lead names another.</small>);
  if (open) {
    const value = its.valueOf(id, field);
    return (
      <Fragment key={field}><dt>{term}</dt><dd><div className="edit" data-key={key}>
        {running != null && shown !== value && <small>Now: {shown ? code(shown) : 'nothing'}</small>}
        {field === 'main' ? <MainSelect id={id} /> : <Box context={context} scope={id} field={field} aria-label={term} />}
        <Why scope={id} field={field} /><Under field={field} about={its.HINTS[field][0]} />{changed(id, field)}
        <Link data-f={`cancel${key}`} onClick={() => its.cancel(id, field)}>Cancel</Link>
      </div></dd></Fragment>
    );
  }
  return (
    <Fragment key={field}><dt>{term}</dt><dd>
      <div className="value">{shown ? code(shown) : <span>Nothing</span>}<Link data-f={`change${key}`} aria-label={`Change: ${term}`} onClick={() => its.opens(id, field)}>Change</Link></div>
      {more}{next}
    </dd></Fragment>
  );
}
const fixed = (term, words, more) => <Fragment key={term}><dt>{term}</dt><dd>{words ? code(words) : <span>Nothing</span>}{more}</dd></Fragment>;

function MainSelect({ id }) {
  const at = its.told.get(id);
  const described = ['hint-main', its.ui.wrong[id]?.main && 'why-main'].filter(Boolean).join(' ');
  return <Select scope={id} field="main" options={(at.branches.length ? at.branches : [at.values.main]).map((one) => [one, one])} aria-label={LABELS.main} aria-describedby={described} />;
}

function Picture({ context, see }) {
  const url = setup.pictureUrl(see, context.draw);
  return url ? <figure className="shot small-shot"><img src={url} width={see.width} height={see.height} alt="Picture of the app" /></figure> : <p className="muted">{setup.noPicture(url)}</p>;
}

/** How it's set up, as the yes that counts has it: what was found, how it went and the way to have it looked at again. */
function howSetUp(context, id) {
  const at = its.told.get(id), on = its.onIn(id), yes = on || its.lastYes(id), asked = its.askedOf(id), lead = its.leadOf(id, yes);
  const ctx = { tell: context.tell };
  const look = () => setup.tell(ctx, lead, 'Please look at how the project is set up again.');
  const go = (f, run, variant, words) => <Button data-f={f} variant={variant} disabled={context.down || !lead} onClick={run}>{words}</Button>;
  const open = (words, variant) => go('openchat', () => { location.hash = says.talk(asked?.conversation || yes.outcome.see?.planning || yes.conversation); }, variant, words);
  if (asked) return <><p>The lead has found how. <b>It waits for your yes.</b></p>{open('Read and answer', 'needs')}</>;
  if (!yes) return <><p>Not set up yet. The lead does it when you next plan here: it finds how the project is run and checked, and asks you once.</p>{go('setup', () => setup.tell(ctx, lead, 'I\'d like to set this project up. Look up how it\'s run and checked, and ask me.'), undefined, 'Set it up now')}</>;
  const { about, outcome } = yes, app = seeing(yes), checks = tried(yes), see = outcome.see || {};
  const covered = on && about.page_command && <Hint>{`Its app's command, address, files and fetch command are ${theirsToChange}`}</Hint>;
  if (on && its.trying(yes)) return <><p>ae is trying it now.</p>{covered}{open('See how it goes')}</>;
  if (on && app === 'failed') return <><p><b>! Agents can't see this app. </b>{see.why} Planning here waits.</p>{covered}<div className="acts">{open('See what to do', 'go')}{go('tryagain', () => context.tell(() => api.post('retry', { decision: yes.id, part: 'try' })), undefined, 'Try again')}</div></>;
  const ran = { passed: 'Passed', failed: 'Didn\'t pass when ae tried it', anyway: 'Didn\'t pass, and you said to go on' }[checks];
  const theirs = about.own?.length > 0 && <small>{`${about.own.join(', ')} is your own data.`}</small>;
  const editable = !at.why_not, stays = editable && its.valueOf(id, 'stays') === 'yes' && !at.gone;
  const appLines = () => {
    if (!about.page_command) return <><dt>The app</dt><dd>{at.values?.page_command ? 'Run as set under More settings.' : 'No screen yet. ae asks when the first one appears.'}</dd></>;
    if (on || !editable) {
      return [fixed(LABELS.page_command, about.page_command), fixed(LABELS.page_address, about.page_address), fixed(LABELS.page_files, about.page_files, theirs),
        fixed(LABELS.page_setup, about.page_setup, on && <small>{`These four are ${theirsToChange}`}</small>)];
    }
    return its.APP.map((field) => line(context, id, field, null));
  };
  return (
    <>
      {editable && <Hint>{on ? 'Work is on: ae goes by what you said yes to.' : 'Work is off, so no yes counts. Lines with Change are what\'s saved here, and the others are from your last yes.'}</Hint>}
      <dl className="pairs">
        {stays ? line(context, id, 'main', on ? about.into : null) : fixed(LABELS.main, about.into)}
        {about.setup && fixed('Gets a copy ready', about.setup)}
        {editable ? line(context, id, 'check_command', on ? about.checks : null, on && about.checks && <small>{ran}</small>) : fixed(LABELS.check_command, about.checks, about.checks && <small>{ran}</small>)}
        {appLines()}
      </dl>
      {app === 'cant' ? <p><b>No agent can look at it on this laptop. </b>Planning goes on.</p>
        : app === 'passed' && <><Picture context={context} see={see} /><Hint>{`Seen ${when(see.at)}. ae looks again each time planning starts.`}</Hint></>}
      <div>{go('lookagain', look, undefined, 'Have the lead look again')}</div>
    </>
  );
}

/* ---- more settings: what's nowhere else on the screen ---- */

function More({ context, id }) {
  const at = its.told.get(id), fields = its.moreFields(id), yes = its.onIn(id) || its.lastYes(id), stays = its.valueOf(id, 'stays') === 'yes';
  const unsaved = fields.some((field) => isChanged(id, field)), open = its.unfolded.has(id) || unsaved || fields.some((field) => its.ui.wrong[id]?.[field]);
  const shut = fields.includes('check_command') ? 'Its check command, how its app is run, and what\'s only for a terminal.'
    : fields.includes('page_command') ? 'How its app is run, and what\'s only for a terminal.' : 'Pictures for a walkthrough, and what\'s only for a terminal.';
  const text = (field) => <Text key={field} context={context} scope={id} field={field} label={LABELS[field]} />;
  return (
    <Part id="at-more">
      <Fold f={`${id}more`} id={id} title="More settings" open={open} unsaved={unsaved} />
      {!open && <Hint>{shut}</Hint>}
      {open && <>
        {fields.includes('main') && <div className="set"><label><span className="label">{LABELS.main}{changed(id, 'main')}</span><MainSelect id={id} /></label><Why scope={id} field="main" /><Under field="main" about={its.HINTS.main[0]} /></div>}
        {fields.includes('check_command') && text('check_command')}
        {fields.includes('page_command') && <><h4>How its app is run</h4><Hint>Counts at once. After your yes to a lead's way of running it, ae goes by that yes and not by these.</Hint>{its.APP.map(text)}</>}
        <h4>For a walkthrough's pictures</h4>{text('page_data')}{text('page_listen')}
        <h4>Only for agents in a terminal</h4><Hint>No agent of this app goes by these.</Hint>
        <YesNo scope={id} field="install_dependencies" label="Install dependencies in each new worktree" about={yes?.about.setup ? <>This app gets its copies ready with <code>{yes.about.setup}</code>.</> : 'This app uses the command that you say yes to.'} />
        <YesNo scope={id} field="copy_env_files" label="Copy .env files into each new worktree" about="This app never does: they stay out of an agent's folder." />
        <YesNo scope={id} field="lead_may_merge_small_fixes" label="The lead may merge small fixes without asking you" off={stays || !at.has_gh}
          about={stays ? 'While its work stays here, you approve every merge.' : !at.has_gh ? 'The lead can\'t merge without gh.' : 'In this app it changes nothing: here ae merges what is reviewed and checked.'} />
      </>}
    </Part>
  );
}

/* ---- the form ---- */

const jump = (name, words) => <Link data-f={`jump${name}`} onClick={() => document.querySelector(`#at-${name}`)?.scrollIntoView({ block: 'start' })}>{words}</Link>;

const HealthLink = ({ id }) => (
  <Part><p><Link data-f="tohealth" onClick={() => { location.hash = health.address(id); }}>Health: tests, time and old folders ›</Link></p></Part>
);

/** Its work, where there is something to build on, and the folders its lead may read. */
function allowedIn(context, id, at) {
  const yes = its.onIn(id);
  return <>{(!at.why_not || yes) && <Work context={context} id={id} name={its.nameOf(id)} ask={its.leadOf(id, yes)} asked={Boolean(its.askedOf(id))} />}<Folders context={context} id={id} /></>;
}
const setUp = (context, id) => <Part title="How it's set up" id="at-setup">{howSetUp(context, id)}</Part>;

export function Project({ context, id }) {
  const at = its.told.get(id);
  if (!at) return <p className="muted">{its.ui.trouble || 'Looking at it.'}</p>;
  if (at.why_not) return <><p className="muted">{at.why_not}</p><HealthLink id={id} />{allowedIn(context, id, at)}{setUp(context, id)}</>;
  const stays = its.valueOf(id, 'stays') === 'yes', github = its.valueOf(id, 'tickets') === 'github', on = its.onIn(id)?.about;
  return (
    <>
      {at.answered === false && <div className="note-box"><p>These have no answers from you yet. What's here is a suggestion.</p>
        {!its.edits.has(id) && <Button data-f="asis" onClick={() => its.asIs(id)}>Use them as they are</Button>}</div>}
      {on && <div className="note-box"><p><b>Work is on here, and goes by what you said yes to: </b>{on.lands === 'laptop' ? 'it stays on this laptop' : 'it goes to GitHub'}, into {on.into}. Changing its work, main branch or check here doesn't change that. Only “stays on this laptop” counts at once: ae then pushes nothing.{on.lands === 'github' && ' Work agreed to go to GitHub is then not merged.'}</p></div>}
      <nav className="jump" aria-label="On this page">Go to{jump('work', 'Work')}{jump('setup', 'How it\'s set up')}{jump('more', 'More settings')}</nav>
      <Part>
        <Choose scope={id} field="stays" label="Its work" options={[['yes', 'stays on this laptop'], ['no', at.on_github ? 'goes to GitHub' : 'may be pushed', !at.may_leave]]} about={!at.may_leave && 'It has no copy anywhere else.'} />
        {at.gone && stays && <div className="set"><label><span className="label">{LABELS.main}{changed(id, 'main')}</span><MainSelect id={id} /></label>
          <Why scope={id} field="main" /><Hint><b>{`It was ${at.gone}, which isn't there any more. Choose where finished work goes.`}</b></Hint></div>}
        <Choose scope={id} field="tickets" label="Its tickets" options={[['files', 'files on this laptop', !at.has_gh && github], ['github', 'GitHub Issues', !at.has_gh]]}
          about={[!at.has_gh && 'GitHub Issues need gh, which isn\'t on this laptop or doesn\'t run.', 'Tickets it has now stay where they are. It counts at once.']} />
        {github && <Text context={context} scope={id} field="tickets_repo" label={LABELS.tickets_repo} />}
      </Part>
      <HealthLink id={id} />
      {allowedIn(context, id, at)}
      {setUp(context, id)}
      <More context={context} id={id} />
    </>
  );
}
