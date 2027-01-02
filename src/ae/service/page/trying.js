// The screens that they try at a merge question. Each side is an agent's code, so neither runs in this page: it runs in a
// shut container, as ae's pictures are taken (`screens_tried.py`). The page shows what it draws, and sends it what they do.
import * as api from './api.js';
import { button, h } from './kit.js';

const live = new Map(); // decision and side -> what's open there
let changes = 0;
export const sigOfTries = () => changes;
/** Whether it's open there, or on its way. */
export const running = (id) => Boolean(live.get(id) && !live.get(id).problem);
const turn = (redraw) => { changes += 1; redraw(); };
/** The keys that are sent as they are. Tab is left to them, to get out again. */
const KEYS = ['Enter', 'Backspace', 'Delete', 'Escape', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Home', 'End', 'PageUp', 'PageDown'];

const shut = (screen) => { if (screen) api.post('screen_close', { screen }).catch(() => {}); };
export function close(id, redraw) {
  shut(live.get(id)?.screen);
  if (live.delete(id)) turn(redraw);
}
export const clear = () => { for (const it of live.values()) shut(it.screen); live.clear(); };

/** Opens one side, in place of what was open there. `given` is what `screen_open` takes. */
export function start(id, given, redraw) {
  shut(live.get(id)?.screen);
  const it = { given, screen: '', url: '', problem: '', queue: Promise.resolve() };
  live.set(id, it);
  turn(redraw);
  api.post('screen_open', given).then((told) => {
    if (live.get(id) !== it) { shut(told.screen); return; }
    Object.assign(it, told);
    turn(redraw);
  }, (error) => { if (live.get(id) === it) { it.problem = error.message; turn(redraw); } });
}
/** One thing after another, in the order that it was done. */
function act(id, what, redraw) {
  const it = live.get(id);
  if (!it?.screen) return;
  it.queue = it.queue.then(async () => {
    if (live.get(id) !== it || !it.screen) return;
    const told = await api.post('screen_do', { screen: it.screen, act: what });
    if (told.problem) { it.problem = told.problem; it.screen = ''; } else it.url = told.url;
    turn(redraw);
  }).catch((error) => { it.problem = error.message; turn(redraw); });
}

/** What's open there, or null if nothing is. The element stays while its picture does, so it asks `live` each time. */
export function view(id, title, redraw) {
  const it = live.get(id);
  if (!it) return null;
  const again = h('p', {}, button('Start again', () => start(id, live.get(id).given, redraw), 'plain', { 'data-f': `${id}again` }), ' ', button('Close', () => close(id, redraw), 'plain', { 'data-f': `${id}close` }));
  if (it.problem) return h('div', {}, h('p', { class: 'prose' }, it.problem), again);
  if (!it.url) return h('p', { class: 'muted' }, 'Starting it. That can take a minute.');
  const click = (e) => {
    // Where it is on the picture is worked out here, as an event that React hands on only says where it is on the page.
    const shown = e.target, scale = live.get(id).width / shown.clientWidth, at = shown.getBoundingClientRect();
    e.currentTarget.parentElement.focus();
    act(id, { click: `${Math.round((e.clientX - at.left) * scale)},${Math.round((e.clientY - at.top) * scale)}` }, redraw);
  };
  const key = (e) => {
    const what = e.key.length === 1 ? { type: e.key } : KEYS.includes(e.key) ? { press: e.key } : null;
    if (!what || e.metaKey || e.ctrlKey || e.altKey) return;
    e.preventDefault();
    act(id, what, redraw);
  };
  const scroll = (e) => { e.preventDefault(); act(id, { scroll: String(Math.round(e.deltaY)) }, redraw); };
  return h('div', {}, it.note && h('p', { class: 'muted' }, it.note),
    h('div', { class: 'try', tabindex: '0', role: 'application', 'data-f': `${id}screen`, 'aria-label': `${title}, to try. Click in it and type. Tab leaves it.`, onkeydown: key, onwheel: scroll },
      h('img', { src: it.url, width: it.width, alt: title, onclick: click })),
    again);
}
