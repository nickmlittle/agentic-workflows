// Draws pieces of work and what waits for the owner: the line above the conversation, the work with its stages and
// its worker, and the inbox. What it says comes from `work-rules.js`.

import * as api from './api.js';
import { $, after, askKey, bullets, button, clock, draft, drafts, forget, fresher, h, hasSeen, homeless, marked, noteSeenWork, opens, ownWords, patch, prose, redraw, small, spin, turned, ui, when } from './kit.js';
import * as rules from './rules.js';
import { many } from './rules.js';
import * as work from './work-rules.js';

let page; // what `page.js` gives: kept, entriesOf, fetchPart, talks, tell, answer, go, changed, look, draw, wrong, say, again
export const begin = (given) => { page = given; };

/* ---- what's there ---- */
const works = new Map(); // task -> all of it
let tools = [];
const loading = new Map(), files = new Map();
export const clear = () => { works.clear(); files.clear(); };

const again = new Map();
export async function fetchWork(task) {
  if (loading.has(task)) { loading.set(task, true); return; } // once more after this
  loading.set(task, false);
  try {
    const one = work.flat(await api.get('work', { id: task }));
    for (const each of one.decisions) page.keep('decisions', each);
    works.set(task, one);
  } finally { const more = loading.get(task); loading.delete(task); if (more) await fetchWork(task); }
}
export async function fetchTools() { try { ({ tools } = await api.get('tools')); } catch { tools = []; } }
/** All that isn't over, and merged work that the owner hasn't looked at yet. */
export const load = () => Promise.all([fetchTools(), ...[...page.kept.tasks.values()].filter((one) => one.state !== 'dropped' && !(one.state === 'done' && hasSeen(one.id))).map((one) => tryWork(one.id)), ui.desk?.task && page.kept.tasks.has(ui.desk.task) && tryWork(ui.desk.task)]);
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
  if (changes.decisions.some((one) => one.kind === 'work' && one.state === 'open')) fetchTools().then(() => page.changed());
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
const talkOf = (one, attempt) => one.worker_conversations.find((talk) => talk.attempt === attempt.id) || [...page.kept.worker_conversations.values()].find((talk) => talk.attempt === attempt.id);
const entriesOf = (one, attempt) => { const talk = talkOf(one, attempt); return talk ? page.entriesOf(talk.id) : []; };
/** When a limit is over, as its worker was told. */
function untilOf(one) {
  const last = work.triesOf(one, work.current(one)).at(-1);
  if (last?.how !== 'limit') return '';
  const at = rules.trouble(entriesOf(one, last))?.until;
  return at ? clock(at * 1000) : '';
}
/** What `work-rules.js` needs to know besides the records. */
function around(one) {
  const other = one.next.do === 'place' && [...works.values()].find((each) => each !== one && each.task.base && !work.over(each));
  return { question: questionOf(one), down: Boolean(ui.down), turn: other ? other.task.title : '', until: untilOf(one), clock: when, seen: hasSeen(one.task.id), tools };
}

/** The work that a conversation's line tells of: what needs the owner first, then what goes on. */
function lineOf(conversation) {
  const all = [...works.values()].filter((one) => one.task.conversation === conversation).map((one) => ({ one, more: around(one) })).map((it) => ({ ...it, line: work.line(it.one, it.more) })).filter((it) => it.line);
  const rank = ({ one, line }) => (line.how === 'asks' ? 3 : work.over(one) ? 0 : one.task.base ? 2 : 1);
  return all.sort((a, b) => rank(b) - rank(a) || b.one.task.made.localeCompare(a.one.task.made))[0];
}
/** For the first page: what a project's work is doing, if it does anything. */
export function standing(conversation) {
  const it = lineOf(conversation);
  if (!it || work.over(it.one)) return null;
  const { one, line } = it, role = work.roleOf(line.stage);
  if (line.how === 'asks') return { you: true };
  if (line.how === 'going') return { work: work.nowDoing(one, line.stage), about: `${one.task.title}: ${role ? `the ${role} is at work` : work.saidYes(one) ? 'it\'s being merged' : 'ae is at work'}` };
  return { still: line.how === 'limit' ? (it.more.until ? `Waits until ${it.more.until}` : 'Waits') : line.how === 'turn' ? 'Waits its turn' : line.how === 'refused' ? 'Waits' : 'Work stopped', about: one.task.title };
}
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
  return [...found.values()].sort((a, b) => a.at - b.at);
}
export const waiting = () => inbox().filter((one) => one.open);
export const headOf = ({ decision, one, by }) => (work.ABOUT_WORK.includes(decision.kind) ? work.headOf(decision, one, tools) : decision.kind === 'tickets' ? `${decision.about.name}: ${many(decision.about.changes.length, 'ticket change')}` : rules.heading(decision, by));
export function aboutOf({ decision, one }) {
  const { kind, about } = decision;
  if (kind === 'merge') { const all = filesAt(one, about.sha); return [work.short(about.sha), all && !all.problem && work.sum(all)].filter(Boolean).join(', '); }
  if (kind === 'work') return 'Nothing has started yet';
  if (kind === 'held' || kind === 'skip') return 'The work waits';
  if (kind === 'tickets') return 'Approve all, some or none';
  if (kind === 'trust') return about.folders.map(homeless).join(', ');
  return kind === 'permission' ? rules.oneLine(rules.inPlace(decision.question)) : 'Choose one, or say it in your own words';
}
const byDraft = (key) => Boolean(drafts[askKey(key)]);
/** What the list of waiting things looks like, to know when to draw it again. */
export const sigOf = (list) => list.map((one) => [one.key, one.open, one.decision.state, byDraft(one.key), headOf(one), aboutOf(one)]);
export const hasDraft = (one) => byDraft(one.key);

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
const sec = (head, ...inside) => h('section', { class: 'sec' }, h('h4', {}, head), inside);
const fact = (mark, cls, ...words) => h('li', {}, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('div', {}, words));
const facts = (...list) => h('ul', { class: 'facts' }, list);
const diffLines = (text) => work.diffOf(text).map((one) => h('span', { class: one.k }, one.text || ' '));
function drawFile(key, f) {
  const what = f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.') : f.text ? [h('pre', { class: 'exact' }, diffLines(f.text)), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')] : h('p', { class: 'muted' }, f.how === 'renamed' ? 'Only its name is different.' : 'Nothing in it is different.');
  return h('li', {}, opens(`${key}${f.path}`, h('span', {}, h('code', {}, f.before ? `${f.before} > ${f.path}` : f.path), f.how === 'deleted' ? ' deleted' : f.binary ? '' : ` +${f.added} −${f.removed}`), 'Changes', h('div', {}, what)));
}
function drawFiles(key, told, head) {
  if (!told) return h('p', { class: 'muted' }, 'Looking at what changed.');
  if (told.problem) return h('p', { class: 'muted' }, told.problem);
  if (!told.files.length) return h('p', { class: 'muted' }, 'No file is different.');
  return opens(key, head || work.sum(told), 'Show', h('ul', { class: 'files' }, told.files.map((f) => drawFile(key, f)), told.more > 0 && h('li', { class: 'muted' }, `And ${many(told.more, 'more file', 'more files')}, too many to show here.`)));
}

const WEIGHT = { 'must fix': 'Must be fixed', 'should fix': 'Should be fixed', note: 'Small' };
/** ✓ is only for what ae checked itself. That something was fixed is what the builder says. */
function drawFinding(one, f, key) {
  const [head, rest] = work.halves(f.text), read = work.readSince(one, f), came = { fixed: 'Fixed', left: 'Left as it is' }[f.state];
  return h('li', { class: 'finding' }, h('div', {}, h('b', {}, head), h('span', { class: `weight ${f.weight === 'must fix' ? 'must' : ''}` }, WEIGHT[f.weight] || f.weight)),
    h('p', { class: 'came' }, came ? [h('b', {}, `${came}. `), f.came, read && ` The ${read} has read it since.`] : f.weight === 'note' ? 'Too small to have it fixed.' : 'Nothing has been done about it yet.'),
    (rest || f.fix) ? opens(`${key}${f.id}`, h('code', {}, f.place), 'Why it matters', h('div', {}, rest && h('p', { class: 'muted' }, rest), f.fix && h('p', { class: 'muted' }, `What the reviewer would do: ${f.fix}`))) : h('p', {}, h('code', {}, f.place)));
}
const drawFindings = (one, list, key) => h('ul', { class: 'findings' }, list.map((f) => drawFinding(one, f, key)));
const drawChecks = (list, key) => facts(list.map((c) => { const words = [c.code ? h('code', {}, c.text) : c.text, c.words && `: ${c.words}`]; return fact(c.mark, c.mark === '!' ? 'bad' : c.mark === '?' ? 'unsure' : '', c.out ? opens(`${key}${c.text}`, h('span', {}, words), 'What it said', h('pre', { class: 'exact' }, c.out)) : words); }));

const turn = (key) => { ui.own[key] = !turned(key); page.changed(); document.querySelector(`[data-f="${CSS.escape(`${askKey(key)}words`)}"]`)?.focus(); };
const choicesOf = (decision, options, own) => h('div', { class: 'choices' }, options.map((one) => h('button', { type: 'button', 'data-f': `${decision.id}${one.id}`, onclick: () => page.answer(decision, [one.id]) }, h('span', {}, one.label, decision.pick.includes(one.id) && h('span', { class: 'pick' }, ' · the lead\'s pick'), one.detail && h('small', {}, one.detail)))),
  own && h('button', { type: 'button', 'data-f': `${decision.id}own`, 'aria-expanded': String(turned(decision.id)), onclick: () => turn(decision.id) }, h('span', {}, own.name, own.detail && h('small', {}, own.detail))));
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
function whoDoes(decision, open) {
  const rows = work.whoDoes(decision.about.workflow);
  return h('ul', { class: 'who' }, rows.map((row) => pickTool(decision, row, open, row.role !== 'builder' && row.tool === rows[0].tool)));
}
const whatWas = ({ agreed }) => [agreed.changed && h('p', { class: 'prose' }, h('b', {}, 'Changed: '), agreed.changed), sec('What you\'ll have', prose(agreed.what)), sec('It\'s right when', bullets(agreed.right)), agreed.know && sec('Worth knowing', prose(agreed.know)), !agreed.checks && h('p', { class: 'prose bad' }, 'This project has no checks, so ae can\'t check the work itself. Only the reviewers look at it.')];
const theRest = (key, { agreed }, branch) => opens(`${key}rest`, agreed.not?.length ? 'What\'s left out, and where it goes' : 'Where it goes, and what ae checks', 'Show', h('div', { class: 'brief' }, agreed.not?.length > 0 && h('section', {}, h('h3', {}, 'Not in it'), bullets(agreed.not)),
  h('section', {}, h('h3', {}, 'Where it goes'), h('p', {}, 'Built on a branch of its own', branch && [', ', h('code', {}, branch)], `. It goes into ${agreed.into} ${agreed.lands === 'github' ? 'on GitHub' : 'on this laptop'}, and only after your yes.`)),
  agreed.setup && h('section', {}, h('h3', {}, 'What gets a fresh copy ready'), h('p', {}, h('code', {}, agreed.setup))),
  agreed.checks && h('section', {}, h('h3', {}, 'What ae checks itself'), h('p', {}, h('code', {}, agreed.checks), ', after everything that\'s built or fixed.'))));
function whoFolded(decision, missing) {
  const key = `${decision.task}who`;
  if (missing && !ui.opened.has(`${key}!`)) { ui.opened.add(key); ui.opened.add(`${key}!`); }
  return h('section', { class: 'sec' }, h('h4', {}, 'Who does it'), opens(key, missing ? h('span', { class: 'bad' }, `${work.toolName(missing.tool)} isn't on this laptop, so it can't ${missing.role === 'builder' ? 'build' : 'review'}. Choose who does.`) : work.whoLine(decision.about.workflow), 'Choose', h('div', {}, whoDoes(decision, true), h('p', { class: 'muted' }, 'The stages: build, first review, fix, second review, final fixes, done. Both reviews always run.'))));
}
/** What the workers may reach. Only said when it can't be held to: that it stays in its folder. */
function limits(decision, open, on = Boolean(decision.about.agreed.network)) {
  const free = [...new Set(work.whoDoes(decision.about.workflow).map((one) => one.tool))].map((tool) => tools.find((one) => one.name === tool)).filter((one) => one?.there && one.not_held);
  const flip = async (e) => { if (!await page.tell('network', { task: decision.task, on: e.target.checked })) page.changed(true); };
  return [open ? h('div', { class: 'changes net' }, h('label', {}, h('input', { type: 'checkbox', checked: on, 'data-f': `${decision.task}net`, onchange: flip }), h('span', { class: 'box', 'aria-hidden': 'true' }, on ? '[x]' : '[ ]'), h('span', { class: 'what' }, h('b', {}, 'They may use the network'), h('span', { class: 'muted' }, on ? ' · on, for everyone who works on this' : ' · off, as nothing here needs it')))) : h('p', { class: 'muted' }, on ? 'They may use the network.' : 'They can\'t use the network.'),
    free.map((one) => h('p', { class: 'prose' }, `On this laptop, ae can't hold ${one.label} inside its folder. It's told to stay there, but nothing stops it.`))];
}
function drawPropose(decision) {
  const missing = work.whoDoes(decision.about.workflow).find((row) => gone(row.tool)), key = work.keyOf(decision), { START } = work, yes = (words = '') => page.answer(decision, [START.yes.id], words);
  const last = work.unheardIn(decision);
  return [last && h('p', { class: 'prose' }, last), whatWas(decision.about), h('div', {}, whoFolded(decision, missing), limits(decision, true)), theRest(decision.task, decision.about),
    h('div', { class: 'do' }, button(missing ? `Choose who ${missing.role === 'builder' ? 'builds' : 'reviews'} first` : START.yes.name, () => yes(), 'solid yes', { disabled: Boolean(missing || ui.down), 'data-f': `${decision.task}yes` }), button(START.no.name, () => page.answer(decision, [START.no.id]), 'solid', { disabled: Boolean(ui.down) }), !missing && button('Approve it, and add something', () => turn(key), 'plain', { 'aria-expanded': String(turned(key)) })),
    !missing && turned(key) && ownWords(askKey(key), 'What everyone who works on it should know', 'Approve it, with this', yes),
    h('p', { class: 'muted' }, ui.view ? 'Or tell the lead what to change, such as "leave out the email". Merging is asked separately.' : 'To change it, talk to the lead. Merging is asked separately.')];
}

/* The merge */
function drawMerge(decision, one) {
  const { about } = decision, asks = work.mergeAsks(decision, one), all = filesAt(one, about.sha), since = asks.changedSince ? filesAt(one, about.sha, { since: asks.changedSince }) : null, added = approvalOf(one)?.words.trim(), { agreed } = one.task;
  const what = work.firstLines(agreed.what), found = one.findings, count = (list) => list.length, fixed = found.filter((f) => f.state === 'fixed'), left = found.filter((f) => f.state !== 'fixed' && f.weight !== 'note'), notes = found.filter((f) => f.state !== 'fixed' && f.weight === 'note');
  const came = [count(fixed) && `${count(fixed)} fixed`, count(left) && `${count(left)} left as ${count(left) === 1 ? 'it is' : 'they are'}: ${left.map((f) => work.halves(f.text)[0].replace(/\.$/, '').replace(/^[A-Z](?=[a-z ])/, (c) => c.toLowerCase())).join(', ')}`, count(notes) && `${count(notes)} too small to have fixed`].filter(Boolean).join(', ');
  const reviews = one.stages.filter((stage) => stage.plan.shows.includes('review') && stage.state === 'done').length;
  return [h('pre', { class: 'exact' }, `${asks.sha}  into  ${agreed.into}`), asks.unheard && asks.unheard.split('\n').map((one) => h('p', { class: 'prose' }, one)),
    asks.since && h('section', { class: 'sec' }, h('h4', {}, asks.head), h('p', { class: 'prose' }, asks.since), asks.answered && [h('p', { class: 'muted' }, 'The builder says:'), prose(asks.answered)], since?.files.length > 0 && drawFiles(`${decision.id}since`, since)),
    sec('What changes', h('div', { class: 'agreed' }, prose(what.text)), what.more && opens(`${decision.id}what`, h('span', { class: 'muted' }, 'It goes on.'), 'Show all of it', h('div', { class: 'whole' }, prose(agreed.what))),
      added && h('p', {}, `You added: "${added}"`), h('p', { class: 'muted' }, 'As you approved it.'),
      opens(`${decision.id}files`, 'What\'s different in it', all && !all.problem ? work.sum(all) : 'Show', h('div', { class: 'whole' }, drawFiles(`${decision.id}each`, all)))),
    sec('Nobody checked', facts(asks.nobody.map((it) => fact('?', 'unsure', it.head && h('b', {}, `${it.head} `), it.text, it.by && h('span', { class: 'muted' }, ` Says ${it.by}.`))))),
    asks.says.length > 0 && sec('What the agents say they looked at on a screen', facts(asks.says.map((it) => fact('-', '', h('b', {}, `${it.by}: `), it.text)))),
    sec(asks.works ? `ae checked, for ${asks.sha}` : 'ae checked nothing about how it works', drawChecks(asks.checked, decision.id)),
    sec(reviews ? `The ${reviews === 1 ? 'review' : `${reviews} reviews`} found ${count(found) ? many(count(found), 'thing') : 'nothing to fix'}` : 'There was no review', count(found) > 0 && opens(`${decision.id}found`, `${came}.`, 'Show each', drawFindings(one, found, decision.id))),
    asks.plain && h('div', { class: 'do' }, button(asks.yes.name, () => page.answer(decision, [asks.yes.id]), 'solid yes', { 'data-f': `${decision.id}yes`, disabled: Boolean(ui.down) }), button(asks.no.name, () => page.answer(decision, [asks.no.id]), 'solid', { disabled: Boolean(ui.down) })),
    choicesOf(decision, asks.plain ? asks.options.filter((it) => !['no', 'round'].includes(it.id)) : asks.options, asks.first), ownOf(decision, asks.first),
    h('p', { class: 'muted' }, `A yes is for ${asks.sha} only. If it changes, you're asked again.`)];
}

/** What the owner is asked about work. It's the same everywhere it's shown. */
export function drawAskW(asked) {
  const decision = latest(asked), one = works.get(decision.task), { kind } = decision;
  if (!one) return h('p', { class: 'muted' }, 'Looking it up.');
  if (!ui.shown.has(decision.id)) ui.shown.set(decision.id, Date.now());
  const head = work.headOf(decision, one, tools);
  if (decision.state !== 'open') {
    const no = decision.state === 'withdrawn' || ['no', 'drop', 'change'].includes(decision.choices?.[0]);
    return h('div', { class: 'ask' }, marked(no ? '-' : '>', '', h('h3', {}, head), h('div', { class: 'body' }, h('p', { class: 'prose' }, work.result(decision, one)), decision.words && h('p', { class: 'prose' }, `You wrote: "${decision.words}"`), (kind !== 'work' || one.task.state !== 'proposed') && drafts[askKey(work.keyOf(decision))]?.trim() && h('p', { class: 'muted' }, `You had begun to write: "${drafts[askKey(work.keyOf(decision))].trim()}"`), kind === 'work' && opens(`${decision.id}was`, 'What it said', 'Show', h('div', { class: 'brief' }, whatWas(decision.about), whoDoes(decision))))));
  }
  const asks = kind === 'held' && work.heldAsks(decision, one, tools);
  const body = kind === 'work' ? drawPropose(decision) : kind === 'merge' ? drawMerge(decision, one) : asks ? [asks.exact && h('pre', { class: 'exact' }, asks.exact), asks.text && prose(asks.text), asks.note && h('p', { class: 'muted' }, asks.note), choicesOf(decision, asks.options, asks.own), ownOf(decision, asks.own)] : choicesOf(decision, decision.options);
  return h('div', { class: 'ask', role: 'group', 'aria-label': head }, marked('●', 'you', h('h3', {}, head), h('div', { class: 'body' }, body)));
}
/** The approval where the lead proposed it. */
export function drawProposed(it) {
  const { decision } = it, one = works.get(decision.task), its = decision.state === 'answered' && decision.choices[0] === 'yes', { title } = decision.about;
  if (decision.state === 'open') return drawAskW(decision);
  const line = decision.state === 'withdrawn' ? `${title}: the lead changed it, see below` : its ? `You approved: ${title}` : decision.choices[0] === 'change' ? `${title}: you wanted something changed first` : `${title}: not now. Nothing was started`;
  const how = !one ? '' : one.task.state === 'done' ? `Merged at ${when(Date.parse(one.task.ended))}.` : one.task.state === 'dropped' ? 'You ended the work. Nothing was merged.' : 'It has a line of its own at the top.';
  return marked(its ? '>' : '-', '', opens(it.id, line, 'Show', h('div', { class: 'brief' }, whatWas(decision.about), decision.words && h('p', {}, `You added: "${decision.words}"`), sec('Who does it', whoDoes(decision)))), its && h('div', { class: 'note' }, how, button('See the work', () => seeWork(decision.task), 'plain', { 'data-f': `${it.id}see` })));
}
/** Whatever a drawing of that decision depends on. */
export const sigOfAsk = (decision) => { const one = works.get(decision.task), key = work.keyOf(decision); return [one && [one.task.rev, one.task.state, one.next, one.evidence.length, one.findings.map((f) => f.state), one.decisions.length], ui.own[key], turned(key), tools, ui.down, one && [...files].filter(([name]) => name.startsWith(one.task.id)).map(([name, { sig, told }]) => [name, sig, told && (told.problem || `${told.to} ${work.sum(told)}`)])]; };
export async function seeWork(task, stage = '') {
  if (!works.has(task)) { try { await fetchWork(task); } catch { return; } }
  page.goDesk({ what: 'work', task, stage: stage || (small.matches ? '' : work.current(works.get(task)).name) });
}

/* The line above the conversation. It changes when a stage does, and not in between */
const markOf = ([mark, cls]) => (mark ? { mark, cls } : { mark: spin(), cls: '' });
export function drawStrip(conversation) {
  const it = lineOf(conversation), strip = $('strip');
  strip.hidden = !it;
  if (!it) { fresher('strip', null); return; }
  const { one, line, more } = it, asks = line.how === 'asks', { mark, cls } = markOf(work.MARKS[line.how]);
  if (!fresher('strip', [one.task.id, one.task.title, line.words, line.how, line.stage.name, more.question?.id])) return;
  strip.className = asks ? 'you' : '';
  strip.replaceChildren(h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('b', {}, one.task.title), h('span', { class: 'words' }, line.words), h('span', { class: 'more' }, asks ? 'Answer' : 'Look in'));
  strip.onclick = () => (asks && more.question.kind === 'work' ? page.goDesk({ what: 'inbox', item: work.keyOf(more.question) }) : page.goDesk({ what: 'work', task: one.task.id, stage: asks || !small.matches ? line.stage.name : '' }));
}

/* ---- the work and the inbox. One list, and what's chosen in it. Nothing moves by itself ---- */
const workerKey = (stage) => `w-${stage.id}`;
const deskWork = () => (ui.desk?.what === 'work' ? works.get(ui.desk.task) : undefined);
/** The conversation whose work is on screen. */
export const whose = () => deskWork()?.task.conversation || '';
const stageOn = () => deskWork()?.stages.find((one) => one.name === ui.desk.stage);
export const fits = (desk) => (desk.what === 'inbox' ? true : works.has(desk.task));
/** Before it's shown: on a wide screen something is always chosen. */
export function settle(desk) {
  if (desk.what === 'work' && !desk.stage && !small.matches) desk.stage = work.current(works.get(desk.task)).name;
}

function drawRows(items) {
  if (ui.desk.what === 'inbox') {
    return h('ul', {}, items.map((one) => h('li', {}, h('button', { type: 'button', class: 'pickrow', 'data-f': one.key, 'aria-current': one.key === ui.desk.item && 'true', onclick: () => page.goDesk({ what: 'inbox', item: one.key }) }, h('span', { class: `mark ${one.open ? 'you' : ''}`, 'aria-hidden': 'true' }, one.open ? '●' : '-'), h('span', { class: 'name' }, headOf(one)), h('span', { class: 'under' }, `${one.name} · ${one.open ? `${when(one.at)}${byDraft(one.key) ? ' · draft' : ''}` : one.decision.state === 'withdrawn' ? 'no longer asked' : 'answered'}`)))));
  }
  const one = deskWork(), more = around(one), agreedAt = approvalOf(one);
  return [h('ol', {}, one.stages.map((stage) => { const now = work.stands(one, stage, more), { mark, cls } = markOf(work.MARKS[now.how]); return h('li', {}, h('button', { type: 'button', class: `pickrow ${stage.state === 'waiting' && now.how === 'waiting' ? 'later' : ''}`, 'data-f': stage.name, 'aria-current': stage.name === ui.desk.stage && 'true', onclick: () => page.goDesk({ what: 'work', task: one.task.id, stage: stage.name }) }, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('span', { class: 'name' }, work.nameOf(stage.name)), h('span', { class: `under ${now.how === 'asks' ? 'you' : ''}` }, now.words))); })),
    h('button', { type: 'button', class: 'pickrow agreed', 'data-f': 'agreed', 'aria-current': ui.desk.stage === 'agreed' && 'true', onclick: () => page.goDesk({ what: 'work', task: one.task.id, stage: 'agreed' }) }, h('span', {}), h('span', { class: 'name' }, 'What you agreed'), h('span', { class: 'under' }, `${agreedAt ? `${when(Date.parse(agreedAt.answered))}, ` : ''}ticket ${one.task.ticket}`))];
}
const approvalOf = (one) => one.decisions.findLast((each) => each.kind === 'work' && each.state === 'answered' && each.choices?.[0] === 'yes');

function took(stage) {
  const secs = Math.max(1, Math.round((Date.parse(stage.ended) - Date.parse(stage.began)) / 1000)), mins = Math.round(secs / 60);
  return secs < 90 ? `${secs} s` : mins < 90 ? `${mins} min` : `${Math.round(mins / 60)} hours`;
}
/** One stage: first what came of it, then how it got there. Kept apart: what ae checked, and what an agent only says. */
function stageParts(one, stage) {
  const parts = [], more = around(one), now = work.stands(one, stage, more), role = work.roleOf(stage), tries = work.triesOf(one, stage), last = tries.at(-1), mine = stage === work.current(one) && !work.over(one);
  const question = mine && more.question && !work.quiet(more.question, one) ? more.question : null, live = mine && ['going', 'stopped', 'limit', 'cut'].includes(now.how) && Boolean(last) && Boolean(role), going = live && last.state === 'going';
  const part = (id, sig, make) => parts.push({ id, sig: JSON.stringify([sig, ui.down]), make }), found = work.findingsOf(one, stage), isReview = stage.plan.shows.includes('review'), task = one.task;
  const { stages } = one, next = work.current(one), moved = !work.over(one) && work.isOver(stage) && next !== stage;
  part('head', [stage.state, stage.ended, last?.tool, last?.model, now, moved && [next.name, more.question?.id]], () => h('div', { class: 'stagehead' }, h('h3', {}, work.nameOf(stage.name)),
    role && last && h('p', { class: 'muted' }, `The ${role}: ${work.labelOf(last)}${stage.ended && stage.state === 'done' ? ` · took ${took(stage)}` : ` · since ${when(Date.parse(tries[0].began))}`}`),
    now.how === 'waiting' && h('p', { class: 'prose' }, !role ? 'You\'re asked before anything is merged. The question names one exact commit, and says what nobody checked.' : `Hasn't started. ${work.waitsFor(one, stage)}.`),
    now.how === 'turn' && h('p', { class: 'prose' }, `${now.words}. One piece of work goes on at a time.`),
    now.how === 'skipped' && h('p', { class: 'prose' }, `${now.words}.`), now.how === 'refused' && h('p', { class: 'prose' }, 'You said no, so nothing was merged. The work waits, on its own branch.'),
    moved && h('p', { class: 'muted' }, `${work.nameOf(next.name)} ${work.stands(one, next, more).how === 'asks' ? 'needs you' : 'has started'}. `, button('Go there', () => page.goDesk({ what: 'work', task: task.id, stage: next.name })))));
  if (ui.down && mine) part('down', [ui.trying], () => page.wrong({ how: ui.down }));
  if (now.how === 'limit' && !ui.down) part('held', [ui.trying, more.until, more.question?.id], () => drawLimit(one, more, role));
  if (question) part(`ask${question.id}`, [question, question.kind === 'permission' ? '' : sigOfAsk(question)], () => (work.ABOUT_WORK.includes(question.kind) ? drawAskW(question) : page.draw('ask', { id: question.id, k: 'ask', decision: question }, page.look(task.conversation), { who: `the ${role}`, folder: homeless(task.worktree || ''), offline: !one.network })));
  if (now.how === 'refused') part('refused', [ui.ending], () => h('div', { class: 'do' }, button('Ask me again', () => page.tell('carry_on', { task: task.id }), 'solid'), endButton(one)));
  if (now.how === 'turn') part('turn', [ui.ending], () => h('div', { class: 'do' }, endButton(one)));
  if (!role) { const list = work.landed(one); if (list.length) part('merge', [list, task.tidied, more.question], () => [sec('ae did this itself', drawChecks(list, stage.id)), !['', 'yes', 'kept'].includes(task.tidied) && drawUntidy(one, more.question?.kind === 'folder' ? more.question : null)]); }
  if (found.length) part('found', [found, stages.map((each) => each.state)], () => sec(isReview ? 'What it found, and what came of it' : 'What came of each finding', drawFindings(one, found, stage.id)));
  const failed = work.failures(one, stage);
  if (failed.length && !(question?.kind === 'held' && failed.length === 1)) part('tries', [failed], () => sec('ae ran the checks itself, and they failed', h('ul', { class: 'facts' }, failed.map((each, i) => fact('!', 'bad', opens(`try${each.id}`, `Try ${i + 1}: ${each.words}`, 'Show', h('pre', { class: 'exact' }, each.out)))))));
  const checks = role && stage.state === 'done' ? work.checked(one, stage) : [], unsure = role === 'builder' && !work.commandOf(one);
  if (checks.length) part('checks', [checks], () => sec(unsure ? 'ae checked nothing about how it works' : 'ae checked', drawChecks(checks, stage.id), unsure && h('p', { class: 'muted' }, 'This project has no checks.')));
  const report = tries.findLast((each) => each.said?.summary)?.said;
  const lastly = question?.kind === 'permission' && role && last && entriesOf(one, last).findLast((each) => each.kind === 'message' && !['owner', 'ae'].includes(each.by) && each.text)?.text;
  if (lastly) part('said', [lastly], () => sec(`What the ${role} says`, prose(lastly), h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')));
  else if (!live && report && role) part('said', [report], () => sec(`What the ${role} says`, prose(report.summary), report.left?.length > 0 && bullets(report.left), h('p', { class: 'muted' }, 'Its own words. ae doesn\'t count them.')));
  const edits = role === 'builder' && going ? entriesOf(one, last).filter((each) => each.kind === 'activity' && each.state !== 'going').length : 0;
  if (role === 'builder' && tries.length) { const told = filesOf(one, stage.name, `${tries.length} ${last.state} ${one.evidence.length} ${edits}`); if (told?.files.length || told?.problem || !live) part('files', [told], () => sec(live ? 'Its changes so far' : 'What\'s changed', drawFiles(`files${stage.id}`, told))); }
  const items = role ? work.log(one, stage, (each) => entriesOf(one, each), page.kept.decisions, Boolean(ui.down)) : [], earlier = tries.map((each) => talkOf(one, each)).find((talk) => talk && page.talks.get(talk.id)?.more);
  if (earlier) part('earlier', [page.talks.get(earlier.id).earlier], () => h('div', { class: 'note' }, 'There\'s more before this.', button('Show more', () => page.earlierOf(earlier.id))));
  if (items.length && live) { part('doing', [1], () => h('h4', { class: 'doing' }, `What the ${role} is doing`)); parts.push(...items.map((it) => ({ id: it.id, sig: JSON.stringify([it, now.how]), it }))); } else if (items.length) part('log', [items], () => opens(`log${stage.id}`, 'Everything it did', 'Show', h('div', { class: 'whole' }, items.map((it) => drawIt(it)))));
  if (mine && !question && !going && !ui.down && one.doing) part('checking', [one.doing], () => sec(role ? 'Now ae checks it itself' : 'ae does this itself', facts(fact(spin(), '', prose(one.doing)))));
  if (now.how === 'stopped' && mine) part('carry', [ui.ending], () => h('div', { class: 'do' }, button('Carry on', () => page.tell('carry_on', { task: task.id }), 'solid'), endButton(one)));
  if (now.how === 'ended') part('ended', [task.branch], () => h('p', { class: 'prose' }, 'You ended this work. Nothing was merged.', task.worktree && [' Its files are kept in ', h('code', {}, homeless(task.worktree)), ', on branch ', h('code', {}, task.branch), '.']));
  return parts;
}
/** One line of what a worker did. */
function drawIt(it) {
  if (it.k === 'asked') return marked('-', '', opens(it.id, 'What it was asked', 'Show', h('div', { class: 'brief' }, prose(it.text))));
  if (it.k === 'said') return marked(it.bad ? '!' : '-', it.bad ? 'bad' : '', h('div', { class: 'note' }, it.text));
  if (it.decision) { const d = latest(it.decision); if (d.state === 'open') return marked('●', 'you', h('div', { class: 'note' }, 'It waits for your answer above.')); }
  return page.draw(it.k, it, null, { worker: true });
}
const endButton = (one) => (ui.ending ? h('span', { class: 'sure' }, 'Nothing is merged, and its files are kept. ', button('End it', () => { ui.ending = false; page.tell('drop', { task: one.task.id }); }), button('Never mind', () => { ui.ending = false; page.changed(); })) : button('End this work', () => { ui.ending = true; page.changed(); $('view').querySelector('.sure button')?.focus(); }));
function drawLimit(one, { until, question }, role) {
  const stage = work.current(one), last = work.triesOf(one, stage).at(-1), other = question?.options.find((each) => each.id.startsWith('use ')), go = async () => { ui.trying = 'limit'; page.changed(); await page.tell('carry_on', { task: one.task.id }); setTimeout(() => { ui.trying = ''; page.changed(); }, 1500); };
  const free = other && tools.find((each) => each.name === other.id.slice(4) && each.not_held);
  return h('section', { class: 'wrong' }, h('span', { class: 'mark', 'aria-hidden': 'true' }, '-'), h('div', {}, h('h3', {}, `${last.tool === 'claude' ? 'Claude' : work.toolName(last.tool)}'s usage limit is reached${until && ` until ${until}`}`), h('p', {}, `The ${role} goes on by itself then, from where it was. Until then you can wait, or let another AI tool take over.`, !other?.detail && free && ` On this laptop, ae can't hold ${free.label} inside its folder.`), other?.detail && h('p', {}, other.detail), h('div', { class: 'do' }, button(ui.trying ? 'Trying...' : 'Try now', go, 'solid', { disabled: Boolean(ui.trying), 'data-f': 'trynow' }), other && button(`Have ${work.toolName(other.id.slice(4))} take over`, () => page.answer(question, [other.id]), 'solid'))));
}
/** What's left of merged work. ae asks what becomes of it, if files that nobody committed are all that's in the way. */
function drawUntidy(one, question) {
  const { task } = one, files = question?.about.files || [];
  return h('div', { class: 'ask' }, marked('-', '', h('h3', {}, 'Its folder is still there'), h('div', { class: 'body' }, h('pre', { class: 'exact' }, files.length ? files.map((f) => `${homeless(task.worktree)}/${f.name}`).join('\n') : homeless(task.worktree)),
    h('p', { class: 'prose' }, files.length ? `The work is merged. ${files.length === 1 ? 'This one file was' : 'These files were'} never committed, so ae didn't throw ${files.length === 1 ? 'it' : 'them'} away.` : `The work is merged. ${task.tidied}`), question && choicesOf(question, question.options.map((it) => (it.id === 'delete' ? { ...it, detail: it.detail || 'It can\'t be brought back.' } : it))))));
}
function agreedParts(one) {
  const yes = approvalOf(one), about = yes?.about || one.task;
  return [{ id: 'agreed', sig: JSON.stringify([yes?.id, one.network, one.task.branch, tools, [...ui.opened]]), make: () => [h('div', { class: 'stagehead' }, h('h3', {}, one.task.title), h('p', { class: 'muted' }, `Ticket ${one.task.ticket}. ${yes ? `You approved this at ${when(Date.parse(yes.answered))}. If it has to change, you're asked again.` : 'You haven\'t approved this yet.'}`)), yes?.words && sec('You added', h('p', { class: 'prose' }, yes.words), h('p', { class: 'muted' }, 'The builder and every reviewer have it.')), whatWas(about), yes && sec('Who does it', whoDoes(yes), limits(yes, false, one.network)), theRest(one.task.id, about, one.task.branch)] }];
}
function drawInboxItem(it, items) {
  if (!it) return h('div', { class: 'prose' }, h('p', {}, 'Nothing needs you now. Questions from every project come here, and wait until you\'re ready.'));
  const { decision, one } = it, next = !it.open && items.find((each) => each.open), p = page.look(it.conversation), stage = one && (it.attempt ? one.stages.find((each) => each.id === it.attempt.stage) : work.current(one));
  const drawn = work.ABOUT_WORK.includes(decision.kind) ? drawAskW(decision) : page.draw(decision.kind === 'tickets' ? 'set' : 'ask', { id: decision.id, k: 'ask', decision }, p, it.attempt ? { who: it.by, folder: homeless(one?.task.worktree || ''), offline: one && !one.network } : {});
  return h('div', {}, h('p', { class: 'muted from' }, `${it.name} · asked by ${it.by} at ${when(it.at)}`), drawn,
    h('div', { class: 'leads' }, next && button(`Next: ${headOf(next)}`, () => page.goDesk({ what: 'inbox', item: next.key }), 'solid', { 'data-f': 'next' }), one && decision.kind !== 'work' && button('See the work', () => seeWork(one.task.id, stage?.name)), button(`Talk to ${it.name}'s lead`, () => page.go(it.conversation))));
}

let partDrawn = new Map(), partFor = '';
function keyed(box, store, list, make) {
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
function listenTo(one, stage) {
  for (const attempt of stage ? work.triesOf(one, stage) : []) { const talk = talkOf(one, attempt); if (talk && !page.talks.has(talk.id) && !ui.down) page.fetchPart(talk.id).then(() => page.changed()).catch(() => {}); }
}
export function drawDesk(all) {
  const { desk } = ui, view = $('view'), inboxed = desk.what === 'inbox', one = deskWork();
  let items = [], parts, stage = null;
  if (inboxed) {
    for (const each of inbox()) if (each.open) ui.visit.add(each.key);
    items = inbox();
    if (!small.matches && !items.some((each) => each.key === desk.item)) desk.item = (items.find((each) => each.open) || items[0])?.key || '';
    const waits = items.filter((each) => each.open).length;
    $('deskname').textContent = 'Needs you'; $('deskof').textContent = 'every project';
    $('deskback').textContent = small.matches && desk.item ? `< All ${items.length}` : '< Projects';
    $('deskstate').className = ''; $('deskstate').textContent = ui.down ? 'not running' : waits ? many(waits, 'question') : 'nothing waits';
    if (ui.down) $('deskstate').className = 'bad';
  } else if (one) {
    if (one.task.state === 'done' && !document.hidden) noteSeenWork(one.task.id);
    stage = stageOn(); listenTo(one, stage);
    const more = around(one), at = work.current(one), now = work.stands(one, at, more), role = work.roleOf(at), project = page.kept.projects.get(one.task.project)?.name || '';
    $('deskname').textContent = one.task.title; $('deskof').textContent = `${project}, ticket ${one.task.ticket}`;
    $('deskback').textContent = small.matches && desk.stage ? '< Stages' : '< The lead';
    const words = work.over(one) ? (one.task.state === 'done' ? 'merged' : 'ended') : ui.down ? 'not running' : { asks: 'needs you', stopped: 'stopped', limit: more.until ? `waits until ${more.until}` : 'waits', refused: 'waits', turn: 'waits its turn' }[now.how] || (role ? (work.triesOf(one, at).at(-1)?.state === 'going' ? `${role}: working` : 'ae: checking') : work.saidYes(one) ? 'merging' : 'getting ready');
    $('deskstate').className = now.how === 'asks' && !work.over(one) ? 'you' : ui.down && !work.over(one) ? 'bad' : '';
    $('deskstate').textContent = small.matches ? words.replace(/^\w+: /, '') : words;
  }
  $('pair').dataset.one = (inboxed ? desk.item : desk.stage) ? 'part' : 'list';
  $('list').setAttribute('aria-label', inboxed ? 'What needs you' : 'The stages');
  if (all || fresher('list', [desk, inboxed ? sigOf(items) : one && [one.stages.map((each) => [each.state, work.stands(one, each, around(one))])]])) drawList(items);
  const on = `${desk.what}/${desk.task || ''}/${inboxed ? desk.item : desk.stage}`;
  if (partFor !== on) { partDrawn = new Map(); view.replaceChildren(); partFor = on; ui.follow = true; ui.whint = ''; view.scrollTop = 0; } else if (all) { for (const each of partDrawn.values()) each.sig = ''; }
  if (inboxed) {
    const it = items.find((each) => each.key === desk.item);
    parts = it || !small.matches || !items.length ? [{ id: `one${desk.item}`, sig: JSON.stringify([it && [it.decision, it.open, sigOfAsk(it.decision), ui.own[it.decision.id], turned(it.decision.id), [...(ui.ticked.get(it.decision.id) || [])], page.look(it.conversation).working], !it?.open && items.find((each) => each.open)?.key, ui.down]), make: () => drawInboxItem(it, items) }] : [];
  } else parts = desk.stage === 'agreed' ? agreedParts(one) : stage ? stageParts(one, stage) : [];
  const grew = keyed(view, partDrawn, parts, (each) => (each.it ? drawIt(each.it) : each.make()));
  const now = stage && work.stands(one, stage, around(one)), role = stage && work.roleOf(stage), mine = stage && stage === work.current(one) && !work.over(one);
  if (mine && now.how === 'going' && grew && ui.follow && parts.filter((each) => each.it).length > 1) view.scrollTop = view.scrollHeight;
  drawBox(one, stage, now, role, mine);
  $('refused').hidden = !ui.hint; $('refused').textContent = ui.hint;
}
let listed = [];
function drawList(items = listed) { listed = items; redraw($('list'), drawRows(items)); }

/* The worker's box says whose it is, all the time. The lead's never does */
const said = $('wsay');
const grow = () => { said.style.height = 'auto'; said.style.height = `${said.scrollHeight}px`; };
const tryOf = (one, stage) => work.triesOf(one, stage).at(-1);
function drawBox(one, stage, now, role, mine) {
  const last = stage && tryOf(one, stage), question = mine && questionOf(one), asks = question && question.kind === 'permission';
  const writes = Boolean(role) && Boolean(last) && ((mine && (['going', 'stopped', 'limit', 'cut'].includes(now.how) || asks)) || Boolean(drafts[workerKey(stage)]));
  $('wdock').hidden = !writes;
  if (!writes) return;
  const can = mine && !ui.down, key = workerKey(stage), talk = talkOf(one, last), queue = talk ? rules.waiting(page.entriesOf(talk.id)) : [], going = last.state === 'going' && mine && !asks;
  if (said.dataset.for !== key) { said.dataset.for = key; said.value = drafts[key] || ''; grow(); }
  $('wto').textContent = `${role} >`; $('wlabel').textContent = `Say something to the ${role}, not the lead`;
  said.placeholder = !can ? 'It can\'t be sent now' : small.matches ? 'Tell it something' : now.how === 'stopped' ? 'Tell it something, and it carries on' : `Tell the ${role} something`;
  $('wstop').hidden = !going || Boolean(ui.down); $('wsend').disabled = !can;
  if (fresher('wkeys', [key, ui.whint, role, now.how, can, going, queue.map((each) => each.id), small.matches])) redraw($('wkeys'), queue.map((each) => h('p', { class: 'loud' }, `> ${each.text} · goes ${going ? 'after what it\'s doing now' : 'when it goes on'}`)), ui.whint && h('p', { class: 'loud', role: 'status' }, ui.whint),
    ui.whint && !can && !ui.down && button('Put it in the box for the lead', () => { const to = one.task.conversation; draft(to, [drafts[to], said.value].filter(Boolean).join('\n')); draft(key, ''); said.value = ''; page.go(to); }, ''),
    !ui.whint && h('span', {}, `This goes to the ${role}. The lead and the reviewers can read it.`), !ui.whint && going && !ui.down && h('span', { class: 'end' }, 'Esc stops it'));
}
/** Whether it was sent. If not, it stays in the box. */
async function tellWorker(words) {
  const one = deskWork(), stage = stageOn(), role = stage && work.roleOf(stage), question = one && questionOf(one);
  if (!words.trim()) return true;
  if (ui.down) { ui.whint = 'It stays here. Nothing can be sent until ae is back.'; return false; }
  if (!one || !stage) return false;
  const why = work.whyNotTell(one, stage, question);
  if (why) { ui.whint = why; if (stage === work.current(one)) $('view').scrollTop = 0; return false; }
  const talk = talkOf(one, tryOf(one, stage));
  if (!talk) return false;
  try { await api.post('say', { conversation: talk.id, text: words, once: crypto.randomUUID() }); } catch (error) { ui.whint = error.message || 'It stays here. Nothing can be sent until ae is back.'; return false; }
  if (work.stands(one, stage, around(one)).how === 'stopped') await page.tell('carry_on', { task: one.task.id });
  return true;
}
function stopWorker() {
  const one = deskWork(), stage = stageOn();
  if (one && stage && !ui.down && stage === work.current(one) && tryOf(one, stage)?.state === 'going' && questionOf(one)?.kind !== 'permission') page.tell('hold', { task: one.task.id }).then((done) => { if (done) page.say('Stopped.'); });
}

export function wire() {
  $('part').addEventListener('click', () => { ui.hint = ''; $('refused').hidden = true; }, true); // why the last press was refused
  after.typed = () => { if (ui.desk?.what === 'inbox') drawList(inbox()); };
  said.oninput = () => { draft(said.dataset.for, said.value); grow(); if (ui.whint) { ui.whint = ''; page.changed(); } };
  $('wline').onsubmit = async (e) => {
    e.preventDefault();
    const words = said.value, key = said.dataset.for;
    ui.whint = '';
    if (await tellWorker(words)) { if (said.dataset.for === key && said.value === words) { said.value = ''; grow(); } if (drafts[key] === words) draft(key, ''); ui.follow = true; }
    page.changed();
  };
  said.onkeydown = (e) => { if (!e.isComposing && e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('wline').requestSubmit(); } };
  $('wstop').onclick = () => { stopWorker(); said.focus({ preventScroll: true }); };
  $('view').addEventListener('scroll', () => { const v = $('view'); ui.follow = v.scrollHeight - v.scrollTop - v.clientHeight < 60; }, { passive: true });
  $('tray').onclick = () => page.goDesk({ what: 'inbox', item: '' });
  $('deskback').onclick = () => {
    const { desk } = ui;
    if (desk.what === 'inbox') { if (small.matches && desk.item) page.goDesk({ what: 'inbox', item: '' }); else page.go(''); } else if (small.matches && desk.stage) page.goDesk({ ...desk, stage: '' }); else page.go(deskWork().task.conversation);
  };
  small.addEventListener('change', () => { forget(); if (ui.desk && deskWork()) settle(ui.desk); page.changed(true); });
  // What ae itself is doing isn't kept, so nothing tells of it.
  setInterval(() => { const one = deskWork(); if (one && !document.hidden && !ui.down && !work.over(one) && !['owner', 'running'].includes(one.next.do)) fetchWork(one.task.id).then(() => page.changed()).catch(() => {}); }, 2000);
}
export function deskKey(e) {
  const el = document.activeElement, writing = /^(TEXTAREA|SELECT|INPUT)$/.test(el.tagName) && el !== said, move = { ArrowUp: -1, ArrowDown: 1 }[e.key];
  if (e.key === 'Escape') { if (!writing) stopWorker(); return; }
  const box = el.closest?.('#list, .choices');
  if (move && box) { const all = [...box.querySelectorAll('button')]; e.preventDefault(); all[all.indexOf(el) + move]?.focus(); }
}
