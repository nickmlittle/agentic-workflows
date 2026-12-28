
// ae's own page around a design, in a frame of its own between ae's page and the design. The design never runs in here
// and can't reach in. What was sent with this page lets no frame in it go to any address. So wherever a design leads
// itself, the browser stops it before it asks anyone, also for ae's own addresses. See docs/designs-shut-in.md.
(() => {
  'use strict';
  const design = JSON.parse(document.getElementById('design').textContent), home = window.location.origin; // of its address, so ae's
  const runs = window.location.hash === '#run'; // ae's page says so. Otherwise none of the design's scripts run
  const inner = document.createElement('iframe');
  const tell = (ae, words) => window.parent.postMessage({ ae, words }, home);
  const MOMENT = 200; // ms in which the browser can still say that it stopped it
  let said = false, over = false, ours = true; // whether it's this page that has it load now
  const end = (how) => { if (!over) { over = true; tell(how, ''); } };
  inner.setAttribute('sandbox', runs ? 'allow-scripts' : '');
  inner.setAttribute('referrerpolicy', 'no-referrer');
  inner.setAttribute('title', 'The design');
  window.addEventListener('message', ({ source, data }) => {
    if (said || !runs || !source || source !== inner.contentWindow || !data || typeof data !== 'object' || !['opened', 'failed'].includes(data.ae)) return;
    said = true;
    tell(data.ae, typeof data.words === 'string' ? data.words.slice(0, 300) : '');
  });
  // Only the browser knows that it stopped the design on its way to another address, and it tells this page, not the design
  window.addEventListener('securitypolicyviolation', (e) => { if (runs && e.effectiveDirective === 'frame-src') { inner.remove(); end('stopped'); } });
  inner.addEventListener('load', () => {
    if (ours) { ours = false; if (!runs && !said) { said = true; tell('shown', ''); } return; } // nobody knows whether it would open
    if (runs) { inner.remove(); setTimeout(() => end('left'), MOMENT); return; }
    ours = true; inner.srcdoc = design; // without scripts only a press on a link does that, so it's shown again
  });
  inner.srcdoc = design;
  document.body.append(inner);
})();
