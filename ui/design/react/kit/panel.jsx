import { names } from './names.js';

/** Something asked again, or a short form, in its own frame where it's asked. With `onSubmit` it's a form. */
export function Confirm({ label, onSubmit, children }) {
  const Tag = onSubmit ? 'form' : 'div';
  return <Tag className="confirm" role="group" aria-label={label} onSubmit={onSubmit && ((e) => { e.preventDefault(); onSubmit(e); })}>{children}</Tag>;
}

/** Across the top of what it's about: what's wrong, what happens, and with `action` what you can do. */
export function Banner({ action, children }) {
  return <div className="banner" role="status"><p>{children}</p>{action}</div>;
}

/** Nothing here: what there is, and the one thing to do about it. */
export function Empty({ title, className, children }) {
  return <div className={names('empty', className)}><h2>{title}</h2>{children}</div>;
}

/** What can be done with what's ticked, at the foot: put it after the `.scroll`. Hidden while `count` is 0. */
export function SelectionBar({ count, said = `${count} picked`, onClear, children }) {
  return (
    <div className="savebar picked" hidden={!count}>
      <div className="in">
        <span className="said" role="status">{count ? said : ''}</span>
        <div className="acts">{children}{onClear && <button type="button" className="link" onClick={onClear}>Clear</button>}</div>
      </div>
    </div>
  );
}
