import { names } from './names.js';

/** A group of rows. With `acts` or `words` its header has the buttons for it and a few quiet words beside its name. */
export function Group({ title, words, acts, children }) {
  return (
    <section className="group">
      {acts || words
        ? <div className="section-head"><h2>{title}{words && <span>{words}</span>}</h2>{acts && <div className="acts">{acts}</div>}</div>
        : title && <h2>{title}</h2>}
      <ul>{children}</ul>
    </section>
  );
}

/** A one-line row: a `mark`, its `name`, `why` it's there and a number such as "20 min".
 *  With `onPick` it has a tick; `grip` draws the drag grip (dragging is the app's); `end` is what stands after the
 *  row, such as its menu; `inside` is what it holds, opened under it. Other props go to the row's button. */
export function Row({ id, name, why, mark, num, tone, picked, onPick, pickLabel, grip, current, onOpen, end, inside, className, ...more }) {
  return (
    <>
      <li className={names('line-item', className)} data-row={id}>
        {onPick && <label className="tick"><input type="checkbox" checked={Boolean(picked)} aria-label={pickLabel || `Pick ${name}`} onChange={(e) => onPick(e.target.checked)} /></label>}
        {grip && <span className="grip" aria-hidden="true" />}
        <button type="button" className="line" data-f={id === undefined ? undefined : `row:${id}`} aria-current={current ? 'true' : undefined} onClick={onOpen} {...more}>
          <span className="mark">{mark}</span>
          <span className="name">{name}</span>
          <span className={names('why', tone)}>{why}</span>
          {num && <span className="num">{num}</span>}
        </button>
        {end}
      </li>
      {inside && <li className="inside">{inside}</li>}
    </>
  );
}
