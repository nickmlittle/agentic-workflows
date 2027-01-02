// Settings, then Phone: the Mac's side of the owner's phone. Only this page can set Tailscale up, show a code and take a
// phone away. ae runs nothing until it's pressed, and what it runs is shown first. `ui/screens/settings` draws it.

import * as api from '../api.js';
import { route } from './chat-rules.js';

const SOON = 2000, LATER = 10000; // ms. While a code shows, a phone may pair at any moment.

let page; // what `page.js` gives
export const ui = { said: null, failed: '', busy: '', removed: false };
let timer = 0, latest = 0;
const here = () => { const at = route(location.hash); return at.view === 'settings' && at.id === 'phone'; };

function again() {
  clearTimeout(timer);
  if (here()) timer = setTimeout(read, ui.said?.code ? SOON : LATER);
}

/** What ae has now. An answer that a later one overtook is dropped. */
async function read() {
  const mine = ++latest;
  try {
    const got = await api.get('phone');
    if (mine === latest) ui.said = got;
  } catch { /* the page says when ae isn't running */ }
  page.draw();
  again();
}

/** As the tab is opened. */
export function look(given) {
  page = given;
  ui.removed = false;
  ui.failed = '';
  read();
}

export async function press(name, given = {}) {
  if (ui.busy) return;
  ui.busy = name;
  ui.failed = '';
  page.draw();
  try {
    const got = await api.post(name, given);
    latest += 1;
    ui.said = got;
    if (name === 'phone_remove') ui.removed = true;
    if (name === 'phone_pair') ui.removed = false;
  } catch (error) { ui.failed = error.message || 'ae isn\'t running.'; }
  ui.busy = '';
  page.draw();
  again();
}
