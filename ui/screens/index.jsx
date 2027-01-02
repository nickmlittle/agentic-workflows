// The screens that are on the shared layouts, as the page calls them: Decided, Health, New, Plan and backlog, and
// Settings. The page around them isn't React, so they have an element of their own that the page hands over.

import { flushSync } from 'react-dom';
import { createRoot } from 'react-dom/client';
import { asReact } from './card.jsx';
import { Chat, pinned } from './chat.jsx';
import { Chats } from './chats.jsx';
import { Frame } from './frame.jsx';
import * as decided from './decided.jsx';
import { Health } from './health.jsx';
import * as starter from './new.jsx';
import { Now } from './now.jsx';
import { Screen as Plan } from './plan/screen.jsx';
import * as plan from './plan/store.js';
import { Settings } from './settings/screen.jsx';
import * as settings from 'ae:settings';

export const VIEWS = ['now', 'chats', 'decided', 'health', 'new', 'plan', 'settings'];
export const focusNew = starter.focus;
export const stale = plan.stale;

let talk = null; // the open chat's root, and the element it's in

/** A chat or a piece of work, drawn into `host`, which is new for each. `build` gives what to draw and is run so that
 *  what it builds with `h` is React's. Nothing given takes it away. */
export function chat(host, build) {
  if (talk && talk.host !== host) { talk.root.unmount(); talk = null; }
  if (!host) return;
  talk ||= { host, root: createRoot(host) };
  const view = asReact(() => build(pinned));
  globalThis.redraw.around(host, () => flushSync(() => talk.root.render(<div className="app"><Chat view={view} /></div>)));
  // The keyboard is put on the title once something was done with the work.
  host.querySelector('header h1')?.setAttribute('tabindex', '-1');
  moved(host);
}

/** What `redraw.js` says once it has drawn, for the movements that go on from where they are (`moves.js`). */
const moved = (host) => host.dispatchEvent?.(new CustomEvent('redraw:done', { bubbles: true }));

/** Draws one part of the open chat again, by itself: false where it isn't on the screen. */
export function again(bind, name) {
  if (!bind[name]) return false;
  globalThis.redraw.around(talk.host, () => flushSync(bind[name]));
  moved(talk.host);
  return true;
}

let bars = null; // the sidebar's root, and a phone's bar's

/** Draws ae's sidebar, and on a phone its bar and +. */
export function frame(props) {
  const host = document.getElementById('frame');
  bars ||= createRoot(host);
  globalThis.redraw.around(host, () => flushSync(() => bars.render(<Frame {...props} />)));
}

let el = null, root = null, last = '';

/** Draws the screen the address names, or takes away the one that was there. `extra` is what only the page knows. */
export function draw(context, at, extra) {
  const view = VIEWS.includes(at.view) ? at.view : '';
  if (!el) el = document.getElementById('screens');
  if (view !== last) {
    // Leaving a screen closes what was open on it.
    if (last === 'plan') { plan.forget(); document.body.classList.remove('selecting'); }
    if (last === 'decided') decided.leave();
    if (last === 'new') starter.leave();
    last = view;
  }
  el.hidden = !view;
  if (!view && !root) return;
  if (!root) root = createRoot(el);
  if (view === 'plan') plan.show(context, at.project, at.open);
  const screen = view && (
    <div className="app">
      {view === 'now' ? <Now context={context} view={extra.now} />
        : view === 'chats' ? <Chats context={context} view={extra.chats} />
        : view === 'plan' ? <Plan project={at.project} needs={extra.needs} />
        : view === 'health' ? <Health context={context} at={at} back={extra.back} />
          : view === 'decided' ? <decided.Decided context={context} at={at} />
            : view === 'settings' ? <Settings context={context} at={at} back={extra.settingsBack} />
            : <starter.New context={context} back={extra.newBack} />}
    </div>
  );
  // React changes the screen itself, so `redraw.js` is told when, to keep the reader's place as it does elsewhere.
  globalThis.redraw.around(el, () => flushSync(() => root.render(screen || null)));
}

/** Esc shuts what's open on Plan and backlog, the last first. Elsewhere it shuts what's opened beside the list. */
export function escape(context, at) {
  const { ui } = plan;
  if (at.view === 'plan') {
    if (ui.edit || ui.panel || ui.picking || ui.answering) ui.edit = ui.panel = ui.picking = ui.answering = null;
    else if (ui.open) { plan.shut(); return; }
    else if (ui.picked.size) ui.picked.clear();
    else return;
    context.draw();
    return;
  }
  // Settings takes back a question, or a line that's being changed, before it shuts anything, and with nothing open Esc
  // leaves it for Now.
  if (at.view === 'settings') {
    if (settings.shutAsk()) return;
    if (!at.id) { location.hash = '#now'; return; }
  }
  el?.querySelector('.pane .head .back')?.click?.();
}
