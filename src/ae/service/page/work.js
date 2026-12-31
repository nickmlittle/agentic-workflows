// Draws pieces of work and what waits for the owner: the work with its steps and its worker, and the inbox. What it says
// comes from `work-rules.js`. The bar and whoever is open beside the talk go by what's here: see `bar.js` and `beside.js`.

import * as api from './api.js';
import * as asks from './asks.js';
import { $, after, askKey, bullets, button, clock, draft, drafts, forget, fresher, h, hasSeen, homeless, marked, noteSeenWork, opens, ownWords, patch, prose, redraw, ring, narrow, small, spin, turned, ui, when, wide } from './kit.js';
import { drawLooks, ticksOf } from './looked.js';
import * as rules from './rules.js';
import { many } from './rules.js';
import * as trying from './trying.js';
import * as work from './work-rules.js';

let page; // what `page.js` gives: kept, entriesOf, fetchPart, talks, tell, answer, go, changed, look, draw, wrong, say, again
export const begin = (given) => { page = given; };

/* ---- what's there ---- */
const works = new Map(); // task -> all of it
let tools = [];
const loading = new Map(), files = new Map();
export const clear = () => { works.clear(); files.clear(); shots.clear(); showing.clear(); trying.clear(); };

const again = new Map();
export async function fetchWork(task) {
  if (loading.has(task)) { loading.set(task, true); return; } // once more after this
  loading.set(task, false);
  try {
    const one = { ...work.flat(await api.get('work', { id: task })), asked: Date.now() };
    for (const each of one.decisions) page.keep('decisions', each);
    works.set(task, one);
  } finally { const more = loading.get(task); loading.delete(task); if (more) await fetchWork(task); }
}
export const toolsThere = () => tools;
export async function fetchTools() { try { ({ tools } = await api.get('tools')); } catch { tools = []; } }
/** All that isn't over, and merged work that the owner hasn't looked at yet. */
export const load = () => Promise.all([fetchTools(), ...[...page.kept.tasks.values()].filter((one) => one.state !== 'dropped' && !(one.state === 'done' && hasSeen(one.id))).map((one) => tryWork(one.id)), ...[ui.desk?.task, ui.beside].filter((id) => id && page.kept.tasks.has(id)).map(tryWork)]);
/** If one piece of work can't be read, the rest of the page goes on, and this is asked for again. */
async function tryWork(task) {
  try { await fetchWork(task); } catch (error) {
    if (error instanceof api.Down || error instanceof api.Locked) throw error;
    clearTimeout(again.get(task)); again.set(task, setTimeout(() => { if (!ui.down) tryWork(task).then(() => page.changed()).catch(() => {}); }, 5000));
  }
}
/** What a change was about, before the page takes it in. So a question never comes without its work. */
export async function follow(changes) {
  const ids = new Set(changes.tasks.map((one) => one.id));
  for (const name of ['stages', 'attempts', 'evidence', 'findings', 'decisions']) for (const one of changes[name]) if (one.task) ids.add(one.task);
  const switched = new Set(changes.decisions.filter((one) => ['switch', 'rips'].includes(one.kind)).map((one) => one.project)); // that's no change of the work itself
  for (const [id, one] of works) if (switched.has(one.task.project)) ids.add(id);
  if (changes.decisions.some((one) => ['work', 'switch'].includes(one.kind) && one.state === 'open')) fetchTools().then(() => page.changed());
  await Promise.all([...ids].map((id) => fetchWork(id).catch(() => {})));
}

const attemptOf = (conversation) => { const talk = page.kept.worker_conversations.get(conversation); return talk && page.kept.attempts.get(talk.attempt); };
export const taskOf = (decision) => decision.task || attemptOf(decision.conversation)?.task || '';
const latest = (decision) => page.kept.decisions.get(decision.id) || decision;
/** What's open about a piece of work that has begun. */
function questionOf(one) {
  const open = [...page.kept.decisions.values()].filter((each) => each.state === 'open' && taskOf(each) === one.task.id && (each.kind !== 'work' || one.task.base));
  return open.sort((a, b) => a.asked.localeCompare(b.asked)).at(-1);
}
export const talkOf = (one, attempt) => one.worker_conversations.find((talk) => talk.attempt === attempt.id) || [...page.kept.worker_conversations.values()].find((talk) => talk.attempt === attempt.id);
export const entriesOf = (one, attempt) => { const talk = talkOf(one, attempt); return talk ? page.entriesOf(talk.id) : []; };
/** When a limit is over, as its worker was told. */
function untilOf(one) {
  const last = work.triesOf(one, work.current(one)).at(-1);
  if (last?.how !== 'limit') return '';
  const at = rules.trouble(entriesOf(one, last))?.until;
  return at ? clock(at * 1000) : '';
}
/** What `work-rules.js` needs to know besides the records. */
function around(one) {
  return { question: questionOf(one), down: Boolean(ui.down), until: untilOf(one), clock: when, seen: hasSeen(one.task.id), tools };
}

let away = 0; // since when ae isn't running, as nobody is at anything then
const heardAt = new Map(); // conversation -> when something came in from there
/** A sign of life from whoever is at a piece of work. */
export const hears = (conversation) => heardAt.set(conversation, Date.now());
const heardOf = (one, attempt) => {
  const talk = attempt?.state === 'going' && talkOf(one, attempt);
  return talk && page.talks.get(talk.id)?.there ? Math.max(Date.parse(attempt.began), heardAt.get(talk.id) || 0, ...page.entriesOf(talk.id).filter((each) => each.by !== 'owner').map((each) => Date.parse(each.made) || 0)) : 0;
};
/** The same for the bar, with the time, and what's known of whoever is at it now. */
export function aroundNow(one) {
  away = ui.down ? away || Date.now() : 0;
  const stage = work.current(one), last = work.triesOf(one, stage).at(-1);
  return { ...around(one), at: away || Date.now(), tests: work.roleOf(stage) ? testsBy(one, stage) : 0, heard: heardOf(one, last) };
}
const isOpen = (task) => ui.beside === task || ui.desk?.task === task;
/** What the bar has below a lead, in the order it was begun: { one, more, merged }. Merged work stays until it was looked at. */
export function inBar(conversation) {
  return [...works.values()].filter((one) => one.task.conversation === conversation).sort((a, b) => a.task.made.localeCompare(b.task.made))
    .map((one) => ({ one, more: aroundNow(one), merged: one.task.state === 'done' && Boolean(one.task.tidied) && !work.isDesign(one) }))
    .filter(({ one, more }) => work.line(one, { ...more, seen: more.seen && !isOpen(one.task.id) }));
}
/** Hears what those say who are at work now, also if they aren't on screen: whether they run tests, and that they're still there. */
export function listenToAll() { for (const one of works.values()) if (!work.over(one)) { const last = one.attempts.at(-1); if (last?.state === 'going' && last.role !== 'ae') listenTo(one, one.stages.find((stage) => stage.id === last.stage), last); } }
/** Where what has begun there and isn't over is to land. */
export const begunIn = (project) => [...works.values()].filter((one) => one.task.project === project && one.task.base && !work.over(one)).map((one) => one.task.agreed.lands);
export const loaded = () => works;
export const roleOf = (decision) => attemptOf(decision.conversation)?.role || '';
export const goingOn = () => [...works.values()].some((one) => one.task.base && !work.over(one));

/* ---- what waits for the owner, across projects. What's answered keeps its place until they leave ---- */
function inbox() {
  const found = new Map();
  for (const decision of page.kept.decisions.values()) {
    const key = work.keyOf(decision), task = taskOf(decision), one = works.get(task), open = decision.state === 'open';
    if (!(open && !work.quiet(decision, one)) && !ui.visit.has(key)) continue;
    const had = found.get(key), first = had ? Math.min(had.at, Date.parse(decision.asked)) : Date.parse(decision.asked);
    if (had && (had.open || had.decision.asked > decision.asked) && !open) { had.at = first; continue; }
    const conversation = one?.task.conversation || page.kept.tasks.get(task)?.conversation || decision.conversation, attempt = attemptOf(decision.conversation);
    if (!page.kept.conversations.has(conversation)) continue;
    found.set(key, { key, decision, one, open, at: first, conversation, attempt, name: page.kept.projects.get(decision.project)?.name || '', by: work.whoAsks(decision, attempt) });
  }
  for (const it of [...found.values()]) {
    const all = togetherWith(it.decision);
    if (all.length) { if (all[0] === it.decision) it.all = all; else found.delete(it.key); }
  }
  return [...found.values()].sort((a, b) => a.at - b.at);
}
const togetherWith = (decision) => (decision.kind === 'work' ? rules.inOne(decision, page.kept.decisions.values()) : []);
export const waiting = () => inbox().filter((one) => one.open);
const headOfAll = (all) => `Start ${all.length === 2 ? 'both' : `all ${all.length}`} of these?`;
export const headOf = ({ decision, one, by, all }) => (all ? headOfAll(all) : work.ABOUT_WORK.includes(decision.kind) ? work.headOf(decision, one, tools) : decision.kind === 'tickets' ? `${decision.about.name}: ${many(decision.about.changes.length, 'ticket change')}` : rules.heading(decision, by));
function aboutOf({ decision, one, all }) {
  if (all) return all.map((each) => each.about.title).join(', ');
  const { kind, about } = decision;
  if (kind === 'merge') { const all = filesAt(one, about.sha); return [work.short(about.sha), all && !all.problem && work.sum(all)].filter(Boolean).join(', '); }
  if (kind === 'work') return 'Nothing has started yet';
  if (kind === 'switch') return about.checks ? rules.oneLine(about.checks) : 'It has no checks';
  if (kind === 'held' || kind === 'skip') return 'The work waits';
  if (kind === 'tickets') return 'Approve all, some or none';
  if (kind === 'trust') return about.folders.map(homeless).join(', ');
  return kind === 'permission' ? rules.oneLine(rules.inPlace(decision.question)) : 'Choose one, or say it in your own words';
}
const byDraft = (key) => Boolean(drafts[askKey(key)]);
/** What the list of waiting things looks like, to know when to draw it again. */
export const sigOf = (list) => list.map((one) => [one.key, one.open, one.decision.state, byDraft(one.key), headOf(one), aboutOf(one)]);
/** Which work it's about, unless the question says so itself, and in which project. */
export const whoseIs = (it) => [!it.all && it.one && !headOf(it).includes(it.one.task.title) && it.one.task.title, it.name].filter(Boolean).join(', ');

/* ---- what changed, as git sees it ---- */
function filesOf(one, stage, sig, given = {}) {
  if (!one) return null;
  const key = `${one.task.id}/${stage || sig}/${given.since || ''}`, had = files.get(key);
  if (!had || had.sig !== sig) {
    const next = { sig, told: had?.told || null };
    files.set(key, next);
    api.get('files', { task: one.task.id, ...(stage && { stage }), ...given }).then((told) => { next.told = told; page.changed(); }).catch((error) => { if (had?.told) next.sig = ''; else if (error instanceof api.Down || error instanceof api.Locked) files.delete(key); else { next.told = { files: [], problem: error.message }; page.changed(); } });
    return next.told;
  }
  return had.told;
}

const filesAt = (one, sha, given) => work.onlyOf(filesOf(one, '', sha, given), sha);

/* ---- drawing ---- */
export const sec = (head, ...inside) => h('section', { class: 'sec' }, h('h4', {}, head), inside);
export const fact = (mark, cls, ...words) => h('li', {}, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('div', {}, words));
export const facts = (...list) => h('ul', { class: 'facts' }, list);
/** What a new version of designs is: what the owner said, and what the lead made of it. */
export const changeOf = ({ words, changes, stays, unsure }) => [h('p', { class: 'muted' }, `You said: "${words}"`), facts(fact('+', '', h('b', {}, 'Changed: '), changes), fact('=', '', h('b', {}, 'Stays: '), stays), unsure && fact('?', 'unsure', h('b', {}, 'Not sure: '), unsure))];
const diffLines = (text) => work.diffOf(text).map((one) => h('span', { class: one.k }, one.text || ' '));
function drawFile(key, f) {
  const what = f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.') : f.text ? [h('pre', { class: 'exact' }, diffLines(f.text)), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')] : h('p', { class: 'muted' }, f.how === 'renamed' ? 'Only its name is different.' : 'Nothing in it is different.');
  return h('li', {}, opens(`${key}${f.path}`, h('span', {}, h('code', {}, f.before ? `${f.before} > ${f.path}` : f.path), f.how === 'deleted' ? ' deleted' : f.binary ? '' : ` +${f.added} −${f.removed}`), 'Changes', h('div', {}, what)));
}
export function drawFiles(key, told, head, words = 'Show') {
  if (!told) return h('p', { class: 'muted' }, 'Looking at what changed.');
  if (told.problem) return h('p', { class: 'muted' }, told.problem);
  if (!told.files.length) return h('p', { class: 'muted' }, 'No file is different.');
  return opens(key, head || work.sum(told), words, h('ul', { class: 'files' }, told.files.map((f) => drawFile(key, f)), told.more > 0 && h('li', { class: 'muted' }, `And ${many(told.more, 'more file', 'more files')}, too many to show here.`)));
}

/** How serious it is always comes first, in a place of its own. Once something came of it the label is quiet. */
export const drawWeight = (f, over) => { const [word, cls] = work.weightOf(f.weight); return h('span', { class: `how ${cls} ${over ? 'over' : ''}` }, word); };
const why = (f, rest) => h('div', {}, rest && h('p', { class: 'muted' }, rest), f.fix && h('p', { class: 'muted' }, `What the reviewer would do: ${f.fix}`));
function drawFinding(one, f, key) {
  const [head, rest] = work.halves(f.text), came = work.cameOf(one, f);
  return h('li', { class: 'finding' }, drawWeight(f, came.over), h('div', {}, h('b', {}, head),
    h('p', { class: 'came' }, came.head && h('b', {}, `${came.head}. `), came.text),
    (rest || f.fix) ? opens(`${key}${f.id}`, h('code', {}, f.place), 'Why it matters', why(f, rest)) : h('p', {}, h('code', {}, f.place))));
}
/** How many the builder says it's done with. It's only its word, and ae checks after its report. */
function toldDone(one, list) { const all = list.filter((f) => f.weight !== 'note'), done = all.filter((f) => work.tickOf(one, f)).length; return `What it has to fix${done ? `: the builder says that ${done} of ${all.length} ${done === 1 ? 'is' : 'are'} done` : ''}`; }
/** While they're being fixed it's a line each, with what the builder says of it as it goes on. */
function drawToDo(one, list, key) {
  const notes = list.filter((f) => f.weight === 'note').length;
  return [h('ul', { class: 'findings todo' }, list.filter((f) => f.weight !== 'note').map((f) => { const [head, rest] = work.halves(f.text), tick = work.tickOf(one, f); return h('li', { class: 'finding' }, drawWeight(f, false), opens(`${key}${f.id}`, h('span', {}, h('span', { class: 'box', 'aria-hidden': 'true' }, !tick ? '[ ]' : tick.state === 'fixed' ? '[x]' : '[-]'), ' ', h('b', {}, head)), 'Show', h('div', {}, why(f, rest), h('p', { class: 'muted' }, h('code', {}, f.place)))), tick && h('p', { class: 'came muted' }, tick.state === 'fixed' ? 'The builder says it\'s fixed.' : 'The builder says it leaves this as it is.', tick.came && ` ${tick.came}`)); })),
    notes > 0 && h('p', { class: 'muted' }, notes === 1 ? 'The observation isn\'t for fixing. It\'s at the review.' : `The ${notes} observations aren't for fixing. They're at the review.`)];
}
const drawFindings = (one, list, key) => h('ul', { class: 'findings' }, list.map((f) => drawFinding(one, f, key)));
const drawChecks = (list, key) => facts(list.map((c) => { const words = [c.code ? h('code', {}, c.text) : c.text, c.words && `: ${c.words}`]; return fact(c.mark, c.mark === '!' ? 'bad' : c.mark === '?' ? 'unsure' : '', c.out ? opens(`${key}${c.text}`, h('span', {}, words), 'What it said', h('pre', { class: 'exact' }, c.out)) : words); }));

const turn = (key) => { ui.own[key] = !turned(key); page.changed(); document.querySelector(`[data-f="${CSS.escape(`${askKey(key)}words`)}"]`)?.focus(); };
/** `rows` go in between, `about` is what a yes is to, if that's more than the question itself has. */
const choicesOf = (decision, options, own, { talk = false, rows = [], about = decision.about } = {}) => asks.answers(decision.id, [...options.map((one) => ({ id: one.id, f: one.f, words: [one.label, decision.pick?.includes(one.id) && h('span', { class: 'pick' }, ' · the lead\'s pick')], detail: one.detail, off: one.off || Boolean(ui.down), then: one.then || (() => page.answer(decision, [one.id])) })),
  ...(own ? [{ id: 'own', words: own.name, detail: own.detail, open: turned(decision.id), then: () => turn(decision.id) }] : []), ...rows], { about: [decision.kind, about, options.map((one) => one.label)], box: talk });
const ownOf = (decision, own) => own && turned(decision.id) && ownWords(askKey(decision.id), own.label, own.go, (words) => page.answer(decision, [own.id], words));

/* The approval of a piece of work */
const gone = (tool) => tools.find((one) => one.name === tool && !one.there);
function pickTool(decision, row, open, same) {
  const value = (tool, model) => `${tool}|${model || 'auto'}`, own = value(row.tool, row.model), all = new Map([[own, row]]);
  for (const one of tools) for (const model of one.models?.length ? one.models : ['auto']) if (!all.has(value(one.name, model))) all.set(value(one.name, model), { tool: one.name, model });
  const list = [...all].sort(([a], [b]) => tools.findIndex((one) => one.name === a.split('|')[0]) - tools.findIndex((one) => one.name === b.split('|')[0])), missing = gone(row.tool);
  const use = async (e) => { const [tool, model] = e.target.value.split('|'); if (!await page.tell('use', { task: decision.task, role: row.role, tool, model })) page.changed(true); };
  const box = open ? h('select', { 'data-f': `${decision.task}${row.role}`, 'aria-label': row.label, onchange: use }, list.map(([key, one]) => h('option', { value: key, selected: key === own, disabled: Boolean(gone(one.tool)) }, gone(one.tool) ? `${work.toolName(one.tool)} (not on this laptop)` : work.labelOf(one)))) : h('span', {}, work.labelOf(row));
  return h('li', {}, h('b', {}, row.label), box, h('span', { class: `muted ${open && missing ? 'bad' : ''}` }, open && missing ? `${work.toolName(row.tool)} isn't on this laptop. Choose another.` : same ? 'New to the work, but the same kind of AI as the builder. It may miss the same things.' : row.words));
}
/** Who has something to do in it. Everyday work has no second review, so that one's tool doesn't matter. */
const doing = ({ about }) => work.whoDoes(about.workflow).filter((row) => about.agreed.level !== 'everyday' || row.role !== 'second review');
function whoDoes(decision, open) {
  const rows = doing(decision);
  return h('ul', { class: 'who' }, rows.map((row) => pickTool(decision, row, open, row.role !== 'builder' && row.tool === rows[0].tool)));
}
const howMany = ({ agreed }) => h('p', { class: 'muted' }, work.reviewsOf(agreed));
const NO_CHECKS = 'This project has no checks, so ae can\'t check the work itself. Only the reviewers look at it.';
const whatWas = ({ agreed, code }) => [agreed.changed && h('p', { class: 'prose' }, h('b', {}, 'Changed: '), agreed.changed), drawFrom({ code, agreed }), sec('What you\'ll have', prose(agreed.what)), sec('It\'s right when', bullets(agreed.right)), agreed.know && sec('Worth knowing', prose(agreed.know)), !agreed.checks && h('p', { class: 'prose bad' }, NO_CHECKS)];
/** What wasn't settled in a design, each with what it goes by. */
export const looseOf = (design) => h('ul', { class: 'facts loose' }, design.loose.map((one) => h('li', { 'data-open': String(!one.said) }, h('span', { class: `mark ${one.said ? '' : 'unsure'}`, 'aria-hidden': 'true' }, one.said ? '✓' : '?'), h('div', {}, h('b', {}, one.what), h('small', {}, one.said ? `You said: "${one.said}"` : `The lead's pick: ${one.pick}`)))));
/** Which design it's built from, or that the lead says it's for none. */
const drawFrom = ({ code, agreed: { design, designs } }) => (design ? sec('The design it\'s built from', h('p', { class: 'prose' }, `${rules.which(design).replace(/^v/, 'V')} of "${design.name}": ${design.called}.`, code && [' With all that\'s said of it: ', h('code', {}, code), '.'], ' ', button('See it', () => page.goDesign({ set: design.set, key: design.key }), 'plain', { 'data-f': `see${design.set}${design.key}` })), design.loose.length > 0 && looseOf(design))
  : designs === 'none' && h('p', { class: 'muted' }, 'Built without a design. The lead says that it isn\'t for any of those there are.'));
const theRest = (key, { agreed, workflow }, branch) => opens(`${key}rest`, agreed.not?.length ? 'What\'s left out, and where it goes' : 'Where it goes, and what ae checks', 'Show', h('div', { class: 'brief' }, agreed.not?.length > 0 && h('section', {}, h('h3', {}, 'Not in it'), bullets(agreed.not)),
  h('section', {}, h('h3', {}, 'Where it goes'), h('p', {}, work.takesUp({ agreed, workflow }) ? 'On a branch of its own' : 'Built on a branch of its own', branch && [', ', h('code', {}, branch)], work.takesUp({ agreed, workflow }) && [', which begins at the last commit of ', h('code', {}, agreed.branch.name), ' that you see above'], `. It goes into ${agreed.into} ${agreed.lands === 'github' ? 'on GitHub' : 'on this laptop'}, and only after your yes.`)),
  agreed.setup && h('section', {}, h('h3', {}, 'What gets a fresh copy ready'), h('p', {}, h('code', {}, agreed.setup))),
  agreed.checks && h('section', {}, h('h3', {}, 'What ae checks itself'), h('p', {}, h('code', {}, agreed.checks), ', after everything that\'s built or fixed.'), agreed.leaves_out && h('p', {}, `They leave something out: ${agreed.leaves_out}`))));
function whoFolded(decision, missing) {
  const key = `${decision.task}who`;
  if (missing && !ui.opened.has(`${key}!`)) { ui.opened.add(key); ui.opened.add(`${key}!`); }
  return h('section', { class: 'sec' }, h('h4', {}, 'Who does it'), opens(key, missing ? h('span', { class: 'bad' }, `${work.toolName(missing.tool)} isn't on this laptop, so it can't ${missing.role === 'builder' ? 'build' : 'review'}. Choose who does.`) : work.whoLine(decision.about.workflow, decision.about.agreed), 'Choose', h('div', {}, whoDoes(decision, true), h('p', { class: 'muted' }, `The stages: ${work.takesUp(decision.about) ? '' : 'build, '}${({ everyday: 'review, fix', risky: 'review, fix, and only if needed a second review and final fixes' })[decision.about.agreed.level] || 'first review, fix, second review, final fixes'}, done.`))), howMany(decision.about));
}
/** The AI tools that nothing holds in its folder here, of those that would do any of these. */
const freeIn = (decisions) => [...new Set(decisions.flatMap((one) => doing(one)).map((one) => one.tool))].map((tool) => tools.find((one) => one.name === tool)).filter((one) => one?.there && one.not_held);
const drawFree = (free) => free.map((one) => h('p', { class: 'prose' }, `On this laptop, ae can't hold ${one.label} inside its folder. It's told to stay there, but nothing stops it.`));
/** What the workers may reach. */
function limits(decision) {
  return [h('p', { class: 'muted' }, 'They may use the network.'), drawFree(freeIn([decision]))];
}
/** An AI tool that isn't here, of those that would do it. */
export const whoIsMissing = (decision) => doing(decision).find((row) => gone(row.tool));
/** All that's agreed, for beside the design. What's left out isn't folded, as the yes there is for every word. */
export function drawAgreed(decision) {
  const { agreed } = decision.about, missing = whoIsMissing(decision);
  return [agreed.changed && sec('Changed since you were last asked', prose(agreed.changed)), sec('What it does', prose(agreed.what)), sec('It\'s right when', bullets(agreed.right)), agreed.know && sec('Worth knowing', prose(agreed.know)), agreed.not?.length > 0 && sec('Not in it', bullets(agreed.not)),
    !agreed.checks && h('p', { class: 'prose bad' }, NO_CHECKS), h('div', {}, whoFolded(decision, missing), limits(decision)), theRest(decision.task, { ...decision.about, agreed: { ...agreed, not: [] } }),
    h('p', { class: 'muted' }, 'Once it\'s built it\'s merged by itself if all is fine. Then ae tells you what to look at.')];
}
/** The same question where the design isn't beside it. The yes is only there. */
/** What ae says that answer does. */
const saysOf = (decision, id) => decision.options?.find((one) => one.id === id)?.detail;
function drawToDesign(decision, talk) {
  const { set, key } = rules.fromDesign(decision);
  return [h('p', { class: 'prose' }, `For "${decision.about.title}". You say yes beside the design, to exactly that one and all that's said there. Nothing is built before that.`),
    choicesOf(decision, [{ id: 'look', f: `${decision.task}look`, label: 'Look at it', then: () => page.goDesign({ set, key, decision: decision.id }) }, { id: work.START.no.id, label: 'Not yet', detail: saysOf(decision, work.START.no.id) }], null, { talk })];
}
function drawPropose(decision, talk) {
  if (rules.fromDesign(decision)) return drawToDesign(decision, talk);
  const missing = doing(decision).find((row) => gone(row.tool)), key = work.keyOf(decision), { START } = work, yes = (words = '') => page.answer(decision, [START.yes.id], words);
  const last = work.unheardIn(decision), merging = 'It\'s merged by itself if all is fine.';
  return [last && h('p', { class: 'prose' }, last), whatWas(decision.about), h('div', {}, whoFolded(decision, missing), limits(decision)), theRest(decision.task, decision.about),
    choicesOf(decision, [{ id: START.yes.id, f: `${decision.task}yes`, label: missing ? `Choose who ${missing.role === 'builder' ? 'builds' : 'reviews'} first` : START.yes.name, detail: missing ? undefined : saysOf(decision, START.yes.id), off: Boolean(missing), then: () => yes() }, { id: START.no.id, label: START.no.name, detail: saysOf(decision, START.no.id) }], null,
      { talk, rows: missing ? [] : [{ id: 'add', words: 'Approve it, and add something', detail: 'You write it first.', open: turned(key), then: () => turn(key) }] }),
    !missing && turned(key) && ownWords(askKey(key), 'What everyone who works on it should know', 'Approve it, with this', yes),
    h('p', { class: 'muted' }, ui.view ? `Or tell the lead what to change, such as "leave out the email". ${merging}` : `To change it, talk to the lead. ${merging}`)];
}

/** Several in one question. Each can be opened, and left out. */
function drawTogether(all, talk) {
  const box = { id: all[0].outcome.together, pick: all.map((one) => one.task) }, on = page.ticks(box), these = all.filter((one) => on.has(one.task));
  for (const one of all) if (!ui.shown.has(one.id)) ui.shown.set(one.id, Date.now());
  const missing = these.map((one) => doing(one).find((row) => gone(row.tool))).find(Boolean);
  const reviews = work.reviewsOfAll(all.map((one) => one.about)); // before their yes, and not only once one is opened
  const start = async (chosen) => { for (const one of all) if (!await page.answer(one, [chosen.includes(one) ? work.START.yes.id : work.START.no.id])) return; };
  const name = missing ? `Choose who ${missing.role === 'builder' ? 'builds' : 'reviews'} first` : !these.length ? 'Nothing is ticked' : these.length === all.length ? `Start ${all.length === 2 ? 'both' : `all ${all.length}`}` : `Start ${these.length}, leave ${all.length - these.length}`;
  return h('div', { class: 'ask asks', role: 'group', 'aria-label': headOfAll(all) }, marked('●', 'you', h('h3', {}, headOfAll(all)), h('div', { class: 'body' },
    all.some((one) => !one.about.agreed.checks) && h('p', { class: 'prose bad' }, NO_CHECKS), drawFree(freeIn(all)), // before their yes, and not only once it's opened
    reviews && h('p', { class: 'muted' }, reviews),
    asks.answers(box.id, [...all.map((one) => page.tickRow(box, one.task, [h('b', {}, one.about.title), h('span', { class: 'pick' }, ` ticket ${one.about.ticket}`)], { more: [
      one.about.agreed.know && h('div', {}, h('b', {}, 'Worth knowing: '), one.about.agreed.know),
      opens(`${one.task}one`, work.firstLines(one.about.agreed.what).text.split('\n')[0].replace(/^[-*] /, ''), 'What exactly', h('div', { class: 'each' }, whatWas(one.about), h('div', {}, whoFolded(one, doing(one).find((row) => gone(row.tool))), limits(one)), theRest(one.task, one.about)))] })),
      { id: '+yes', f: `${box.id}yes`, words: name, off: Boolean(!these.length || missing || ui.down), then: () => start(these) }, { id: '+none', words: 'None of them', detail: 'Nothing is started, and the tickets stay as they are.', off: Boolean(ui.down), then: () => start([]) }], { about: all.map((one) => [one.id, one.about]), box: talk }),
    h('p', { class: 'muted' }, `They go side by side, as many at once as your settings allow. Each is merged by itself if all is fine.`))));
}

/* What began on the owner's words */
const canStop = (one) => Boolean(one) && !work.over(one) && !one.task.held;
const stopButton = (one, where) => button('Stop it', async () => { if (await page.tell('hold', { task: one.task.id })) page.say('Stopped. Its files are kept.'); }, 'plain', { 'data-f': `${where}stop`, disabled: Boolean(ui.down), 'aria-label': `Stop it: ${one.task.title}` });

/* The merge */
/** What several said about the same thing is one point. Their own words can be opened. */
const drawNobody = (it, key) => fact('?', 'unsure', !it.said ? [it.head && h('b', {}, `${it.head} `), it.text, it.by && h('span', { class: 'muted' }, ` ${it.by.includes(' and ') ? 'Say' : 'Says'} ${it.by}.`)]
  : opens(key, h('span', {}, h('b', {}, `${it.head} `), it.text), it.said.length === 1 ? 'One said so' : `${it.said.length} said so`, h('ul', { class: 'words' }, it.said.map((one) => h('li', {}, h('b', {}, `${[one.by.replace(/^t/, 'T'), one.at].filter(Boolean).join(', ')}: `), `"${one.text}"`)))));
const lookId = (one) => `built/${one.task.id}`;
/** As no agent can see a screen. */
const lookWords = (one, pictured, blind) => {
  if (pictured) return ['An agent looked at it on a screen', 'You don\'t have to look first. ae took pictures there.'];
  if (!blind && work.isClaimed(one)) return ['An agent says that it saw how it looks', 'ae can\'t tell whether it did, so look yourself.'];
  return ['No agent has seen this', blind || 'On this laptop you look yourself.'];
};
const drawLookNow = (one, look, words, pictured = false, blind = '') => {
  const [head, why] = lookWords(one, pictured, blind);
  return h('section', { class: 'beside nobody' }, h('h4', {}, head), h('p', { class: 'muted' }, `${why} ${words}`), drawLooks(lookId(one), look, () => page.changed()));
};
const drawDiffer = (list, show, key) => facts(list.map((it, i) => fact('-', '', it.head && h('b', {}, `${it.head} `), it.text, h('span', { class: 'muted' }, ` ${it.by.includes(' and ') ? 'Say' : 'Says'} ${it.by}. `), button('Show it', () => show(it), 'plain', { 'data-f': `${key}${i}` }))));
function drawDiffers(design, list, earlier, show, pictured = false) {
  const open = () => page.goDesign({ set: design.set, key: design.key }), its = show || open;
  return sec('Different from what you chose', list.length ? drawDiffer(list, its, `${design.set}now`) : h('p', { class: 'prose' }, earlier.length ? 'The last reviewer names nothing.' : 'Nothing, as far as the agents say.'),
    earlier.length > 0 && [h('p', { class: 'muted' }, 'Said before the last review, so it may have been put right since:'), drawDiffer(earlier, its, `${design.set}earlier`)],
    h('p', { class: 'muted' }, pictured ? 'This is what the agents say. ae can\'t tell how closely they compared, so there may be more. ' : 'The agents compared the code of both. Nobody has seen them side by side, so there may be more. ', button(`See ${rules.which(design)}`, open, 'plain', { 'data-f': `${design.set}differs` })));
}

/* ---- what ae saw of it ---- */
const shots = new Map(); // task and picture -> its address, '' if it's gone, null while it's fetched
const showing = new Map(); // decision -> which picture, and for what difference
/** Asks once, and draws again when it's there. */
function once(kept, id, ask) {
  if (!kept.has(id)) {
    kept.set(id, null);
    ask().then((told) => { kept.set(id, told); page.changed(); }, () => kept.delete(id));
  }
  return kept.get(id);
}
const sawOf = (task) => [...shots].filter(([id]) => id.startsWith(task)).map(([id, url]) => [id, url !== null]);
/** Opens the finished screen, and the chosen design if there is one. With `picture`, at its size and in its state. */
function tryOut(decision, design, picture) {
  for (const side of design ? ['built', 'chosen'] : ['built']) {
    trying.start(`${decision.id}${side}`, { task: decision.task, side, sha: decision.about.sha, ...(picture && { name: picture }) }, () => page.changed());
  }
}
/** The finished screen beside the chosen design if there is one, each to try. Until they ask, ae's last picture. */
function drawSaw(decision, one, its) {
  const { pictures, design } = its, chosen = showing.get(decision.id), task = one.task.id, redrawn = () => page.changed();
  // A difference that has no picture of its own isn't shown with another one's.
  const at = chosen?.what && !chosen.picture ? null : pictures.find((each) => each.picture === chosen?.picture) || pictures.at(-1);
  const url = at && once(shots, `${task}${at.picture}`, async () => (await api.get('picture', { task, name: at.picture })).url);
  const says = (each) => `${each.width}×${each.height} of ${each.path}, for the ${each.by}${each.current ? '' : ', before the last change'}`;
  const built = `${decision.id}built`, chose = `${decision.id}chosen`, ran = trying.running(built);
  const picture = at && h('div', {}, h('p', { class: 'muted' }, `ae's picture: ${says(at)}`), url ? h('img', { src: url, alt: `The screen at ${says(at)}` }) : h('p', { class: 'muted' }, url === '' ? 'ae doesn\'t have this picture any more.' : 'Getting the picture.'));
  const screen = h('figure', {}, h('figcaption', {}, h('b', {}, 'As it was built. ')), trying.view(built, 'The finished screen', redrawn), !ran && (picture || h('p', { class: 'muted' }, 'No picture to show.')));
  const beside = design && h('figure', {}, h('figcaption', {}, h('b', {}, 'What you chose. '), rules.which(design)),
    trying.view(chose, rules.which(design), redrawn) || h('p', { class: 'muted' }, 'It runs when you ask for it.'));
  return h('section', { class: 'sec saw', id: `saw${decision.id}` }, h('h4', {}, design ? 'The finished screen, beside what you chose' : 'What ae pictured for the agents'),
    chosen?.what && h('p', { class: 'prose' }, h('b', {}, chosen.what), chosen.picture ? (design ? ' The design opens at its start, so go to the same place on it yourself.' : '') : ' No picture shows this one, so ae doesn\'t know how to get to it. Both open at their start.'),
    h('div', { class: design ? 'pair' : '' }, screen, beside),
    h('p', {}, button(design ? 'Try both side by side' : 'Try it', () => tryOut(decision, design, at?.picture), 'plain', { 'data-f': `${decision.id}try` })),
    pictures.length > 1 && h('p', {}, pictures.map((each, i) => [button(`${i + 1}. ${says(each)}`, () => { trying.close(built, redrawn); showing.set(decision.id, { picture: each.picture }); page.changed(); }, 'plain', { 'data-f': `${decision.id}shot${i}`, 'aria-pressed': String(each === at) }), ' '])),
    h('p', { class: 'muted' }, 'Both run shut off from the internet and from your files, with made-up data. You see what they draw, and it follows your clicks, keys and scrolling. ae can\'t tell what the agents made of it.'));
}
/** Puts one difference in front of them: both open, the finished screen as it was for the picture of this one. */
const showOn = (decision, design, pictures) => (point) => {
  const found = work.pictureOf(pictures, point)?.picture || '';
  showing.set(decision.id, { picture: found, what: point.head || point.text });
  tryOut(decision, design, found);
  requestAnimationFrame(() => $(`saw${decision.id}`)?.scrollIntoView({ block: 'nearest' }));
};
function drawMerge(decision, one) {
  const { about } = decision, its = work.mergeAsks(decision, one), all = filesAt(one, about.sha), since = its.changedSince ? filesAt(one, about.sha, { since: its.changedSince }) : null, added = approvalOf(one)?.words.trim(), { agreed } = one.task;
  const what = work.firstLines(agreed.what), found = one.findings, count = (list) => list.length, fixed = found.filter((f) => f.state === 'fixed'), left = found.filter((f) => f.state !== 'fixed' && f.weight !== 'note'), notes = found.filter((f) => f.state !== 'fixed' && f.weight === 'note');
  const came = [count(fixed) && `${count(fixed)} fixed`, count(left) && `${count(left)} left as ${count(left) === 1 ? 'it is' : 'they are'}: ${left.map((f) => work.halves(f.text)[0].replace(/\.$/, '').replace(/^[A-Z](?=[a-z ])/, (c) => c.toLowerCase())).join(', ')}`, count(notes) && `${count(notes)} too small to have fixed`].filter(Boolean).join(', ');
  const reviews = one.stages.filter((stage) => stage.plan.shows.includes('review') && stage.state === 'done').length;
  return [its.secret.length > 0 && facts(its.secret.map((it) => fact('!', 'bad', h('b', {}, `${it.names.slice(0, 20).join(', ')}${it.names.length > 20 ? ` and ${it.names.length - 20} more` : ''}. `), it.text))),
    h('pre', { class: 'exact' }, `${its.sha}  into  ${agreed.into}`), its.broken && h('p', { class: 'prose' }, h('b', {}, its.broken)), its.unheard && its.unheard.split('\n').map((one) => h('p', { class: 'prose' }, one)),
    its.since && h('section', { class: 'sec' }, h('h4', {}, its.head), h('p', { class: 'prose' }, its.since), its.answered && [h('p', { class: 'muted' }, 'The builder says:'), prose(its.answered)], since?.files.length > 0 && drawFiles(`${decision.id}since`, since)),
    (its.pictures.length > 0 || its.design) && drawSaw(decision, one, its),
    its.look.length > 0 && drawLookNow(one, its.look, its.current ? 'If you want to look too:' : 'Look at these before you merge:', its.current, its.blind),
    its.design && drawDiffers(its.design, its.differs, its.differed, showOn(decision, its.design, its.pictures), its.current),
    sec('What changes', h('div', { class: 'agreed' }, prose(what.text)), what.more && opens(`${decision.id}what`, h('span', { class: 'muted' }, 'It goes on.'), 'Show all of it', h('div', { class: 'whole' }, prose(agreed.what))),
      added && h('p', {}, `You added: "${added}"`), h('p', { class: 'muted' }, rules.onYour(approvalOf(one)) ? `Started ${rules.onYour(approvalOf(one))}` : 'As you approved it.'),
      opens(`${decision.id}files`, 'What\'s different in it', all && !all.problem ? work.sum(all) : 'Show', h('div', { class: 'whole' }, drawFiles(`${decision.id}each`, all)))),
    sec('Nobody checked', facts(its.nobody.map((it, i) => drawNobody(it, `nobody${i}${decision.id}`))),
      its.nobody.some((it) => it.said) && h('p', { class: 'muted' }, work.toldBy(its.nobody))),
    its.says.length > 0 && sec('What the agents say they looked at on a screen', facts(its.says.map((it) => fact('-', '', h('b', {}, `${it.by}: `), it.text)))),
    sec(its.works ? `ae checked, for ${its.sha}` : 'ae checked nothing about how it works', drawChecks(its.checked, decision.id)),
    sec(reviews ? `The ${reviews === 1 ? 'review' : `${reviews} reviews`} found ${count(found) ? many(count(found), 'thing') : 'nothing to fix'}` : 'There was no review', count(found) > 0 && opens(`${decision.id}found`, `${came}.`, 'Show each', drawFindings(one, found, decision.id)), its.leftOut && h('p', { class: 'muted' }, its.leftOut)),
    choicesOf(decision, its.plain ? [{ id: its.yes.id, label: its.yes.name }, { id: its.no.id, label: its.no.name }, ...its.options.filter((it) => !['no', 'round', its.yes.id].includes(it.id))] : its.options, its.first), ownOf(decision, its.first),
    h('p', { class: 'muted' }, `A yes is for ${its.sha} only. If it changes, you're asked again.`)];
}

/** What the owner is asked about work. It's the same everywhere it's shown. */
function drawAskW(asked, all, talk = false) {
  if (all) return drawTogether(all, talk);
  const decision = latest(asked), one = works.get(decision.task), { kind } = decision;
  if (!one) return h('p', { class: 'muted' }, 'Looking it up.');
  if (!ui.shown.has(decision.id)) ui.shown.set(decision.id, Date.now());
  const head = work.headOf(decision, one, tools);
  if (decision.state !== 'open') {
    const no = decision.state === 'withdrawn' || ['no', 'drop', 'change'].includes(decision.choices?.[0]);
    return h('div', { class: 'ask' }, marked(no ? '-' : '>', '', h('h3', {}, head), h('div', { class: 'body' }, h('p', { class: 'prose' }, work.result(decision, one)), decision.words && h('p', { class: 'prose' }, `You wrote: "${decision.words}"`), (kind !== 'work' || one.task.state !== 'proposed') && drafts[askKey(work.keyOf(decision))]?.trim() && h('p', { class: 'muted' }, `You had begun to write: "${drafts[askKey(work.keyOf(decision))].trim()}"`), kind === 'work' && opens(`${decision.id}was`, 'What it said', 'Show', h('div', { class: 'brief' }, whatWas(decision.about), whoDoes(decision))))));
  }
  const its = kind === 'held' && work.heldAsks(decision, one, tools);
  const body = kind === 'work' ? drawPropose(decision, talk) : kind === 'merge' ? drawMerge(decision, one) : its ? [its.exact && !its.broken.length && h('pre', { class: 'exact' }, its.exact), its.text && prose(its.text), its.broken.length > 0 && [h('ul', { class: 'facts' }, its.broken.slice(0, 20).map((name) => fact('✗', 'bad', name))), opens(`broken${decision.id}`, its.broken.length > 20 ? `And ${its.broken.length - 20} more` : 'What they said', 'Show', h('pre', { class: 'exact' }, its.exact))], its.note && h('p', { class: 'muted' }, its.note), choicesOf(decision, its.options, its.own), ownOf(decision, its.own)] : choicesOf(decision, decision.options);
  return h('div', { class: 'ask asks', role: 'group', 'aria-label': head }, marked('●', 'you', h('h3', {}, head), h('div', { class: 'body' }, body)));
}
/** The approval where the lead proposed it. */
export function drawProposed(it) {
  const { decision } = it, one = works.get(decision.task), its = decision.state === 'answered' && decision.choices[0] === 'yes', { title } = decision.about;
  if (decision.state === 'open') return drawAskW(decision, it.all, true);
  const mine = rules.onYour(decision, rules.IN_THE_TALK);
  const line = decision.state === 'withdrawn' ? `${title}: ${/switched off/.test(decision.why) ? 'not asked any more, as you switched work off' : rules.fromDesign(decision) ? `not asked any more. ${decision.why}` : 'the lead changed it, see below'}` : its ? `${mine ? 'Started' : 'You approved'}: ${title}` : decision.choices[0] === 'change' ? `${title}: you wanted something changed first` : `${title}: not now. Nothing was started`;
  const how = !one ? '' : one.task.state === 'done' ? `Merged at ${when(Date.parse(one.task.ended))}.` : one.task.state === 'dropped' ? 'You ended the work. Nothing was merged.' : one.task.held ? 'It\'s stopped, and its files are kept.' : mine ? '' : 'It has a line of its own in the bar.';
  return marked(its ? '>' : '-', '', opens(it.id, line, 'Show', h('div', { class: 'brief' }, whatWas(decision.about), decision.words && h('p', {}, `You added: "${decision.words}"`), sec('Who does it', whoDoes(decision), howMany(decision.about)))), its && h('div', { class: 'note' }, mine && `${mine.charAt(0).toUpperCase()}${mine.slice(1)} `, how, mine && canStop(one) && stopButton(one, it.id), button('See the work', () => seeWork(decision.task), 'plain', { 'data-f': `${it.id}see` })));
}
/** Whatever a drawing of that decision depends on. */
export const sigOfAsk = (decision) => { const one = works.get(decision.task), key = work.keyOf(decision), all = togetherWith(decision); return [all, [...(ui.ticked.get(decision.outcome?.together) || [])], one && ticksOf(lookId(one)), one?.task.held, one && [one.task.rev, one.task.state, one.next, one.evidence.length, one.findings.map((f) => f.state), one.decisions.length], ui.own[key], turned(key), tools, ui.down, one && [...files].filter(([name]) => name.startsWith(one.task.id)).map(([name, { sig, told }]) => [name, sig, told && (told.problem || `${told.to} ${work.sum(told)}`)]), showing.get(decision.id), one && sawOf(one.task.id), trying.sigOfTries()]; };
export async function seeWork(task, stage = '') {
  if (!works.has(task)) { try { await fetchWork(task); } catch { return; } }
  page.goDesk({ what: 'work', task, stage });
}

const markOf = ([mark, cls]) => (mark ? { mark, cls } : { mark: spin(), cls: '' });

/* ---- the work and the inbox. The work has its steps across the top and one pane beneath. The inbox is a list, and what's chosen in it ---- */
export const workerKey = (stage) => `w-${stage.id}`;
const deskWork = () => (ui.desk?.what === 'work' ? works.get(ui.desk.task) : undefined);
/** The conversation whose work is on screen. */
export const whose = () => deskWork()?.task.conversation || '';
const columnsOf = (one) => work.stepsOf(one, around(one));
/** The step on screen: the one they chose, or else the one that the work is at. */
const stepOn = (one, columns = columnsOf(one)) => (ui.desk.stage === 'agreed' ? null : columns.flat().find((each) => each.id === ui.desk.stage) || work.stepNow(one, columns));
const stageOn = () => { const one = deskWork(); return one && stepOn(one)?.stage; };
export const fits = (desk) => (desk.what === 'inbox' ? true : works.has(desk.task));
/** Before it's shown. No step in the address means that the page goes along with the work. */
export function settle(desk) {
  was = {};
  if (desk.what !== 'work' || !desk.stage) return;
  const one = works.get(desk.task), columns = columnsOf(one);
  if (desk.stage !== 'agreed' && (desk.stage === work.stepNow(one, columns).id || !columns.flat().some((each) => each.id === desk.stage))) desk.stage = '';
}
const choose = (id) => page.goDesk({ what: 'work', task: ui.desk.task, stage: id });

/* The pane goes along with the work, until they choose another step or are busy with the one that's there */
let was = {}, goesOn = false;
const openOnes = () => [...$('view').querySelectorAll('details')].some((one) => one.open);
/** They scrolled up, opened something or began to write. */
const busy = (step) => !ui.follow || openOnes() || Boolean(step?.stage && drafts[workerKey(step.stage)]) || [...$('view').querySelectorAll('textarea')].some((one) => one.value.trim());
/** They answered, so whatever comes next may take the place of it, until they're busy with something again. */
export const letGo = () => { if (ui.desk?.what === 'work') { goesOn = true; ui.follow = true; ui.desk.stage = ''; ui.desk.held = false; } };
export const toggled = () => { if (openOnes()) goesOn = false; if (deskWork()) ui.follow = !openOnes() && atEnd(); };
const TOLD = { going: 'has begun', done: 'is done', failed: 'failed', halfway: 'stopped halfway', skipped: 'isn\'t needed', stopped: 'is stopped', limit: 'waits', cut: 'has stopped' };
function keepUp(one, columns) {
  const { desk } = ui, now = work.stepNow(one, columns), all = columns.flat(), hows = Object.fromEntries(all.map((each) => [each.id, each.how]));
  if (was.task === one.task.id) {
    if (now.id !== was.id) {
      const before = desk.stage;
      if (!desk.stage && !goesOn && busy(was.step)) { desk.stage = was.id; desk.held = true; }
      if (desk.stage === now.id) { desk.stage = ''; desk.held = false; }
      if (desk.stage !== before) page.noteAddress(true);
      goesOn = false;
    }
    const told = all.filter((each) => each.how !== was.hows[each.id] && TOLD[each.how]).map((each) => `${work.called(each)}: ${TOLD[each.how]}.`);
    if (told.length) page.say(told.join(' ')); // what needs them is said as it comes, see `announce`
  }
  was = { task: one.task.id, id: now.id, step: now, hows };
  return now;
}

/* The line of steps */
const stepMark = (how) => (how === 'going' ? { mark: ring(), cls: '' } : markOf(work.MARKS[how]));
export const STANDS = { waiting: 'not started', turn: 'not started', done: 'done', unsure: 'done, and nothing checked it', skipped: 'not needed', failed: 'failed', halfway: 'stopped halfway', going: 'going on now', cut: 'stopped' };
const given = (one, step) => ({ ...around(one), at: Date.now(), tests: step?.stage && work.roleOf(step.stage) ? testsBy(one, step.stage) : 0 });
/** Since when whoever is at that stage runs tests of its own, or 0. */
const testsBy = (one, stage) => { const last = work.triesOf(one, stage).at(-1); return last ? work.ownTests(last, entriesOf(one, last)) : 0; };
function drawStep(one, step, on, beside) {
  const { mark, cls } = stepMark(step.how), [words, how = ''] = work.under(one, step, given(one, step)), bar = step.kind === 'tests' && step.how === 'going' && work.far(one).part !== null;
  const after = step.kind === 'tests' ? work.called(step).replace('Tests', '') : '';
  return h('button', { type: 'button', class: `step ${step.how === 'waiting' ? 'later' : step.how === 'skipped' ? 'off' : ''}`, 'data-f': `step-${step.id}`, 'data-step': step.id, 'aria-current': step.id === on && 'true', onclick: () => choose(step.id) },
    h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('b', {}, step.name, beside && step.kind === 'tests' && h('small', {}, 'meanwhile'), h('span', { class: 'unseen' }, `${after}${STANDS[step.how] ? `: ${STANDS[step.how]}` : ''}`)),
    h('span', { class: `under ${how}`, 'data-under': step.id }, words), bar && h('span', { class: 'bar', 'aria-hidden': 'true' }, h('i')));
}
let slid = ''; // whose line is on screen. It only moves in view if it was there before
const calm = matchMedia('(prefers-reduced-motion: reduce)');
function drawSteps(one, columns, on, now) {
  const box = $('steps'), ticks = (each) => each.how === 'going';
  if (fresher('steps', [one.task.id, on, ui.down, columns.map((column) => column.map((each) => [each.id, each.how, ticks(each) ? work.triesOf(one, each.stage || {}).length : work.under(one, each, given(one)), ticks(each) && each.kind === 'tests' && work.far(one).part === null]))])) {
    const left = box.scrollLeft;
    redraw(box, columns.map((column) => h('li', { class: column.some((each) => each.how !== 'waiting') && 'begun' }, column.length > 1 ? h('div', { class: `both ${column.some((each) => ['going', 'asks', 'stopped'].includes(each.how)) ? 'now' : ''}`, role: 'group', 'aria-label': 'At the same time' }, column.map((each) => drawStep(one, each, on, true))) : h('div', {}, drawStep(one, column[0], on)))));
    box.scrollLeft = left;
  }
  if (box.clientWidth && fresher('stepsat', [one.task.id, on, now.id, columns.length, small.matches])) {
    const li = (box.querySelector(`[data-step="${CSS.escape(on)}"]`) || box.querySelector(`[data-step="${CSS.escape(now.id)}"]`))?.closest('li');
    if (li) box.scrollTo?.({ left: li.offsetLeft - (box.clientWidth - li.offsetWidth) / 2, behavior: calm.matches || slid !== one.task.id ? 'auto' : 'smooth' });
    slid = one.task.id;
  }
  edges();
}
function edges() { const box = $('steps'), end = box.scrollWidth - box.clientWidth; $('flow').className = `${box.scrollLeft > 4 ? 'left' : ''} ${end - box.scrollLeft > 4 ? 'right' : ''}`; }
/** What changes with every second is put in its place, so that nothing is drawn again for it. */
function tick() {
  const one = deskWork();
  if (!one || document.hidden || ui.down) return;
  const all = columnsOf(one).flat(), put = (el, words) => { if (el.textContent !== words) el.textContent = words; };
  for (const el of $('steps').querySelectorAll('.under')) { const step = all.find((each) => each.id === el.dataset.under); if (step?.how === 'going') put(el, work.under(one, step, given(one, step))[0]); }
  for (const el of $('view').querySelectorAll('.lasts')) { const step = work.landingOf(one).find((each) => each.id === el.dataset.lasts); if (step) put(el, work.lasted(one, step, Date.now())); }
  for (const el of $('view').querySelectorAll('.own')) { const since = stageOn() && testsBy(one, stageOn()); if (since) put(el, ownFor(since)); }
  if (!one.checking) return;
  const far = work.far(one, Date.now());
  for (const place of [$('steps'), $('view')]) for (const el of place.querySelectorAll('.bar i')) el.style.width = `${(far.part || 0) * 100}%`;
  for (const [cls, words] of [['long', far.long], ['by', ` ${far.by}`], ['tail', tailOf(one)]]) for (const el of $('view').querySelectorAll(`.${cls}`)) put(el, words);
}
const ownFor = (since) => `for ${work.long((Date.now() - since) / 1000)}`;
const tailOf = (one) => one.checking.said.split('\n').slice(-6).join('\n') || 'Nothing yet.';
/** What goes on now, while another step is on screen. */
function drawMeanwhile(one, columns, now) {
  const { desk } = ui, box = $('meanwhile'), asks = now.how === 'asks', name = work.called(now), tests = now.kind !== 'tests' && columns.flat().some((each) => each.kind === 'tests' && each.how === 'going');
  box.hidden = !desk.stage;
  if (!desk.stage) return;
  const words = asks ? `${name} needs you` : now.kind === 'agent' && now.how === 'done' && tests ? `${name} is done: ${work.under(one, now, given(one))[0]}. ae's tests are still running` : one.task.state === 'done' ? (work.isDesign(one) ? 'It\'s done' : 'It\'s merged') : one.task.state === 'dropped' ? 'You ended this work' : ui.down ? 'ae isn\'t running' : now.how === 'stopped' ? `${name} is stopped` : now.how === 'refused' ? 'You said no to the merge' : now.how === 'limit' ? `${name} waits for the usage limit` : now.how === 'turn' ? (now.kind === 'tests' ? 'The tests wait their turn' : `${name} waits its turn`)
    : desk.held ? `${name}${tests ? ' and the tests have' : now.kind === 'tests' ? ' have' : ' has'} begun. You're still here, as you were busy with this` : `Now: ${name}${tests ? ' and the tests' : ''}`;
  box.className = asks ? 'you' : '';
  if (fresher('meanwhile', [one.task.id, words])) redraw(box, h('span', {}, words), button(asks ? 'Answer it' : 'Go there', () => choose(''), 'plain', { 'data-f': 'now' }));
}

function drawRows(items) {
  return h('ul', {}, items.map((one) => h('li', {}, h('button', { type: 'button', class: 'pickrow', 'data-f': one.key, 'aria-current': one.key === ui.desk.item && 'true', onclick: () => page.goDesk({ what: 'inbox', item: one.key }) }, h('span', { class: `mark ${one.open ? 'you' : ''}`, 'aria-hidden': 'true' }, one.open ? '●' : '-'), h('span', { class: 'name' }, headOf(one)), h('span', { class: 'under' }, `${whoseIs(one)} · ${one.open ? `${when(one.at)}${byDraft(one.key) ? ' · draft' : ''}` : one.decision.state === 'withdrawn' ? 'no longer asked' : 'answered'}`)))));
}
/** What the owner was asked last about building this, however that went. */
export const lastAsked = (task) => works.get(task)?.decisions.findLast((one) => one.kind === 'work');
const approvalOf = (one) => one.decisions.findLast((each) => each.kind === 'work' && each.state === 'answered' && each.choices?.[0] === 'yes');

const see = (step) => button(step.kind === 'tests' ? 'See them' : 'See it', () => choose(step.id), 'plain', { 'data-f': `see-${step.id}` });
const howFar = (one) => { const far = work.far(one, Date.now()); return h('div', { class: 'far' }, h('p', {}, h('b', { class: 'long' }, far.long), h('span', { class: 'muted by' }, ` ${far.by}`)), far.part !== null && h('span', { class: 'bar', 'aria-hidden': 'true' }, h('i'))); };
/** Which tests failed, as far as they say, or else the end of what they said. */
function drawBroken(ran, key) {
  const names = work.brokenIn(ran), said = ran.data.said || ran.data.why || 'They said nothing.';
  if (ran.data.cut) return h('p', { class: 'prose' }, `ae was stopped in the middle of them, so nobody knows how they end. ${ran.data.left || ''}`);
  return [names.length > 0 && h('ul', { class: 'facts' }, names.slice(0, 20).map((name) => fact('✗', 'bad', name)), names.length > 20 && fact('', '', `And ${names.length - 20} more.`)), ran.data.left && h('p', { class: 'prose' }, `They left something behind. ${ran.data.left}`),
    names.length ? key.startsWith('got') && opens(`${key}${ran.id}`, 'What they said', 'Show', h('pre', { class: 'exact' }, said)) : h('pre', { class: 'exact' }, said)];
}
const TIMES = ['', '', 'second', 'third', 'fourth', 'fifth', 'sixth'];

/** One of ae's own runs of the tests. */
function testsParts(one, step, columns) {
  const parts = [], part = (id, sig, make) => parts.push({ id, sig: JSON.stringify([sig, ui.down]), make }), { last, how, after } = step, beside = work.besideOf(columns, step), command = work.commandOf(one), count = last && work.counts(last);
  const now = work.stepNow(one, columns), again = after && !work.isOver(after) && after === work.current(one);
  part('head', [how, step.sha, step.why], () => h('div', { class: 'stagehead' }, h('h3', {}, work.called(step)),
    ['waiting', 'skipped'].includes(how) ? '' : h('p', { class: 'muted' }, 'ae runs these itself: ', h('code', {}, command), step.sha && `, on commit ${work.short(step.sha)}`),
    how === 'waiting' && h('p', { class: 'prose' }, `Hasn't started. ae runs all the tests itself${after ? ` after ${work.called(step).replace('Tests, after ', '')}` : ''}${beside ? ', while the reviewer reads' : ''}. Nothing is merged without a full pass on exactly that commit.`),
    how === 'turn' && h('p', { class: 'prose' }, `${step.why}. ae runs those of one piece of work at a time in each project, and two over all.`),
    how === 'skipped' && h('p', { class: 'prose' }, `Not needed. ${step.why}`)));
  if (how === 'cut') part('down', [ui.trying], () => page.wrong({ how: ui.down }));
  if (beside && beside.how === 'going') part('beside', [], () => h('p', { class: 'muted' }, `${work.byline(beside.stage).replace(/^t/, 'T')} reads the same commit at the same time. `, see(beside)));
  if (how === 'going') part('far', [], () => [howFar(one), sec('The last it said', h('pre', { class: 'exact tail' }, tailOf(one)))]);
  if (['failed', 'halfway'].includes(how)) {
    const next = beside ? one.stages[one.stages.indexOf(beside.stage) + 1] : null;
    part('broken', [last.id, again, next?.state, now.how], () => [sec(how === 'halfway' ? 'They were stopped halfway' : `${count?.failed ? `${count.failed} of ${count.all}` : 'They'} failed${step.fails > 1 ? `, for the ${TIMES[step.fails] || `${step.fails}th`} time` : ''}`, drawBroken(last, step.id)),
      h('p', { class: 'prose' }, now.how === 'asks' && again ? 'It went back to the builder each time. Now it waits for you.' : again ? 'It went back to the builder. ae runs all of them again afterwards.' : next?.state === 'done' ? 'The builder got this for the fix, and ae ran all of them again after it.' : how === 'halfway' ? 'The builder looks at what they left, and ae runs all of them again afterwards.' : beside ? 'The builder puts these right in the fix, together with what the reviewer finds.' : 'The builder puts these right, and ae runs all of them again afterwards.')]);
  }
  if (how === 'done') part('passed', [last.id], () => facts(fact('✓', '', `${count ? `${count.all} passed` : 'They passed'}, in ${work.long(last.data.seconds || 0)}`), last.data.held === false && fact('?', 'unsure', 'Nothing held them in their folder on this system'),
    step.fails > 0 && fact('-', '', `Before that, ${step.fails === 1 ? 'one run' : `${step.fails} runs`} failed. It went back to the builder${step.fails === 1 ? '' : ' each time'}.`)));
  if (last?.data.said && !['going', 'cut'].includes(how) && (how === 'done' || work.brokenIn(last).length > 0)) part('printed', [last.id], () => h('div', { class: 'sec' }, opens(`printed${step.id}`, 'All that they printed', 'Show', h('pre', { class: 'exact' }, last.data.said))));
  return parts;
}

const WAITS = (one, stage) => {
  const tests = work.commandOf(one), before = work.reviewBefore(one, stage), last = one.stages[one.stages.indexOf(stage) - 1];
  if (work.onlyIfNeeded(one, stage)) return one.task.agreed.level ? `${work.secondIf(one)}.` : `Only if the first review finds something to fix${tests ? ', or the tests fail' : ''}.`;
  if (stage.plan.shows.includes('review')) return `${last ? `After ${work.nameOf(last.name).replace(/^[A-Z]/, (c) => c.toLowerCase())}.` : ''}${tests ? ' ae runs all the tests at the same time.' : ''}`;
  return before && stage.plan.shows.includes('answered') ? `Only if the ${work.nameOf(before.name).toLowerCase()} finds something to fix${tests ? ', or the tests fail' : ''}.` : `${work.waitsFor(one, stage)}.`;
};
const sigOfQuestion = (question) => [question, question.kind === 'permission' ? '' : sigOfAsk(question), turned(question.id)];
/** What's open about the work, with its choices: ae's own question, or one of whoever is at it. */
const drawQuestion = (one, question) => (work.ABOUT_WORK.includes(question.kind) ? drawAskW(question) : page.draw('ask', { id: question.id, k: 'ask', decision: question }, page.look(one.task.conversation), { who: `the ${work.roleOf(work.current(one))}`, folder: homeless(one.task.worktree || '') }));
/** The same as a part of whoever is open beside the talk. Null if nothing is asked. */
export function questionPart(one, more) {
  const { question } = more;
  return question && !work.quiet(question, one) && !work.over(one) ? { id: `ask${question.id}`, sig: JSON.stringify([sigOfQuestion(question), ui.down]), make: () => drawQuestion(one, question) } : null;
}
/** The folder that's left of merged work, with the question about it. */
export const untidyPart = (one, { question }) => (one.task.state === 'done' && !['', 'yes', 'kept'].includes(one.task.tidied) ? { id: 'untidy', sig: JSON.stringify([one.task.tidied, question, ui.down]), make: () => drawUntidy(one, question?.kind === 'folder' ? question : null) } : null);
/** What's different in its files: of whoever builds or draws at the moment, or else in all of the work. Null until it's known. */
export function changedBy(one) {
  const stage = work.current(one), last = work.triesOf(one, stage).at(-1), builds = ['builder', 'designer'].includes(work.roleOf(stage)) && last && !work.over(one);
  if (!one.task.base || !one.attempts.length) return null;
  return { stage: builds ? stage : null, told: builds ? filesOf(one, stage.name, sigOfFiles(one, stage)) : filesOf(one, '', `all ${one.evidence.length} ${one.attempts.length}`) };
}
/** When a builder's files have to be looked at again: after each step that it did. */
const sigOfFiles = (one, stage) => { const tries = work.triesOf(one, stage), last = tries.at(-1); return `${tries.length} ${last.state} ${one.evidence.length} ${last.state === 'going' ? entriesOf(one, last).filter((each) => each.kind === 'activity' && each.state !== 'going').length : 0}`; };
/** What the owner looks at themselves once it was merged by itself. */
export const lookPart = (one) => (work.toLookAt(one).length ? { id: 'look', sig: JSON.stringify([ticksOf(lookId(one)), ui.down]), make: () => [drawLookNow(one, work.toLookAt(one), 'It\'s merged by itself, so look at these now:'), drawDiffers(one.task.agreed.design, work.differsIn(one), work.differsIn(one, true))] } : null);
/** One stage: first what came of it, then all that was said and done. Kept apart: what ae checked, and what an agent only says. */
function stageParts(one, step, columns) {
  const { stage, how } = step, parts = [], more = around(one), role = work.roleOf(stage), tries = work.triesOf(one, stage), last = tries.at(-1), mine = stage === work.current(one) && !work.over(one), done = how === 'done' || how === 'unsure';
  const question = mine && more.question && !work.quiet(more.question, one) ? more.question : null, live = mine && ['going', 'stopped', 'off', 'limit', 'cut'].includes(how) && Boolean(last) && Boolean(role), going = live && last.state === 'going';
  const part = (id, sig, make) => parts.push({ id, sig: JSON.stringify([sig, ui.down]), make }), found = work.findingsOf(one, stage), isReview = stage.plan.shows.includes('review'), task = one.task;
  const beside = work.besideOf(columns, step), now = work.stands(one, stage, more);
  if (!(how === 'asks' && !role && question?.kind === 'merge')) part('head', [how, last?.tool, last?.model, tries.length, stage.ended, more.until, now.words], () => h('div', { class: 'stagehead' }, h('h3', {}, step.name),
    role && last && h('p', { class: 'muted' }, `The ${role}: ${work.labelOf(last)} · ${done ? `took ${work.about(work.spent(one, stage))}` : `since ${when(Date.parse(tries[0].began))}`}${tries.length > 1 ? ` · try ${tries.length}` : ''}`),
    how === 'waiting' && h('p', { class: 'prose' }, `Hasn't started. ${role ? WAITS(one, stage) : 'It\'s merged by itself once its reviews are done, nothing that must be fixed is open and the checks passed on exactly that commit. Otherwise you\'re asked.'}`),
    how === 'turn' && h('p', { class: 'prose' }, `${now.words}.`),
    how === 'skipped' && h('p', { class: 'prose' }, `${stage.skipped_by ? '' : 'Not needed. '}${now.words.replace(/^Skipped\. /, '')}.`), how === 'refused' && h('p', { class: 'prose' }, 'You said no, so nothing was merged. The work waits, on its own branch.'),
    how === 'ended' && h('p', { class: 'prose' }, work.isDesign(one) ? 'You ended this. Nothing was built.' : 'You ended this work. Nothing was merged.', task.worktree && [' Its files are kept in ', h('code', {}, homeless(task.worktree)), ', on branch ', h('code', {}, task.branch), '.'])));
  const words = mine && rules.onYour(approvalOf(one));
  if (words) part('began', [words, task.held], () => h('p', { class: 'muted' }, `Started ${words} `, canStop(one) && stopButton(one, 'began')));
  if (ui.down && mine) part('down', [ui.trying], () => page.wrong({ how: ui.down }));
  const review = mine && ['going', 'limit'].includes(how) && !ui.down ? one.review : null;
  if (review?.line) part('review', [review, ui.trying, ui.tried], () => drawReview(one, review));
  if (how === 'limit' && !review?.waits && !ui.down) part('held', [ui.trying, more.until, more.question?.id], () => drawLimit(one, more, role));
  if (question) part(`ask${question.id}`, sigOfQuestion(question), () => drawQuestion(one, question));
  if (how === 'refused') part('refused', [ui.ending], () => h('div', { class: 'do' }, button('Ask me again', () => page.tell('carry_on', { task: task.id }), 'solid'), endButton(one)));
  if (how === 'off') part('off', [ui.ending], () => [h('p', { class: 'prose' }, 'You switched work off in this project. Everything is kept, and it can go on once that\'s on again.'), h('div', { class: 'do' }, endButton(one))]);
  if (how === 'turn') part('turn', [ui.ending], () => h('div', { class: 'do' }, endButton(one)));
  if (role === 'designer' && done) part('there', [], () => h('div', { class: 'do' }, button('To the designs', () => page.go(task.conversation), 'solid', { 'data-f': 'designs' })));
  const looks = !role && lookPart(one);
  if (looks) parts.push(looks);
  if (!role) { const list = work.landed(one); if (list.length) part('merge', [list, task.tidied, more.question], () => [sec('ae did this itself', drawChecks(list, stage.id)), !['', 'yes', 'kept'].includes(task.tidied) && drawUntidy(one, more.question?.kind === 'folder' ? more.question : null)]); }
  const steps = role || question?.kind === 'merge' ? [] : work.landingOf(one, { down: Boolean(ui.down) }), ends = step.how !== 'done' || !task.tidied;
  if (ends && steps.some((each) => each.how !== 'waiting')) part('landing', [steps.map((each) => ({ ...each, secs: each.how === 'going' || each.secs })), one.next.do === 'owner'], () => sec('ae does this itself', h('ul', { class: 'facts landing' }, steps.map((each) => drawLanding(one, each)))));
  if (going && role) { const since = testsBy(one, stage); if (since) part('owntests', [since], () => h('p', { class: 'far' }, spin(), h('b', {}, ` The ${role} runs tests itself, `), h('b', { class: 'own' }, ownFor(since)), h('span', { class: 'muted' }, '. ae can\'t see how far those are.'))); }
  // The tests that go on while someone reads: how far they are, and what it means if they fail.
  if (beside && !ui.down && beside.how === 'going' && ['going', 'done'].includes(how)) part('beside', [how], () => h('div', { class: 'beside' }, h('p', {}, how === 'done' ? 'The review is done. ae\'s tests are still running, and it goes on after them. ' : 'ae runs all the tests at the same time. ', see(beside)), howFar(one)));
  if (beside && beside.how === 'failed' && how === 'going') part('beside', [beside.last.id], () => h('div', { class: 'beside' }, h('p', {}, h('b', { class: 'bad' }, `✗ ${work.counts(beside.last)?.failed ? `${work.counts(beside.last).failed} of ae's tests failed` : 'ae\'s tests failed'}. `), 'The reviewer reads on. The fix then gets both: what the reviewer finds, and what failed. ', see(beside))));
  const broken = last && work.gotBroken(one, stage), mended = broken && work.mended(one, stage), failing = question?.kind === 'held' && work.whyHeld(question, one, tools) === 'failed';
  if (broken && !failing) part('gotbroken', [broken.id, mended, live], () => sec(broken.data.cut ? 'What ae\'s tests left when they were stopped' : mended ? 'What failed in ae\'s tests, and is put right' : live ? 'First, what failed in ae\'s tests' : 'What failed in ae\'s tests',
    mended && work.brokenIn(broken).length ? facts(work.brokenIn(broken).map((name) => fact('-', '', name, h('span', { class: 'muted' }, ' ae ran it again afterwards.')))) : drawBroken(broken, `got${stage.id}`)));
  const sigFound = [found, one.stages.map((each) => each.state), found.map((f) => work.cameOf(one, f))];
  if (found.length && isReview) part('found', sigFound, () => sec(`What it found: ${work.sumOf(found)}`, drawFindings(one, found, stage.id)));
  if (found.length && !isReview && last) part('found', [sigFound, live], () => (live && found.some((f) => f.weight !== 'note' && !work.cameOf(one, f).over) ? sec(toldDone(one, found), drawToDo(one, found, stage.id)) : sec('What came of each finding', drawFindings(one, found, stage.id))));
  const checks = role && (done || role === 'designer' && !live) ? work.checked(one, stage) : [], unsure = role === 'builder' && !work.commandOf(one);
  if (checks.length) part('checks', [checks], () => sec(unsure ? 'ae checked nothing about how it works' : 'ae checked', drawChecks(checks, stage.id), unsure && h('p', { class: 'muted' }, 'This project has no checks.')));
  if (role === 'builder' && tries.length) { const told = filesOf(one, stage.name, sigOfFiles(one, stage)); if (told?.files.length || told?.problem || !live) part('files', [told], () => sec(live ? 'Its changes so far' : 'What it changed', drawFiles(`files${stage.id}`, told))); }
  const report = tries.findLast((each) => each.said?.summary)?.said;
  const lastly = question?.kind === 'permission' && role && last && entriesOf(one, last).findLast((each) => each.kind === 'message' && !['owner', 'ae'].includes(each.by) && each.text)?.text;
  if (lastly) part('said', [lastly], () => sec(`What the ${role} says`, prose(lastly), h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')));
  else if (!live && report && role) part('said', [report], () => sec(`What the ${role} says`, prose(report.summary), report.left?.length > 0 && bullets(report.left), h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')));
  const items = role ? work.log(one, stage, (each) => entriesOf(one, each), page.kept.decisions, Boolean(ui.down)) : [], earlier = tries.map((each) => talkOf(one, each)).find((talk) => talk && page.talks.get(talk.id)?.more);
  if (items.length) part('doing', [live], () => h('h4', { class: 'doing' }, live ? `What the ${role} is doing` : `Everything the ${role} did`));
  if (earlier) part('earlier', [page.talks.get(earlier.id).earlier], () => h('div', { class: 'note' }, 'There\'s more before this.', button('Show more', () => page.earlierOf(earlier.id))));
  parts.push(...items.map((it) => ({ id: it.id, sig: JSON.stringify([it, how]), it })));
  if (mine && !question && !going && !ui.down && one.doing && !one.checking && !steps.length) part('checking', [one.doing], () => sec('ae does this itself', facts(fact(spin(), '', prose(one.doing)))));
  if (how === 'stopped' && mine) part('carry', [ui.ending], () => h('div', { class: 'do' }, button('Carry on', () => page.tell('carry_on', { task: task.id }), 'solid'), endButton(one)));
  return parts;
}
/** One step of the merge: how it stands, and for how long it has been going. */
function drawLanding(one, step) {
  const { mark, cls } = stepMark(step.how);
  return fact(mark, cls, step.how === 'going' ? h('b', {}, step.name) : step.how === 'waiting' ? h('span', { class: 'muted' }, step.name) : step.name, h('span', { class: 'unseen' }, `: ${STANDS[step.how]}`), step.words && h('span', { class: step.how === 'going' ? '' : 'muted' }, `, ${step.words}`), step.how === 'halfway' && h('span', { class: 'muted' }, ', cut off'), step.secs !== null && h('span', { class: 'muted' }, work.lasted(one, step, Date.now()) && ', ', h('span', { class: 'lasts', 'data-lasts': step.id }, work.lasted(one, step, Date.now()))));
}
/** One line of what a worker did. */
export function drawIt(it) {
  if (it.k === 'asked') return marked('-', '', opens(it.id, 'What it was asked', 'Show', h('div', { class: 'brief' }, prose(it.text))));
  if (it.k === 'no') return marked('-', '', opens(it.id, `ae didn't allow one ${{ run: 'command', edit: 'change' }[it.what] || 'step'}${it.on ? '. It went on another way' : ''}`, 'Show', h('dl', { class: 'was refused' }, h('dt', {}, 'Refused'), h('dd', {}, h('pre', {}, it.about)), h('dt', {}, 'Why'), h('dd', {}, it.why),
    (it.instead || it.lost > 0) && [h('dt', {}, 'Instead'), h('dd', {}, [it.instead && `${rules.DID[it.instead.what] || 'Used'}: ${rules.oneLine(it.instead.about).slice(0, 200)}.`, it.lost > 0 && `It lost ${many(it.lost, 'second')}.`].filter(Boolean).join(' '))])));
  if (it.k === 'said') return marked(it.bad ? '!' : '-', it.bad ? 'bad' : '', h('div', { class: 'note' }, it.text));
  if (it.decision) { const d = latest(it.decision); if (d.state === 'open') return marked('●', 'you', h('div', { class: 'note' }, 'It waits for your answer above.')); }
  return page.draw(it.k, it, null, { worker: true });
}
const endButton = (one) => (ui.ending ? h('span', { class: 'sure' }, work.isDesign(one) ? 'Nothing was built, and what\'s drawn so far is kept. ' : 'Nothing is merged, and its files are kept. ', button('End it', () => { ui.ending = false; page.tell('drop', { task: one.task.id }); }), button('Never mind', () => { ui.ending = false; page.changed(); })) : button('End this work', () => { ui.ending = true; page.changed(); $('view').querySelector('.sure button')?.focus(); }));
export function drawLimit(one, { until, question }, role) {
  const stage = work.current(one), last = work.triesOf(one, stage).at(-1), other = question?.options.find((each) => each.id.startsWith('use ')), go = async () => { ui.trying = 'limit'; page.changed(); await page.tell('carry_on', { task: one.task.id }); setTimeout(() => { ui.trying = ''; page.changed(); }, 1500); };
  const free = other && tools.find((each) => each.name === other.id.slice(4) && each.not_held);
  return h('section', { class: 'wrong' }, h('span', { class: 'mark', 'aria-hidden': 'true' }, '-'), h('div', {}, h('h3', {}, `${last.tool === 'claude' ? 'Claude' : work.toolName(last.tool)}'s usage limit is reached${until && ` until ${until}`}`), h('p', {}, `The ${role} goes on by itself then, from where it was. Until then you can wait, or let another AI tool take over.`, !other?.detail && free && ` On this laptop, ae can't hold ${free.label} inside its folder.`), other?.detail && h('p', {}, other.detail), h('div', { class: 'do' }, button(ui.trying ? 'Trying...' : 'Try now', go, 'solid', { disabled: Boolean(ui.trying), 'data-f': 'trynow' }), other && button(`Have ${work.toolName(other.id.slice(4))} take over`, () => page.answer(question, [other.id]), 'solid'))));
}
/** A review that isn't simply the first one's: why, and while it waits, what the owner can do about it. */
function drawReview(one, review) {
  const task = one.task.id, hand = { claude: 'Claude', codex: 'Codex' }[review.other], busy = ui.trying === 'review';
  const press = (name, given, after) => async () => { ui.trying = 'review'; ui.tried = null; page.changed(); await page.tell(name, given); ui.tried = after; page.changed(); setTimeout(() => { ui.trying = ''; page.changed(); }, 1500); };
  const until = /waits until (.+)$/.exec(review.step)?.[1];
  const again = ui.tried?.stage === review.stage && review.tries > ui.tried.tries; // only once the new try has met a limit too
  return h('div', {}, h('p', { class: 'muted' }, h('b', {}, review.line)), review.waits && again && h('p', { class: 'muted', role: 'status' }, `Tried just now: still no usage${until ? `, until ${until}` : ''}.`),
    review.waits && h('div', { class: 'do' }, button(busy ? 'Trying...' : 'Try now', press('try_now', { task }, { stage: review.stage, tries: review.tries }), 'solid', { disabled: busy, 'data-f': 'trynow' }), hand && button(`Have ${hand} review this one`, press('review_with', { task, tool: review.other, stage: review.stage }, null), 'solid', { disabled: busy, 'data-f': 'handover' })));
}
/** What's left of merged work. ae asks what becomes of it, if files that nobody committed are all that's in the way. */
function drawUntidy(one, question) {
  const { task } = one, files = question?.about.files || [];
  return h('div', { class: 'ask' }, marked('-', '', h('h3', {}, 'Its folder is still there'), h('div', { class: 'body' }, h('pre', { class: 'exact' }, files.length ? files.map((f) => `${homeless(task.worktree)}/${f.name}`).join('\n') : homeless(task.worktree)),
    h('p', { class: 'prose' }, files.length ? `The work is merged. ${files.length === 1 ? 'This one file was' : 'These files were'} never committed, so ae didn't throw ${files.length === 1 ? 'it' : 'them'} away.` : `The work is merged. ${task.tidied}`), question && choicesOf(question, question.options.map((it) => (it.id === 'delete' ? { ...it, detail: it.detail || 'It can\'t be brought back.' } : it))))));
}
function agreedParts(one) {
  const yes = approvalOf(one), about = yes?.about || one.task;
  if (work.isDesign(one)) {
    const { agreed, branch, ticket } = one.task, { plan } = one.stages[0];
    return [{ id: 'agreed', sig: JSON.stringify([branch, plan]), make: () => [h('div', { class: 'stagehead' }, h('h3', {}, one.task.title), h('p', { class: 'muted' }, `${ticket ? `Ticket ${ticket}. ` : ''}The lead asked for this. It needs no yes from you, as nothing is built.`)), agreed.change && sec(`Version ${agreed.change.version}, from version ${agreed.change.from}`, changeOf(agreed.change)), sec('What the lead asked for', prose(agreed.what)),
      sec('Who does it', h('p', { class: 'prose' }, `${work.labelOf(plan)}. It writes only its drawings, can't use the network, and merges nothing.`)), branch && sec('Where they\'re kept', h('p', { class: 'prose' }, 'On a branch of their own, ', h('code', {}, branch), '.'))] }];
  }
  return [{ id: 'agreed', sig: JSON.stringify([yes?.id, one.task.branch, tools, [...ui.opened]]), make: () => [h('div', { class: 'stagehead' }, h('h3', {}, one.task.title), h('p', { class: 'muted' }, `Ticket ${one.task.ticket}. ${rules.onYour(yes) ? `Started at ${when(Date.parse(yes.answered))}, ${rules.onYour(yes)}` : yes ? `You approved this at ${when(Date.parse(yes.answered))}. If it has to change, you're asked again.` : 'You haven\'t approved this yet.'}`)), yes?.words && sec('You added', h('p', { class: 'prose' }, yes.words), h('p', { class: 'muted' }, 'The builder and every reviewer have it.')), whatWas(about), yes && sec('Who does it', whoDoes(yes), howMany(about), limits(yes)), theRest(one.task.id, about, one.task.branch)] }];
}
function drawInboxItem(it, items) {
  if (!it) return h('div', { class: 'prose' }, h('p', {}, 'Nothing needs you now. Questions from every project come here, and wait until you\'re ready.'));
  const { decision, one } = it, next = !it.open && items.find((each) => each.open), p = page.look(it.conversation), stage = one && (it.attempt ? one.stages.find((each) => each.id === it.attempt.stage) : work.current(one));
  const waits = one && !it.open && work.waitsIn(one, false);
  const drawn = work.ABOUT_WORK.includes(decision.kind) ? drawAskW(decision, it.all) : page.draw(decision.kind === 'tickets' ? 'set' : 'ask', { id: decision.id, k: 'ask', decision }, p, it.attempt ? { who: it.by, folder: homeless(one?.task.worktree || '') } : {});
  return h('div', {}, h('p', { class: 'muted from' }, `${whoseIs(it)} · asked by ${it.by} at ${when(it.at)}`), drawn, waits && h('p', { class: 'prose' }, `${waits}.`),
    h('div', { class: 'leads' }, next && button(`Next: ${headOf(next)}`, () => page.goDesk({ what: 'inbox', item: next.key }), 'solid', { 'data-f': 'next' }), one && decision.kind !== 'work' && button('See the work', () => seeWork(one.task.id, stage?.name)), button(`Talk to ${it.name}'s lead`, () => page.go(it.conversation))));
}

let partDrawn = new Map(), partFor = '';
export function keyed(box, store, list, make) {
  const keep = new Set(list.map((one) => one.id)); let before = null, grew = false;
  for (const [key, one] of store) if (!keep.has(key)) { one.el.remove(); store.delete(key); grew = true; }
  for (const one of list) {
    let had = store.get(one.id);
    if (!had) { had = { el: h('div', { class: 'part' }, make(one)), sig: one.sig }; store.set(one.id, had); grew = true; } else if (had.sig !== one.sig) {
      const old = one.it?.k === 'lead' && had.el.querySelector('.prose');
      if (old) patch(old, prose(one.it.text, { live: one.it.live })); else redraw(had.el, make(one));
      had.sig = one.sig; grew = true;
    }
    if (before ? before.nextSibling !== had.el : box.firstChild !== had.el) { if (before) before.after(had.el); else box.prepend(had.el); }
    before = had.el;
  }
  return grew;
}
/** Hears what the workers of the stage on screen say. */
export function listenTo(one, stage, only) {
  for (const attempt of only ? [only] : stage ? work.triesOf(one, stage) : []) { const talk = talkOf(one, attempt); if (talk && !page.talks.has(talk.id) && !ui.down) page.fetchPart(talk.id).then(() => page.changed()).catch(() => {}); }
}
/** How the work is, in a few words at the top. */
function stateOf(one, columns, now) {
  if (work.over(one)) return one.task.state !== 'done' ? 'ended' : work.isDesign(one) ? 'done' : 'merged';
  if (ui.down) return 'not running';
  const { until } = around(one), told = { asks: 'needs you', stopped: 'stopped', limit: until ? `waits until ${until}` : 'waits', refused: 'waits', turn: 'waits its turn' }[now.how], tests = columns.flat().some((each) => each.kind === 'tests' && each.how === 'going');
  if (told) return told;
  if (now.kind === 'tests' || (tests && now.how === 'done')) return 'ae: running the tests';
  if (now.kind === 'merge') return work.saidYes(one) ? 'merging' : 'getting ready';
  return work.triesOf(one, now.stage).at(-1)?.state === 'going' ? `${work.roleOf(now.stage)}: working${tests ? ', and the tests' : ''}` : 'ae: looking at it';
}
let scrolled = -1; // where the page itself put it, so that it isn't taken for the owner
const atEnd = () => { const v = $('view'); return v.scrollHeight - v.scrollTop - v.clientHeight < 60; };
function scrollTo(to) { const v = $('view'); v.scrollTop = to; scrolled = v.scrollTop; }
/** What they're reading stays where it is, whatever comes in above it. */
function held(view) {
  if (ui.follow && !openOnes()) return () => {};
  const { top } = view.getBoundingClientRect(), el = [...view.children].find((one) => one.getBoundingClientRect().bottom > top), was = el?.getBoundingClientRect().top;
  return () => { if (el?.isConnected && el.getBoundingClientRect().top !== was) scrollTo(view.scrollTop + el.getBoundingClientRect().top - was); };
}
export function drawDesk(all) {
  if (ui.desk.what === 'inbox') slid = '';
  const { desk } = ui, view = $('view'), inboxed = desk.what === 'inbox', one = deskWork();
  let items = [], parts, step = null, columns = [];
  for (const id of ['flow', 'agreed']) $(id).hidden = inboxed; // before it's measured
  if (inboxed) {
    for (const each of inbox()) if (each.open) ui.visit.add(each.key);
    items = inbox();
    if (!items.some((each) => each.key === desk.item)) desk.item = small.matches ? '' : (items.find((each) => each.open) || items[0])?.key || ''; // on a phone it's the list then
    const waits = items.filter((each) => each.open).length;
    $('deskname').textContent = 'Needs you'; $('deskof').textContent = 'every project';
    $('deskback').textContent = small.matches && desk.item ? `< All ${items.length}` : '< Projects';
    $('deskstate').className = ''; $('deskstate').textContent = ui.down ? 'not running' : waits ? many(waits, 'question') : 'nothing waits';
    if (ui.down) $('deskstate').className = 'bad';
  } else if (one) {
    if (one.task.state === 'done' && !document.hidden) noteSeenWork(one.task.id);
    columns = columnsOf(one);
    const at = keepUp(one, columns);
    step = stepOn(one, columns);
    listenTo(one, step?.stage);
    $('desk').dataset.asks = String(step?.id === at.id && at.how === 'asks'); // in a low window the steps fold then, so before they're measured
    drawSteps(one, columns, step?.id || 'agreed', at);
    drawMeanwhile(one, columns, at);
    $('deskname').textContent = one.task.title; $('deskof').textContent = `${page.kept.projects.get(one.task.project)?.name || ''}${one.task.ticket && `, ticket ${one.task.ticket}`}`;
    $('deskback').textContent = narrow.matches ? '< The lead' : '< Beside the lead';
    $('agreed').textContent = work.isDesign(one) ? (small.matches ? 'Asked' : 'What was asked') : small.matches ? 'Agreed' : 'What you agreed'; $('agreed').setAttribute('aria-current', String(desk.stage === 'agreed'));
    $('deskstate').textContent = stateOf(one, columns, at);
    $('deskstate').className = at.how === 'asks' && !work.over(one) ? 'you' : ui.down && !work.over(one) ? 'bad' : '';
  }
  if (inboxed) $('meanwhile').hidden = true;
  $('list').hidden = !inboxed;
  $('pair').dataset.what = $('desk').dataset.what = desk.what;
  $('pair').dataset.one = !inboxed || desk.item ? 'part' : 'list';
  $('list').setAttribute('aria-label', 'What needs you');
  if (inboxed && (all || fresher('list', [desk, sigOf(items)]))) drawList(items);
  const on = `${desk.what}/${desk.task || ''}/${inboxed ? desk.item : step?.id || 'agreed'}`, stage = step?.stage;
  if (partFor !== on) { partDrawn = new Map(); view.replaceChildren(); partFor = on; ui.follow = true; ui.whint = ''; ui.ending = false; scrollTo(0); } else if (all) { for (const each of partDrawn.values()) each.sig = ''; }
  if (inboxed) {
    const it = items.find((each) => each.key === desk.item);
    parts = it || !small.matches || !items.length ? [{ id: `one${desk.item}`, sig: JSON.stringify([it && [it.decision, it.open, sigOfAsk(it.decision), page.sigOfSwitch(it.decision), ui.own[it.decision.id], turned(it.decision.id), [...(ui.ticked.get(it.decision.id) || [])], page.look(it.conversation).working, it.one?.task.turn], !it?.open && items.find((each) => each.open)?.key, ui.down]), make: () => drawInboxItem(it, items) }] : [];
  } else parts = !one ? [] : !step ? agreedParts(one) : step.kind === 'tests' ? testsParts(one, step, columns) : stageParts(one, step, columns);
  const comes = !inboxed && ui.follow && !openOnes() && parts.some((each) => each.id.startsWith('ask') && !partDrawn.has(each.id)); // it's above the log, and they may be at the end of that
  const stays = held(view), grew = keyed(view, partDrawn, parts, (each) => (each.it ? drawIt(each.it) : each.make()));
  drawBox(one, step); // first, as it takes some of the pane's height
  if (stage && step.how === 'going' && stage === work.current(one) && !openOnes() && grew && ui.follow && parts.filter((each) => each.it).length > 1) scrollTo(view.scrollHeight); else if (comes) scrollTo(0); else stays();
  if (one) tick();
  $('refused').hidden = !ui.hint; $('refused').textContent = ui.hint;
}
let listed = [];
function drawList(items = listed) { listed = items; redraw($('list'), drawRows(items)); }

/* The worker's box says whose it is, all the time. The lead's never does */
const said = $('wsay');
const grow = () => { said.style.height = 'auto'; said.style.height = `${said.scrollHeight}px`; };
const tryOf = (one, stage) => work.triesOf(one, stage).at(-1);
const LIVE = ['going', 'stopped', 'limit', 'cut'];
function drawBox(one, step) {
  const stage = step?.stage, role = stage && work.roleOf(stage), mine = stage && stage === work.current(one) && !work.over(one);
  const last = stage && tryOf(one, stage), question = mine && questionOf(one), asks = question && question.kind === 'permission';
  const writes = Boolean(role) && Boolean(last) && ((mine && (LIVE.includes(step.how) || asks)) || Boolean(drafts[workerKey(stage)]));
  $('wdock').hidden = !writes;
  if (!writes) return;
  const can = mine && !ui.down && step.how !== 'done', key = workerKey(stage), talk = talkOf(one, last), queue = talk ? rules.waiting(page.entriesOf(talk.id)) : [], going = last.state === 'going' && mine && !asks;
  said.dataset.for = key;
  if (said.value !== (drafts[key] || '')) { said.value = drafts[key] || ''; grow(); } // it may have been changed or sent beside the talk
  $('wto').textContent = `${role} >`; $('wlabel').textContent = `Say something to the ${role}, not the lead`;
  said.placeholder = !can ? 'It can\'t be sent now' : small.matches ? 'Tell it something' : step.how === 'stopped' ? 'Tell it something, and it carries on' : `Tell the ${role} something`;
  $('wstop').hidden = !going || Boolean(ui.down); $('wsend').disabled = !can;
  if (fresher('wkeys', [key, ui.whint, role, step.how, can, going, queue.map((each) => each.id), small.matches])) redraw($('wkeys'), queue.map((each) => h('p', { class: 'loud' }, `> ${each.text} · goes ${going ? 'after what it\'s doing now' : 'when it goes on'}`)), ui.whint && h('p', { class: 'loud', role: 'status' }, ui.whint),
    !can && !ui.down && button('Put it in the box for the lead', () => { const to = one.task.conversation; draft(to, [drafts[to], said.value].filter(Boolean).join('\n')); draft(key, ''); said.value = ''; page.go(to); }, ''),
    !ui.whint && can && h('span', {}, `This goes to the ${role}. The lead${{ builder: ' and the reviewers', reviewer: ' and the builder' }[role] || ''} can read it.`));
}
/** Says something to whoever is at that stage. Why it wasn't sent, or nothing if it was. If not, it stays in the box. */
export async function tellAgent(one, stage, words) {
  const why = work.whyNotTell(one, stage, questionOf(one)), talk = tryOf(one, stage) && talkOf(one, tryOf(one, stage));
  if (ui.down) return 'It stays here. Nothing can be sent until ae is back.';
  if (why || !talk) return why || 'It stays here. Nobody is at it yet.';
  try { await api.post('say', { conversation: talk.id, text: words, once: crypto.randomUUID() }); } catch (error) { return error.message || 'It stays here. Nothing can be sent until ae is back.'; }
  if (work.stands(one, stage, around(one)).how === 'stopped') await page.tell('carry_on', { task: one.task.id });
  return '';
}
/** Whether it was sent from the page of the work. */
async function tellWorker(words) {
  const one = deskWork(), stage = stageOn();
  if (!words.trim()) return true;
  if (!one || !stage) return false;
  ui.whint = !ui.down && stepOn(one).how === 'done' ? work.whyNotTell(one, stage, null, true) : await tellAgent(one, stage, words);
  if (ui.whint && stage === work.current(one)) scrollTo(0);
  return !ui.whint;
}
function stopWorker() {
  const one = deskWork(), stage = stageOn();
  if (one && stage && !ui.down && stage === work.current(one) && tryOf(one, stage)?.state === 'going' && questionOf(one)?.kind !== 'permission') page.tell('hold', { task: one.task.id }).then((done) => { if (done) page.say('Stopped.'); });
}

export function wire() {
  $('part').addEventListener('click', () => { ui.hint = ''; $('refused').hidden = true; }, true); // why the last press was refused
  after.typed = () => { if (ui.desk?.what === 'inbox') drawList(inbox()); };
  said.oninput = () => { goesOn = false; draft(said.dataset.for, said.value); grow(); if (ui.whint) { ui.whint = ''; page.changed(); } };
  $('wline').onsubmit = async (e) => {
    e.preventDefault();
    const words = said.value, key = said.dataset.for;
    ui.whint = '';
    if (await tellWorker(words)) { if (said.dataset.for === key && said.value === words) { said.value = ''; grow(); } if (drafts[key] === words) draft(key, ''); ui.follow = true; }
    page.changed();
  };
  said.onkeydown = (e) => { if (!e.isComposing && e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('wline').requestSubmit(); } };
  $('wstop').onclick = () => { stopWorker(); said.focus({ preventScroll: true }); };
  $('view').addEventListener('scroll', () => {
    const v = $('view');
    if (v.scrollTop === scrolled) return;
    scrolled = -1;
    const step = deskWork() && stepOn(deskWork());
    if (!atEnd()) goesOn = false;
    ui.follow = atEnd() || (v.scrollTop < 8 && step?.kind !== 'agent');
  }, { passive: true });
  $('view').addEventListener('input', () => { goesOn = false; });
  $('steps').addEventListener('scroll', edges, { passive: true });
  addEventListener('resize', () => { if (deskWork()) edges(); });
  $('agreed').onclick = () => choose(ui.desk.stage === 'agreed' ? '' : 'agreed');
  $('every').onclick = () => page.goDesk({ what: 'inbox', item: '' });
  $('deskback').onclick = () => {
    const { desk } = ui;
    if (desk.what === 'inbox') { if (small.matches && desk.item) page.goDesk({ what: 'inbox', item: '' }); else page.go(''); } else if (narrow.matches) page.go(deskWork().task.conversation); else page.goBeside(desk.task);
  };
  for (const size of [small, narrow, wide]) size.addEventListener('change', () => { forget(); page.changed(true); });
  // What ae itself is doing isn't kept, so nothing tells of it.
  setInterval(async () => {
    if (document.hidden || ui.down) return;
    const ask = [...works.values()].filter((one) => work.landingNow(one) || !work.over(one) && (!(one.task.id === ui.desk?.task ? ['owner', 'running'] : ['owner', 'running', 'place', 'trying']).includes(one.next.do) || work.testsBeside(one)));
    if (ask.length) { await Promise.all(ask.map((one) => fetchWork(one.task.id).catch(() => {}))); page.changed(); }
  }, 2000);
  setInterval(tick, 1000);
}
export function deskKey(e) {
  const el = document.activeElement, writing = /^(TEXTAREA|SELECT|INPUT)$/.test(el.tagName) && el !== said, move = { ArrowUp: -1, ArrowDown: 1 }[e.key];
  if (!writing && !e.defaultPrevented && !said?.value && (el === document.body || el === $('deskname') || $('view').contains(el)) && asks.takesNumber(e, $('view'))) return;
  if (e.key === 'Escape') { if (!writing && ui.desk.what === 'work') $('deskback').onclick(); return; } // back to where it was opened. Only its button stops anyone
  const steps = [...$('steps').querySelectorAll('.step')], i = steps.indexOf(el), to = steps[i + { ArrowLeft: -1, ArrowUp: -1, ArrowRight: 1, ArrowDown: 1 }[e.key]];
  if (i >= 0 && to) { e.preventDefault(); to.focus(); to.scrollIntoView({ inline: 'nearest', block: 'nearest' }); return; }
  const box = el.closest?.('#list, .choices');
  if (move && box) { const all = [...box.querySelectorAll('button')]; e.preventDefault(); all[all.indexOf(el) + move]?.focus(); }
}
