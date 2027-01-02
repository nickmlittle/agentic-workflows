// The two layouts: a list with what you open beside it, and a talk with a pane beside it. The app says what is open and
// which of the two a phone shows; these draw it with the shared class names and keep the reader's place and keyboard.
// Don't load frames.js on them.
import { useLayoutEffect, useRef } from 'react';
import { useKept } from './kept.js';
import { Sizes, Stops, useSizes } from './sizes.jsx';
import { Notice } from './notice.js';
import { names } from './names.js';

const narrow = (el) => el.closest('.app')?.clientWidth < 900;

/* Is there while something is opened beside the list, and comes before it, so that it goes while the pane is still
   there. It moves the keyboard there and back, and on a phone moves the screen in and, as a copy that does nothing, out. */
function Opening() {
  const own = useRef(null);
  useLayoutEffect(() => {
    const at = own.current.parentElement, pane = at.querySelector(':scope > .pane'), from = document.activeElement;
    const moves = narrow(at) ? 'pushes-in' : 'slides-in';
    pane.classList.add(moves);
    const came = () => pane.classList.remove(moves);
    pane.addEventListener('animationend', came);
    if (narrow(at)) pane.querySelector('.back')?.focus({ preventScroll: true });
    return () => {
      pane.removeEventListener('animationend', came);
      const here = at.querySelector(':scope > .pane'), held = here?.contains(document.activeElement);
      /* The row that is open now, which may not be the one it began with. Read before it's drawn as shut. */
      const row = at.querySelector(':scope > .screen > .scroll [aria-current="true"]') || from;
      if (here && at.isConnected && narrow(at) && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
        const ghost = here.cloneNode(true);
        ghost.classList.remove('pushes-in');
        ghost.classList.add('pops-out');
        ghost.setAttribute('aria-hidden', 'true');
        ghost.inert = true;
        ghost.addEventListener('animationend', (e) => { if (e.target === ghost) ghost.remove(); });
        queueMicrotask(() => {
          at.append(ghost);
          ghost.querySelector('.read').scrollTop = here.querySelector('.read').scrollTop;
        });
      }
      /* Once the screen under it can be seen again. */
      if (held) queueMicrotask(() => { if (row?.isConnected && row !== document.body) row.focus({ preventScroll: true }); });
    };
  }, []);
  return <span ref={own} hidden />;
}

/* What the app draws by size is a function, given `{ size, short, talk }`: on a phone `size` is null. */
const drawn = (what, view) => (typeof what === 'function' ? what(view) : what);
const viewOf = (sizes) => ({ size: sizes.size, short: sizes.short, talk: sizes.talk });
const dragged = (drag) => (drag ? { '--drag': `${drag.px}px` } : undefined);

/**
 * A list, with what you open beside it. `name` tells this screen from the app's others. `head` goes in the line across
 * the top, `banner` under it, `children` scroll, `foot` stands at the foot (a SelectionBar or a save bar), `opened` is
 * a Pane or nothing. `side` is a Sidebar, which a phone leaves out: its `bar` and a talk's `onBack` get it about. `bar` is a TabBar and its Fab. `cover` is
 * a Cover or nothing. With `kind` ("ticket") what is opened has sizes, and `opened` may be a function of them; `usual`
 * ("half") is the size a kind of your own starts at.
 */
export function ListLayout({ name, side, head, banner, children, foot, opened, bar, cover, scrollClass, kind, usual }) {
  const kept = useKept(name), own = useRef(null);
  const sizes = useSizes(kind, own, usual);
  const beside = drawn(opened, viewOf(sizes));
  const sized = Boolean(beside) && sizes.active;
  return (
    <>
      <div ref={own} className={names('frame', beside && 'opened', sized && `sized size-${sizes.size}`, sizes.drag && 'dragging')} style={dragged(sizes.drag)} inert={Boolean(cover)}>
        {side}
        <section className={names('screen', bar && 'with-bar')}>
          <header className="head">{head}</header>
          {banner}
          <div key={name} ref={kept} className={names('scroll', scrollClass)}>{children}</div>
          {foot}
        </section>
        {beside && <Opening />}
        <Notice.Provider value={banner || null}><Sizes.Provider value={sized ? sizes : null}>{beside}</Sizes.Provider></Notice.Provider>
        {sized && <Stops sizes={sizes} />}
        {bar}
      </div>
      {cover}
    </>
  );
}

const SIZES = { narrow: 'narrow-pane', wide: 'wide' };

/**
 * A talk, with a pane beside it. `name` tells this talk from others. In the header stand `title`, where it's `from`,
 * the chats' `tabs` and `actions`; `onBack` is a phone's way back. Under it: `banner` and `top` (a Steps bar, a note,
 * counts). `children` are the talk and `below` is what stands under it (a Composer, a question). `pane` is a Pane or
 * nothing, and `size` 'narrow' (a plan), 'half' (a write-up) or 'wide' (the whole width, with the talk below).
 * On a phone one of talk and pane shows: `onPane` says which, and `onTurn(onPane)` with `paneNames` draws the two
 * tabs that pick. `answering` is a long question in the pane. `cover` is a Cover or nothing.
 *
 * A talk starts at its end, or with `start` 'top' at its top; a place that was scrolled to is kept either way.
 *
 * With `kind` the sizes are the layout's, and `size` isn't used: 'plan' or 'writeup' for a pane beside the talk, and
 * 'build' for a BuildPane over it. `pane` and `below` may then be functions of the size, and `usual` is as on a ListLayout.
 */
export function TalkLayout({ name, side, title, from, tabs, actions, onBack, banner, top, children, below, pane, size = 'narrow', onPane, onTurn, paneNames, answering, cover, kind, usual, start = 'end' }) {
  const kept = useKept(`talk:${name}`, start !== 'top'), own = useRef(null);
  const sizes = useSizes(kind, own, usual);
  const view = viewOf(sizes), beside = drawn(pane, view);
  const sized = Boolean(beside) && sizes.active, over = sized && sizes.build;
  const talk = <div key={name} ref={kept} className="talk"><div className="column">{children}</div></div>;
  const under = <div className="below"><Sizes.Provider value={sized ? sizes : null}>{drawn(below, view)}</Sizes.Provider></div>;
  const part = <Sizes.Provider value={sized ? sizes : null}>{beside}</Sizes.Provider>;
  /* A build is over its talk on a laptop, and on a phone one of the two, as any pane is. */
  const shape = over ? `build size-${sizes.size}`
    : names(beside && 'with-pane', beside && (sized ? `sized size-${sizes.size}` : SIZES[sizes.build ? 'wide' : size]), beside && onPane && 'on-pane', beside && answering && 'answering');
  return (
    <>
      <div ref={own} className="frame" inert={Boolean(cover)}>
        {side}
        <section className={names('chat', shape, sizes.drag && 'dragging')} style={dragged(sizes.drag)}>
          <header className="head tight stacks">
            <div className="head-row">
              {onBack && <button type="button" className="back" aria-label="Back" onClick={onBack}>‹</button>}
              <h1>{title}</h1>
            </div>
            {(from || tabs || actions) && (
              <div className="head-row">
                {from && <span className="aside">{from}</span>}
                <span className="spacer" />
                <span className="end-of-row">{tabs}{actions}</span>
              </div>
            )}
          </header>
          <div className="chat-top">
            {banner}
            {top}
            {beside && paneNames && (
              <div className="tabs narrow-only" role="group" aria-label="Show">
                {paneNames.map((words, i) => <button key={i} type="button" aria-pressed={Boolean(onPane) === Boolean(i)} onClick={() => onTurn(Boolean(i))}>{words}</button>)}
              </div>
            )}
          </div>
          {over ? <div className="zone"><Stops sizes={sizes} />{part}{talk}{under}</div> : <>{talk}{under}{part}{sized && <Stops sizes={sizes} />}</>}
        </section>
      </div>
      {cover}
    </>
  );
}
