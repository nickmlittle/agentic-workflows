// What a flow's chat shows of its steps. No DOM here, so that it can be tried by itself. `flow` is what `now` says of it,
// and `see` the place of the step that's being looked at.

const KINDS = { bug: 'Quick bug fix', feature: 'New feature', walk: 'App walkthrough' };
export const kindOf = (flow) => KINDS[flow.kind] || flow.kind;

/** The step it's at, or the last one once it's finished. */
export const atStep = (flow) => (flow.at ? flow.steps.findIndex((one) => one.block === flow.at) : flow.steps.length - 1);

const CLASSES = { done: 'done', now: 'now', skipped: 'skip', stuck: 'stuck', todo: '' };
const WORDS = { done: 'done', now: 'where it is', skipped: 'skipped', stuck: 'blocked', todo: 'not yet' };

export const bar = (flow, see) => flow.steps.map((step, i) => ({
  block: step.block, title: step.title, label: step.state === 'skipped' ? `${step.title}, skipped` : step.title,
  state: CLASSES[step.state], words: WORDS[step.state], reachable: i <= atStep(flow), shown: i === see,
}));

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const day = (when) => { const at = new Date(when); return `${at.getDate()} ${MONTHS[at.getMonth()]}`; };

/** The lines under the steps, each with what can be pressed there. `bold` is how its `text` begins. */
export function notes(flow, see) {
  const step = flow.steps[see], now = atStep(flow), over = !flow.at;
  const to = { does: 'see', block: flow.steps[now].block, words: over ? 'Back to the end' : `Back to ${flow.steps[now].title}` };
  const note = (looking, text, acts = [], bold = '') => ({ looking, bold, text, acts });
  if (step.state === 'skipped') {
    const bold = `You skipped ${step.title}`;
    return [note(true, `${bold} on ${day(step.changed)}. It's noted.`, [{ does: 'back', block: step.block, words: 'Do it after all' }, to], bold)];
  }
  if (see < now) {
    const bold = `Looking back at ${step.title}.`;
    return [note(true, `${bold} ${over ? 'This is finished.' : `Work goes on at ${flow.steps[now].title}.`}`,
      [{ does: 'back', block: step.block, words: 'Go back to this step' }, to], bold)];
  }
  const out = [note(false, `${step.note}${step.signs ? ' It can\'t be skipped.' : ''}`,
    flow.skippable && !over && see === now ? [{ does: 'skip', block: step.block, words: 'Skip this step' }] : [])];
  if (flow.undo && flow.undo === step.block && see === now) {
    const bold = `Back at ${step.title}.`;
    out.unshift(note(true, `${bold} The steps after it are done again. What's built stays until then.`,
      [{ does: 'undo', block: step.block, words: 'Undo' }], bold));
  }
  return out;
}

// What each step's write-up is called, and what stands there until it's written.
const PANES = {
  bug: {
    investigate: ['What was wrong', 'Nothing yet. This fills in when the cause is found.'],
    fix: ['The change', 'Nothing yet. This fills in as the fix is made.'],
    review: ['The change', 'Nothing yet. This fills in when it has been reviewed.'],
    check: ['Try it', 'Nothing to try yet.'],
  },
};

/** The step's write-up, beside the talk. */
export function pane(flow, see) {
  const step = flow.steps[see];
  if (step.state === 'skipped') return { title: step.title, tag: 'Skipped', text: 'This step wasn\'t done, so there\'s nothing to show.', written: false };
  const [title, empty] = PANES[flow.kind]?.[step.block] || [step.title, 'Nothing yet.'];
  return { title, tag: '', text: step.write_up || empty, written: Boolean(step.write_up) };
}
