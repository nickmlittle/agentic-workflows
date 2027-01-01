'use strict';
const KEY = 'ae-393-live-plan-v4';
let store;
try { store = JSON.parse(localStorage.getItem(KEY)); } catch { /* starts afresh */ }
if (!store || !store.worlds) store = { state: 'before', worlds: {} };
// What's open, picked or asked on the screen. Not kept.
let ui;
const fresh = () => ({ open: null, picked: new Set(), panel: null, edit: null, undo: [], receipt: null, tab: 'plan', tried: null, menu: null, selecting: false, label: '', picking: null, answering: null, jumped: -1 });
ui = fresh();

const W = () => (store.worlds[store.state] ||= world(store.state));
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { /* not kept */ } };
const T = (id) => W().tickets[id];
const build = (id) => W().builds.find((b) => b.id === id);
const where = (id) => W().builds.find((b) => b.tickets.includes(id))?.id || (W().backlog.includes(id) ? 'backlog' : null);
const listOf = (key) => (key === 'backlog' ? W().backlog : key.startsWith('done:') ? W().finished.find((f) => `done:${f.id}` === key).tickets : build(key).tickets);
const started = (t) => ['building', 'review', 'stuck'].includes(t.st);
const movable = (t) => t.st === 'todo';
const LABELS = [['bug', 'bug'], ['better', 'improvement'], ['new', 'new feature']];
const labelOf = (t) => (t.kind === 'look' ? 'improvement' : LABELS.find(([k]) => k === t.kind)?.[1] || '');
const dur = (min) => (min < 60 ? `${min} min` : `${Math.floor(min / 60)} h${min % 60 ? ` ${min % 60}` : ''}`);
const total = (b) => b.tickets.reduce((s, i) => s + T(i).min, 0);
const left = (b) => b.tickets.reduce((s, i) => s + (T(i).st === 'merged' ? 0 : started(T(i)) ? Math.round(T(i).min / 2) : T(i).min || 0), 0);
const plural = (n, one = 'ticket') => `${n} ${one}${n === 1 ? '' : 's'}`;
const q = (t) => `“${t.title}”`;

// What the owner is asked about: only when the outcome or the time of a build that's running changes much.
const MUCH = (b) => Math.max(30, Math.round(b.agreed / 4));
function asks(b) {
  if (b.status !== 'building') return null;
  const gone = b.core.filter((i) => !b.tickets.includes(i) && T(i).st !== 'merged');
  if (gone.length) return { kind: 'outcome', gone };
  if (total(b) > b.agreed + MUCH(b)) return { kind: 'time', added: b.tickets.filter((i) => !b.agreedIds.includes(i) && movable(T(i))) };
  return null;
}
const held = (b, id) => asks(b)?.kind === 'time' && asks(b).added.includes(id);

/** Every change goes in at once and can be taken back. */
function change(words, fn) {
  for (const b of W().builds) if (b.seen === undefined) b.seen = signature(b);
  const before = JSON.stringify({ ...W(), chat: undefined });
  if (fn() === false) return false;
  tidy();
  ui.undo.push({ before, words });
  ui.receipt = { words, undo: true, build: ui.joined };
  ui.joined = null;
  draw();
  return true;
}
function undo() {
  const last = ui.undo.pop();
  if (!last) return;
  store.worlds[store.state] = { ...JSON.parse(last.before), chat: W().chat };
  ui.receipt = { words: `Taken back: ${last.words}` };
  ui.panel = null; ui.picked.clear();
  draw();
}
const refuse = (words) => { ui.receipt = { words, bad: true }; draw(); return false; };

const signature = (b) => b.tickets.map((i) => `${i}:${T(i).title}:${T(i).min ? 'seen' : 'new'}`).sort().join('|');

/** A follow-up with nothing left in it goes; a running build with everything merged is finished, by itself. */
function tidy() {
  const w = W();
  for (const b of [...w.builds]) {
    if (b.status === 'building' && b.tickets.length && b.tickets.every((i) => T(i).st === 'merged')) {
      w.builds.splice(w.builds.indexOf(b), 1);
      w.finished.unshift({ id: b.id, name: b.name, outcome: b.outcome, tickets: b.tickets, note: `All ${b.tickets.length} merged.` });
    } else if (!b.tickets.length) w.builds.splice(w.builds.indexOf(b), 1);
    // A build that holds something the lead hasn't reviewed is a draft, until the owner says they're done.
    else if (b.status === 'planned' && b.seen !== signature(b)) {
      b.look = b.tickets.every((i) => T(i).min) ? 'ready' : 'draft';
      if (b.look === 'draft' && b.auto) b.outcome = '';
      b.seen = signature(b);
    }
  }
}

function pull(id) {
  const w = W();
  for (const list of [w.backlog, w.dropped, ...w.builds.map((b) => b.tickets)]) {
    const at = list.indexOf(id);
    if (at >= 0) list.splice(at, 1);
  }
}
function newBuild(after) {
  const w = W(), from = after && build(after);
  const b = { id: `b${w.nextId++}`, from: from?.id, name: from ? `${from.name}: follow-up` : '', outcome: '', core: [], status: 'planned', tickets: [], agreedIds: [], agreed: 0 };
  w.builds.splice(from ? w.builds.indexOf(from) + 1 : w.builds.length, 0, b);
  return b;
}
/** Moves tickets to a build, the backlog or a new follow-up. Work that has begun stays where it is. */
function move(ids, to, { before, after, top } = {}) {
  const fit = ids.filter((i) => movable(T(i)));
  if (!fit.length) return refuse('Nothing moved: work on it has begun, or it\'s merged. “Stop and move to follow-up” is the way for started work.');
  const skipped = ids.length - fit.length;
  const name = to === 'new' ? 'a follow-up' : to === 'backlog' ? 'the backlog' : build(to).name;
  const what = fit.length === 1 ? q(T(fit[0])) : plural(fit.length);
  return change(to === 'new' && !after ? `Put ${what} in a new build.` : `Moved ${what} to ${name}.${skipped ? ` ${skipped} stayed, as work has begun.` : ''}`, () => {
    const b = to === 'new' ? newBuild(after) : null;
    const key = b ? b.id : to;
    for (const i of fit) {
      pull(i);
      const list = listOf(key);
      let at = before ? list.indexOf(before) : top ? 0 : list.length;
      if (at < 0) at = list.length;
      list.splice(at, 0, i);
    }
    if (b) { b.name ||= fit.length === 1 ? T(fit[0]).title : 'New build'; rename(build(after), b); }
    if (!b && to !== 'backlog') build(to).name ||= T(fit[0]).title;
    ui.joined = to !== 'backlog' && !b && build(to).status === 'building' && fit.some((i) => !T(i).min) ? to : null;
    ui.open = null; ui.menu = null;
    ui.picked.clear();
  });
}
/** After a split, the lead names both by what's now in them. Here it only knows the new features. */
function rename(from, to) {
  if (!from || !to.tickets.every((i) => T(i).kind === 'new') || from.tickets.some((i) => T(i).kind === 'new')) return;
  Object.assign(to, { name: 'New features', outcome: 'Shoppers can save, give and review products.' });
  if (from.name === 'New look and new features') Object.assign(from, { name: 'New look', outcome: LOOK_OUTCOME, core: from.tickets.includes(104) ? [104] : [] });
}
function toTop(id) {
  const list = listOf(where(id));
  change(`Moved ${q(T(id))} to the top.`, () => { list.splice(list.indexOf(id), 1); const first = list.findIndex((i) => movable(T(i))); list.splice(first < 0 ? list.length : first, 0, id); });
}
function step(id, by) {
  const key = where(id), list = listOf(key), at = list.indexOf(id), to = at + by;
  if (!movable(T(id)) || to < 0 || to >= list.length) return;
  change(`Moved ${q(T(id))} ${by < 0 ? 'up' : 'down'}.`, () => { list.splice(at, 1); list.splice(to, 0, id); });
}
/** The build that was split off this one. Never another one that only happens to come next. */
const followUp = (id) => W().builds.find((b) => b.from === id && b.status === 'planned');
function stopToFollow(id) {
  const t = T(id), key = where(id);
  if (t.merging) return refuse(`Couldn't stop ${q(t)}: it's merging right now. Nothing changed. In a minute it shows as merged.`);
  const own = followUp(key);
  change(`Stopped ${q(t)} and moved it to ${own ? own.name : `${build(key).name}: follow-up`}. The half-built code is kept.`, () => {
    const to = own || newBuild(key);
    if (!own) Object.assign(to, { outcome: `You get: ${t.title}.`, auto: true });
    pull(id); to.tickets.unshift(id); Object.assign(t, { st: 'todo', paused: false, kept: true }); delete t.why;
    fill(build(key));
  });
}
const drop = (id) => change(`Dropped ${q(T(id))}.`, () => { pull(id); W().dropped.unshift(id); });
const startBuild = (b) => change(`Started ${b.name}. It needs nothing from you until it's built.`, () => {
  Object.assign(b, { status: 'building', agreedIds: [...b.tickets], agreed: total(b) });
  fill(b);
});
function fill(b) {
  if (b.paused) return;
  let going = b.tickets.filter((i) => started(T(i)) && T(i).st !== 'stuck').length;
  for (const i of b.tickets) if (going < 2 && movable(T(i)) && T(i).min && !held(b, i)) { T(i).st = 'building'; going++; }
}
/** The prototype's own button: time passes. */
function later() {
  if (W().hold) { W().hold = false; return draw(); }
  const all = W().builds.filter((x) => x.status === 'building'), going = all.filter((x) => !x.paused);
  if (!going.length) { ui.receipt = { words: all.length ? 'Paused, so nothing moves on.' : 'Nothing is being built.' }; return draw(); }
  for (const i of going.flatMap((b) => b.tickets)) {
    const t = T(i);
    if (t.paused) continue;
    if (t.st === 'review') { t.st = 'merged'; t.merging = false; } else if (t.st === 'building') t.st = 'review';
    else if (t.st === 'stuck') { t.st = 'review'; delete t.why; }
  }
  going.forEach(fill); tidy();
  ui.undo = []; ui.receipt = { words: 'Time passed. Earlier changes can no longer be taken back.' };
  draw();
}

/** Finishes a build here: what's merged stays, and the rest goes where they choose. */
function finish(b, to) {
  const rest = b.tickets.filter((i) => T(i).st !== 'merged');
  const merged = b.tickets.filter((i) => T(i).st === 'merged');
  change(`${merged.length ? 'Finished' : 'Cancelled'} ${b.name}. ${plural(rest.length)} went ${to === 'follow' ? 'into a follow-up' : 'to the top of the backlog'}.`, () => {
    for (const i of rest) { if (started(T(i))) T(i).kept = true; T(i).st = 'todo'; delete T(i).why; T(i).merging = false; }
    if (to === 'follow' && rest.length) { const f = newBuild(b.id); f.tickets = rest; f.outcome = b.outcome; f.look = 'ready'; } else W().backlog.unshift(...rest);
    W().builds.splice(W().builds.indexOf(b), 1);
    if (merged.length) W().finished.unshift({ id: b.id, name: b.name, outcome: b.outcome, tickets: merged, note: `${merged.length} merged. ${rest.length} ${to === 'follow' ? 'went into a follow-up' : 'went back to the backlog'}.` });
    ui.panel = null;
  });
}

// ---- The screen ----
function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith('on')) e[k] = v; else if (k === 'class') e.className = v; else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.flat(5).filter((x) => x !== null && x !== undefined && x !== false));
  return e;
}
const btn = (words, onclick, cls = '', f) => h('button', { type: 'button', class: `btn ${cls}`, onclick, 'data-f': f || words }, words);
const link = (words, onclick, f) => h('button', { type: 'button', class: 'link', onclick, 'data-f': f || words }, words);
function svg(st) {
  const paths = { merged: 'M2 6.5l3 3 5-6', todo: '', building: 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5', review: 'M6 1.5a4.5 4.5 0 1 1-4.5 4.5', stuck: '', paused: 'M4 2v8M8 2v8' };
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 12 12'); s.setAttribute('class', 'mark'); s.setAttribute('aria-hidden', 'true');
  s.innerHTML = st === 'todo' ? '<circle cx="6" cy="6" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/>' : st === 'stuck' ? '<path d="M6 2v5M6 10v.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>' : `<path d="${paths[st]}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  return s;
}
const ALONG = { building: 30, review: 65, stuck: 45 };
const STEP = { building: 'Build', review: 'Review', stuck: 'Stuck in Build' };

function words(t, b) {
  if (b && held(b, t.id)) return 'Waits for your yes';
  if (b?.status === 'building' && movable(t) && !t.min) return b.reviewing ? 'Being reviewed' : 'Not reviewed yet';
  if (t.st === 'merged') return t.tried === 'ok' ? 'Merged, looks right' : t.tried === 'no' ? 'Merged, a fix is lined up' : 'Merged';
  if (started(t)) return t.paused ? 'Paused by you' : t.merging ? 'Merging' : STEP[t.st];
  return t.min ? `${dur(t.min)}${t.level === 'risky' ? ' · risky' : ''}` : '';
}

function row(id, key) {
  const t = T(id), b = key === 'backlog' ? null : build(key), open = ui.open === id;
  const can = movable(t), mark = t.paused ? 'paused' : held(b || {}, id) ? 'todo' : t.st;
  const quick = t.st === 'merged' && !t.tried ? btn('Try it', () => { ui.open = id; ui.tried = id; draw(); }, '', `try${id}`)
    : !b && !ui.selecting ? (W().builds.length ? h('span', { class: 'hover' }, menu(`add${id}`, `Add ${t.title} to a build`, [...W().builds.map((x) => [x.name, () => move([id], x.id), `add${id}-${x.id}`]), ['A new build', () => move([id], 'new'), `add${id}-new`]], 'Add to…'))
      : btn('Start a build', () => move([id], 'new'), 'hover', `add${id}`)) : null;
  const el = h('li', { class: `row ${t.st}${open ? ' open' : ''}`, 'data-id': id },
    h('div', { class: 'line', draggable: can ? 'true' : null,
      ondragstart: (e) => { e.dataTransfer.setData('text/plain', String(id)); e.dataTransfer.effectAllowed = 'move'; },
      ondragover: (e) => { e.preventDefault(); el.classList.add('drop-here'); }, ondragleave: () => el.classList.remove('drop-here'),
      ondrop: (e) => { e.preventDefault(); e.stopPropagation(); const from = Number(e.dataTransfer.getData('text/plain')); if (from && from !== id) move([from], key, { before: id }); } },
      h('span', { class: `grip${can ? ' can' : ''}`, 'aria-hidden': 'true' }, '⠿'),
      ui.selecting && h('label', { class: 'pick' }, h('input', { type: 'checkbox', 'aria-label': `Select ${t.title}`, 'data-f': `sel${id}`, checked: ui.picked.has(id), disabled: !can,
        title: can ? null : 'Work on it has begun, so it can\'t be moved', onchange: (e) => { e.target.checked ? ui.picked.add(id) : ui.picked.delete(id); draw(); } })),
      h('button', { type: 'button', class: 'name', 'data-f': `t${id}`, 'aria-expanded': String(open),
        onclick: () => { if (ui.selecting && can) { ui.picked.has(id) ? ui.picked.delete(id) : ui.picked.add(id); } else { ui.open = open ? null : id; ui.edit = null; ui.tried = null; } ui.menu = null; draw(); },
        onkeydown: (e) => { if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); step(id, e.key === 'ArrowUp' ? -1 : 1); } } },
        svg(mark), t.title, h('span', { class: 'tag' }, [labelOf(t), t.by === 'ae' ? 'added by ae' : '', t.kept && t.st === 'todo' ? 'stopped part-way' : ''].filter(Boolean).join(' · '))),
      h('span', { class: 'words' }, words(t, b)),
      h('span', { class: 'quick' }, quick),
      started(t) && h('span', { class: 'along', 'aria-hidden': 'true' }, Object.assign(h('i'), { style: `width:${ALONG[t.st]}%` }))),
    t.st === 'stuck' && !open && h('p', { class: 'more small', style: 'color:var(--bad)' }, t.why),
    open && details(t, key, b));
  return el;
}

function details(t, key, b) {
  if (ui.edit?.id === t.id) return editor(t, key);
  const w = W(), list = listOf(key), at = list.indexOf(t.id);
  const parts = [h('p', {}, t.text), t.why && h('p', { style: 'color:var(--bad)' }, t.why),
    t.kept && t.st === 'todo' && h('p', { class: 'muted small' }, 'Stopped part-way. The half-built code is kept. For now, building it again starts afresh.')];
  if (t.st === 'merged') {
    if (ui.tried === t.id) parts.push(h('div', { class: 'tried' }, h('b', {}, `${t.title}, as merged`), h('div', { class: 'fake' }), h('div', { class: 'fake', style: 'width:70%' }), h('p', { class: 'muted small' }, 'Here the real app opens a copy to try.'),
      h('div', { class: 'acts' }, btn('Looks right', () => change(`${q(t)} looks right.`, () => { t.tried = 'ok'; ui.tried = null; })),
        btn('Not right', () => change(`A fix for ${q(t)} is next in line.`, () => {
          const fix = { id: w.nextId++, title: `Fix: ${t.title}`, kind: 'bug', min: 20, text: 'From your try. Say what\'s wrong in the chat.', level: 'everyday', st: 'todo' };
          w.tickets[fix.id] = fix; t.tried = 'no'; ui.tried = null;
          let to = w.builds.find((x) => x.status === 'building'); if (!to) { w.backlog.unshift(fix.id); return; }
          const first = to.tickets.findIndex((i) => movable(T(i))); to.tickets.splice(first < 0 ? to.tickets.length : first, 0, fix.id); to.agreedIds.push(fix.id); to.agreed += 20;
        })))));
    parts.push(h('p', { class: 'muted small' }, 'Merged, so it can\'t be taken out. If it\'s wrong, say “Not right” and it becomes a fix.'),
      ui.tried !== t.id && h('div', { class: 'acts' }, btn('Try it', () => { ui.tried = t.id; draw(); })));
  } else if (started(t)) {
    parts.push(h('p', { class: 'muted small' }, 'Work has begun. Stopping it keeps the half-built code, but building it again starts afresh.'),
      h('div', { class: 'acts' }, btn(`Stop and move to ${followUp(key)?.name || `${b.name}: follow-up`}`, () => stopToFollow(t.id), '', 'stopmove'),
        menu(`m${t.id}`, `More for ${t.title}`, [
          [t.paused ? 'Continue' : 'Pause', () => change(`${t.paused ? 'Continued' : 'Paused'} ${q(t)}.`, () => { t.paused = !t.paused; }), 'pause'],
          ['Edit words', () => { ui.edit = { id: t.id, mode: 'edit' }; draw(); }, 'editw']])));
  } else {
    const next = b && w.builds[w.builds.indexOf(b) + 1];
    const below = b ? list.slice(at).filter((i) => movable(T(i))) : [];
    const places = [
      ...w.builds.filter((x) => x.id !== key).map((x) => [x.name, () => move([t.id], x.id), `to${x.id}`]),
      b && !next && list.length > 1 && ['A follow-up build', () => move([t.id], 'new', { after: key }), 'tonext'],
      !b && ['A new build', () => move([t.id], 'new'), 'tonew'],
      b && ['Backlog', () => move([t.id], 'backlog', { top: true }), 'toback'],
    ];
    parts.push(h('div', { class: 'acts' },
      btn('Edit', () => { ui.edit = { id: t.id, mode: 'edit' }; draw(); }),
      menu(`v${t.id}`, `Move ${t.title}`, places, b ? 'Move' : 'Add to'),
      menu(`m${t.id}`, `More for ${t.title}`, [
        at > list.findIndex((i) => movable(T(i))) && ['Move to top', () => toTop(t.id), 'top'],
        at > 0 && ['Move up', () => step(t.id, -1), 'up'],
        at < list.length - 1 && ['Move down', () => step(t.id, 1), 'down'],
        ['Split in two', () => { ui.edit = { id: t.id, mode: 'split' }; draw(); }, 'split'],
        b && at > 0 && below.length > 1 && [`Split the build here (${below.length} go on)`, () => move(below, 'new', { after: key }), 'here'],
        ...LABELS.filter(([k]) => k !== t.kind).map(([k, n]) => [`Label: ${n}`, () => change(`${q(t)} is now labelled ${n}.`, () => { t.kind = k; }), `lb${k}`]),
        t.min && [`Make it ${t.level === 'risky' ? 'everyday' : 'risky'}`, () => change(`${q(t)} is now ${t.level === 'risky' ? 'everyday' : 'risky'}.`, () => { t.level = t.level === 'risky' ? 'everyday' : 'risky'; }), 'level'],
        ['Drop', () => drop(t.id), 'drop']])));
  }
  return h('div', { class: 'more' }, parts);
}

/** How many words differ. The real lead judges what a change does to the work; here a word or two is small. */
function wordsChanged(a, b) {
  const count = new Map();
  for (const [text, by] of [[a, 1], [b, -1]]) for (const w of text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || []) count.set(w, (count.get(w) || 0) + by);
  return [...count.values()].reduce((s, n) => s + Math.abs(n), 0);
}
function editor(t, key) {
  const split = ui.edit.mode === 'split';
  const name = h('input', { class: 'field', value: split ? `${t.title}: first part` : t.title, 'aria-label': 'Title', 'data-f': 'etitle' });
  const text = h('textarea', { class: 'field', rows: 3, 'aria-label': split ? 'Second part\'s title' : 'What it does', 'data-f': 'etext' });
  text.value = split ? `${t.title}: the rest` : t.text;
  const ok = () => {
    const one = name.value.trim(), two = text.value.trim();
    if (!one || (split && !two)) { name.style.borderColor = 'var(--bad)'; return refuse(split ? 'Both parts need a title.' : 'A ticket needs a title.'); }
    ui.edit = null;
    if (!split) {
      // Only a change that could alter the work or its time is reviewed again, and only this ticket.
      const again = build(key)?.status === 'planned' && t.min && wordsChanged(`${t.title} ${t.text}`, `${one} ${two}`) > 2;
      const said = again ? ' That changes the work, so this ticket needs a new review.' : build(key)?.status === 'planned' && t.min ? ' A small change, so no new review.' : '';
      return change(`Changed ${q({ title: one })}.${started(t) ? ' Its builder has the new words.' : said}`, () => { if (again) { t.was = t.min; t.min = null; } t.title = one; t.text = two; });
    }
    change(`Split into “${one}” and “${two}”.`, () => {
      const half = t.min && Math.max(10, Math.round(t.min / 2)), n = { ...t, id: W().nextId++, title: two, min: t.min && t.min - half };
      W().tickets[n.id] = n; t.title = one; t.min = half;
      const list = listOf(key); list.splice(list.indexOf(t.id) + 1, 0, n.id);
      const b = build(key); if (b?.agreedIds.includes(t.id)) b.agreedIds.push(n.id);
    });
  };
  return h('div', { class: 'more' }, h('label', {}, h('span', { class: 'muted small' }, split ? 'First part' : 'Title'), name), h('label', {}, h('span', { class: 'muted small' }, split ? 'Second part' : 'What it does'), text),
    h('div', { class: 'acts' }, btn(split ? 'Split' : 'Save', ok, 'go'), btn('Not now', () => { ui.edit = null; draw(); }, 'quiet')));
}

const rows = (ids, key, none) => h('ul', { class: 'rows', 'aria-label': 'Tickets',
  ondragover: (e) => { e.preventDefault(); }, ondrop: (e) => { e.preventDefault(); const from = Number(e.dataTransfer.getData('text/plain')); if (from) move([from], key); } },
  ids.length ? ids.map((i) => row(i, key)) : h('li', { class: 'empty' }, none));

function question(b) {
  const ask = asks(b);
  if (!ask) return null;
  const next = W().builds[W().builds.indexOf(b) + 1];
  if (ask.kind === 'time') {
    const extra = total(b) - b.agreed;
    return h('div', { class: 'panel' }, h('h3', {}, h('span', { class: 'needsdot' }), `${b.name} takes ${dur(extra)} longer. Keep it all in this build?`),
      h('p', {}, `${plural(ask.added.length)} more than you agreed to: ${ask.added.map((i) => T(i).title).join(', ')}. The rest carries on meanwhile.`),
      h('p', {}, h('b', {}, 'Recommended: keep them here. '), 'Without them the new checkout can\'t ship.'),
      h('div', { class: 'acts' },
        btn(`Keep, about ${dur(total(b))}`, () => change(`${b.name} is agreed at ${dur(total(b))}.`, () => { b.agreed = total(b); b.agreedIds = [...b.tickets]; fill(b); }), 'yes', 'keep'),
        btn(next ? 'Put them in the next build' : 'Put them in a follow-up', () => move(ask.added, next ? next.id : 'new', { after: b.id, top: true })),
        btn('Talk about it', () => talk(), 'quiet')));
  }
  const what = ask.gone.map((i) => T(i).title).join(', ');
  return h('div', { class: 'panel' }, h('h3', {}, h('span', { class: 'needsdot' }), `Without “${what}”, is the outcome still right?`),
    h('p', {}, `You agreed to: “${b.outcome}” That isn't met without it. The rest carries on.`),
    h('p', {}, h('b', {}, 'Recommended: change the outcome '), 'to “Every page up to the basket has the new look”, and build checkout next.'),
    h('div', { class: 'acts' },
      btn('Change the outcome', () => change(`Changed what ${b.name} delivers.`, () => { b.outcome = 'Every page up to the basket has the new look.'; b.core = []; b.agreed = total(b); }), 'yes', 'newout'),
      btn('Put it back', () => move(ask.gone, b.id), '', 'putback'),
      btn('Talk about it', () => talk(), 'quiet')));
}

function panel(b) {
  const p = ui.panel;
  if (p?.b !== b.id) return null;
  const shut = () => { ui.panel = null; draw(); };
  if (p.kind === 'finish') {
    const n = (f) => b.tickets.filter((i) => f(T(i))).length;
    const merged = n((t) => t.st === 'merged'), going = n(started), rest = n(movable);
    const choice = (v, words_) => h('label', {}, h('input', { type: 'radio', name: 'to', value: v, checked: p.to === v, 'data-f': `to-${v}`, onchange: () => { p.to = v; } }), words_);
    return h('div', { class: 'panel' }, h('h3', {}, merged ? `Finish ${b.name} here?` : `Cancel ${b.name}?`),
      h('p', {}, [merged ? `${plural(merged)} merged, and stay merged.` : 'Nothing has merged.', going ? `${plural(going)} being built ${going === 1 ? 'is' : 'are'} stopped, with the work kept.` : '', rest ? `${plural(rest)} not started.` : ''].filter(Boolean).join(' ')),
      h('div', {}, h('p', { class: 'muted small' }, `What's left, ${plural(going + rest)}, goes`), choice('backlog', 'to the top of the backlog'), choice('follow', 'into a follow-up build, on the same design')),
      h('div', { class: 'acts' }, btn(merged ? 'Finish here' : 'Cancel the build', () => finish(b, p.to), 'go', 'dofinish'), btn('Keep it as it is', shut, 'quiet')));
  }
  const waiting = W().builds.reduce((s, x) => s + x.tickets.filter((i) => movable(T(i))).length, 0);
  const going = W().builds.reduce((s, x) => s + x.tickets.filter((i) => started(T(i))).length, 0);
  return h('div', { class: 'panel' }, h('h3', {}, 'Change the design?'),
    h('p', {}, `${plural(waiting)} not started, in ${plural(W().builds.length, 'build')}, wait until you sign off the new one. ${going ? `${plural(going)} being built finish on the old one. ` : ''}Merged work stays.`),
    h('div', { class: 'acts' }, btn('Change the design', () => change('The designer has it. Builds wait for your sign-off.', () => { W().redesign = true; for (const x of W().builds) x.paused = true; ui.panel = null; })), btn('Keep the design', shut, 'quiet')));
}

function buildView(b, index) {
  const w = W(), running = b.status === 'building', ts = b.tickets.map(T);
  const merged = ts.filter((t) => t.st === 'merged').length;
  const status = running ? `${merged} of ${ts.length} merged · about ${dur(left(b))} left${b.paused ? ' · paused' : ''}`
    : status_(b, index, ts);
  const name = ui.edit?.build === b.id ? null : h('h2', {}, b.name);
  let head;
  if (ui.edit?.build === b.id) {
    const n = h('input', { class: 'field', value: b.name, 'aria-label': 'Build\'s name', 'data-f': 'bname' });
    const o = h('input', { class: 'field', value: b.outcome, 'aria-label': 'What it delivers', 'data-f': 'bout' });
    head = h('div', { class: 'panel' }, n, o, h('div', { class: 'acts' }, btn('Save', () => { const one = n.value.trim(); ui.edit = null; if (one) change(`Renamed to ${one}.`, () => { b.name = one; b.outcome = o.value.trim() || b.outcome; }); else draw(); }, 'go'), btn('Not now', () => { ui.edit = null; draw(); }, 'quiet')));
  }
  const toReview = running && !b.reviewing ? ts.filter((t) => movable(t) && !t.min).length : 0;
  const cancel = () => { ui.panel = { b: b.id, kind: 'finish', to: 'backlog' }; draw(); };
  return h('section', { class: 'group', 'aria-label': b.name, 'data-b': b.id },
    h('div', { class: 'ghead' }, name, h('span', { class: 'count' }, status), h('span', { class: 'gap' }), h('span', { class: 'acts' },
      !running && !w.redesign && w.design && b.look === 'ready' && link('Design', () => { ui.receipt = { words: 'In the app this opens the signed-off design “New look”.' }; draw(); }, `design${b.id}`),
      !running && !w.redesign && nextStep(b, index === 0 && !w.builds.some((x) => x.status === 'building') && !w.finished.length),
      toReview > 0 && btn(`Review ${toReview} new`, () => { b.reviewing = true; draw(); }, 'go', `done${b.id}`),
      running && !w.redesign && !toReview && btn(b.paused ? 'Continue' : 'Pause', () => change(`${b.paused ? 'Continued' : 'Paused'} ${b.name}.`, () => { b.paused = !b.paused; if (!b.paused) fill(b); }), '', `pause${b.id}`),
      menu(`b${b.id}`, `More for ${b.name}`, [
        toReview > 0 && [b.paused ? 'Continue' : 'Pause', () => change(`${b.paused ? 'Continued' : 'Paused'} ${b.name}.`, () => { b.paused = !b.paused; if (!b.paused) fill(b); }), `pause${b.id}`],
        ['Rename', () => { ui.edit = { build: b.id }; draw(); }, `ren${b.id}`],
        w.design && ['Open the design', () => { ui.receipt = { words: 'In the app this opens the signed-off design “New look”.' }; draw(); }, `open${b.id}`],
        w.design && !w.redesign && ['Change the design', () => { ui.panel = { b: b.id, kind: 'design' }; draw(); }, `des${b.id}`],
        [merged ? 'Finish here' : 'Cancel build', cancel, `fin${b.id}`]]))),
    head,
    (running || merged > 0) && h('div', { class: 'blocks', role: 'img', 'aria-label': `${merged} of ${ts.length} merged` }, ts.map((t) => h('i', { class: held(b, t.id) ? 'held' : t.st }))),
    !head && (reason(b) && !running ? h('p', { class: 'outcome' }, reason(b)) : b.outcome && h('p', { class: 'outcome' }, b.outcome)),
    !running && answerBox(b),
    w.redesign && h('p', { class: 'design' }, 'The design is being changed. This build waits for your sign-off.'),
    panel(b), question(b),
    rows(b.tickets, b.id, 'No tickets.'), picker(b));
}

function plan() {
  const w = W();
  if (!w.builds.length && !w.backlog.length && !w.finished.length) {
    return h('div', { class: 'blank' }, h('h2', {}, 'Nothing in the backlog'), h('p', { class: 'muted' }, 'Jot an idea, or tell the lead what you want.'));
  }
  return [
    w.builds.map(buildView),
    h('section', { class: 'group', 'aria-label': 'Backlog' },
      h('div', { class: 'ghead' }, h('h2', {}, 'Backlog'), h('span', { class: 'count' }, `${plural(w.backlog.length)}, most wanted first`), h('span', { class: 'gap' })),
      h('p', { class: 'design' }, 'Not in a build. Nothing here starts by itself.'),
      rows(w.backlog, 'backlog', 'Nothing waits here.')),
    w.finished.length > 0 && h('section', { class: 'group' }, w.finished.map((f, i) => h('details', { open: i === 0 && (store.state === 'done' || store.state === 'partly') },
      h('summary', {}, h('b', {}, `${f.name}, finished. `), h('span', { class: 'muted' }, f.note)),
      h('p', { class: 'outcome' }, f.outcome), rows(f.tickets, `done:${f.id}`, '')))),
    w.dropped.length > 0 && h('section', { class: 'group' }, h('details', {}, h('summary', { class: 'muted' }, `Dropped, ${w.dropped.length}`),
      h('ul', { class: 'rows' }, w.dropped.map((i) => h('li', { class: 'row' }, h('div', { class: 'more' }, h('div', { class: 'acts' }, h('span', {}, T(i).title), link('Put back', () => change(`Put ${q(T(i))} back.`, () => { pull(i); w.backlog.push(i); }), `back${i}`)))))))),
  ];
}
/** Jot an idea: a title, and a label if you like. The lead looks at it once it's in a build. */
function adder() {
  const input = h('input', { type: 'text', class: 'field', placeholder: 'Jot an idea', 'aria-label': 'New ticket', 'data-f': 'newticket', autocomplete: 'off' });
  const picks = LABELS.map(([k, n]) => h('button', { type: 'button', class: 'btn', 'data-k': k, 'data-f': `new${k}`, 'aria-pressed': String(ui.label === k),
    onclick: () => { ui.label = ui.label === k ? '' : k; picks.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.k === ui.label))); } }, n));
  return h('form', { class: 'adder', onsubmit: (e) => {
    e.preventDefault();
    const title = input.value.trim(), kind = ui.label;
    if (!title) return input.focus();
    input.value = ''; ui.label = '';
    change(`Added “${title}” to the backlog.`, () => { const w = W(), id = w.nextId++; w.tickets[id] = { id, title, kind, min: null, text: 'No words yet.', level: 'everyday', st: 'todo' }; w.backlog.push(id); });
  } }, h('div', { class: 'jot' }, input, h('button', { class: 'btn', 'data-f': 'addticket' }, 'Add')),
    h('div', { class: 'labels', role: 'group', 'aria-label': 'Label, if you like' }, picks));
}

function selbar() {
  const w = W(), ids = [...ui.picked].filter((i) => where(i));
  if (!ids.length) return null;
  // In the order they stand on the page.
  const order = [...w.builds.flatMap((b) => b.tickets), ...w.backlog].filter((i) => ids.includes(i));
  const from = where(order[0]);
  const news = [...w.builds.flatMap((b) => b.tickets)].filter((i) => T(i).kind === 'new' && movable(T(i)) && where(i) === from);
  return h('div', { class: 'selbar', role: 'group', 'aria-label': 'Selected' },
    h('b', {}, `${order.length} selected`),
    btn(from === 'backlog' ? 'Make a new build' : 'Move to a follow-up', () => move(order, 'new', { after: from === 'backlog' ? w.builds.at(-1)?.id : from }), 'go', 'selnew'),
    w.builds.filter((b) => order.some((i) => where(i) !== b.id)).map((b) => btn(`To ${b.name}`, () => move(order, b.id), '', `sel-${b.id}`)),
    order.some((i) => where(i) !== 'backlog') && btn('To backlog', () => move(order, 'backlog', { top: true }), '', 'selback'),
    from !== 'backlog' && news.length > ids.length && link(`Select all ${news.length} new features`, () => { news.forEach((i) => ui.picked.add(i)); draw(); }, 'selallnew'),
    link('Clear', () => { ui.picked.clear(); draw(); }, 'selclear'));
}

// A few more things, behind one press.
function menu(key, label, items, words_) {
  const list = items.filter(Boolean), open = ui.menu === key;
  if (!list.length) return null;
  return h('span', { class: 'menu' },
    h('button', { type: 'button', class: `btn${words_ ? '' : ' quiet dots'}`, 'aria-label': label, 'aria-haspopup': 'true', 'aria-expanded': String(open), 'data-f': key,
      onclick: () => { ui.menu = open ? null : key; draw(); } }, words_ || '⋯'),
    open && h('span', { class: 'drop', role: 'group', 'aria-label': label }, list.map(([n, fn, f]) => h('button', { type: 'button', 'data-f': f, onclick: () => { ui.menu = null; fn(); draw(); } }, n))));
}
const small = (t) => { t.min ||= 30; t.kind ||= 'better'; };
const isBig = (t) => !t.min && (t.kind === 'new' || /\b(and|all|whole|redo|rebuild)\b/i.test(t.title));
const isUnclear = (t) => !t.min && (t.title.trim().split(/\s+/).length < 2);
/** What the lead comes back with. Here it goes by the label and the words; the real lead reads the code. */
function looked(b) {
  // A ticket that was reviewed before and then changed is only timed again.
  for (const i of b.tickets) if (!T(i).min && T(i).was) { T(i).min = T(i).was + 15; delete T(i).was; }
  const ts = b.tickets.map(T), say = (text) => W().chat.push({ who: 'lead', text });
  if (ts.some(isUnclear)) { b.look = 'question'; say(`What should change about “${ts.find(isUnclear).title}”? The title alone doesn't say, so nothing can start yet.`); }
  else if (ts.some(isBig)) { b.look = 'plan'; say(`“${ts.find(isBig).title}” is more than one piece of work: a screen, saving it and an email. It needs a plan first.`); }
  else {
    ts.forEach(small);
    b.look = 'ready'; b.seen = signature(b);
    if (!b.outcome) b.auto = true;
    if (!b.outcome) b.outcome = ts.length === 1 ? `You get: ${ts[0].title}.` : `You get ${ts.length} changes: ${ts.map((t) => t.title).join(', ')}.`;
  }
}
function planned(b) {
  for (const id of [...b.tickets]) {
    const t = T(id);
    if (t.min) continue;
    const title = t.title;
    Object.assign(t, { title: `${title}: the screen`, min: 60, kind: t.kind || 'new' });
    for (const [more, min] of [['saving it', 45], ['the email', 30]]) {
      const n = { ...t, id: W().nextId++, title: `${title}: ${more}`, min };
      W().tickets[n.id] = n; b.tickets.splice(b.tickets.indexOf(id) + 1, 0, n.id);
    }
    b.outcome ||= `You get: ${title}, from its screen to the email it sends.`;
  }
  b.look = 'ready'; b.seen = signature(b);
  W().chat.push({ who: 'lead', text: `I've planned ${b.name}: ${plural(b.tickets.length)}, about ${dur(total(b))}.` });
}
let waiting;
function think() {
  clearTimeout(waiting);
  const w = W();
  const busy = () => w.builds.some((b) => (b.status === 'planned' && ['looking', 'planning'].includes(b.look)) || (b.status === 'building' && b.reviewing));
  if (w.hold || !busy()) return;
  waiting = setTimeout(() => {
    for (const b of w.builds) {
      if (b.status === 'planned' && b.look === 'looking') looked(b);
      else if (b.status === 'planned' && b.look === 'planning') planned(b);
      else if (b.status === 'building' && b.reviewing) {
        b.reviewing = false;
        // A jotted ticket that joins a running build: a big one shows up as longer than agreed, and asks you.
        for (const i of b.tickets) if (movable(T(i)) && !T(i).min) { if (isBig(T(i))) T(i).min = 150; else small(T(i)); }
        fill(b);
      }
    }
    draw();
  }, 2500);
}
/** What a build that hasn't started waits for, said on its status line. */
const STATUS = { draft: 'Not reviewed', looking: 'Being reviewed', planning: 'Being planned', plan: 'Needs planning', question: '1 question', failed: 'Couldn\'t look, tries again 14:30' };
function status_(b, index, ts) {
  const needs = ['plan', 'question'].includes(b.look);
  return [needs && h('span', { class: 'needsdot' }), ['looking', 'planning'].includes(b.look) && svg('building'),
    [STATUS[b.look] || (index ? 'Next' : 'Not started'), plural(ts.length), b.look === 'ready' && `about ${dur(total(b))}`].filter(Boolean).join(' · ')];
}
/** Why a build that hasn't started can't yet: said on the build, and by the lead in the chat. */
function reason(b) {
  const ts = b.tickets.map(T);
  if (b.look === 'plan') return `“${(ts.find(isBig) || ts[0]).title}” is more than one piece of work: a screen, saving it and an email. It needs a plan first.`;
  if (b.look === 'question') return `What should change about “${(ts.find(isUnclear) || ts[0]).title}”? The title alone doesn't say.`;
  if (b.look === 'failed') return 'Claude is out of reach. Your ticket is kept.';
  return '';
}
function answer(b, text) {
  const t = T(b.tickets.find((i) => isUnclear(T(i))) || b.tickets[0]);
  ui.answering = null;
  change('You answered the lead.', () => { t.text = text; t.title = `${t.title}: ${text}`; b.name = t.title; looked(b); });
}
function answerBox(b) {
  if (b.look !== 'question' || ui.answering !== b.id) return null;
  const input = h('input', { type: 'text', class: 'field', 'aria-label': 'Your answer', placeholder: 'Your answer', 'data-f': `reply${b.id}` });
  return h('form', { class: 'jot reply', onsubmit: (e) => { e.preventDefault(); const text = input.value.trim(); if (!text) return input.focus(); input.value = ''; answer(b, text); } },
    input, h('button', { class: 'btn', 'data-f': `send${b.id}` }, 'Send'));
}
/** The one next step of a build that hasn't started. */
function nextStep(b, first) {
  const go = (words_, cls, f, fn) => btn(words_, fn, cls, `${f}${b.id}`);
  if (b.look === 'ready') return go('Start building', first ? 'yes' : '', 'start', () => startBuild(b));
  if (b.look === 'draft') return go('Ask for review', 'go', 'done', () => { b.look = 'looking'; ui.picking = null; draw(); });
  if (b.look === 'plan') return go('Plan it', 'yes', 'plan', () => { b.look = 'planning'; draw(); });
  if (b.look === 'question') return go('Answer', 'yes', 'answer', () => { ui.answering = b.id; draw(); document.querySelector(`[data-f="reply${b.id}"]`)?.focus(); });
  if (b.look === 'failed') return go('Try now', '', 'retry', () => { b.look = 'looking'; draw(); });
  return null;
}
/** Several tickets at once, ticked in the backlog. */
function picker(b) {
  const w = W();
  if (b.status !== 'planned' || !w.backlog.length || ['looking', 'planning'].includes(b.look)) return null;
  if (ui.picking?.b !== b.id) return h('p', { class: 'addmore' }, link('+ Add from the backlog', () => { ui.picking = { b: b.id, ids: new Set() }; draw(); }, `pick${b.id}`));
  const ids = ui.picking.ids;
  const add = btn('Add', () => { const list = w.backlog.filter((i) => ids.has(i)); ui.picking = null; if (list.length) move(list, b.id); else draw(); }, 'go', 'pickadd');
  const count = () => { add.textContent = ids.size ? `Add ${ids.size}` : 'Add'; };
  count();
  return h('div', { class: 'picker' }, h('ul', {}, w.backlog.map((i) => h('li', {}, h('label', {}, h('input', { type: 'checkbox', 'data-f': `p${i}`, checked: ids.has(i), onchange: (e) => { e.target.checked ? ids.add(i) : ids.delete(i); count(); } }), h('span', {}, T(i).title), h('span', { class: 'muted small' }, labelOf(T(i))))))),
    h('div', { class: 'acts' }, add, btn('Not now', () => { ui.picking = null; draw(); }, 'quiet')));
}

// ---- The chat: the same changes, in words. It only knows a few sentences here. ----
function find(words_) {
  const s = words_.toLowerCase().replace(/[“”"]/g, '').trim();
  const all = [...W().builds.flatMap((b) => b.tickets), ...W().backlog];
  return all.find((i) => T(i).title.toLowerCase().replace(/"/g, '') === s) || all.find((i) => T(i).title.toLowerCase().includes(s));
}
function hear(text) {
  const w = W(), s = text.toLowerCase().trim(), reply = (words_, undoable) => w.chat.push({ who: 'lead', text: words_, undo: undoable ? ui.undo.length : 0 });
  w.chat.push({ who: 'me', text });
  const done = (ok) => { if (ok === false) reply(ui.receipt.words); else reply(`Done. ${ui.receipt.words}`, true); };
  let m;
  const first = w.builds[0];
  if (s === 'undo') { undo(); reply(ui.receipt?.words || 'There\'s nothing to take back.'); }
  else if (/split|later|follow.?up/.test(s) && /new|feature/.test(s)) {
    const ids = first ? first.tickets.filter((i) => T(i).kind === 'new' && movable(T(i))) : [];
    if (!ids.length) reply('The build at the top has no new features left to split off.');
    else done(move(ids, 'new', { after: first.id }));
  } else if ((m = s.match(/^(?:leave out|take out|drop) (.+)/))) {
    const id = find(m[1]);
    if (!id) reply(`I don't find a ticket called “${m[1]}”.`);
    else if (s.startsWith('drop') && movable(T(id))) done(drop(id));
    else if (started(T(id))) done(stopToFollow(id) === false ? false : true);
    else done(move([id], 'backlog', { top: true }));
  } else if ((m = s.match(/^move (.+?) to (?:the )?(next|backlog|top)/))) {
    const id = find(m[1]);
    if (!id) reply(`I don't find a ticket called “${m[1]}”.`);
    else if (m[2] === 'next') done(move([id], w.builds[1]?.id || 'new', { after: first?.id }));
    else done(move([id], m[2] === 'top' ? where(id) : 'backlog', { top: true }));
  } else if (/^(finish|stop|cancel)/.test(s) && first) {
    ui.panel = { b: first.id, kind: 'finish', to: 'backlog' }; ui.tab = 'plan';
    reply('Here\'s what that does. It waits for your press on the plan.');
  } else if (w.builds.some((b) => b.look === 'question')) {
    answer(w.builds.find((x) => x.look === 'question'), text);
    reply('Thanks, that\'s enough. It\'s ready to start.'); ui.tab = 'plan';
  } else reply('In this prototype I know: “split off the new features”, “leave out wishlist”, “move gift cards to backlog”, “finish here” and “undo”.');
  draw();
}
function talk() { ui.tab = 'talk'; draw(); document.querySelector('[data-f=say]')?.focus(); }
function chat() {
  const input = h('input', { placeholder: 'Say what to change', 'aria-label': 'Message the lead', 'data-f': 'say' });
  return [h('h2', {}, 'Lead'),
    h('div', { class: 'log' }, W().chat.map((c) => c.who === 'me' ? h('p', { class: 'mine' }, c.text)
      : h('p', {}, c.text, ' ', c.undo > 0 && c.undo === ui.undo.length && link('Undo', () => { undo(); }, 'chatundo')))),
    h('div', { class: 'say' }, [W().builds[0]?.tickets.some((i) => T(i).kind === 'new') && W().builds[0].tickets.length > 1 && 'split off the new features', find('wishlist') && 'leave out wishlist', W().builds[0] && 'finish here'].filter(Boolean).map((s) => link(s, () => hear(s), s))),
    h('form', { class: 'box', onsubmit: (e) => { e.preventDefault(); if (input.value.trim()) hear(input.value); } }, input, h('button', { class: 'btn', 'aria-label': 'Send', 'data-f': 'send' }, '↑'))];
}

function reviewNow(id) {
  const b = id && build(id), n = b && !b.reviewing ? b.tickets.filter((i) => movable(T(i)) && !T(i).min).length : 0;
  return n > 0 && btn(`Review ${n} new`, () => { b.reviewing = true; ui.receipt = { words: `The lead is reviewing what joined ${b.name}.` }; draw(); }, 'go', 'joinedreview');
}
function draw() {
  const at = document.activeElement?.dataset?.f, y = scrollY;
  // What's half typed stays, also when the lead comes back with something meanwhile.
  const typed = [...document.querySelectorAll('input[type=text][data-f], input.field, textarea')].map((e) => [e.dataset.f, e.value, e.defaultValue]).filter(([f, v, d]) => f && v !== d);
  const w = W();
  const select = h('select', { 'aria-label': 'State', 'data-f': 'state', onchange: (e) => { store.state = e.target.value; ui = fresh(); scrollTo(0, 0); draw(); } },
    STATES.map(([v, n]) => h('option', { value: v, selected: v === store.state }, n)));
  document.getElementById('proto').replaceChildren(h('b', {}, 'Prototype'), h('label', {}, h('span', { class: 'unseen-phone' }, 'State '), select),
    link('Let time pass', later, 'later'), link('Start again', () => { delete store.worlds[store.state]; ui = fresh(); draw(); }, 'again'));
  const first = (b) => w.builds.indexOf(b) === 0 && !w.builds.some((x) => x.status === 'building') && !w.finished.length;
  const waiting = w.builds.filter((b) => (b.status === 'building' ? asks(b) : !w.redesign && (['plan', 'question'].includes(b.look) || (b.look === 'ready' && first(b)))));
  const tab = (v, n) => h('button', { type: 'button', 'aria-pressed': String(ui.tab === v), 'data-f': `tab${v}`, onclick: () => { ui.tab = v; draw(); } }, n);
  document.getElementById('main').replaceChildren(...[
    h('div', { class: 'top' },
      h('div', { class: 'bar' }, h('h1', {}, 'harbor-shop'), h('span', { class: 'muted small' }, 'Plan and backlog'), h('span', { class: 'gap' }),
        (w.backlog.length > 0 || w.builds.length > 0) && link(ui.selecting ? 'Done' : 'Select', () => { ui.selecting = !ui.selecting; ui.picked.clear(); ui.menu = null; draw(); }, 'select'),
        waiting.length > 0 && h('button', { type: 'button', class: 'waits', 'data-f': 'waits', onclick: () => {
          ui.jumped = (ui.jumped + 1) % waiting.length; ui.tab = 'plan'; draw();
          const at = document.querySelector(`[data-b="${waiting[ui.jumped].id}"]`);
          at.scrollIntoView({ block: 'start' }); at.classList.add('arrived'); setTimeout(() => at.classList.remove('arrived'), 1600);
        } }, h('span', { class: 'needsdot' }), `${waiting.length} ${waiting.length === 1 ? 'waits' : 'wait'} for you`)),
      h('div', { class: 'tabs', role: 'group', 'aria-label': 'Show' }, tab('plan', 'Plan'), tab('talk', 'Talk')),
      ui.receipt && h('div', { class: `receipt${ui.receipt.bad ? ' bad' : ''}`, role: 'status' }, ui.receipt.bad ? h('b', {}, ui.receipt.words) : h('span', {}, ui.receipt.words),
        reviewNow(ui.receipt.build), ui.receipt.undo && link('Undo', undo, 'undo'))),
    adder(), plan(), selbar(),
  ].flat(5).filter(Boolean));
  document.getElementById('chat').replaceChildren(...chat());
  document.body.classList.toggle('talking', ui.tab === 'talk');
  document.body.classList.toggle('selecting', ui.selecting);
  const log = document.querySelector('.log'); log.scrollTop = log.scrollHeight;
  for (const [f, v] of typed) { const e = document.querySelector(`[data-f="${CSS.escape(f)}"]`); if (e) e.value = v; }
  think();
  if (at) document.querySelector(`[data-f="${CSS.escape(at)}"]`)?.focus({ preventScroll: true });
  scrollTo(0, y);
  save();
}
addEventListener('keydown', (e) => { if (e.key === 'Escape' && ui.menu) { ui.menu = null; draw(); } else if (e.key === 'Escape' && (ui.open || ui.panel || ui.picked.size)) { ui.open = null; ui.panel = null; ui.edit = null; ui.picked.clear(); draw(); } });
addEventListener('click', (e) => { if (ui.menu && e.target.isConnected && !e.target.closest('.menu')) { ui.menu = null; draw(); } });
draw();
