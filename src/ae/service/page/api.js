// Talks to ae on this laptop. The key is kept for this tab alone, so that a reload still works.

const KEPT = 'ae-key';
let key = '';

export class Down extends Error {} // ae isn't running
export class Locked extends Error {} // it is, but this page has no key for it

/** Swaps the code in the address for the key. Other ae pages that are open get it too. */
export async function unlock() {
  const code = new URLSearchParams(location.hash.slice(1)).get('code'), given = new URLSearchParams(location.hash.slice(1)).get('key');
  if (code || given) history.replaceState(null, '', location.pathname);
  key = given || sessionStorage.getItem(KEPT) || '';
  if (code) {
    const answer = await ask('/api/key', { code });
    keep(answer.key);
    pages.postMessage(key);
  }
}
const pages = new BroadcastChannel('ae');
let heard = () => {};
pages.onmessage = ({ data }) => { if (typeof data === 'string') { keep(data); heard(); } };
/** Another page has a newer key, as when ae was started again. */
export const onKey = (then) => { heard = then; };
function keep(newer) { key = newer; try { sessionStorage.setItem(KEPT, key); } catch { /* it works until a reload */ } }

async function ask(path, body, signal) {
  let answer;
  try {
    answer = await fetch(path, { method: body ? 'POST' : 'GET', headers: { 'X-AE-Key': key, ...(body && { 'Content-Type': 'application/json' }) }, body: body && JSON.stringify(body), signal, cache: 'no-store' });
  } catch (error) { throw signal?.aborted ? error : new Down(); }
  const said = await answer.json().catch(() => { throw new Down(); });
  if (answer.status === 403) throw new Locked(said.error);
  if (!answer.ok) throw new Error(said.error);
  return said;
}
export const get = (name, given = {}, signal) => ask(`/api/${name}?${new URLSearchParams(given)}`.replace(/\?$/, ''), null, signal);
export const post = (name, given) => ask(`/api/${name}`, given);
