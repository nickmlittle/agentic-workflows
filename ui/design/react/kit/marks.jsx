import { names } from './names.js';

/** An icon of the menus' and buttons' kind: give it the paths, drawn in a box of 24. */
export function Icon({ small, children }) {
  return <svg className={names('ico', small && 'ico-small')} viewBox="0 0 24 24" aria-hidden="true">{children}</svg>;
}

const DRAWN = { done: 'M2 6.5 5 9l5-6', paused: 'M4 2.5v7M8 2.5v7', failed: 'M3 3l6 6M9 3 3 9' };

/** How far something got: 'done', 'paused', 'failed', or 'todo' for a ring. `label` says it to someone who can't see it. */
export function StateMark({ state, label }) {
  return (
    <svg className={names('state-mark', state === 'todo' && 'todo', state === 'failed' && 'bad')} viewBox="0 0 12 12" {...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true })}>
      {DRAWN[state] ? <path d={DRAWN[state]} /> : <circle cx="6" cy="6" r="4.5" />}
    </svg>
  );
}

/** At work. */
export const Spinner = ({ label }) => <span className="spinner" {...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true })} />;

export function Chevron() {
  return <svg className="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 3.5 5 6.5 8 3.5" /></svg>;
}

/** Something here waits for you. */
export const NeedsDot = ({ label = 'waits for you' }) => <span className="dot" role="img" aria-label={label} />;

/** Something is stuck. */
export const Bang = ({ label = 'stuck' }) => <span className="bang" role="img" aria-label={label}>!</span>;
