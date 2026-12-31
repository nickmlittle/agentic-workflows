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

/** Whether the fix is designed first and nothing is signed off yet. */
const unsigned = (flow) => Boolean(flow.design?.wanted && !flow.design.signed);

/** Whether its chat waits for the owner to sign a design off. */
export const waitsToSign = (flow) => flow.at === 'fix' && Boolean(unsigned(flow) && flow.design.set && !flow.design.making);

/** The lines under the steps, each with what can be pressed there. `bold` is how its `text` begins. */
export function notes(flow, see) {
  const step = flow.steps[see], now = atStep(flow), over = !flow.at;
  const to = { does: 'see', block: flow.steps[now].block, words: over ? 'Back to the end' : `Back to ${flow.steps[now].title}` };
  const note = (looking, text, acts = [], bold = '') => ({ looking, bold, text, acts });
  // Only "merge it" passes your check by, and the write-up says so.
  if (step.state === 'skipped' && step.block === 'check' && flow.kind === 'bug') return [];
  if (step.state === 'skipped') {
    const bold = `You skipped ${step.title}`;
    return [note(true, `${bold} on ${day(step.changed)}. It's noted.`, [{ does: 'back', block: step.block, words: 'Do it after all' }, to], bold)];
  }
  if (see < now) {
    const bold = `Looking back at ${step.title}.`;
    return [note(true, `${bold} ${over ? 'This is finished.' : `Work goes on at ${flow.steps[now].title}.`}`,
      [{ does: 'back', block: step.block, words: 'Go back to this step' }, to], bold)];
  }
  const signs = step.signs || (step.block === 'fix' && unsigned(flow));
  const out = [note(false, `${step.note}${signs ? ' It can\'t be skipped.' : ''}`,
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

/** What stands for a step that a developer reads for, until what they found does. */
function reading(step, empty) {
  const read = step.reading, fromSaid = { does: 'skip', block: step.block, words: 'Fix from what you said' };
  const doc = (title, tag, text, more = {}) => ({ title, tag, text, written: false, acts: [], ...more });
  if (step.state !== 'stuck') {
    if (read.state === 'limit') return doc('What was wrong', 'Waiting', `${read.why} It goes on once that's over.`);
    return doc('What was wrong', 'Looking', empty);
  }
  if (read.found !== false) return doc('What\'s known', 'Stuck', read.why, { acts: [{ does: 'retry', reading: read.id, words: 'Try again' }, fromSaid] });
  const { choices, pick } = read.question;
  const answers = choices.map((words) => ({ does: 'say', words, go: words === pick }));
  // What the developer says about it, and asks, is in the talk.
  return doc('What\'s known', 'Not found yet', 'It didn\'t happen here.', { lead: true, tried: read.items, acts: [...answers, fromSaid] });
}

/** Front end, and whether with a design, under Fix and Review: with the press that says otherwise, at the step the flow
 *  is at while nothing is signed off. What a review found is said beside it, so that the press is made knowingly. */
function front(flow, step) {
  const design = flow.design;
  if (!design || !['fix', 'review'].includes(step.block)) return [];
  const press = (first, words) => (flow.at === step.block && !design.signed ? { does: 'design', first, words, seen: design.seen } : null);
  if (!design.wanted) {
    return [{ aside: true, head: 'Front end, no design', text: 'It puts the screen back how it was meant to be.', link: press(true, 'It changes how it looks: design it first') }];
  }
  const why = design.found.length ? 'A review found that it changes how a screen looks or works. You sign that off before anything is built.'
    : 'You said it changes how the screen looks, so you sign that off before anything is built.';
  return [{ aside: true, head: 'Front end, with a design', text: why, link: press(false, 'It only puts it back') }];
}

/** How it was to be merged once it's fixed, with the press for the other. That can change until the merge begins. */
function choice(flow, step) {
  if (flow.kind !== 'bug' || !flow.at || flow.fix?.merging || !['fix', 'review', 'check'].includes(step.block)) return [];
  const merging = flow.mode === 'merge', words = merging ? 'Prove it to me instead' : 'Merge it instead';
  return [{ aside: true, text: `You chose "${merging ? 'merge it' : 'prove it to me'}".`, link: { does: 'mode', words, mode: merging ? 'prove' : 'merge' } }];
}

/** What stands at Fix while there's a design to sign off. */
function drawing(flow, step) {
  const { set, making } = flow.design, several = set?.keys.length > 1;
  const parts = [set
    ? { head: `With the change, version ${set.version}`, list: set.keys.map((one) => `${several ? `${one.key}, ` : ''}${one.name}: ${one.line}`) }
    : { head: 'With the change', text: step.write_up || (making ? 'The designer is drawing it.' : 'Nothing yet. Ask for a design in the talk.') }];
  const named = (words, one) => (several ? `${words} ${one.key}` : words);
  const acts = !set ? [] : [
    ...(making ? [] : set.keys.map((one) => ({ does: 'sign', words: several ? `Sign off design ${one.key}` : 'Sign off the design', yes: true, set: set.id, key: one.key }))),
    ...set.keys.map((one) => ({ does: 'try', words: several ? named('Open', one) : 'Open it to try', set: set.id, key: one.key })),
  ];
  const all = [...parts, ...front(flow, step), ...choice(flow, step)];
  return { title: 'The design', tag: making ? 'Being made' : set ? 'Waits for you' : 'Waiting', text: '', written: false, parts: all, acts };
}

/** What stands for Fix, Review and Your check once ae has made the fix, or has its ticket to show before it does. */
function fixing(flow, step) {
  const fix = flow.fix, check = step.block === 'check', now = flow.at === step.block;
  const found = flow.steps[0].reading && flow.steps[0].state === 'done' ? flow.steps[0].write_up : '';
  const doc = (title, tag, more = {}) => ({ title, tag, text: '', written: false, cause: found, parts: [], acts: [], ...more });
  if (fix.draft) {
    return doc('The ticket', 'Waits for you', {
      text: 'This project\'s tickets are on GitHub, so ae sends nothing there until you have read it. It will say:',
      parts: [{ head: fix.draft.title, pre: [fix.draft.text, fix.draft.why && `**Risky:** ${fix.draft.why}`].filter(Boolean).join('\n\n') },
        ...front(flow, step), ...choice(flow, step)],
      acts: [{ does: 'file', words: 'Make the ticket and fix it', go: true, text: fix.draft.text }],
    });
  }
  const parts = [{ head: 'The fix', list: fix.changed, none: step.write_up || 'Nothing yet. This fills in as the fix is made.' }];
  if (check) parts.push({ head: 'What to try', list: fix.to_try });
  parts.push({ head: 'Not checked', list: fix.unchecked });
  parts.push({ head: 'Different from the design', list: fix.differs });
  if (check && fix.pull_request) parts.push({ head: 'The pull request will say', pre: fix.pull_request });
  if (check && fix.merge && fix.asked_why) parts.push({ head: 'Why it asks', text: fix.asked_why });
  if (check && fix.merge) parts.push({ head: 'Before it merges', text: fix.merge.question });
  else if (fix.asks) parts.push({ head: 'ae asks you about it on Now', text: fix.asks });
  if (fix.waits) parts.push({ head: 'It waits', text: fix.waits });
  if (!fix.done) parts.push(...front(flow, step), ...choice(flow, step));
  const acts = [];
  if (check && now && !fix.done) {
    if (fix.merge) acts.push({ does: 'merge', words: fix.merge.label, go: true, decision: fix.merge.decision, choice: fix.merge.choice });
    acts.push({ does: 'wrong', words: 'Still wrong' });
  }
  if (fix.done) {
    if (flow.steps[3].state === 'skipped') parts.push({ aside: true, text: 'Your check was skipped: you chose "merge it". It\'s noted in this talk.' });
    return doc('What happened', 'Merged', { parts, acts: flow.at ? [] : [{ does: 'wrong', words: 'It\'s still wrong' }] });
  }
  const title = check ? 'Try it' : 'The change';
  return doc(title, check && fix.merge ? 'Waits for you' : fix.waits ? 'Waiting' : '', { parts, acts });
}

const BUSY = { bug: { investigate: 'The developer is making it happen' } };

/** What the talk says while a developer reads for the step it's at. Empty for none. */
export function atWork(flow) {
  const step = flow?.steps.find((one) => one.block === flow.at);
  return step?.reading?.state === 'going' ? BUSY[flow.kind]?.[step.block] || '' : '';
}

/** Who the box says it's to, and its hint: the developer at a step that's read for, and the lead at your check. */
export function box(flow) {
  if (flow?.at === 'fix' && unsigned(flow) && flow.design.set) return { to: 'Designer', hint: 'Say what to change' };
  if (flow?.at === 'check' && flow.fix) return { to: 'Lead', hint: 'Say if it\'s still wrong' };
  if (!BUSY[flow?.kind]?.[flow.at]) return null;
  const step = flow.steps.find((one) => one.block === flow.at);
  return { to: 'Developer', hint: step.state === 'stuck' && step.reading?.found === false ? 'Say what you saw' : 'Say something' };
}

/** A new feature's interview: what's agreed and still open so far, the front or back end mark with why, and the
 *  owner's press that goes on. */
function interview(flow, step) {
  const now = flow.at === step.block, back = flow.face === 'back', unsettled = flow.still_open?.length || 0;
  const signs = back ? 'So you sign off a worked example.' : 'So you sign off a design before anything else happens.';
  const parts = [
    { head: 'Agreed', list: flow.agreed },
    { head: 'Still open', list: flow.still_open || [], none: flow.still_open ? 'Nothing.' : '' },
    flow.face ? { mark: true, head: back ? 'Back end only' : 'Front end', text: `${flow.face_why} ${signs}`,
      link: flow.at ? { does: 'face', face: back ? 'front' : 'back', words: `Change to ${back ? 'front end' : 'back end only'}` } : null }
      : { mark: true, head: '', text: 'Not marked front end or back end yet.' },
  ];
  const acts = now && flow.face ? [{ does: 'agree', words: back ? 'Start the example' : 'Start the design', go: flow.still_open?.length === 0 }] : [];
  const left = acts.length && unsettled ? `${unsettled === 1 ? 'One thing is' : `${unsettled} things are`} still open. You can go on anyway.` : '';
  return { title: 'So far', tag: step.state === 'skipped' ? 'Skipped' : 'The lead adds as you talk', text: step.write_up || 'Nothing yet. This fills in as you talk.',
    lead: Boolean(step.write_up), written: false, parts, acts, left };
}

/** The step's write-up, beside the talk. `cause` is what was found wrong, at the steps after. */
export function pane(flow, see) {
  const step = flow.steps[see];
  // Also when it was skipped, as this is where the mark is changed.
  if (flow.kind === 'feature' && step.block === 'interview') return interview(flow, step);
  if (step.state === 'skipped' && !(flow.fix?.done && step.block === 'check')) return { title: step.title, tag: 'Skipped', text: 'This step wasn\'t done, so there\'s nothing to show.', written: false, acts: [] };
  const [title, empty] = PANES[flow.kind]?.[step.block] || [step.title, 'Nothing yet.'];
  if (step.reading && step.state !== 'done') return reading(step, empty);
  if (flow.at === 'fix' && step.block === 'fix' && unsigned(flow)) return drawing(flow, step);
  if (flow.fix && see > 0) return fixing(flow, step);
  const found = flow.steps[0].reading && flow.steps[0].state === 'done' ? flow.steps[0] : null;
  return { title, tag: step.reading ? 'Found' : '', text: step.write_up || empty, written: Boolean(step.write_up), acts: [],
    cause: found && see > 0 ? found.write_up : '', parts: [...front(flow, step), ...choice(flow, step)] };
}
