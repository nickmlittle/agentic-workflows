'use strict';
const KEY = 'ae-393-live-plan-v1';
let store;
try { store = JSON.parse(localStorage.getItem(KEY)); } catch { /* starts afresh */ }
if (!store || !store.worlds) store = { state: 'before', worlds: {} };
// What's open, picked or asked on the screen. Not kept.
let ui;
const fresh = () => ({ open: null, picked: new Set(), panel: null, edit: null, undo: [], receipt: null, tab: 'plan', tried: null });
ui = fresh();

const W = () => (store.worlds[store.state] ||= world(store.state));
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { /* not kept */ } };
const T = (id) => W().tickets[id];
const build = (id) => W().builds.find((b) => b.id === id);
const where = (id) => W().builds.find((b) => b.tickets.includes(id))?.id || (W().backlog.includes(id) ? 'backlog' : null);
const listOf = (key) => (key === 'backlog' ? W().backlog : key.startsWith('done:') ? W().finished.find((f) => `done:${f.id}` === key).tickets : build(key).tickets);
const started = (t) => ['building', 'review', 'stuck'].includes(t.st);
const movable = (t) => t.st === 'todo';
const dur = (min) => (min < 60 ? `${min} min` : `${Math.floor(min / 60)} h${min % 60 ? ` ${min % 60}` : ''}`);
const total = (b) => b.tickets.reduce((s, i) => s + T(i).min, 0);
const left = (b) => b.tickets.reduce((s, i) => s + (T(i).st === 'merged' ? 0 : started(T(i)) ? Math.round(T(i).min / 2) : T(i).min), 0);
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
  const before = JSON.stringify({ ...W(), chat: undefined });
  if (fn() === false) return false;
  tidy();
  ui.undo.push({ before, words });
  ui.receipt = { words, undo: true };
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

/** A follow-up with nothing left in it goes; a running build with everything merged is finished, by itself. */
function tidy() {
  const w = W();
  for (const b of [...w.builds]) {
    if (b.status === 'building' && b.tickets.length && b.tickets.every((i) => T(i).st === 'merged')) {
      w.builds.splice(w.builds.indexOf(b), 1);
      w.finished.unshift({ id: b.id, name: b.name, outcome: b.outcome, tickets: b.tickets, note: `All ${b.tickets.length} merged.` });
    } else if (!b.tickets.length) w.builds.splice(w.builds.indexOf(b), 1);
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
  const b = { id: `b${w.nextId++}`, name: from ? `${from.name}: follow-up` : 'New build', outcome: 'Say what this build delivers.', core: [], status: 'planned', tickets: [], agreedIds: [], agreed: 0 };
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
  return change(`Moved ${what} to ${name}.${skipped ? ` ${skipped} stayed, as work has begun.` : ''}`, () => {
    const b = to === 'new' ? newBuild(after) : null;
    const key = b ? b.id : to;
    for (const i of fit) {
      pull(i);
      const list = listOf(key);
      let at = before ? list.indexOf(before) : top ? 0 : list.length;
      if (at < 0) at = list.length;
      list.splice(at, 0, i);
    }
    if (b) rename(build(after), b);
    ui.picked.clear();
  });
}
/** After a split, the lead names both by what's now in them. Here it only knows the new features. */
function rename(from, to) {
  if (!from || !to.tickets.every((i) => T(i).kind === 'new') || from.tickets.some((i) => T(i).kind === 'new')) return;
  Object.assign(to, { name: 'New features', outcome: 'Shoppers can save, give and review products.' });
  if (from.name === 'New look and new features') Object.assign(from, { name: 'New look', outcome: LOOK_OUTCOME, core: from.tickets.includes(104) ? [104] : [] });
}
function step(id, by) {
  const key = where(id), list = listOf(key), at = list.indexOf(id), to = at + by;
  if (!movable(T(id)) || to < 0 || to >= list.length) return;
  change(`Moved ${q(T(id))} ${by < 0 ? 'up' : 'down'}.`, () => { list.splice(at, 1); list.splice(to, 0, id); });
}
function stopToFollow(id) {
  const t = T(id), key = where(id);
  if (t.merging) return refuse(`Couldn't stop ${q(t)}: it's merging right now. Nothing changed. In a minute it shows as merged.`);
  const next = W().builds[W().builds.indexOf(build(key)) + 1];
  change(`Stopped ${q(t)} and moved it to ${next ? next.name : 'a follow-up'}. The half-built code is kept.`, () => {
    const to = next || newBuild(key);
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
  for (const i of b.tickets) if (going < 2 && movable(T(i)) && !held(b, i)) { T(i).st = 'building'; going++; }
}
/** The prototype's own button: time passes. */
function later() {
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
    if (to === 'follow' && rest.length) { const f = newBuild(b.id); f.tickets = rest; f.outcome = b.outcome; } else W().backlog.unshift(...rest);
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
  if (t.st === 'merged') return t.tried === 'ok' ? 'Merged, looks right' : t.tried === 'no' ? 'Merged, a fix is lined up' : 'Merged';
  if (started(t)) return t.paused ? 'Paused by you' : t.merging ? 'Merging' : STEP[t.st];
  return `${dur(t.min)}${t.level === 'risky' ? ' · risky' : ''}`;
}

function row(id, key) {
  const t = T(id), b = key === 'backlog' ? null : build(key), open = ui.open === id;
  const can = movable(t), mark = t.paused ? 'paused' : held(b || {}, id) ? 'todo' : t.st;
  const quick = t.st === 'merged' && !t.tried ? btn('Try it', () => { ui.open = id; ui.tried = id; draw(); }, '', `try${id}`)
    : !b && W().builds.length ? btn('Add', () => move([id], W().builds[0].status === 'planned' ? W().builds[0].id : W().builds.at(-1).status === 'planned' ? W().builds.at(-1).id : 'new', { after: W().builds.at(-1).id }), '', `add${id}`) : null;
  if (quick && !b) quick.title = 'Add to the next build that hasn\'t started';
  const el = h('li', { class: `row ${t.st}${open ? ' open' : ''}`, 'data-id': id },
    h('div', { class: 'line', draggable: can ? 'true' : null,
      ondragstart: (e) => { e.dataTransfer.setData('text/plain', String(id)); e.dataTransfer.effectAllowed = 'move'; },
      ondragover: (e) => { e.preventDefault(); el.classList.add('drop-here'); }, ondragleave: () => el.classList.remove('drop-here'),
      ondrop: (e) => { e.preventDefault(); e.stopPropagation(); const from = Number(e.dataTransfer.getData('text/plain')); if (from && from !== id) move([from], key, { before: id }); } },
      h('span', { class: `grip${can ? ' can' : ''}`, 'aria-hidden': 'true' }, '⠿'),
      h('label', { class: 'pick' }, h('input', { type: 'checkbox', 'aria-label': `Select ${t.title}`, 'data-f': `sel${id}`, checked: ui.picked.has(id), disabled: !can,
        title: can ? null : 'Work on it has begun, so it can\'t be moved', onchange: (e) => { e.target.checked ? ui.picked.add(id) : ui.picked.delete(id); draw(); } })),
      h('button', { type: 'button', class: 'name', 'data-f': `t${id}`, 'aria-expanded': String(open),
        onclick: () => { ui.open = open ? null : id; ui.edit = null; ui.tried = null; draw(); },
        onkeydown: (e) => { if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); step(id, e.key === 'ArrowUp' ? -1 : 1); } } },
        svg(mark), t.title, h('span', { class: 'tag' }, [t.kind === 'new' ? 'new' : t.kind === 'bug' ? 'bug' : '', t.by === 'ae' ? 'added by ae' : '', t.kept && t.st === 'todo' ? 'stopped part-way' : ''].filter(Boolean).join(' · '))),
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
    parts.push(h('p', { class: 'muted small' }, 'Work has begun, so it stays in this build and its level stays. “Stop and move to follow-up” stops its builder and keeps the half-built code.'),
      h('div', { class: 'acts' },
        btn(t.paused ? 'Continue' : 'Pause', () => change(`${t.paused ? 'Continued' : 'Paused'} ${q(t)}.`, () => { t.paused = !t.paused; })),
        btn('Stop and move to follow-up', () => stopToFollow(t.id), '', 'stopmove'),
        btn('Edit words', () => { ui.edit = { id: t.id, mode: 'edit' }; draw(); }, 'quiet')));
  } else {
    const other = w.builds.filter((x) => x.id !== key);
    const next = b && w.builds[w.builds.indexOf(b) + 1];
    const below = b ? list.slice(at).filter((i) => movable(T(i))) : [];
    parts.push(
      h('div', { class: 'acts' }, h('span', { class: 'muted small' }, 'Move'),
        b ? btn(next ? `To ${next.name}` : 'To a follow-up', () => move([t.id], next ? next.id : 'new', { after: key, top: true }), '', 'tonext') : null,
        other.filter((x) => x !== next).map((x) => btn(`To ${x.name}`, () => move([t.id], x.id), '', `to${x.id}`)),
        b ? btn('Back to backlog', () => move([t.id], 'backlog', { top: true })) : !w.builds.length ? btn('Start a build with it', () => move([t.id], 'new')) : btn('To a new build', () => move([t.id], 'new', { after: w.builds.at(-1).id }))),
      b && at > 0 && below.length > 1 && h('div', { class: 'acts' }, btn(`Split the build here: ${plural(below.length)} go to a follow-up`, () => move(below, 'new', { after: key }))),
      h('div', { class: 'acts' },
        btn('↑ Up', () => step(t.id, -1), '', 'up'), btn('↓ Down', () => step(t.id, 1), '', 'down'),
        btn('Edit', () => { ui.edit = { id: t.id, mode: 'edit' }; draw(); }),
        btn('Split in two', () => { ui.edit = { id: t.id, mode: 'split' }; draw(); }),
        h('span', { class: 'seg', role: 'group', 'aria-label': 'Level' }, ['everyday', 'risky'].map((l) =>
          h('button', { type: 'button', class: 'btn', 'data-f': `lv${l}`, 'aria-pressed': String(t.level === l), onclick: () => t.level !== l && change(`${q(t)} is now ${l}.`, () => { t.level = l; }) }, l))),
        btn('Drop', () => drop(t.id), 'quiet')));
  }
  return h('div', { class: 'more' }, parts);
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
    if (!split) return change(`Changed ${q({ title: one })}.${started(t) ? ' Its builder has the new words.' : ''}`, () => { t.title = one; t.text = two; });
    change(`Split into “${one}” and “${two}”.`, () => {
      const half = Math.max(10, Math.round(t.min / 2)), n = { ...t, id: W().nextId++, title: two, min: t.min - half };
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
    : `${index && w.builds[0].status ? 'Next' : 'Not started'} · ${plural(ts.length)} · about ${dur(total(b))}`;
  const name = ui.edit?.build === b.id ? null : h('h2', {}, b.name);
  let head;
  if (ui.edit?.build === b.id) {
    const n = h('input', { class: 'field', value: b.name, 'aria-label': 'Build\'s name', 'data-f': 'bname' });
    const o = h('input', { class: 'field', value: b.outcome, 'aria-label': 'What it delivers', 'data-f': 'bout' });
    head = h('div', { class: 'panel' }, n, o, h('div', { class: 'acts' }, btn('Save', () => { const one = n.value.trim(); ui.edit = null; if (one) change(`Renamed to ${one}.`, () => { b.name = one; b.outcome = o.value.trim() || b.outcome; }); else draw(); }, 'go'), btn('Not now', () => { ui.edit = null; draw(); }, 'quiet')));
  }
  return h('section', { class: 'group', 'aria-label': b.name },
    h('div', { class: 'ghead' }, name, h('span', { class: 'count' }, status), h('span', { class: 'gap' }), h('span', { class: 'acts' },
      !running && !w.redesign && btn('Start building', () => startBuild(b), index === 0 && !w.builds.some((x) => x.status === 'building') && !w.finished.length ? 'yes' : '', `start${b.id}`),
      running && !w.redesign && btn(b.paused ? 'Continue' : 'Pause', () => change(`${b.paused ? 'Continued' : 'Paused'} ${b.name}.`, () => { b.paused = !b.paused; if (!b.paused) fill(b); }), 'quiet', `pause${b.id}`),
      link('Rename', () => { ui.edit = { build: b.id }; draw(); }, `ren${b.id}`),
      link(merged ? 'Finish here' : 'Cancel build', () => { ui.panel = { b: b.id, kind: 'finish', to: 'backlog' }; draw(); }, `fin${b.id}`))),
    head,
    h('div', { class: 'blocks', role: 'img', 'aria-label': `${merged} of ${ts.length} merged` }, ts.map((t) => h('i', { class: held(b, t.id) ? 'held' : t.st }))),
    !head && h('p', { class: 'outcome' }, b.outcome),
    h('p', { class: 'design' }, w.redesign ? 'The design is being changed. This build waits for your sign-off.' : 'Design: “New look”, signed off 28 Dec.',
      link('Open', () => { ui.receipt = { words: 'In the app this opens the signed-off design.' }; draw(); }, `open${b.id}`),
      !w.redesign && link('Change', () => { ui.panel = { b: b.id, kind: 'design' }; draw(); }, `des${b.id}`)),
    panel(b), question(b),
    rows(b.tickets, b.id, 'No tickets.'));
}

function plan() {
  const w = W();
  if (!w.builds.length && !w.backlog.length && !w.finished.length) {
    return h('div', { class: 'blank' }, h('h2', {}, 'Nothing in the backlog'), h('p', { class: 'muted' }, 'Tell the lead what you want, or add a ticket.'), adder(true));
  }
  return [
    w.builds.map(buildView),
    h('section', { class: 'group', 'aria-label': 'Backlog' },
      h('div', { class: 'ghead' }, h('h2', {}, 'Backlog'), h('span', { class: 'count' }, `${plural(w.backlog.length)}, most wanted first`), h('span', { class: 'gap' })),
      h('p', { class: 'design' }, 'Not in a build. Nothing here starts by itself.'),
      rows(w.backlog, 'backlog', 'Nothing waits here.'), adder()),
    w.finished.length > 0 && h('section', { class: 'group' }, w.finished.map((f, i) => h('details', { open: i === 0 && (store.state === 'done' || store.state === 'partly') },
      h('summary', {}, h('b', {}, `${f.name}, finished. `), h('span', { class: 'muted' }, f.note)),
      h('p', { class: 'outcome' }, f.outcome), rows(f.tickets, `done:${f.id}`, '')))),
    w.dropped.length > 0 && h('section', { class: 'group' }, h('details', {}, h('summary', { class: 'muted' }, `Dropped, ${w.dropped.length}`),
      h('ul', { class: 'rows' }, w.dropped.map((i) => h('li', { class: 'row' }, h('div', { class: 'more' }, h('div', { class: 'acts' }, h('span', {}, T(i).title), link('Put back', () => change(`Put ${q(T(i))} back.`, () => { pull(i); w.backlog.push(i); }), `back${i}`)))))))),
  ];
}
function adder(big) {
  const input = h('input', { class: 'field', placeholder: 'Add a ticket to the backlog', 'aria-label': 'New ticket', 'data-f': 'newticket' });
  return h('form', { class: 'acts', style: 'margin-top:8px', onsubmit: (e) => {
    e.preventDefault();
    const title = input.value.trim();
    if (!title) return input.focus();
    change(`Added “${title}” to the backlog.`, () => { const w = W(), id = w.nextId++; w.tickets[id] = { id, title, kind: 'better', min: 30, text: 'No words yet.', level: 'everyday', st: 'todo' }; w.backlog.push(id); });
  } }, input, h('button', { class: `btn${big ? ' go' : ''}`, 'data-f': 'addticket' }, 'Add'));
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
    from !== 'backlog' && news.length > ids.length && link(`Select all ${news.length} marked new`, () => { news.forEach((i) => ui.picked.add(i)); draw(); }, 'selallnew'),
    link('Clear', () => { ui.picked.clear(); draw(); }, 'selclear'));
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
  } else reply('In this prototype I know: “split off the new features”, “leave out wishlist”, “move gift cards to backlog”, “finish here” and “undo”.');
  draw();
}
function talk() { ui.tab = 'talk'; draw(); document.querySelector('[data-f=say]')?.focus(); }
function chat() {
  const input = h('input', { placeholder: 'Say what to change', 'aria-label': 'Message the lead', 'data-f': 'say' });
  return [h('h2', {}, 'Lead'),
    h('div', { class: 'log' }, W().chat.map((c) => c.who === 'me' ? h('p', { class: 'mine' }, c.text)
      : h('p', {}, c.text, ' ', c.undo > 0 && c.undo === ui.undo.length && link('Undo', () => { undo(); }, 'chatundo')))),
    h('div', { class: 'say' }, ['split off the new features', 'leave out wishlist', 'finish here'].map((s) => link(s, () => hear(s), s))),
    h('form', { class: 'box', onsubmit: (e) => { e.preventDefault(); if (input.value.trim()) hear(input.value); } }, input, h('button', { class: 'btn', 'aria-label': 'Send', 'data-f': 'send' }, '↑'))];
}

function draw() {
  const at = document.activeElement?.dataset?.f, y = scrollY;
  const w = W();
  const select = h('select', { 'aria-label': 'State', 'data-f': 'state', onchange: (e) => { store.state = e.target.value; ui = fresh(); scrollTo(0, 0); draw(); } },
    STATES.map(([v, n]) => h('option', { value: v, selected: v === store.state }, n)));
  document.getElementById('proto').replaceChildren(h('b', {}, 'Prototype'), h('label', {}, h('span', { class: 'unseen-phone' }, 'State '), select),
    link('Let time pass', later, 'later'), link('Start again', () => { delete store.worlds[store.state]; ui = fresh(); draw(); }, 'again'));
  const waiting = w.builds.filter(asks).length;
  const tab = (v, n) => h('button', { type: 'button', 'aria-pressed': String(ui.tab === v), 'data-f': `tab${v}`, onclick: () => { ui.tab = v; draw(); } }, n);
  document.getElementById('main').replaceChildren(...[
    h('div', { class: 'top' },
      h('div', { class: 'bar' }, h('h1', {}, 'harbor-shop'), h('span', { class: 'muted small' }, 'Plan and backlog'), h('span', { class: 'gap' }),
        waiting > 0 && h('span', {}, h('span', { class: 'needsdot' }), `${waiting} waits for you`)),
      h('div', { class: 'tabs', role: 'group', 'aria-label': 'Show' }, tab('plan', 'Plan'), tab('talk', 'Talk')),
      ui.receipt && h('div', { class: `receipt${ui.receipt.bad ? ' bad' : ''}`, role: 'status' }, ui.receipt.bad ? h('b', {}, ui.receipt.words) : h('span', {}, ui.receipt.words),
        ui.receipt.undo && link('Undo', undo, 'undo'))),
    plan(), selbar(),
  ].flat(5).filter(Boolean));
  document.getElementById('chat').replaceChildren(...chat());
  document.body.classList.toggle('talking', ui.tab === 'talk');
  const log = document.querySelector('.log'); log.scrollTop = log.scrollHeight;
  if (at) document.querySelector(`[data-f="${CSS.escape(at)}"]`)?.focus({ preventScroll: true });
  scrollTo(0, y);
  save();
}
addEventListener('keydown', (e) => { if (e.key === 'Escape' && (ui.open || ui.panel || ui.picked.size)) { ui.open = null; ui.panel = null; ui.edit = null; ui.picked.clear(); draw(); } });
draw();
