// What's drawn by the page's own code inside a screen that's drawn with React: an element that React holds and
// `redraw.js` fills, so that what's typed, selected, focused and scrolled in it stays as it always has. Words that are
// still arriving are drawn this way, as `redraw.js` adds them at the end and a selection in them is kept.

import { useLayoutEffect, useRef } from 'react';

export function Old({ build, className }) {
  const own = useRef(null);
  useLayoutEffect(() => { globalThis.redraw(own.current, build()); });
  return <div ref={own} className={className} />;
}
