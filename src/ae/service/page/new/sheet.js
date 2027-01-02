// What's on the card of each kind of question: what's read, what stands by the buttons, and what each button sends. A
// yes covers what's here, so there's no button before all of it is. What a merge or a stuck step covers comes from the
// same rules as everywhere. Text from agents and tickets only ever goes in as text.

import * as api from '../api.js';
import * as drawn from '../design-rules.js';
import { askKey, changedLines, drafts, h, homeless, opens, prose } from '../kit.js';
import { drawLooks } from '../looked.js';
import * as rules from '../rules.js';
import { likeAnAnswer, many } from '../rules.js';
import * as trying from '../trying.js';
import {
  cameOf, diffOf, firstLines, flat, halves, heldAsks, isDesign, keyOf, mergeAsks, onlyOf, pictureOf, sum, toldBy, unheardIn, weightOf,
} from '../work-rules.js';
import { covered } from './covered.js';
import * as setup from './setup.js';
import { setNamed, tryIt, wrongWith } from './design.js';
import * as says from './now-rules.js';
import { endWords } from './standing.js';

/* ---- what ae is asked for, to fill a card ---- */

const had = new Map(); // what's asked for -> what it goes by, and what was told

/** What ae tells, once it has. It's asked for again when `sig` is another, and meanwhile what was told stays. */
function told(key, sig, ask, then) {
  const one = had.get(key);
  if (one?.sig === sig) return one.told;
  const next = { sig, told: one?.told };
  had.set(key, next);
  ask().then((got) => { next.told = got; then(); }, () => { if (had.get(key) === next) had.delete(key); });
  return next.told;
}

/** The piece of work a question is about, and that question as it's on record there. Nothing until both are known. */
function workOf(w, ctx) {
  const sig = JSON.stringify([w.decision, w.about, w.options, ctx.kept.tasks.get(w.task)]);
  const got = told(`work/${w.task}`, sig, () => api.get('work', { id: w.task }), ctx.draw);
  const work = got && flat(got);
  const decision = work?.decisions.find((one) => one.id === w.decision);
  return decision ? { work, decision } : null;
}

/* ---- small parts ---- */

const fact = (mark, cls, ...words) => h('li', {}, h('span', { class: `mark ${cls}`, 'aria-hidden': 'true' }, mark), h('div', {}, words));
const facts = (...list) => h('ul', { class: 'facts' }, list);
const section = (title, ...inside) => [h('h3', {}, title), ...inside];
const code = (text) => h('code', {}, text);
const lines = (text) => h('pre', { class: 'diff' }, diffOf(text).map((one) => h('span', { class: one.k }, `${one.text || ' '}\n`)));
const tail = (said) => said.trim().split('\n').slice(-8).join('\n');

/** The files that are different, each with its changed lines. */
function files(key, list) {
  if (!list) return h('p', { class: 'muted' }, 'Looking at what changed.');
  if (list.problem) return h('p', { class: 'muted' }, list.problem);
  if (!list.files.length) return h('p', { class: 'muted' }, 'No file is different.');
  return h('ul', { class: 'files' }, list.files.map((f) => h('li', {}, opens(`${key}${f.path}`,
    h('span', {}, code(f.before ? `${f.before} > ${f.path}` : f.path), f.how === 'deleted' ? ' deleted' : f.binary ? '' : ` +${f.added} −${f.removed}`), 'Changes',
    h('div', {}, f.binary ? h('p', { class: 'muted' }, 'This isn\'t text, so its changes can\'t be shown.') : f.text ? [lines(f.text), f.cut && h('p', { class: 'muted' }, 'It goes on. The rest is too long to show here.')] : h('p', { class: 'muted' }, f.how === 'renamed' ? 'Only its name is different.' : 'Nothing in it is different.'))))),
  list.more > 0 && h('li', { class: 'muted' }, `And ${many(list.more, 'more file', 'more files')}, too many to show here.`));
}

/* ---- a box for the owner's own words ---- */

const turned = new Map(); // question and box -> whether it was opened or shut by hand

/** `choice` is what goes with the words, if anything does, and `said` is what's told of the press afterwards. */
const box = (w, id, { toggle = null, label, go, choice = null, said, suffix = '' }) => {
  const draftKey = `${askKey(keyOf({ kind: w.kind, task: w.task, id: w.decision }))}${suffix}`;
  return {
    id, toggle, label, go, draftKey,
    open: !toggle || (turned.get(`${w.decision}:${id}`) ?? Boolean(drafts[draftKey])),
    turn(open) { turned.set(`${w.decision}:${id}`, open); },
    press: (words) => ({ id, said, words, ...(choice && { choices: [choice] }) }),
  };
};

/** Whether something is written under a question and not sent. */
export const hasDraft = (w) => {
  const key = askKey(keyOf({ kind: w.kind, task: w.task, id: w.decision }));
  return Boolean(drafts[key]?.trim() || drafts[`${key}-change`]?.trim());
};

/* ---- who asks ---- */

/** The agent that a question is of: the lead, or a worker by its job. */
function asker(w, ctx) {
  const attempt = ctx.kept.attempts.get(ctx.kept.conversations.get(w.conversation)?.attempt);
  return attempt ? attempt.role || 'builder' : '';
}

/* ---- each kind ---- */

const optionPress = (w, one, more = {}) => ({ id: one.id, label: one.label, detail: one.detail, yes: w.pick.includes(one.id), choices: [one.id], said: `You chose “${one.label}”`, ...more });
/** What's recommended comes first. */
const offered = (w) => [...w.options].sort((a, b) => w.pick.includes(b.id) - w.pick.includes(a.id));

function permission(w, ctx) {
  const { about } = w, role = asker(w, ctx), who = `the ${role || 'lead'}`;
  const project = ctx.kept.projects.get(w.project), writes = about.what === 'edit';
  const worktree = role && ctx.kept.tasks.get(w.task)?.worktree;
  const elsewhere = about.what === 'run' && about.where;
  const folder = project?.folders[0] ? homeless(project.folders[0].path) : '';
  const own = `the folder ae keeps for ${project?.name || 'this project'}`;
  const where = role ? `${writes ? `It writes in ${worktree ? homeless(worktree) : 'its folder'}` : elsewhere ? 'It runs there' : `It runs in ${worktree ? homeless(worktree) : 'its folder'}`}, as you.`
    : writes ? `In the folder ae keeps for ${project?.name || 'this project'}. Nothing else changes.` : rules.sure({ ...about, where: elsewhere }, folder || own);
  const out = !writes && about.plainly && rules.outside(about);
  const spaced = (parts) => parts.flatMap((one, i) => (i ? [' ', one] : [one]));
  const small = {
    always: about.always && `Any command that starts with ${about.always}, in this project only.`,
    opens: about.opens && ['For good: all that\'s in ', code(homeless(about.opens)), ', also what\'s added later. Only this project\'s lead, and only reading. What it reads goes to the company of its AI tool. Files that usually hold sign-ins and keys, by their names, stay shut. You can take it back in the project\'s settings.'],
    no: writes && !role ? 'It stays in this conversation.' : 'It carries on without.',
  };
  return {
    title: rules.heading({ kind: 'permission', about }, who),
    body: [
      w.title && h('p', { class: 'muted' }, `For: ${w.title}`),
      about.helper && h('p', { class: 'muted' }, `${who.replace(/^t/, 'T')} started it for: `, code(about.helper)),
      !writes && about.detail && h('p', {}, `Its reason: “${about.detail}”`),
      h('pre', {}, writes ? rules.inPlace(w.question) : w.question),
      writes && about.detail && h('pre', { class: 'diff' }, changedLines(about.detail.split('\n'))),
      !writes && h('p', {}, about.plainly?.does.map((line) => [spaced(line.map((one) => one.words || code(one.name))), '. ']), out && ['Outside the project: ', spaced(out.folders.map((one) => code(homeless(one)))), '. ', out.after, ' '], where),
      !writes && about.plainly && about.may_show && h('p', {}, h('b', {}, 'A yes could show it sign-ins and keys. '), 'In ', code(homeless(about.may_show)), ' there may be files that usually hold them. ae keeps those shut when the lead reads there by itself, but can\'t for this.'),
      about.note && h('p', { class: 'muted' }, about.note),
      elsewhere && h('p', {}, h('b', {}, 'In another folder: '), code(homeless(elsewhere))),
      about.means && h('p', {}, about.means),
      writes && h('p', { class: 'muted' }, where),
    ],
    presses: offered(w).map((one) => optionPress(w, one, { label: { yes: writes ? 'Yes, write it' : 'Yes, this once' }[one.id] || one.label, detail: small[one.id] })),
  };
}

const trust = (w, ctx) => ({
  title: `May the ${asker(w, ctx) || 'lead'} read a folder?`,
  body: [
    h('pre', {}, (w.about.folders || []).map(homeless).join('\n')),
    h('p', {}, 'The lead reads what\'s in it. Files there can also tell Claude Code what to do, and what to run.'),
    h('p', { class: 'muted' }, 'Say yes if you know where everything in it came from. You\'re asked once for each folder.'),
  ],
  presses: offered(w).map((one) => optionPress(w, one)),
});

const ticked = new Map(); // question -> the ids of what's ticked

/** Which are ticked, and what turns one. `from` is what is until the owner says otherwise. */
function ticksOf(w, ctx, from) {
  if (!ticked.has(w.decision)) ticked.set(w.decision, new Set(from));
  const on = ticked.get(w.decision);
  return { on, turn: (id) => { if (!on.delete(id)) on.add(id); ctx.draw(); } };
}

function question(w, ctx) {
  const many_ = Boolean(w.many) && w.options.length > 0, replaced = w.replaces;
  const ticks = many_ && ticksOf(w, ctx, w.pick);
  const chosen = many_ ? w.options.map((one) => one.id).filter((id) => ticks.on.has(id)) : [];
  const tickRows = many_ && h('ul', { class: 'points' }, w.options.map((one) => h('li', {},
    h('label', { class: 'tick' }, h('input', { type: 'checkbox', 'data-f': `${w.decision}:tick:${one.id}`, checked: ticks.on.has(one.id), onchange: () => ticks.turn(one.id) }), h('span', {}, one.label)),
    one.detail && h('p', { class: 'muted' }, one.detail))));
  const free = !w.options.length;
  const set = w.about.designs && setNamed(ctx.kept, w.conversation, w.about.designs);
  return {
    title: w.question,
    body: [
      replaced && h('p', {}, `Now it's: ${replaced.question} ${rules.answered(replaced)}. Why change it: ${w.replaces_why}`),
      many_ && w.pick_why && h('p', { class: 'muted' }, `${w.about.reason ? 'Ticked is what\'s recommended' : 'The lead ticked its own pick'}: ${w.pick_why}`),
      tickRows,
      set && h('p', {}, h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:try`, onclick: () => tryIt(set, w.pick[0]) }, set.designs.length > 1 ? 'Try them' : 'Try it')),
    ],
    presses: many_
      ? [{ id: '+yes', label: chosen.length ? `Choose ${chosen.length === 1 ? 'this one' : `these ${chosen.length}`}` : 'Nothing is ticked', yes: true, off: !chosen.length, choices: chosen, said: `You chose ${many(chosen.length, 'of them', 'of them')}` },
        { id: '+none', label: 'None of them', choices: [], said: 'You chose “None of them”' }]
      : offered(w).map((one) => optionPress(w, one)),
    boxes: free ? [box(w, 'write', { label: 'Your answer', go: 'Answer', said: 'You answered' })]
      : !many_ && !replaced ? [box(w, 'own', { toggle: 'Something else', label: 'Your answer', go: 'Answer', said: 'You answered' })] : [],
  };
}

function plan(w, ctx) {
  const presses = offered(w).map((one) => optionPress(w, one));
  return { title: w.question, body: [covered(w, ctx)], presses: w.held ? presses.map((one) => (one.id === 'yes' ? { ...one, off: true } : one)) : presses,
    wait: w.held ? 'Can be started once agents can see the app.' : null, whole: true };
}

/** A set of changes goes by its ticks, and waits while the lead is still at it. */
function tickets(w, ctx) {
  const ticks = ticksOf(w, ctx, w.options.map((one) => one.id));
  const busy = [...ctx.kept.sessions.values()].filter((one) => one.conversation === w.conversation).at(-1)?.state === 'working';
  // Only what has a tick of its own on the card.
  const chosen = w.options.map((one) => one.id).filter((id) => ticks.on.has(id) && w.about.changes?.some((row) => row.id === id));
  const all = w.options.length, left = all - chosen.length;
  const approve = !chosen.length ? 'Nothing is ticked' : !left ? (all === 1 ? 'Approve it' : `Approve all ${all}`) : `Approve ${chosen.length}, leave ${left} out`;
  return {
    title: w.question,
    body: [covered(w, ctx, ticks), busy && h('p', { class: 'muted' }, 'They can be approved once the lead has finished.')],
    presses: [{ id: '+yes', label: approve, yes: true, off: !chosen.length || busy, choices: chosen, said: `You approved ${chosen.length} of ${all}` },
      { id: '+none', label: 'None of them', choices: [], said: 'You chose “None of them”' }],
    whole: true,
  };
}

/** The design that a yes would build from, with all that's said of it. */
function design(w, ctx, its, set) {
  const loose = its.loose.filter((one) => !one.said).length;
  // The same design can be built already for another ticket, or be asked about for one.
  const twice = set && [...ctx.kept.tasks.values()].find((one) => one.id !== w.task && one.base && one.state !== 'dropped' && drawn.isThis(one.agreed?.design, set, its.key));
  const asks = set ? drawn.asksToBuild((ctx.now?.waits || []).map((one) => ({ ...one, state: 'open' })), set, (id) => ctx.kept.design_sets.get(id)).filter((one) => one.decision !== w.decision) : [];
  return [
    asks.map((each) => h('p', {}, `You're asked about ${rules.which(each.about.agreed.design)} for ticket ${each.about.ticket} too. `, h('a', { class: 'underlined', href: `#now/${each.decision}`, 'data-f': `${w.decision}:other:${each.decision}` }, 'See that question'))),
    twice && h('p', {}, h('b', {}, `This one is ${twice.state === 'done' ? 'built' : 'being built'} already`), `, for ticket ${twice.ticket}. A yes builds it for ticket ${w.about.ticket} too.`),
    h('p', { class: 'muted' }, 'Exactly this design, with what\'s said here: ', code(w.about.code), '. If either changes, you\'re asked again.'),
    set && h('p', {}, h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:try`, onclick: () => tryIt(set, its.key) }, 'Try it on the whole screen')),
    its.loose.length > 0 && section(loose ? `Still loose: ${loose}` : 'Nothing loose any more',
      facts(its.loose.map((one) => fact(one.said ? '✓' : '?', one.said ? '' : 'unsure', h('b', {}, one.what), ' ', one.said ? `You said: "${one.said}"` : `The lead's pick: ${one.pick}`))),
      loose > 0 && h('p', { class: 'muted' }, 'Say nothing, and it goes by the lead\'s picks. To have one another way, write it below.')),
    its.look.length > 0 && section('Nobody checked', facts(its.look.map((words) => fact('?', 'unsure', words))),
      h('p', { class: 'muted' }, set?.pictures ? 'ae took pictures of this set for the designer, and can\'t tell what they made of them. Look yourself.' : 'No agent has seen this. On this laptop you look yourself.')),
    section(`The design: ${its.called}`, prose(its.line), facts(fact('+', '', h('span', { class: 'unseen' }, 'Good: '), its.good), fact('−', '', h('span', { class: 'unseen' }, 'Bad: '), its.bad))),
    its.change && section(`From version ${its.change.from}`, facts(fact('+', '', h('b', {}, 'Changed: '), its.change.changes), fact('=', '', h('b', {}, 'Stays: '), its.change.stays), its.change.unsure && fact('?', 'unsure', h('b', {}, 'Not sure: '), its.change.unsure))),
  ];
}

/** Why a yes to a design has to wait: what was written about it and not sent isn't in it. */
const unsent = (w, name) => [w.conversation, `try:${w.conversation}:${name}`].some((key) => drafts[key]?.trim() && !likeAnAnswer(drafts[key]));

function work(w, ctx) {
  const rows = says.doing(w.about), known = ctx.tools.length > 0;
  const missing = known && rows.find((row) => !ctx.tools.some((one) => one.name === row.tool && one.there));
  const last = unheardIn({ question: w.question });
  const chosen = w.about.agreed?.design, set = chosen && ctx.kept.design_sets.get(chosen.set);
  const wrong = set && wrongWith(set, chosen.key), waiting = chosen && unsent(w, chosen.name);
  const its = (id) => w.options.find((one) => one.id === id);
  const presses = [], yes = its('yes');
  const cant = wrong ? 'It doesn\'t open, so it can\'t be built' : missing ? `Choose who ${missing.role === 'builder' ? 'builds' : 'reviews'} first` : '';
  if (yes) presses.push(optionPress(w, yes, cant ? { label: cant, detail: '', off: true, yes: true } : { off: Boolean(waiting), yes: true }));
  if (its('no')) presses.push(optionPress(w, its('no')));
  return {
    title: w.question,
    body: [last && h('p', {}, last), chosen && design(w, ctx, chosen, set), covered(w, ctx)],
    covers: chosen && [code(w.about.code), chosen.look.length > 0 && h('span', { class: 'bad' }, ` · Nobody checked: ${chosen.look.join(' ')}`)],
    note: waiting && !cant && 'What you wrote in the message box isn\'t in it yet. Send it or clear it first.',
    presses: known ? presses : [],
    boxes: !known ? [] : [
      its('change') && box(w, 'change', { toggle: its('change').label, label: 'What should be changed', go: 'Send it to the lead', choice: 'change', said: 'You sent it back to the lead', suffix: '-change' }),
      // A design's yes is for exactly what's on the card, so nothing can be added to it.
      !chosen && !cant && yes && box(w, 'add', { toggle: 'Approve it, and add something', label: 'What everyone who works on it should know', go: 'Approve it, with this', choice: 'yes', said: 'You approved it, and added something' }),
    ].filter(Boolean),
    wait: !known && 'Looking it up.',
    whole: true,
  };
}

function folder(w) {
  return {
    title: w.question,
    body: [h('pre', {}, says.fileNames(w.about).join('\n'))],
    presses: offered(w).map((one) => optionPress(w, one)),
  };
}

/** Work that can't go on. */
function held(w, ctx) {
  const found = workOf(w, ctx);
  if (!found) return { title: w.about.why ? `Stuck: ${w.about.why}` : w.question, body: [], presses: [], wait: 'Looking it up.' };
  const its = heldAsks(found.decision, found.work, ctx.tools);
  return {
    title: its.head,
    body: [
      w.title && h('p', { class: 'muted' }, `For: ${w.title}`),
      its.exact && !its.broken.length && h('pre', {}, its.exact),
      its.text && prose(its.text),
      its.broken.length > 0 && [facts(its.broken.slice(0, 20).map((name) => fact('✗', 'bad', name))), opens(`broken${w.decision}`, its.broken.length > 20 ? `And ${its.broken.length - 20} more` : 'What they said', 'Show', h('pre', {}, its.exact))],
      its.note && h('p', { class: 'muted' }, its.note),
    ],
    // Ending the work can't be taken back, so it's asked a second time.
    presses: its.options.map((one) => optionPress(w, one, one.id === 'drop' ? { twice: (isDesign(found.work) && one.detail) || endWords(found.work.task) } : {})),
    boxes: its.own ? [box(w, 'tell', { toggle: its.own.name, label: its.own.label, go: its.own.go, choice: its.own.id, said: its.own.id === 'again' ? 'You told it something' : 'You answered' })] : [],
    whole: true,
  };
}

/* ---- the merge ---- */

const shots = new Map(); // task and picture -> its address, '' if it's gone, null while it's fetched
const showing = new Map(); // question -> which picture, and for what difference

function pictureAt(task, name, then) {
  const id = `${task} ${name}`;
  if (!shots.has(id)) {
    shots.set(id, null);
    api.get('picture', { task, name }).then(({ url }) => { shots.set(id, url); then(); }, () => shots.delete(id));
  }
  return shots.get(id);
}

/** The finished screen beside the chosen design if there is one, each to try. Until they ask, ae's last picture. */
function screen(w, ctx, its) {
  const { pictures, design } = its, chosen = showing.get(w.decision);
  // A difference that has no picture of its own isn't shown with another one's.
  const at = chosen?.what && !chosen.picture ? null : pictures.find((each) => each.picture === chosen?.picture) || pictures.at(-1);
  const url = at && pictureAt(w.task, at.picture, ctx.draw);
  const described = (each) => `${each.width}×${each.height} of ${each.path}, for the ${each.by}${each.current ? '' : ', before the last change'}`;
  const built = `${w.decision}built`, other = `${w.decision}chosen`;
  const open = () => { for (const side of design ? ['built', 'chosen'] : ['built']) trying.start(`${w.decision}${side}`, { task: w.task, side, sha: w.about.sha, ...(at && { name: at.picture }) }, ctx.draw); };
  // A phone (`away`) has ae's picture. The screen itself is tried on the Mac.
  return [
    h('h3', {}, design ? 'The finished screen, beside what you chose' : 'What ae pictured for the agents'),
    chosen?.what && h('p', {}, h('b', {}, chosen.what), !chosen.picture ? ' No picture shows this one, so ae doesn\'t know how to get to it. Both open at their start.' : ''),
    h('figure', {}, h('figcaption', {}, h('b', {}, 'As it was built. ')), trying.view(built, 'The finished screen', ctx.draw), !trying.running(built) && (at
      ? [h('p', { class: 'muted' }, `ae's picture: ${described(at)}`), url ? h('img', { src: url, alt: `The screen at ${described(at)}` }) : h('p', { class: 'muted' }, url === '' ? 'ae doesn\'t have this picture any more.' : 'Getting the picture.')]
      : h('p', { class: 'muted' }, 'No picture to show.'))),
    design && h('figure', {}, h('figcaption', {}, h('b', {}, 'What you chose. '), rules.which(design)), trying.view(other, rules.which(design), ctx.draw) || h('p', { class: 'muted' }, ctx.away ? 'To try both side by side, open this on your Mac.' : 'It runs when you ask for it.')),
    !ctx.away && h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:try`, onclick: open }, design ? 'Try both side by side' : 'Try it'),
    pictures.length > 1 && h('p', {}, pictures.map((each, i) => [h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:shot${i}`, 'aria-pressed': String(each === at), onclick: () => { trying.close(built, ctx.draw); showing.set(w.decision, { picture: each.picture }); ctx.draw(); } }, `${i + 1}. ${described(each)}`), ' '])),
    !ctx.away && h('p', { class: 'muted' }, 'Both run shut off from the internet and from your files, with made-up data. You see what they draw, and it follows your clicks, keys and scrolling. ae can\'t tell what the agents made of it.'),
  ];
}

const finding = (one, key) => (f) => {
  const [head, rest] = halves(f.text), came = cameOf(one, f), [word] = weightOf(f.weight);
  const why = opens(`${key}${f.id}`, code(f.place), 'Why it matters', h('div', {}, rest && h('p', { class: 'muted' }, rest), f.fix && h('p', { class: 'muted' }, `What the reviewer would do: ${f.fix}`)));
  const said = [came.head && h('b', {}, `${came.head}. `), came.text, why];
  return { f, word, head, said };
};

/** What the reviews found. Now draws it with the design system's list, and says how (`ctx.found`). */
const findingsList = (ctx, list) => (ctx.found ? ctx.found(list) : h('ul', { class: 'points' }, list.map(({ word, head, said }) => h('li', {}, h('b', {}, `${word}: ${head}`), ' ', said))));

/** What several said about the same thing is one point. Their own words can be opened. */
const nobodyChecked = (it, key) => fact('?', 'unsure', !it.said ? [it.head && h('b', {}, `${it.head} `), it.text, it.by && h('span', { class: 'muted' }, ` ${it.by.includes(' and ') ? 'Say' : 'Says'} ${it.by}.`)]
  : opens(key, h('span', {}, h('b', {}, `${it.head} `), it.text), it.said.length === 1 ? 'One said so' : `${it.said.length} said so`, h('ul', {}, it.said.map((one) => h('li', {}, h('b', {}, `${[one.by.replace(/^t/, 'T'), one.at].filter(Boolean).join(', ')}: `), `"${one.text}"`)))));

function merge(w, ctx) {
  const found = workOf(w, ctx);
  const title = `Merge "${w.title}"?`;
  if (!found) return { title, body: [], presses: [], wait: 'Looking it up.', whole: true };
  const { work: one, decision } = found, { about } = decision;
  const its = mergeAsks(decision, one), { agreed } = one.task;
  const changed = (since) => {
    const got = told(`files/${w.task}/${about.sha}/${since || ''}`, about.sha, () => api.get('files', { task: w.task, ...(since && { since }) }), ctx.draw);
    return onlyOf(got, about.sha);
  };
  const all = changed(), since = its.changedSince ? changed(its.changedSince) : null;
  const approval = one.decisions.filter((each) => each.kind === 'work').at(-1), added = approval?.words.trim();
  const what = firstLines(agreed.what), results = one.findings;
  const fixed = results.filter((f) => f.state === 'fixed'), left = results.filter((f) => f.state !== 'fixed' && f.weight !== 'note'), notes = results.filter((f) => f.state !== 'fixed' && f.weight === 'note');
  const came = [fixed.length && `${fixed.length} fixed`, left.length && `${left.length} left as ${left.length === 1 ? 'it is' : 'they are'}: ${left.map((f) => halves(f.text)[0].replace(/\.$/, '').replace(/^[A-Z](?=[a-z ])/, (c) => c.toLowerCase())).join(', ')}`, notes.length && `${notes.length} too small to have fixed`].filter(Boolean).join(', ');
  const reviews = one.stages.filter((stage) => stage.plan.shows.includes('review') && stage.state === 'done').length;
  const differ = (list) => facts(list.map((it, i) => fact('-', '', it.head && h('b', {}, `${it.head} `), it.text, h('span', { class: 'muted' }, ` ${it.by.includes(' and ') ? 'Say' : 'Says'} ${it.by}. `),
    h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:show${i}`, onclick: () => {
      const picture = pictureOf(its.pictures, it)?.picture || '';
      showing.set(w.decision, { picture, what: it.head || it.text });
      if (!ctx.away) for (const side of ['built', 'chosen']) trying.start(`${w.decision}${side}`, { task: w.task, side, sha: about.sha, ...(picture && { name: picture }) }, ctx.draw);
      ctx.draw();
    } }, 'Show it'))));
  const [yes, no] = [its.yes, its.plain && its.no];
  const offered_ = its.plain ? [yes, no, ...its.options.filter((each) => !['no', 'round', yes.id].includes(each.id))] : its.options;
  const detail = (id) => its.options.find((each) => each.id === id)?.detail || '';
  return {
    title: its.plain || about.fits ? `Merge "${one.task.title}", as it is in commit ${its.sha}?` : `"${one.task.title}" can't be merged as it is`,
    body: [
      its.secret.length > 0 && facts(its.secret.map((it) => fact('!', 'bad', h('b', {}, `${it.names.slice(0, 20).join(', ')}${it.names.length > 20 ? ` and ${it.names.length - 20} more` : ''}. `), it.text))),
      h('pre', {}, `${its.sha}  into  ${agreed.into}`),
      its.broken && h('p', { class: 'bad' }, h('b', {}, its.broken)),
      its.unheard && its.unheard.split('\n').map((line) => h('p', {}, line)),
      its.since && section(its.head, h('p', {}, its.since), its.answered && [h('p', { class: 'muted' }, 'The builder says:'), prose(its.answered)], since?.files.length > 0 && opens(`${w.decision}since`, sum(since), 'Show', files(`${w.decision}since`, since))),
      (its.pictures.length > 0 || its.design) && screen(w, ctx, its),
      its.look.length > 0 && section(its.current ? 'An agent looked at it on a screen' : 'No agent has seen this',
        h('p', { class: 'muted' }, its.current ? 'You don\'t have to look first. ae took pictures there. If you want to look too:' : `${its.blind || 'On this laptop you look yourself.'} Look at these before you merge:`),
        drawLooks(`built/${w.task}`, its.look, ctx.draw)),
      its.design && section('Different from what you chose', its.differs.length ? differ(its.differs) : h('p', {}, its.differed.length ? 'The last reviewer names nothing.' : 'Nothing, as far as the agents say.'),
        its.differed.length > 0 && [h('p', { class: 'muted' }, 'Said before the last review, so it may have been put right since:'), differ(its.differed)],
        h('p', { class: 'muted' }, its.current ? 'This is what the agents say. ae can\'t tell how closely they compared, so there may be more. ' : 'The agents compared the code of both. Nobody has seen them side by side, so there may be more. ',
          ctx.kept.design_sets.get(its.design.set) && h('button', { type: 'button', class: 'underlined', 'data-f': `${w.decision}:see`, onclick: () => tryIt(ctx.kept.design_sets.get(its.design.set), its.design.key) }, `See ${rules.which(its.design)}`))),
      section('What changes', prose(what.text), what.more && opens(`${w.decision}what`, h('span', { class: 'muted' }, 'It goes on.'), 'Show all of it', prose(agreed.what)),
        added && h('p', {}, `You added: "${added}"`), h('p', { class: 'muted' }, approval && rules.onYour(approval) ? `Started ${rules.onYour(approval)}` : 'As you approved it.'),
        opens(`${w.decision}files`, 'What\'s different in it', all && !all.problem ? sum(all) : 'Show', files(`${w.decision}each`, all))),
      section('Nobody checked', facts(its.nobody.map((it, i) => nobodyChecked(it, `nobody${i}${w.decision}`))),
        its.nobody.some((it) => it.said) && h('p', { class: 'muted' }, toldBy(its.nobody))),
      its.says.length > 0 && section('What the agents say they looked at on a screen', facts(its.says.map((it) => fact('-', '', h('b', {}, `${it.by}: `), it.text)))),
      section(its.works ? `ae checked, for ${its.sha}` : 'ae checked nothing about how it works', facts(its.checked.map((c) => {
        const words = [c.code ? code(c.text) : c.text, c.words && `: ${c.words}`];
        return fact(c.mark, c.mark === '!' ? 'bad' : c.mark === '?' ? 'unsure' : '', c.out ? opens(`${w.decision}${c.text}`, h('span', {}, words), 'What it said', h('pre', {}, c.out)) : words);
      }))),
      section(reviews ? `The ${reviews === 1 ? 'review' : `${reviews} reviews`} found ${results.length ? many(results.length, 'thing') : 'nothing to fix'}` : 'There was no review',
        results.length > 0 && opens(`${w.decision}found`, `${came}.`, 'Show each', findingsList(ctx, results.map(finding(one, w.decision)))),
        its.leftOut && h('p', { class: 'muted' }, its.leftOut)),
      h('p', { class: 'muted' }, `A yes is for ${its.sha} only. If it changes, you're asked again.`),
    ],
    // Right by the buttons: the commit, and what nobody checked.
    covers: [code(its.sha), its.nobody.length > 0 && h('span', { class: 'bad' }, ` · Nobody checked: ${its.nobody.map((it) => it.head || it.text).join(' ')}`)],
    presses: offered_.map((each) => ({ id: each.id, label: each.name || each.label, detail: each.detail || detail(each.id), yes: each.id === 'yes', choices: [each.id], said: `You chose “${each.name || each.label}”` })),
    boxes: its.first ? [box(w, 'first', { toggle: its.first.name, label: its.first.label, go: its.first.go, choice: its.first.id, said: 'You asked for something else first' })] : [],
    whole: true,
  };
}

/* ---- switching building on, and the try of its commands ---- */

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list.at(-1)}` : list[0]);
const command = (words, text) => h('div', {}, h('p', { class: 'muted' }, words), h('pre', {}, text));

/** How a copy is got ready and checked, and what it means where that's little. */
const howDone = (about) => [about.setup && command('Gets a fresh copy ready:', about.setup), about.checks && command('Checks it:', about.checks), facts(
  !about.checks && fact('?', 'unsure', h('b', {}, 'It has no checks. '), 'Only the reviewers can see that something broke, and ae can\'t. You\'re told so again before each merge.'),
  about.leaves_out && fact('?', 'unsure', h('b', {}, 'The checks leave something out. '), about.leaves_out, h('span', { class: 'muted' }, ' It stands under "Nobody checked" before each merge.')),
  about.lands === 'laptop' ? fact('-', '', h('b', {}, 'It stays on this laptop. '), `Work goes into ${about.into} here, and ae pushes nothing.`)
    : fact('-', '', h('b', {}, 'It goes to GitHub. '), `ae pushes each piece of work as you, and opens a pull request for ${about.into}.`))];

function holds(building, tools) {
  const free = tools.filter((one) => one.there && one.not_held);
  return section('What holds an agent, and what doesn\'t', facts(
    fact('-', '', free.length ? `Each works in a folder of its own. ae can't hold ${names(free.map((one) => one.label))} in there on this laptop: it's told to stay, and nothing stops it.` : 'Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.'),
    building.not_held && fact('!', 'unsure', building.not_held),
    fact('!', 'unsure', 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.'),
    fact('?', 'unsure', h('b', {}, 'Nobody has finished an independent check of this. '), 'If there\'s something sensitive in this project or on this laptop, that\'s yours to weigh.')));
}

function around({ secrets = [], terminal = [] }) {
  return [secrets.length > 0 && fact('-', '', `Your ${names(secrets.length > 6 ? [...secrets.slice(0, 5), `${secrets.length - 5} more`] : secrets)} ${secrets.length > 1 ? 'files never get' : 'file never gets'} into an agent's folder. So what needs ${secrets.length > 1 ? 'them' : 'it'} can't run there.`),
    terminal.length > 0 && fact('!', 'unsure', h('b', {}, `${names(terminal.map((one) => one.name))} may still be open in a terminal. `), 'This page can\'t see what they do, and both could change the same thing. Let them finish or close them: type ', code('ae'), ' in a terminal to go there. Their folders and branches stay as they are.')].filter(Boolean);
}

/** Checks that didn't pass when ae tried them: they can be tried again, or used as they are. */
function unpassed(w) {
  const how = w.failed;
  return {
    title: `Nothing new can begin in ${w.about.repo} yet`,
    body: [h('p', {}, `ae tried that once, before anything was changed, and it didn't pass. ${how.why || ''}`), how.said?.trim() && h('pre', {}, tail(how.said)),
      h('p', { class: 'muted' }, 'Nothing new is begun until this is settled. The lead knows, and can find out why.'), howDone(w.about)],
    presses: [{ id: 'again', label: 'Try it again', run: () => api.post('retry', { decision: w.decision, part: 'try' }) },
      { id: 'anyway', label: 'Use it as it is', detail: 'Work can fail on this too.', run: () => api.post('anyway', { decision: w.decision }) }],
    whole: true,
  };
}

/** The one question of a project's set-up, with how its app is started. */
function settingUp(w) {
  const { about } = w, changes = Boolean(about.was);
  return {
    title: w.question,
    body: [
      h('p', {}, changes ? ['The app no longer starts with ', code(about.was.page_command), '. Agents can\'t see it until this is settled.'] : 'So agents can check their screens, they run the app in a shut container with no internet.'),
      changes && setup.changed(about),
      setup.found(about),
      h('p', {}, h('b', {}, 'Recommended: yes'), about.found_in ? `: found in ${about.found_in}. ` : ': ', 'ae tries it at once and shows you a picture. ', h('span', { class: 'muted' }, 'You\'re asked once.')),
    ],
    presses: offered(w).map((one) => optionPress(w, one)),
    boxes: [{ id: 'change', toggle: 'Change something first', label: 'What should be different?', go: 'Send to the lead', draftKey: `setup-${w.decision}`,
      open: turned.get(`${w.decision}:change`) ?? Boolean(drafts[`setup-${w.decision}`]), turn: (open) => turned.set(`${w.decision}:change`, open),
      press: (words) => ({ id: 'change', said: 'You wrote to the lead', run: () => api.post('say', { conversation: w.conversation, text: words, once: crypto.randomUUID() }) }) }],
    whole: true,
  };
}

function switching(w, ctx) {
  if (w.failed) return unpassed(w);
  const { about } = w, on = w.options.some((one) => one.label === 'Yes, from now on');
  if (about.page_command && !on) return settingUp(w);
  const building = told(`building/${w.project}`, JSON.stringify([w.decision, about]), () => api.get('building', { project: w.project }), ctx.draw);
  const begun = [...ctx.kept.tasks.values()].filter((one) => one.project === w.project && one.base && !['done', 'dropped'].includes(one.state)).map((one) => one.agreed?.lands);
  const waits = about.lands === 'laptop' && begun.includes('github');
  const more = building ? around(building) : [];
  return {
    title: w.question,
    body: building ? [
      h('p', {}, on ? 'It\'s for what\'s proposed from now on. Work that has begun keeps what you approved.' : 'Agents then build here what you approve, a few at once over all your projects. It\'s merged by itself once its reviews are done, nothing that must be fixed is open and the checks pass. Otherwise you\'re asked.'),
      section('How it\'s done here', howDone(about)),
      !on && holds(building, ctx.tools),
      more.length > 0 && section('In this project now', facts(more)),
      h('p', {}, about.setup || about.checks ? 'After a yes, ae tries this once in a folder of its own. Nothing new is begun before it has passed.' : 'There\'s nothing to try first.',
        !on && begun.length > 0 && ' Work that had begun here goes on at once, as you approved it. If you had said yes to a merge, that happens too.', waits && ' What you agreed for GitHub waits, until the lead proposes it again for this laptop.'),
      h('p', { class: 'muted' }, on ? 'Or tell the lead what should be different.' : 'It\'s for this project only, and you can switch it off again. Or tell the lead what should be different.'),
    ] : [],
    presses: building ? offered(w).map((one) => optionPress(w, one)) : [],
    wait: !building && 'Looking it up.',
    whole: true,
  };
}

/** A kind that has no shape of its own, such as a step that can be skipped. */
const plain = (w) => ({ title: w.question, body: [], presses: offered(w).map((one) => optionPress(w, one)) });

/** Too long to stand under a chat's talk: there it's read beside it. */
export const isLong = (w) => ['merge', 'work', 'switch'].includes(w.kind);

const KINDS = { permission, trust, question, plan, tickets, work, folder, held, merge, switch: switching };

/** `title` heads it, `body` is what's read, `covers` stands right by the buttons, `presses` are the buttons and `boxes`
 *  take words. With `wait`, there's nothing to press yet. `whole` says that it's long. */
export function sheet(w, ctx) {
  return { boxes: [], covers: null, note: null, wait: null, whole: false, ...(KINDS[w.kind] || plain)(w, ctx) };
}
