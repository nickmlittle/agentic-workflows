// Talks to ae on this laptop. The key is kept for this tab alone, so that a reload still works.

const KEPT = 'ae-key';
let key = '';

export class Down extends Error {} // ae isn't running
export class Locked extends Error {} // it is, but this page has no key for it
export class Unpaired extends Locked {} // and this is a phone that it doesn't know, or doesn't any more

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

let patience = 0; // ms that a request may take. 0 is any
let under = '/api/'; // where the requests are
/** For the phone, which goes by a cookie of its own and not by a key. Its Mac may be asleep, and then a request must
 *  give up in the end. */
export function asPhone(ms) { key = 'phone'; patience = ms; under = '/api/ae-phone/'; } // the only place its cookie goes

async function ask(path, body, signal) {
  let answer;
  // `changes` waits for something to happen, for 20 seconds.
  const limit = patience && AbortSignal.timeout(path.startsWith(`${under}changes`) ? patience + 20000 : patience);
  try {
    answer = await fetch(path, { method: body ? 'POST' : 'GET', headers: { 'X-AE-Key': key, ...(body && { 'Content-Type': 'application/json' }) }, body: body && JSON.stringify(body), signal: signal || limit || undefined, cache: 'no-store' });
  } catch (error) { throw signal?.aborted ? error : new Down(); }
  const said = await answer.json().catch(() => { throw new Down(); });
  if (answer.status === 401) throw new Unpaired(said.error);
  if (answer.status === 403) throw new Locked(said.error);
  if (!answer.ok) throw new Error(said.error);
  return said;
}
export const get = (name, given = {}, signal) => ask(`${under}${name}?${new URLSearchParams(given)}`.replace(/\?$/, ''), null, signal);
export const post = (name, given) => ask(`${under}${name}`, given);
