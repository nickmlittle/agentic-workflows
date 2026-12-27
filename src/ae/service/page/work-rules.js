// What the page makes of one piece of work. Like `rules.js`, it touches nothing outside itself.
//
// `work` here is what `GET work` tells, with what's on record beside what comes next. ✓ is only for
// what ae saw itself. What an agent says is shown as that, and what nobody looked at has a ?.

import { items, many, oneLine } from './rules.js';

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
  const [, kind, number] = /^(review|fixes|repair|changes) (\d+)$/.exec(name) || [];
  if (kind === 'review') return `${NTH[number] || `${number}th`} review`;
  if (kind === 'repair') return number > 1 ? `${NTH[number] || `${number}th`} repair` : 'Repair';
  return { fixes: 'Fixes after it', changes: 'What you wanted first' }[kind] || first(name);
}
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
const NOW = { build: 'Building', fix: 'Fixing' };
export const nowDoing = (work, stage) => (stage.plan.role === 'ae' ? (saidYes(work) ? 'Merging' : 'Getting ready to merge') : NOW[stage.name] || (/^(fixes|changes) /.test(stage.name) ? 'Fixing' : stage.name.startsWith('repair') ? 'Repairing' : nameOf(stage.name)));
export const reviewBefore = (work, stage) => work.stages.slice(0, work.stages.indexOf(stage)).findLast(reviews);
const said = (merge) => merge?.state === 'answered' && YES.includes(merge.choices?.[0]) && !merge.words.trim();
const lastMerge = (work) => work.decisions.findLast((one) => one.kind === 'merge');
export const saidYes = (work) => said(lastMerge(work));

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
  if (reviews(stage)) return work.findings.filter((one) => one.stage === stage.id);
  const from = answers(stage) && reviewBefore(work, stage);
  return from ? work.findings.filter((one) => one.stage === from.id) : [];
}
function cameOfIt(work, stage) {
  if (stage.plan.role === 'ae') return { yes: 'Merged and tidied up', '': 'Merged. Tidying up', kept: 'Merged. You kept its folder' }[work.task.tidied] || 'Merged. One thing isn\'t tidied up';
  const list = findingsOf(work, stage);
  if (reviews(stage)) return list.length ? `Found ${many(list.length, 'thing')}. ${list.filter((one) => one.weight === 'must fix').length} must be fixed` : 'Found nothing to fix';
  const count = (state) => list.filter((one) => one.state === state).length;
  const did = answers(stage) ? [count('fixed') && `${count('fixed')} fixed`, count('left') && `${count('left')} left`].filter(Boolean).join(', ') : stage.plan.shows.includes('fits') ? 'Repaired' : '';
  const ran = sawFor(work, stage.sha);
  return [did, !commandOf(work) ? 'ae checked nothing: there are no checks' : ran ? `ae ran the checks: ${gave(ran)}` : NOT_YET].filter(Boolean).join('. ');
}
export function waitsFor(work, stage) {
  if (stage.plan.role === 'ae') return 'Asks you before it merges';
  if (answers(stage)) return 'Only if there\'s something to fix';
  const before = work.stages[work.stages.indexOf(stage) - 1];
  return before ? `After ${small(nameOf(before.name))}` : 'Hasn\'t begun';
}
const skipped = (work, stage) => (stage.skipped_by ? 'You said that it can be' : answers(stage) && reviewBefore(work, stage) ? `The ${small(nameOf(reviewBefore(work, stage).name))} found nothing to fix` : (stage.why || '').replace(/\.$/, ''));

/** How a stage is, and that in a few words. `question` is what's open about the work, `down` whether ae isn't running,
 *  `turn` the title of the work that goes first, and `until` when a limit is over. */
export function stands(work, stage, { question, down, turn, until } = {}) {
  if (stage.state === 'skipped') return { how: 'skipped', words: `Skipped. ${skipped(work, stage)}` };
  if (stage.state === 'done') return { how: roleOf(stage) === 'builder' && !(commandOf(work) && sawFor(work, stage.sha)?.passed) ? 'unsure' : 'done', words: cameOfIt(work, stage) };
  if (stage !== current(work)) return { how: 'waiting', words: waitsFor(work, stage) };
  if (work.task.state === 'dropped') return { how: 'ended', words: 'You ended the work here' };
  if (down) return { how: 'cut', words: 'Stopped, as ae isn\'t running' };
  if (question && !quiet(question, work)) return { how: 'asks', words: headOf(question, work) };
  const why = question?.kind === 'held' ? whyHeld(question, work) : work.task.held === STOPPED_BY_YOU ? 'stopped' : '';
  if (why === 'stopped') return { how: why, words: 'Stopped' };
  if (why === 'limit') return { how: why, words: until ? `Waits until ${until}` : 'Waits for the usage limit' };
  if (why === 'refused') return { how: why, words: 'You said no. Nothing was merged' };
  if (turn) return { how: 'turn', words: `Waits until "${turn}" is over` };
  return { how: 'going', words: 'Going on now' };
}
export const MARKS = { waiting: ['·', ''], done: ['✓', ''], unsure: ['?', 'unsure'], skipped: ['-', ''], asks: ['●', 'you'], stopped: ['-', ''], ended: ['-', ''], cut: ['-', ''], limit: ['-', ''], refused: ['-', ''], turn: ['·', ''], going: ['', ''] };

/** The tries whose checks failed when ae ran them. During a review that says nothing of the reviewer. */
export const failures = (work, stage) => (reviews(stage) ? [] : triesOf(work, stage)).map((one) => ({ ran: seen(work, 'checks', one), attempt: one })).filter(({ ran }) => ran && !ran.passed).map(({ ran, attempt }) => ({ id: ran.id, number: attempt.number, words: gave(ran), out: ran.data.said || ran.data.why || '' }));

/** What ae saw itself of a stage: [mark, words, what they gave, all they said]. */
export function checked(work, stage) {
  const last = triesOf(work, stage).at(-1), list = [], add = (mark, text, more = {}) => list.push({ mark, text, ...more });
  if (!last) return list;
  const there = seen(work, 'look', last), done = stage.state === 'done', ran = done ? sawFor(work, stage.sha) : seen(work, 'checks', last);
  if (reviews(stage)) {
    if (last.sessions?.length && last.how !== 'not new') add('✓', 'This reviewer had no part in the work before');
    add('✓', `It was given exactly ${short(last.sha)}`);
    const left = there?.data.why && work.evidence.some((one) => one.kind === 'checks' && one.sha === last.sha && one.data.left === there.data.why), same = there?.sha === last.sha && (there.passed || left);
    if (there) add(same ? '✓' : '!', same ? 'It changed nothing' : 'The work changed during the review');
    if (same && left) add('!', oneLine(`The checks left something behind. ${there.data.why}`));
    return list;
  }
  const from = triesOf(work, stage)[0].sha;
  if (there) add(there.sha === from ? '-' : '✓', there.sha === from ? 'It committed nothing new' : 'It made changes, all on a branch of its own');
  if (there && !there.passed) add('!', oneLine(there.data.why || 'Not everything is committed.'));
  if (ran) add(ran.passed ? '✓' : '!', ran.data.command, { code: true, words: gave(ran), out: ran.data.said || '' });
  else if (done && commandOf(work)) add('-', NOT_YET);
  if (ran && ran.data.held === false) add('?', 'Nothing held the checks in their folder on this system');
  if (there?.passed && done) add('✓', `Everything is in commit ${short(stage.sha)}`);
  return list;
}
/** The same for the last stage, once it was approved. */
export function landed(work) {
  const stage = work.stages.at(-1), merged = sawIn(work, stage, 'merged'), list = [], add = (mark, text, words = '') => list.push({ mark, text, words });
  if (!merged?.passed) return list;
  const { data } = merged, { task } = work;
  add('✓', `${short(merged.sha)} is the commit you approved`);
  add('✓', `Merged into ${task.agreed.into}`, [data.commit && data.commit !== merged.sha && `as ${short(data.commit)}`, data.pull && `pull request ${data.pull}`].filter(Boolean).join(', '));
  if (data.also) add('!', oneLine(data.also));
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
    const drawn = items(entries, decisions, one.state === 'going' && !down), NOTES = { interrupted: 'You stopped it, and everything it had started. Its files are kept.', 'ae stopped': 'Cut off when ae stopped.', limit: 'Cut off by the usage limit. Its files are kept.' };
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
    if (ran && !ran.passed) tell('checks', `ae ran ${ran.data.command} itself: ${gave(ran)}.${reviews(stage) ? ' The builder gets that next.' : next || !isOver(stage) && one !== tries.at(-1) ? ` It went back to the ${role}.` : ''}`, true);
    if (next && next.tool !== one.tool) tell('other', `${TOOL[next.tool] || next.tool} took over, as you chose. It has the files as they are.`);
    else if (next && one.state === 'stopped' && one.why === STOPPED_BY_YOU) tell('on', 'It carries on from there.');
  });
  return list;
}
const TOOL = { claude: 'Claude Code', codex: 'Codex' };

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

/** The question in one line. */
export function headOf(decision, work, tools) {
  const { kind, about } = decision;
  if (kind === 'work') return `Build "${about.title}"?`;
  if (kind === 'merge') return about.fits ? `Merge "${work?.task.title ?? ''}"?` : `"${work?.task.title ?? ''}" can't be merged as it is`;
  if (kind === 'folder') return 'Its folder is still there';
  if (kind === 'held' && work) return heldHead(decision, work, tools);
  if (kind === 'permission') return `May ${whoAsks(decision, work && work.attempts.find((one) => work.worker_conversations?.some((talk) => talk.id === decision.conversation && talk.attempt === one.id)))} ${{ run: 'run this', edit: 'write this file', web: 'look at this address', read: 'read this' }[about.what] || 'do this'}?`;
  return decision.question;
}
function heldHead(decision, work, tools) {
  const stage = current(work), name = small(nameOf(stage.name)), tool = TOOL[stage.plan.tool], why = whyHeld(decision, work, tools), times = NUMBERS[Number(/^It failed (\d+)/.exec(decision.about.why)?.[1])] || 'several';
  return {
    'signed out': `${tool} is signed out, so the ${name} can't ${triesOf(work, stage).length > 1 ? 'go on' : 'start'}`, missing: `${tool} isn't on this laptop, so the ${name} can't start`,
    failed: failures(work, stage).length ? `The checks failed ${times} times. What now?` : `The ${name} failed ${times} times. What now?`,
    unfinished: `The ${roleOf(stage)} says that it isn't finished. What now?`,
  }[why] || (roleOf(stage) ? `The ${name} can't go on. What now?` : `"${work.task.title}" can't go on. What now?`);
}

/** The question when it can't go on: the head, what's exact, why, and the choices as the engine offers them. */
export function heldAsks(decision, work, tools = []) {
  const stage = current(work), role = roleOf(stage), why = whyHeld(decision, work, tools), bad = failures(work, stage), about = decision.about.why;
  const builder = work.stages.find((one) => roleOf(one) === 'builder')?.plan.tool, tool = tools.find((one) => one.name === stage.plan.tool);
  // The press is the yes to it, so all that the engine says it changes is there.
  const other = ({ id, detail }) => { const name = id.slice(4), all = (words) => [detail, words].filter(Boolean).join(' '); return role === 'reviewer' ? [`Have ${TOOL[name] || name} do this review`, all(`It hasn't seen the work.${name === builder ? ' But it\'s the same kind of AI as the builder, so it may miss the same things.' : ''}`)] : [`Have ${TOOL[name] || name} go on with it`, all('It starts from the files as they are now.')]; };
  const said = {
    again: why === 'signed out' ? ['I\'ve signed in. Check again'] : why === 'missing' ? ['It\'s there now. Check again'] : ['failed', 'unfinished'].includes(why) ? ['Let it try once more'] : null,
    network: ['Let this work use the network', 'All of it, from now on, and everyone who works on it. It goes on where it was.'],
    drop: ['Stop here', 'Nothing is merged. Its files are kept.'],
  };
  const order = { unfinished: ['network', 'again', 'use', 'drop'], failed: ['use', 'again', 'network', 'drop'] }[why] || ['again', 'use', 'network', 'drop'], at = (id) => { const i = order.indexOf(id.split(' ')[0]); return i < 0 ? order.length : i; };
  const options = decision.options.filter((one) => one.id !== 'skip').map((one) => { const [label, detail] = (one.id.startsWith('use ') ? other(one) : said[one.id]) || [one.label, one.detail]; return { id: one.id, label, detail: one.id === 'again' && one.detail?.startsWith(MERGES) ? MERGES : detail || '' }; });
  options.sort((a, b) => at(a.id) - at(b.id));
  const sign = { claude: 'claude', codex: 'codex' }[stage.plan.tool], before = work.stages.slice(0, work.stages.indexOf(stage)).findLast((one) => one.state === 'done');
  return {
    why, options, head: heldHead(decision, work, tools), exact: why === 'failed' && bad.length ? bad.at(-1).out : '',
    text: why === 'signed out' ? `Type \`${sign}\` in a terminal and sign in there. ae never sees your password.` : why === 'missing' ? tool.install : why === 'failed' && bad.length ? (role === 'builder' ? 'The builder said each time that it was done. ae\'s own run says it isn\'t.' : 'ae ran them itself.') : about,
    note: ['signed out', 'missing'].includes(why) ? `${before ? `The ${small(nameOf(before.name))} is finished${roleOf(before) === 'builder' && sawFor(work, before.sha)?.passed ? ' and checked' : ''}. ` : ''}Nothing is lost while it waits.` : '',
    own: role && decision.options.some((one) => one.id === 'again') && ['failed', 'unfinished', 'other'].includes(why) ? { id: 'again', name: `Tell the ${role} something`, label: 'What it should know. It then tries once more', go: 'Send it, and try again' } : null,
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
export function whyNotTell(work, stage, question) {
  if (over(work) || stage !== current(work)) return `The ${roleOf(stage) || 'worker'} has finished, so it can't be sent. You can tell the lead instead.`;
  return question && !quiet(question, work) ? 'It waits for your answer above. Answer that first, with its own choices.' : '';
}
/** What the owner said that nobody has done anything about, as the question tells it. */
export const unheardIn = (decision) => unheard(decision.question);
const unheard = (question) => [...question.matchAll(/You said, as you let it go on: “[\s\S]*?” No agent has done anything about that\.|No agent heard what you said last: [\s\S]*$/g)].map(([one]) => one).join('\n');
/** What changed up to one commit, and never what changed up to another. */
export const onlyOf = (told, sha) => (!told || told.problem || told.to === sha ? told : { files: [], problem: `The work isn't at ${short(sha)} any more, so its files can't be shown here. You'll be asked again.` });
export function mergeAsks(decision, work) {
  const { about, options } = decision, sha = short(about.sha), plain = options.some((one) => one.id === 'yes'), reviewed = work.stages.findLast((one) => reviews(one) && one.state === 'done');
  const reader = TOOL[reviewed?.plan.tool] || '', earlier = work.decisions.findLast((one) => one !== decision && one.id !== decision.id && said(one));
  const before = earlier && earlier.about.sha !== about.sha ? earlier.about.sha : '';
  const has = (id) => options.find((one) => one.id === id), nobody = [], ran = sawFor(work, about.sha), works = about.checked && Boolean(ran?.passed);
  const read = plain || about.reviewed === about.sha; // or only main came in since, and then the engine offers a plain yes
  if (!read) nobody.push({ head: 'The last changes.', text: about.reviewed ? `No reviewer has read what came after ${short(about.reviewed)}.` : 'No reviewer has read it.' });
  if (!works) nobody.push({ head: 'Whether it works.', text: about.checked ? 'The checks haven\'t passed for this commit.' : 'This project has no checks, so ae checked nothing.' });
  for (const name of about.skipped || []) nobody.push({ head: `The ${name}.`, text: 'You said that it can be skipped.' });
  if (!about.seen?.length) nobody.push({ head: 'How it looks.', text: 'Nobody has seen it on a screen.' });
  for (const one of (about.unchecked || []).filter((one, i, all) => all.findIndex((each) => each.text === one.text) === i)) { const stage = work.stages.find((each) => each.name === one.stage); const [head, rest] = halves(one.text); nobody.push({ head: rest ? `${head}.` : '', text: rest || one.text, by: byline(stage) }); }
  const mark = works ? '✓' : '-', checks = [];
  if (about.checked && ran) checks.push({ mark: ran.passed ? '✓' : '!', code: true, text: ran.data.command, words: gave(ran), out: ran.data.said || '' });
  checks.push(about.fits ? { mark, text: `It goes into ${work.task.agreed.into} without conflicts` } : { mark: '!', text: 'It can\'t go in as it is' });
  if (read) checks.push({ mark, text: about.main?.length ? `Only ${work.task.agreed.into} came in since the last review` : 'The last review was of this commit' });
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
    sha, plain, works, before: short(before), changedSince: before || asked && !same && asked.about.sha || '', since, answered, nobody, checked: checks, unheard: unheard(decision.question.replace(answered, '')),
    says: (about.seen || []).map((one) => ({ by: first(byline(work.stages.find((each) => each.name === one.stage))), text: one.text })),
    options: ['unreviewed', 'round', 'no'].filter(has).map((id) => ({ id, label: label[id][0], detail: label[id][1] || '' })),
    yes: plain ? { id: 'yes', name: `Merge ${sha}` } : null, no: { id: 'no', name: 'No, don\'t merge it' },
    head: before ? `Not what you approved before, ${short(before)}` : asked && asked !== work.decisions.findLast((one) => one.kind === 'merge' && one.id !== decision.id) ? 'What you wanted first' : 'New since you were last asked',
    first: has('first') ? { id: 'first', name: 'I want something else first', detail: 'Then it isn\'t merged. You\'re asked again afterwards.', label: 'What do you want first?', go: 'Don\'t merge, do this first' } : null,
  };
}
const byline = (stage) => `the ${stage && reviews(stage) ? small(nameOf(stage.name)).replace('review', 'reviewer') : 'builder'}`;

/** What came of the owner's answer to a question about work. */
export function result(decision, work) {
  const { kind, state, about, why } = decision, id = decision.choices?.[0], sha = short(about.sha);
  if (state === 'withdrawn') return `No longer asked. ${why}`;
  if (kind === 'work') return id === 'yes' ? (decision.words ? 'You approved it. Everyone who works on it gets what you wrote.' : 'You approved it.') : id === 'no' ? 'Not now. Nothing was started, and the ticket stays as it is.' : 'You wanted something changed first. Nothing was started.';
  if (kind === 'merge') {
    if (said(decision)) return `You said yes to ${sha}, and only to that.${work && isUnused(decision, work) ? ` It wasn't used: ${work.task.agreed.into} had moved, so ${sha} was no longer what would go in.` : ''}`;
    return { no: 'Not merged. It waits, and nothing is thrown away.', round: 'Not merged yet. A new reviewer reads it first, and then you\'re asked again.', first: 'Not merged. What you wrote comes first, and then you\'re asked again.' }[id] || 'Not merged.';
  }
  if (kind === 'folder') return id === 'keep' ? 'You kept it, and its branch.' : 'You had it deleted.';
  if (id === 'drop') return 'Stopped. Nothing is merged, and its files are kept.';
  if (id === 'again') return decision.words ? 'It has what you wrote, and tries once more.' : 'It goes on.';
  if (id === 'network') return 'This work may use the network from now on. It goes on where it was.';
  if (id?.startsWith('use ')) return `${TOOL[id.slice(4)] || id.slice(4)} goes on with it, as you chose.`;
  return decision.options.find((one) => one.id === id)?.label || '';
}
const isUnused = (decision, work) => work.decisions.slice(work.decisions.findIndex((one) => one.id === decision.id) + 1).some((one) => one.kind === 'merge') && !(work.task.state === 'done' && work.stages.at(-1).sha === decision.about.sha);

/** What an agreement says about who does what: a row for the builder and one for each review. */
export function whoDoes(workflow) {
  const plan = (name) => workflow.find((one) => one.name === name);
  return [['build', 'builder', 'Build and fix', 'In a folder of its own.'], ['first review', 'first review', 'First review', 'Only reads. Another kind of AI than the builder.'], ['second review', 'second review', 'Second review', 'Another new one. Only reads.']]
    .filter(([name]) => plan(name)).map(([name, role, label, words]) => ({ role, label, tool: plan(name).tool, model: plan(name).model, words: name !== 'build' && plan(name).tool === plan('build')?.tool ? 'New to the work, but the same kind of AI as the builder. It may miss the same things.' : words }));
}
export const labelOf = ({ tool, model }) => `${TOOL[tool] || tool}, ${!model || model === 'auto' ? 'its usual model' : first(model)}`;
export const toolName = (tool) => TOOL[tool] || tool;
export function whoLine(workflow) {
  const [build, one, two] = whoDoes(workflow).map(({ tool }) => toolName(tool));
  return `${build} builds it. ${one === two ? `${one} reviews it twice, new to it each time.` : `${one} does the first review, ${two} the second.`}`;
}

/* ---- the line above the conversation. It changes when a stage does, and not in between ---- */
export function line(work, { question, down, turn, until, clock = String, seen: known } = {}) {
  const { task } = work, stage = current(work);
  if (task.state === 'dropped' || (task.state === 'proposed' && !task.base && work.next.do !== 'place')) return null;
  if (task.state === 'done') return known && ['yes', 'kept'].includes(task.tidied) ? null : { how: 'done', words: cameOfIt(work, work.stages.at(-1)), stage: work.stages.at(-1) };
  const now = stands(work, stage, { question, down, turn, until });
  const words = { stopped: `${nameOf(stage.name)}, stopped by you`, limit: `${nameOf(stage.name)}, ${small(now.words)}`, refused: 'You said no to the merge', going: `${nowDoing(work, stage)}${triesOf(work, stage).length ? `, since ${clock(Date.parse(stage.began || triesOf(work, stage)[0].began))}` : ''}` }[now.how] || now.words;
  return { how: now.how, words, stage };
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
