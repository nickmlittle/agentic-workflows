// What Plan and backlog says. `live.js` draws it.

/** The tracker's types that are labels, by what they're called here. */
export const LABELS = { bug: 'bug', improvement: 'improvement', feature: 'new feature' };

export const plural = (n) => `${n} ticket${n === 1 ? '' : 's'}`;

export const duration = (min) => (min < 60 ? `${min} min` : `${Math.floor(min / 60)} h${min % 60 ? ` ${min % 60}` : ''}`);

const STATUS = { draft: 'Not reviewed', looking: 'Being reviewed', planning: 'Being planned', plan: 'Needs planning', question: '1 question' };

/** The line under the name of a build that hasn't started. `at` writes the time of day of a timestamp. */
export function status(build, index, at = String) {
  const failed = build.look === 'failed' && `Couldn't look${build.tries ? `, tries again ${at(build.tries * 1000)}` : ''}`;
  return [failed || STATUS[build.look] || (index ? 'Next' : 'Not started'), plural(build.tickets.length),
    build.look === 'ready' && `about ${duration(build.minutes)}`].filter(Boolean).join(' · ');
}

/** The line about a build: why it can't start, or what it delivers. */
export const reason = (b) => (b.look === 'failed' ? `${b.why} Your ticket is kept.` : b.why || b.outcome);

const needs = (look, tries) => look === 'question' || look === 'plan' || (look === 'failed' && !tries);

/** The builds that wait for the owner. A ready one counts only if it's the next to start. */
export const waiting = (builds, running) => [
  ...running.filter((b) => b.ask || b.gone?.length || needs(b.review?.look, b.review?.tries)),
  ...builds.filter((b, index) => !b.redesign && (needs(b.look, b.tries) || (b.look === 'ready' && !index && !running.length))),
];

/** What's asked when something was taken out that the outcome isn't met without. */
export function without(build) {
  const titles = build.gone.map((t) => `“${t.title}”`).join(' and ');
  const them = build.gone.length > 1 ? 'them' : 'it';
  return {
    asks: `Without ${titles}, is the outcome still right?`,
    agreed: `You agreed to: “${build.outcome}” That isn't met without ${them}. The rest carries on.`,
  };
}

/** What "Change the design" will do, by what stands in the builds that are built from it. */
export function redesign(builds) {
  const count = (state) => builds.flatMap((b) => b.tickets).filter((t) => state(t.state)).length;
  // A build that hasn't started has no states: none of it is begun.
  const waiting = count((s) => s === undefined || ['waiting', 'new', 'held'].includes(s)), going = count((s) => s === 'building');
  return [`${plural(waiting)} not started, in ${builds.length} build${builds.length === 1 ? '' : 's'}, wait until you sign off the new one.`,
    going ? `${plural(going)} being built ${going === 1 ? 'finishes' : 'finish'} on the old one.` : '', 'Merged work stays.'].filter(Boolean).join(' ');
}

/** The line under the name of a build that's running. */
export const running = (build) => [
  `${build.tickets.filter((t) => t.state === 'merged').length} of ${build.tickets.length} merged`,
  build.left ? `about ${duration(build.left)} left` : '', build.paused ? 'paused' : '',
].filter(Boolean).join(' · ');

const STATES = { building: 'Building', waiting: 'Waiting', held: 'Waits for your yes' };

/** What's said of a ticket in a running build. */
export function state(t, build) {
  if (t.state === 'merged') return t.tried === 'ok' ? 'Merged, looks right' : t.tried === 'no' ? 'Merged, a fix is lined up' : 'Merged';
  if (t.state === 'building' && t.paused) return 'Paused by you';
  if (t.state === 'building' && (t.held || t.review)) return t.held ? 'Stuck' : 'In review';
  if (t.state !== 'new') return STATES[t.state];
  return build.review?.look === 'looking' || build.review?.look === 'planning' ? 'Being reviewed' : 'Not reviewed yet';
}
