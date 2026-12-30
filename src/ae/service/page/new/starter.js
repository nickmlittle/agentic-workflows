// The screen that "+ New" opens: what's to be done, the project it goes to, and "Start chat". It's built once and then
// changed where it stands, so that drawing the page again never disturbs what's being written.

import * as api from '../api.js';
import { $, draft, drafts, h, say } from '../kit.js';
import { route } from './chat-rules.js';
import { talk } from './now-rules.js';

// What's kept until it's sent: the words, the project that was picked last, and the id of each try that ae hasn't
// answered, by its project and words. So the same again, also after a reload, makes no second chat and sends no second
// message, and anything else makes a chat of its own.
const WORDS = 'new', WHERE = 'new:where', TRIES = 'new:tries';
let parts = null, context = null, busy = false, empty = false, listed = '';

async function send() {
  const { box, where } = parts, words = box.value.trim(), project = where.value;
  if (busy || !project) return;
  empty = !words;
  if (empty) { draw(context); say(parts.wrong.textContent); box.focus(); return; }
  busy = true;
  draw(context); // before the wait, so that it can't be pressed again
  const tried = JSON.stringify([project, words]), once = drafts[TRIES]?.[tried] || crypto.randomUUID();
  draft(TRIES, { ...drafts[TRIES], [tried]: once });
  draft(WHERE, project); // or after a reload it could be another one
  let made;
  const started = await context.tell(async () => {
    made = await api.post('start_chat', { project, words, once });
    context.merge({ conversations: [made] });
  });
  busy = false;
  if (started) {
    draft(TRIES, '');
    draft(WORDS, '');
  }
  context.draw();
  // Only if they're still here: they aren't taken away from what they went to meanwhile.
  if (started && route(location.hash).view === 'new') location.hash = talk(made.id);
}

function build() {
  const box = h('textarea', { id: 'start-words', rows: 2, placeholder: 'In your own words. A question is fine too.', oninput: () => { draft(WORDS, box.value); if (empty) { empty = false; draw(context); } } });
  // As in a chat's box: Enter sends, but not on a phone, where it's the only way to a new line.
  box.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' || e.shiftKey || e.isComposing || matchMedia('(max-width: 899px)').matches) return;
    e.preventDefault();
    if (!e.repeat) send();
  });
  const where = h('select', { id: 'start-where', onchange: () => draft(WHERE, where.value) });
  const go = h('button', { type: 'submit', class: 'btn go' }, 'Start chat');
  const foot = h('div', { class: 'start-foot' }, h('label', { class: 'unseen', for: 'start-where' }, 'Where it goes'), where, go);
  const none = h('div', { class: 'start-none' }, h('p', {}, 'A chat needs a project. Add one first.'),
    h('button', { type: 'button', class: 'btn', onclick: () => context.newProject() }, 'New project'));
  const wrong = h('p', { class: 'trouble', role: 'alert' });
  const form = h('form', { class: 'box', onsubmit: (e) => { e.preventDefault(); send(); } }, h('label', { class: 'unseen', for: 'start-words' }, 'What do you want done?'), box, foot);
  parts = { box, where, go, foot, none, wrong };
  $('start').replaceChildren(h('div', {}, h('h1', {}, 'What do you want done?'), form, none, wrong));
}

export function draw(given) {
  context = given;
  // Before ae has answered, the page says what's wrong where Now would be.
  if (!context.now) return;
  if (!parts) build();
  const { box, where, go, foot, none, wrong } = parts;
  if (box.value !== (drafts[WORDS] || '')) box.value = drafts[WORDS] || '';
  const projects = [...context.kept.projects.values()], now = JSON.stringify(projects.map((p) => [p.id, p.name]));
  if (listed !== now) { // only then, as an open list would be shut
    listed = now;
    where.replaceChildren(...projects.map((p) => h('option', { value: p.id }, p.name)));
    where.value = (context.kept.projects.has(drafts[WHERE]) ? drafts[WHERE] : projects[0]?.id) || '';
  }
  box.readOnly = busy;
  where.disabled = busy;
  go.setAttribute('aria-disabled', String(busy));
  foot.hidden = !projects.length;
  none.hidden = projects.length > 0;
  wrong.textContent = (empty && 'There\'s nothing in it yet.') || context.hinted || (context.down ? 'ae isn\'t running. What you wrote is kept.' : '');
}

/** When the screen is left. */
export function leave() { empty = false; }

export const focus = () => parts?.box.focus();
