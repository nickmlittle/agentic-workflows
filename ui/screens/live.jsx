// A part of a screen that's drawn again on its own, without the rest: the box as it's typed in, and the steps as time
// passes. The page says what's in it (`build`), and is handed the way to draw it again in `bind[name]`.

import { useLayoutEffect, useReducer } from 'react';
import { asReact } from './card.jsx';

export function Live({ name, bind, build }) {
  const [, again] = useReducer((n) => n + 1, 0);
  useLayoutEffect(() => { bind[name] = again; return () => { delete bind[name]; }; }, [bind, name]);
  return asReact(build) || null;
}
