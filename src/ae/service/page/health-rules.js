// What a project's health says, in words. Both pages say it the same way. No DOM here.

import { long } from './work-rules.js';

/** What's worth saying, as `ae.rules.health` found it: the part that's said strongly, and the rest. */
export const SAYS = {
  slower: (one, all, say = long) => [`The tests take longer: ${say(one.now)} now, and ${say(one.was)} before. `, one.busy ? 'Other tests ran on this laptop at the same time as most of the last five runs, so it may be that, and not these tests.' : 'That\'s the last five runs. ae can\'t tell why from what it keeps.'],
  limit: (one, all, say = long) => [`The tests take ${say(one.now)}, and you want ${say(all.limit)} at most. `, 'That\'s the middle of the last five runs.'],
  share: () => ['Tests take more time than building. ', 'That\'s so in all of the last 10 pieces of work together, and in most of them.'],
};
const ASKS = { slower: (one) => `they take ${long(one.now)} now, and took ${long(one.was)} before`, limit: (one, all) => `they take ${long(one.now)}, and I want ${long(all.limit)} at most`, share: () => 'they take more of the time than building does' };
export const ask = (all) => `Look into this project's tests: ${all.says.map((one) => ASKS[one.what](one, all)).join('. Also, ')}. Find out which are slow and why, and propose a ticket that makes them quicker, without checking less.`;

export const WRONG_LIMIT = 'Give it in whole seconds, such as 60. A day is the most.';
/** The seconds that were typed, or 0 if that's no limit ae takes. */
export const limitOf = (words) => (/^[1-9][0-9]{0,4}$/.test(words) && Number(words) <= 86400 ? Number(words) : 0);

/** "45 s", "24 min", "9 h 5 min": a piece of work can have waited all night. */
export const roughly = (secs) => { const mins = Math.round(secs / 60); return secs < 59.5 ? `${Math.round(secs)} s` : mins < 90 ? `${mins} min` : `${Math.floor(mins / 60)} h${mins % 60 ? ` ${mins % 60} min` : ''}`; };
/** Of a hundred, so that they add up to it: what's left after rounding down goes to those that lost most by that. */
export function hundredths(parts, whole) {
  const exact = parts.map((one) => one / whole * 100), found = exact.map(Math.floor), left = 100 - found.reduce((sum, one) => sum + one, 0);
  exact.map((one, i) => [one - found[i], i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(([, i]) => { found[i] += 1; });
  return found;
}
export const PARTS = [['building', 'Building'], ['reviews', 'Reviews'], ['tests', 'Tests'], ['owner', 'Waiting for you'], ['waiting', 'Other waiting'], ['rest', 'All else']];

/* ---- worktrees ---- */

export const big = (bytes) => { const mb = bytes / 1e6; return mb < 1 ? 'under 1 MB' : mb < 999.5 ? `${Math.round(mb)} MB` : `${(mb / 1000).toFixed(1)} GB`; };
/** For one row, or all of them. ae stops measuring after a while. */
export const sizeOf = (bytes, whole) => (whole ? big(bytes) : bytes < 1e6 ? 'too big to measure quickly' : `at least ${big(bytes)}`);
const DAY = 86400;
export function ago(secs, now = Date.now() / 1000) {
  const days = Math.floor(Math.max(0, now - secs) / DAY);
  return days < 2 ? (days ? 'yesterday' : 'today') : days < 14 ? `${days} days ago` : days < 60 ? `${Math.floor(days / 7)} weeks ago` : `${Math.floor(days / 30)} months ago`;
}
/** What it is, and what goes with it. */
export function about(one) {
  const branch = !one.branch_goes ? (one.branch ? ' Its branch stays.' : '') : one.origin_goes ? ' Its branch goes too, here and on GitHub.' : one.origin_stays ? ' Its branch here goes too. The one on GitHub stays.' : ' Its branch goes too.';
  const agents = one.agents ? ` ${one.agents === 1 ? 'An agent that\'s done is' : `${one.agents} agents that are done are`} still open there, and closed with it.` : '';
  return `${one.kind === 'merged' ? `Merged${one.pull ? `, with #${one.pull}` : ''}.` : 'Nothing in it yet.'}${branch}${agents}`;
}
/** When it last changed, how big it is, and its branch where the name doesn't say that. */
export const facts = (one) => `Last changed ${ago(one.changed)} · ${sizeOf(one.size, one.whole)}${one.branch && !one.name.endsWith(one.branch.replaceAll('/', '-')) ? ` · on ${one.branch}` : ''}`;
