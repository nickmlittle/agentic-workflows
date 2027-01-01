// What the page makes of one piece of work. Like `rules.js`, it touches nothing outside itself.
//
// `work` here is what `GET work` tells, with what's on record beside what comes next. ✓ is only for
// what ae saw itself. What an agent says is shown as that, and what nobody looked at has a ?.

import { fromDesign, helperOf, items, many, oneLine, onYour, which } from './rules.js';

const AE_STOPPED = 'ae stopped'; // likewise, when it was stopped as it should: if it was killed, the try is `lost`
export const STOPPED_BY_YOU = 'You stopped it.'; // as the engine says it, see `ae.service.work`
export const ABOUT_WORK = ['work', 'skip', 'merge', 'held', 'folder'];
const YES = ['yes', 'unreviewed'];

export const flat = ({ work, ...rest }) => ({ ...work, ...rest });
export const short = (sha) => (sha || '').slice(0, 7);
const first = (text) => text.charAt(0).toUpperCase() + text.slice(1);
const small = (text) => text.charAt(0).toLowerCase() + text.slice(1);
const end = (text) => (/[.!?]$/.test(text.trim()) ? text.trim() : `${text.trim()}.`);
const NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six'];
const NTH = ['', 'First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth'];

/** Which question it is for the owner. The one about starting work stays the same one when only who does it changes. */
export const keyOf = (decision) => (decision.kind === 'work' ? `work-${decision.task}` : decision.id);

/* ---- its stages ---- */
export function nameOf(name) {
  const [, kind, number] = /^(review|look|fixes|repair|changes) (\d+)$/.exec(name) || [];
  if (kind === 'review') return `${NTH[number] || `${number}th`} review`;
  if (kind === 'look') return 'One more look';
  if (kind === 'repair') return number > 1 ? `${NTH[number] || `${number}th`} repair` : 'Repair';
  return { fixes: 'Fixes after it', changes: 'What you wanted' }[kind] || (name === 'done' ? 'Merge' : first(name));
}
/** Whether it only makes designs to try. Nothing is built in it, so it has no yes, no tests and no merge. */
export const isDesign = (work) => work.stages.every((one) => one.plan.role === 'designer');
export const makes = ({ task: { agreed: { count, change } } }) => (change && count === 1 ? `A designer makes version ${change.version}` : `A designer makes ${change ? `version ${change.version}, with ` : ''}${count === 1 ? 'one' : NUMBERS[count]} to try`);
export const over = (work) => ['done', 'dropped'].includes(work.task.state);
export const isOver = (stage) => ['done', 'skipped'].includes(stage.state);
/** The stage it's at. Once all are over, the last. */
export const current = (work) => work.stages.find((one) => !isOver(one)) || work.stages.at(-1);
export const roleOf = (stage) => (stage.plan.role === 'ae' ? '' : stage.plan.role);
const reviews = (stage) => stage.plan.shows.includes('review');
const answers = (stage) => stage.plan.shows.includes('answered');
export const triesOf = (work, stage) => work.attempts.filter((one) => one.stage === stage.id);
const seen = (work, kind, attempt) => work.evidence.findLast((one) => one.kind === kind && (!attempt || one.attempt === attempt.id));
/** What ae saw in the last try at a stage. */
const sawIn = (work, stage, kind) => work.evidence.findLast((one) => one.kind === kind && one.stage === stage.id);
const NOW = { build: 'Building', fix: 'Fixing', design: 'Designing' };
/** What it waits for besides the owner, in ae's words. Its tests can wait by themselves, while someone is at work. */
export const waitsIn = ({ task: { turn } }, tests) => (turn && (turn.for === 'tests') === tests ? turn.words.replace(/^It waits/, 'Waits').replace(/\.$/, '') : '');
/** Only ae's tests are going: whoever was at this stage is done. */
export const onlyTests = (work) => Boolean(work.checking || waitsIn(work, true)) && work.attempts.at(-1)?.state !== 'going';
export const nowDoing = (work, stage) => (onlyTests(work) ? 'Testing' : stage.plan.role === 'ae' ? (saidYes(work) || byItself(work) ? 'Merging' : 'Getting ready to merge') : NOW[stage.name] || (/^(fixes|changes) /.test(stage.name) ? 'Fixing' : stage.name.startsWith('repair') ? 'Repairing' : nameOf(stage.name)));
/** The second review, if ae left it out: the first found nothing to fix, and what was agreed says that this is enough then. */
const leftOut = (work) => work.stages.find((one) => one.name === 'second review' && one.state === 'skipped' && !one.skipped_by);
export const reviewBefore = (work, stage) => work.stages.slice(0, work.stages.indexOf(stage)).findLast((one) => reviews(one) && one !== leftOut(work));
/** Whether this is the second review, and it isn't known yet if it comes: that's so until the first is over. */
export function onlyIfNeeded(work, stage) {
  const { level, sensitive } = work.task.agreed; // the ticket's level, or the lead's word for work agreed before there was one
  if (stage.name !== 'second review' || (!level && sensitive !== false)) return false;
  if (level === 'everyday') return stage.state !== 'skipped';
  if (level && work.evidence.some((one) => one.kind === 'review' && one.data.findings?.some((found) => found.harm))) return false;
  return work.stages.indexOf(current(work)) < work.stages.findIndex((one) => one.name === 'fix');
}
/** Why it might not come, in a few words. */
export const secondIf = ({ task: { agreed: { level } } }) => (level === 'everyday' ? 'Not for everyday work' : level ? `Only if the first review finds a way to ${HARM}` : 'Only if there\'s something to fix');
const said = (merge) => merge?.state === 'answered' && YES.includes(merge.choices?.[0]) && !merge.words.trim();
const lastMerge = (work) => work.decisions.findLast((one) => one.kind === 'merge');
export const saidYes = (work) => said(lastMerge(work));

/** Whether it goes or went into main without the owner's yes to that commit, as all of it was fine. It's kept with the merge itself. */
export const byItself = (work) => Boolean(work.attempts.at(-1)?.role === 'ae' && work.attempts.at(-1).said?.by_itself);

/** What the checks gave, in a few words. They count by how they ended: what they printed could say anything. */
export function gave(ran) {
  if (ran.data.cut) return 'stopped halfway'; // when ae was
  const found = (ran.data.said || '').split('\n').findLast((line) => /\b\d+ (tests? )?(passed|failed)\b/.test(line));
  const words = found?.match(/\b\d+ (?:tests? )?(?:passed|failed)\b(?:, \d+ \w+)*/)?.[0] || '';
  const bad = /\b(?!0 failed)\d+ (?:tests? )?failed\b/.test(words);
  return words && bad !== Boolean(ran.passed) ? words.replace(/, 0 failed\b/, '') : ran.passed ? 'passed' : 'failed';
}
export const commandOf = (work) => work.task.agreed.checks;
/** They can run once the stage is over, while a reviewer reads. So they're found by the commit. */
const sawFor = (work, sha) => work.evidence.findLast((one) => one.kind === 'checks' && one.sha === sha);
const NOT_YET = 'ae hasn\'t finished the checks on it yet';

/** What was found in a stage, or for a fix what it had to do something about. */
export function findingsOf(work, stage) {
  if (reviews(stage)) {
    const last = triesOf(work, stage).at(-1), told = work.findings.filter((one) => one.stage === stage.id);
    // While the tests still run, what it found is only in its report. ae puts it on record after them.
    return told.length || isOver(stage) || last?.state !== 'finished' ? told : (last.said?.findings || []).map((one, i) => ({ fix: '', came: '', ...one, id: `${last.id}-${i}`, stage: stage.id, state: 'open', settled_by: null }));
  }
  const from = answers(stage) && reviewBefore(work, stage);
  return from ? work.findings.filter((one) => one.stage === from.id) : [];
}
function cameOfIt(work, stage) {
  if (isDesign(work)) return `${first(NUMBERS[work.task.agreed.count])} to try, in the talk`;
  if (stage.plan.role === 'ae') return ({ yes: 'Merged and tidied up', '': 'Merged. Tidying up', kept: 'Merged. You kept its folder' }[work.task.tidied] || 'Merged. One thing isn\'t tidied up').replace('Merged', byItself(work) ? 'Merged by itself' : 'Merged') + (toLookAt(work).length ? '. Look at it yourself' : '');
  const list = findingsOf(work, stage);
  if (reviews(stage)) return list.length ? `Found ${many(list.length, 'thing')}. ${list.filter((one) => one.weight === 'must fix').length} must be fixed` : 'Found nothing to fix';
  const count = (state) => list.filter((one) => one.state === state).length;
  const did = answers(stage) ? [count('fixed') && `${count('fixed')} fixed`, count('left') && `${count('left')} left`].filter(Boolean).join(', ') : stage.plan.shows.includes('fits') ? 'Repaired' : '';
  const ran = sawFor(work, stage.sha);
  return [did, !commandOf(work) ? 'ae checked nothing: there are no checks' : ran ? `ae ran the checks: ${gave(ran)}` : NOT_YET].filter(Boolean).join('. ');
}
export function waitsFor(work, stage) {
  if (stage.plan.role === 'ae') return work.task.agreed.asks_merge ? 'Asks you before it merges' : 'Merges by itself if all is fine';
  if (onlyIfNeeded(work, stage)) return secondIf(work);
  if (answers(stage)) return 'Only if there\'s something to fix';
  const before = work.stages[work.stages.indexOf(stage) - 1];
  return before ? `After ${small(nameOf(before.name))}` : 'Hasn\'t begun';
}
const skipped = (work, stage) => (stage.skipped_by ? 'You said that it can be' : answers(stage) && !(work.task.agreed.level && leftOut(work)) && reviewBefore(work, stage) ? `The ${small(nameOf(reviewBefore(work, stage).name))} found nothing that has to be fixed${sawFor(work, reviewBefore(work, stage).sha)?.passed ? ', and the tests passed' : ''}` : (stage.why || '').replace(/\.$/, ''));

/** How a stage is, and that in a few words. `question` is what's open about the work, `down` whether ae isn't running,
 *  `turn` the title of the work that goes first, and `until` when a limit is over. */
export function stands(work, stage, { question, down, until } = {}) {
  if (stage.state === 'skipped') return { how: 'skipped', words: `Skipped. ${skipped(work, stage)}` };
  if (stage.state === 'done') return { how: roleOf(stage) === 'builder' && !(commandOf(work) && sawFor(work, stage.sha)?.passed) ? 'unsure' : 'done', words: cameOfIt(work, stage) };
  if (stage !== current(work)) return { how: 'waiting', words: waitsFor(work, stage) };
  if (work.task.state === 'dropped') return { how: 'ended', words: 'You ended the work here' };
  if (down) return { how: 'cut', words: 'Stopped, as ae isn\'t running' };
  if (work.switch === null && !isDesign(work)) return { how: 'off', words: 'Stands still, as work is off in this project' };
  if (work.next?.do === 'trying') return { how: 'turn', words: 'Waits until the project\'s checks have passed once' };
  if (work.next?.do === 'flow') return { how: 'turn', words: work.next.why.replace(/^It waits/, 'Waits').replace(/\.$/, '') };
  if (question && !quiet(question, work)) return { how: 'asks', words: headOf(question, work) };
  if (work.review?.waits && reviews(stage)) return { how: 'limit', words: `${work.review.step[0].toUpperCase()}${work.review.step.slice(1)}` };
  const why = question?.kind === 'held' ? whyHeld(question, work) : work.task.held === STOPPED_BY_YOU ? 'stopped' : '';
  if (why === 'stopped') return { how: why, words: 'Stopped' };
  if (why === 'limit') return { how: why, words: until ? `Waits until ${until}` : 'Waits for the usage limit' };
  if (why === 'refused') return { how: why, words: 'You said no. Nothing was merged' };
  if (waitsIn(work, false)) return { how: 'turn', words: waitsIn(work, false) };
  return { how: 'going', words: 'Going on now' };
}
export const MARKS = { waiting: ['#', ''], done: ['✓', 'ok'], unsure: ['?', 'unsure'], skipped: ['-', ''], failed: ['✗', 'bad'], halfway: ['■', ''], asks: ['●', 'you'], stopped: ['■', 'ok'], ended: ['■', ''], off: ['■', ''], cut: ['■', 'ok'], limit: ['■', 'ok'], refused: ['-', ''], turn: ['#', ''], going: ['', ''] };

/** The tries whose checks failed when ae ran them. During a review that says nothing of the reviewer. */
export const failures = (work, stage) => (reviews(stage) ? [] : triesOf(work, stage)).map((one) => ({ ran: seen(work, 'checks', one), attempt: one })).filter(({ ran }) => ran && !ran.passed && !ran.data.cut).map(({ ran, attempt }) => ({ id: ran.id, number: attempt.number, words: gave(ran), out: ran.data.said || ran.data.why || '' }));

/** What ae saw itself of a stage: [mark, words]. Its tests have a step of their own. */
export function checked(work, stage) {
  const last = triesOf(work, stage).at(-1), list = [], add = (mark, text, more = {}) => list.push({ mark, text, ...more });
  if (!last) return list;
  const there = seen(work, 'look', last), done = stage.state === 'done';
  if (reviews(stage)) {
    if (last.sessions?.length && last.how !== 'not new') add('✓', 'This reviewer had no part in the work before');
    add('✓', `It was given exactly ${short(last.sha)}`);
    const left = there?.data.why && work.evidence.some((one) => one.kind === 'checks' && one.sha === last.sha && one.data.left === there.data.why), same = there?.sha === last.sha && (there.passed || left);
    if (there) add(same ? '✓' : '!', same ? 'It changed nothing' : 'The work changed during the review');
    if (same && left) add('!', oneLine(`The tests left something behind. ${there.data.why}`));
    return list;
  }
  if (roleOf(stage) === 'designer') {
    if (there?.passed && done) add('✓', 'It wrote its drawings and nothing else'), add('✓', `They're in commit ${short(there.sha)}, on a branch of their own`);
    if (there && !there.passed) add('!', oneLine(there.data.why || 'What it made can\'t be shown.'));
    return list;
  }
  const from = triesOf(work, stage)[0].sha;
  if (there) add(there.sha === from ? '-' : '✓', there.sha === from ? 'It committed nothing new' : 'It made changes, all on a branch of its own');
  if (there && !there.passed) add('!', oneLine(there.data.why || 'Not everything is committed.'));
  if (there?.passed && done) add('✓', `Everything is in commit ${short(stage.sha)}`);
  return list;
}
/** What the owner should look at now that it's merged, as they weren't asked before it. An agent can say that it looked, but ae can't tell. */
export const toLookAt = (work) => { const its = work.task.agreed.design; return its && work.task.state === 'done' && byItself(work) ? its.look : []; };
/** Whether an agent says that it saw it on a screen. */
export const isClaimed = (work) => work.stages.some((one) => one.version === work.task.version && reportOf(work, one).seen?.trim());
/** What the agents say differs from the design: from the last review on, and with `earlier` what was said before that. As `workflow.differs`. */
export function differsIn(work, earlier = false) {
  const all = work.stages.filter((one) => one.version === work.task.version), last = all.findLastIndex(reviews);
  const said = (from) => from.flatMap((stage) => (reportOf(work, stage).differs || []).map((text) => ({ stage: stage.name, text }))), now = said(all.slice(Math.max(last, 0)));
  return together(work, earlier ? said(all.slice(0, Math.max(last, 0))).filter((one) => !now.some((each) => each.text === one.text)) : now, false);
}
/** The same for the last stage, once it was approved. */
export function landed(work) {
  const stage = work.stages.at(-1), merged = sawIn(work, stage, 'merged'), list = [], add = (mark, text, words = '') => list.push({ mark, text, words });
  if (!merged?.passed) return list;
  const { data } = merged, { task } = work;
  if (byItself(work)) add('-', 'You weren\'t asked', 'all of it was fine, so ae merged it by itself');
  else if (work.decisions.some((one) => one.kind === 'merge' && one.about.sha === merged.sha && YES.includes(one.choices?.[0]))) add('✓', `${short(merged.sha)} is the commit you approved`);
  else add('-', `${short(merged.sha)} was in ${task.agreed.into} already`, 'ae didn\'t merge it');
  if (sawFor(work, merged.sha)?.passed) add('✓', `It had passed all the tests${counts(sawFor(work, merged.sha)) ? `: ${counts(sawFor(work, merged.sha)).all}` : ''}`);
  add('✓', `Merged into ${task.agreed.into}`, [data.commit && data.commit !== merged.sha && `as ${short(data.commit)}`, data.pull && `pull request ${data.pull}`].filter(Boolean).join(', '));
  const { red = [] } = work.attempts.at(-1)?.said || {};
  if (byItself(work) && red.length) add('!', `${and(red)} had failed on ${task.agreed.into}`, 'it never runs for a pull request, so it stopped nothing');
  if (data.also) add('!', oneLine(data.also));
  for (const line of data.looked || []) add(line.startsWith('- Not checked') ? '?' : '-', oneLine(line.slice(2)));
  if (task.ticket_is === 'done') add('✓', `Ticket ${task.ticket} is done`); else if (task.tidied) add('!', `Ticket ${task.ticket} isn't marked as done yet`, 'ae tries again');
  if (task.tidied === 'yes') { add('✓', 'Its folder is removed'); add('✓', 'Its branch is removed', `all of it is in ${task.agreed.into}`); }
  else if (task.tidied === 'kept') add('-', 'Its folder is still there', 'you chose to keep it');
  else if (task.tidied) add('!', 'Its folder and its branch are still there');
  return list;
}

/** Everything in a stage's conversations in order, with what ae saw between two tries. */
export function log(work, stage, entriesOf, decisions, down = false) {
  const tries = triesOf(work, stage), role = roleOf(stage), list = [];
  tries.forEach((one, i) => {
    const entries = entriesOf(one), next = tries[i + 1], tell = (id, text, bad = false) => list.push({ id: `${one.id}-${id}`, k: 'said', text, bad, at: Date.parse(one.ended || one.began) });
    const drawn = items(entries, decisions, one.state === 'going' && !down && !waitsIn(work, false)).flatMap(withoutRefused), NOTES = { interrupted: 'You stopped it, and everything it had started. Its files are kept.', 'ae stopped': 'Cut off when ae stopped.', limit: 'Cut off by the usage limit. Its files are kept.' };
    let cut = false;
    for (const it of drawn) {
      if (it.k !== 'note') { list.push(it.id === 'thinking' ? { ...it, id: `thinking-${one.id}` } : it); continue; }
      if (it.how === 'interrupted' && one.state === 'stopped' && one.why !== STOPPED_BY_YOU) continue; // ae did, and says why below
      cut ||= it.how === 'ae stopped';
      list.push({ id: it.id, k: 'said', at: it.at, bad: !['interrupted', 'limit'].includes(it.how), text: NOTES[it.how] || it.text || 'It stopped before it was done.' });
    }
    const ran = seen(work, 'checks', one), there = seen(work, 'look', one);
    if (one.state === 'lost' || one.state === 'stopped' && one.why === AE_STOPPED) {
      if (!cut) tell('cut', 'Cut off when ae stopped.', true);
      if (there) tell('looked', `ae looked first. ${there.passed ? (there.sha === one.sha ? 'Nothing was changed yet.' : `Its changes are in commit ${short(there.sha)}.`) : end(there.data.why || 'Not everything is committed')} The ${role} goes on from there, and nothing is done twice.`);
    } else if (one.how === 'limit') { if (!drawn.some((it) => it.how === 'limit')) tell('limit', NOTES.limit); }
    else if (one.why && one.why !== STOPPED_BY_YOU && one.how !== 'lost') tell('why', one.why, one.state === 'failed');
    // Beside a review they have a step of their own, and it isn't the reviewer who failed.
    if (ran && !ran.passed && !reviews(stage)) tell('checks', `ae ran the tests itself: ${gave(ran)}.${next || !isOver(stage) && one !== tries.at(-1) ? ` It went back to the ${role}.` : ''}`, true);
    if (next && next.tool !== one.tool) tell('other', `${TOOL[next.tool] || next.tool} took over, as you chose. It has the files as they are.`);
    else if (next && one.state === 'stopped' && one.why === STOPPED_BY_YOU) tell('on', 'It carries on from there.');
  });
  return list;
}
const TOOL = { claude: 'Claude Code', codex: 'Codex' };


/* What ae refuses an agent, in ae's own words as `sessions/claude.py` and `sessions/never.py` say them, and why, for the
   owner. A test fails if there's one that isn't here. */
export const REFUSED = {
  'You can\'t do that here, and nobody can allow it.': 'Its AI tool asked before it did this, and ae never says yes to that by itself.',
  'You can\'t do that yourself.': 'No agent may do that, such as merging or pushing.',
  'You can\'t change that file.': 'This work may not change that file.',
  'You can\'t run that as it is, as Claude Code\'s auto mode isn\'t on here.': 'Claude Code\'s own auto mode isn\'t on here, such as for this model or as a company turned it off. So ae goes by how a command is written, and asks you about the rest.',
  'You can\'t read that.': 'That\'s shut for whoever works on this.',
  'A helper can only work here, without `isolation`.': 'A helper may only work in the same folder.',
  'You only read. One plain command that looks is fine, such as `git diff`.': 'A reviewer only looks.',
  'You run nothing here. To read, search and write files, use your tools for that.': 'A designer only draws. It runs nothing on this laptop.',
  'The owner\'s add-ons aren\'t for you.': 'Your add-ons aren\'t for whoever works on this.',
};
/** Why ae refused a step, with the AI tool's own reason if that's there, or nothing if it didn't. */
export function refusal(step) {
  const why = step.state === 'failed' && step.out.length < 1000 && Object.entries(REFUSED).find(([words]) => step.out.includes(words))?.[1];
  const its = why && /Claude Code asked because: (.+)/.exec(step.out)?.[1];
  return its ? `${why} It said: “${its}”.` : why || '';
}
/** Takes what was refused out of a line of actions. Nothing is wrong and nobody has to do anything about it, so it gets a
 *  quiet line of its own, with what the agent did instead. */
function withoutRefused(it, i, list) {
  if (it.k !== 'act' || !it.steps.some(refusal)) return [it];
  const parts = [], after = list[i + 1];
  let rest = null;
  it.steps.forEach((step, n) => {
    const why = refusal(step);
    if (!why) { if (!rest) parts.push(rest = { ...it, id: n ? `${it.id}-${n}` : it.id, steps: [], secs: 0, live: false }); rest.steps.push(step); return; }
    rest = null;
    const next = it.steps[n + 1], at = next?.at ?? (after?.k === 'lead' ? after.at : 0);
    parts.push({ id: `${it.id}-no${n}`, k: 'no', at: step.at, what: step.what, about: step.about, why, on: Boolean(next || after?.k === 'lead'), instead: next ? { what: next.what, about: next.about } : null, lost: at ? Math.max(1, Math.round((at - step.at) / 1000)) : 0 });
  });
  if (it.live) { if (!rest) parts.push(rest = { ...it, id: `${it.id}-${it.steps.length}`, steps: [], secs: 0 }); rest.live = true; }
  return parts;
}

/* ---- the line of steps: each stage, and each of ae's own runs of all the tests ---- */
const secsOf = (from, to) => Math.max(0, (Date.parse(to) - Date.parse(from)) / 1000);
/** "42 s", "2 min 50 s". */
export const long = (secs) => { const s = Math.max(0, Math.round(secs)), m = Math.floor(s / 60); return !m ? `${s} s` : s % 60 ? `${m} min ${s % 60} s` : `${m} min`; };
/** "2:50". */
const tight = (secs) => `${Math.floor(secs / 60)}:${String(Math.floor(secs) % 60).padStart(2, '0')}`;
/** "42 s", "3 min", "2 hours". */
export const about = (some) => { const secs = Math.max(1, some), mins = Math.round(secs / 60); return secs < 59.5 ? `${Math.round(secs)} s` : mins < 90 ? `${mins} min` : `${Math.round(mins / 60)} hours`; };

/** How many passed and failed, if they said so at the end. Null if they didn't. */
export function counts(ran) {
  const words = gave(ran), count = (what) => Number(new RegExp(`\\b(\\d+) (?:tests? )?${what}\\b`).exec(words)?.[1] || 0);
  return /\d/.test(words) ? { passed: count('passed'), failed: count('failed'), all: count('passed') + count('failed') } : null;
}
/** Which tests failed, by the lines that common tools write for each. Empty if there are none like that. */
export function brokenIn(ran) {
  const names = (ran.data.said || '').split('\n').map((line) => /^\s*(?:[✗✖×]|not ok \d+(?: -)?|FAILED)\s+(\S.*?)\s*$/.exec(line)?.[1]).filter(Boolean);
  return [...new Set(names)];
}
/** "4,433". */
const number = (n) => n.toLocaleString('en-GB');
const plus = (work, now) => ((now - work.asked) || 0) / 1000;
/** How far ae's run of the tests is: by the count that ae made of what they print, by what the last run took, or only the
 *  time so far. It's never a guess, and `by` says which of these it is. `now` is when that's asked, by the clock that `asked` is from. */
export function far(work, now = work.asked) {
  const { checking: { count, seconds }, last_checks: last } = work, gone = seconds + plus(work, now);
  if (count) return { part: count.all ? count.n / count.all : 0, short: `${number(count.n)} of ${count.about ? '~' : ''}${number(count.all)}`, long: `${count.n < count.all ? 'At least ' : ''}${number(count.n)} of ${count.about ? 'about ' : ''}${number(count.all)} tests have run, in ${long(gone)}.`, by: `Counted from what the tests print.${count.about ? ' How many there are is from the last run.' : ''}` };
  if (!last) return { part: null, short: `${tight(gone)} so far`, long: `${long(gone)} so far.`, by: 'They don\'t say how many have run, and ae hasn\'t seen them pass here before. So nobody knows how long they take.' };
  if (gone > last.seconds) return { part: 1, short: `${tight(gone)}, slow`, long: `${long(gone)} so far, which is longer than the last run.`, by: `That took ${long(last.seconds)}. It goes by time, as they don't say how many have run.` };
  return { part: gone / last.seconds, short: `${tight(gone)} of ~${tight(last.seconds)}`, long: `${long(gone)} so far.`, by: `The last run took ${long(last.seconds)}. It goes by time, as they don't say how many have run.` };
}

/** Tests that an agent runs itself, by what's in its conversation: since when, or 0 if there are none now. How far they are can't be known. */
export function ownTests(attempt, entries) {
  const one = attempt?.state === 'going' && entries.findLast((each) => each.kind === 'activity' && each.state === 'going' && each.data.tests);
  return one ? Date.parse(one.made) : 0;
}

/* ---- the merge, step by step. Each goes by what ae kept of it as it went, so it's the same after ae was started again ---- */
const HOW = { going: 'going', finished: 'done', failed: 'failed' }; // all else was cut off
const merges = (stage) => stage.plan.role === 'ae';
/** Whether ae merges it, gets it ready for that or tidies up. No change says how far that is, so it has to be asked. */
export const landingNow = (work) => (work.task.state === 'done' ? !work.task.tidied : work.task.state === 'going' && merges(current(work)) && !['owner', 'flow'].includes(work.next.do));
/** The steps: [{ id, name, how, words, secs, short }]. `secs` is how long it took, or has taken when that was asked. */
export function landingOf(work, { down = false } = {}) {
  const { task, landing } = work, stage = work.stages.at(-1);
  if (!landing || !merges(stage)) return [];
  const last = work.attempts.findLast((one) => one.role === 'ae' && one.stage === stage.id), merged = task.state === 'done';
  // Once ae brings in what's new on main after a try, or looks for that, it's at the next one, and what the last one did says nothing about it.
  const again = last?.ended && landing.parts.some((one) => one.began >= last.ended && (['setup', 'main'].includes(one.kind) || one.kind === 'fetch' && one.how === 'going'));
  const attempt = !merged && (last?.how === 'main moved on' || again) ? null : last, going = attempt?.state === 'going', { github } = landing, list = [];
  const find = (kinds, some = landing.parts) => some.findLast((one) => kinds.includes(one.kind)), mine = attempt ? landing.parts.filter((one) => one.began >= attempt.began) : [];
  const how = (part) => (!part ? 'waiting' : part.how === 'going' && down ? 'halfway' : HOW[part.how] || 'halfway');
  const add = (id, name, state, part, more = {}) => list.push({ id, name, how: state, secs: part && ['going', 'done'].includes(state) ? Math.max(0, part.seconds || 0) : null, words: '', short: name, ...more });
  const { into } = task.agreed, onGithub = task.agreed.lands === 'github', merge = find(['merge'], mine);

  const main = !attempt && find(['fetch', 'setup', 'main']), brought = work.evidence.some((one) => one.kind === 'main' && one.passed);
  add('main', `Bring in what's new on ${into}`, attempt || merged ? 'done' : ['going', 'failed'].includes(main?.how) ? how(main) : 'waiting', attempt || merged ? null : main, { words: attempt || merged ? brought ? `all of ${into} is in it` : `nothing new on ${into}` : '', short: `bringing in ${into}` });
  for (const one of work.stages) if (/^look /.test(one.name) && one.state !== 'skipped') add(one.name, 'One more look by a reviewer', isOver(one) ? 'done' : one.began ? 'going' : 'waiting', null);
  const checks = find(['github'], mine), looks = landing.parts.filter((one) => one.kind === 'look at main'), late = (one) => checks && one.began > checks.began, look = looks.findLast((one) => !late(one)), more = looks.findLast(late);
  if (look || onGithub && !attempt) add('look at main', `Look whether ${into} is fine on GitHub`, how(look), look, { short: `looking at ${into}` });
  if (!attempt && !merged && lastMerge(work)?.state === 'open') { add('yes', 'Ask you', 'waiting', null); return list; } // it can't go by itself
  const pull = find(['pull request'], mine), push = find(['push'], mine);
  if (onGithub && (!merged || pull || checks || merge)) { // or someone merged it by hand
    add('pull request', 'Open the pull request', checks || merge ? 'done' : pull ? how(pull) : how(push) === 'done' ? going ? 'going' : 'waiting' : how(push), checks || merge ? null : pull || push, { short: 'opening it on GitHub' });
    const count = github?.all && how(checks) === 'going' ? `${github.passed} of ${github.all}` : '';
    add('github', 'Wait for GitHub\'s checks', merge ? 'done' : how(checks), checks, { words: count && `${count} fine`, short: count ? `GitHub: ${count}` : 'GitHub\'s checks' });
    if (more) add('look again', `Look at ${into} once more`, how(more), more, { short: `looking at ${into}` });
  }
  const begun = !onGithub || how(checks) === 'done';
  add('merge', `Merge it into ${into}`, merged ? 'done' : merge ? how(merge) : going && begun && !down && more?.how !== 'going' ? 'going' : 'waiting', merge, { short: 'merging' });
  const tidy = merged && find(['tidy']);
  add('tidy', 'Tidy up', !merged ? 'waiting' : task.tidied === 'yes' ? 'done' : task.tidied === 'kept' ? 'skipped' : task.tidied ? 'failed' : down ? 'halfway' : 'going', tidy || null, { short: 'tidying up' });
  return list;
}
/** How long a step of the merge took, or has taken by now. Empty if that isn't known. */
export const lasted = (work, step, now = work.asked) => (step.secs === null ? '' : step.how === 'going' ? `for ${long(step.secs + plus(work, now))}` : step.secs >= 1 ? long(step.secs) : '');

const builds = (stage) => stage.plan.role === 'builder';
const stageOf = (work, id) => work.stages.find((one) => one.id === id);
/** In which stage somebody was at work when ae ran them. */
const whileAt = (work, ran) => work.attempts.find((one) => one.id === ran.attempt)?.stage || ran.stage;
/** ae's runs of the tests, by what they were run on: what a builder made, or that with what's new on main. They're found
 *  by the commit, as they can run while a reviewer reads it. */
function testsOf(work) {
  if (!commandOf(work)) return [];
  const { stages } = work, now = current(work), mains = [];
  const built = stages.filter(builds).map((after) => ({ id: `tests after ${after.name}`, after, runs: [], now: false }));
  // Work that was there already is tested as it came, while the first reviewer reads it.
  const came = stages[0].name !== 'build' && work.task.agreed.branch ? { id: 'tests as it came', came: true, after: null, runs: [], now: false, besideNext: stages[0] } : null;
  // One that was skipped halfway may have made something too.
  const whose = ({ stage, sha, at, made }) => {
    const from = stages.findIndex((one) => one.id === at), its = built.findLast((one) => (one.after.state !== 'skipped' || triesOf(work, one.after).length) && stages.indexOf(one.after) <= from);
    if (its && !(stageOf(work, stage)?.plan.role === 'ae' && its.after.sha !== sha)) return its;
    if (!its && came && (stageOf(work, stage)?.plan.role !== 'ae' || sha === work.task.agreed.branch.sha)) return came;
    let main = mains.find((one) => one.sha === sha);
    if (!main) mains.push(main = { id: `tests with main ${mains.length + 1}`, after: null, sha, before: stages.find((one, i) => one.state !== 'skipped' && (i > from || !one.began || Date.parse(one.began) >= Date.parse(made))) || stages.at(-1), runs: [], now: false });
    return main;
  };
  for (const ran of work.evidence) if (ran.kind === 'checks' && stageOf(work, whileAt(work, ran))) whose({ stage: ran.stage, sha: ran.sha, at: whileAt(work, ran), made: ran.made }).runs.push(ran); // not from before what was agreed changed
  if (work.checking || waitsIn(work, true)) {
    const last = work.attempts.at(-1), at = stageOf(work, last?.stage)?.id || now.id, there = work.evidence.findLast((one) => one.kind === 'look' || one.kind === 'main' && one.passed);
    Object.assign(whose({ stage: now.id, sha: there?.sha, at }), { now: true, at, on: there?.sha });
  }
  return [...(came ? [came] : []), ...built, ...mains];
}
function testsStep(work, its, down) {
  const { after, runs, came } = its, last = runs.at(-1), step = { id: its.id, came, kind: 'tests', name: 'Tests', after, runs, last, fails: runs.filter((one) => !one.passed && !one.data.cut).length, why: '', sha: its.on || last?.sha || '' };
  if (its.now) return { ...step, how: down ? 'cut' : work.checking ? 'going' : 'turn', why: work.checking ? '' : waitsIn(work, true) };
  if (last && !(after?.state === 'done' && after.sha !== last.sha)) return { ...step, how: last.passed ? 'done' : last.data.cut ? 'halfway' : 'failed' };
  const before = after && work.stages.slice(0, work.stages.indexOf(after)).findLast((one) => builds(one) && one.state === 'done');
  const known = after?.state === 'done' && sawFor(work, after.sha), passed = before && sawFor(work, before.sha)?.passed;
  if (after?.state === 'skipped' || known?.passed && before?.sha === after.sha) return { ...step, how: 'skipped', why: passed ? `Nothing is different since the tests passed on ${short(before.sha)}, so ae doesn't run them again.` : 'Nothing was built here, so there\'s nothing new to run them on.' };
  if (known) return { ...step, last: known, sha: known.sha, how: known.passed ? 'done' : 'failed' };
  return { ...step, how: 'waiting' };
}
/** The line: a list of columns, each with what goes on at the same time. `more` is as for `stands`. */
export function stepsOf(work, more = {}) {
  const { stages } = work, all = testsOf(work), columns = [];
  for (const stage of stages) {
    for (const main of all.filter((one) => one.before === stage)) columns.push([testsStep(work, main, more.down)]);
    const its = all.find((one) => one.after === stage), read = stages[stages.indexOf(stage) + 1], last = its?.runs.at(-1);
    const besideNext = its && reviews(read) && read.state !== 'skipped' && (its.now ? its.at === read.id : !last || whileAt(work, last) === read.id);
    const mine = all.find((one) => one.besideNext === stage), step = { id: stage.name, kind: stage.plan.role === 'ae' ? 'merge' : 'agent', name: nameOf(stage.name), stage, how: howStage(work, stage, more, all) };
    columns.push([step, ...(mine ? [testsStep(work, mine, more.down)] : [])]);
    if (besideNext) its.besideNext = read; else if (its) columns.push([testsStep(work, its, more.down)]);
  }
  return columns;
}
function howStage(work, stage, more, all) {
  if (stage.state === 'done') return builds(stage) && !commandOf(work) ? 'unsure' : 'done'; // whether it works is at the tests
  const { how } = stands(work, stage, more), last = triesOf(work, stage).at(-1);
  // Whoever was at it is done, and only the tests aren't.
  if (how === 'going' && all.some((one) => one.now)) return stage.plan.role === 'ae' || !last ? 'waiting' : last.state !== 'going' ? 'done' : how;
  return how;
}
/** Whether ae runs the tests while someone reads, or is about to. No change says how far they are, so it has to be asked. */
export const testsBeside = (work) => Boolean(work.checking) || stepsOf(work).some((one) => one.length > 1 && one[0].how === 'going' && one[1].how === 'waiting');
/** The step that the work is at. With a review and the tests at once it's the review: somebody can be talked to there,
 *  and what it found stays on screen until both are over. */
export function stepNow(work, columns) {
  const all = columns.flat(), others = all.filter((one) => one.kind !== 'tests'), going = all.find((one) => one.kind === 'tests' && ['going', 'cut', 'turn'].includes(one.how));
  if (work.task.state === 'done') return all.at(-1);
  return others.find((one) => ['asks', 'stopped', 'refused', 'ended', 'limit', 'turn'].includes(one.how)) || others.find((one) => ['going', 'cut'].includes(one.how))
    || (going && (besideOf(columns, going) || going)) || all.findLast((one) => one.how !== 'waiting') || all[0];
}
export const besideOf = (columns, step) => columns.find((one) => one.some((each) => each.id === step.id))?.find((each) => each.id !== step.id);
/** What a step is called where it stands by itself. */
export const called = (step) => (step.kind !== 'tests' ? step.name : step.after ? `Tests, after ${theStage(step.after)}` : step.came ? 'Tests, as it came' : 'Tests, with what\'s new on main');
const theStage = (stage) => (stage.name === 'final fixes' ? 'the final fixes' : /^fixes /.test(stage.name) ? 'those fixes' : /^changes /.test(stage.name) ? 'what you wanted' : `the ${small(nameOf(stage.name))}`);
/** How long whoever did a stage was at it, without the time in between. */
export const spent = (work, stage) => triesOf(work, stage).reduce((sum, one) => sum + (one.ended && one.state !== 'going' ? secsOf(one.began, one.ended) : 0), 0);

/** Whether whoever fixes what this review found is done, and only the tests aren't. */
const handedIn = (work, stage) => { const now = current(work); return onlyTests(work) && answers(now) && reviewBefore(work, now) === stage; };
const REVIEWER = { claude: 'Claude', codex: 'Codex' };
/** The few words under a step's name: [words, how]. `at` is now. */
export function under(work, step, { at = Date.now(), until, clock = () => '', tests = 0 } = {}) {
  const { how, stage } = step, fixed = { asks: ['Needs you', 'you'], stopped: ['Stopped'], cut: ['Stopped'], ended: ['Ended here'], refused: ['You said no'], limit: [until ? `Until ${until}` : 'Waits'], turn: ['Waits its turn'] }[how];
  if (work.review && stage === current(work) && ['limit', 'going'].includes(how)) return [work.review.step];
  if (fixed) return fixed;
  if (how === 'skipped') return [stage?.skipped_by ? 'skipped' : 'not needed'];
  if (how === 'waiting') return [step.kind === 'merge' ? (work.task.agreed.asks_merge ? 'asks you' : 'by itself') : stage && (answers(stage) || onlyIfNeeded(work, stage)) ? 'if needed' : ''];
  if (step.kind === 'tests') return how === 'going' ? [far(work, work.asked === undefined ? undefined : at).short] : how === 'failed' ? [`${counts(step.last)?.failed ? `${counts(step.last).failed} failed` : 'failed'}${step.fails > 1 ? `, ${step.fails} times` : ''}`, 'bad'] : [gave(step.last)];
  if (step.kind === 'merge') return [how === 'done' ? clock(Date.parse(work.task.ended || stage.ended)) : landingOf(work).find((one) => one.how === 'going')?.short || (saidYes(work) ? 'going on' : 'getting ready')];
  const tries = triesOf(work, stage), again = tries.length > 1 ? `, try ${tries.length}` : '';
  if (how === 'going' && tests) return [`tests, ${tight(Math.max(0, at - tests) / 1000)}`];
  const ticked = how === 'going' && answers(stage) ? toFix(work, stage) : [], done = ticked.filter((one) => tickOf(work, one)).length;
  if (done) return [`says ${done} of ${ticked.length} done`];
  if (how === 'going') return [tries.length ? `${about(Math.max(0, at - Date.parse(tries.at(-1).began)) / 1000)}${again}` : 'starting'];
  const by = reviews(stage) && how === 'done' ? stage.plan.by : null, moved = by && ['limit', 'asked'].includes(by.why) && by.of !== stage.plan.tool;
  if (moved || by?.waited && !findingsOf(work, stage).some((one) => one.weight !== 'note')) return [`by ${REVIEWER[stage.plan.tool]}${moved ? `, not ${REVIEWER[by.of]}` : ''}`];
  if (reviews(stage)) { const found = findingsOf(work, stage).filter((one) => one.weight !== 'note'); return [!found.length ? 'nothing to fix' : found.some((one) => !cameOf(work, one).over) && !handedIn(work, stage) ? `${found.length} to fix` : `found ${found.length}`]; }
  return [`${about(spent(work, stage))}${again}`];
}

/** What failed in ae's tests, for the builder who puts it right. */
export function gotBroken(work, stage) {
  if (!builds(stage)) return null;
  const all = stepsOf(work).flat(), own = all.find((one) => one.after === stage), before = all.slice(0, all.findIndex((one) => one.stage === stage)).findLast((one) => one.runs?.length)?.last;
  return own?.runs.findLast((one) => !one.passed && whileAt(work, one) === stage.id) || (before && !before.passed ? before : null);
}
/** Whether ae's tests have passed since that run. */
const passedSince = (work, ran) => work.evidence.slice(work.evidence.findIndex((one) => one.id === ran.id) + 1).some((one) => one.kind === 'checks' && one.passed);
/** Whether what failed before this builder is put right. */
export const mended = (work, stage) => { const ran = gotBroken(work, stage); return Boolean(ran) && passedSince(work, ran); };

/* How serious something is. The word is always there, so that nobody needs the colour */
const WEIGHTS = { 'must fix': ['Must fix', 'must'], 'should fix': ['Should fix', 'should'], note: ['Observation', ''] };
export const weightOf = (weight) => WEIGHTS[weight] || [weight, ''];
export const toFix = (work, stage) => findingsOf(work, stage).filter((one) => one.weight !== 'note');
/** What the builder said of a finding while it's still at the fix. It's only its word: nothing is settled by it. */
export function tickOf(work, finding) {
  const { ticked } = finding, by = ticked && finding.state === 'open' && work.attempts.find((one) => one.id === ticked.attempt);
  return by && by.stage === current(work)?.id ? ticked : null;
}
/** What came of a finding: whether it's `over`, and that in words. That something was fixed is what the builder says. */
export function cameOf(work, finding) {
  const by = work.attempts.find((one) => one.id === finding.settled_by), its = by && stageOf(work, by.stage);
  if (finding.state === 'fixed') {
    const ran = its && stepsOf(work).flat().find((one) => one.after === its);
    if (ran?.how === 'failed' && !passedSince(work, ran.last)) return { over: false, head: '', text: 'The builder said that it\'s fixed, but a test still fails.' };
    const read = readSince(work, finding);
    return { over: true, head: 'Fixed', text: [finding.came, read && `The ${read} has read it since.`].filter(Boolean).join(' ') };
  }
  if (finding.state === 'left') return { over: true, head: 'Left as it is', text: finding.came };
  const tick = tickOf(work, finding);
  if (tick) return { over: false, head: '', text: `The builder says that ${tick.state === 'fixed' ? 'it\'s fixed' : 'it leaves this as it is'}. ${tick.came}`.trim() };
  const now = current(work), at = answers(now) && !isOver(now) && triesOf(work, now).length && reviewBefore(work, now)?.id === finding.stage;
  return { over: false, head: '', text: finding.weight === 'note' ? 'Too small to have it fixed.' : at ? (triesOf(work, now).at(-1).state === 'finished' ? 'The builder is done. What came of it is shown after the tests.' : 'The builder is at it now.') : 'Nothing has been done about it yet.' };
}
/** "1 must fix, 2 should fix and 1 observation". */
export function sumOf(list) {
  const count = (weight) => list.filter((one) => one.weight === weight).length;
  return and([count('must fix') && `${count('must fix')} must fix`, count('should fix') && `${count('should fix')} should fix`, count('note') && many(count('note'), 'observation')].filter(Boolean));
}
export const and = (list) => (list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list.at(-1)}`);

/* ---- what the owner is asked ---- */

/** Why it's held, as far as the page tells it apart. */
export function whyHeld(decision, work, tools = []) {
  const { why } = decision.about, stage = current(work), last = triesOf(work, stage).at(-1), merge = lastMerge(work);
  if (why === STOPPED_BY_YOU) return 'stopped';
  if (last?.how === 'limit' && !work.task.held) return 'limit';
  if (merge?.state === 'answered' && merge.choices?.[0] === 'no' && why.startsWith('You said')) return 'refused';
  if (last?.how === 'signed out') return 'signed out';
  if (roleOf(stage) && tools.some((one) => one.name === stage.plan.tool && !one.there)) return 'missing';
  if (last?.how === 'unfinished') return 'unfinished';
  return /^It failed \d/.test(why) ? 'failed' : 'other';
}
/** Whether it only waits, and asks nothing that the owner doesn't know already. It's shown at its stage, and isn't counted. */
export const quiet = (decision, work) => decision.kind === 'folder' || decision.kind === 'held' && Boolean(work) && ['stopped', 'limit', 'refused'].includes(whyHeld(decision, work));

/** Who asks. A worker's question comes in its own conversation. */
export const whoAsks = (decision, attempt) => (attempt ? `the ${attempt.role}` : ['merge', 'held', 'skip', 'folder'].includes(decision.kind) ? 'ae' : 'the lead');

/** The branch that's taken up, if the work is there already. */
export const takesUp = ({ agreed, workflow }) => (agreed?.branch && workflow?.[0].name !== 'build' ? agreed.branch : null);
const MOVED = /^The branch .+ has changed: /; // since they approved it, as `workflow.why_not_take` says it
const commitsOf = ({ name, sha, commits }) => `${name}, as it is in commit ${short(sha)}, with its ${many(commits, 'commit')}`;

/** The question in one line. */
export function headOf(decision, work, tools) {
  const { kind, about } = decision;
  if (kind === 'work') return fromDesign(decision) ? `Build ${which(fromDesign(decision))} of "${fromDesign(decision).name}"?` : takesUp(about) ? `Take up the branch ${takesUp(about).name} for "${about.title}"?` : `Build "${about.title}"?`;
  if (kind === 'merge') return about.fits ? `Merge "${work?.task.title ?? ''}"?` : `"${work?.task.title ?? ''}" can't be merged as it is`;
  if (kind === 'folder') return 'Its folder is still there';
  if (kind === 'held' && work) return heldHead(decision, work, tools);
  if (kind === 'permission') return `May ${helperOf(decision, whoAsks(decision, work && work.attempts.find((one) => work.worker_conversations?.some((talk) => talk.id === decision.conversation && talk.attempt === one.id))))} ${{ run: 'run this', edit: 'write this file', web: 'look at this address', read: 'read this' }[about.what] || 'do this'}?`;
  return decision.question;
}
function heldHead(decision, work, tools) {
  const stage = current(work), name = isDesign(work) ? 'designer' : small(nameOf(stage.name)), tool = TOOL[stage.plan.tool], why = whyHeld(decision, work, tools), times = NUMBERS[Number(/^It failed (\d+)/.exec(decision.about.why)?.[1])] || 'several';
  if (isDesign(work) && !['signed out', 'missing'].includes(why)) return 'The designer couldn\'t finish';
  if (MOVED.test(decision.about.why)) return `The branch for "${work.task.title}" has changed. What now?`;
  return {
    'signed out': `${tool} is signed out, so the ${name} can't ${triesOf(work, stage).length > 1 ? 'go on' : 'start'}`, missing: `${tool} isn't on this laptop, so the ${name} can't start`,
    failed: failures(work, stage).length ? `The tests failed ${times} times. What now?` : `The ${name} failed ${times} times. What now?`,
    unfinished: `The ${roleOf(stage)} says that it isn't finished. What now?`,
  }[why] || (roleOf(stage) ? `The ${name} can't go on. What now?` : `"${work.task.title}" can't go on. What now?`);
}

/** The question when it can't go on: the head, what's exact, why, and the choices as the engine offers them. */
export function heldAsks(decision, work, tools = []) {
  if (isDesign(work)) return designHeld(decision, work, tools);
  const stage = current(work), role = roleOf(stage), why = whyHeld(decision, work, tools), bad = failures(work, stage), about = decision.about.why;
  const builder = work.stages.find((one) => roleOf(one) === 'builder')?.plan.tool, tool = tools.find((one) => one.name === stage.plan.tool);
  // The press is the yes to it, so all that the engine says it changes is there.
  const other = ({ id, detail }) => { const name = id.slice(4), all = (words) => [detail, words].filter(Boolean).join(' '); return role === 'reviewer' ? [`Have ${TOOL[name] || name} do this review`, all(`It hasn't seen the work.${name === builder ? ' But it\'s the same kind of AI as the builder, so it may miss the same things.' : ''}`)] : [`Have ${TOOL[name] || name} go on with it`, all('It starts from the files as they are now.')]; };
  const said = {
    again: why === 'signed out' ? ['I\'ve signed in. Check again'] : why === 'missing' ? ['It\'s there now. Check again'] : ['failed', 'unfinished'].includes(why) ? ['Let it try once more'] : null,
    drop: ['Stop here', 'Nothing is merged. Its files are kept.'],
  };
  const order = { failed: ['use', 'again', 'drop'] }[why] || ['again', 'use', 'drop'], at = (id) => { const i = order.indexOf(id.split(' ')[0]); return i < 0 ? order.length : i; };
  const options = decision.options.filter((one) => one.id !== 'skip').map((one) => { const [label, detail] = (one.id.startsWith('use ') ? other(one) : said[one.id]) || [one.label, one.detail]; return { id: one.id, label, detail: one.id === 'again' && one.detail?.startsWith(MERGES) ? MERGES : detail || '' }; });
  options.sort((a, b) => at(a.id) - at(b.id));
  const sign = { claude: 'claude', codex: 'codex' }[stage.plan.tool], before = work.stages.slice(0, work.stages.indexOf(stage)).findLast((one) => one.state === 'done');
  return {
    why, options, head: heldHead(decision, work, tools), exact: why === 'failed' && bad.length ? bad.at(-1).out : '', broken: why === 'failed' && bad.length ? brokenIn({ data: { said: bad.at(-1).out } }) : [],
    text: why === 'signed out' ? `Type \`${sign}\` in a terminal and sign in there. ae never sees your password.` : why === 'missing' ? tool.install : why === 'failed' && bad.length ? (role === 'builder' ? 'The builder said each time that it was done. ae\'s own run says it isn\'t.' : 'ae ran them itself.') : about,
    note: ['signed out', 'missing'].includes(why) ? `${before ? `The ${small(nameOf(before.name))} is finished${roleOf(before) === 'builder' && sawFor(work, before.sha)?.passed ? ' and checked' : ''}. ` : ''}Nothing is lost while it waits.` : '',
    own: role && !MOVED.test(about) && decision.options.some((one) => one.id === 'again') && ['failed', 'unfinished', 'other'].includes(why) ? { id: 'again', name: `Tell the ${role} something`, label: 'What it should know. It then tries once more', go: 'Send it, and try again' } : null,
  };
}

/** The same for a designer. There's nothing that could be merged, so little can go wrong. */
function designHeld(decision, work, tools) {
  const why = whyHeld(decision, work, tools), { tool } = current(work).plan, there = tools.find((one) => one.name === tool), CHECK = { 'signed out': 'I\'ve signed in. Check again', missing: 'It\'s there now. Check again' };
  return {
    why, head: heldHead(decision, work, tools), exact: '', broken: [],
    text: why === 'signed out' ? `Type \`${tool}\` in a terminal and sign in there. ae never sees your password.` : why === 'missing' && there ? there.install : decision.about.why,
    note: 'Nothing is lost, and nothing was built.',
    options: decision.options.map(({ id, label, detail }) => ({ id, label: id === 'again' ? CHECK[why] || 'Try once more' : id.startsWith('use ') ? `Let ${TOOL[id.slice(4)] || id.slice(4)} do it` : label, detail: detail || '' })),
    own: !CHECK[why] && decision.options.some((one) => one.id === 'again') ? { id: 'again', name: 'Tell the designer something', label: 'What it should know. It then tries once more', go: 'Send it, and try again' } : null,
  };
}

/** The merge question, taken apart by who says what. */
const LINES = 4, LETTERS = 400;
/** What was agreed, for a place where it can't all be. `more` says that it goes on, so that nobody takes it for all of it. */
export function firstLines(text) {
  const all = text.trim(), lines = all.split('\n'), full = lines.flatMap((one, i) => (one.trim() ? [i] : []));
  if (full.length <= LINES && all.length <= LETTERS) return { text: all, more: false };
  const start = lines.slice(0, (full[LINES - 1] ?? lines.length - 1) + 1).join('\n');
  if (start.length <= LETTERS) return { text: start, more: true };
  const cut = start.slice(0, LETTERS).replace(/\s+\S*$/, ''), open = ['**', '`'].filter((sign) => cut.split(sign).length % 2 === 0); // what was bold ends there too
  return { text: `${cut}${open.join('')}…`, more: true };
}
const MERGES = 'It\'s merged then, as you said yes to that.'; // letting it go on at the merge. It has no box for words there
/** The choices at the start of the work. */
export const START = { yes: { id: 'yes', name: 'Approve it' }, no: { id: 'no', name: 'Not now' } };
/** Why nothing can be said to whoever does this stage. Empty if it can. */
export function whyNotTell(work, stage, question, finished = false) {
  if (finished || over(work) || stage !== current(work)) return `The ${roleOf(stage) || 'worker'} has finished, so it can't be sent. You can tell the lead instead.`;
  return question && !quiet(question, work) ? 'It waits for your answer above. Answer that first, with its own choices.' : '';
}
/** What the owner said that nobody has done anything about, as the question tells it. */
export const unheardIn = (decision) => unheard(decision.question);
/** Why it doesn't go by itself, as the question tells it: `Works._in_the_way`. */
export const redIn = (question) => /(?:\S+ is broken: |ae can't tell whether \S+ is broken\. )[\s\S]*? ae looks again every \d+ minutes\./.exec(question)?.[0] || '';
const unheard = (question) => [...question.matchAll(/You said, as you let it go on: “[\s\S]*?” No agent has done anything about that\.|No agent heard what you said last: [\s\S]*$/g)].map(([one]) => one).join('\n');
/** What changed up to one commit, and never what changed up to another. */
export const onlyOf = (told, sha) => (!told || told.problem || told.to === sha ? told : { files: [], problem: `The work isn't at ${short(sha)} any more, so its files can't be shown here. You'll be asked again.` });
/** The picture that was taken to show one of the differences, in the words that the agent gave it. The last one, if several. */
export function pictureOf(pictures, point) {
  const words = [point.head, point.text, ...(point.said || []).map((one) => one.text)].filter(Boolean).map((one) => one.trim().replace(/\.$/, ''));
  return pictures.findLast((one) => words.includes((one.shows || '').trim().replace(/\.$/, ''))) || null;
}
export function mergeAsks(decision, work) {
  const { about, options } = decision, sha = short(about.sha), plain = options.some((one) => one.id === 'yes'), reviewed = work.stages.findLast((one) => reviews(one) && one.state === 'done');
  const reader = TOOL[reviewed?.plan.tool] || '', earlier = work.decisions.findLast((one) => one !== decision && one.id !== decision.id && said(one));
  const before = earlier && earlier.about.sha !== about.sha ? earlier.about.sha : '';
  const has = (id) => options.find((one) => one.id === id), nobody = [], ran = sawFor(work, about.sha), works = about.checked && Boolean(ran?.passed);
  const read = plain || about.reviewed === about.sha; // or only main came in since, and then the engine offers a plain yes
  if (!read) nobody.push({ head: 'The last changes.', text: about.reviewed ? `No reviewer has read what came after ${short(about.reviewed)}.` : 'No reviewer has read it.' });
  if (!works) nobody.push({ head: 'Whether it works.', text: about.checked ? 'The checks haven\'t passed for this commit.' : 'This project has no checks, so ae checked nothing.' });
  for (const name of about.skipped || []) nobody.push({ head: `The ${name}.`, text: 'You said that it can be skipped.' });
  // Older pictures are there to compare with, and say nothing about what's merged.
  const pictures = about.pictures || [], current = pictures.some((each) => each.current), blind = current ? '' : about.blind || '';
  if (!current && !about.design && (!about.seen?.length || blind)) nobody.push({ head: 'How it looks.', text: blind ? `No agent has seen this: ${blind} Look first at what it was to change, under What changes.` : 'No agent has seen this. If it changes a screen, look first at what it was to change, under What changes.' });
  if (about.leaves_out) nobody.push({ head: 'What the checks leave out.', text: about.leaves_out });
  nobody.push(...together(work, about.unchecked || []));
  const secret = [false, true].map((gone) => [gone, (about.secrets || []).filter((one) => one.gone === gone).map((one) => one.name)]).filter(([, names]) => names.length)
    .map(([gone, names]) => ({ names, text: `${names.length === 1 ? 'By its name, this file may hold a secret' : 'By their names, these files may hold secrets'}. ${gone ? `${names.length === 1 ? 'It was' : 'They were'} deleted again, but the earlier commits of this work still have ${names.length === 1 ? 'it' : 'them'}.` : `A yes puts ${names.length === 1 ? 'it' : 'them'} into ${work.task.agreed.into}.`}` }));
  const mark = works ? '✓' : '-', checks = [];
  if (about.checked && ran) checks.push({ mark: ran.passed ? '✓' : '!', code: true, text: ran.data.command, words: gave(ran), out: ran.data.said || '' });
  checks.push(about.fits ? { mark, text: `It goes into ${work.task.agreed.into} without conflicts` } : { mark: '!', text: 'It can\'t go in as it is' });
  const unread = work.task.agreed.level && reviewed && work.stages.slice(work.stages.indexOf(reviewed) + 1).some((one) => one.state === 'done' && one.plan.shows?.includes('answered') && one.sha !== reviewed.sha);
  if (read) checks.push({ mark: unread ? '-' : mark, text: unread ? 'The fixes weren\'t reviewed again' : about.main?.length ? `Only ${work.task.agreed.into} came in since the last review` : 'The last review was of this commit' });
  const asked = earlier && work.decisions.slice(work.decisions.indexOf(earlier) + 1).findLast((one) => one.kind === 'merge' && one.choices?.[0] === 'first' && one.words) || (!before && work.decisions.findLast((one) => one.kind === 'merge' && one.id !== decision.id && one.choices?.[0] === 'first'));
  const same = Boolean(asked) && asked.about.sha === about.sha, wanted = asked && work.stages.findLast((one) => /^changes /.test(one.name) && one.state === 'done');
  const answered = wanted && triesOf(work, wanted).findLast((one) => one.said?.summary)?.said.summary.trim() || '';
  const repaired = about.repaired?.at(-1), into = work.task.agreed.into, came = `Something else went into ${into}${before ? ' after your yes' : ''}.`;
  const mended = !repaired ? '' : (repaired.files.length ? `${came} It changed the same lines as this work in ${repaired.files.join(', ')}, so the builder had to choose what's there now.` : `${came} The checks failed with it, so the builder had to put that right.`);
  const since = asked || repaired ? [asked && `You wanted this first: "${asked.words.trim()}"${same ? ' Nothing is different since then.' : ''}`, mended].filter(Boolean).join(' ') : !before ? '' : about.main?.length && read ? `Something else went into ${work.task.agreed.into} after your yes, and ae brought it in. There was no conflict, and none of the work itself is different.` : 'It\'s another commit than the one you said yes to.';
  const label = {
    unreviewed: [`Merge ${sha}, though nobody reviewed the last changes`], no: ['No, don\'t merge it', 'It waits, and nothing is thrown away.'],
    round: about.fits ? ['Have it reviewed again first', `Another review${reader ? `, by ${reader}` : ''}. You're asked again afterwards.`] : ['Have it repaired, and reviewed again', 'Then you\'re asked again.'],
  };
  return {
    design: about.design || null, look: about.design ? about.design.look : [], pictures, current, blind, differs: together(work, (about.differs || []).filter((one) => !one.earlier), false), differed: together(work, (about.differs || []).filter((one) => one.earlier), false),
    leftOut: leftOut(work) ? `The second review was left out. ${leftOut(work).why}` : '',
    sha, plain, works, secret, before: short(before), changedSince: before || asked && !same && asked.about.sha || '', since, answered, nobody, checked: checks, broken: redIn(decision.question.replace(answered, '')), unheard: unheard(decision.question.replace(answered, '')),
    says: (about.seen || []).map((one) => ({ by: first(byline(work.stages.find((each) => each.name === one.stage))), text: one.text })),
    options: ['unreviewed', 'round', 'no'].filter(has).map((id) => ({ id, label: label[id][0], detail: label[id][1] || '' })),
    yes: plain ? { id: 'yes', name: `Merge ${sha}` } : null, no: { id: 'no', name: 'No, don\'t merge it' },
    head: before ? `Not what you approved before, ${short(before)}` : asked && asked !== work.decisions.findLast((one) => one.kind === 'merge' && one.id !== decision.id) ? 'What you wanted first' : 'New since you were last asked',
    first: has('first') ? { id: 'first', name: 'I want something else first', detail: 'Then it isn\'t merged. You\'re asked again afterwards.', label: 'What do you want first?', go: 'Don\'t merge, do this first' } : null,
  };
}
export const byline = (stage) => `the ${stage && reviews(stage) ? small(nameOf(stage.name)).replace('review', 'reviewer').replace('one more look', 'last reviewer') : 'builder'}`;

/** What nobody checked, by what it's about. The last reviewer says which remarks belong together, by the numbers it was
 *  given: those of the stages before it, and then its own. That's an agent's word, so whatever it leaves out, gets wrong or
 *  names twice makes no difference to this: each remark is there exactly once, with who said it. */
function together(work, all, readers = true) {
  const at = (name) => work.stages.findIndex((one) => one.name === name), left = new Set(all), points = [];
  const read = readers && work.stages.findLast((one) => reviews(one) && one.state === 'done' && reportOf(work, one).together?.length); // it only puts what nobody checked together
  const numbered = read ? [...all.filter((one) => at(one.stage) < at(read.name)), ...all.filter((one) => one.stage === read.name)] : [];
  const said = (list) => list.map((one) => { const stage = work.stages[at(one.stage)]; return { by: byline(stage), at: !stage || reviews(stage) || stage.name === 'build' ? '' : `at ${theStage(stage)}`, text: one.text }; });
  const take = (list) => { const texts = list.map((one) => one.text), whole = all.filter((one) => left.has(one) && texts.includes(one.text)); whole.forEach((one) => left.delete(one)); return said(whole); };
  for (const { head, text, of } of read ? reportOf(work, read).together : []) {
    const mine = head.trim() && of.map((one) => /^\s*#?(\d+)\.?\s*$/.exec(one)?.[1]).filter(Boolean).map((n) => numbered[n - 1]).filter((one) => left.has(one));
    if (mine?.length) points.push({ head: end(head), text, said: take(mine) });
  }
  for (const one of all) if (left.has(one)) { const [head, rest] = halves(one.text), own = take([one]); points.push({ head: rest ? `${head}.` : '', text: rest || one.text, by: and([...new Set(own.map((each) => each.by))]) }); }
  return points;
}
/** Under the list: which of them are several remarks put together, and whose. */
export function toldBy(points) {
  const all = points.filter((one) => one.said), said = all.flatMap((one) => one.said);
  const names = [...new Set(said.map((one) => one.by))], readers = names.filter((one) => one !== 'the builder');
  const whose = and(readers.length === 2 && readers.includes('the first reviewer') && readers.includes('the second reviewer') ? [...names.filter((one) => !readers.includes(one)), 'both reviewers'] : names);
  return `${all.length === 1 ? 'The one that can be opened is' : `The ${all.length} that can be opened are`} what ${whose} said, ${many(said.length, 'time')} in all.`;
}
const reportOf = (work, stage) => triesOf(work, stage).findLast((one) => one.state === 'finished')?.said || {};

/** What came of the owner's answer to a question about work. */
export function result(decision, work) {
  const { kind, state, about, why } = decision, id = decision.choices?.[0], sha = short(about.sha);
  if (state === 'withdrawn') return `No longer asked. ${why}`;
  if (kind === 'work') return onYour(decision) ? `Started ${onYour(decision)}` : id === 'yes' ? (fromDesign(decision) ? `You said yes to ${which(fromDesign(decision))}, and only to that.` : decision.words ? 'You approved it. Everyone who works on it gets what you wrote.' : 'You approved it.') : id === 'no' ? 'Not now. Nothing was started, and the ticket stays as it is.' : 'You wanted something changed first. Nothing was started.';
  if (kind === 'merge') {
    if (said(decision)) return `You said yes to ${sha}, and only to that.${work && isUnused(decision, work) ? ` It wasn't used: ${work.task.agreed.into} had moved, so ${sha} was no longer what would go in.` : ''}`;
    return { no: 'Not merged. It waits, and nothing is thrown away.', round: 'Not merged yet. A new reviewer reads it first, and then you\'re asked again.', first: 'Not merged. What you wrote comes first, and then you\'re asked again.' }[id] || 'Not merged.';
  }
  if (kind === 'folder') return id === 'keep' ? 'You kept it, and its branch.' : 'You had it deleted.';
  if (id === 'drop') return work && isDesign(work) ? (work.task.agreed.change ? `You left version ${work.task.agreed.change.version}. The earlier ones stay.` : 'You dropped the idea. Nothing was built.') : 'Stopped. Nothing is merged, and its files are kept.';
  if (id === 'again') return decision.words ? 'It has what you wrote, and tries once more.' : 'It goes on.';
  if (id === 'network') return 'This work may use the network from now on. It goes on where it was.';
  if (id?.startsWith('use ')) return `${TOOL[id.slice(4)] || id.slice(4)} goes on with it, as you chose.`;
  return decision.options.find((one) => one.id === id)?.label || '';
}
const isUnused = (decision, work) => work.decisions.slice(work.decisions.findIndex((one) => one.id === decision.id) + 1).some((one) => one.kind === 'merge') && !(work.task.state === 'done' && work.stages.at(-1).sha === decision.about.sha);

/** What an agreement says about who does what: a row for the builder and one for each review. */
export function whoDoes(workflow) {
  const plan = (name) => workflow.find((one) => one.name === name), makes = plan('build') ? 'build' : 'fix';
  return [[makes, 'builder', makes === 'build' ? 'Build and fix' : 'Fix what they find', 'In a folder of its own.'], ['first review', 'first review', 'First review', 'Only reads. Another kind of AI than the builder.'], ['second review', 'second review', 'Second review', 'Another new one. Only reads.']]
    .filter(([name]) => plan(name)).map(([name, role, label, words]) => ({ role, label, tool: plan(name).tool, model: plan(name).model, words: name !== makes && plan(name).tool === plan(makes)?.tool ? 'New to the work, but the same kind of AI as the builder. It may miss the same things.' : words }));
}
export const labelOf = ({ tool, model }) => `${TOOL[tool] || tool}, ${!model || model === 'auto' ? 'its usual model' : first(model)}`;
export const toolName = (tool) => TOOL[tool] || tool;
/** How many reviews there are, and why. The lead's word decides it, so the owner sees that before their yes. */
const HARM = 'lose work or data, expose secrets, or merge or delete the wrong thing';
const SENSITIVE = 'money, data, security, sign-in or a live system';
export function reviewsOf({ level, sensitive, branch }) {
  if (branch) return `It goes on from the branch ${commitsOf(branch)}. ae works on a branch of its own that begins there, and leaves that one alone. ${reviewsOf({ level, sensitive })}`;
  if (level === 'everyday') return 'One review, as the ticket says that this is everyday work.';
  if (level) return `One review, as the ticket says that this is risky. A second only if the first finds a way to ${HARM}.`;
  if (sensitive === false) return `One review if it finds nothing to fix, as the lead says that this doesn't touch ${SENSITIVE}. If it does, tell the lead: then there are always two.`;
  return `Always two reviews, as the lead ${sensitive ? `says that this touches ${SENSITIVE}, or may` : `didn't say whether this touches ${SENSITIVE}`}.`;
}
/** The same for several in one question, in one line. Empty if each always has two. */
export function reviewsOfAll(abouts) {
  const there = abouts.filter(takesUp).map(({ title, agreed }) => `"${title}" is there already: the branch ${commitsOf(agreed.branch)}.`).join(' ');
  return [there, onlyOne(abouts)].filter(Boolean).join(' ');
}
function onlyOne(abouts) {
  const levels = abouts.filter((one) => one.agreed.level), risky = levels.filter((one) => one.agreed.level === 'risky');
  if (levels.length) return `${levels.length === abouts.length ? 'Each has' : `${and(levels.map(({ title }) => `"${title}"`))} ${levels.length === 1 ? 'has' : 'have'}`} one review.${risky.length ? ` ${and(risky.map(({ title }) => `"${title}"`))} ${risky.length === 1 ? 'is' : 'are'} risky: a second only if the first finds a way to ${HARM}.` : ''}`;
  const some = abouts.filter((one) => one.agreed.sensitive === false), one = some.length === 1;
  if (!some.length) return '';
  const all = some.length === abouts.length, whose = all ? 'Each has' : `${and(some.map(({ title }) => `"${title}"`))} ${one ? 'has' : 'have'}`;
  return `${whose} one review if that finds nothing to fix, as the lead says that ${one && !all ? 'it doesn\'t' : 'they don\'t'} touch ${SENSITIVE}.${all ? '' : ' The rest always gets two.'}`;
}
export function whoLine(workflow, { level, sensitive } = {}) {
  const [build, one, two] = whoDoes(workflow).map(({ tool }) => toolName(tool));
  const again = level === 'risky' ? ` ${two} reviews it once more only if the first finds a way to do harm.` : '';
  if (!workflow.some(({ name }) => name === 'build')) return `Nobody builds it, as it's there already. ${level ? `${one} reviews it.${again}` : sensitive === false ? `${one} reviews it, and ${one === two ? '' : `${two} `}once more if something had to be fixed.` : one === two ? `${one} reviews it twice, new to it each time.` : `${one} does the first review, ${two} the second.`} ${build} fixes what they find.`;
  if (level) return `${build} builds it. ${one} reviews it.${again}`;
  if (sensitive === false) return `${build} builds it. ${one} reviews it, and ${one === two ? '' : `${two} `}once more if something had to be fixed.`;
  return `${build} builds it. ${one === two ? `${one} reviews it twice, new to it each time.` : `${one} does the first review, ${two} the second.`}`;
}

/* ---- the line above the conversation. It changes when a stage does, and not in between ---- */
export function line(work, { question, down, until, clock = String, seen: known } = {}) {
  const { task } = work, stage = current(work);
  const approved = work.decisions.filter((one) => one.kind === 'work').at(-1)?.choices?.[0] === 'yes'; // it has a line then, also where work was switched off since, or if they stopped it before it began
  if (isDesign(work)) return lineOfDesign(work, stage, stands(work, stage, { question, down, until }), clock);
  if (task.state === 'dropped' || (task.state === 'proposed' && !task.base && !['place', 'trying', 'flow'].includes(work.next.do) && !((work.switch === null || task.held) && approved))) return null;
  if (task.state === 'done') return known && ['yes', 'kept'].includes(task.tidied) ? null : { how: 'done', words: cameOfIt(work, work.stages.at(-1)), stage: work.stages.at(-1) };
  const now = stands(work, stage, { question, down, until }), tests = waitsIn(work, true);
  if (now.how === 'going' && tests && onlyTests(work)) return { how: 'turn', words: tests, stage };
  const words = { stopped: `${nameOf(stage.name)}, stopped by you`, limit: `${nameOf(stage.name)}, ${small(now.words)}`, refused: 'You said no to the merge', going: onlyTests(work) ? `Running all the tests, since ${clock((work.asked || 0) - work.checking.seconds * 1000)}` : `${nowDoing(work, stage)}${work.checking ? ' and the tests' : ''}${triesOf(work, stage).length ? `, since ${clock(Date.parse(stage.began || triesOf(work, stage)[0].began))}` : ''}${tests && `. ${tests}`}` }[now.how] || now.words;
  return { how: now.how, words, stage };
}

/** Once they're there, the talk itself has them, with a card for each. */
function lineOfDesign(work, stage, { how, words }, clock) {
  if (over(work)) return null;
  const last = triesOf(work, stage).at(-1);
  return { how, stage, words: { going: `${makes(work)}${last ? `, since ${clock(Date.parse(stage.began || last.began))}` : ''}`, stopped: 'The designer, stopped by you', limit: `The designer ${small(words)}` }[how] || words };
}

/** Lines of a change as git writes them, each with its sign. */
export const diffOf = (text) => text.replace(/\n$/, '').split('\n').map((one) => (one.startsWith('@@') ? { k: 'jump', text: one.replace(/^@@.*?@@ ?/, '') } : one.startsWith('\\') ? { k: 'jump', text: one.slice(2) } : { k: { '+': 'plus', '-': 'minus' }[one[0]] || '', text: one.slice(1) }));
export function sum({ files, more }) {
  const count = (name) => files.reduce((total, one) => total + (one[name] || 0), 0);
  return `${many(files.length + (more || 0), 'file')}, +${count('added')} −${count('removed')}`;
}

/** The first sentence of what an agent wrote, and the rest. */
export function halves(text) {
  const [, head, rest] = /^([\s\S]*?[.!?])\s+(?=[A-Z0-9"'`])([\s\S]*)$/.exec(text.trim()) || ['', text.trim(), ''];
  return [head.replace(/([^.])\.$/, '$1'), rest];
}
/** The review that read a fix after it was made. That it was read is all ae knows. */
export function readSince(work, finding) {
  const by = finding.state === 'fixed' && work.attempts.find((one) => one.id === finding.settled_by), at = by ? work.stages.findIndex((one) => one.id === by.stage) : -1;
  const later = at < 0 ? null : work.stages.slice(at + 1).find((one) => reviews(one) && one.state === 'done');
  return later ? `${small(nameOf(later.name)).replace('review', 'reviewer')}` : '';
}
