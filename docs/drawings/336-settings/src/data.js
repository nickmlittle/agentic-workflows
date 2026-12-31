'use strict';
// Made-up projects and figures. The words of settings and questions are the app's own.
const WORK = [['everyday', 'Everyday work', 'Leads, and whoever builds. Most tickets are this.'], ['risky', 'Risky work', 'A mistake there could expose secrets, lose work or data, or merge or delete the wrong thing.'], ['reviews', 'Reviews', 'Whoever checks finished work. Left on auto, it goes by the level of the work.']];
const TOOLS = { claude: { label: 'Claude Code', models: ['auto', 'opus', 'sonnet', 'haiku'], efforts: ['auto', 'low', 'medium', 'high'], terminal: true }, codex: { label: 'Codex', models: ['auto'], efforts: ['auto', 'low', 'medium', 'high'] } };
const SCREENS = [['steer', 'they steer a browser'], ['screenshots', 'they only take screenshots'], ['none', 'none']];
const LAPTOP = {
  reviewers: 'codex,claude', review_out: 'next', tool: 'claude',
  'claude.everyday.model': 'sonnet', 'claude.everyday.effort': 'medium', 'claude.risky.model': 'opus', 'claude.risky.effort': 'high', 'claude.reviews.model': 'auto', 'claude.reviews.effort': 'auto',
  'codex.everyday.model': 'auto', 'codex.everyday.effort': 'auto', 'codex.risky.model': 'auto', 'codex.risky.effort': 'high', 'codex.reviews.model': 'auto', 'codex.reviews.effort': 'medium',
  'claude.permissions': 'ask', agents_at_once: '3', look_at_screens: 'screenshots', projects_folder: '~/Projects', mode: 'system',
};
const project = (over) => ({ stays: 'no', main: 'main', tickets: 'files', tickets_repo: '', check_command: '', page_command: '', page_address: '', page_files: '', page_setup: '', install_dependencies: 'yes', copy_env_files: 'no', lead_may_merge_small_fixes: 'no', ...over });
const PROJECTS = {
  'harbor-shop': { at: { on_github: true, may_leave: true, has_gh: true, on: { lands: 'github', into: 'main', checks: 'npm test', setup: 'npm ci' } }, values: project({ tickets: 'github', tickets_repo: 'someone/harbor-shop', check_command: 'npm test', page_command: 'npm run demo', page_address: 'http://127.0.0.1:8000/', page_files: 'demo, web', page_setup: 'npm ci' }) },
  'tide-tables': { at: { on_github: true, may_leave: true, has_gh: true }, values: project({ check_command: 'python3 check.py' }) },
  'recipe-box': { at: { may_leave: false, has_gh: true }, values: project({ stays: 'yes', check_command: 'python3 -m unittest' }) },
  'bread-times': { at: { on_github: false, may_leave: true, has_gh: true, first: true }, values: project({ stays: 'yes' }) },
  'house-move': { at: { why_not: 'It has no folder, or that isn\'t a repo in your projects folder. So there\'s nothing to set here: its tickets are files on this laptop, and the lead asks you about the rest.' }, values: project({}) },
};
// name, what it shows, what to try
const CASES = [
  ['tools', 'AI tools', 'Change who reviews, or a model. Then Save.'], ['projects', 'Projects', 'Open a project. Change "Its work" or its tickets, then Save.'], ['general', 'General', 'Light and dark counts at once.'],
  ['now', 'Getting there, from Now', 'Press "Settings" at the foot of the list, or More on a phone. Each project\'s "..." has it too.'],
  ['changed', 'State: not saved', 'The dots, the list at the foot, "Put it back".'],
  ['saving', 'State: saving', ''], ['saved', 'State: saved', ''], ['partly', 'State: saved in part', 'The laptop was saved. A project was not.'],
  ['ask', 'State: asking first, work may leave', 'Say yes, or go back.'], ['askgh', 'State: asking first, GitHub tickets', ''],
  ['wrong', 'State: a field is wrong', 'Put it right and save.'], ['elsewhere', 'State: changed elsewhere', ''],
  ['down', 'State: failed, ae is not running', 'What you changed stays. Nothing can be saved.'], ['unread', 'State: ae could not read them', ''],
  ['loading', 'State: still looking', ''], ['noprojects', 'State: no projects yet', ''], ['nofolder', 'State: a project with no folder', ''],
  ['first', 'State: no answers yet', 'Press "Use them as they are".'], ['nocodex', 'State: Codex not on this laptop', ''],
];
