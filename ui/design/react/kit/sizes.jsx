// The standard sizes of what stands beside or over a talk, and of what is opened beside a list: laptop only. A layout
// given a `kind` owns them: the two arrows, the edge that drags and snaps, its keys, and remembering each kind's size.
import { createContext, useContext, useLayoutEffect, useRef, useState } from 'react';
import { flushSync } from 'react-dom';
import { Icon } from './marks.jsx';

const NAMES = { contracted: 'Contracted', standard: 'Standard', expanded: 'Expanded', narrow: 'Narrow', half: 'Half', full: 'Full' };
const USUAL = { build: 'standard', plan: 'narrow', ticket: 'half', writeup: 'half' };
const ARROWS = { left: 'M15 6l-6 6 6 6', right: 'M9 6l6 6-6 6', up: 'M6 15l6-6 6 6', down: 'M6 9l6 6 6-6' };
/* Half is offered from this wide: below it, it would be much the same as Narrow. */
const HALF_FROM = 1100;

export const Sizes = createContext(null);

const kept = new Map(); /* for a browser that won't keep them */
const recall = (kind) => {
  try { return kept.get(kind) || localStorage.getItem(`design-size:${kind}`); } catch { return kept.get(kind); }
};
const keep = (kind, size) => {
  kept.set(kind, size);
  try { localStorage.setItem(`design-size:${kind}`, size); } catch {}
};

/* What `kind` has to say of the screen `own` is in. Without a kind there are no sizes, and `phone` still holds.
   `ownUsual` is the size a kind that isn't listed above starts at and returns to. */
export function useSizes(kind, own, ownUsual) {
  const [room, setRoom] = useState(() => ({ width: window.innerWidth, zone: 0, below: 0 }));
  const [drag, setDrag] = useState(null);
  const [, again] = useState(0);
  const below = useRef(0), dragging = useRef(null);

  const measure = () => {
    const el = own.current, app = el?.closest('.app');
    if (!app) return;
    const zone = el.querySelector('.zone'), under = zone?.querySelector(':scope > .below');
    if (under?.offsetHeight) below.current = under.offsetHeight;
    const now = { width: app.clientWidth, zone: zone?.clientHeight || 0, below: below.current };
    setRoom((had) => (had.width === now.width && had.zone === now.zone && had.below === now.below ? had : now));
  };
  useLayoutEffect(measure);
  useLayoutEffect(() => {
    const app = own.current?.closest('.app');
    if (!app) return undefined;
    /* The next frame: drawing inside the observer's own call would set it off again. */
    let due = 0;
    const sized = new ResizeObserver(() => { cancelAnimationFrame(due); due = requestAnimationFrame(() => draw(measure)); });
    sized.observe(app);
    return () => { cancelAnimationFrame(due); sized.disconnect(); };
  }, []);
  /* A drag under way ends with its screen. */
  useLayoutEffect(() => () => { if (dragging.current) { dragging.current(); setDrag(null); } }, [kind]);

  /* Draws, keeping the reader's place. */
  function draw(change) {
    const app = own.current?.closest('.app');
    if (app && globalThis.redraw) globalThis.redraw.around(app, () => flushSync(change));
    else flushSync(change);
  }

  const phone = room.width < 900, active = Boolean(kind) && !phone, build = kind === 'build';
  const ladder = build ? ['contracted', 'standard', 'expanded'] : room.width >= HALF_FROM ? ['narrow', 'half', 'full'] : ['narrow', 'full'];
  const fit = (size) => (ladder.includes(size) ? size : ladder[0]);
  const usual = USUAL[kind] || ownUsual;
  const size = active ? drag?.size || fit(recall(kind) || usual) : null;

  /* How high or wide a size is, for where a drag can land. */
  const extent = (name) => {
    if (build) return name === 'contracted' ? 45 : name === 'standard' ? Math.max(264, Math.round(room.zone / 2)) : room.zone - room.below;
    const content = room.width - (own.current.querySelector('.side')?.offsetWidth || 0);
    return name === 'narrow' ? (room.width < 1200 ? 300 : 372) : name === 'half' ? Math.round(content / 2) : content;
  };

  /* What moves when a size does: it takes a moment, so that you can follow it. */
  /* In a list layout the sized element is the frame itself. */
  const part = (selector) => (own.current.matches(selector) ? own.current : own.current.querySelector(selector));
  const moving = () => part(build ? '.buildpart' : '.sized');
  const shape = (el) => (build ? { height: `${el.offsetHeight}px`, flex: 'none' } : { gridTemplateColumns: getComputedStyle(el).gridTemplateColumns });
  const glide = (change) => {
    const el = moving(), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const from = el && !still && shape(el);
    draw(change);
    if (!from) return;
    const css = getComputedStyle(el);
    el.animate([from, shape(el)], { duration: parseFloat(css.getPropertyValue('--t-regular')) || 0, easing: css.getPropertyValue('--ease-sheet').trim() || 'ease' });
  };
  const set = (name) => {
    if (!ladder.includes(name) || name === size) return;
    glide(() => { keep(kind, name); again((n) => n + 1); });
  };

  /* The edge follows the pointer, what is in the part turns to the nearest size, and letting go lands on it. */
  const start = (e) => {
    if (e.button || dragging.current) return;
    e.preventDefault();
    e.currentTarget.focus({ preventScroll: true });
    const box = part(build ? '.zone' : '.sized').getBoundingClientRect();
    const down = { x: e.clientX, y: e.clientY };
    let last = null;
    const move = (at) => {
      if (!last && Math.abs(at.clientX - down.x) + Math.abs(at.clientY - down.y) < 3) return;
      const raw = build ? at.clientY - box.top : box.right - at.clientX;
      const px = Math.round(Math.min(Math.max(raw, extent(ladder[0])), extent(ladder.at(-1))));
      const near = ladder.reduce((a, b) => (Math.abs(extent(b) - px) < Math.abs(extent(a) - px) ? b : a));
      last = { px, size: near };
      draw(() => setDrag(last));
    };
    const stop = () => {
      removeEventListener('pointermove', move);
      removeEventListener('pointerup', up);
      removeEventListener('pointercancel', cancel);
      removeEventListener('keydown', escape, true);
      dragging.current = null;
    };
    const up = () => {
      stop();
      if (last) glide(() => { keep(kind, last.size); setDrag(null); });
    };
    const cancel = () => { stop(); if (last) glide(() => setDrag(null)); };
    const escape = (at) => { if (at.key === 'Escape') { at.preventDefault(); cancel(); } };
    addEventListener('pointermove', move);
    addEventListener('pointerup', up);
    addEventListener('pointercancel', cancel);
    addEventListener('keydown', escape, true);
    dragging.current = stop;
  };

  return {
    active, phone, build, size, ladder, drag, extent, set, start,
    usual: () => set(fit(usual)),
    step: (by) => set(ladder[ladder.indexOf(size) + by]),
    /* Where a build is low, a question takes one line in Standard. */
    short: build && size === 'standard' && room.zone > 0 && room.zone / 2 < 390,
    /* One down from the biggest, where the talk or the list is seen again. */
    show: () => set(ladder.at(-2)),
    talk: () => {
      if (size === ladder.at(-1) && (build || size === 'full')) set(ladder.at(-2));
      own.current.querySelector('.composer textarea')?.focus();
    },
  };
}

/** Smaller, the size's name, bigger. An arrow points where the edge will move. */
export function Sizer() {
  const { size, ladder, build, step } = useContext(Sizes);
  const at = ladder.indexOf(size);
  const arrow = (by, way) => {
    const to = ladder[at + by];
    const words = to ? `${by > 0 ? 'Expand' : 'Contract'} to ${NAMES[to]}` : `Already the ${by > 0 ? 'biggest' : 'smallest'}`;
    return (
      <button type="button" className="icon-btn" data-f={by > 0 ? 'bigger' : 'smaller'} aria-disabled={!to} aria-label={words} title={to ? words : undefined} onClick={() => step(by)}>
        <Icon><path d={ARROWS[way]} /></Icon>
      </button>
    );
  };
  const less = arrow(-1, build ? 'up' : 'right'), more = arrow(1, build ? 'down' : 'left');
  return (
    <span className="sizer" role="group" aria-label="Size">
      {build ? less : more}<span data-f="size-name" aria-live="polite">{NAMES[size]}</span>{build ? more : less}
    </span>
  );
}

/** The edge between the two parts, to drag. */
export function Grab() {
  const { size, build, start, step, set, ladder, usual } = useContext(Sizes);
  const keys = (e) => {
    const more = build ? 'ArrowDown' : 'ArrowLeft', less = build ? 'ArrowUp' : 'ArrowRight';
    if (e.key === more) step(1); else if (e.key === less) step(-1);
    else if (e.key === 'Home') set(ladder[0]); else if (e.key === 'End') set(ladder.at(-1)); else return;
    e.preventDefault();
  };
  return (
    <div className={`grab ${build ? 'y' : 'x'}`} data-f="grab" role="separator" tabIndex={0} aria-orientation={build ? 'horizontal' : 'vertical'}
      aria-label={`Size: ${NAMES[size]}. Arrow keys change it.`} title="Drag to resize. Double-click for the usual size." onPointerDown={start} onKeyDown={keys} onDoubleClick={usual} />
  );
}

/* While dragging: the places it can land, each named. */
export function Stops({ sizes }) {
  const { drag, ladder, extent, build, size } = sizes;
  if (!drag) return null;
  return (
    <div className="stops" aria-hidden="true">
      {ladder.map((name) => {
        const px = extent(name);
        const words = !build ? `${NAMES[name]} · ${px}` : name === 'standard' ? 'Standard · half' : name === 'contracted' ? `Contracted · ${px}` : 'Expanded · all but the box';
        return <div key={name} className={`stop ${build ? 'y' : 'x'}${name === size ? ' near' : ''}`} style={build ? { top: px } : { left: `calc(100% - ${px}px)` }}><span>{words}</span></div>;
      })}
    </div>
  );
}
