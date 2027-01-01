// Settings, then Phone: the Mac's side of the owner's phone. Only this page can set Tailscale up, show a code and take a
// phone away. ae runs nothing until it's pressed, and what it runs is shown first.

import * as api from '../api.js';
import { h, when } from '../kit.js';
import { route } from './chat-rules.js';

const SOON = 2000, LATER = 10000; // ms. While a code shows, a phone may pair at any moment.

let page; // what `page.js` gives
let said = null, failed = '', busy = '', removed = false, timer = 0, latest = 0;

export const sig = () => [said, failed, busy, removed];
const here = () => { const at = route(location.hash); return at.view === 'settings' && at.id === 'phone'; };

function again() {
  clearTimeout(timer);
  if (here()) timer = setTimeout(read, said?.code ? SOON : LATER);
}

/** What ae has now. An answer that a later one overtook is dropped. */
async function read() {
  const mine = ++latest;
  try {
    const got = await api.get('phone');
    if (mine === latest) said = got;
  } catch { /* the page says when ae isn't running */ }
  page.draw();
  again();
}

/** As the tab is opened. */
export function look(given) {
  page = given;
  removed = false;
  failed = '';
  read();
}

async function press(name, given = {}) {
  if (busy) return;
  busy = name;
  failed = '';
  page.draw();
  try {
    const got = await api.post(name, given);
    latest += 1;
    said = got;
    if (name === 'phone_remove') removed = true;
    if (name === 'phone_pair') removed = false;
  } catch (error) { failed = error.message || 'ae isn\'t running.'; }
  busy = '';
  page.draw();
  again();
}

const button = (f, name, cls, words, given) => h('button', { type: 'button', class: cls, 'data-f': f, disabled: Boolean(busy) || page.down, onclick: () => press(name, given) }, words);
const muted = (...words) => h('p', { class: 'muted' }, words);

/** What's wrong: its first sentence as the heading, and what to do about it, which comes last, on a line of its own. */
function trouble(words) {
  const [first, ...rest] = words.split(/(?<=\.) +/);
  const todo = rest.length > 1 && rest.pop();
  return [h('p', { class: 'wrongly', role: 'alert' }, h('b', {}, first), rest.length > 0 && ` ${rest.join(' ')}`), todo && h('p', {}, todo)];
}

function setup() {
  const problem = failed || said.problem;
  const press = (words) => button('phonesetup', 'phone_setup', 'btn go', busy === 'phone_setup' ? 'Setting up…' : words);
  if (problem) return [trouble(problem), press('Try again')];
  return [
    h('p', {}, 'Your phone can reach ae over Tailscale, which only your own devices are on. It isn\'t set up yet.'),
    h('p', {}, 'This runs, once:'),
    h('pre', {}, said.command),
    muted('It\'s never opened to the internet: ae doesn\'t use Funnel.'),
    press('Set it up'),
  ];
}

/** The QR code, black on white in either mode, as a camera needs it. */
function squares(rows) {
  const NS = 'http://www.w3.org/2000/svg', side = rows.length + 8; // with the quiet border a reader goes by
  const svg = document.createElementNS(NS, 'svg'), ground = document.createElementNS(NS, 'rect'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', `-4 -4 ${side} ${side}`); svg.setAttribute('class', 'qr'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'A code for the phone\'s camera');
  svg.setAttribute('shape-rendering', 'crispEdges');
  for (const [name, value] of [['x', -4], ['y', -4], ['width', side], ['height', side], ['fill', '#fff']]) ground.setAttribute(name, value);
  path.setAttribute('fill', '#000');
  path.setAttribute('d', rows.flatMap((row, y) => [...row].map((one, x) => (one === '1' ? `M${x} ${y}h1v1h-1z` : ''))).join(''));
  svg.append(ground, path);
  return svg;
}

function code() {
  const { code: shown } = said;
  return [
    h('p', {}, 'Scan this with the phone\'s camera.'),
    squares(shown.qr),
    muted('Or open ', h('b', {}, said.address), ' on your phone and type'),
    h('p', { class: 'codebig' }, shown.code),
    muted('It works once, for 5 minutes.'),
    button('phonecancel', 'phone_cancel', 'btn quiet', 'Cancel'),
  ];
}

const day = (at) => new Date(at).toDateString() === new Date().toDateString();
const paired = (at) => (day(at) ? 'Paired today.' : `Paired ${new Date(at).toLocaleDateString('en-GB', { day: 'numeric', month: 'long' })}.`);

function phones() {
  return said.phones.length > 0 && h('ul', { class: 'phones' }, said.phones.map((one) => h('li', {},
    h('span', {}, h('b', {}, one.name), h('span', { class: 'muted' }, paired(one.paired), ' ', one.here ? 'Here now.' : `Last here at ${when(one.seen)}.`)),
    button(`phoneremove${one.id}`, 'phone_remove', 'btn', 'Remove', { id: one.id }))));
}

function ready() {
  const some = said.phones.length > 0;
  const pair = (cls, words) => button('phonepair', 'phone_pair', cls, words);
  const ran = said.ran_out && [h('p', {}, 'That code wasn\'t used in 5 minutes, so it no longer works.'), pair('btn go', 'Show a new code')];
  if (ran) return [phones(), failed && trouble(failed), ran];
  return [
    phones() || h('p', {}, removed ? 'The phone was removed. It shows nothing of your work any more.' : 'No phone is paired.'),
    failed && trouble(failed),
    pair(some ? 'btn' : 'btn go', some ? 'Pair another phone' : 'Pair a phone'),
    muted('A paired phone can see what waits for you, answer it and talk to your leads. It stays signed in until you remove it here.'),
    muted('Your Mac does the work, so it has to be awake.'),
  ];
}

export function screen(given) {
  page = given;
  if (!said) return h('div', { class: 'phoneset' }, muted('Looking at Tailscale.'));
  return h('div', { class: 'phoneset' }, said.code ? code() : said.ready ? ready() : [...setup(), phones()]);
}
