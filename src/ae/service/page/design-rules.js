// What the page makes of the sets of designs that ae keeps, and of the one word it takes from a design. It touches
// nothing: no page, no network and no clock.

import { fromDesign } from './rules.js';

const NUM = ['None', 'One', 'Two', 'Three'];
const num = (n) => NUM[n] || String(n); // there can be more from before
const WORDS = 300; // letters

/** Every version of this set, the first one first. */
export const versions = (sets, set) => [...sets].filter((one) => one.conversation === set.conversation && one.name === set.name && one.before === set.before).sort((a, b) => a.version - b.version);
export const newest = (sets, set) => versions(sets, set).at(-1);
export const designOf = (set, key) => set.designs.find((one) => one.key === key) || set.designs.find((one) => one.key === set.pick) || set.designs[0];
/** What one is called. A letter says nothing where there's only one. One from before may have nothing else. */
export const called = (set, one) => (set.designs.length < 2 ? one.name : one.name ? `${one.key}. ${one.name}` : `Design ${one.key}`);
export const idOf = (set, key) => `${set.id}/${key}`;

/** The work of the designer that's making the next version of this one, if one is. */
export const making = (tasks, set) => [...tasks].find((one) => one.conversation === set.conversation && one.title === set.name && isDesigner(one) && !OVER.includes(one.state));
const isDesigner = (task) => task.workflow.every((one) => one.role === 'designer'), OVER = ['done', 'dropped'];
/** Whether what a note says was dropped can still be picked up there. `set` is the newest version, if there's one. */
export function canPickUp(note, set, tasks) {
  if (note.set) return Boolean(set?.dropped);
  const its = [...tasks].find((one) => one.id === note.task), all = [...tasks].filter((one) => its && one.conversation === its.conversation && one.title === its.title && isDesigner(one));
  return Boolean(its) && note.version === (set?.version || 0) + 1 && !all.some((one) => one.made > its.made);
}
/** The open question that the lead asked about these, by what they're called. What's written beside them answers it. */
export const askedOf = (list, set) => list.findLast((one) => one.k === 'ask' && one.decision.state === 'open' && one.decision.kind === 'question' && !one.decision.replaces && one.decision.about?.designs === set.name);
/** What was said about these designs from beside them, since the last version came: the owner's last words there, and what the lead answered. */
export function talked(list, set, nameOf) {
  const mine = list.findLastIndex((one) => one.k === 'me' && one.looking && nameOf(one.looking.set) === set.name), came = list.findLastIndex((one) => one.k === 'designs' && nameOf(one.set) === set.name);
  if (mine < 0 || mine < came) return [];
  const after = list.slice(mine + 1), end = after.findIndex((one) => one.k === 'me');
  return [list[mine], ...(end < 0 ? after : after.slice(0, end)).filter((one) => ['lead', 'ask'].includes(one.k))];
}

/** The open questions whether to build a design of this idea, whichever version they're about. There can be one for each ticket. */
export const asksToBuild = (decisions, set, setOf) => [...decisions].filter((one) => { const its = one.state === 'open' && fromDesign(one); return its && its.name === set.name && setOf(its.set)?.conversation === set.conversation; });
/** The one that they came to look at, or else one about the design `at` which they are, or else the last one. */
export const askedToBuild = (asks, at) => asks.find((one) => one.id === at?.decision) || asks.findLast((one) => at && isThis(fromDesign(one), { id: at.set }, at.key)) || asks.at(-1) || null;
/** The work that's built from a design of this idea, the last one of them. `begun` says whether it's one that has begun, or one that nobody began yet. */
export const builtFrom = (tasks, set, setOf, begun) => [...tasks].findLast((one) => { const its = one.agreed.design; return its && one.state !== 'dropped' && begun === Boolean(one.base) && its.name === set.name && setOf(its.set)?.conversation === set.conversation; }) || null;
/** Whether it's exactly this one. */
export const isThis = (design, set, key) => Boolean(design) && design.set === set.id && design.key === key;
/** What the button says that tells the lead which one they want. It builds nothing. */
export const taking = (set, key, last) => `Take ${set.designs.length > 1 ? key : `version ${set.version}`}${set === last ? '' : set.designs.length > 1 ? ` of version ${set.version} after all` : ' after all'}`;

/** What a set comes down to: how many there are to try. `bad` is how many don't open. */
export function toTry(set, bad = 0) {
  const all = set.designs.length, good = all - bad;
  if (!bad) return all === 1 && set.version > 1 ? `Version ${set.version} to try` : `${num(all)} to try`;
  return good ? `${num(good)} to try, and ${num(bad).toLowerCase()} that ${bad === 1 ? 'doesn\'t' : 'don\'t'} open` : all === 1 ? 'It doesn\'t open' : 'None of them opens';
}
export function letters(set) {
  const keys = set.designs.map((one) => one.key);
  return keys.length > 1 ? `${keys.slice(0, -1).join(', ')} and ${keys.at(-1)}` : set.designs[0].name;
}

/** What a design says of itself: that it opened or that it failed, and nothing else. It can lie, so this only ever changes
    what's shown for that design. `from` is the origin that the browser gives, which is nobody's for a design. The others
    come from ae's own page around it, which passes only the first two on from a design: that it left, and that
    the browser stopped it on its way. */
export function wordOf(data, from) {
  if (from !== 'null' || !data || typeof data !== 'object' || !['opened', 'failed', 'left', 'stopped'].includes(data.ae)) return null;
  return { how: data.ae, words: data.ae === 'failed' && typeof data.words === 'string' ? plain(data.words) : '' };
}
/** One line of it, without what could turn the text around it. */
const plain = (text) => text.slice(0, WORDS * 4).replace(/[\p{C}\s]+/gu, ' ').trim().slice(0, WORDS);

/** How large a design is drawn, in a place of `w` by `tall`. A laptop's width is made smaller to fit. */
export function sizes(size, w, tall, column) {
  const phone = size === 'phone', wide = phone ? Math.min(390, Math.max(w, 340)) : Math.max(1000, w), by = Math.min(1, w / wide);
  const high = phone ? Math.min(800, tall) : column ? Math.min(tall, 720 * by) : tall;
  return { wide, by, width: Math.floor(wide * by), height: Math.floor(high), inside: Math.floor(high / by) };
}
