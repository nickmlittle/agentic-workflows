// What the screen's files share.

import { Chevron, Menu, TextField } from '../../design/react/index.js';
import { draw } from './store.js';

/** A menu of `[words, what it does, its name]`. With `words` its button says them. */
export function menu(f, label, items, words) {
  const listed = items.filter(Boolean).map(([name, run, its]) => ({ label: name, 'data-f': its, run: () => { run(); draw(); } }));
  return words
    ? <Menu label={label} items={listed} className="btn" data-f={f}>{words}<Chevron /></Menu>
    : <Menu label={label} items={listed} data-f={f} />;
}

/** A field that writes what's typed into `into[name]`. */
export const Field = ({ into, name, f, rows, onWords, ...more }) => (
  <TextField rows={rows} data-f={f} value={into[name]} onChange={(words) => { into[name] = words; if (onWords) onWords(); else draw(); }} {...more} />
);

export const byFocus = (f) => document.getElementById('screens')?.querySelector(`[data-f="${f}"]`);
