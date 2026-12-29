// Whoever is open beside the talk: its steps, what it asks or how it stands, its files, what it does right now, and a line to
// write to it. The whole page of the work stays where it is, see `work.js`. What's begun for one never goes to another.

import * as bar from './bar-rules.js';
import { markOf, tiny } from './bar.js';
import { $, button, clock, draft, drafts, fresher, h, narrow, noteSeenWork, opens, prose, redraw, ring, small, ui } from './kit.js';
import * as rules from './rules.js';
import { many } from './rules.js';
import * as work from './work-rules.js';
import * as works from './work.js';

let page; // what `page.js` gives: kept, talks, tell, go, goDesk, changed, wrong, toLead
export const begin = (given) => { page = given; };

const LAST = 20, NEAR = 60; // steps of each run of actions that are shown, and pixels from the end that still count as the end
const own = $('asay');
let drawn = '', about = new Map(), said = new Map(), why = ''; // whose it is, its parts, and why the last thing wasn't sent
let first = { stage: 0, acts: new Map() }, hold = null; // where its log begins, and the place in it to go back to once it's all here again
export const opened = () => (ui.beside ? works.loaded().get(ui.beside) : undefined);
/** It goes, and what was looked at with it. The next one starts at its end. */
export const forgetIt = () => { drawn = ''; };

const part = (id, sig, make) => ({ id, sig: JSON.stringify([sig, ui.down]), make });
/** Who is at it, if it isn't only ae. */
export const doer = (one) => (work.onlyTests(one) ? '' : work.roleOf(work.current(one)));

function drawHead(one) {
  const { task } = one;
  if (!fresher('ahead', [task.id, task.title, narrow.matches, small.matches])) return;
  $('aname').textContent = task.title; $('aof').textContent = [page.kept.projects.get(task.project)?.name, task.ticket && `ticket ${task.ticket}`].filter(Boolean).join(', ');
  $('aback').textContent = small.matches ? '< All' : '< The lead'; $('aclose').textContent = small.matches ? 'The lead' : 'Close';
}
/** Its steps, but for the tests: [name, how it stands, whether it's at that one]. */
export function stepsNow(one, more) {
  const now = work.current(one), how = bar.howIs(one, more);
  return work.stepsOf(one, more).flat().filter((step) => step.kind !== 'tests').map((step) => [step.name, step.stage === now && !work.over(one) ? (how === 'going' && step.how === 'done' ? 'done' : how) : step.how, step.stage === now && !work.over(one)]);
}
function drawSteps(one, more) {
  const steps = stepsNow(one, more);
  if (!fresher('asteps', [one.task.id, steps])) return;
  $('asteps').replaceChildren(...steps.map(([name, its, on]) => h('li', { class: on ? `at ${its === 'asks' ? 'you' : ''}` : '', 'aria-current': on && 'step' }, its === 'waiting' || its === 'skipped' ? h('span', { class: 'mark', 'aria-hidden': 'true' }, '-') : markOf(its), name, h('span', { class: 'unseen' }, on ? '' : `, ${works.STANDS[its] || its}`))));
}

/* ---- what it asks, or how it stands ---- */
const drawFound = (list) => h('ul', { class: 'finds' }, list.map(({ finding, how }) => h('li', { class: how && 'over' }, h('span', { class: 'mark', 'aria-hidden': 'true' }, how ? '✓' : '-'), h('span', {}, work.halves(finding.text)[0], h('span', { class: 'unseen' }, how === 'left' ? ', left as it is' : how ? ', fixed' : ', not yet'), how === 'left' && h('span', { class: 'muted' }, ' · left as it is')), works.drawWeight(finding, Boolean(how)))));
function aboutParts(one, more) {
  const how = bar.howIs(one, more), stage = work.current(one), todo = bar.fixes(one).all, asks = works.questionPart(one, more), list = [], changed = works.changedBy(one);
  if (ui.down && narrow.matches) list.push(part('down', [ui.trying], () => page.wrong({ how: ui.down }))); // else it's in the talk
  if (asks) list.push(asks); else if (how === 'limit') list.push(part('limit', [more.until, more.question?.id, ui.trying], () => works.drawLimit(one, more, work.roleOf(stage))));
  else list.push(part('stand', [how, Boolean(bar.far(one, more))], () => h('div', { class: 'stand' }, h('p', { class: 'how1' }, bar.lineOf(one, more)), h('div', { class: 'far1' }), h('p', { class: 'muted whence' }, bar.whence(one, more)))));
  if (how === 'refused') list.push(part('again', [], () => h('div', { class: 'do' }, button('Ask me again', () => page.tell('carry_on', { task: one.task.id }), 'solid'))));
  if (work.isDesign(one) && one.task.state === 'done') list.push(part('designs', [], () => h('div', { class: 'do' }, button('To the designs', () => page.go(one.task.conversation), 'solid'))));
  for (const each of [works.untidyPart(one, more), works.lookPart(one)]) if (each) list.push(each);
  const reviewed = !todo.length && one.stages.findLast((each) => each.plan.shows.includes('review') && work.toFix(one, each).length), found = reviewed && work.toFix(one, reviewed).map((finding) => ({ finding, how: finding.state === 'open' ? '' : finding.state }));
  if (todo.length) list.push(part('todo', todo, () => drawFound(todo)));
  else if (found && how !== 'done' && !asks) list.push(part('found', found, () => opens(`found${one.task.id}`, `The ${work.nameOf(reviewed.name).toLowerCase()} found ${found.length}`, 'Show', drawFound(found))));
  if (changed?.told?.files.length) {
    const { told, stage: its } = changed, n = told.files.length + (told.more || 0), sum = (name) => told.files.reduce((all, file) => all + (file[name] || 0), 0);
    list.push(part('files', [told, its?.name], () => works.drawFiles(`beside${one.task.id}`, told, `${many(n, 'file')} changed ${its ? (['build', 'design'].includes(its.name) ? 'in its worktree' : 'in this step') : 'in all of it'}`, `+${sum('added')} −${sum('removed')}`)));
  }
  return list;
}
/** What changes with the time is put in its place, so that nothing is drawn again for it. */
export function tick() {
  const one = opened(), box = $('about1').querySelector('.stand');
  if (!one || !box) return;
  const more = works.aroundNow(one), far = bar.far(one, more), put = (cls, words) => { const el = box.querySelector(`.${cls}`); if (el.textContent !== words) el.textContent = words; };
  put('how1', bar.lineOf(one, more)); put('whence', bar.whence(one, more));
  if (fresher('far1', [one.task.id, far, bar.howIs(one, more), about.get('stand')?.sig])) box.querySelector('.far1').replaceChildren(...(far ? [tiny(far, { big: true, still: bar.isStill(bar.howIs(one, more)) })] : []));
}

/* ---- what it does, as it does it ---- */
export const DOES = { run: 'runs', read: 'reads', edit: 'changes', search: 'looks for', web: 'looks up', helper: 'asks a helper', ticks: 'ticks off', records: 'looks up', other: 'uses' };
/** What ae itself is at. */
export const aeDoes = (one) => { const landing = work.landingOf(one).find((step) => step.how === 'going'); return landing ? `ae is ${landing.name.startsWith('Wait') ? 'waiting for GitHub' : landing.short}` : one.checking ? 'ae runs the tests' : 'ae is at it'; };
function drawAct({ steps, before }) {
  const some = steps.slice(before);
  return h('ul', { class: 'did' }, before > 0 && h('li', {}, h('span', {}, ''), h('div', { class: 'muted' }, `${before} before this`)), some.map((step) => h('li', {}, h('span', {}, DOES[step.what] || DOES.other), h('div', { title: step.about }, rules.oneLine(step.about), step.state === 'failed' && h('span', { class: 'bad' }, ' · didn\'t work')))));
}
function drawLine(it) {
  if (it.k === 'step') return h('h3', {}, it.text);
  if (it.k === 'live') return h('p', { class: 'live' }, ring(), it.text);
  if (it.k === 'act') return drawAct(it);
  if (it.k === 'lead') return prose(it.text, { live: it.live });
  if (it.k === 'me') return h('div', { class: 'me' }, h('div', { class: 'words' }, h('span', { class: 'unseen' }, 'You: '), it.text));
  return works.drawIt(it);
}
/** The last two steps, and the last of what was done in each. While they read further up, nothing goes from the top of it. */
function logOf(one, more, reads) {
  const list = [], how = bar.howIs(one, more), begun = one.stages.filter((stage) => work.triesOf(one, stage).length), role = doer(one), from = Math.max(0, begun.length - 2);
  first.stage = reads ? Math.min(first.stage, from) : from;
  for (const stage of begun.slice(first.stage)) {
    const tries = work.triesOf(one, stage);
    works.listenTo(one, stage);
    list.push({ id: `step${stage.id}`, k: 'step', text: `${work.nameOf(stage.name)}, ${clock(Date.parse(tries[0].began))}` });
    if (work.roleOf(stage)) list.push(...work.log(one, stage, (each) => works.entriesOf(one, each), page.kept.decisions, Boolean(ui.down)).filter((it) => it.k !== 'asked' && !(it.k === 'act' && !it.steps.length)));
    else list.push(...work.landingOf(one, { down: Boolean(ui.down) }).filter((step) => step.how === 'done').map((step) => ({ id: `land${step.id}`, k: 'said', text: step.name })));
  }
  if (!begun.length) list.push({ id: 'nobody', k: 'said', text: 'Nobody has begun. What they do is shown here, as they do it.' });
  if (['going', 'quiet'].includes(how)) list.push({ id: 'live', k: 'live', text: role && begun.length ? `The ${role} is at it` : aeDoes(one) });
  for (const it of list) if (it.k === 'act') { const last = Math.max(0, it.steps.length - LAST); it.before = reads ? Math.min(first.acts.get(it.id) ?? last, last) : last; first.acts.set(it.id, it.before); }
  return list.map((it) => ({ id: it.id, sig: JSON.stringify(it), it }));
}

/* ---- whom they write to ---- */
/** Why nobody can be told anything now. Empty if someone can. */
function whyNobody(one, more) {
  const how = bar.howIs(one, more), stage = work.current(one), last = work.triesOf(one, stage).at(-1);
  if (ui.down) return 'ae isn\'t running';
  if (work.over(one)) return one.task.state === 'dropped' ? 'You ended this. Tell the lead what\'s next' : work.isDesign(one) ? 'The designer is done. Tell the lead what to change' : 'It\'s merged. Tell the lead what\'s next';
  if (how === 'asks') return work.roleOf(stage) && more.question.kind === 'permission' ? 'It waits for your answer above' : 'Nobody is at it now. Answer above, or tell the lead what to change';
  if (how === 'refused') return 'Nobody is at it now. Tell the lead what to change';
  if (how === 'off') return 'Work is off in this project';
  if (!doer(one)) return `Only ae is at it: ${work.onlyTests(one) || one.checking ? 'the tests' : 'the merge'}. Tell the lead instead`;
  return how === 'turn' || !last || !works.talkOf(one, last) ? 'Nobody is at it yet' : '';
}
const atEnd = () => { const log = $('alog'); return log.scrollHeight - log.scrollTop - log.clientHeight < NEAR; };
const toEnd = () => { $('alog').scrollTop = $('alog').scrollHeight; };
const grow = () => { const end = atEnd(); own.style.height = 'auto'; if (own.value) own.style.height = `${own.scrollHeight}px`; if (end) toEnd(); };
/** Whose what's written is: whoever it was begun for, or else whoever is at it now. */
function whoseIs(one, none) {
  const now = work.current(one), begun = one.stages.find((stage) => stage !== now && drafts[works.workerKey(stage)]);
  if (!begun || drafts[works.workerKey(now)]) return now;
  if (none || work.roleOf(begun) !== work.roleOf(now)) return begun;
  draft(works.workerKey(now), drafts[works.workerKey(begun)]); draft(works.workerKey(begun), ''); // it's the builder again
  return now;
}
function drawBox(one, more) {
  const none = whyNobody(one, more), now = work.current(one), stage = whoseIs(one, none), key = works.workerKey(stage), wrote = Boolean(drafts[key]), role = work.roleOf(stage), how = bar.howIs(one, more), gone = wrote && !ui.down && (stage !== now || work.over(one) || !doer(one));
  const last = work.triesOf(one, now).at(-1), shut = Boolean(none) && !wrote, talk = last && works.talkOf(one, last), queue = talk ? rules.waiting(works.entriesOf(one, last)) : [], name = wrote || !none ? role : '';
  if (own.dataset.for !== key) { own.dataset.for = key; why = ''; }
  if (own.value !== (drafts[key] || '')) { own.value = drafts[key] || ''; grow(); } // it may have been changed or sent from the whole page
  $('ato').textContent = name && `${name} >`; $('alabel').textContent = name ? `Tell the ${name} of ${one.task.title}, not the lead` : `${none}.`;
  own.readOnly = shut; own.placeholder = shut ? 'Nobody to write to now' : how === 'stopped' ? 'What should it do?' : 'Tell it something';
  $('asend').hidden = shut; $('asend').disabled = Boolean(none || gone);
  $('astop').hidden = Boolean(ui.down) || !(how === 'stopped' || !none && ['going', 'quiet'].includes(how)); // also before anyone began
  $('astop').textContent = how === 'stopped' ? 'Carry on' : 'Stop';
  const hint = why || (narrow.matches ? ui.hint : '');
  if (!fresher('akeys', [key, none, how, name, gone, hint, queue.map((each) => each.id), work.roleOf(now)])) return;
  redraw($('akeys'), queue.map((each) => h('p', { class: 'loud' }, `> ${each.text} · goes ${how === 'stopped' ? 'when it goes on' : 'after what it\'s doing now'}`)), hint && h('p', { class: 'loud', role: 'status' }, hint),
    gone ? [h('span', { class: 'loud' }, `The ${role} has gone. What you wrote is kept, and not sent.`), !none && button(`Tell the ${work.roleOf(now)}`, () => { const words = drafts[key]; draft(key, ''); draft(works.workerKey(now), words); page.changed(); own.focus(); }), button('Tell the lead', () => { const words = drafts[key]; draft(key, ''); own.value = ''; page.toLead(one.task.conversation, words); })]
      : !hint && h('span', {}, none ? `${none}.` : how === 'stopped' ? 'It carries on with what you write.' : `Goes to the ${role}, not to the lead.`));
}

export function draw(all) {
  const one = opened(), fresh = one && drawn !== one.task.id;
  if (!one) return;
  if (one.task.state === 'done' && !document.hidden) noteSeenWork(one.task.id);
  const log = $('alog'), high = log.clientHeight, place = $('about1').scrollTop;
  if (fresh) { hold = null; first = { stage: 0, acts: new Map() }; } else if (all && hold === null && !atEnd()) hold = log.scrollTop;
  const more = works.aroundNow(one), end = fresh || hold === null && (all || atEnd());
  if (fresh || all) { about = new Map(); said = new Map(); $('about1').replaceChildren(); log.replaceChildren(); }
  drawHead(one); drawSteps(one, more);
  works.keyed($('about1'), about, aboutParts(one, more), (each) => each.make());
  tick();
  drawBox(one, more); // first, as it takes some of the height
  const longer = works.keyed(log, said, logOf(one, more, !end), (each) => drawLine(each.it));
  if (all) $('about1').scrollTop = place;
  if (hold !== null) { log.scrollTop = hold; if (one.attempts.every((each) => { const talk = works.talkOf(one, each); return !talk || !page.talks.has(talk.id) || page.talks.get(talk.id).there; })) hold = null; }
  if (end && (longer || log.clientHeight !== high)) toEnd(); // also when what's above it has grown, such as by its files
  if (fresh) { $('about1').scrollTop = 0; drawn = one.task.id; }
}
export const focusBox = () => (own.readOnly ? $('alog') : own).focus({ preventScroll: true });

export function wire() {
  own.oninput = () => { draft(own.dataset.for, own.value); grow(); why = ''; const one = opened(); if (one) drawBox(one, works.aroundNow(one)); };
  own.onkeydown = (e) => { if (!e.isComposing && e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('aline').requestSubmit(); } };
  $('aline').onsubmit = async (e) => {
    e.preventDefault();
    const one = opened(), words = own.value, key = own.dataset.for, stage = one && work.current(one);
    if (!one || !words.trim() || $('asend').disabled || key !== works.workerKey(stage)) return;
    const wrong = await works.tellAgent(one, stage, words);
    if (!wrong && drafts[key] === words) { draft(key, ''); if (own.dataset.for === key && own.value === words) { own.value = ''; grow(); } }
    if (ui.beside === one.task.id) { why = wrong; if (!wrong) toEnd(); }
    page.changed();
  };
  $('astop').onclick = async () => {
    const one = opened(), stopped = one && bar.howIs(one, works.aroundNow(one)) === 'stopped';
    if (one && await page.tell(stopped ? 'carry_on' : 'hold', { task: one.task.id })) page.say(stopped ? 'It carries on.' : 'Stopped. Its files are kept.');
  };
  $('awhole').onclick = () => page.goDesk({ what: 'work', task: ui.beside, stage: '' });
  $('aclose').onclick = () => page.go(ui.view, false, { stays: true });
  $('aback').onclick = () => (small.matches ? page.go('') : page.go(ui.view, false, { stays: true }));
}
