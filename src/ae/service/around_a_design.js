
// ae's own page around a design, in a frame of its own between ae's page and the design. The design never runs in here
// and can't reach in. What was sent with this page lets no frame in it go to any address. So wherever a design leads
// itself, the browser stops it before it asks anyone, also for ae's own addresses. See docs/designs-shut-in.md.
(() => {
  'use strict';
  const design = JSON.parse(document.getElementById('design').textContent), home = window.location.origin; // of its address, so ae's
  const inner = document.createElement('iframe');
  const tell = (ae, words) => window.parent.postMessage({ ae, words }, home);
  const MOMENT = 200; // ms in which the browser can still say that it stopped it
  let said = false, over = false, began = false;
  const end = (how) => { if (!over) { over = true; tell(how, ''); } };
  inner.setAttribute('sandbox', 'allow-scripts');
  inner.setAttribute('referrerpolicy', 'no-referrer');
  inner.setAttribute('title', 'The design');
  window.addEventListener('message', ({ source, data }) => {
    if (said || !source || source !== inner.contentWindow || !data || typeof data !== 'object' || !['opened', 'failed'].includes(data.ae)) return;
    said = true;
    tell(data.ae, typeof data.words === 'string' ? data.words.slice(0, 300) : '');
  });
  // Only the browser knows that it stopped the design on its way to another address, and it tells this page, not the design
  window.addEventListener('securitypolicyviolation', (e) => { if (e.effectiveDirective === 'frame-src') { inner.remove(); end('stopped'); } });
  inner.addEventListener('load', () => {
    if (!began) { began = true; return; } // this page had it load. If it loads again, the design led it somewhere
    inner.remove();
    setTimeout(() => end('left'), MOMENT);
  });
  inner.srcdoc = design;
  document.body.append(inner);
})();
