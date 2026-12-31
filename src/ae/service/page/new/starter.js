// The screen that "+ New" opens: the flows that can be started, each with its one question, and a box for one's own
// words, which starts a plain chat. It's built once and then changed where it stands, so that drawing the page again
// never disturbs what's being written.

import * as api from '../api.js';
import { $, draft, drafts, h, say } from '../kit.js';
import { route } from './chat-rules.js';
import { talk } from './now-rules.js';

// What's kept until it's sent: the words, the project that was picked last, and the id of each try that ae hasn't
// answered, by what was asked. So the same again, also after a reload, makes no second chat and sends no second
// message, and anything else makes a chat of its own.
const WORDS = 'new', WHERE = 'new:where', TRIES = 'new:tries';
// And of a flow's form: what goes wrong or what it should do, its project, and what happens when a fix is made.
const FOR = 'new:for', MODE = 'new:mode';
// Each flow that can be started: its one question, and what's said if it isn't answered.
const FLOWS = {
  feature: { ask: 'What should people be able to do?', hint: 'One line is enough. The lead asks the rest.', none: 'Say what people should be able to do.', words: 'new:idea',
    steps: 'Interview, Design (or a worked example, if it\'s back end only), Can it be built, Build plan, Plan review, Build, Your check' },
  bug: { ask: 'What goes wrong?', hint: 'What you did, and what you saw', none: 'Say what goes wrong.', words: 'new:what',
    steps: 'Investigate, Fix, Review, Your check' },
  walk: { ask: 'Which part? (optional)', hint: 'Checkout, from the basket to the receipt', words: 'new:part', otherwise: 'The whole app',
    steps: 'Walk through, Your pick, Tickets' },
};
const KINDS = [
  ['Shape', [['feature', 'New feature', 'Talk it through, approve a design, then it\'s built.']]],
  ['Improve', [['walk', 'App walkthrough', 'Point at what\'s wrong with your app, and pick what to change.'], ['repo', 'Repo review', 'Find old history the repo doesn\'t need, and pick what goes.']]],
  ['Fix', [['bug', 'Quick bug fix', 'Find why, fix it, try it.']]],
  ['Steer', []],
];
let parts = null, context = null, busy = false, listed = '';
// Which flow's form is open, what each says is missing, and which of them was sent last: what ae couldn't do is said there.
let open = '', empty = false, missing = '', pressed = '';

/** Asks ae for a chat, and goes to it. */
async function start(name, asked, tried, sent) {
  busy = true;
  draw(context); // before the wait, so that it can't be pressed again
  const key = JSON.stringify(tried), once = drafts[TRIES]?.[key] || crypto.randomUUID();
  draft(TRIES, { ...drafts[TRIES], [key]: once });
  let made;
  const started = await context.tell(async () => {
    made = await api.post(name, { ...asked, once });
    context.merge({ conversations: [made] });
  });
  busy = false;
  if (started) {
    // Only its own: another that wasn't answered may have been saved, and is sent again as the same one.
    const { [key]: answered, ...others } = drafts[TRIES] || {};
    draft(TRIES, Object.keys(others).length ? others : '');
    sent();
  }
  context.draw();
  // Only if they're still here: they aren't taken away from what they went to meanwhile.
  if (started && route(location.hash).view === 'new') location.hash = talk(made.id);
}

/** The box for one's own words: a plain chat. */
async function send() {
  const { box, where } = parts, words = box.value.trim(), project = where.value;
  if (busy || !project) return;
  pressed = 'words';
  empty = !words;
  if (empty) { draw(context); say(parts.wrong.textContent); box.focus(); return; }
  draft(WHERE, project); // or after a reload it could be another one
  await start('start_chat', { project, words }, [project, words], () => draft(WORDS, ''));
}

async function begin(kind) {
  const { what, on } = parts.setups[kind], words = what.value.trim() || FLOWS[kind].otherwise || '', project = on.value, mode = kind === 'bug' ? drafts[MODE] || 'prove' : 'prove';
  if (busy) return;
  pressed = kind;
  missing = (!project && 'Choose a project.') || (!words && FLOWS[kind].none) || '';
  if (missing) { draw(context); say(missing); (project ? what : on).focus(); return; }
  await start('start_flow', { project, kind, words, mode }, kind === 'bug' ? [kind, mode, project, words] : [kind, project, words], () => {
    draft(FLOWS[kind].words, '');
    draft(FOR, '');
    open = '';
  });
}

/** As in a chat's box: Enter sends, but not on a phone, where it's the only way to a new line. */
const onEnter = (box, run) => box.addEventListener('keydown', (e) => {
  if (e.key !== 'Enter' || e.shiftKey || e.isComposing || matchMedia('(max-width: 899px)').matches) return;
  e.preventDefault();
  if (!e.repeat) run();
});

/** A flow's one question, with its project. */
function setup(kind) {
  const flow = FLOWS[kind], ids = { project: `new-project-${kind}`, what: `new-what-${kind}` };
  const on = h('select', { id: ids.project, onchange: () => { draft(FOR, on.value); missing = ''; draw(context); } });
  const what = h('textarea', { id: ids.what, rows: 2, placeholder: flow.hint, oninput: () => { draft(flow.words, what.value); if (missing) { missing = ''; draw(context); } } });
  onEnter(what, () => begin(kind));
  const way = (mode, name, more) => h('label', {}, h('input', { type: 'radio', name: 'new-mode', value: mode, checked: mode === (drafts[MODE] || 'prove'), onchange: () => draft(MODE, mode) }), h('span', {}, name, h('small', {}, more)));
  const ways = kind === 'bug' && h('fieldset', {}, h('legend', {}, 'When it\'s fixed'),
    way('prove', 'Prove it to me', 'You see what was wrong, and try the fix before it merges.'),
    way('merge', 'Merge it', 'It merges once review and tests pass.'));
  const lacks = h('p', { class: 'missing', role: 'alert' });
  const go = h('button', { type: 'submit', class: 'btn go' }, 'Start');
  const form = h('form', { class: 'setup', onsubmit: (e) => { e.preventDefault(); begin(kind); } },
    h('div', { class: 'field' }, h('label', { for: ids.project }, 'Project'), on),
    h('div', { class: 'field' }, h('label', { for: ids.what }, flow.ask), h('div', { class: 'box' }, what)),
    ways, h('p', { class: 'stepnames' }, `Steps: ${flow.steps}.`), lacks, h('div', { class: 'acts' }, go));
  return { form, on, what, ways, lacks, begin: go };
}

function build() {
  const setups = {}, picked = {};
  const pick = ([key, name, what]) => {
    const can = key in FLOWS;
    const button = h('button', { type: 'button', class: 'pick', disabled: !can, onclick: can ? () => { open = open === key ? '' : key; missing = ''; draw(context); } : null },
      h('b', {}, name, !can && h('em', { class: 'later' }, 'Later')), h('span', {}, what));
    if (!can) return [button];
    picked[key] = button;
    setups[key] = setup(key);
    return [button, setups[key].form];
  };
  const kinds = h('div', {}, KINDS.map(([kind, flows]) => h('section', { class: 'kindrow' }, h('h2', {}, kind),
    h('div', {}, flows.length ? flows.map(pick) : h('p', { class: 'nothing' }, 'No flow here yet. Say it in your own words below.')))));

  const box = h('textarea', { id: 'start-words', rows: 2, placeholder: 'the app loses my timer when i go to the next step', oninput: () => { draft(WORDS, box.value); if (empty) { empty = false; draw(context); } } });
  onEnter(box, send);
  const where = h('select', { id: 'start-where', onchange: () => draft(WHERE, where.value) });
  const go = h('button', { type: 'submit', class: 'send' }, h('span', { 'aria-hidden': 'true' }, '↑'), h('span', { class: 'unseen' }, 'Send'));
  const foot = h('div', { class: 'start-foot' }, h('label', { class: 'unseen', for: 'start-where' }, 'Where it goes'), where, go);
  const words = h('form', { class: 'box', onsubmit: (e) => { e.preventDefault(); send(); } }, box, foot);
  const free = h('div', { class: 'free' }, h('label', { for: 'start-words' }, 'Or say it in your own words'), words);

  const none = h('div', { class: 'start-none' }, h('p', {}, 'A chat needs a project. Add one first.'),
    h('button', { type: 'button', class: 'btn', onclick: () => context.newProject() }, 'New project'));
  const wrong = h('p', { class: 'trouble', role: 'alert' });
  const fine = h('p', { class: 'fine' }, 'Whatever you choose, anything touching data, money or sign-in still asks you first.');
  parts = { kinds, picked, setups, box, where, go, foot, none, wrong, fine };
  $('start').replaceChildren(h('p', { class: 'start-here' }, 'New'), h('div', {}, h('h1', {}, 'What do you want done?'), kinds, free, none, wrong, fine));
}

export function draw(given) {
  context = given;
  // Before ae has answered, the page says what's wrong where Now would be.
  if (!context.now) return;
  if (!parts) build();
  const { kinds, picked, setups, box, where, go, foot, none, wrong, fine } = parts;
  if (box.value !== (drafts[WORDS] || '')) box.value = drafts[WORDS] || '';
  const projects = [...context.kept.projects.values()], now = JSON.stringify(projects.map((p) => [p.id, p.name]));
  if (listed !== now) { // only then, as an open list would be shut
    listed = now;
    const options = () => projects.map((p) => h('option', { value: p.id }, p.name));
    where.replaceChildren(...options());
    where.value = (context.kept.projects.has(drafts[WHERE]) ? drafts[WHERE] : projects[0]?.id) || '';
    for (const { on } of Object.values(setups)) on.replaceChildren(h('option', { value: '' }, 'Choose a project'), ...options());
  }
  const of = context.kept.projects.has(drafts[FOR]) ? drafts[FOR] : '';
  for (const [kind, { form, on, what, ways, begin: go }] of Object.entries(setups)) {
    if (what.value !== (drafts[FLOWS[kind].words] || '')) what.value = drafts[FLOWS[kind].words] || '';
    if (on.value !== of) on.value = of;
    picked[kind].setAttribute('aria-expanded', String(open === kind));
    form.hidden = open !== kind;
    what.readOnly = busy;
    on.disabled = busy;
    if (ways) ways.disabled = busy;
    go.setAttribute('aria-disabled', String(busy));
  }
  box.readOnly = busy;
  where.disabled = busy;
  go.setAttribute('aria-disabled', String(busy));
  kinds.hidden = fine.hidden = foot.hidden = !projects.length;
  none.hidden = projects.length > 0;
  const told = context.hinted || (context.down ? 'ae isn\'t running. What you wrote is kept.' : '');
  const inSetup = Boolean(open) && pressed === open;
  for (const [kind, { lacks }] of Object.entries(setups)) lacks.textContent = kind === pressed ? missing || (inSetup ? told : '') : '';
  wrong.textContent = (empty && 'There\'s nothing in it yet.') || (inSetup ? '' : told);
}

/** When the screen is left. */
export function leave() { open = ''; empty = false; missing = pressed = ''; }

export const focus = () => parts?.box.focus({ preventScroll: true });
