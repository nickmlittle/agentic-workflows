import { useContext } from 'react';
import { Icon } from './marks.jsx';
import { Notice } from './notice.js';
import { Grab, Sizer, Sizes } from './sizes.jsx';

/** What's beside a list or a talk: a header, what's read, which scrolls, and a `foot` for what waits for an answer.
 *  With `onClose` it has a way back: an arrow on a phone, "Close" on a laptop. `actions` stand in the header.
 *  In a layout with a `kind` it has the size's arrows and its edge can be dragged; a narrow one leaves `aside` out. */
export function Pane({ label, title, aside, actions, onClose, foot, children, prose }) {
  const notice = useContext(Notice);
  const sizes = useContext(Sizes);
  return (
    <aside className="pane" aria-label={label || title}>
      <header className="head">
        {onClose && <button type="button" className="back" aria-label="Back" onClick={onClose}>‹</button>}
        <h2 className="title">{title}</h2>
        {aside && sizes?.size !== 'narrow' && <span className="aside">{aside}</span>}
        {sizes && <span className="spacer" />}
        {actions}
        {onClose && (sizes
          ? <button type="button" className="icon-btn wide-only" aria-label="Close" title="Close" onClick={onClose}><Icon><path d="M6 6l12 12M18 6L6 18" /></Icon></button>
          : <button type="button" className="link wide-only" onClick={onClose}>Close</button>)}
        {sizes && <Sizer />}
      </header>
      {notice && <div className="narrow-only">{notice}</div>}
      <div className={prose ? 'read prose' : 'read'}>{children}</div>
      {foot && <div className="foot">{foot}</div>}
      {sizes && <Grab />}
    </aside>
  );
}
