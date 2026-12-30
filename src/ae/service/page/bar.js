// The bar: every project with its lead, and each piece of work below it, as its name, its stage and a tiny bar. Pointing at
// one says what its bar means. What it says comes from `bar-rules.js`. It draws only the rows that changed.

import * as bar from './bar-rules.js';
import { $, clock, drafts, h, narrow, remember, remembered, small, ui } from './kit.js';
import * as rules from './rules.js';
import { MARKS } from './work-rules.js';
import * as work from './work.js';

let page; // what `page.js` gives: all, state, go, goBeside, goDesk, goDesign, changed
export const begin = (given) => { page = given; };

const FOLDED = 'ae-folded', MOST = 40, WAIT = 450; // dots in a tiny bar, and ms on a row before it says more
const folded = new Set(remembered(FOLDED, []));
let unfolded = '', focused = '', rows = []; // the project whose merged work is listed, the row that Tab leads to, and what's there

/* ---- what a row is made of ---- */
const MARK = { ...MARKS, quiet: ['?', 'bad'], stopped: ['■', ''], cut: ['■', ''], limit: ['■', ''], done: ['✓', ''] };
/** A ring for what goes on. It doesn't turn: with several of them the bar would never be at rest. */
export const markOf = (how) => { const [mark, cls] = MARK[how]; return h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark || h('span', { class: 'ring still' })); };
/** The tiny bar. `far` is as `bar-rules.js` has it. */
export function tiny(far, { big = false, still = false } = {}) {
  const props = { class: `tiny ${far?.kind || ''} ${big ? 'big' : ''} ${still ? 'still' : ''}`, 'aria-hidden': 'true' };
  const wide = (tag, part) => { const el = h(tag); el.style.width = `${100 * part}%`; return el; }; // not as an attribute: the page may have no styles of its own
  if (!far) return h('span', props);
  if (far.kind === 'run') return h('span', props, h('span', {}, wide('i', far.n / far.all)));
  if (far.kind === 'parts') return h('span', props, far.parts.map((part) => h('i', { class: part >= 1 && 'full' }, part > 0 && wide('b', part))));
  return h('span', props, Array.from({ length: Math.min(MOST, far.n) }, () => h('i')));
}
const chevron = () => h('span', { class: 'fold', 'aria-hidden': 'true' });
const cut = (words) => h('span', { class: 'cut' }, words);

function leadRow(p, its) {
  const hows = its.filter((it) => !it.merged).map(({ one, more }) => bar.howIs(one, more)), shut = folded.has(p.project.id) && its.length > 0, here = p.id === (ui.view || work.whose());
  const [words, cls] = bar.leadIs({ asks: Boolean(p.asks), working: p.working, starting: p.starting, trouble: p.trouble ? page.state(p) : '', fresh: p.fresh, draft: Boolean(drafts[p.id]) && p.id !== ui.view, down: Boolean(ui.down), folded: shut, hows });
  return { key: p.project.id, level: 1, project: p.project.id, open: its.length ? !shut : null, on: here, cls: 'lead', sig: [p.name, words, cls, its.length > 0], name: `${p.name}, the lead: ${words.replace('● ', '')}`, press: () => page.goLead(p.id),
    draw: () => [its.length ? chevron() : h('span'), h('b', {}, p.name), h('span', { class: `is ${cls}` }, words)] };
}
/** A project that has no chat yet. Pressing it makes one, and only that does. */
const bareRow = ({ id, name }) => ({ key: id, level: 1, project: id, open: null, cls: 'lead', sig: [name], name: `${name}, the lead: no chat yet`, press: () => page.startChat(id),
  draw: () => [h('span'), h('b', {}, name), h('span', { class: 'is' }, 'No chat yet')] });
function jobRow({ one, more }, project) {
  const how = bar.howIs(one, more), stage = bar.stageOf(one, more), far = bar.far(one, more), still = bar.isStill(how), rest = (still && how !== 'quiet') || ['turn', 'refused'].includes(how), { title } = one.task;
  return { key: one.task.id, level: 2, project, work: one, says: bar.detail(one, more), cls: `job ${how === 'asks' ? 'you' : ''} ${rest ? 'rest' : ''}`, sig: [title, how, stage, far], name: `${title}. ${stage}. ${bar.detail(one, more)}`, press: () => open(one.task.id),
    draw: () => [markOf(how), h('div', {}, h('span', { class: 'title' }, title), h('span', { class: `step1 ${how === 'quiet' ? 'bad' : ''}` }, stage), tiny(far, { still }))] };
}
/** Merged work has one line for each project, and goes once it was looked at. */
function goneRows(its, project) {
  const some = its.filter((it) => it.merged).sort((a, b) => (b.one.task.ended || '').localeCompare(a.one.task.ended || ''));
  const row = ({ one, more }, sub = '') => { const { title, ended } = one.task, name = `${bar.stageOf(one, more)}: ${title}`, at = ended ? clock(Date.parse(ended)) : ''; return { key: one.task.id, level: sub ? 3 : 2, project, work: one, cls: `gone ${sub}`, sig: [name, at], name, press: () => open(one.task.id), draw: () => [!sub && markOf('done'), cut(sub ? title : name), h('span', {}, at)] }; };
  const group = (list) => {
    if (list.length < 2) return list.map((it) => row(it));
    const shown = unfolded === project;
    return [{ key: `merged ${project}`, level: 2, project, open: shown, cls: 'gone', sig: [list.length, shown], name: `${list.length} merged`, press: () => { unfolded = shown ? '' : project; page.changed(); }, draw: () => [markOf('done'), cut(`${list.length} merged`), h('span', {}, shown ? 'Close' : 'Show')] }, ...(shown ? list.map((it) => row(it, 'sub')) : [])];
  };
  const on = unfolded !== project && some.find(({ one }) => isOpen(one)); // the one that's open keeps a line of its own
  return on ? [row(on), ...group(some.filter((it) => it !== on))] : group(some);
}
const isOpen = (one) => one.task.id === (ui.beside || ui.desk?.task);

/* ---- drawing ---- */
export function draw() {
  rows = page.all().flatMap((p) => { const its = work.inBar(p.id), lead = leadRow(p, its); return [lead, ...(lead.open ? [...its.filter((it) => !it.merged).map((it) => jobRow(it, p.project.id)), ...goneRows(its, p.project.id)] : [])]; }).concat(page.bare().map(bareRow));
  const box = $('tree'), had = new Map([...box.children].map((el) => [el.dataset.key, el])), was = document.activeElement;
  if (!rows.some((one) => one.key === focused)) focused = (rows.find((one) => one.on) || rows[0])?.key || '';
  let before = null;
  for (const one of rows) {
    const el = had.get(one.key) || h('div', { role: 'treeitem', 'data-key': one.key });
    if (before ? before.nextSibling !== el : box.firstChild !== el) { const on = was === el; if (before) before.after(el); else box.prepend(el); if (on) el.focus({ preventScroll: true }); }
    had.delete(one.key); before = el;
    const sig = JSON.stringify([one.cls, one.sig]), set = (name, value) => { if (value === null) el.removeAttribute(name); else if (el.getAttribute(name) !== value) el.setAttribute(name, value); };
    if (el.sig !== sig) { el.className = one.cls; el.replaceChildren(...one.draw().filter(Boolean)); el.sig = sig; }
    el.onclick = (e) => { if (e?.target?.closest('.fold')) fold(one.project); else press(one); };
    set('aria-level', String(one.level)); set('aria-label', one.name); set('tabindex', one.key === focused ? '0' : '-1'); set('aria-expanded', one.open == null ? null : String(one.open));
    set('aria-selected', String(Boolean(one.work && isOpen(one.work)))); set('aria-current', one.on ? 'page' : null);
  }
  for (const el of had.values()) { const lost = el === was; el.remove(); if (lost) rowOf(focused)?.focus({ preventScroll: true }); }
  if (tip.key) drawTip();
}
/** Of the open project, for a phone, where the bar isn't beside the talk: [who's at work, who needs them]. */
export function summary(conversation) {
  const hows = work.inBar(conversation).filter((it) => !it.merged).map(({ one, more }) => bar.howIs(one, more));
  return hows.length ? [bar.short(hows.filter((how) => how !== 'asks')) || 'Nobody at work', hows.filter((how) => how === 'asks').length] : null;
}

/* ---- going somewhere ---- */
const rowOf = (key) => [...$('tree').children].find((el) => el.dataset.key === key);
const open = (task) => { if (ui.desk?.what === 'work') page.goDesk({ what: 'work', task, stage: '' }); else page.goBeside(task); };
function press(row) { focused = row.key; tip.pressed = true; showTip(''); row.press(); }
function fold(project, shut = !folded.has(project)) {
  if (shut) { folded.add(project); focused = project; } else folded.delete(project);
  remember(FOLDED, [...folded]);
  page.changed();
}
/** To the next piece of work in the bar from the one that's open. The keyboard stays in the kind of box they're writing in. */
export function step(by) {
  const jobs = rows.filter((one) => one.work), i = jobs.findIndex((one) => isOpen(one.work)), to = jobs[i < 0 ? (by > 0 ? 0 : jobs.length - 1) : (i + by + jobs.length) % jobs.length], box = document.activeElement;
  if (!to) return;
  focused = to.key; open(to.work.task.id);
  const heading = { asay: 'aname', wsay: 'deskname' }[box.id]; // words for one of them never go on in the lead's box
  if (heading) $(box.readOnly || $('wdock').hidden && box.id === 'wsay' ? heading : box.id).focus({ preventScroll: true });
  else if (box.id === 'say') box.focus({ preventScroll: true }); else rowOf(focused)?.focus({ preventScroll: true });
  rowOf(focused)?.scrollIntoView({ block: 'nearest' });
}
export const focus = () => { const el = rowOf(focused); el?.focus(); return Boolean(el); };
/** Shows a project's own rows, for whoever comes from its talk on a phone. */
export const showProject = (project) => { focused = project; rowOf(project)?.scrollIntoView({ block: 'start' }); };
/** To the next that needs the owner, from what's on screen, in the order of the bar: work opens beside the talk, and a lead's own
 *  question where it was asked. */
let asked = { id: '', view: '' }; // the last question of a lead that it went to
export function nextThatNeeds() {
  const order = page.all().map((p) => p.id), places = new Map(), own = asked.view === ui.view && !ui.beside && ui.view ? asked.id : '';
  for (const { decision, one, conversation } of work.waiting()) {
    const design = rules.fromDesign(decision), its = one && (decision.kind !== 'work' || one.task.base) && !design;
    const [key, go] = its ? [one.task.id, () => page.goBeside(one.task.id)] : design ? [decision.id, () => page.goDesign({ set: design.set, key: design.key, decision: decision.id })] : [decision.id, () => { page.goAsked(conversation, decision.id); asked = { id: decision.id, view: conversation }; }];
    if (!places.has(key)) places.set(key, { key, go, at: [order.indexOf(conversation), its ? 1 : 0, its ? one.task.made : decision.asked] });
  }
  const list = [...places.values()].sort((a, b) => a.at[0] - b.at[0] || a.at[1] - b.at[1] || a.at[2].localeCompare(b.at[2])), here = ui.design?.decision || ui.beside || ui.desk?.task || own;
  list[(list.findIndex((one) => one.key === here) + 1) % list.length]?.go();
}

/* ---- what a tiny bar means. It stands beside its row, over the talk, so that it covers no other row: at once on the bar
   itself, and after a moment elsewhere on the row ---- */
const tip = { key: '', over: '', wait: 0, pressed: false, sig: '' };
function showTip(key) { clearTimeout(tip.wait); tip.key = key; drawTip(); }
function drawTip() {
  const el = $('tip'), row = tip.key && rowOf(tip.key), says = row && rows.find((one) => one.key === tip.key)?.says;
  el.hidden = !says || small.matches;
  if (el.hidden) return;
  const title = row.querySelector('.title'), short = title.scrollWidth > title.clientWidth, sig = `${tip.key}${short}${says}`;
  if (tip.sig !== sig) { tip.sig = sig; el.replaceChildren(...[short && h('b', {}, title.textContent), h('span', {}, says)].filter(Boolean)); }
  const at = row.getBoundingClientRect(), box = $('places').getBoundingClientRect();
  el.hidden = at.bottom < box.top + 10 || at.top > box.bottom - 10;
  if (el.hidden) return;
  el.style.left = `${Math.min(at.right + 6, innerWidth - el.offsetWidth - 8)}px`;
  el.style.top = `${Math.max(box.top + 4, Math.min(at.top + (at.height - el.offsetHeight) / 2, box.bottom - el.offsetHeight - 4))}px`;
}

/** The row that has the keyboard is the one that keys are for, however it got it. */
function onRow(el) {
  const key = el.closest?.('[role="treeitem"]')?.dataset.key;
  if (!key || key === focused) return;
  focused = key;
  for (const each of $('tree').children) each.setAttribute('tabindex', each.dataset.key === key ? '0' : '-1');
}
function key(e) {
  if (e.metaKey || e.ctrlKey || e.altKey || !e.target.closest?.('#tree')) return;
  onRow(e.target);
  const i = rows.findIndex((one) => one.key === focused), row = rows[i], to = (n) => { e.preventDefault(); const one = rows[Math.max(0, Math.min(rows.length - 1, n))]; focused = one.key; draw(); focus(); };
  if (!row) return;
  const step = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: rows.length - 1 }[e.key];
  if (step !== undefined) to(step);
  else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); press(row); if (!small.matches && !(narrow.matches && row.work)) focus(); }
  else if (e.key === 'ArrowLeft') { if (row.level === 1 && row.open) { e.preventDefault(); fold(row.project, true); focus(); } else if (row.level > 1) to(rows.findIndex((one) => one.key === row.project)); }
  else if (e.key === 'ArrowRight') { if (row.level === 1 && row.open === false) { e.preventDefault(); fold(row.project, false); } else if (row.open) to(i + 1); }
}
export function wire() {
  const box = $('places');
  box.addEventListener('keydown', key);
  box.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return;
    const over = e.target.closest('.job')?.dataset.key || '', onBar = Boolean(e.target.closest('.tiny'));
    if (over === tip.over && !(onBar && over && tip.key !== over && !tip.pressed)) return;
    if (over !== tip.over) tip.pressed = false;
    tip.over = over; clearTimeout(tip.wait);
    if (!over || onBar || tip.key) showTip(over); else tip.wait = setTimeout(() => showTip(over), WAIT);
  });
  box.addEventListener('pointerleave', () => { tip.over = ''; showTip(''); });
  box.addEventListener('focusin', (e) => { onRow(e.target); if (e.target.matches(':focus-visible') && !tip.pressed) showTip(e.target.dataset.key || ''); });
  box.addEventListener('focusout', () => { tip.pressed = false; showTip(''); });
  box.addEventListener('scroll', drawTip, { passive: true });
  addEventListener('resize', drawTip);
}
export const hideTip = () => showTip('');
