// With the Mac asleep nothing comes from it, and the browser would show an error of its own. So the phone keeps one page
// that says so, with what it needs to look like ae. Nothing of the owner's work is ever kept here.

const KEPT = 'ae-asleep';
const PAGE = '/phone/asleep.html';
const WITH_IT = ['/mode.js', '/new/tokens.css', '/new/look.css', '/phone/phone.css'];
const WAITS = 6000; // ms. A Mac that's asleep doesn't refuse, it just says nothing.

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(KEPT).then((cache) => cache.addAll([PAGE, ...WITH_IT])));
  self.skipWaiting();
});
self.addEventListener('activate', () => self.clients.claim());

self.addEventListener('fetch', (e) => {
  const path = new URL(e.request.url).pathname;
  const page = e.request.mode === 'navigate' && path === '/';
  if (!page && !WITH_IT.includes(path)) return;
  // From the Mac whenever it answers, so that an update of ae shows at once.
  e.respondWith(fetch(e.request, { signal: AbortSignal.timeout(WAITS) }).catch(() => caches.match(page ? PAGE : e.request)));
});
