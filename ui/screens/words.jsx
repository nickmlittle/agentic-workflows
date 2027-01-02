// An agent's words, which may still be arriving: React holds the element and `redraw.js` fills it. It adds to words at
// their end, so that what's selected in them stays selected, and React wouldn't: it writes the text anew.

import { useLayoutEffect, useRef } from 'react';

export function Words({ build, className }) {
  const own = useRef(null);
  useLayoutEffect(() => { globalThis.redraw(own.current, build()); });
  return <div ref={own} className={className} />;
}
