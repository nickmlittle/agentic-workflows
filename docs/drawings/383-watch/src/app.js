'use strict';
const CASES = [
  ['start', 'Nothing under way', 'type a sentence to the lead, such as "fix the double email and the button spelling", and do nothing.'],
  ['held', '1. One line, before it starts', '"Leave out" one of them, or start typing: the countdown waits.'],
  ['mixed', '2. Part fix, part screen change', 'the lead splits it, and says which gets drawn first.'],
  ['working', '3. Agents at work', 'tap a row. Type to it. Tap "Review" or "Merge" in the bar.'],
  ['stuck', '4. Stuck, two ways', 'one fails the same test over and over, one has gone silent. Tap each.'],
  ['ask', '5. A merge waits for your yes', 'open it, look at the steps behind it, then answer.'],
  ['design', '6. A design is ready to try', 'open it from Now.'],
  ['failed', '7. One failed', 'open it: try again, or stop it.'],
  ['stopped', '8. Stopped after it began', 'carry it on, or throw it away.'],
  ['partly', '9. Partly done', 'one merged, one waiting, one stuck.'],
  ['done', '10. All done', ''],
];
/* end of cases */

const KEEP = 'ae-383-v1';
const HOLD = 10; // real seconds before it starts by itself
const PROJECTS = ['harbor-shop', 'tide-tables'];
const STEPS = { fix: ['Build', 'Review', 'Fix', 'Merge'], screen: ['Draw', 'You try it', 'Build', 'Review', 'Merge'] };
const WHO = { Build: 'developer', Fix: 'developer', Review: 'reviewer', Draw: 'designer', 'You try it': 'designer', Merge: 'merge' };
const LONG = { Build: 300, Review: 180, Fix: 120, Merge: 100, Draw: 420 }; // seconds of the made-up clock
const BEFORE = { Build: 'last time 6 min', Review: 'last time 3 min', Fix: 'last time 2 min', Merge: 'last time 2 min', Draw: 'last time 9 min' };

/* Made-up steps. [share of the step's time, what it does, what opens under it] */
const SCRIPT = {
  Build: (j) => [[.02, 'Reads what it was told', `Fix: ${j.title}.`], [.12, `Reads ${j.file}`], [.3, 'Finds where it goes wrong', 'The same thing is called twice when the page is saved.'], [.5, `Changes ${j.file}`, '-    send(order)\n-    send(order)\n+    send_once(order)'], [.68, 'Writes a test for it', `tests/test_${j.slug}.py`], [.82, 'Runs the tests', '$ pytest -q tests\n..............\n14 passed in 4.1 s'], [.95, 'Commits it', `"Fix: ${j.title}"`]],
  Review: (j) => [[.05, 'Reads the change', '2 files, 11 lines added, 3 removed'], [.35, `Reads ${j.file} around it`], [.65, 'Tries it with an empty order', '$ python -c "save(Order())"\nok'], [.92, j.finding ? 'Finds one thing to fix' : 'Finds nothing to fix', j.finding ? 'An order with no address would still send. Skip it there too.' : 'It does what was asked, and the test covers it.']],
  Fix: (j) => [[.08, 'Reads the finding', 'An order with no address would still send.'], [.45, `Changes ${j.file}`, '+    if not order.address:\n+        return'], [.75, 'Runs the tests', '15 passed in 4.2 s'], [.95, 'Commits it']],
  Merge: (j) => [[.05, 'Brings main into the branch', 'No conflicts.'], [.25, 'Runs all the checks', '$ pytest -q\n483 passed in 58 s'], [.9, 'Checks passed', 'Nothing on main changed in the meantime.']],
  Draw: (j) => [[.03, 'Reads what it was told', `Draw first: ${j.title}.`], [.15, 'Looks at the screen as it is'], [.35, 'Reads DESIGN.md'], [.6, `Draws version ${j.v || 1}`, `drawings/v${j.v || 1}.html`], [.8, 'Opens it at phone size', 'One label wraps. Fixes it.'], [.96, 'Hands it over']],
};
/* Said by an agent in answer, and what it then does */
const ANSWER = { developer: 'Got it. I\'ll do that after this step.', reviewer: 'Noted. I\'ll check for that too.', designer: 'Got it. It\'ll be in the version I hand over.', merge: 'Merging is ae, not an agent, so the lead has this. It won\'t merge without your yes.' };

const SHAPE = (words) => (/(screen|page|look|layout|design|button bigger|easier|redesign|move|list|menu|colour|color|bigger|smaller|view)/i.test(words) && !/(typo|spell|wrong|twice|double|crash|error)/i.test(words) ? 'screen' : 'fix');
const parts = (words) => {
  const body = words.replace(/^\s*(please\s+)?((can you )?(fix|do|sort|sort out) (these|those|the) (two|three|\d) things[:,.]?)?\s*/i, '') || words;
  const out = body.split(/\s*(?:;|\n|,\s*and\s+|,\s+|\s+and also\s+|\s+and\s+(?=(?:fix|make|the|add|stop|let|change|move)\b)|\s+also\s+)\s*/i).map((s) => s.replace(/^(and\s+)?(please\s+)?(fix\s+)?/i, '').replace(/[.!]+$/, '').trim()).filter((s) => s.length > 2);
  return out.length ? out : [words.trim()];
};
const Cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ---- what is kept ---- */
let S;
const fresh = () => ({ look: 'start', view: 'chat', project: 'harbor-shop', job: 0, shown: '', n: 40, jobs: [], talk: { 'harbor-shop': [], 'tide-tables': [] }, drafts: {}, open: {}, ask: '', doneOpen: false, speed: 20 });
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* a private window: it forgets */ } };

function job(project, title, kind, more = {}) {
  const slug = title.toLowerCase().replace(/[^a-z]+/g, '_').replace(/^_|_$/g, '').slice(0, 24) || 'fix';
  const j = { id: ++S.n, project, title: Cap(title), slug, kind, file: /mail/i.test(title) ? 'shop/mail.py' : /button|spelling|typo|footer/i.test(title) ? 'shop/basket.html' : /print|chart/i.test(title) ? 'shop/print.css' : 'shop/orders.py', state: 'running', at: 0, t: 0, total: 0, log: STEPS[kind].map(() => []), msgs: STEPS[kind].map(() => []), files: 0, finding: false, ...more };
  S.jobs.push(j); return j;
}
const stepName = (j, i = j.at) => STEPS[j.kind][i];

/* Moves a piece of work on by some seconds of the made-up clock. */
function advance(j, sec) {
  while (sec > 0 && (j.state === 'running' || j.state === 'stuck' || j.state === 'quiet')) {
    if (j.state !== 'running') { j.t += sec; j.total += sec; if (j.state === 'quiet') j.silent += sec; return; }
    const name = stepName(j), long = LONG[name], step = Math.min(sec, long - j.t);
    const before = j.t / long; j.t += step; j.total += step; sec -= step;
    const after = j.t / long, startedAt = j.total - j.t;
    SCRIPT[name](j).forEach(([share, what, detail]) => { if (share > before - (before === 0 ? 1 : 0) && share <= after) { j.log[j.at].push({ t: startedAt + share * long, what, detail }); if (/^Changes /.test(what)) j.files = name === 'Build' ? 2 : j.files; } });
    if (j.wantStuck && name === 'Build' && after > .8) { stick(j); return; }
    if (j.wantFail && name === 'Build' && after > .8) { fail(j); return; }
    if (j.t >= long - 0.001) next(j);
  }
}
function next(j) {
  const name = stepName(j);
  if (name === 'Draw') { j.state = 'try'; j.at = 1; j.t = 0; return; }
  if (name === 'Merge') { j.state = 'ask'; j.t = LONG.Merge; return; }
  let to = j.at + 1;
  if (stepName(j, to) === 'Fix' && !j.finding) { j.skipped = [to]; to += 1; }
  j.at = to; j.t = 0;
}
const stick = (j) => { j.wantStuck = false; j.state = 'stuck'; j.log[j.at].push({ t: j.total, what: 'The same test failed 3 times', detail: `$ pytest -q tests/test_${j.slug}.py\nE   AssertionError: 2 mails sent, expected 1\n1 failed in 1.3 s`, bad: true }); };
const fail = (j) => { j.wantFail = false; j.state = 'failed'; j.log[j.at].push({ t: j.total, what: 'Stopped: the tests still fail', detail: 'E   AssertionError: 2 mails sent, expected 1\nIt tried 3 ways. Its changes are kept, and nothing is merged.', bad: true }); };

/* ---- made-up states ---- */
function begin(look) {
  const speed = S ? S.speed : 20;
  S = { ...fresh(), look, speed };
  const p = 'harbor-shop', at = (j, sec) => { advance(j, sec); return j; };
  const lead = (words, jobs) => { S.talk[p].push({ who: 'you', words }); S.talk[p].push({ who: 'lead', words: said(jobs.map((j) => ({ title: j.title.toLowerCase(), kind: j.kind }))), jobs: jobs.map((j) => j.id) }); };
  const two = () => [job(p, 'the double email when an order ships', 'fix', { finding: true }), job(p, 'spelling on the basket button', 'fix')];
  if (look === 'start') return;
  if (look === 'held') return send('fix these two things: the double email when an order ships, and the spelling on the basket button', true);
  if (look === 'mixed') return send('fix the double email when an order ships, and make the order list easier to scan', true);
  const [a, b] = two(); let c;
  if (look === 'working') { c = job(p, 'make the order list easier to scan', 'screen'); at(a, 420); at(b, 150); at(c, 200); lead('fix the double email and the button spelling, and make the order list easier to scan', [a, b, c]); job('tide-tables', 'the chart cut off when printed', 'fix', {}); at(S.jobs.at(-1), 330); }
  if (look === 'stuck') { a.wantStuck = true; at(a, 250); at(a, 360); at(b, 100); b.state = 'quiet'; b.silent = 0; advance(b, 540); lead('fix the double email and the button spelling', [a, b]); S.view = 'now'; return; }
  if (look === 'ask') { at(a, 900); at(b, 220); lead('fix the double email and the button spelling', [a, b]); }
  if (look === 'design') { S.jobs.pop(); S.jobs.pop(); c = job(p, 'make the order list easier to scan', 'screen'); at(c, 500); lead('make the order list easier to scan', [c]); S.view = 'now'; return; }
  if (look === 'failed') { a.wantFail = true; at(a, 300); at(b, 260); lead('fix the double email and the button spelling', [a, b]); }
  if (look === 'stopped') { at(a, 190); a.state = 'stopped'; at(b, 260); lead('fix the double email and the button spelling', [a, b]); S.view = 'job'; S.job = a.id; return; }
  if (look === 'partly') { at(a, 900); a.state = 'done'; at(b, 900); c = job(p, 'the total off by a cent with two discounts', 'fix', { wantStuck: true }); at(c, 400); lead('fix the double email, the button spelling and the cent', [a, b, c]); }
  if (look === 'done') { at(a, 900); at(b, 900); a.state = b.state = 'done'; lead('fix the double email and the button spelling', [a, b]); S.doneOpen = true; }
  S.view = 'now';
}
/* ---- the lead ---- */
function said(list) {
  const fix = list.filter((x) => x.kind === 'fix').map((x) => x.title), screen = list.filter((x) => x.kind === 'screen').map((x) => x.title);
  const and = (a) => (a.length < 2 ? a[0] : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`);
  if (!screen.length) return fix.length === 1 ? `Starting one fix: ${fix[0]}.` : `Starting ${['two', 'three', 'four'][fix.length - 2] || fix.length} fixes: ${and(fix)}.`;
  const q = and(screen.map((t) => `“${t}”`)), v = screen.length > 1 ? 'change screens' : 'changes a screen';
  if (!fix.length) return `${q} ${v}, so I'm having it drawn first for you to try.`;
  return `Starting ${fix.length > 1 ? 'fixes' : 'the fix'} for ${and(fix)}. ${q} ${v}, so a designer draws it first for you to try.`;
}
function send(words, still) {
  const p = S.project, talk = S.talk[p];
  talk.push({ who: 'you', words });
  const waiting = talk.find((m) => m.held);
  const live = S.jobs.filter((j) => j.project === p && ['running', 'stuck', 'quiet'].includes(j.state));
  if (/^\s*(no\b|stop|don't|do not|wait|cancel)/i.test(words)) {
    if (waiting) { delete waiting.held; waiting.words = 'Not started. Nothing was changed.'; waiting.dropped = waiting.plan; delete waiting.plan; return talk.push(talk.splice(talk.indexOf(waiting), 1)[0]); }
    const named = live.filter((j) => j.title.toLowerCase().split(' ').some((w) => w.length > 4 && words.toLowerCase().includes(w)));
    const stop = named.length ? named : live; stop.forEach((j) => { j.state = 'stopped'; });
    return talk.push({ who: 'lead', words: stop.length ? `Stopped ${stop.map((j) => j.title.toLowerCase()).join(' and ')}. What was built is kept.` : 'Nothing is running here.', jobs: stop.map((j) => j.id) });
  }
  if (/\?\s*$/.test(words)) return talk.push({ who: 'lead', words: live.length ? `${live.length} at work here. They're on Now, and below.` : 'Nothing is running here.', jobs: live.map((j) => j.id) });
  if (waiting) { delete waiting.held; delete waiting.plan; waiting.words = 'Not started: you added something, so it\'s all in the line below.'; words = `${talk.filter((m) => m.who === 'you').at(-2).words}, and ${words}`; }
  const plan = parts(words).map((t) => ({ title: t, kind: SHAPE(t), out: false }));
  talk.push({ who: 'lead', words: said(plan), plan, held: { left: HOLD, still: !!still } });
}
function start(m) {
  const plan = m.plan.filter((x) => !x.out); delete m.held;
  if (!plan.length) { m.words = 'Not started. Nothing was changed.'; m.dropped = m.plan; delete m.plan; return; }
  const project = PROJECTS.find((p) => S.talk[p].includes(m));
  m.jobs = plan.map((x, i) => job(project, x.title, x.kind, { finding: i === 0 && x.kind === 'fix' }).id);
  m.words = said(plan); m.left = m.plan.filter((x) => x.out).map((x) => x.title); delete m.plan;
  m.jobs.forEach((id) => advance(byId(id), 8));
}
const byId = (id) => S.jobs.find((j) => j.id === id);

/* ---- words and marks ---- */
const time = (s) => (s < 60 ? `${Math.max(1, Math.round(s))} s` : s < 3600 ? `${Math.floor(s / 60)} min` : `${Math.floor(s / 3600)} h ${Math.floor(s % 3600 / 60)} min`);
const svgm = (d, cls = '') => `<span class="mk ${cls}"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="${d}"/></svg></span>`;
function mark(j) {
  if (j.state === 'running') return `<span class="mk"><svg class="turn" viewBox="0 0 12 12" style="animation-delay:-${Date.now() % 1600}ms" aria-label="at work"><path d="M6 1.5a4.5 4.5 0 1 0 4.5 4.5"/></svg></span>`;
  if (j.state === 'ask' || j.state === 'try') return '<span class="mk"><span class="needsdot" role="img" aria-label="waits for you"></span></span>';
  if (['stuck', 'quiet', 'failed'].includes(j.state)) return svgm('M6 2v5M6 9.6v.1', 'bad');
  if (j.state === 'stopped') return svgm('M4 2.5v7M8 2.5v7');
  if (j.state === 'done') return svgm('M2 6.5l2.7 2.7L10 3.5');
  return svgm('M6 2.2a3.8 3.8 0 1 0 .01 0z');
}
function doing(j) { // [who, what now, tone]
  const who = Cap(WHO[stepName(j)]), last = j.log[j.at] && j.log[j.at].at(-1);
  if (j.state === 'running') return [who, last ? last.what : 'Starting', ''];
  if (j.state === 'stuck') return [who, 'Stuck: the same test failed 3 times', 'bad'];
  if (j.state === 'quiet') return [who, `Stuck: no sign of it for ${time(j.silent)}`, 'bad'];
  if (j.state === 'failed') return [who, 'Failed: the tests still fail', 'bad'];
  if (j.state === 'ask') return ['Merge', 'Checks passed. Merge it?', 'you'];
  if (j.state === 'try') return ['Designer', 'Ready for you to try', 'you'];
  if (j.state === 'stopped') return [who, j.no ? 'Not merged: you said no' : `Stopped by you in ${stepName(j)}`, ''];
  if (j.state === 'done') return ['Merge', 'Merged', ''];
  return [who, 'Waits', ''];
}
const since = (j) => (['running', 'stuck', 'quiet'].includes(j.state) ? time(j.total) : j.state === 'done' ? `took ${time(j.total)}` : '');
const agentRow = (j, project) => { const [who, what, tone] = doing(j); return `<li><button class="ag" data-act="open:${j.id}" data-f="ag${j.id}">${mark(j)}<span class="nn">${esc(j.title)}</span><span class="tm">${since(j)}</span><span class="nw ${tone}">${project ? `${j.project} · ` : ''}${who} · ${esc(what)}</span></button></li>`; };
const waits = () => S.jobs.filter((j) => j.state === 'ask' || j.state === 'try');

/* ---- the screens ---- */
const ICON = { now: 'M3 8l5-5 5 5v6H3z', chats: 'M2.5 3.5h11v8h-6l-3 2.5v-2.5h-2z', backlog: 'M5 4h9M5 8h9M5 12h9M2 4h.1M2 8h.1M2 12h.1', more: 'M3 8h.1M8 8h.1M13 8h.1', plus: 'M8 3v10M3 8h10' };
const ico = (n) => `<svg class="ico" viewBox="0 0 16 16" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
function side() {
  const n = waits().length;
  const on = (p) => S.view === 'chat' && S.project === p;
  return `<h1 class="first">Chats</h1><ul class="top"><li><button class="row new" data-act="lead:${S.project}">+ <span class="name">New</span></button></li><li><button class="row gonow${S.view === 'now' ? ' on' : ''}" data-act="now" data-f="gonow"><span class="name">Now</span>${n ? `<span class="tail">${n}</span>` : ''}</button></li></ul>
  ${PROJECTS.map((p) => `<section><div class="headed"><h3>${p}</h3></div><ul><li><button class="row${on(p) ? ' on' : ''}" data-act="lead:${p}" data-f="lead${p}"><span class="name">Lead</span></button></li>${S.jobs.filter((j) => j.project === p && j.state !== 'done').map((j) => `<li><button class="row${S.view === 'job' && S.job === j.id ? ' on' : ''}${['stuck', 'quiet', 'failed'].includes(j.state) ? ' bad' : ''}" data-act="open:${j.id}" data-f="side${j.id}">${mark(j)}<span class="name">${esc(j.title)}</span><span class="tail">${['running', 'stuck', 'quiet'].includes(j.state) ? time(j.total) : ''}</span></button></li>`).join('')}</ul></section>`).join('')}
  <div class="foot"><button class="underlined" data-act="stopall">Stop all work</button></div>`;
}
const tabs = () => { const tab = (label, n, on, act) => `<button class="${on ? 'on' : ''}" data-act="${act}" data-f="tab${label}">${ico(n)}<span>${label}</span></button>`; return `<div class="bar">${tab('Now', 'now', S.view === 'now', 'now')}${tab('Chats', 'chats', S.view === 'chats', 'chats')}${tab('Backlog', 'backlog', false, 'not:Backlog')}${tab('More', 'more', false, 'not:More')}</div><button class="fab" data-act="lead:${S.project}" aria-label="New">${ico('plus')}</button>`; };

function now() {
  const n = waits().length, done = S.jobs.filter((j) => j.state === 'done'), live = S.jobs.filter((j) => j.state !== 'done');
  const head = `<header class="nowhead"><h1 tabindex="-1">${n ? `${n} ${n === 1 ? 'waits' : 'wait'} for you` : 'Nothing waits for you'}</h1></header>`;
  const finished = done.length ? `<p><button class="quiet linebtn" data-act="donefold" aria-expanded="${S.doneOpen}">${done.length} done since you left</button></p>${S.doneOpen ? `<ul class="agents">${done.map((j) => agentRow(j, true)).join('')}</ul>` : ''}` : '';
  if (!live.length) return `${head}${finished}<section class="group"><p class="quietline">${done.length ? 'Nothing else is under way.' : 'Nothing is under way.'}</p><p><button class="btn go" data-act="lead:${S.project}">Tell the lead what to fix</button></p></section>`;
  const need = [...waits()];
  return `${head}${finished}${need.length ? `<section class="group"><h2>Waits for you</h2><ul class="agents">${need.map((j) => agentRow(j, true)).join('')}</ul></section>` : ''}
  ${PROJECTS.map((p) => { const rows = live.filter((j) => j.project === p && !need.includes(j)); return rows.length ? `<section class="group"><h2>${p}</h2><ul class="agents">${rows.map((j) => agentRow(j)).join('')}</ul></section>` : ''; }).join('')}`;
}
function leadTalk() {
  const talk = S.talk[S.project];
  if (!talk.length) return `<p class="quietline">Say what to fix, in one line. The lead says what it's starting, and starts unless you stop it.</p>`;
  return talk.map((m, i) => {
    if (m.who === 'you') return `<div class="own-msg">${esc(m.words)}</div>`;
    let out = `<div class="reply said">${esc(m.words)}</div>`;
    if (m.held) {
      const count = m.held.still ? 'Held here for you to look at.' : S.drafts[`c${S.project}`] ? 'Waits while you type.' : `Starts in ${Math.ceil(m.held.left)} s.`;
      out += `<div class="held2"><ul>${m.plan.map((x, k) => `<li class="${x.out ? 'out' : ''}"><span>${esc(Cap(x.title))} <small>${x.kind === 'screen' ? 'drawn first' : 'fix'}</small></span>${m.plan.length > 1 ? `<button class="linebtn" data-act="leave:${i}:${k}" data-f="leave${i}${k}">${x.out ? 'Put back' : 'Leave out'}</button>` : ''}</li>`).join('')}</ul><div class="acts"><button class="btn" data-act="drop:${i}" data-f="drop">Don't start</button><button class="btn quiet" data-act="go:${i}" data-f="gonowbtn">Start now</button><span class="quietline count">${count}</span></div></div>`;
    }
    if (m.dropped) out += `<div><button class="linebtn" data-act="after:${i}" data-f="after${i}">Start it after all</button></div>`;
    if (m.left && m.left.length) out += `<p class="quietline">Left out: ${esc(m.left.join(', '))}.</p>`;
    if (m.jobs && m.jobs.length) out += `<ul class="agents">${m.jobs.map(byId).filter(Boolean).map((j) => agentRow(j)).join('')}</ul>`;
    return out;
  }).join('');
}
function bar(j) {
  const names = STEPS[j.kind], view = S.shown === '' ? j.at : Number(S.shown);
  return `<ol aria-label="Steps">${names.map((name, i) => {
    const skipped = (j.skipped || []).includes(i), done = !skipped && (i < j.at || j.state === 'done'), cur = i === j.at && j.state !== 'done';
    const cls = skipped ? 'skipped' : done ? 'done' : cur ? `going current ${['stuck', 'quiet', 'failed'].includes(j.state) ? 'bad' : ''}` : 'waiting';
    const words = skipped ? 'not needed' : cur ? ({ running: time(j.t), stuck: 'stuck', quiet: 'no sign', failed: 'failed', stopped: 'stopped', ask: 'needs you', try: 'needs you' }[j.state] || '') : done ? time(j.log[i].length ? LONG[name] || 60 : 60) : BEFORE[name] || '';
    return `<li class="${cls}${i === view ? ' viewed' : ''}"><button data-act="step:${i}" data-f="step${i}" aria-pressed="${i === view}"><span class="seg"></span><span class="label"><b>${name}</b><span class="words${cur && (j.state === 'ask' || j.state === 'try') ? ' you' : cur && ['stuck', 'quiet', 'failed'].includes(j.state) ? ' bad' : ''}">${words}</span></span></button></li>`;
  }).join('')}</ol>`;
}
function jobTalk(j) {
  const view = S.shown === '' ? j.at : Number(S.shown), name = stepName(j, view);
  if ((j.skipped || []).includes(view)) return '<p class="quietline">Not needed: the review found nothing to fix.</p>';
  if (name === 'You try it') return `<p class="said">${view < j.at ? `You tried version ${j.v || 1} and said to build it.` : j.state === 'try' ? `Version ${j.v || 1} is ready. It shows the order list with the day\'s totals at the top, one line for each order, and what's late in bold.` : 'This comes after the drawing. Nothing is built until you say so.'}</p>${j.state === 'try' && view === j.at ? '<p><button class="btn" data-act="not:Opening the design">Try the design</button></p>' : ''}`;
  if (view > j.at) return `<p class="quietline">Not started. ${BEFORE[name] ? `${Cap(BEFORE[name])} here.` : ''}</p>`;
  const live = view === j.at && j.state === 'running';
  const lines = j.log[view].map((l, i) => { const key = `${j.id}.${view}.${i}`, open = S.open[key]; return `<li class="line2${l.bad ? ' bad' : ''}">${l.detail ? `<button data-act="line:${key}" data-f="l${key}" aria-expanded="${!!open}"><span><b>${esc(l.what)}</b> ›</span><time>${time(l.t)}</time></button>${open ? `<pre>${esc(l.detail)}</pre>` : ''}` : `<div><span><b>${esc(l.what)}</b></span><time>${time(l.t)}</time></div>`}</li>`; }).join('');
  const msgs = j.msgs[view].map((m) => (m.who === 'you' ? `<div class="own-msg">${esc(m.words)}</div>` : `<div class="reply said">${esc(m.words)}</div>`)).join('');
  return `<ul class="log">${lines}</ul>${msgs}${live ? `<p class="now-line">${mark(j)} At work</p>` : ''}`;
}
function jobFoot(j) {
  const line = (words, buttons) => `<div class="stands"><p>${words}</p><div class="acts">${buttons}</div></div>`;
  const b = (label, act, cls = '') => `<button class="btn ${cls}" data-act="${act}" data-f="b${label}">${label}</button>`;
  const kept = j.files ? `${j.files} changed files are kept on its own branch.` : 'Nothing was changed yet.';
  if (S.ask === `stop${j.id}`) return line(`<b>Stop this ${j.kind === 'screen' ? 'work' : 'fix'}?</b> ${kept} Nothing is merged.`, b('Stop it', `stop:${j.id}`, 'go') + b('Never mind', 'never'));
  if (S.ask === `bin${j.id}`) return line('<b>Throw it away?</b> Its changes and its branch go. Main isn\'t touched.', b('Throw it away', `bin:${j.id}`, 'go') + b('Keep it', 'never'));
  if (j.state === 'ask') return `<div class="asked2" role="group" aria-label="Merge it?"><h2>Merge it?</h2><p>It's built and reviewed, and all checks passed. ${j.files || 2} files changed.</p><div class="acts">${b('Yes, merge it', `merge:${j.id}`, 'yes')}${b('No', `no:${j.id}`)}</div></div>`;
  if (j.state === 'try') return `<div class="asked2" role="group" aria-label="Build it?"><h2>Build version ${j.v || 1}?</h2><p>A developer builds it, it's reviewed, and then you're asked before it's merged. To change something, just write it.</p><div class="acts">${b('Yes, build it', `build:${j.id}`, 'yes')}${b('Not now', `ask:stop${j.id}`)}</div></div>`;
  if (j.state === 'stuck') return line('<b class="bad">It\'s stuck.</b> The test says two mails are sent. Tell it what to try, below.', b('Try again', `retry:${j.id}`) + b('Stop', `ask:stop${j.id}`));
  if (j.state === 'quiet') return line(`<b class="bad">No sign of it for ${time(j.silent)}.</b> Restarting keeps what it has changed.`, b('Restart it', `retry:${j.id}`, 'go') + b('Stop', `ask:stop${j.id}`));
  if (j.state === 'failed') return line(`<b class="bad">It couldn't finish.</b> ${kept}`, b('Try again', `retry:${j.id}`, 'go') + b('Throw away', `ask:bin${j.id}`));
  if (j.state === 'stopped') return line(`<b>${j.no ? 'You said no, so nothing was merged.' : 'You stopped it.'}</b> ${kept}`, b('Continue', `cont:${j.id}`, 'go') + b('Throw away', `ask:bin${j.id}`));
  if (j.state === 'done') return line(`<b>Merged.</b> It took ${time(j.total)} from your line to here.`, '');
  return '';
}

/* ---- drawing: a part is only replaced when it differs, so the box keeps its cursor ---- */
const $ = (q) => document.querySelector(q), last = new Map(), box = $('.box textarea');
function put(q, html) { if (last.get(q) === html) return; last.set(q, html); const el = $(q), f = el.contains(document.activeElement) && document.activeElement.dataset.f; el.innerHTML = html; if (f) { const again = el.querySelector(`[data-f="${CSS.escape(f)}"]`); if (again) again.focus({ preventScroll: true }); } }
const draftKey = () => (S.view === 'job' ? `j${S.job}` : `c${S.project}`);
function draw() {
  let j = S.view === 'job' ? byId(S.job) : null;
  if (S.view === 'job' && !j) { S.view = 'now'; }
  const chat = S.view === 'chat' || S.view === 'job';
  document.body.dataset.view = chat ? 'chat' : S.view;
  put('#side', side()); put('#tabs', tabs());
  put('#main', S.view === 'now' ? now() : '');
  if (chat) {
    const el = $('.talk'), atEnd = el.scrollHeight - el.scrollTop - el.clientHeight < 60, before = last.get('.talk .column');
    if (j) {
      put('.chathead', `<button class="back" data-act="now" aria-label="Back">‹</button><h1>${esc(j.title)}</h1><span class="gap"></span><span class="tools">${['running', 'stuck', 'quiet'].includes(j.state) ? `<button class="underlined" data-act="ask:stop${j.id}" data-f="headstop">Stop</button>` : ''}</span>`);
      put('.steps', bar(j)); put('.talk .column', jobTalk(j)); put('.foot2', jobFoot(j));
      const view = S.shown === '' ? j.at : Number(S.shown), who = WHO[stepName(j, view)];
      $('.to').textContent = who === 'merge' ? 'To the lead' : `To the ${who}`;
      box.placeholder = who === 'merge' ? 'Say something about this merge' : `Say something to the ${who}`;
    } else {
      put('.chathead', `<button class="back" data-act="chats" aria-label="Back">‹</button><h1>${S.project}</h1><span class="gap"></span>`);
      put('.steps', ''); put('.talk .column', leadTalk()); put('.foot2', '');
      $('.to').textContent = 'To the lead'; box.placeholder = 'fix the double email and the button spelling';
    }
    $('.box').hidden = !!j && j.state === 'done';
    const want = S.drafts[draftKey()] || ''; if (box.value !== want) box.value = want;
    if (before !== last.get('.talk .column') && (atEnd || !before)) el.scrollTop = el.scrollHeight;
  }
  keep();
}
function go(view, more = {}) { Object.assign(S, { view, ask: '', shown: '' }, more); last.delete('.talk .column'); draw(); if (view === 'now') scrollTo(0, 0); }
function tell(words) { $('#tell').textContent = words; }

const DO = {
  now: () => go('now'), chats: () => go('chats'), lead: (p) => { go('chat', { project: p }); if (matchMedia('(min-width: 900px)').matches) box.focus(); },
  open: (id) => { const j = byId(Number(id)); go('job', { job: j.id, project: j.project }); },
  step: (i) => { const j = byId(S.job); S.shown = Number(i) === j.at ? '' : i; },
  line: (key) => { S.open[key] = !S.open[key]; },
  donefold: () => { S.doneOpen = !S.doneOpen; },
  leave: (i, k) => { const m = S.talk[S.project][i]; m.plan[k].out = !m.plan[k].out; if (m.held) m.held.left = HOLD; if (m.plan.every((x) => x.out)) start(m); },
  drop: (i) => { const m = S.talk[S.project][i]; m.plan.forEach((x) => { x.out = true; }); start(m); m.dropped.forEach((x) => { x.out = false; }); },
  go: (i) => start(S.talk[S.project][i]),
  after: (i) => { const m = S.talk[S.project][i]; m.plan = m.dropped; delete m.dropped; start(m); },
  ask: (what) => { S.ask = what; }, never: () => { S.ask = ''; },
  stop: (id) => { const j = byId(Number(id)); j.state = 'stopped'; S.ask = ''; tell('Stopped.'); },
  cont: (id) => { const j = byId(Number(id)); delete j.no; j.state = j.kind === 'screen' && j.at === 1 ? 'try' : 'running'; },
  bin: (id) => { const n = Number(id); S.jobs = S.jobs.filter((j) => j.id !== n); S.talk[S.project].push({ who: 'lead', words: 'Thrown away. Main is as it was.' }); go('now'); },
  retry: (id) => { const j = byId(Number(id)); j.state = 'running'; j.t = LONG[stepName(j)] * .45; j.log[j.at].push({ t: j.total, what: 'Tries again, another way' }); },
  merge: (id) => { const j = byId(Number(id)); j.state = 'done'; j.log[j.at].push({ t: j.total, what: 'Merged into main, with your yes' }); S.shown = ''; tell('Merged.'); },
  no: (id) => { const j = byId(Number(id)); j.state = 'stopped'; j.no = true; tell('Nothing was merged.'); },
  build: (id) => { const j = byId(Number(id)); j.state = 'running'; j.at = 2; j.t = 0; j.file = 'shop/orders.html'; S.shown = ''; },
  stopall: () => { S.jobs.forEach((j) => { if (['running', 'stuck', 'quiet'].includes(j.state)) j.state = 'stopped'; }); S.talk[S.project].forEach((m) => { if (m.held) DO.drop(S.talk[S.project].indexOf(m)); }); tell('All work stopped.'); },
  not: (what) => { tell(`${what} isn't part of this drawing.`); alert0(`${what} isn't part of this drawing.`); },
};
let noteUntil = 0;
function alert0(words) { const t = $('#tell'); t.className = 'toast'; t.textContent = words; noteUntil = Date.now() + 2500; }

document.addEventListener('click', (e) => { const b = e.target.closest('[data-act]'); if (!b) return; const [act, ...rest] = b.dataset.act.split(':'); DO[act](...rest); draw(); });
box.addEventListener('input', () => { S.drafts[draftKey()] = box.value; draw(); });
box.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('.box').requestSubmit(); } });
$('.box').addEventListener('submit', (e) => {
  e.preventDefault(); const words = box.value.trim(); if (!words) return;
  S.drafts[draftKey()] = ''; box.value = '';
  if (S.view === 'chat') send(words);
  else {
    const j = byId(S.job), view = S.shown === '' ? j.at : Number(S.shown), who = WHO[stepName(j, view)];
    if (/^\s*stop[.!]?\s*$/i.test(words)) { j.state = 'stopped'; j.msgs[view].push({ who: 'you', words }, { who: 'them', words: 'Stopped. What was built is kept.' }); }
    else if (j.state === 'try') { j.msgs[0].push({ who: 'you', words }, { who: 'them', words: 'Got it. Drawing version 2 with that.' }); j.v = (j.v || 1) + 1; j.at = 0; j.t = LONG.Draw * .55; j.state = 'running'; S.shown = ''; }
    else {
      j.msgs[view].push({ who: 'you', words }, { who: 'them', words: ANSWER[who] });
      if (j.state === 'stuck' || j.state === 'quiet') { DO.retry(j.id); j.msgs[view].at(-1).words = 'That helps. Trying it that way.'; }
    }
  }
  draw(); const el = $('.talk'); el.scrollTop = el.scrollHeight;
});
addEventListener('message', (e) => {
  const m = e.data || {};
  if (m.mode) document.documentElement.dataset.mode = m.mode;
  if (m.speed !== undefined) S.speed = m.speed;
  if (m.look) { begin(m.look); last.clear(); box.value = ''; }
  draw();
});

try { S = JSON.parse(localStorage.getItem(KEEP) || 'null'); } catch { S = null; }
if (!S || !S.jobs) begin('start');
let then = Date.now();
setInterval(() => {
  const nowMs = Date.now(), real = Math.min((nowMs - then) / 1000, 2); then = nowMs;
  if (noteUntil && nowMs > noteUntil) { noteUntil = 0; $('#tell').className = 'unseen'; }
  PROJECTS.forEach((p) => S.talk[p].forEach((m) => {
    if (!m.held || m.held.still || (S.drafts[`c${p}`] || '').trim()) return;
    m.held.left -= real; if (m.held.left <= 0) start(m);
  }));
  S.jobs.forEach((j) => advance(j, real * S.speed));
  draw();
}, 500);
draw();
