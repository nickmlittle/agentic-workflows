// Light or dark, before anything is drawn. So it's a plain script in the head, above the styles: as a module it would run
// too late, and the page would show the other one first. The page's own rules allow no script that's written into it.
// Each browser keeps its own choice. `new/settings.js` has the buttons for it.
(() => {
  'use strict';
  const KEY = 'ae-mode', ALL = ['dark', 'light', 'system'], computer = matchMedia('(prefers-color-scheme: light)');
  const read = () => { try { const one = localStorage.getItem(KEY); return ALL.includes(one) ? one : 'dark'; } catch { return 'dark'; } }; // dark until the owner chooses
  const mode = {
    chosen: read(),
    told: () => {}, // what the page does when it changes
    now: () => (mode.chosen !== 'system' ? mode.chosen : computer.matches ? 'light' : 'dark'),
    choose(one) { mode.chosen = one; try { localStorage.setItem(KEY, one); } catch { /* a private window: it forgets */ } show(); },
  };
  function show() {
    document.documentElement.setAttribute('data-mode', mode.now());
    document.querySelector('meta[name="color-scheme"]').setAttribute('content', mode.now()); // also for what the browser draws before there are styles
    mode.told();
  }
  show();
  computer.addEventListener('change', show);
  addEventListener('storage', ({ key }) => { if (key === KEY || key === null) { mode.chosen = read(); show(); } }); // ae's other windows
  globalThis.mode = mode;
})();
