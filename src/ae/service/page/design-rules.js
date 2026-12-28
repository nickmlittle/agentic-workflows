// What the page makes of the sets of designs that ae keeps, and of the one word it takes from a design. It touches
// nothing: no page, no network and no clock.

export const NUM = ['None', 'One', 'Two', 'Three'];
const WORDS = 300; // letters

/** Every version of this set, the first one first. */
export const versions = (sets, set) => [...sets].filter((one) => one.conversation === set.conversation && one.name === set.name).sort((a, b) => a.version - b.version);
export const newest = (sets, set) => versions(sets, set).at(-1);
export const designOf = (set, key) => set.designs.find((one) => one.key === key) || set.designs.find((one) => one.key === set.pick) || set.designs[0];
/** What one is called. A letter says nothing where there's only one. */
export const called = (set, one) => (set.designs.length > 1 ? `${one.key}. ${one.name}` : one.name);
export const idOf = (set, key) => `${set.id}/${key}`;

/** What a set comes down to: how many there are to try. `bad` is how many don't open. With `still` their scripts are off,
    so they're only there to look at, and nobody knows whether they'd open. */
export function toTry(set, bad = 0, still = false) {
  const all = set.designs.length, good = all - bad, what = still ? 'to look at' : 'to try';
  if (!bad) return all === 1 && set.version > 1 ? `Version ${set.version} ${what}` : `${NUM[all]} ${what}`;
  return good ? `${NUM[good]} ${what}, and ${NUM[bad].toLowerCase()} that ${bad === 1 ? 'doesn\'t' : 'don\'t'} open` : all === 1 ? 'It doesn\'t open' : 'None of them opens';
}
export function letters(set) {
  const keys = set.designs.map((one) => one.key);
  return keys.length > 1 ? `${keys.slice(0, -1).join(', ')} and ${keys.at(-1)}` : set.designs[0].name;
}

/** What a design says of itself: that it opened or that it failed, and nothing else. It can lie, so this only ever changes
    what's shown for that design. `from` is the origin that the browser gives, which is nobody's for a design. The others
    come from ae's own page around it, which passes only the first two on from a design: that it's shown without its
    scripts, that it left, and that the browser stopped it on its way. */
export function wordOf(data, from) {
  if (from !== 'null' || !data || typeof data !== 'object' || !['opened', 'failed', 'shown', 'left', 'stopped'].includes(data.ae)) return null;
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
