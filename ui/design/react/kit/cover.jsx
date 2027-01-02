import { useEffect, useRef, useState } from 'react';
import { Button } from './button.jsx';

/**
 * A design tried over the whole app. `designs` are `{ key, name, src }`, each in a frame of its own with `sandbox`.
 * With several, one is shown at a time, or on a laptop all side by side; Phone and Laptop set how wide. `actions` stand
 * in the header, `broken` says it didn't open, and `onClose` shuts it, as Escape does. Give it to a layout's `cover`,
 * and that keeps what's under it from being reached.
 */
export function Cover({ title, designs, actions, broken, onClose, sandbox = '' }) {
  const [at, setAt] = useState(0);
  const [both, setBoth] = useState(false);
  const [wide, setWide] = useState(false);
  const [round, setRound] = useState(0);
  const close = useRef(onClose), box = useRef(null);
  close.current = onClose;
  useEffect(() => {
    const from = document.activeElement, name = from?.getAttribute('data-f');
    box.current.querySelector('[data-f="close"]').focus({ preventScroll: true });
    const escape = (e) => { if (e.key === 'Escape' && !e.defaultPrevented) close.current(); };
    document.addEventListener('keydown', escape);
    return () => {
      document.removeEventListener('keydown', escape);
      /* Once what was covered can be reached again. */
      queueMicrotask(() => {
        const back = from?.isConnected ? from : name && document.querySelector(`[data-f="${CSS.escape(name)}"]`);
        back?.focus({ preventScroll: true });
      });
    };
  }, []);
  const shown = both ? designs : [designs[at] || designs[0]];
  const press = (on) => ({ 'aria-pressed': on });
  return (
    <div ref={box} className="try-screen" role="dialog" aria-modal="true" aria-label={title}>
      <header>
        <h2>{title}</h2>
        {designs.length > 1 && designs.map((one, i) => <Button key={one.key} {...press(!both && at === i)} onClick={() => { setAt(i); setBoth(false); }}>{one.name}</Button>)}
        {designs.length > 1 && <Button className="wide-only" data-f="both" {...press(both)} onClick={() => setBoth(!both)}>Side by side</Button>}
        <Button className="wide-only" {...press(!wide)} onClick={() => setWide(false)}>Phone</Button>
        <Button className="wide-only" {...press(wide)} onClick={() => setWide(true)}>Laptop</Button>
        <Button onClick={() => setRound(round + 1)}>Start it again</Button>
        {actions}
        <Button data-f="close" onClick={onClose}>Close</Button>
      </header>
      <div className="place">
        {broken ? (
          <div className="broken"><h3>This one doesn't open</h3><p>{broken}</p><Button onClick={() => setRound(round + 1)}>Try again</Button></div>
        ) : shown.map((one) => (
          <div key={`${one.key}:${round}`} className="frame-box" style={wide ? { width: '100%' } : undefined}>
            <iframe title={one.name} src={one.src} sandbox={sandbox} />
          </div>
        ))}
      </div>
    </div>
  );
}
