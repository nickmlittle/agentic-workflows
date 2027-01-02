import { useCallback } from 'react';

const FOOT = 'foot';
const kept = new Map();

/** For the `ref` of something that scrolls: it comes back where it was left, also after another screen or layout was
 *  in its place. `name` tells one from another. With `foot`, as a talk has unless told to start at its top, it starts at its end, and one left at its
 *  end comes back there. */
export function useKept(name, foot) {
  return useCallback((el) => {
    if (!el) return undefined;
    let placed = false;
    const end = () => el.scrollHeight - el.clientHeight;
    /* What is out of sight can't be scrolled, and what is still on its way can't be scrolled to: it's placed once
       it can be. */
    const place = () => {
      if (placed || !el.clientHeight) return;
      const at = kept.has(name) ? kept.get(name) : foot ? FOOT : 0;
      if (at === FOOT ? end() <= 0 : end() < at) return;
      el.scrollTop = at === FOOT ? el.scrollHeight : at;
      settle();
    };
    const sized = new ResizeObserver(() => place()), filled = new MutationObserver(() => place());
    const settle = () => { placed = true; sized.disconnect(); filled.disconnect(); };
    const note = () => {
      if (el.scrollTop) settle(); /* moved by hand before all had arrived: leave it there */
      if (placed && el.clientHeight) kept.set(name, foot && end() - el.scrollTop < 1 ? FOOT : el.scrollTop);
    };
    sized.observe(el);
    filled.observe(el, { childList: true, subtree: true });
    place();
    el.addEventListener('scroll', note, { passive: true });
    return () => { settle(); el.removeEventListener('scroll', note); };
  }, [name, foot]);
}
