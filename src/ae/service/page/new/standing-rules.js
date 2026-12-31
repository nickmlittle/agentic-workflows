// How one piece of work stands, and what the owner can do with it. No page in here: see `tests/test_page_standing.py`.

import { STOPPED_BY_YOU } from '../work-rules.js';

// As `homeless` of the page's kit, which these rules can't bring in: it needs a page.
const homeless = (path) => path.replace(/^\/(Users|home)\/[^/]+(?=\/|$)/, '~');

const line = (state, bold = '', words = '', buttons = []) => ({ state, bold, words, buttons });

/** What the line above the box says of a piece of work. `one` is its /api/work, and `waits` those of Now that are about
 *  it. Null while its own card asks, or before there's anything to say. A `state` of `running` has a line only where
 *  there's no builder's chat, whose header has Stop. */
export function standing(one, waits = []) {
  const { task, stages, attempts, decisions } = one;
  const going = attempts.at(-1)?.state === 'going' || Boolean(one.checking);
  const kept = task.worktree ? homeless(task.worktree) : '';
  const asked = decisions.findLast((each) => each.kind === 'work');
  if (task.state === 'dropped') return line('ended', 'You ended this work.', `Nothing was merged.${kept ? ` Its files are kept in ${kept}, on its own branch.` : ''}`);
  if (task.state === 'done') return line('merged', '', 'It\'s merged.');
  if (task.state === 'proposed' && asked?.choices?.[0] !== 'yes') return null;
  if (!one.switch && !stages.every((each) => each.plan.role === 'designer')) return line('off', '', '', ['settings', 'end']);
  if (task.held === STOPPED_BY_YOU) return line('stopped', 'You stopped it.', attempts.length ? 'Its files are kept.' : 'No builder had started.', ['carry', 'end']);
  const quiet = waits.find((each) => each.quiet)?.quiet;
  if (waits.some((each) => !each.quiet)) return null;
  if (quiet === 'refused') return line('refused', 'You said no, so nothing was merged.', 'The work waits on its own branch.', ['again', 'end']);
  if (quiet === 'limit' || one.review?.waits) return line('limit', '', '', ['stop', 'end']);
  if (task.paused) return going ? line('pausing') : line('paused', 'Paused, as you asked.', '', ['continue', 'stop', 'end']);
  if (task.turn && task.turn.for !== 'tests' && !going) return line('turn', 'Waits its turn.', `${task.turn.words} It starts by itself.`, ['stop', 'end']);
  if (task.state === 'proposed') return line('ready', '', '', ['stop', 'end']);
  return line('running');
}
