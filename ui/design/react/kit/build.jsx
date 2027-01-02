// A build over its talk: what it shows at each size, and what stands over the message box.
import { useContext, useLayoutEffect, useRef, useState } from 'react';
import { Pane } from './pane.jsx';
import { Grab, Sizer, Sizes } from './sizes.jsx';
import { names } from './names.js';

const BELOW = '.below .btn.needs'; /* the yes that's waited for, in the card over the box */

/**
 * What a TalkLayout of `kind="build"` has as its pane. `counts` are `{ n, label, bad }` and `time` says how long, both
 * shown when it's contracted; `waits` is `{ count, words, answer }` while something waits on you, and otherwise `calm`
 * is said. `children` are the tickets. On a phone it is a plain Pane, with `foot`.
 */
export function BuildPane({ title = 'Build', aside, time, actions, counts, waits, calm = 'Nothing needs you', foot, children }) {
  const sizes = useContext(Sizes);
  const own = useRef(null);
  const [away, setAway] = useState(false);
  const strip = sizes?.size === 'contracted';

  /* A question is said once: the strip says it only while the card below is out of sight. */
  useLayoutEffect(() => {
    const below = own.current?.parentElement.querySelector(':scope > .below');
    if (!strip || !waits || !below) { setAway(false); return undefined; }
    let seen, watched;
    const watch = () => {
      const yes = own.current.parentElement.querySelector(BELOW);
      if (yes === watched) return;
      watched = yes;
      seen?.disconnect();
      if (!yes) { setAway(true); return; }
      seen = new IntersectionObserver((all) => setAway(all.at(-1).intersectionRatio < 0.9), { threshold: [0, 0.9, 1] });
      seen.observe(yes);
    };
    const filled = new MutationObserver(watch);
    filled.observe(below, { childList: true, subtree: true });
    watch();
    return () => { filled.disconnect(); seen?.disconnect(); };
  }, [strip, Boolean(waits)]);

  if (!sizes) return <Pane title={title} aside={aside} actions={actions} foot={foot}>{children}</Pane>;

  const answer = () => {
    const yes = own.current.parentElement.querySelector(BELOW);
    yes?.scrollIntoView({ block: 'nearest' });
    yes?.focus();
  };
  const dot = <span className="dot" aria-hidden="true" />;
  return (
    <div ref={own} className={names('buildpart', away && 'q-away')}>
      <header className="head">
        <h2 className="title">{title}</h2>
        {strip ? (
          <>
            <span className="counts-line">{counts?.map((one) => <span key={one.label} className={one.bad ? 'bad' : undefined}><b>{one.n}</b> {one.label}</span>)}</span>
            {time && <span className="aside time">{time}</span>}
            {waits ? (
              <>
                <button type="button" className="waits-count" onClick={answer}>{dot}<span><b>{waits.count ?? 1}</b> waits for you</span></button>
                <span className="waits">{dot}<p>{waits.words}</p><button type="button" className="btn needs" onClick={answer}>{waits.answer || 'Answer'}</button></span>
              </>
            ) : <span className="waits calm"><p>{calm}</p></span>}
          </>
        ) : (
          <>
            {aside && <span className="aside">{aside}</span>}
            <span className="spacer" />
            {actions}
          </>
        )}
        <Sizer />
      </header>
      {!strip && <div key={sizes.size} className={names('body', sizes.size === 'expanded' && 'rich')}>{children}</div>}
      <Grab />
    </div>
  );
}

/** A question in one line over the box, still answerable: `children` are its answers. */
export function AskLine({ title, rec, children }) {
  return (
    <div className="ask-line">
      <span className="dot" role="img" aria-label="waits for you" />
      <p>{title}{rec && <small>Recommended: {rec}</small>}</p>
      {children}
    </div>
  );
}

/** The last thing said, where the talk is put away. Pressing it brings the talk back. */
export function LastLine({ who, children }) {
  const sizes = useContext(Sizes);
  return (
    <button type="button" className="last" onClick={sizes?.show}>
      <b>{who}</b><span>{children}</span><em>Show the talk</em>
    </button>
  );
}
