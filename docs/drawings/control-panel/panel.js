// The panel itself: pages of plain lines, which prompt_toolkit could draw the same way.
'use strict';

const $ = (id) => document.getElementById(id);
const cut = (text, width) => (text.length <= width ? text : width < 4 ? text.slice(0, width) : `${text.slice(0, width - 3)}...`);
const col = (text, width) => cut(text, width - 1).padEnd(width);
const plural = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
function wrapText(text, width) {
  const lines = [''];
  for (let word of text.split(' ')) {
    while (word.length > width) { if (lines.at(-1)) lines.push(''); lines[lines.length - 1] = word.slice(0, width); word = word.slice(width); lines.push(''); }
    const last = lines.at(-1);
    if (last && last.length + 1 + word.length > width) lines.push(word); else lines[lines.length - 1] = last ? `${last} ${word}` : word;
  }
  return lines;
}
function ago(since) {
  const m = Math.max(0, Math.round((Date.now() - since) / 60000));
  if (m < 1) return 'now';
  if (m < 60) return `${m} min`;
  if (m < DAY) return `${Math.floor(m / 60)} h`;
  return m < 2 * DAY ? 'yesterday' : `${Math.floor(m / DAY)} days`;
}
const agoLong = (m) => (m < 60 ? 'today' : m < DAY ? 'today' : m < 2 * DAY ? 'yesterday' : `${Math.floor(m / DAY)} days ago`);
const dashed = (text) => text.toLowerCase().replace(/[^a-z0-9 -]/g, '').trim().replace(/[ -]+/g, '-');
const SMALL_WORDS = new Set('a an the of for to and or in on with my me i we it that this is be can could should so when where which who how what app application tool something thing people see show know let make'.split(' '));
const suggestName = (idea) => dashed(idea.split(/\s+/).filter((w) => !SMALL_WORDS.has(w.toLowerCase().replace(/[^a-z]/g, ''))).slice(0, 2).join(' ')) || 'new-idea';

let world, ui, moment;
/** A name that no agent of the project has, open or stopped. */
function freeName(project, name) { let n = 1, free = name; while (byId(`${project}/${free}`)) { n += 1; free = `${name}-${n}`; } return free; }
const look = { cols: 80, rows: 24, theme: 'dark', where: 'cmux' };

// What the world says

const byId = (id) => world.agents.find((a) => a.id === id);
const running = () => world.agents.filter((a) => a.doing !== 'stopped');
const inProject = (name) => running().filter((a) => a.project === name);
const stoppedIn = (name) => world.agents.filter((a) => a.doing === 'stopped' && a.project === name);
const leadOf = (name) => byId(`${name}/lead`);
const proj = (name) => world.projects.find((p) => p.name === name);
const isStuck = (a) => a.doing === 'needs' || a.doing === 'unknown';
const needing = () => world.agents.filter((a) => isStuck(a) || a.doing === 'said')
  .sort((a, b) => (a.doing === 'unknown') - (b.doing === 'unknown') || (a.doing === 'said') - (b.doing === 'said') || a.since - b.since);
const working = () => world.agents.filter((a) => a.doing === 'working');
const why = (a) => (a.doing === 'unknown' ? 'ae can\'t tell. Go and look' : a.why);
const mark = (a) => (a.doing === 'needs' ? '!' : a.doing === 'unknown' ? '?' : ' ');
const started = () => world.projects.filter((p) => p.started).sort((a, b) => a.used - b.used);
const wrappedUp = () => started().filter((p) => p.wrapped && p.wrapped !== 'before' && !leadOf(p.name));
function status(p) {
  const all = inProject(p.name), n = all.filter((a) => isStuck(a) || a.doing === 'said').length, w = all.filter((a) => a.doing === 'working').length;
  if (n) return `${n === 1 ? '1 needs' : `${n} need`} you${w ? `, ${w} working` : ''}`;
  if (w) return `${w} working`;
  if (all.length) return 'open, nothing under way';
  if (p.wrapped) return `wrapped up ${p.wrapped}`;
  if (p.idea) return 'an idea, not started';
  return `closed, last used ${agoLong(p.used)}`;
}
const doingWords = (a) => ({ working: `working, ${ago(a.since)}`, idle: 'waiting for your answer', needs: why(a), said: why(a), unknown: why(a) })[a.doing];

// Lines

const T = (text = '', style = '') => ({ text, style });
const R = (id, text, go, hint = '') => ({ id, text, go, hint });
const say = (text, w, style) => wrapText(text, w - 2).map((line) => T(line, style));
const back = () => R('back', 'Back', pop);

function push(name, args = {}) { ui.msg = ''; ui.stack.push({ name, args, cur: null, text: args.text || '' }); }
function pop() { ui.msg = ''; if (ui.stack.length > 1) ui.stack.pop(); }
function home(msg = '') { ui.stack = [{ name: 'home', args: {}, cur: null, text: '' }]; ui.msg = msg; }
const top_ = () => ui.stack.at(-1);

// Going somewhere else

function goTo(a) {
  if (!a) return;
  if (a.doing === 'said') { a.doing = 'idle'; a.why = ''; }
  if (ui.notice === a.id) ui.notice = null;
  ui.win = { kind: 'agent', id: a.id, typed: '' };
}
const interview = (idea) => ({ talk: [`> ${idea}`, '', '* First as a product designer. One question at a time.', '', '  Who is it for, and what are they doing when they need it?'],
  next: [{ say: '* That helps. What would they do today, without it?', suggest: 'They ask around, and forget' }, { say: '* Noted, and kept. Now as a developer:\n  Does it need to work without a connection?', suggest: 'Yes, mostly' }, { say: '* Then I have enough. You\'ll get one page to say yes to,\n  and nothing is built before that.', then: 'working' }] });
function startLead(name, { prompt = '', fresh = false, talk, next } = {}) {
  const p = proj(name), stands = NOTES[name];
  const was = p.started;
  const asks = p.idea && !prompt;
  if (asks) ({ talk, next } = interview(p.idea));
  p.started = true; p.used = 0; p.idea = '';
  let lines = talk, more = next || [{ say: '* Good. I\'ll write that up and get someone started.', then: 'working' }], suggest = asks ? 'The people I share a flat with' : 'Your pick';
  if (!lines && prompt) lines = [`> ${prompt}`, '', '* On it. One question first:', '', '  Is this for everyone who uses it, or only for you?'];
  if (!lines && stands && (p.wrapped || p.said)) {
    lines = [`* ${fresh ? 'I\'ve read the tickets.' : 'Welcome back.'} Where ${name} stands:`, ...stands.stands.map((s) => `  - ${s}`), '', `  I'd carry on with ${stands.pick}.`, '  There, somewhere else, or start on something new?'];
    suggest = 'Carry on there';
    more = [{ say: '* Opening its developer again. I\'ll tell you when it needs you.', then: 'working' }];
  }
  if (!lines) { lines = [was ? `* ${name} has nothing under way.` : `* I've read ${name}. I haven't changed anything.`, '', '  What should we do first?']; suggest = 'Tell me what you think needs doing'; }
  p.wrapped = ''; p.alone = false;
  const lead = agent(name, 'lead', 'idle', 0, { talk: lines, suggest, next: more });
  world.agents = world.agents.filter((a) => a.id !== lead.id).concat(lead);
  home();
  goTo(lead);
}

// Pages. Each gives its title, its lines, and for one that takes typing, `ask`.

const pages = {
  small() {
    const waiting = needing();
    return { title: 'ae', right: '', lines: [...say(`This window is ${look.cols} by ${look.rows}. Make it at least 80 by 20.`, look.cols - 2, 'b'), T(),
      ...(waiting.length ? [T(`${plural(waiting.length, 'agent needs', 'agents need')} you. First:`), R('first', `${waiting[0].name}, ${waiting[0].project}`, () => goTo(waiting[0]))] : [T('Nobody needs you.')])] };
  },

  first(f, w) {
    return { title: 'ae, for the first time', lines: [T('Found on this laptop', 'b'), T(`  ${col('Claude Code', 14)}does the work`), T(`  ${col(look.where === 'cmux' ? 'cmux' : 'VS Code', 14)}each agent opens in it`), T('  git and gh    keep and share the work'), T(),
      T('How it will start', 'b'), ...say('Agents ask before they change files or run commands. Three may work at once. Projects are in ~/Projects.', w), T(),
      ...say(`It adds one skill to Claude Code${look.where === 'cmux' ? '' : ' and one extension to VS Code'}, used only by ae.`, w), T(),
      R('ok', 'Use these and start', () => { world.first = false; home('Set up. You can change it under Something else.'); }, 'Saves them, and takes you to the panel'),
      R('change', 'Change something first', () => push('setup')), R('no', 'Close ae without saving', () => shell('Nothing was saved. Type ae to start again.'))] };
  },

  project(f, w) {
    const p = proj(f.args.name), all = inProject(p.name), lead = leadOf(p.name), lines = [], waits = needing();
    const order = [...waits.filter((a) => a.project === p.name), ...all.filter((a) => !waits.includes(a))];
    if (!all.length && p.wrapped) lines.push(T(`Wrapped up ${p.wrapped}. Next:`, 'b'), ...say(p.note, w), T());
    else if (!lead && p.idea) lines.push(T('Your idea', 'b'), ...say(p.idea, w), T());
    else if (!lead && p.said) lines.push(T(`Where you left it, ${agoLong(p.used)}`, 'b'), ...say(`The lead said: "${p.said}"`, w), T());
    if (!lead && (p.ready || p.decide)) lines.push(...say(`${plural(p.ready, 'ticket')} can start${p.decide ? `, ${p.decide} waits for a decision from you` : ''}.`, w), T());
    const nameW = Math.min(24, Math.floor(w * 0.36));
    if (order.length || stoppedIn(p.name).length) lines.push(T('Agents', 'b'));
    for (const a of order) lines.push(R(a.id, `${mark(a)} ${col(a.name, nameW)}${cut(doingWords(a), w - nameW - 6)}`, () => visit(a), a.drawings ? 'See the drawings, or go to the designer' : `Go to ${byName(a.id)}`));
    for (const a of stoppedIn(p.name)) lines.push(R(a.id, `  ${col(a.name, nameW)}${cut('stopped', w - nameW - 6)}`, () => { Object.assign(a, { doing: 'idle', talk: [...a.talk, '', '* Back where I was. Carry on?'], suggest: 'Yes, carry on' }); goTo(a); }, `Open ${a.name} again, where it stopped`));
    if (order.length || stoppedIn(p.name).length) lines.push(T());
    const old = p.used > 3 * DAY || p.wrapped;
    if (!lead) {
      lines.push(p.wrapped ? R('lead', 'Start again', () => startLead(p.name), 'Its lead sums up, and asks where to continue') : R('lead', p.said ? 'Carry on with its lead' : 'Open its lead', () => push('openLead', { name: p.name }), p.said ? 'Its conversation goes on where it stopped' : 'Opens in its own window'));
      if (old) lines.push(R('fresh', 'Start with a fresh lead', () => push('openLead', { name: p.name, fresh: true }), 'It reads the tickets instead of the old conversation'));
    }
    lines.push(R('idea', 'Write down an idea for it', () => push('idea', { name: p.name }), 'The lead finds it with the tickets'),
      R('quick', 'Quick task', () => push('quick', { name: p.name }), 'One agent, without a ticket or a review'));
    if (all.length) lines.push(R('wrap', 'Wrap up this project', () => push('wrap', { only: p.name }), 'Everyone here saves and stops'));
    if (all.length) lines.push(R('shut', 'Close one of its agents', () => push('closeOne', { name: p.name }), 'It can be opened again, where it stopped'));
    lines.push(back());
    return { title: p.name, right: status(p), lines };
  },

  closeOne(f, w) {
    return { title: `Close which of ${f.args.name}'s agents?`, lines: [...say('Its work stays where it is, and it can be opened again.', w), T(), ...inProject(f.args.name).map((a) => R(a.id, `${col(a.name, 26)}${cut(doingWords(a), w - 31)}`, () => { if (a.role === 'lead') world.agents = world.agents.filter((x) => x !== a); else a.doing = 'stopped'; home(`Closed ${byName(a.id)}.`); }, a.doing === 'working' ? 'It\'s in the middle of something' : '')), T(), back()] };
  },

  openLead(f, w) {
    return { title: `Open ${f.args.name}'s lead`, lines: [T('What should it start with?', 'b'), ...say(proj(f.args.name).idea ? 'Leave it empty, and it asks you about your idea.' : 'Leave it empty, and it tells you where things stand.', w), T()],
      ask: { done: (text) => startLead(f.args.name, { prompt: text, fresh: f.args.fresh }), keys: 'enter open its window   esc back' } };
  },

  idea(f, w) {
    const p = f.args.name;
    return { title: p ? `An idea for ${p}` : 'I have an idea', lines: [T('What\'s the idea?', 'b'), ...say('A sentence is enough.', w), T()],
      ask: { done: (text) => { if (!text) { ui.msg = 'Write a few words first, or press esc.'; return; } if (p) push('ideaKeep', { name: p, idea: text }); else if (started().length) push('ideaWhere', { idea: text }); else push('newName', { idea: text, text: suggestName(text) }); }, keys: 'enter next   esc back' } };
  },
  ideaWhere(f, w) {
    const { idea } = f.args, near = started(), shown = near.slice(0, 3);
    return { title: 'I have an idea', lines: [...say(`"${idea}"`, w), T(), T('Where does it belong?', 'b'),
      R('new', 'It\'s something new', () => push('newName', { idea, text: suggestName(idea) })),
      ...shown.map((p) => R(p.name, cut(p.name, w - 5), () => push('ideaKeep', { name: p.name, idea }))),
      ...(near.length > 3 ? [R('other', 'Another project', () => push('pick', { title: 'Which project?', then: (name) => push('ideaKeep', { name, idea }) }))] : []), back()] };
  },
  ideaKeep(f, w) {
    const { name, idea } = f.args, lead = leadOf(name);
    return { title: `An idea for ${name}`, lines: [...say(`"${idea}"`, w), T(),
      R('keep', 'Keep it for later', () => { proj(name).ideas = 1; home(`Kept with ${name}'s tickets, as an idea.`); }, 'Goes with the project\'s tickets. Nobody is interrupted'),
      lead ? R('talk', 'Keep it, and go to the lead', () => { home(); goTo(lead); }, 'Its window opens. Tell it there') : R('talk', 'Talk it through with the lead now', () => startLead(name, { prompt: idea }), 'Opens its lead, which starts with this'), back()] };
  },
  newName(f, w) {
    return { title: 'Something new', lines: [...say(`"${f.args.idea}"`, w), T(), T('What should it be called?', 'b'), ...say('This is only a suggestion. It becomes the folder\'s name.', w), T()],
      ask: { done: (text) => { const name = dashed(text); if (!name) ui.msg = 'Use letters, digits and dashes.'; else if (proj(name) || world.repos.some((r) => r.name === name)) ui.msg = `There's already a ${name}. Choose another name.`; else push('newMake', { idea: f.args.idea, name }); }, keys: 'enter next   esc back' } };
  },
  newMake(f, w) {
    const { idea, name } = f.args;
    const make = () => { world.projects.push(project(name, { idea })); };
    return { title: name, lines: [...say(`ae makes ~/Projects/${name}. It stays on this laptop, and nothing is pushed.`, w), T(), ...say('Its lead then asks you about the idea, one question at a time. You can stop and carry on another day.', w), T(),
      R('now', 'Make it, and talk it through now', () => { make(); startLead(name); }, 'Opens its lead in its own window'),
      R('later', 'Make it, and talk another day', () => { make(); home(`Made ${name}. The idea is kept, and its lead starts with it.`); }), back()] };
  },

  repos(f, w) {
    const list = world.repos.filter((r) => !proj(r.name) && r.name.includes(f.text));
    return { title: 'Start on a repo I already have', filter: true, lines: [T('Which one?', 'b'), T(f.text ? `In ~/Projects, with "${f.text}"` : 'In ~/Projects. Type to narrow the list.'), T(),
      ...(list.length ? list.map((r) => R(r.name, `${col(r.name, 22)}${cut(r.about, w - 27)}`, () => push('repoFirst', { name: r.name }))) : [T(f.text ? 'None is called that.' : 'There are no others.')]), T(),
      R('where', 'It isn\'t in this list', () => { ui.msg = 'Move it into ~/Projects, or change that folder under Setup.'; }), back()] };
  },
  repoFirst(f, w) {
    const r = world.repos.find((x) => x.name === f.args.name), n = Math.min(24, Math.floor(w * 0.4));
    const go = (stays) => { world.projects.push({ ...r, remote: !stays, answers: { 'Its work': LEAVES['Its work'][stays ? 0 : 1], ...world.answers } }); startLead(r.name); };
    return { title: `${r.name}, for the first time`, lines: [
      ...(r.empty ? [...say('It has no commits, and ae needs one to start from. It adds an empty one. Your files aren\'t touched.', w), T()] : []),
      T('May its work leave this laptop?', 'b'), ...say(r.remote ? 'It has a copy on GitHub.' : 'It has no copy anywhere else.', w), T(),
      R('stay', 'No, keep everything here', () => go(true), 'Nothing is ever pushed. Its lead opens next'),
      ...(r.remote ? [R('push', 'Yes, through pull requests on GitHub', () => go(false), 'You still approve every merge. Its lead opens next')] : []),
      R('change', 'Change what\'s below first', () => push('repoSetup', { name: r.name })), back(), T(),
      ...Object.entries(world.answers).map(([k, v]) => T(`${col(k, n)}${cut(v, w - n - 2)}`))] };
  },
  repoSetup(f, w) {
    const { name, answers = world.answers } = f.args, draft = f.args.draft ||= { ...answers };
    const origin = [...world.repos, ...world.projects].some((p) => p.name === name && p.remote) || answers['Its work'] === LEAVES['Its work'][1];
    const lines = choices(draft, { 'Its work': origin ? LEAVES['Its work'] : LEAVES['Its work'].slice(0, 1), ...ANSWERS }, w), work = lines.find((line) => line.id === 'Its work');
    if (work && !origin) work.hint = 'The only one, as it has no copy anywhere else';
    if (work && origin && draft['Its work'] === LEAVES['Its work'][0]) work.go = () => push('mayPush', { name, draft });
    return { title: `${name}: how its work is done`, esc: leave, lines: [...lines, T(), R('save', 'Save', () => { Object.assign(answers, draft); pop(); ui.msg = 'Saved.'; }), R('leave', 'Leave without saving', leave)] };
  },
  mayPush(f, w) {
    const { name, draft } = f.args;
    return { title: `${name}: how its work is done`, lines: [T('Let its work go to GitHub?', 'b'), ...say('Agents then push their branches and open pull requests. What has been pushed can\'t be taken back.', w), T(), R('no', 'No, keep it here', pop), R('yes', 'Yes, once I save', () => { [, draft['Its work']] = LEAVES['Its work']; pop(); })] };
  },
  setup(f, w) {
    const draft = f.args.draft ||= { ...world.setup };
    const ask = (name) => { const p = proj(name); p.answers ||= { 'Its work': LEAVES['Its work'][p.remote ? 1 : 0], ...world.answers }; ui.stack.pop(); push('repoSetup', { name, answers: p.answers }); };
    return { title: 'Setup', esc: leave, lines: [...choices(draft, SETUP, w), T(), ...(started().length ? [R('project', 'Change one project\'s answers', () => push('pick', { title: 'Which project?', then: ask }), 'Whether its work may leave the laptop, its tickets, its checks')] : []), R('save', 'Save', () => { world.setup = draft; pop(); ui.msg = 'Saved.'; }), R('leave', 'Leave without saving', leave)] };
  },

  pick(f, w) {
    const list = started().filter((p) => p.name.includes(f.text)), n = Math.min(32, Math.floor(w / 2) - 2);
    return { title: f.args.title, filter: true, lines: [T(f.text ? `With "${f.text}"` : 'Type to narrow the list.'), T(), ...list.map((p) => R(p.name, `${col(p.name, n)}${cut(status(p), w - n - 5)}`, () => f.args.then(p.name))), T(), back()] };
  },
  quick(f, w) {
    return { title: `Quick task in ${f.args.name}`, lines: [T('What should be done?', 'b'), ...say('One agent does it in a worktree of its own. No ticket, no review.', w), T()],
      ask: { done: (text) => { if (!text) { ui.msg = 'Write a few words first, or press esc.'; return; } const a = agent(f.args.name, freeName(f.args.name, suggestName(text)), 'working', 0, { role: 'task', talk: [`> ${text}`, '', '* Looking at the code...'], suggest: 'Go on', next: [{ say: '* Done. Have a look, then tell me to commit it.', then: 'working' }] }); world.agents.push(a); home(); goTo(a); }, keys: 'enter open its window   esc back' } };
  },
  more(f, w) {
    return { title: 'Something else', lines: [
      R('quick', 'Quick task', () => push('pick', { title: 'Quick task: in which project?', then: (name) => push('quick', { name }) }), 'One agent, without a ticket or a review'),
      R('tidy', 'Tidy up', () => push('tidy'), 'Remove worktrees that are finished with'),
      R('setup', 'Setup', () => push('setup'), 'AI tool, terminal, defaults'),
      R('close', 'Close ae, and leave everyone running', closeOnly, 'This isn\'t wrapping up: agents go on working'), back()] };
  },
  tidy(f, w) {
    const t = world.tidy, ticked = t.filter((x) => x.on);
    return { title: 'Tidy up', lines: t.length ? [T('These are merged, and nothing would be lost.', 'b'), ...t.map((x) => R(x.name, `[${x.on ? 'x' : ' '}] ${x.name}`, () => { x.on = !x.on; }, 'enter ticks it or not')), T(),
      R('go', ticked.length ? `Remove the ${ticked.length} ticked` : 'Tick one first', () => { if (!ticked.length) return; world.tidy = t.filter((x) => !x.on); home(`Removed ${plural(ticked.length, 'worktree')}.`); }), back(), T(), ...say('harbor-shop-14-refund stays: its work isn\'t merged.', w)] : [T('There\'s nothing to tidy up.'), T(), back()] };
  },

  drawings(f, w) {
    const a = byId(f.args.id);
    return { title: `${a.project}, ${a.name}`, lines: [T(`The designer has ${a.drawings} drawings for you.`, 'b'), T(),
      R('open', f.args.seen ? 'Open the drawings again' : 'Open the drawings in your browser', () => { f.args.seen = true; f.cur = 'talk'; ui.win = { kind: 'browser', id: a.id }; }, 'http://localhost:4710/recipe-box/21'),
      R('talk', 'Go to the designer, to say which', () => goTo(a), 'Its own window'), back()] };
  },

  // Wrapping up

  wrap(f, w) {
    const only = f.args.only, mine = running().filter((a) => !only || a.project === only), stuck = mine.filter(isStuck), names = [...new Set(mine.map((a) => a.project))];
    const waits = needing().filter((a) => mine.includes(a));
    if (!mine.length) return { title: 'Wrap up', lines: [T('Nobody is running. You can shut the laptop.', 'b'), T(), R('close', 'Close ae', () => shell('ae is closed. Nothing is running.')), back()] };
    return { title: only ? `Wrap up ${only}` : 'Wrap up for the day', lines: [
      ...say('Everyone stops at a safe point, saves their work and notes what\'s next. Nothing is merged, pushed or removed.', w), T(),
      R('go', only ? `Wrap up ${only}` : `Wrap up ${names.length === 1 ? names[0] : `all ${names.length} projects`}`, () => beginWrap(mine), stuck.length > 2 ? `${stuck.length} stay open, each with its question` : stuck.length ? `${stuck.map((a) => a.name).join(', ')} will stay open, with the question` : 'Then you can walk away'),
      ...(only || names.length < 2 ? [] : [R('one', 'Wrap up only one project', () => push('pick', { title: 'Wrap up which project?', then: (name) => push('wrap', { only: name }) }))]), back(),
      ...(waits.length ? [T(), T('Or answer first', 'b'), ...waits.map((a) => { const n = Math.min(32, Math.floor(w * 0.42)); return R(a.id, `${mark(a)} ${col(`${a.project} ${a.name}`, n)}${cut(why(a), w - n - 6)}`, () => visit(a), isStuck(a) ? 'If you don\'t, it waits all night' : 'If you don\'t, it\'s kept for next time'); })] : [])] };
  },
  wrapping(f, w) {
    const { list } = f.args;
    // One that asks something on the way is left open with it, and the others go on.
    for (const x of list) if (['busy', 'note'].includes(x.state) && isStuck(byId(x.id))) { x.state = 'open'; finishLeads(f); }
    const over = list.filter((x) => x.state !== 'busy' && x.state !== 'note'), left = list.filter((x) => ['busy', 'note'].includes(x.state));
    const open = list.filter((x) => x.state === 'open'), run = list.filter((x) => x.state === 'left'), slow = left.filter((x) => x.slow && x.state === 'busy' && x.shown);
    const words = { busy: 'finishing what it\'s doing', note: 'notes what\'s next, last', saved: 'saved and closed', open: 'left open, with its question', left: 'left running' };
    const n = Math.min(34, Math.floor(w * 0.45));
    const rows = list.map((x) => T(`${x.state === 'saved' ? 'ok' : x.state === 'open' ? ' !' : x.state === 'left' ? ' *' : '..'} ${col(`${byName(x.id)}`, n)}${cut(words[x.state], w - n - 5)}`));
    if (left.length) return { title: 'Wrapping up', right: `${over.length} of ${list.length}`, esc() { ui.msg = 'Still wrapping up. It carries on by itself.'; }, lines: [T('You can walk away now.', 'b'), ...say('Leave the laptop open. This says when it\'s safe to shut.', w), T(), ...rows, T(),
      R('wait', 'Wait', () => { ui.msg = 'It carries on by itself.'; }, 'Nothing for you to do'),
      ...slow.map((x) => R(x.id, `Don't wait for ${x.id.split('/')[1]}: leave it running`, () => { x.state = 'left'; finishLeads(f); }, 'It carries on, and stops only while the laptop sleeps')),
      R('stop', 'Stop wrapping up', () => { f.args.off = true; home('Stopped. Those already closed can be started again.'); settleWrap(list); })] };
    return { title: 'Wrapped up', right: `${over.length} of ${list.length}`, esc() { settleWrap(list); home(); }, lines: [T(run.length ? 'You can shut the laptop.' : 'Safe to shut the laptop.', 'b'), T(),
      ...(run.length ? [...say(run.length > 1 ? `${run.length} pause while the laptop sleeps, and go on after.` : `${byName(run[0].id)} pauses while the laptop sleeps, and goes on after.`, w), T()] : []),
      ...(open.length ? [...say(open.length > 1 ? `${open.length} stay open, and still have their questions tomorrow.` : `${byName(open[0].id)} stays open, and still has its question tomorrow.`, w), T()] : []), ...rows, T(),
      R('close', 'Close ae', () => { settleWrap(list); shell('ae is closed. Your projects are wrapped up. Type ae to start again.', true); }), R('back', 'Back to the panel', () => { settleWrap(list); home(); })] };
  },

  home(f, w, h) { return firstScreen(f, w, h); },
};
function leave() { pop(); ui.msg = 'Nothing was changed.'; }
const byName = (id) => id.replace('/', ' ');

const LEAVES = { 'Its work': ['stays on this laptop', 'goes to GitHub'] };
const ANSWERS = { 'Its tickets': ['files on this laptop', 'GitHub Issues'], 'Command that checks it': ['npm test', 'none'], 'New worktrees get': ['dependencies', 'dependencies and .env files', 'nothing extra'], Merging: ['you approve every merge', 'the lead may merge small fixes'] };
const SETUP = { 'AI tool': ['Claude Code'], 'Agents open in': ['cmux', 'VS Code'], 'Everyday work': ['auto', 'opus', 'sonnet'], 'Risky work': ['auto, high effort', 'opus, high effort'], Reviews: ['auto, high effort', 'opus, high effort'], Permissions: ['ask me', 'auto'], 'Projects folder': ['~/Projects'], 'Agents at once': ['3', '4', '5', '2'] };
const firstOf = (all) => Object.fromEntries(Object.entries(all).map(([k, v]) => [k, v[0]]));
function choices(now, all, w) {
  const n = Math.min(26, Math.floor(w * 0.46));
  return Object.entries(all).filter(([k]) => k in now).map(([k, values]) => R(k, `${col(k, n)}${cut(now[k], w - n - 4)}`, () => { now[k] = values[(values.indexOf(now[k]) + 1) % values.length]; }, values.length > 1 ? 'enter changes it' : 'The only one for now'));
}
const visit = (a) => (a.drawings && a.doing === 'needs' ? push('drawings', { id: a.id }) : goTo(a));
function closeOnly() {
  const n = running().length;
  shell(n ? `ae is closed. ${plural(n, 'agent is', 'agents are')} still running, while the laptop is awake. Type ae to come back.` : 'ae is closed. Nothing is running. Type ae to come back.');
}
const shell = (text, night = false) => { ui.win = { kind: 'shell', text, night }; };
const summary = () => { const n = needing().length, w = working().length; if (!running().length) return 'nothing running'; return `${n ? `${n === 1 ? '1 needs' : `${n} need`} you` : 'nobody needs you'}${w ? `, ${w} working` : ''}`; };
const nothingYet = () => [T('Nothing here yet. What do you have?', 'b'), T(), R('idea', 'An idea', () => push('idea'), 'Write a sentence. A lead talks it through with you'), R('repo', 'A repo', () => push('repos'), 'Pick it, and talk to a lead about it'), R('more', 'Something else', () => push('more'))];

// The first screen: one list. Who needs you, then projects, then everything else, always in that order.
function firstScreen(f, w, h) {
  const waits = needing(), wrapped = wrappedUp(), lines = [];
  if (!started().length) return { title: 'ae', lines: nothingYet() };
  if (wrapped.length) {
    lines.push(T('Start again where you left off', 'b'), ...wrapped.slice(0, 4).map((p) => R(`again/${p.name}`, `  ${col(p.name, 24)}${cut(p.note, w - 30)}`, () => (p.alone ? push('project', { name: p.name }) : startLead(p.name)), p.alone ? 'It had no lead. See what stopped there' : 'Its lead sums up, and asks where to continue')), T());
  }
  if (waits.length) {
    const most = f.all ? 99 : Math.max(3, h - 15), n = Math.min(44, Math.floor(w * 0.42));
    lines.push(T('Needs you', 'b'));
    for (const a of waits.slice(0, most)) lines.push(R(a.id, `${mark(a)} ${col(`${cut(a.project, Math.max(12, n - a.name.length - 2))} ${a.name}`, n)}${col(why(a), w - n - 15)}${ago(a.since).padStart(9)}`, () => visit(a), a.drawings ? 'See the drawings, or go to the designer' : `Go to ${byName(a.id)}`));
    if (waits.length > most) lines.push(R('all', `  and ${waits.length - most} more`, () => { f.all = true; f.cur = waits[most].id; }));
    lines.push(T());
  } else if (!wrapped.length) lines.push(T('Nobody needs you.', 'b'), T());
  const list = started().filter((p) => !wrapped.slice(0, 4).includes(p)), ends = 4, room = Math.max(3, h - 1 - lines.length - ends - 2);
  if (list.length) {
    const shown = list.length > room ? list.slice(0, room - 1) : list, n = Math.min(44, Math.floor(w * 0.42));
    lines.push(T('Projects', 'b'), ...shown.map((p) => R(`p/${p.name}`, `  ${col(p.name, n)}${cut(status(p), w - n - 6)}`, () => push('project', { name: p.name }), 'Its agents, and what you can do there')));
    if (shown.length < list.length) lines.push(R('allp', `  and ${list.length - shown.length} more`, () => push('pick', { title: 'All projects', then: (name) => push('project', { name }) })));
    lines.push(T());
  }
  lines.push(R('idea', 'I have an idea', () => push('idea'), 'For a project, or something new'), R('repo', 'Start on a repo I already have', () => push('repos')), ...(running().length ? [R('wrap', 'Wrap up for the day', () => push('wrap'), 'Everyone saves and stops, and tomorrow starts from there')] : []), R('more', 'Something else', () => push('more'), 'Quick task, tidy up, setup, close ae'));
  return { title: 'ae', right: summary(), lines };
}

// Wrapping up, as it goes

function beginWrap(mine) {
  const slowest = mine.filter((a) => a.role !== 'lead' && a.doing === 'working').sort((a, b) => a.since - b.since)[0];
  const order = [...mine].sort((a, b) => (a.role === 'lead') - (b.role === 'lead'));
  const list = order.map((a) => ({ id: a.id, slow: a === slowest, state: isStuck(a) ? 'open' : a.role === 'lead' ? 'note' : 'busy' }));
  home(); push('wrapping', { list });
  const f = top_(), w = world;
  let t = 0;
  for (const x of list) if (x.state === 'busy') { t += 1500; later(x.slow ? 22000 : t, w, () => { if (!f.args.off && x.state === 'busy') { x.state = 'saved'; finishLeads(f); } }); if (x.slow) later(4000, w, () => { x.shown = true; }); }
  finishLeads(f);
}
function finishLeads(f) {
  const { list } = f.args;
  for (const x of list) {
    if (x.state !== 'note') continue;
    const p = x.id.split('/')[0];
    if (!list.some((y) => y.id.startsWith(`${p}/`) && y.state === 'busy')) later(1800, world, () => { if (!f.args.off && x.state === 'note') x.state = 'saved'; });
  }
}
function settleWrap(list) {
  const saved = new Set(list.filter((x) => x.state === 'saved').map((x) => x.id));
  for (const name of new Set([...saved].map((id) => id.split('/')[0]))) {
    if (saved.has(`${name}/lead`)) wrap(proj(name), 'today');
    else if (!leadOf(name)) Object.assign(proj(name), { wrapped: 'today', alone: true, note: `Carry on with ${[...saved].find((id) => id.startsWith(`${name}/`)).split('/')[1]}` });
  }
  world.agents = world.agents.filter((a) => !(saved.has(a.id) && a.role === 'lead'));
  for (const a of world.agents) if (saved.has(a.id)) Object.assign(a, { doing: 'stopped', why: '' });
}
function later(ms, w, act) { setTimeout(() => { if (world === w) { act(); draw(); } }, ms); }

// Drawing it

const rowsOf = (page) => page.lines.filter((line) => line.id);
function settle(frame, page) {
  const rows = rowsOf(page);
  if (!rows.some((r) => r.id === frame.cur)) frame.cur = rows[0]?.id ?? null;
}
/** A page's lines at a width and height, scrolled so that the chosen one is in view. */
function lay(frame, page, w, h) {
  settle(frame, page);
  const out = [];
  let at = 0;
  for (const line of page.lines) {
    if (!line.id) { out.push({ text: ` ${line.text}`, style: line.style }); continue; }
    const here = line.id === frame.cur;
    if (here) at = out.length;
    out.push({ text: ` ${here ? '»' : ' '} ${line.text}`, style: here ? 'b' : '' });
  }
  if (page.ask) {
    const typed = wrapText(`${frame.text}\u0001`, w - 5);
    out.push(...typed.slice(-6).map((t, i) => ({ text: ` ${i ? ' ' : '»'} ${t}`, style: 'b' })));
    at = out.length - 1;
  }
  for (const line of out) line.text = cut(line.text, w);
  if (out.length <= h) return out;
  const from = at < h - 1 ? 0 : Math.min(at - h + 2, out.length - h), view = out.slice(from, from + h);
  if (from + h < out.length) view[h - 1] = { text: '   (more below)', style: '' };
  if (from) view[0] = { text: '   (more above)', style: '' };
  return view;
}
const KEYS = { list: '↑↓ move   enter choose   esc back', home: '↑↓ move   enter choose' };

function screen() {
  const W = look.cols - 1, H = look.rows, small = look.cols < 80 || look.rows < 20;
  const frame = small ? (ui.small ||= { name: 'small', args: {}, cur: null, text: '' }) : top_();
  const page = pages[frame.name](frame, W, H - 4), right = page.right || '';
  const lines = [[[` ${cut(page.title, W - right.length - 4)}`, 'b'], [right.padStart(W - 1 - Math.min(page.title.length + 1, W - right.length - 3)), '']], []];
  for (const line of lay(frame, page, W, H - 4)) lines.push([[line.text, line.style]]);
  const keys = page.ask ? page.ask.keys : small ? (rowsOf(page).length ? 'enter go to it' : '') : ui.stack.length > 1 ? KEYS.list : KEYS.home;
  while (lines.length < H - 2) lines.push([]);
  const chosen = rowsOf(page).find((r) => r.id === frame.cur), hint = ui.msg || (page.ask ? '' : chosen?.hint) || '';
  lines.push([[` ${cut(hint, W - 2)}`, ui.msg ? 'b' : '']], [[` ${cut(keys, W - 2)}`, '']]);
  return { lines, page, frame };
}
