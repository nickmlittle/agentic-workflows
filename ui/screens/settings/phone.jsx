// Settings, then Phone: Tailscale, the code a phone is paired with, and the phones that are.

import { when } from 'ae:kit';
import * as its from 'ae:phone-settings';
import { Button } from '../../design/react/index.js';

const press = (context, f, name, variant, words, given) => (
  <Button variant={variant} data-f={f} disabled={Boolean(its.ui.busy) || context.down} onClick={() => its.press(name, given)}>{words}</Button>
);
const muted = (words) => <p className="muted">{words}</p>;

/** What's wrong: its first sentence as the heading, and what to do about it, which comes last, on a line of its own. */
function trouble(words) {
  const [first, ...rest] = words.split(/(?<=\.) +/);
  const todo = rest.length > 1 && rest.pop();
  return <><p className="trouble" role="alert"><b>{first}</b>{rest.length > 0 && ` ${rest.join(' ')}`}</p>{todo && <p>{todo}</p>}</>;
}

function Setup({ context }) {
  const { said, busy, failed } = its.ui, problem = failed || said.problem;
  const go = (words) => press(context, 'phonesetup', 'phone_setup', 'go', busy === 'phone_setup' ? 'Setting up…' : words);
  if (problem) return <>{trouble(problem)}{go('Try again')}</>;
  return (
    <>
      <p>Your phone can reach ae over Tailscale, which only your own devices are on. It isn't set up yet.</p>
      <p>This runs, once:</p>
      <pre>{said.command}</pre>
      {muted('It\'s never opened to the internet: ae doesn\'t use Funnel.')}
      {go('Set it up')}
    </>
  );
}

/** The QR code, black on white in either mode, as a camera needs it. */
function Squares({ rows }) {
  const side = rows.length + 8; // with the quiet border a reader goes by
  const d = rows.flatMap((row, y) => [...row].map((one, x) => (one === '1' ? `M${x} ${y}h1v1h-1z` : ''))).join('');
  return (
    <svg className="qr" viewBox={`-4 -4 ${side} ${side}`} role="img" aria-label="A code for the phone's camera" shapeRendering="crispEdges">
      <rect x="-4" y="-4" width={side} height={side} fill="#fff" />
      <path fill="#000" d={d} />
    </svg>
  );
}

function Code({ context }) {
  const { code, address } = its.ui.said;
  return (
    <>
      <p>Scan this with the phone's camera.</p>
      <Squares rows={code.qr} />
      <p className="muted">Or open <b>{address}</b> on your phone and type</p>
      <p className="codebig">{code.code}</p>
      {muted('It works once, for 5 minutes.')}
      {press(context, 'phonecancel', 'phone_cancel', 'quiet', 'Cancel')}
    </>
  );
}

const today = (at) => new Date(at).toDateString() === new Date().toDateString();
const paired = (at) => (today(at) ? 'Paired today.' : `Paired ${new Date(at).toLocaleDateString('en-GB', { day: 'numeric', month: 'long' })}.`);

function phones(context) {
  const all = its.ui.said.phones;
  return all.length > 0 && <ul className="holdings">{all.map((one) => (
    <li key={one.id}>
      <span><b>{one.name}</b> <span className="muted">{paired(one.paired)} {one.here ? 'Here now.' : `Last here at ${when(one.seen)}.`}</span></span>
      {press(context, `phoneremove${one.id}`, 'phone_remove', undefined, 'Remove', { id: one.id })}
    </li>
  ))}</ul>;
}

function Ready({ context }) {
  const { said, failed, removed } = its.ui, some = said.phones.length > 0;
  const pair = (variant, words) => press(context, 'phonepair', 'phone_pair', variant, words);
  if (said.ran_out) return <>{phones(context)}{failed && trouble(failed)}<p>That code wasn't used in 5 minutes, so it no longer works.</p>{pair('go', 'Show a new code')}</>;
  return (
    <>
      {phones(context) || <p>{removed ? 'The phone was removed. It shows nothing of your work any more.' : 'No phone is paired.'}</p>}
      {failed && trouble(failed)}
      {pair(some ? undefined : 'go', some ? 'Pair another phone' : 'Pair a phone')}
      {muted('A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here.')}
      {muted('Your Mac does the work, so it has to be awake.')}
    </>
  );
}

export function Phone({ context }) {
  const { said } = its.ui;
  if (!said) return <div className="lp-phone">{muted('Looking at Tailscale.')}</div>;
  return <div className="lp-phone">{said.code ? <Code context={context} /> : said.ready ? <Ready context={context} /> : <><Setup context={context} />{phones(context)}</>}</div>;
}
