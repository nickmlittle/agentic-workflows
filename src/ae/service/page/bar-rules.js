// What the bar says of each piece of work: how it is, its stage in a few words, the tiny bar, and what that means.
// Like `work-rules.js`, it touches nothing outside itself. It only shows what ae counts: nothing here guesses.
//
// `one` is a piece of work as `flat` makes it. `more` is as for `stands`, and has besides that `at`, which is now, `tests`
// (since when whoever is at it runs tests of its own, or 0) and `heard` (its last sign of life, or 0).

import { many } from './rules.js';
import * as work from './work-rules.js';

const QUIET = 180000, CALM = 30000; // ms: without a sign of life before the bar says so, and that tests of its own go on before they get a word
const small = (text) => text.charAt(0).toLowerCase() + text.slice(1);
const triesNow = (one) => work.triesOf(one, work.current(one));
const isMerge = (one) => work.current(one).plan.role === 'ae';
const secs = (from, to) => Math.max(0, (to - from) / 1000);
const landing = (one, more) => (isMerge(one) ? work.landingOf(one, { down: more.down }) : []);
const goes = (one, more) => landing(one, more).findIndex((step) => ['going', 'halfway', 'failed'].includes(step.how));
/** The tests that somebody runs who isn't ae, once it's more than a moment. */
const own = (more) => (more.tests && more.at - more.tests >= CALM ? more.tests : 0);

/** How it is: as `stands` says, and besides that `quiet` if nothing was heard for a while, `turn` and `done`. */
export function howIs(one, more) {
  if (one.task.state === 'done' && one.task.tidied) return 'done';
  const { how } = work.stands(one, work.current(one), more), last = triesNow(one).at(-1);
  if (one.task.state === 'done') return more.down ? 'cut' : 'going';
  if (how !== 'going') return how;
  if (!one.checking && work.waitsIn(one, true) && work.onlyTests(one)) return 'turn';
  return !isMerge(one) && last?.state === 'going' && !more.tests && more.heard && more.at - more.heard > QUIET ? 'quiet' : 'going';
}
/** Nobody is at it, so its bar doesn't move. */
export const isStill = (how) => ['stopped', 'cut', 'limit', 'off', 'quiet'].includes(how);

/** How long somebody was at this stage by now, in seconds, without the time in between. */
function gone(one, { at }) {
  const last = triesNow(one).at(-1);
  return work.spent(one, work.current(one)) + (last && (last.state === 'going' || !last.ended) ? secs(Date.parse(last.began), at) : 0);
}
/** What has to be fixed, and what the builder is done with: { all, done, left }. */
export function fixes(one) {
  const stage = work.current(one), all = stage.plan.shows.includes('answered') ? work.toFix(one, stage) : [];
  const how = (finding) => (finding.state === 'open' ? work.tickOf(one, finding)?.state || '' : finding.state);
  return { all: all.map((finding) => ({ finding, how: how(finding) })), done: all.filter(how).length, left: all.some((finding) => how(finding) === 'left') };
}
/** How many tests failed that are being put right: 0 if they didn't say, null if none did. */
function broken(one) {
  const ran = !fixes(one).all.length && triesNow(one).length > 0 && work.gotBroken(one, work.current(one));
  return ran && !ran.data.cut ? work.counts(ran)?.failed || 0 : null;
}
const dots = (seconds) => ({ kind: 'dots', n: Math.floor(seconds / 60) });

/** What the tiny bar shows: `run` is one track for many tests, `parts` a piece for each thing to do, `dots` only the
 *  minutes. Null if there's nothing to show. */
export function far(one, more) {
  const how = howIs(one, more), { checking } = one;
  if (['asks', 'turn', 'refused', 'done', 'ended'].includes(how)) return null;
  if (checking) return checking.count?.all ? { kind: 'run', n: Math.min(checking.count.n, checking.count.all), all: checking.count.all } : dots(ranFor(one, more));
  const steps = landing(one, more);
  if (steps.length) {
    const { github } = one.landing;
    return { kind: 'parts', parts: steps.map((step) => (['done', 'skipped'].includes(step.how) ? 1 : step.id === 'github' && step.how === 'going' && github?.all ? github.passed / github.all : 0)) };
  }
  const { all } = fixes(one);
  return all.length ? { kind: 'parts', parts: all.map((each) => Number(Boolean(each.how))) } : dots(gone(one, more));
}
const ranFor = (one, { at }) => one.checking.seconds + (one.asked ? secs(one.asked, at) : 0);

const designs = ({ task: { agreed: { count, change } } }) => (change && count === 1 ? `Version ${change.version}` : many(count, 'design'));
/** The stage by itself. */
export function nameOf(one, more) {
  const stage = work.current(one);
  if (work.isDesign(one)) return designs(one);
  const failed = broken(one), name = work.nameOf(stage.name);
  return isMerge(one) || failed === null || isStill(howIs(one, more)) ? name : `${name}, as ${failed ? `${many(failed, 'test')} failed` : 'tests failed'}`;
}
/** Its line in the bar, below its name. */
export function stageOf(one, more) {
  const how = howIs(one, more), name = nameOf(one, more), { turn } = one.task;
  if (how === 'done') return ['yes', 'kept'].includes(one.task.tidied) ? 'Merged' : 'Merged, not tidied up';
  if (how === 'asks') return 'Needs you';
  if (how === 'turn') { const [, first] = /until (".+") is /.exec(turn?.words || '') || []; return first ? `Waits for ${first}` : one.next.do === 'trying' ? 'Waits for the checks' : one.next.do === 'flow' ? 'Waits for its flow' : work.waitsIn(one, true) ? 'Tests, wait their turn' : 'Waits its turn'; }
  if (how === 'quiet') return `Nothing heard for ${work.about(secs(more.heard, more.at))}`;
  if (how === 'refused') return 'You said no';
  if (one.review && ['going', 'limit'].includes(how)) return one.review.row;
  const after = { stopped: 'stopped by you', cut: 'stopped', limit: more.until ? `waits until ${more.until}` : 'waits for the limit', off: 'as work is off', ended: 'ended' }[how];
  if (after) return `${name}, ${after}`;
  if (work.onlyTests(one)) return 'Tests';
  return one.checking || own(more) ? `${name} + tests` : name;
}

const minutes = (seconds) => (seconds < 60 ? 'less than a minute' : many(Math.floor(seconds / 60), 'minute'));
const number = (n) => n.toLocaleString('en-GB');
const of = ({ n, all, about }) => `${number(n)} of ${about ? 'about ' : ''}${number(all)}`;
const fixed = ({ all, done, left }) => `${done} of ${all.length} ${left ? 'done' : 'fixed'}`; // it can leave one as it is
/** What goes on, with how far it is. */
function doing(one, more) {
  const stage = work.current(one), { checking } = one, only = work.onlyTests(one), last = triesNow(one).at(-1);
  if (checking) {
    const tests = checking.count?.all ? `tests running: ${of(checking.count)}` : `tests running for ${minutes(ranFor(one, more))}. They don't say how many`;
    return only ? (stage.plan.shows.includes('review') && last ? `The reviewer is done, ${tests}` : `T${tests.slice(1)}`) : `${work.nowDoing(one, stage)}, ${tests}`;
  }
  const steps = landing(one, more), at = goes(one, more), todo = fixes(one), failed = broken(one);
  if (isMerge(one)) {
    const { github } = one.landing || {}, now = work.nowDoing(one, stage);
    return at < 0 ? now : steps[at].id === 'github' && github?.all ? `${now}, GitHub's checks: ${github.passed} of ${github.all}` : `${now}, step ${at + 1} of ${steps.length}: ${steps[at].short}`;
  }
  if (!last) return `${work.isDesign(one) ? 'The designer' : `The ${small(work.nameOf(stage.name))}`} is about to begin`;
  const what = todo.all.length ? fixed(todo) : `${failed === null ? (work.isDesign(one) ? `Making ${small(designs(one))}` : work.nowDoing(one, stage)) : failed ? `Fixing ${many(failed, 'failed test')}` : 'Fixing what failed in the tests'}, ${minutes(gone(one, more))} in`;
  return `${what}${own(more) ? `. Tests running for ${minutes(secs(own(more), more.at))}` : ''}`;
}
/** What it had got to, once nobody is at it. */
function there(one, more) {
  const { checking } = one, todo = fixes(one), at = goes(one, more);
  return checking?.count?.all ? `at ${of(checking.count)} tests` : at >= 0 ? `at step ${at + 1} of ${landing(one, more).length}` : todo.all.length ? `with ${fixed(todo)}` : triesNow(one).length ? `${minutes(gone(one, more))} in` : 'before it began';
}
const LIMIT = { claude: 'Claude', codex: 'Codex' };
/** What the tiny bar means, in a few words, for whoever points at it. */
export function detail(one, more) {
  const how = howIs(one, more), { turn, tidied, ended } = one.task;
  if (how === 'asks') return work.headOf(more.question, one, more.tools);
  if (how === 'done') return `Merged${ended ? ` at ${more.clock(Date.parse(ended))}` : ''}. ${{ yes: 'All is tidied up', kept: 'You kept its folder' }[tidied] || 'Its folder is still there'}`;
  if (how === 'turn') { const [, why] = /, as (both .+?)\.?$/.exec(turn?.words || '') || []; return why ? `${why.charAt(0).toUpperCase()}${why.slice(1)}, so they go one after the other` : work.waitsIn(one, Boolean(work.waitsIn(one, true))) || work.stands(one, work.current(one), more).words; }
  if (how === 'refused') return 'You said no. Nothing was merged';
  if (how === 'ended') return 'You ended this work';
  const why = { stopped: 'Stopped by you', cut: 'Stopped, as ae isn\'t running', off: 'Stands still, as work is off in this project', limit: `Waits for ${LIMIT[triesNow(one).at(-1)?.tool] || 'a'}${LIMIT[triesNow(one).at(-1)?.tool] ? '\'s' : ''} usage limit` }[how];
  if (why) return `${why}, ${there(one, more)}`;
  return `${doing(one, more)}${how === 'quiet' ? `. Nothing heard for ${minutes(secs(more.heard, more.at))}: it takes long, or it hangs` : ''}`;
}
/** The same where there's room for a sentence: how it stands, for whoever is opened. */
export function lineOf(one, more) {
  const how = howIs(one, more), todo = fixes(one), { checking } = one;
  if (['done', 'asks', 'turn', 'refused', 'ended'].includes(how) || isStill(how)) return how === 'turn' ? `${stageOf(one, more)}. ${detail(one, more)}.` : `${detail(one, more)}.`;
  if (checking?.count?.all) return `${stageOf(one, more)}. ${work.far(one, more.at).long}`;
  if (todo.all.length && !checking) return `${nameOf(one, more)}. ${fixed(todo)}, says the builder.${own(more) ? ` Tests running for ${minutes(secs(own(more), more.at))}.` : ''}`;
  return `${detail(one, more)}.`;
}
/** Where the number comes from, for below it. */
export function whence(one, more) {
  const shown = far(one, more), stage = work.current(one);
  if (!shown) return '';
  if (shown.kind === 'run') return work.far(one, more.at).by;
  if (shown.kind === 'parts') return isMerge(one) ? 'A piece for each step of the merge. ae sees each one end.' : `A piece for each thing that the review found.${/^fix/.test(stage.name) ? ' The next review looks whether it\'s so.' : ''}`;
  return one.checking ? 'These tests don\'t say how many have run. So there\'s no bar, only a dot for each minute.' : `Nobody can say how far ${work.isDesign(one) ? 'a design' : stage.plan.shows.includes('review') ? 'a review' : 'this'} is. So there's no bar, only a dot for each minute.`;
}

/** What goes on below a lead, for while it's folded: "2 at work, 1 stopped". */
export function short(hows) {
  const count = (...some) => hows.filter((how) => some.includes(how)).length;
  return [[count('going'), 'at work'], [count('quiet'), 'not heard'], [count('stopped', 'limit', 'refused', 'cut', 'off'), 'stopped'], [count('turn'), 'waiting']].filter(([n]) => n).slice(0, 2).map(([n, words]) => `${n} ${words}`).join(', ');
}
/** The word beside a lead: [words, cls]. `hows` is how each piece of its work is, and `trouble` what's in the way of its talk. */
export function leadIs({ asks, working, starting, trouble, fresh, draft, down, folded, hows }) {
  const need = hows.filter((how) => how === 'asks').length;
  if (asks) return ['● Needs you', 'you'];
  if (folded && need) return [`● ${need} need${need === 1 ? 's' : ''} you`, 'you'];
  if (down) return ['stopped', ''];
  if (trouble) return [trouble, trouble.startsWith('waits') ? '' : 'bad'];
  if (working) return ['thinking', ''];
  if (starting) return ['getting ready', ''];
  if (fresh) return [`${fresh} new`, 'fresh'];
  if (draft) return ['draft', ''];
  const below = folded ? short(hows) : '';
  return below ? [below, hows.includes('quiet') ? 'bad' : ''] : ['ready', ''];
}
