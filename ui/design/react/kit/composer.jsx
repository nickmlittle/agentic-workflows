import { useRef } from 'react';
import { names } from './names.js';

/**
 * The box you write in. The app keeps the words (`value`, `onChange`); `onSend(words)` is given them when sent, and
 * the app empties it. Enter sends on a laptop, where Shift+Enter starts a line; on a phone the arrow sends.
 * `to` says who they go to, `tools` stand before it, and `about` is what they're about, with `onDropAbout`.
 * While `disabled` you can write but not send.
 */
export function Composer({ label = 'Message', placeholder, value, onChange, onSend, disabled, to, tools, about, onDropAbout, className }) {
  const form = useRef(null);
  const send = (e) => {
    e.preventDefault();
    const words = value.trim();
    if (words && !disabled) onSend(words);
  };
  const keys = (e) => {
    if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent.isComposing || e.currentTarget.closest('.app')?.clientWidth < 900) return;
    e.preventDefault();
    if (!e.repeat) form.current.requestSubmit(); /* held down it sends once, and starts no line */
  };
  return (
    <form ref={form} className={names('composer', className)} onSubmit={send}>
      {about && <div className="about-line"><span>{about}</span>{onDropAbout && <button type="button" aria-label="Don't write about this" onClick={onDropAbout}>×</button>}</div>}
      <textarea rows={1} aria-label={label} placeholder={placeholder} value={value} onChange={(e) => onChange(e.target.value)} onKeyDown={keys} />
      <div className="to">
        <span>{tools}{to}</span>
        <button type="submit" className="send" aria-label="Send" disabled={disabled}>↑</button>
      </div>
    </form>
  );
}
