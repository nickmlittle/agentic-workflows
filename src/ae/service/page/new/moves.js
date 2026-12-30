// What moves, and for how long. The page is drawn again whenever something changes, which makes new elements, so each
// is told how far along its movement is already: it goes on from there and never starts over. How it moves is in
// `look.css`, where nothing moves if the computer asks for less movement.

const TURN = 180, ARRIVES = 1600, ROUND = 1600; // ms: a chevron's turn, a highlight and one round of the working mark

/** Gives `el` the movement `cls`, `since` ms into it. None if that's null. */
export function moving(el, cls, since) {
  if (since === null) return el;
  el.classList.add(cls);
  el.style.animationDelay = `-${since}ms`;
  return el;
}

const seen = new Map(); // list -> its items, each with when it was added. 0 for one that was there at first

/** How long ago each item of a `list` was added, while its highlight lasts, and otherwise null. What's there the first
 *  time the list is told of isn't new, and nothing is new twice. */
export function arrivals(list, items, now = Date.now()) {
  const first = !seen.has(list), came = seen.get(list) || new Map();
  seen.set(list, came);
  for (const item of items) if (!came.has(item)) came.set(item, first ? 0 : now);
  return (item) => (now - came.get(item) < ARRIVES ? now - came.get(item) : null);
}

function drawing(box, d) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', `0 0 ${box} ${box}`); svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', d);
  svg.append(path);
  return svg;
}

/** Points down, and up while what it's on is open. `turned` is when that was pressed, to show it turning. */
export function chevron(open, turned = 0) {
  const svg = drawing(10, 'M2 3.5 5 6.5 8 3.5'), since = Date.now() - turned;
  svg.setAttribute('class', 'chev');
  return moving(svg, open ? 'opening' : 'shutting', since < TURN ? since : null);
}

/** The turning mark: an agent is at work. The words beside it say so to a screen reader. */
export function working() {
  const el = document.createElement('span');
  el.className = 'mark';
  el.append(drawing(12, 'M6 1a5 5 0 1 1-5 5'));
  return moving(el, 'work', Date.now() % ROUND);
}
