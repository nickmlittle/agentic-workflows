// What moves, and for how long. A drawing again keeps most elements and makes some anew, so each says when its movement
// began. The one that's new is told how far along that is: it goes on from there and never starts over. One that stayed
// is left alone, as telling it again would make it jump. How it moves is in `look.css`, where nothing moves if the
// computer asks for less movement.

const ARRIVES = 1600, ROUND = 1600; // ms: a highlight and one round of the working mark (`kit.js`)
const NOW_AND_THEN = 50; // ms: two drawings a moment apart can work out the same beginning this far apart

/** Gives `el` the movement `cls`, `since` ms into it. None if that's null. */
export function moving(el, cls, since) {
  if (since === null) return el;
  el.classList.add(cls);
  el.setAttribute('data-since', Date.now() - since);
  return el;
}

const told = new WeakMap(); // element on screen -> when the movement it was told of began

globalThis.document?.addEventListener('redraw:done', (e) => {
  for (const el of e.target.querySelectorAll('[data-since]')) {
    const began = Number(el.getAttribute('data-since'));
    if (Math.abs(told.get(el) - began) < NOW_AND_THEN) continue;
    told.set(el, began);
    // 0 is for what goes round for good: all of those go round together.
    el.style.animationDelay = `-${began ? Date.now() - began : Date.now() % ROUND}ms`;
  }
});

const seen = new Map(); // list -> its items, each with when it was added. 0 for one that was there at first

/** What a `list` has as the page gets its data. None of that is new. */
export function there(list, items) {
  if (!seen.has(list)) seen.set(list, new Map(items.map((item) => [item, 0])));
}

/** How long ago each item of a `list` was added, while its highlight lasts, and otherwise null. What's there the first
 *  time the list is told of isn't new, unless the list itself is `made` since the data came. Nothing is new twice. */
export function arrivals(list, items, now = Date.now(), made = false) {
  const first = !made && !seen.has(list), came = seen.get(list) || new Map();
  seen.set(list, came);
  for (const item of items) if (!came.has(item)) came.set(item, first ? 0 : now);
  return (item) => (now - came.get(item) < ARRIVES ? now - came.get(item) : null);
}

const brought = new Set(); // the new rows that have been brought into sight

/** Scrolls `box` to the last new row in it, if that's below what shows. Only once: it's done when the row is there, so
 *  that drawing again, which stops a scroll on its way, doesn't leave it half done. `calm` is for no movement. */
export function bring(box, calm) {
  const row = [...box.querySelectorAll('li.just[data-row]')].at(-1);
  // None of it shows while the pane is shut on a phone, or in what's folded.
  if (!row || brought.has(row.dataset.row) || !row.getClientRects().length || row.closest('details:not([open])')) return;
  const under = row.getBoundingClientRect().bottom + 14 - box.getBoundingClientRect().bottom;
  if (under > 0) box.scrollTo({ top: box.scrollTop + under, behavior: calm ? 'auto' : 'smooth' });
  if (under <= 0 || calm) brought.add(row.dataset.row);
}
