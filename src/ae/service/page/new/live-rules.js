// What Plan and backlog says. `live.js` draws it.

/** The tracker's types that are labels, by what they're called here. */
export const LABELS = { bug: 'bug', improvement: 'improvement', feature: 'new feature' };

export const plural = (n) => `${n} ticket${n === 1 ? '' : 's'}`;

/** The line under a build's name. None of them has started yet. */
export const status = (build, index) => `${index ? 'Next' : 'Not started'} · ${plural(build.tickets.length)}`;
