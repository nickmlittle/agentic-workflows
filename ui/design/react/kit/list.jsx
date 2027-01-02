import { Chevron } from './marks.jsx';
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
 *  row, such as its menu; `inside` is what it holds, opened under it. With `href` the row is a link that looks the same,
 *  and `onOpen` is its click. Other props go to the row's button or link. */
export function Row({ id, name, why, mark, num, tone, picked, onPick, pickLabel, grip, current, onOpen, end, inside, className, href, ...more }) {
  const link = href !== undefined && href !== null;
  const Line = link ? 'a' : 'button';
  return (
    <>
      <li className={names('line-item', className)} data-row={id}>
        {onPick && <label className="tick"><input type="checkbox" checked={Boolean(picked)} aria-label={pickLabel || `Pick ${name}`} onChange={(e) => onPick(e.target.checked)} /></label>}
        {grip && <span className="grip" aria-hidden="true" />}
        <Line type={link ? undefined : 'button'} href={link ? href : undefined} className="line" data-f={id === undefined ? undefined : `row:${id}`} aria-current={current ? 'true' : undefined} onClick={onOpen} {...more}>
          <span className="mark">{mark}</span>
          <span className="name">{name}</span>
          <span className={names('why', tone)}>{why}</span>
          {num && <span className="num">{num}</span>}
        </Line>
        {end}
      </li>
      {inside && <li className="inside">{inside}</li>}
    </>
  );
}

/**
 * How far a row's parts have got, at its end (a Row's `end`): a bar and "3/8". With `onOpen` it's a button that opens
 * what it counts: `open` says whether that shows, and `label` names the button. Without a `total` there's no bar, and
 * without `onOpen` too it only holds the place, so that rows stay in line. Other props go to the button.
 */
export function CountEnd({ done, total, label, open, onOpen, ...more }) {
  if (!total && !onOpen) return <span className="count-end gap" aria-hidden="true" />;
  const inside = (
    <>
      {total > 0 && <span className="meter short" aria-hidden="true"><i style={{ width: `${(done / total) * 100}%` }} /></span>}
      <span className="n">{total > 0 && `${done}/${total}`}</span>
      {onOpen && <Chevron />}
    </>
  );
  if (!onOpen) return <span className="count-end">{inside}</span>;
  return (
    <button type="button" className="count-end" aria-expanded={Boolean(open)} aria-label={total > 0 ? `${label}, ${done} of ${total}` : label} onClick={onOpen} {...more}>
      {inside}
    </button>
  );
}

/** A row's `why` for which words were typed and not sent: the words, then "· draft". Where the words don't fit on
 *  their line, they're cut short and the tag stays. */
export const Draft = ({ children }) => <span className="drafted"><span>{children}</span><span className="muted"> · draft</span></span>;
