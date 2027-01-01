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

/** The builds that wait for the owner. A ready one counts only if it's the next to start. */
export const waiting = (builds, running) => builds.filter((b, index) =>
  b.look === 'question' || b.look === 'plan' || (b.look === 'failed' && !b.tries) || (b.look === 'ready' && !index && !running.length));

export const merged = (build) => `${build.tickets.filter((t) => t.state === 'merged').length} of ${build.tickets.length} merged`;

export const STATES = { merged: 'Merged', building: 'Building', waiting: 'Waiting' };
