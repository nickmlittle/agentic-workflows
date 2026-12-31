// What a builder's chat says of the work while it builds, and after: the row of counts under the steps, and what each
// opens. No page in here: see `tests/test_page_built.py`. `one` is its /api/work.

import { many } from '../rules.js';
import * as work from '../work-rules.js';

const small = (text) => text.charAt(0).toLowerCase() + text.slice(1);
const builds = (stage) => stage?.plan.role === 'builder';
const answers = (stage) => stage?.plan.shows.includes('answered');

/** Whether a builder is at it now. */
export const atWork = (one, down = false) => !down && !work.over(one) && builds(work.current(one)) && one.attempts.at(-1)?.state === 'going';

/** How ae's own tests are. `last` is the newest run that counts, also while another goes on. */
export function tests(one, { down = false } = {}) {
  if (!work.commandOf(one)) return { kind: 'nochecks' };
  const steps = work.stepsOf(one, { down }).flat().filter((step) => step.kind === 'tests');
  const counted = new Set(steps.flatMap((step) => step.runs.map((ran) => ran.id)));
  const last = one.evidence.findLast((ran) => counted.has(ran.id));
  if (!down && one.checking) return { kind: 'running', last };
  if (!down && steps.some((step) => step.how === 'turn')) return { kind: 'waits', last };
  if (last) return { kind: last.passed ? 'passed' : last.data.cut ? 'cut' : 'failed', last };
  return { kind: atWork(one, down) ? 'building' : 'none' };
}

/** The findings. While they're being fixed, or a test fails after that, nothing about them is final: `todo`. */
export function found(one, options = {}) {
  const stage = work.current(one);
  const answering = !work.over(one) && builds(stage) && answers(stage);
  const failed = tests(one, options).kind === 'failed';
  const list = answering ? work.findingsOf(one, stage) : one.findings;
  const own = list.filter((f) => f.weight !== 'note');
  const todo = (answering || failed) && own.length > 0;
  const all = todo ? list : one.findings;
  const done = own.filter((f) => f.state !== 'open' || work.tickOf(one, f)).length;
  const fixed = all.filter((f) => f.state === 'fixed' && work.cameOf(one, f).over).length;
  return { todo, list: all, own, done, fixed };
}

/** What came of one, or what the builder says of it so far: `how` is its mark. */
export function came(one, finding, todo) {
  if (todo) {
    const tick = work.tickOf(one, finding) || (finding.state !== 'open' && { state: finding.state, came: finding.came });
    if (!tick) return { how: 'todo', words: '' };
    return { how: tick.state === 'fixed' ? 'done' : 'kept', words: `The builder says ${tick.state === 'fixed' ? 'it\'s fixed' : 'it leaves this as it is'}. ${tick.came || ''}`.trim() };
  }
  const its = work.cameOf(one, finding);
  const how = !its.over ? (finding.weight === 'note' ? 'none' : 'todo') : finding.state === 'fixed' ? 'done' : 'kept';
  return { how, words: [its.head && `${its.head}.`, its.text].filter(Boolean).join(' ') };
}

/** Which reviews found them. */
export const foundBy = (one, list) => one.stages.filter((stage) => list.some((f) => f.stage === stage.id))
  .map((stage) => `Found by ${work.toolName(stage.plan.tool)}, in the ${small(work.nameOf(stage.name))}.`);

/** The newest thing that a builder handed in, in its own words. */
export const report = (one) => one.attempts.findLast((each) => each.role === 'builder' && each.state !== 'going' && each.said?.summary)?.said || null;

/** What ae saw of the commit that passed. */
export function checkedList(one, last) {
  const saw = (kind) => one.evidence.some((each) => each.kind === kind && each.sha === last.sha && each.passed);
  const newest = one.evidence.findLast((each) => each.kind === 'look')?.sha || last.sha;
  return {
    head: `ae checked, for ${newest === last.sha ? 'the latest commit' : 'commit'} ${work.short(last.sha)}`,
    rows: [`ae ran the checks: ${work.gave(last)}`, saw('look') && 'Everything is committed, on its own branch', saw('main') && 'It still fits with main'].filter(Boolean),
  };
}

function testsCount(one, { down, narrow, now }) {
  const its = tests(one, { down }), say = (words, mark = '', bar = null) => ({ id: 'tests', words, mark, bar });
  if (its.kind === 'nochecks') return say('No checks', 'kept');
  if (its.kind === 'running') {
    const far = work.far(one, now);
    const { count } = one.checking; // a phone has room for the two numbers alone
    return say(narrow ? (count ? `${count.n}/${count.all}` : far.short) : `ae's tests: ${far.short}`, 'working', far.part);
  }
  if (its.kind === 'waits') return say(narrow ? 'Tests wait' : 'Tests wait their turn');
  if (its.kind === 'building') return say(narrow ? 'Own tests' : 'Builder\'s own tests');
  if (its.kind === 'none') return say(narrow ? 'Tests: none' : 'Tests: not run yet');
  if (its.kind === 'cut') return say(narrow ? 'Cut off' : 'Tests stopped halfway', 'kept');
  if (its.kind === 'passed') return say(narrow ? 'Passed' : 'Tests passed', 'done');
  const bad = work.counts(its.last)?.failed;
  return say(narrow ? (bad ? `${bad} failed` : 'Failed') : bad ? `${many(bad, 'test')} failed` : 'Tests failed', 'bad');
}

function filesCount(files, narrow) {
  if (files?.problem) return 'Changes can\'t be shown';
  if (!files?.files) return 'Changes';
  const number = files.files.length + (files.more || 0);
  if (!number) return 'No file changed';
  const lines = (name) => files.files.reduce((sum, f) => sum + (f[name] || 0), 0);
  return narrow ? many(number, 'file') : `${many(number, 'file')} +${lines('added')} −${lines('removed')}`;
}

/** The row: [{ id, words, mark, bar }]. `files` is what `GET files` told, or null before that. */
export function counts(one, files, { narrow = false, down = false, now } = {}) {
  if (work.isDesign(one)) return [];
  const list = [], its = found(one, { down });
  if (its.list.length) {
    const words = its.todo ? (narrow ? `Fix ${its.done}/${its.own.length}` : `To fix: ${its.done} of ${its.own.length} done`)
      : !its.own.length ? many(its.list.length, 'observation')
        : narrow ? many(its.own.length, 'finding') : `${many(its.own.length, 'finding')}, ${its.fixed} fixed`;
    list.push({ id: 'found', words });
  }
  list.push({ id: 'files', words: filesCount(files, narrow) });
  list.push(testsCount(one, { down, narrow, now }));
  if (report(one)) list.push({ id: 'report', words: narrow ? 'Report' : 'Builder\'s report' });
  return list;
}
