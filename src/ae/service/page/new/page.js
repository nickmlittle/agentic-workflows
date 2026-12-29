// The new Now screen and the frame around it. All of Now is one answer of /api/now, asked again when `changes` moves.
// What it says is in `now-rules.js`. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import { $, h, redraw, say } from '../kit.js';
import * as says from './now-rules.js';
import * as stopping from './stop.js';

const SETTLES = 500; // ms in which a press on an answer was meant for what was there before
const TOLD = 6000; // ms that what was just answered stays
const kept = { projects: new Map(), streams: new Map(), conversations: new Map() };
const ui = { down: '', open: new Set(), more: false, shown: new Map(), sending: new Set(), told: new Map(), hint: '' };
let now = null, rev = 0, round = 0;

/* ---- asking ae ---- */

const merge = (given) => { for (const [name, map] of Object.entries(kept)) for (const one of given[name] || []) map.set(one.id, one); };

async function load() {
  const state = await api.get('state');
  for (const map of Object.values(kept)) map.clear();
  merge(state); rev = state.rev;
  now = await api.get('now');
}

async function listen() {
  const mine = ++round;
  let ready = false;
  while (mine === round) {
    try {
      if (!ready) { await load(); ready = true; ui.down = ''; draw(); }
      const changes = await api.get('changes', { after: rev });
      if (mine !== round) return;
      if (changes.rev !== rev) { rev = changes.rev; merge(changes); now = await api.get('now'); draw(); }
    } catch (error) {
      if (mine !== round) return;
      ready = false;
      ui.down = error instanceof api.Locked ? 'locked' : 'down';
      draw();
      await new Promise((then) => { setTimeout(then, 1500); });
    }
  }
}

/** Does something in ae, and says so if it couldn't. */
async function tell(doing) {
  ui.hint = '';
  try { await doing(); return true; } catch (error) {
    ui.hint = error instanceof api.Down ? 'ae isn\'t running.' : error.message;
    say(ui.hint);
    return false;
  } finally {
    try { now = await api.get('now'); } catch { /* the loop says that it's down */ }
    draw();
  }
}

/** They've seen what there was, up to when it was asked for. */
const seen = () => (now && !ui.down && document.body.dataset.view === 'now' ? api.post('here', { at: now.at }).catch(() => {}) : Promise.resolve());

/* ---- small parts ---- */

const SHAPES = {
  plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
};
function icon(name) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), path = document.createElementNS(NS, 'path');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('class', 'ico'); svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', SHAPES[name]);
  svg.append(path);
  return svg;
}
const link = (href, f, cls, ...inside) => h('a', { href, 'data-f': f, class: cls }, ...inside);
const press = (f, run, cls, ...inside) => h('button', { type: 'button', 'data-f': f, class: cls, onclick: run }, ...inside);
const toggle = (key) => () => { if (!ui.open.delete(key)) ui.open.add(key); draw(); };
const opener = (key, cls, ...inside) => h('button', { type: 'button', 'data-f': key, class: cls, 'aria-expanded': String(ui.open.has(key)), onclick: toggle(key) }, ...inside, h('span', { class: 'chev', 'aria-hidden': 'true' }, ui.open.has(key) ? ' ⌃' : ' ⌄'));

/* ---- the list on the left ---- */

function side() {
  const view = document.body.dataset.view;
  const projects = [...kept.projects.values()];
  const rows = new Map((now?.projects || []).flatMap((p) => p.streams.map((s) => [s.id, s])));
  const waiting = new Set((now?.waits || []).map((w) => w.conversation)), waits = new Set((now?.waits || []).map((w) => w.stream).filter(Boolean));
  const talks = [...kept.conversations.values()].filter((c) => !c.attempt && !c.away);
  const row = (href, f, name, tail, needs, current) => h('li', {}, h(href ? 'a' : 'span', { class: `row${needs ? ' needs' : ''}${current ? ' on' : ''}`, 'data-f': f, href: href || null, title: name },
    needs && h('span', { class: 'dot', role: 'img', 'aria-label': 'waits for you' }), h('span', { class: 'name' }, name), tail && h('span', { class: 'tail' }, tail)));
  const finished = [...kept.streams.values()].filter((s) => s.state === 'done');
  return [
    h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' },
      h('li', {}, link(says.talk(''), 'new', 'row new', icon('plus'), h('span', { class: 'name' }, 'New'))),
      h('li', {}, press('gonow', () => go('now'), `row gonow${view === 'now' ? ' on' : ''}`, h('span', { class: 'name' }, 'Now')))),
    projects.map((p) => {
      const streams = [...kept.streams.values()].filter((s) => s.project === p.id && !['done', 'dropped'].includes(s.state)).sort((a, b) => a.place - b.place);
      // A stream's chat is under its stream, here or under "Finished", and not a second time.
      const listed = new Set(kept.streams.keys());
      const chats = talks.filter((c) => c.project === p.id && !listed.has(c.stream));
      return h('section', {}, h('h2', {}, p.name), h('ul', {},
        streams.map((s) => {
          const its = rows.get(s.id), chat = talks.find((c) => c.stream === s.id);
          return row(chat && says.talk(chat.id), `s:${s.id}`, s.title, s.state === 'planned' ? 'planning' : its ? `${its.done}/${its.total}` : '', waits.has(s.id));
        }),
        chats.map((c) => row(says.talk(c.id), `c:${c.id}`, c.title || 'Chat', '', waiting.has(c.id)))));
    }),
    h('div', { class: 'foot' },
      finished.length > 0 && [opener('finished', 'quiet', `Finished, ${finished.length}`), ui.open.has('finished') && h('ul', {}, finished.map((s) => {
        const chat = [...kept.conversations.values()].find((c) => c.stream === s.id && !c.attempt);
        return row(chat && says.talk(chat.id), `f:${s.id}`, s.title, '', false);
      }))],
      link(says.talk(''), 'today', 'quiet todays', 'Settings, backlog and the rest'),
      stopControl('side')),
  ];
}

/** Nothing to stop and nothing that a press stopped: no control. */
function stopControl(where) {
  if (!now || ui.down) return null;
  const does = (f, run, words) => press(`${f}:${where}`, () => { ui.more = false; tell(() => run(now)); }, 'underlined', words);
  return [
    stopping.toStop(now).length > 0 && does('stop', stopping.stopAll, 'Stop all work'),
    stopping.stopped(now).length > 0 && does('go', stopping.continueAll, 'Continue all work'),
  ];
}

/* ---- Now ---- */

function header() {
  const jump = () => {
    const all = [...document.querySelectorAll('[data-ask]')];
    if (!all.length) return;
    ui.at = ((ui.at ?? -1) + 1) % all.length;
    all[ui.at].scrollIntoView({ block: 'center' }); all[ui.at].focus({ preventScroll: true });
  };
  const words = says.heading(now);
  return h('header', {},
    h('h1', {}, now.waits.length ? press('jump', jump, 'jump', words) : words),
    now.done.length > 0 && h('div', { class: 'since' }, opener('since', 'quiet', h('span', { class: 'strip since', 'aria-hidden': 'true' }), `${now.done.length} done since you left`),
      ui.open.has('since') && h('div', { class: 'pop' }, says.doneBy(now).map((group) => h('section', {}, h('h3', {}, group.name), h('ul', {}, group.titles.map((title) => h('li', {}, title))))))));
}

function block(f) {
  const its = says.flight(f);
  const along = h('i');
  along.style.width = `${its.along}%`; // set here, as the page's policy allows no style in the markup
  return h('li', {}, h('a', { class: `block ${its.kind}`, href: says.work(f.task), 'data-f': `t:${f.task}` },
    h('b', {}, its.kind === 'stuck' && h('span', { 'aria-label': 'stuck' }, '! '), f.title),
    h('span', { class: 'says' }, its.says, h('span', { class: 'unseen' }, `, step ${f.step} of ${f.of}`)),
    h('span', { class: 'along', 'aria-hidden': 'true' }, along)));
}

const flights = (list) => h('ul', { class: 'blocks' }, list.map(block));

function lined(key, next) {
  return next.length > 0 && h('div', { class: 'next' },
    opener(key, 'quiet', h('span', { class: 'strips', 'aria-hidden': 'true' }, next.slice(0, 8).map(() => h('span', { class: 'strip open' }))), `${next.length} lined up`),
  );
}
const listed = (key, cls, items) => ui.open.has(key) && h('ol', { class: `list ${cls}` }, items.map((words) => h('li', {}, words)));

function stream(s) {
  const whole = says.strips(s), words = says.line(s), doneKey = `done:${s.id}`, nextKey = `next:${s.id}`;
  const done = (now.done || []).filter((one) => one.stream === s.id);
  const chat = s.chats[0];
  const paused = s.state === 'paused';
  return h('section', { class: 'goal' },
    h('div', { class: 'bar-of' },
      h('div', { class: 'stem' },
        h(chat ? 'a' : 'span', { class: 'stream', href: chat ? says.talk(chat) : null, 'data-f': `open:${s.id}` }, s.title),
        h('span', { class: 'strips', 'aria-hidden': 'true' }, whole.map((kind) => h('span', { class: `strip ${kind}` }))),
        h('div', { class: 'far' },
          done.length ? opener(doneKey, 'quiet', words.join(', ')) : h('span', {}, words.join(', ')),
          !ui.down && press(`pause:${s.id}`, () => tell(() => api.post(paused ? 'resume' : 'pause', { stream: s.id })), 'underlined', paused ? 'Continue' : 'Pause'))),
      flights(s.flight),
      lined(nextKey, s.next)),
    done.length > 0 && listed(doneKey, 'done-list', done.map((one) => one.title)),
    listed(nextKey, 'next-list', s.next.map((one) => one.title)),
    asks((w) => w.stream === s.id));
}

function fixes(p) {
  const its = p.fixes, key = `next:fixes:${p.project}`;
  return its && h('section', { class: 'goal flat' },
    h('div', { class: 'bar-of' },
      h('div', { class: 'stem' }, h('span', { class: 'stream' }, 'Small fixes'), its.done_since > 0 && h('span', { class: 'far' }, `${its.done_since} done since you left`)),
      its.flight.length ? flights(its.flight) : h('p', { class: 'idle' }, its.next.length ? 'Starts when a builder is free' : ''),
      lined(key, its.next)),
    listed(key, 'next-list', its.next.map((one) => one.title)));
}

/** The questions that belong here, and what was just answered here. */
function asks(here) {
  return [
    [...ui.told.values()].filter((told) => here(told.wait)).map((told) => h('p', { class: 'answered' }, told.words)),
    now.waits.filter((w) => here(w) && !ui.told.has(w.decision)).map(ask),
  ];
}

function facts(w) {
  const { kind, about } = w;
  const permits = kind === 'permission';
  return [
    permits && w.title && h('p', { class: 'muted' }, `For: ${w.title}`),
    permits && about.helper && h('p', { class: 'muted' }, 'A helper started it for: ', h('code', {}, about.helper)),
    permits && about.detail && h('p', {}, `Its reason: “${about.detail}”`),
    permits && about.always && w.options.some((one) => one.id === 'always') && h('p', { class: 'muted' }, `Always here: any command that starts with ${about.always}, in this project only.`),
    kind === 'trust' && h('p', {}, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'),
    about.means && h('p', {}, about.means),
    about.background && h('p', { class: 'muted' }, about.background),
    kind === 'permission' && about.where && h('p', { class: 'muted' }, `In ${about.where}`),
    kind === 'permission' && about.note && h('p', { class: 'muted' }, about.note),
    kind === 'trust' && h('pre', {}, (about.folders || []).join('\n')),
    kind === 'held' && about.why && h('p', {}, about.why),
    kind === 'folder' && h('pre', {}, says.fileNames(about).join('\n')),
  ];
}

const byLead = (w) => { const its = kept.conversations.get(w.conversation); return Boolean(its && !its.attempt); };

function ask(w) {
  if (!ui.shown.has(w.decision)) ui.shown.set(w.decision, Date.now());
  const exact = w.kind === 'permission';
  const pick = w.options.find((one) => w.pick.includes(one.id));
  const answer = (option) => async () => {
    if (ui.sending.has(w.decision) || Date.now() - ui.shown.get(w.decision) < SETTLES) return;
    ui.sending.add(w.decision);
    const done = await tell(async () => {
      await api.post('answer', { decision: w.decision, choices: [option.id] });
      ui.told.set(w.decision, { wait: w, words: `You chose “${option.label}”: ${w.title || w.question}` });
    });
    ui.sending.delete(w.decision);
    if (done) setTimeout(() => { ui.told.delete(w.decision); draw(); }, TOLD);
  };
  return h('div', { class: 'asked', 'data-ask': w.decision, tabindex: '-1', role: 'group', 'aria-label': w.question },
    h('div', { class: 'what' },
      h('h3', {}, exact ? 'May it do this?' : w.question),
      exact && h('pre', {}, w.question),
      facts(w),
      pick && says.answersHere(w) && h('p', {}, h('b', {}, `Recommended: ${pick.label}`), w.pick_why && `, ${w.pick_why}`),
      says.answersHere(w) && w.options.filter((one) => one.detail).map((one) => h('p', { class: 'muted' }, `${one.label}: ${one.detail}`))),
    h('div', { class: 'do' },
      says.answersHere(w) ? [...w.options].sort((a, b) => w.pick.includes(b.id) - w.pick.includes(a.id)).map((one) => h('button', { type: 'button', class: `btn${w.pick.includes(one.id) ? ' yes' : ''}`, 'data-f': `${w.decision}:${one.id}`, disabled: Boolean(ui.down), onclick: answer(one) }, one.label)) : link(says.lookAt(w), `look:${w.decision}`, 'btn', 'Look and answer'),
      says.answersHere(w) && link(says.talkAbout(w, byLead(w)), `talk:${w.decision}`, 'btn quiet', 'Talk about it')));
}

function project(p) {
  const ids = new Set(p.streams.map((s) => s.id));
  return h('section', { class: 'proj' }, h('h2', {}, p.name), h('div', { class: 'rows' },
    p.streams.map(stream), fixes(p), asks((w) => w.project === p.project && !ids.has(w.stream))));
}

function main() {
  if (ui.down === 'locked') return h('p', { class: 'trouble' }, 'This page has no key. Open ae again with `ae`, or from a page of it that works.');
  if (!now) return h('p', { class: 'trouble' }, ui.down ? 'ae isn\'t running.' : '');
  const shown = new Set(now.projects.map((p) => p.project));
  return [
    ui.down && h('p', { class: 'trouble' }, 'ae isn\'t running. This is how it was.'),
    header(),
    ui.hint && h('p', { class: 'trouble' }, ui.hint),
    now.projects.map(project),
    // A question in a project that has nothing else to show.
    asks((w) => !shown.has(w.project)),
    !now.projects.length && !now.waits.length && h('p', { class: 'muted' }, 'Nothing is under way.'),
  ];
}

/* ---- the phone's bar and its sheet ---- */

function tabs() {
  const view = document.body.dataset.view;
  const tab = (name, label, on, run) => press(`tab:${name}`, run, on ? 'on' : '', icon(name), h('span', {}, label));
  return [
    h('div', { class: 'bar' },
      tab('now', 'Now', view === 'now' && !ui.more, () => go('now')),
      tab('chats', 'Chats', view === 'chats' && !ui.more, () => go('chats')),
      link(says.talk(''), 'tab:backlog', '', icon('backlog'), h('span', {}, 'Backlog')),
      tab('more', 'More', ui.more, () => { ui.more = !ui.more; draw(); })),
    link(says.talk(''), 'fab', 'fab', icon('plus'), h('span', { class: 'unseen' }, 'New')),
  ];
}

const sheet = () => ui.more && [
  press('scrim', () => { ui.more = false; draw(); }, 'scrim', h('span', { class: 'unseen' }, 'Close')),
  h('div', { class: 'sheet', role: 'dialog', 'aria-label': 'More' }, stopControl('more'), link(says.talk(''), 'moretoday', '', 'Settings, backlog and the rest')),
];

function draw() {
  redraw($('side'), side());
  redraw($('main'), main());
  redraw($('tabs'), tabs());
  redraw($('more'), sheet());
  document.title = now?.waits.length ? `(${now.waits.length}) ae` : 'ae';
}

/* ---- leaving, coming back, and the start ---- */

async function go(view) {
  ui.more = false;
  if (view !== 'now') await seen();
  document.body.dataset.view = view;
  if (view === 'now' && now && !ui.down) try { now = await api.get('now'); } catch { /* the loop says so */ }
  draw();
  scrollTo(0, 0);
}

// A link away from Now: say so first, as the next page would cut the request off.
addEventListener('click', (e) => {
  const to = e.target.closest?.('a[href]');
  if (!to || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
  e.preventDefault();
  Promise.race([seen(), new Promise((then) => { setTimeout(then, 800); })]).then(() => location.assign(to.href));
});
addEventListener('keydown', (e) => { if (e.key === 'Escape' && (ui.more || ui.open.has('since'))) { ui.more = false; ui.open.delete('since'); draw(); } });
document.addEventListener('visibilitychange', async () => {
  if (document.visibilityState === 'hidden') { seen(); return; }
  if (now && !ui.down) try { now = await api.get('now'); draw(); } catch { /* the loop says so */ }
});
addEventListener('pageshow', (e) => { if (e.persisted) listen(); });

/** The kit's font is inside its style sheet as data, which the page's policy doesn't load from there. So its bytes are
 *  handed to the browser, which fetches nothing for them. */
async function font() {
  const sheetText = await (await fetch('inter.css')).text();
  const data = sheetText.match(/base64,([A-Za-z0-9+/=]+)/)?.[1];
  if (!data) return;
  const face = new FontFace('Inter Kit', Uint8Array.from(atob(data), (c) => c.charCodeAt(0)), { weight: '100 900' });
  document.fonts.add(await face.load());
}
font().catch(() => { /* the system's font does */ });

api.onKey(() => listen());
draw();
api.unlock().then(listen, () => { ui.down = 'locked'; draw(); });
