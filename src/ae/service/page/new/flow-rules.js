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

const PARTS = [['goes_in', 'Goes in'], ['comes_out', 'Comes out'], ['failure', 'A failure']];
const wholeExample = (flow) => PARTS.every(([part]) => flow.example?.[part]);
const shownExample = (flow) => PARTS.filter(([part]) => flow.example?.[part]).map(([part, words]) => [words, flow.example[part]]);

/** Whether a new feature is at its design or example, where only the owner's press goes on. */
const atSignOff = (flow) => flow.kind === 'feature' && flow.at === 'design';

/** The picks of a walkthrough that have their tickets: those that are designed, signed off and built at Tickets. */
const ticketed = (flow) => (flow.spots?.picks || []).filter((one) => one.picked && one.ticket);
/** Whether the owner can sign off a pick now: its worked example is whole, or its design is there to open. */
const toSign = (one) => !one.signed && (one.face === 'back' ? PARTS.every(([part]) => one.example?.[part]) : Boolean(one.drawn && !one.drawing));

/** Whether its chat waits for the owner to sign a design or an example off. */
export function waitsToSign(flow) {
  if (flow.kind === 'walk') return flow.at === 'tickets' && ticketed(flow).some(toSign);
  if (atSignOff(flow) && flow.face === 'back') return wholeExample(flow) && !flow.to_change;
  const signs = atSignOff(flow) || (flow.at === 'fix' && unsigned(flow));
  return Boolean(signs && flow.design?.set && !flow.design.making);
}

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
  const turned = flow.turned && atSignOff(flow) && step.block === 'design';
  const out = [turned ? note(true, 'Back at Design. It was marked back end only, and it needs a screen change.', [], 'Back at Design.')
    : note(false, `${step.note}${signs ? ' It can\'t be skipped.' : ''}`,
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
  feature: {
    buildable: ['Can it be built', 'Nothing yet.'],
  },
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

/** What stands at Can it be built until a developer has looked, or while there's a question about what was signed. */
function buildable(flow, step) {
  const read = step.reading, signed = flow.face === 'back' ? 'example' : 'design';
  const doc = (tag, text, more = {}) => ({ title: 'Can it be built', tab: 'The look', tag, text, written: false, parts: [], acts: [], ...more });
  if (step.state !== 'stuck') {
    if (read.state === 'limit') return doc('Waiting', `${read.why} It goes on once that's over.`);
    return doc('Being checked', `Nothing for you yet. You only hear what would change your ${signed}.`);
  }
  if (!read.found) return doc('Stuck', read.why, { acts: [{ does: 'retry', reading: read.id, words: 'Try again' }] });
  const { ask, choices, pick } = read.question;
  const text = [read.summary, pick && `**Recommended:** ${pick}.`].filter(Boolean).join('\n\n');
  return doc('Waits for you', '', { tab: 'The question', parts: [{ head: ask, text }],
    acts: choices.map((words) => ({ does: 'choose', words, choice: words, reading: read.id, go: words === pick })) });
}

/** Front end, and whether with a design, under Fix and Review: with the press that says otherwise, at the step the flow
 *  is at while nothing is signed off. What a review found is said beside it, so that the press is made knowingly. */
function front(flow, step) {
  const design = flow.design;
  if (flow.kind !== 'bug' || !design || !['fix', 'review'].includes(step.block)) return [];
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

/** The designs of a version, one to a line, and the presses on them: to sign one off, if `signs`, and to open each. */
function drawn(set, head, signs) {
  const several = set.keys.length > 1;
  const part = { head, list: set.keys.map((one) => `${several ? `${one.key}, ` : ''}${one.name}: ${one.line}`) };
  const acts = [
    ...(signs ? set.keys.map((one) => ({ does: 'sign', words: several ? `Sign off design ${one.key}` : 'Sign off the design', yes: true, set: set.id, key: one.key })) : []),
    ...set.keys.map((one) => ({ does: 'try', words: several ? `Open ${one.key}` : 'Open it to try', set: set.id, key: one.key })),
  ];
  return { part, acts };
}

const undrawn = (step, making) => step.write_up || (making ? 'The designer is drawing it.' : 'Nothing yet. Ask for a design in the talk.');

/** What stands at Fix while there's a design to sign off. */
function drawing(flow, step) {
  const { set, making } = flow.design;
  const its = set && drawn(set, `With the change, version ${set.version}`, !making);
  const parts = [its ? its.part : { head: 'With the change', text: undrawn(step, making) }];
  const acts = its ? its.acts : [];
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

/** A walkthrough's screens, which ae pictures itself once a developer has named them: see `ae.service.pictures`. */
function walking(flow, step) {
  const taken = flow.walk, read = step.reading, now = flow.at === step.block;
  const doc = (tag, text, more = {}) => ({ title: 'Screenshots', tag, text, written: false, parts: [], acts: [], ...more });
  if (now && step.state === 'stuck') return doc('Stuck', read.why || read.summary, { acts: [{ does: 'retry', reading: read.id, words: 'Try again' }] });
  if (!taken) {
    if (read?.state === 'limit') return doc('Waiting', `${read.why} It goes on once that's over.`);
    return doc('', read ? 'The developer is choosing which screens to picture.' : 'Nothing yet.');
  }
  const again = (words) => (now ? [{ does: 'retake', shoot: taken.id, words }] : []);
  const spots = flow.spots || { pins: [], picks: [] };
  if (taken.state === 'failed') return doc('', `No pictures. ${taken.why}`, { acts: again('Try again') });
  if (taken.state !== 'done') {
    const count = taken.screens.length === 1 ? '1 screen' : `${taken.screens.length} screens`;
    return doc(flow.paused ? 'Paused' : '', `Taking pictures of ${count}.`);
  }
  const some = taken.screens.some((one) => one.picture), picked = spots.picks.filter((one) => one.picked).length;
  const screens = taken.screens.map((screen) => {
    const pins = spots.pins.filter((pin) => pin.screen === screen.name).map((pin, i) => ({ ...pin, n: i + 1 }));
    return { ...screen, pins, marked: pins.length, parts: pins.flatMap((pin) => suggested(spots, pin, now)) };
  });
  const choose = { does: 'walked', words: picked ? `Choose, ${picked} picked` : 'Choose', go: picked > 0 };
  return doc('', step.write_up, { pictures: { task: taken.task, screens, shoot: now ? taken.id : '' },
    acts: [...again(some ? 'Take again' : 'Try again'), ...(now && some ? [choose] : [])] });
}

const pickIt = (one) => ({ does: 'pick', words: one.picked ? 'Picked' : 'Left out', pick: one.id, picked: !one.picked, pressed: one.picked });

/** What was suggested about one spot, under its screen. */
function suggested(spots, pin, now) {
  const its = spots.picks.filter((one) => one.pin === pin.id);
  const none = { reading: 'The designer and developer are looking at it.', limit: `${pin.why} It goes on once that's over.`,
    stuck: pin.why }[pin.state] || (its.length ? '' : 'Nothing was suggested here. Say what\'s wrong with it.');
  const retry = now && pin.state === 'stuck' ? [{ does: 'pin_again', words: 'Try again', pin: pin.id }] : [];
  return [{ head: `Spot ${pin.n}`, none, acts: retry, alone: true },
    ...its.map((one) => ({ text: one.text, acts: now && !one.begun ? [{ ...pickIt(one), words: one.picked ? 'Picked' : 'Pick' }] : [] }))];
}

const ends = (one) => (one.face === 'front' ? 'Front end' : 'Back end only');
const toWalk = (words) => ({ does: 'walk_back', words });

/** What was picked at a walkthrough, with the end that each is, and the press that makes their tickets. */
function choosing(flow) {
  const { picks = [], tickets } = flow.spots || {}, now = flow.at === 'pick';
  const count = picks.filter((one) => one.picked).length, several = count === 1 ? 'ticket' : 'tickets';
  const parts = picks.map((one) => ({ head: one.text, text: `${one.screen}. ${ends(one)}${one.begun ? '. Building has begun.' : ''}`,
    acts: now && !one.begun ? [pickIt(one)] : [],
    link: now && !one.ticket ? { does: 'pickface', words: `Change to ${one.face === 'front' ? 'back end only' : 'front end'}`,
      pick: one.id, face: one.face === 'front' ? 'back' : 'front' } : null }));
  if (now && count) parts.push({ head: 'The tickets will say', pre: tickets });
  const acts = !now ? [] : count ? [{ does: 'tickets', words: `Make ${count} ${several}`, yes: true, shown: tickets }] : [toWalk('Back to the walkthrough')];
  return { title: 'Your pick', tag: `${count} picked`, text: count ? '' : 'Nothing picked yet.', written: false, parts, acts };
}

/** How far one pick is, in a few words. */
function far(one) {
  if (one.work === 'done') return 'Built';
  if (one.building) return 'Building';
  if (one.signed) return 'Signed off';
  if (one.face === 'back') return 'An example to sign off';
  return one.drawing ? 'Being drawn' : one.drawn ? 'Waits for you' : 'A design to sign off';
}

/** A walkthrough's tickets, each with its own sign-off, which is the only thing that has it built. */
function ticketing(flow, step) {
  const picks = ticketed(flow), now = flow.at === 'tickets';
  if (!picks.length) {
    return { title: 'Tickets', tag: '', text: 'No tickets.', written: false, parts: [], acts: now ? [toWalk('Back to the walkthrough')] : [] };
  }
  const parts = picks.map((one) => {
    const part = { head: one.text, text: `${one.screen}, ticket ${one.ticket}. ${ends(one)}. ${far(one)}.` };
    if (!now || one.signed || one.work === 'done') return part;
    if (one.face === 'back') {
      return { ...part, terms: shownExample(one), acts: toSign(one) ? [{ does: 'pick_sign_example', words: 'Sign off the example', yes: true, pick: one.id, ...one.example }] : [] };
    }
    if (!one.drawn) return part;
    const its = drawn(one.drawn, '', !one.drawing);
    return { ...part, list: its.part.list, acts: its.acts.map((act) => (act.does === 'sign' ? { ...act, does: 'pick_sign', pick: one.id } : act)) };
  });
  if (step.write_up) parts.push({ none: step.write_up });
  const waits = picks.filter((one) => !one.signed && one.work !== 'done');
  const undrawn = picks.filter((one) => one.face === 'front' && !one.design).length;
  const acts = !now ? [] : [
    ...(undrawn ? [{ does: 'draw', words: `Start on the ${undrawn === 1 ? 'design' : 'designs'}`, go: true }] : []),
    ...(picks.some((one) => one.building || one.work === 'done') ? [] : [{ does: 'untickets', words: 'Undo' }]),
    toWalk('Keep walking through')];
  const tag = picks.every((one) => one.work === 'done') ? 'Built' : picks.some((one) => one.building) ? 'Building'
    : waits.some(toSign) ? 'Waits for you' : 'In the backlog';
  return { title: 'Tickets', tag, text: waits.length ? 'Nothing is built until you sign it off.' : '', written: false, parts, acts };
}

const BUSY = { walk: { walk: 'The developer is choosing the screens' }, bug: { investigate: 'The developer is making it happen' }, feature: { buildable: 'A developer is checking it can be built',
  plan: 'The developer is writing the build plan', review: 'Someone new is reading the plan', check: 'A developer is trying it' } };
// What's said at these goes to the lead, as the plan's writer and reader, and who tries it, are told nothing of the talk.
const UNTOLD = ['plan', 'review', 'check'];

/** What the talk says while a developer reads for the step it's at. Empty for none. */
export function atWork(flow) {
  if (flow?.kind === 'walk' && ['walk', 'pick'].includes(flow.at) && flow.spots?.pins.some((one) => one.state === 'reading')) {
    return 'The designer and developer are looking at that spot';
  }
  const step = flow?.steps.find((one) => one.block === flow.at);
  return step?.reading?.state === 'going' ? BUSY[flow.kind]?.[step.block] || '' : '';
}

/** Who the box says it's to, and its hint: the developer at a step that's read for, and the lead at your check. `pin` is
 *  the spot of a walkthrough that's open, if one is. */
export function box(flow, pin) {
  if (pin) return { to: 'Designer and developer', hint: 'What\'s wrong with it?' };
  if (flow && atSignOff(flow) && flow.face === 'back') return { to: 'Lead', hint: 'Say what\'s wrong with it' };
  if (flow && (atSignOff(flow) || (flow.at === 'fix' && unsigned(flow))) && flow.design?.set) return { to: 'Designer', hint: 'Say what to change' };
  if (flow?.at === 'check' && flow.fix) return { to: 'Lead', hint: 'Say if it\'s still wrong' };
  // With the screens in front of them, what the owner says is to the lead.
  if (flow?.kind === 'walk' && flow.steps.find((one) => one.block === flow.at)?.state !== 'stuck') return null;
  if (!BUSY[flow?.kind]?.[flow.at] || UNTOLD.includes(flow.at)) return null;
  const step = flow.steps.find((one) => one.block === flow.at);
  if (flow.kind === 'feature' && step.state === 'stuck' && step.reading?.found) return null; // only a press answers it
  return { to: 'Developer', hint: step.state === 'stuck' && step.reading?.found === false ? 'Say what you saw' : 'Say something' };
}

/** A new feature's screens, at Design. */
function screens(flow, step) {
  const { set, making, signed } = flow.design || {}, now = flow.at === step.block; // none before it's marked
  const its = set && drawn(set, `Version ${set.version}`, now && !making);
  const parts = [its ? its.part : { text: undrawn(step, making) }];
  if (now && set) parts.push({ none: 'Say what to change in the talk. Each round is a new version; the earlier ones are kept.' });
  // What they signed off while it was taken to need no screen is still what goes in and comes out.
  if (flow.turned && flow.example) parts.push({ terms: shownExample(flow) });
  const tag = making ? (set ? 'The designer is changing it' : 'Being made')
    : !now ? (signed ? 'You said it\'s right' : '') : set ? `Version ${set.version}, waits for you` : 'Waiting';
  return { title: flow.turned ? 'The screen' : 'The screens', tag, text: '', written: false, parts, acts: its ? its.acts : [] };
}

/** The worked example of work that's back end only, at Example. The press signs what's shown here. */
function example(flow, step) {
  const now = flow.at === step.block, whole = wholeExample(flow), terms = shownExample(flow);
  const missing = PARTS.filter(([part]) => !flow.example?.[part]).map(([, words]) => words.toLowerCase());
  const parts = terms.length ? [{ terms }] : [{ text: 'Nothing yet. The lead writes one example: what goes in, what comes out, and one failure.' }];
  if (flow.to_change) {
    parts.push({ none: `You chose “${flow.to_change}”, so the lead writes it again with that. You sign off the new one.` });
  } else if (now && whole) parts.push({ none: 'Say what\'s wrong in the talk. Nothing goes on until you sign it off.' });
  else if (now && terms.length) parts.push({ none: `Still missing: ${missing.join(', ')}. It can't be signed off without all three.` });
  const acts = !now ? [] : flow.to_change ? [{ does: 'say', words: `Write it again with: ${flow.to_change}` }] : whole ? [{ does: 'sign_example', words: 'Sign off the example', yes: true, ...flow.example }]
    : [{ does: 'say', words: 'Write the example' }];
  const tag = now ? (flow.to_change ? 'Being written again' : whole ? 'Waits for you' : 'Not written yet') : flow.example_signed ? 'You signed it off' : '';
  return { title: 'Worked example', tab: 'The example', tag, text: '', written: false, parts, acts };
}

/** A new feature's interview: what's agreed and still open so far, the front or back end mark with why, and the
 *  owner's press that goes on. */
function interview(flow, step) {
  const now = flow.at === step.block, back = flow.face === 'back', unsettled = flow.still_open?.length || 0;
  const signs = back ? 'So you sign off a worked example.' : 'So you sign off a design before anything else happens.';
  const stays = flow.turned ? ' It can\'t be made back end only: the developer found a screen change.' : '';
  const parts = [
    { head: 'Agreed', list: flow.agreed },
    { head: 'Still open', list: flow.still_open || [], none: flow.still_open ? 'Nothing.' : '' },
    flow.face ? { mark: true, head: back ? 'Back end only' : 'Front end', text: `${flow.face_why} ${signs}${stays}`,
      link: flow.at && !flow.turned ? { does: 'face', face: back ? 'front' : 'back', words: `Change to ${back ? 'front end' : 'back end only'}` } : null }
      : { mark: true, head: '', text: 'Not marked front end or back end yet.' },
  ];
  const acts = now && flow.face ? [{ does: 'agree', words: back ? 'Start the example' : 'Start the design', go: flow.still_open?.length === 0 }] : [];
  const left = acts.length && unsettled ? `${unsettled === 1 ? 'One thing is' : `${unsettled} things are`} still open. You can go on anyway.` : '';
  return { title: 'So far', tag: step.state === 'skipped' ? 'Skipped' : 'The lead adds as you talk', text: step.write_up || 'Nothing yet. This fills in as you talk.',
    lead: Boolean(step.write_up), written: false, parts, acts, left };
}

const hoursWords = (hours) => `about ${hours} ${hours === 1 ? 'hour' : 'hours'}`;

const EARLIER = 'Building began from an earlier plan or sign-off, and this one differs. Go back to Build plan, so that it\'s planned and reviewed again.';
const AGAIN = 'Building has begun. Press “Start building” to go on with this plan.';

/** "Start building", where building can begin: the only press that makes tickets and starts builders. It says which
 *  plan and sign-off were shown. */
const starts = (flow) => ({ does: 'start', words: 'Start building', go: true, seen: flow.plan.seen });

const COLUMNS = [['lined', 'Lined up', 'Nothing waits.'], ['building', 'Building', 'Nothing is being built.'],
  ['review', 'In review', 'Nothing in review.'], ['merged', 'Merged', 'Nothing yet.']];

/** What a ticket's line says under Build. */
function status(one) {
  if (one.column === 'merged') return 'Merged';
  if (one.state === 'waits') return 'Waits for you';
  if (['stuck', 'paused', 'queued', 'stopped'].includes(one.state)) return one.why;
  if (one.column === 'lined') return 'Waits its turn';
  return one.name === 'Build' ? 'Building' : one.name;
}

/** A started feature's Build: each ticket in the column that it's at. */
function building(flow, step) {
  const { tickets, why, failed } = flow.build;
  const columns = COLUMNS.map(([key, name, none]) => ({ name, none, items: tickets.filter((one) => one.column === key).map((one) => ({
    number: one.number, title: one.title, status: status(one), stuck: one.state === 'stuck', chat: one.chat,
    along: key === 'merged' || !one.of || !one.chat ? null : Math.round((100 * one.step) / one.of) })) }));
  const other = flow.started && !flow.started.same && flow.at === step.block;
  const acts = failed && !other && flow.at === step.block ? [{ does: 'start', words: 'Try again', seen: flow.plan?.seen }] : [];
  return { title: 'Build', tag: '', text: why, written: false, columns, parts: other ? [{ none: EARLIER }] : [], acts };
}

/** A new feature's Your check: a developer tries it first, then the owner says of each thing whether it works. */
function trying(flow, step) {
  const read = step.reading, now = flow.at === step.block, marks = flow.check?.marks || {};
  const doc = (tag, text, more = {}) => ({ title: 'Try it', tag, text, written: false, parts: [], acts: [], ...more });
  if (now && step.state === 'stuck') return doc('Stuck', read.why, { acts: [{ does: 'retry', reading: read.id, words: 'Try again' }] });
  if (now && read?.state === 'limit') return doc('Waiting', `${read.why} It goes on once that's over.`);
  if (!read || read.state !== 'done') return doc('Being tried', 'A developer is trying it against what you signed off. Then you do.');
  const items = read.items || [], wrong = now && Object.values(marks).includes('not');
  const tries = items.map((text, i) => ({ text, n: String(i), reading: read.id, mark: marks[i] || '', open: now }));
  const count = items.length === 1 ? '1 thing to try.' : `${items.length} things to try.`;
  // What isn't right becomes a ticket each, and they're planned and built with the rest.
  const nots = Object.values(marks).filter((one) => one === 'not').length;
  const next = wrong ? { does: 'make', words: nots === 1 ? 'Make the ticket and build' : `Make ${nots} tickets and build`, go: true, reading: read.id }
    : { does: 'right', words: 'It\'s right, finish', yes: true, reading: read.id };
  return doc(now ? 'Waits for you' : 'Finished', now ? (items.length ? count : 'Try it.') : 'Finished.', { lead: true, tries, acts: now ? [next] : [] });
}

/** A new feature's build plan, at Build plan and Plan review: being written or read, stuck, or there to read. Also at
 *  Build if Plan review was skipped, until building starts. */
function planned(flow, step) {
  const plan = flow.plan, read = step.reading, reviewing = step.block === 'review', now = flow.at === step.block;
  const title = reviewing ? 'Plan review' : step.block === 'build' ? 'Build' : 'Build plan';
  const doc = (tag, text, more = {}) => ({ title, tab: 'The plan', tag, text, written: false, parts: [], acts: [], ...more });
  if (now && step.state === 'stuck') return doc('Stuck', read.why, { acts: [{ does: 'retry', reading: read.id, words: 'Try again' }] });
  if (now && read?.state === 'limit') return doc('Waiting', `${read.why} It goes on once that's over.`);
  const done = !reviewing || !now || plan?.reviewed;
  if (!plan) return doc(read ? 'Being written' : 'Nothing yet', read ? 'The developer is writing the tickets from what you signed off.' : 'Nothing yet.');
  const count = plan.tickets.length;
  // Each with its text, which the press approves and the tracker gets.
  const list = plan.tickets.map((one) => ({ ticket: true, head: `${one.number}. ${one.title}`, text: [one.text, [
    one.files.join(', '), one.after.length ? `after ${one.after.join(', ')}` : '', one.level === 'risky' ? 'risky' : '',
    one.spike ? 'spike' : '', ...one.marks].filter(Boolean).join(' · ')].filter(Boolean).join('\n\n') }));
  // The tracker gets it with the tickets, so it's read before the press.
  const outcome = plan.outcome ? [{ head: 'Outcome', text: plan.outcome }] : [];
  const changed = done && plan.findings.length ? [{ head: 'Changed after the review', list: plan.findings }] : [];
  const ready = now && (reviewing ? plan.reviewed : step.block === 'build'), other = flow.started && !flow.started.same;
  const asks = (plan.reviewed || ready) && plan.asks.length ? [{ head: 'This changes what you approved', list: plan.asks },
    { none: 'Say what you think in the talk, or go back to an earlier step.' }] : [];
  const tag = !done ? (plan.fixing ? 'Being fixed' : 'Being reviewed')
    : plan.reviewed ? (asks.length ? 'Waits for you' : 'Reviewed') : 'Written';
  return doc(tag, `${count} ${count === 1 ? 'ticket' : 'tickets'}, in this order. ${hoursWords(plan.hours)[0].toUpperCase()}${hoursWords(plan.hours).slice(1)}.`,
    { lead: true, parts: [...asks, ...outcome, ...list, ...changed, ...(ready && other ? [{ none: AGAIN }] : [])], acts: ready ? [starts(flow)] : [] });
}

/** Your check's practice copy: where it's opened, or why there's none and how to run it. See `ae.service.pictures`. */
function practice(copy) {
  const head = 'Practice copy';
  if (copy.state === 'starting') return { head, text: 'ae is starting one.' };
  if (copy.state === 'up') {
    return { head, open: { url: copy.url, words: 'Open the practice copy' },
      text: `It runs commit ${copy.commit} on a copy of your data, so what you do in it changes nothing real.\n\n`
        + 'It opens in your own browser, which ae doesn\'t hold: a script in its page could send that data, which is your real data, anywhere. '
        + 'Your browser also sends it the cookies that other apps on 127.0.0.1 have set.' };
  }
  return { head: 'No practice copy', text: [copy.why, copy.how].filter(Boolean).join('\n\n'), acts: [{ does: 'copy_again', words: 'Try again' }] };
}

/** The step's write-up, beside the talk, and at your check where its practice copy is. */
export function pane(flow, see) {
  const shown = written(flow, see);
  return flow.copy && flow.at === 'check' && flow.steps[see].block === 'check' ? { ...shown, copy: practice(flow.copy) } : shown;
}

/** `cause` is what was found wrong, at the steps after. */
function written(flow, see) {
  const step = flow.steps[see];
  // Also when it was skipped, as this is where the mark is changed.
  if (flow.kind === 'feature' && step.block === 'interview') return interview(flow, step);
  if (flow.kind === 'feature' && step.block === 'design') return flow.face === 'back' ? example(flow, step) : screens(flow, step);
  if (flow.kind === 'feature' && ['plan', 'review'].includes(step.block) && step.state !== 'skipped' && (flow.plan || step.reading)) return planned(flow, step);
  if (flow.kind === 'feature' && step.block === 'build' && flow.build) return building(flow, step);
  if (flow.kind === 'feature' && step.block === 'build' && flow.at === 'build' && !flow.started && flow.plan) return planned(flow, step);
  if (flow.kind === 'feature' && step.block === 'check' && step.state !== 'skipped' && (step.reading || flow.at === 'check')) return trying(flow, step);
  if (flow.kind === 'walk' && step.block === 'walk' && step.state !== 'skipped') return walking(flow, step);
  if (flow.kind === 'walk' && step.block === 'pick' && step.state !== 'skipped') return choosing(flow);
  if (flow.kind === 'walk' && step.block === 'tickets' && step.state !== 'skipped') return ticketing(flow, step);
  if (step.state === 'skipped' && !(flow.fix?.done && step.block === 'check')) return { title: step.title, tag: 'Skipped', text: 'This step wasn\'t done, so there\'s nothing to show.', written: false, acts: [] };
  const [title, empty] = PANES[flow.kind]?.[step.block] || [step.title, 'Nothing yet.'];
  if (step.reading && step.state !== 'done') return flow.kind === 'feature' ? buildable(flow, step) : reading(step, empty);
  if (flow.at === 'fix' && step.block === 'fix' && unsigned(flow)) return drawing(flow, step);
  if (flow.fix && see > 0) return fixing(flow, step);
  const found = flow.steps[0].reading && flow.steps[0].state === 'done' ? flow.steps[0] : null;
  return { title, tab: flow.kind === 'feature' && step.block === 'buildable' ? 'The look' : '', tag: step.reading ? (flow.kind === 'feature' ? 'Checked' : 'Found') : '', text: step.write_up || empty, written: Boolean(step.write_up), acts: [],
    cause: found && see > 0 ? found.write_up : '', parts: [...front(flow, step), ...choice(flow, step)] };
}
