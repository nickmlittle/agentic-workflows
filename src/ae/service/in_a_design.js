
// ae puts this before a design, in the design's own frame. It says whether the design opened, and takes away what the
// policy doesn't stop in every browser. The design runs in the same place, so it can undo or fake any of this: nothing
// that has to hold may depend on it. See docs/designs-shut-in.md.
(() => {
  'use strict';
  const around = window.parent; // ae's own page around it. Its origin is nobody's, so it can't be named
  let said = false;
  const say = (ae, words) => { if (said) return; said = true; around.postMessage({ ae, words: String(words).slice(0, 300) }, '*'); };
  addEventListener('error', (e) => { if (e.message && !e.message.startsWith('ResizeObserver loop')) say('failed', e.message.replace(/^Uncaught /, '')); });
  const shows = () => {
    const { body } = document;
    if (!body) return false;
    if (!window.innerWidth || body.innerText.trim() || body.querySelector('img, svg, canvas, video, input, button, select, textarea')) return true; // without a width it isn't on the screen now
    return [...body.querySelectorAll('*')].some((el) => { const box = el.getBoundingClientRect(); return box.width * box.height > 0; });
  };
  addEventListener('load', () => setTimeout(() => (shows() ? say('opened', '') : say('failed', 'Its page is empty.')), 50));
  // A link to a place in the design itself. Its own address isn't ae's, so by itself such a link would lead away
  addEventListener('click', (e) => {
    const link = e.composedPath().find((el) => el.localName === 'a'), to = link?.getAttribute('href');
    if (!to?.startsWith('#') || e.defaultPrevented) return;
    e.preventDefault();
    window.location.hash = to;
  });

  const fix = (where, name, value) => { try { Object.defineProperty(where, name, { value, writable: false, configurable: false }); } catch { /* it isn't there, or stays as it is */ } };
  // It can reach another computer without asking the policy
  for (const name of ['RTCPeerConnection', 'webkitRTCPeerConnection', 'mozRTCPeerConnection']) if (name in window) fix(window, name, undefined);
  // These go through what the whole tab was at before, so also through ae's own pages
  for (const name of ['back', 'forward', 'go']) fix(History.prototype, name, () => {});
  // A page within the design would have all of it again. This misses one in a shadow root that the browser's own parser
  // made, so where the browser itself doesn't hold WebRTC, ae's page leaves a design's scripts off
  const shut = (root) => new MutationObserver(() => { for (const el of root.querySelectorAll('iframe, frame, object, embed')) el.remove(); }).observe(root, { childList: true, subtree: true });
  const attach = Element.prototype.attachShadow;
  fix(Element.prototype, 'attachShadow', function attachShadow(how) { const root = attach.call(this, how); shut(root); return root; });
  shut(document);
  document.currentScript.remove(); // the design never put this here
})();
