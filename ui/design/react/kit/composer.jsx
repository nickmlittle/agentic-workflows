import { useId, useRef, useState } from 'react';
import { names } from './names.js';

/**
 * The box you write in. The app keeps the words (`value`, `onChange`); `onSend(words)` is given them when sent, and
 * the app empties it. Enter sends on a laptop, where Shift+Enter starts a line; on a phone the arrow sends.
 * `to` says who they go to, `tools` stand before it, and `about` is what they're about, with `onDropAbout`.
 * While `disabled` you can write but not send.
 *
 * `commands` are `{ name, hint }`, each name beginning with "/". While the box holds only the start of one, they're
 * listed over it: arrows and Enter pick, so do a press and the send arrow, and Escape closes. `onCommand(command)` is
 * given the one picked, and the app empties the box, as when sending.
 */
export function Composer({ label = 'Message', placeholder, value, onChange, onSend, disabled, to, tools, about, onDropAbout, commands, onCommand, className }) {
  const form = useRef(null);
  const id = useId();
  const [mark, setMark] = useState(0);
  const [shut, setShut] = useState(false); /* by Escape, until the words change */
  const [away, setAway] = useState(false); /* from the box and its buttons, until the keyboard is back */
  const picked = useRef(false); /* by an Enter that may still be held down */
  const start = !disabled && !shut && !away && /^\/[^\s/]*$/.test(value) ? value.toLowerCase() : null;
  const listed = start === null ? [] : (commands || []).filter((one) => one.name.toLowerCase().startsWith(start));
  const at = Math.min(mark, listed.length - 1);
  const pick = (command) => { setMark(0); onCommand(command); };
  const write = (e) => { setMark(0); setShut(false); onChange(e.target.value); };
  /* A press in the list or on the arrow leaves the keyboard in the box, and a phone's keyboard up. */
  const stay = (e) => { if (listed.length) e.preventDefault(); };
  const leave = (e) => { /* not for the arrow, nor when only the window is left */
    if (!e.currentTarget.contains(e.relatedTarget) && document.activeElement !== e.target) setAway(true);
  };
  const send = (e) => {
    e.preventDefault();
    if (listed.length) { pick(listed[at]); return; }
    const words = value.trim();
    if (words && !disabled) onSend(words);
  };
  const keys = (e) => {
    if (e.nativeEvent.isComposing) return;
    if (e.key === 'Enter') {
      if (e.repeat && picked.current) { e.preventDefault(); return; }
      picked.current = false;
    }
    if (listed.length && !e.shiftKey && !e.altKey && !e.ctrlKey && !e.metaKey) {
      const by = { ArrowDown: 1, ArrowUp: -1 }[e.key];
      if (by) { e.preventDefault(); setMark((at + by + listed.length) % listed.length); return; }
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setShut(true); return; }
      if (e.key === 'Enter') { /* on a phone too */
        e.preventDefault();
        if (!e.repeat) { picked.current = true; pick(listed[at]); }
        return;
      }
    }
    if (e.key !== 'Enter' || e.shiftKey || e.currentTarget.closest('.app')?.clientWidth < 900) return;
    e.preventDefault();
    if (!e.repeat) form.current.requestSubmit(); /* held down it sends once, and starts no line */
  };
  const open = listed.length > 0;
  return (
    <>
      {open && (
        <ul className="commands" id={id} role="listbox" aria-label="Commands" onMouseDown={stay}>
          {listed.map((one, i) => <li key={one.name} id={`${id}-${i}`} role="option" aria-selected={i === at} onClick={() => pick(one)}><b>{one.name}</b><span>{one.hint}</span></li>)}
        </ul>
      )}
      <form ref={form} className={names('composer', className)} onSubmit={send} onFocus={() => setAway(false)} onBlur={leave}>
        {about && <div className="about-line"><span>{about}</span>{onDropAbout && <button type="button" aria-label="Don't write about this" onClick={onDropAbout}>×</button>}</div>}
        <textarea rows={1} aria-label={label} placeholder={placeholder} value={value} onChange={write} onKeyDown={keys}
          aria-autocomplete={commands ? 'list' : undefined} aria-controls={open ? id : undefined} aria-activedescendant={open ? `${id}-${at}` : undefined} />
        <div className="to">
          <span>{tools}{to}</span>
          <button type="submit" className="send" aria-label="Send" disabled={disabled} onMouseDown={stay}>↑</button>
        </div>
      </form>
    </>
  );
}
