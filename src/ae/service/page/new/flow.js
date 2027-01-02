// A flow's parts of its chat: the steps along the top, the lines under them, a phone's two tabs, and the step's write-up
// beside the talk. `chat.js` puts them in place.

import * as api from '../api.js';
import { bullets, h, prose } from '../kit.js';
import { tryIt, wrongWith } from './design.js';
import * as says from './flow-rules.js';
import { talk } from './now-rules.js';

const looks = new Map(); // flow -> { at, see, tab }: the step that's looked at, and what a phone shows
let busy = false;

/** Which step is looked at: the one it's at, until another is picked. It goes along when the flow moves. */
function of(flow) {
  let look = looks.get(flow.flow);
  if (!look || look.at !== flow.at) looks.set(flow.flow, look = { at: flow.at, see: says.atStep(flow), tab: look?.tab || 'talk' });
  return look;
}

/** Whether what's beside the talk is an interview's "So far", which is drawn narrower than a write-up. */
export const soFar = (flow) => flow.kind === 'feature' && flow.steps[of(flow).see].block === 'interview';

export const onPane = (flow) => of(flow).tab === 'pane';

/** Whether what's shown is how far each ticket is, which takes the whole width. */
export const wide = (flow) => Boolean(says.pane(flow, of(flow).see).columns);

const tabWords = (shown) => (shown.tag === 'Skipped' ? shown.tag : shown.tab || shown.title);

const urls = new Map(); // a picture's name, which says what's in it -> its data, once it's here

/** The spot of a walkthrough that's open, so that what's written is about it. Empty for none. */
export function openPin(flow) {
  const pin = flow?.kind === 'walk' && flow.at === 'walk' && of(flow).pin;
  return pin && flow.spots?.pins.some((one) => one.id === pin) ? pin : '';
}

/** The owner taps a picture: where, in thousandths of it, so that the spot holds at any width. A key press pins the
 *  middle. */
async function tap(flow, ctx, shoot, screen, event) {
  const at = event.currentTarget.getBoundingClientRect();
  const along = (px, from, size) => (event.detail ? Math.min(1000, Math.max(0, Math.round(((px - from) / size) * 1000))) : 500);
  const body = { flow: flow.flow, shoot, screen, x: along(event.clientX, at.left, at.width), y: along(event.clientY, at.top, at.height), once: crypto.randomUUID() };
  if (busy) return;
  busy = true;
  await ctx.tell(async () => { of(flow).pin = (await api.post('flow_pin', body)).id; });
  busy = false;
  ctx.draw();
}

/** A walkthrough's screens as tabs, with the picture of the one that's picked, its pins, and what was suggested there. */
function pictured(flow, { task, screens, shoot }, ctx, part) {
  const look = of(flow), at = Math.min(look.screen || 0, screens.length - 1), shown = screens[at];
  if (shown.picture && !urls.has(shown.picture)) {
    urls.set(shown.picture, null); // asked once
    api.get('picture', { task, name: shown.picture }).then(({ url }) => { urls.set(shown.picture, url); ctx.draw(); }, () => urls.delete(shown.picture));
  }
  const url = urls.get(shown.picture);
  const tabs = h('div', { class: 'screens', role: 'group', 'aria-label': 'Screens' }, screens.map((one, i) => h('button', { type: 'button', class: 'btn',
    'data-f': `flow:screen:${i}`, 'aria-pressed': String(i === at), onclick: () => { look.screen = i; look.pin = ''; ctx.draw(); } },
    one.name, one.marked > 0 && h('small', {}, `${one.marked} marked`))));
  const mark = (pin) => {
    const dot = h('button', { type: 'button', class: 'pin', 'data-f': `flow:pin:${pin.id}`, 'aria-label': `Spot ${pin.n}`,
      'aria-pressed': String(look.pin === pin.id), onclick: () => { look.pin = look.pin === pin.id ? '' : pin.id; ctx.draw(); } }, String(pin.n));
    dot.style.left = `${pin.x / 10}%`; // set here, as the page's policy allows no style in the markup
    dot.style.top = `${pin.y / 10}%`;
    return dot;
  };
  const tapper = shoot && !ctx.down && h('button', { type: 'button', class: 'tapper', 'data-f': 'flow:tap',
    'aria-label': `Picture of ${shown.name}. Tap where something is wrong.`, onclick: (event) => tap(flow, ctx, shoot, at, event) });
  const picture = shown.why ? h('p', { class: 'muted' }, shown.why)
    : url ? h('figure', { class: 'shot small picture' }, h('img', { src: url, alt: shown.name }), tapper, shown.pins.map(mark))
      : h('p', { class: 'muted' }, url === '' ? 'ae doesn\'t have this picture any more.' : 'Getting the picture.');
  const about = openPin(flow) && h('p', { class: 'muted' }, 'What you write in the talk is about that spot. ',
    h('button', { type: 'button', class: 'underlined', 'data-f': 'flow:close_pin', onclick: () => { look.pin = ''; ctx.draw(); } }, 'Write to the lead instead'));
  // The picture can show their real data, so they know where a tap sends it before they make one.
  const sends = tapper && url && !shown.why && h('p', { class: 'muted' }, 'A tap sends this picture, with what\'s on it, to the designer and developer (your AI tool).');
  const beside = [sends, about, shown.parts.map(part)].flat(4).filter(Boolean);
  return [tabs, h('div', { class: 'spots' }, picture, beside.length > 0 && h('div', {}, beside))];
}

/** The owner's press on a step. One at a time, so that two quick ones aren't two moves. */
async function move(ctx, name, body) {
  if (busy) return;
  busy = true;
  await ctx.tell(() => api.post(name, body));
  busy = false;
}

export const pause = (flow, ctx) => flow.at && move(ctx, flow.paused ? 'flow_resume' : 'flow_pause', { flow: flow.flow });

/** A press under the write-up: an answer to the developer's question is something the owner says in the chat. */
function answer(flow, act, ctx) {
  if (act.does === 'say') return move(ctx, 'say', { conversation: flow.conversation, text: act.words, once: crypto.randomUUID() });
  if (act.does === 'choose') return move(ctx, 'flow_choose', { flow: flow.flow, reading: act.reading, choice: act.choice, once: crypto.randomUUID() });
  if (act.does === 'retry') return move(ctx, 'flow_read_again', { flow: flow.flow, reading: act.reading });
  if (act.does === 'copy_again') return move(ctx, 'flow_copy_again', { flow: flow.flow });
  if (act.does === 'retake') return move(ctx, 'flow_retake', { flow: flow.flow, shoot: act.shoot });
  if (act.does === 'pin_again') return move(ctx, 'flow_pin_again', { flow: flow.flow, pin: act.pin, once: crypto.randomUUID() });
  if (act.does === 'pick') return move(ctx, 'flow_pick', { flow: flow.flow, pick: act.pick, picked: act.picked });
  if (act.does === 'pickface') return move(ctx, 'flow_pick_face', { flow: flow.flow, pick: act.pick, face: act.face });
  if (act.does === 'walked') return move(ctx, 'flow_walked', { flow: flow.flow, once: crypto.randomUUID() });
  if (act.does === 'walk_back') return move(ctx, 'flow_back', { flow: flow.flow, block: 'walk', once: crypto.randomUUID() });
  if (act.does === 'tickets') return move(ctx, 'flow_tickets', { flow: flow.flow, shown: act.shown, once: crypto.randomUUID() });
  if (act.does === 'untickets') return move(ctx, 'flow_untickets', { flow: flow.flow, once: crypto.randomUUID() });
  if (act.does === 'draw') return move(ctx, 'flow_draw', { flow: flow.flow, once: crypto.randomUUID() });
  if (act.does === 'pick_sign') return move(ctx, 'flow_pick_sign', { flow: flow.flow, pick: act.pick, set: act.set, key: act.key, once: crypto.randomUUID() });
  if (act.does === 'pick_sign_example') {
    const { pick, goes_in, comes_out, failure } = act;
    return move(ctx, 'flow_pick_sign_example', { flow: flow.flow, pick, goes_in, comes_out, failure, once: crypto.randomUUID() });
  }
  if (act.does === 'merge') return move(ctx, 'answer', { decision: act.decision, choices: [act.choice] });
  if (act.does === 'wrong') return move(ctx, 'flow_back', { flow: flow.flow, block: 'investigate', once: crypto.randomUUID() });
  if (act.does === 'mode') return move(ctx, 'flow_mode', { flow: flow.flow, mode: act.mode, once: crypto.randomUUID() });
  if (act.does === 'design') return move(ctx, 'flow_design', { flow: flow.flow, first: act.first, seen: act.seen, once: crypto.randomUUID() });
  if (act.does === 'sign') return move(ctx, 'flow_sign', { flow: flow.flow, set: act.set, key: act.key, once: crypto.randomUUID() });
  if (act.does === 'sign_example') {
    const { goes_in, comes_out, failure } = act;
    return move(ctx, 'flow_sign_example', { flow: flow.flow, goes_in, comes_out, failure, once: crypto.randomUUID() });
  }
  if (act.does === 'try') return tryIt(ctx.kept.design_sets.get(act.set), act.key);
  if (act.does === 'file') return move(ctx, 'flow_file', { flow: flow.flow, text: act.text });
  if (act.does === 'agree') return move(ctx, 'flow_agree', { flow: flow.flow, once: crypto.randomUUID() });
  if (act.does === 'start') return move(ctx, 'flow_start', { flow: flow.flow, seen: act.seen, once: crypto.randomUUID() });
  if (act.does === 'make') return move(ctx, 'flow_wrong', { flow: flow.flow, reading: act.reading, once: crypto.randomUUID() });
  if (act.does === 'right') return move(ctx, 'flow_right', { flow: flow.flow, reading: act.reading, once: crypto.randomUUID() });
  if (act.does === 'tried') return move(ctx, 'flow_tried', { flow: flow.flow, reading: act.reading, item: act.item, how: act.how });
  if (act.does === 'face') {
    // After the interview that goes back to what's signed off, and that's where they are taken.
    if (flow.at !== 'interview') of(flow).see = flow.steps.findIndex((one) => one.block === 'design');
    return move(ctx, 'flow_face', { flow: flow.flow, face: act.face, once: crypto.randomUUID() });
  }
  return move(ctx, 'flow_skip', { flow: flow.flow, block: act.block, once: crypto.randomUUID() });
}

function press(flow, act, ctx, draw) {
  if (act.does === 'see') { of(flow).see = flow.steps.findIndex((one) => one.block === act.block); draw(); return; }
  const body = { flow: flow.flow, block: act.block, once: crypto.randomUUID() };
  if (act.does === 'skip') move(ctx, 'flow_skip', body);
  else if (act.does === 'undo') move(ctx, 'flow_back', { ...body, undo: true });
  else { of(flow).tab = 'pane'; move(ctx, 'flow_back', body); } // a phone opens what was gone back to
}

/** Looks at one step, and on a phone shows its write-up. */
export function open(flow, block, draw) {
  Object.assign(of(flow), { see: flow.steps.findIndex((one) => one.block === block), tab: 'pane' });
  draw();
}

/** What stands above the talk and the write-up. */
export function top(flow, ctx, draw, narrow) {
  const look = of(flow);
  const steps = says.bar(flow, look.see).map((one, i) => h('li', { class: `${one.state}${one.shown ? ' shown' : ''}` },
    h('button', { type: 'button', 'data-f': `step:${one.block}`, title: `${one.title}: ${one.words}`, 'aria-current': one.shown ? 'step' : null, 'aria-disabled': one.reachable ? null : 'true', onclick: () => { if (!one.reachable) return; look.see = i; draw(); } },
      h('i', { 'aria-hidden': 'true' }), h('span', {}, one.label, h('span', { class: 'unseen' }, `, ${one.words}`)))));
  const line = (note) => h('div', { class: `about-step${note.looking ? ' looking' : ''}` },
    h('span', {}, note.bold && h('b', {}, note.bold), note.text.slice(note.bold.length)),
    note.acts.length > 0 && h('span', { class: 'end' }, note.acts.filter((act) => act.does === 'see' || !ctx.down).map((act) =>
      h('button', { type: 'button', class: 'underlined', 'data-f': `flow:${act.does}`, onclick: () => press(flow, act, ctx, draw) }, act.words))));
  const tab = (name, words) => h('button', { type: 'button', 'data-f': `flowtab:${name}`, 'aria-pressed': String(look.tab === name), onclick: () => { look.tab = name; draw(); } }, words);
  return [
    h('ol', { class: 'flowsteps', 'aria-label': 'Steps' }, steps),
    flow.paused && h('div', { class: 'about-step looking' }, h('span', {}, h('b', {}, 'Paused.'), ' Nothing new starts until you continue.')),
    says.notes(flow, look.see).map(line),
    narrow && h('div', { class: 'flowtabs', role: 'group', 'aria-label': 'Show' }, tab('talk', 'Talk'), tab('pane', tabWords(says.pane(flow, look.see)))),
  ];
}

export function writeup(flow, ctx) {
  const { title, tag, text, written, lead, cause, tried, parts = [], acts, left, columns, tries, pictures, copy } = says.pane(flow, of(flow).see);
  // A design that doesn't open can't be signed off: nobody has seen it.
  const broken = (act) => ['sign', 'pick_sign'].includes(act.does) && ctx.kept.design_sets.has(act.set) && wrongWith(ctx.kept.design_sets.get(act.set), act.key);
  // A press under the write-up, or under one part of it, which `of` tells apart from the same words elsewhere.
  const pressable = (act, of = '') => (broken(act)
    ? h('button', { type: 'button', class: 'btn', disabled: true }, 'It doesn\'t open, so it can\'t be signed off')
    : h('button', { type: 'button', class: act.yes ? 'btn yes' : act.go ? 'btn go' : 'btn', 'data-f': `flow:${act.does}:${of}${act.words}`,
      'aria-pressed': act.pressed === undefined ? null : String(act.pressed), onclick: () => answer(flow, act, ctx) }, act.words));
  const part = ({ head, text: words, list, none, pre, link, open, mark, terms, acts: its, alone, ticket }) => {
    const pairs = terms?.length > 0 && h('dl', { class: 'example' }, terms.flatMap(([name, value]) => [h('dt', {}, name), h('dd', {}, value)]));
    const bits = [words && prose(words, { headings: ticket }), pairs, pre && h('pre', {}, pre), list?.length > 0 && bullets(list)].filter(Boolean);
    const shown = bits.length ? bits : none ? h('p', { class: 'muted' }, none) : null;
    const presses = its?.length > 0 && !ctx.down && h('div', { class: 'acts' }, its.map((act) => pressable(act, `${act.pick || act.pin}:`)));
    // Apart from ae's own page, which it mustn't be able to reach back to.
    const opens = open && !ctx.down && h('p', {}, h('a', { class: 'btn', href: open.url, target: '_blank', rel: 'noopener noreferrer', 'data-f': 'flow:open_copy' }, open.words));
    const all = (shown || presses || alone) && [head && h('h3', {}, head), shown, opens, link && !ctx.down &&
      h('p', {}, h('button', { type: 'button', class: 'underlined', 'data-f': `flow:${link.does}${link.pick ? `:${link.pick}` : ''}`, onclick: () => answer(flow, link, ctx) }, link.words)), presses];
    return mark && all ? h('div', { class: 'ends' }, all.flat().filter(Boolean)) : all;
  };
  // Under Build: a ticket's line, with how far it is. Its title opens the builder's chat.
  const ticket = (one) => {
    const along = one.along != null && h('span', { class: 'along', 'aria-hidden': 'true' }, h('i', {}));
    if (along) along.firstChild.style.width = `${one.along}%`; // set here, as the page's policy allows no style in the markup
    return h('li', { class: `tk${one.stuck ? ' stuck' : ''}` },
      h('b', {}, one.chat ? h('a', { href: talk(one.chat), 'data-f': `tk:${one.number}` }, one.title) : one.title), h('p', {}, one.status), along);
  };
  const column = (one) => h('section', { class: 'col', 'aria-label': one.name },
    h('h3', {}, h('span', {}, one.name), h('span', {}, String(one.items.length))),
    one.items.length > 0 ? h('ul', {}, one.items.map(ticket)) : h('p', { class: 'muted' }, one.none));
  // Under Your check: each thing to try, with what the owner says of it.
  const mark = (one, how, words) => h('button', { type: 'button', class: 'btn', 'data-f': `flow:tried:${one.n}:${how}`, 'aria-pressed': String(one.mark === how),
    onclick: () => answer(flow, { does: 'tried', reading: one.reading, item: one.n, how }, ctx) }, words);
  const thing = (one) => h('div', { class: 'onetry' }, h('p', {}, one.text),
    one.open && !ctx.down ? h('div', { class: 'acts' }, mark(one, 'works', 'Works'), mark(one, 'not', 'Not right'))
      : h('span', { class: 'muted' }, one.mark === 'not' ? 'Not right' : one.mark === 'works' ? 'Worked' : ''));
  const body = [
    copy && part(copy),
    cause && [h('h3', {}, 'What was wrong'), prose(cause), parts.every((one) => one.aside) && h('h3', {}, title)],
    written ? prose(text) : text && h('p', { class: lead ? 'lead-line' : 'muted' }, text),
    tried?.length > 0 && [h('h3', {}, 'Tried'), bullets(tried)],
    columns && h('div', { class: 'columns' }, columns.map(column)),
    tries?.length > 0 && h('div', {}, tries.map(thing)),
    pictures && pictured(flow, pictures, ctx, part),
    parts.map(part),
  ].flat(4).filter(Boolean);
  const buttons = acts.length > 0 && !ctx.down && h('footer', {}, acts.map((act) => pressable(act)),
    left && h('span', { class: 'muted' }, left));
  return [h('header', {}, h('h2', {}, title), h('span', {}, tag)), h('div', { class: 'read prose', 'data-f': `writeup:${flow.flow}:${of(flow).see}` }, body), buttons].filter(Boolean);
}
