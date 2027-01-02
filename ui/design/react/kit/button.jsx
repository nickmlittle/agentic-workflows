import { names } from './names.js';

/** `variant` is '', 'go' (what you start yourself), 'needs' (the yes that's waited for) or 'quiet'. */
export function Button({ variant, type = 'button', className, ...more }) {
  return <button type={type} className={names('btn', variant, className)} {...more} />;
}

/** A button that reads as a link. */
export function Link({ muted, type = 'button', className, ...more }) {
  return <button type={type} className={names('link', muted && 'muted', className)} {...more} />;
}
