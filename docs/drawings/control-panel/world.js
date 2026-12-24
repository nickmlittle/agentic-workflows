// Invented projects and agents, and what happens to them. Nothing here is real.
'use strict';

const minutes = (n) => Date.now() - n * 60000;
const DAY = 1440;

function agent(project, name, doing, since, more = {}) {
  const role = name === 'lead' ? 'lead' : more.role || 'developer';
  return { id: `${project}/${name}`, project, name, role, doing, since: minutes(since), why: '', talk: [], next: [], ...more };
}
function project(name, more = {}) {
  return { name, started: true, used: 0, ready: 0, decide: 0, said: '', note: '', wrapped: '', remote: false, empty: false, ...more };
}

const REPOS = () => [
  project('old-maps', { started: false, about: 'changed 3 days ago' }),
  project('chess-club', { started: false, remote: true, about: 'changed last month' }),
  project('bird-log', { started: false, empty: true, about: 'no commits yet' }),
];

const PEOPLE = {
  refund: () => agent('harbor-shop', '14-refund', 'needs', 4, {
    why: 'wants to run npm test',
    talk: ['* I changed the refund screen to ask twice over 500.', '', 'Run this command?', '  npm test -- refunds', '', '  1. Yes    2. Yes, and don\'t ask again    3. No'],
    suggest: '1', next: [{ say: '* All 41 tests pass. Handing it over for review.', then: 'working' }] }),
  shopLead: () => agent('harbor-shop', 'lead', 'said', 12, {
    why: '"The search fix is reviewed. Merge it?"',
    talk: ['* The search fix is reviewed and its checks pass.', '  It finds "tea pot" when you type "teapot".', '', '  Merge it?'],
    suggest: 'Yes, merge it', next: [{ say: '* Merged, and its worktree is gone. Next is 19-emails.', then: 'working' }] }),
  tideLead: () => agent('tide-tables', 'lead', 'said', 26, {
    why: '"Which harbour should open first?"',
    talk: ['* One question before I write the next ticket:', '', '  Which harbour should open first?', '  My pick: the last one you looked at.'],
    suggest: 'Your pick', next: [{ say: '* Good. Ticket 9 is written and a developer has started.', then: 'working' }] }),
  lowTide: (doing = 'working', since = 9) => agent('tide-tables', '8-low-tide', doing, since, {
    why: doing === 'needs' ? 'wants to change package.json' : '',
    talk: ['* Low tide needs a date library.', '', 'Change package.json?', '  + "tidy-dates": "2.1.0"', '', '  1. Yes    2. No'],
    suggest: '1', next: [{ say: '* Added. Carrying on with the chart.', then: 'working' }] }),
  drawings: () => agent('recipe-box', '21-shopping-list', 'needs', 7, {
    role: 'designer', why: '3 drawings to look at', drawings: 3,
    talk: ['* Three drawings of the shopping list are ready:', '  1. By shop aisle   2. By recipe   3. One plain list', '', '  I\'d pick 1. Which one, and what would you change?'],
    suggest: 'Number 1, but with bigger ticks', next: [{ say: '* Number 1 with bigger ticks. I\'ll put that on the ticket.', then: 'working' }] }),
};
const busy = (p, name, since, more) => agent(p, name, 'working', since, { talk: ['* Reading the ticket and the code...'], suggest: 'How is it going?', next: [{ say: '* Nearly there: two tests left to write.', then: 'working' }], ...more });

const stopped = (p, name) => agent(p, name, 'stopped', 0, { talk: ['* Committed. What\'s next is on the ticket.'], next: [{ say: '* Carrying on.', then: 'working' }] });

const usual = () => [
  project('harbor-shop', { used: 1, ready: 2, decide: 1, remote: true }),
  project('tide-tables', { used: 5, ready: 1 }),
  project('recipe-box', { used: DAY, ready: 3, said: 'Import is merged. Next I\'d do the shopping list.' }),
];
const calm = () => ({
  projects: usual(),
  agents: [busy('harbor-shop', 'lead', 3), busy('harbor-shop', '15-search', 22), PEOPLE.lowTide()],
});
const withLeads = () => ({
  projects: usual(),
  agents: [PEOPLE.refund(), PEOPLE.shopLead(), busy('harbor-shop', '19-emails', 31), PEOPLE.tideLead(), PEOPLE.lowTide(), busy('recipe-box', 'lead', 2)],
});

const NOTES = {
  'harbor-shop': { note: 'Say yes to merging the search fix', stands: ['14-refund: committed. Its tests are still to run.', '15-search: reviewed. Waits for your yes to merge.', '19-emails: half done, and committed.'], pick: '15-search, as it\'s one yes from done' },
  'tide-tables': { note: 'Choose which harbour opens first', stands: ['8-low-tide: committed. The chart still needs labels.', 'Ticket 9 waits for you to choose a harbour.'], pick: '8-low-tide' },
  'recipe-box': { note: 'Start the shopping list', stands: ['Import is merged.', 'The shopping list is written up and can start.'], pick: 'the shopping list' },
};
const wrap = (p, when) => Object.assign(p, { wrapped: when, note: NOTES[p.name]?.note || 'Carry on with the next ticket' });

const TEN = ['harbor-shop', 'tide-tables', 'recipe-box', 'night-bus', 'seed-swap', 'ferry-times', 'little-library', 'choir-rota', 'lost-gloves', 'bake-sale'];
const LONG = 'community-orchestra-rehearsal-scheduler';

// What each moment starts with. `at` is where the owner is.
const MOMENTS = [
  { id: 'morning', name: 'Sitting down in the morning', want: 'You wrapped up last night, and want to carry on without working out where you were.', go: 'Start harbor-shop again. Its lead sums up and asks where to continue.',
    make: () => ({ projects: usual().map((p) => wrap(p, 'yesterday')), agents: [stopped('harbor-shop', '14-refund'), stopped('harbor-shop', '15-search'), stopped('harbor-shop', '19-emails'), stopped('tide-tables', '8-low-tide')] }) },
  { id: 'morning2', name: 'Morning, agents left running', want: 'You closed the panel last night without wrapping up.', go: 'Answer whoever is waiting, one after the other.', make: withLeads },
  { id: 'busy', name: 'Busy, and another needs you', want: 'You\'re talking to one agent. In a few seconds another one needs you.', go: 'Wait for the notice, go to that agent or back to ae, and return.', make: calm, at: 'harbor-shop/lead', later: 'tide-tables/8-low-tide' },
  { id: 'idea', name: 'An idea and nothing else', want: 'You\'ve had an idea and want it out of your head.', go: 'Write an idea down. Try it for harbor-shop, then as something new.', make: calm },
  { id: 'repo', name: 'Taking on a repo you have', want: 'You have a repo that ae hasn\'t worked on yet.', go: 'Start on old-maps. Then see how chess-club and bird-log differ.', make: calm },
  { id: 'prompt', name: 'Giving a lead a start', want: 'You know what recipe-box\'s lead should do first.', go: 'Open recipe-box\'s lead and tell it. Then try leaving that empty.', make: calm },
  { id: 'week', name: 'Back after a week', want: 'You left tide-tables a week ago and don\'t remember where you were.', go: 'Open tide-tables, see where you left it, and pick it up.',
    make: () => ({ projects: [usual()[0], usual()[2], project('tide-tables', { used: 8 * DAY, ready: 2, decide: 1, said: 'The chart works without a connection. Next you were choosing a colour for low tide.' })], agents: [busy('harbor-shop', 'lead', 3), busy('harbor-shop', '15-search', 22)] }) },
  { id: 'designs', name: 'Handed designs to look at', want: 'A designer has finished three drawings for you.', go: 'Open the drawings, come back, and tell the designer which.',
    make: () => ({ ...calm(), agents: [PEOPLE.drawings(), ...calm().agents] }) },
  { id: 'finish', name: 'Finishing for the day', want: 'You want to stop, and trust that everything is kept.', go: 'Wrap up. One agent takes longer: wait, or leave it running. Or make it need you meanwhile.', make: withLeads },
  { id: 'first', name: 'The very first run', want: 'You\'ve just installed ae. Nothing is set up.', go: 'Accept what it found, then start with a repo or an idea.',
    make: () => ({ projects: [], agents: [], first: true }) },
];
const STATES = [
  { id: 'none', name: 'Nobody needs you', make: calm },
  { id: 'one', name: 'One does', make: () => ({ ...calm(), agents: [PEOPLE.refund(), ...calm().agents] }) },
  { id: 'many', name: 'Nine do', make: () => ({
    projects: TEN.slice(0, 7).map((name, i) => project(name, { used: i * 90 })),
    agents: [PEOPLE.refund(), PEOPLE.shopLead(), PEOPLE.tideLead(), PEOPLE.lowTide('needs', 9), PEOPLE.drawings(),
      agent('night-bus', '3-timetable', 'needs', 2, { why: 'wants to delete old-times.csv' }), agent('seed-swap', 'lead', 'said', 48, { why: '"Two tickets are ready. Start both?"' }),
      agent('ferry-times', '6-alerts', 'needs', 15, { why: 'stopped: its AI tool had an error' }), agent('little-library', 'lead', 'needs', 1, { why: 'hasn\'t started. Look at its window' })] }) },
  { id: 'empty', name: 'No projects', make: () => ({ projects: [], agents: [] }) },
  { id: 'ten', name: 'Ten projects', make: () => ({
    projects: TEN.map((name, i) => project(name, { used: [1, 5, DAY, 2 * DAY, 3 * DAY, 4 * DAY, 6 * DAY, 9 * DAY, 14 * DAY, 30 * DAY][i], said: 'Everything so far is merged.' })),
    agents: [PEOPLE.refund(), ...calm().agents, busy('night-bus', 'lead', 6)] }) },
  { id: 'unknown', name: 'One ae can\'t read', make: () => ({ ...calm(), agents: [agent('recipe-box', 'lead', 'unknown', 18, { talk: ['* Which recipe site should import read first?'], suggest: 'The first one' }), ...calm().agents] }) },
  { id: 'long', name: 'Long names', make: () => ({
    projects: [project(LONG, { used: 1, said: 'Parts can be swapped now.' }), ...usual()],
    agents: [agent(LONG, '142-let-players-swap-parts-between-concerts', 'needs', 95, { why: 'wants to run a very long command that goes on past the edge of the window', talk: ['Run this command?', '  1. Yes    2. No'], suggest: '1' }), ...calm().agents] }) },
  { id: 'small', name: 'Window too small', size: '56x12', make: withLeads },
];
for (const m of STATES) Object.assign(m, { want: 'Move around and see how it holds up.', go: '' });
