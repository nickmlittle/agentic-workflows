'use strict';
// Made-up projects, commands and dates.
const P = 'paint-planner';
const FOUND = { ready: 'npm ci', check: 'npm test', run: 'npm run demo', port: '8000', files: ['demo/', 'web/', 'data/rooms.db'], mine: 'data/rooms.db', main: 'main' };
const OTHERS = ['harbor-shop', 'tide-tables', 'recipe-box'];
// name, what it shows, what to try
const CASES = [
  ['ask', 'First time: the one question', 'Read what would run and what goes in the browser. Press "Yes, set it up".'],
  ['ask-app', 'The question, work already on', 'Only the app is new, so only that is asked.'],
  ['trying', 'State: working', 'ae is trying it.'],
  ['passed', 'State: done, with the picture', 'Press "That\'s not my app".'],
  ['partly', 'State: partly done', 'The app is seen. Its checks don\'t pass.'],
  ['nostart', 'State: failed, the app didn\'t start', 'Open "What it said". Press "Try again".'],
  ['nodocker', 'State: failed, Docker isn\'t running', 'Press "Try again".'],
  ['nofetch', 'State: failed, couldn\'t fetch packages', ''],
  ['checked', 'Later: checked as planning starts', 'One grey line. Open it for the picture.'],
  ['changed', 'Later: how it starts has changed', 'The old way no longer works, so a new yes is asked.'],
  ['cant', 'A laptop that can\'t take pictures', 'A warning, and planning goes on.'],
  ['noscreen', 'A project with no screen yet', 'It passes.'],
  ['now', 'On Now', 'The line that waits for you.'],
  ['set', 'Settings: a project, all well', 'No boxes to type in. Press "Have the lead look again".'],
  ['set-none', 'Settings: not set up yet', ''], ['set-asked', 'Settings: waiting for your yes', ''], ['set-trying', 'Settings: working', ''],
  ['set-failed', 'Settings: failed', ''], ['set-cant', 'Settings: can\'t on this laptop', ''], ['set-noscreen', 'Settings: no screen yet', ''],
  ['set-main', 'Settings: main branch is gone', 'The one thing asked of you here.'],
  ['general', 'Settings: General', '"How agents look at a screen" is gone.'], ['general-cant', 'Settings: General, can\'t look here', ''],
  ['tools', 'Settings: AI tools', 'Models go by the level of the work. Press "Choose them myself".'],
];
