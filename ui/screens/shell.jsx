// What the four screens share: the sidebar's place, the "ae isn't running" banner, and what's open, which is in the
// address so that a phone's own back gesture shuts it.

import { Banner } from '../design/react/index.js';

/** ae's own sidebar lies over this column: the layouts draw none of their own yet. */
export const SIDE = <div className="side" aria-hidden="true" />;
/** And its phone's bar lies over the foot: this keeps what's scrolled clear of it. */
export const BAR = <span />;

/** Gives a screen a width of its own to remember, at Half to begin with. The design system starts a kind that it doesn't
 *  know at Narrow, and can't be told otherwise, so the first one is written where it looks. */
export function ownSize(kind) {
  try { if (!localStorage.getItem(`design-size:${kind}`)) localStorage.setItem(`design-size:${kind}`, 'half'); } catch { /* it starts at Narrow */ }
  return kind;
}

export const phone = () => matchMedia('(max-width: 899px)').matches;

export const down = (context) => context.down && (
  <Banner><b>ae isn't running.</b> This is how it was. It comes back by itself once ae is started again.</Banner>
);

/** Opens a row from `list`, or goes from one opened row to another without adding to the history. */
export function openRow(context, list, item) {
  const had = history.state;
  if (location.hash === list) {
    location.hash = item;
    history.replaceState({ list }, '');
  } else history.replaceState(had, '', item);
  context.draw();
}

/** Shuts what's open: back where that leads to the list, and else the list takes its place. */
export function shutRow(context, list) {
  if (history.state?.list) { history.back(); return; }
  history.replaceState(null, '', list);
  context.draw();
}
