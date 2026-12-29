// What the page makes of what ae keeps. It touches nothing: no page, no network and no clock.
// Everything here takes rows as `ae.service.store` tells of them.

export const TAKEN_BACK = 'taken back';
// Why there's no lead. They last until `over`, and are shown above the box, not in the conversation.
export const TROUBLES = ['missing', 'signed out', 'limit', 'no folder', 'elsewhere', "can't start"];
const LIMIT = 'limit';

export const many = (n, one, more = `${one}s`) => `${n} ${n === 1 ? one : more}`;

/** The owner's messages that no lead has yet. */
export const waiting = (entries) => entries.filter((one) => one.state === 'waiting');

/** What's in the way of this conversation now, if anything is. */
export function trouble(entries) {
  const last = entries.findLast((one) => one.kind === 'note' && !one.session && !one.design_set && !NOTED[one.data.how]);
  return last && TROUBLES.includes(last.data.how) && !last.data.over ? { how: last.data.how, text: last.text, until: last.data.until } : null;
}

/** What a note says of designs besides that they're there. */
const NOTED = { shown: 'shown', dropped: 'dropped', 'picked up': 'picked' };

/** What to draw, in order. Actions that follow each other are one line. */
export function items(entries, decisions, working = false) {
  const list = [], proposed = new Map(); // work -> where it was proposed, so that it stays there while only who does it changes
  for (const one of entries) {
    if (one.state === 'waiting' || one.data.how === TAKEN_BACK) continue;
    const base = { id: one.id, at: Date.parse(one.made), place: one.place };
    if (one.kind === 'message') list.push({ ...base, k: one.by === 'owner' ? 'me' : 'lead', text: one.text, live: one.state === 'going', ...(one.data.looking && { looking: one.data.looking }) });
    else if (one.kind === 'activity') {
      const step = { what: one.data.what, about: one.text, out: one.data.output || '', kept: one.data.kept || '', state: one.state, at: base.at };
      const before = list.at(-1);
      if (before?.k === 'act') before.steps.push(step);
      else list.push({ ...base, k: 'act', steps: [step], secs: 0 });
    } else if (one.kind === 'question') {
      const decision = decisions.get(one.decision), before = decision?.kind === 'work' ? proposed.get(decision.task) : undefined;
      if (before?.decision.state === 'withdrawn' && sameProposal(before.decision, decision)) before.decision = decision;
      else if (decision) list.push({ ...base, k: { tickets: 'set', said: 'kept', work: 'work' }[decision.kind] || 'ask', decision });
      if (decision?.kind === 'work' && list.at(-1)?.decision === decision) proposed.set(decision.task, list.at(-1));
    } else if (NOTED[one.data.how] && (one.design_set || one.data.task)) list.push({ ...base, k: NOTED[one.data.how], set: one.design_set, by: one.by, ...one.data });
    else if (one.design_set) list.push({ ...base, k: 'designs', set: one.design_set });
    else if (one.data.how === 'asked') list.push({ ...base, k: 'asked', text: one.text });
    else if (one.data.how === 'fresh') list.push({ ...base, k: 'fresh', told: one.data.told || '' });
    else if (one.session || one.data.how === LIMIT) {
      if (one.data.how !== LIMIT || one.data.cut) list.push({ ...base, k: 'note', how: one.data.how, text: one.text });
    }
  }
  for (const it of [...list]) { // what was proposed together is one question, for as long as at least two of it are open
    const all = it.k === 'work' ? inOne(it.decision, list.map((one) => one.decision)) : [];
    if (all[0] === it.decision) it.all = all; else if (all.length) list.splice(list.indexOf(it), 1);
  }
  list.forEach((it, i) => {
    if (it.k !== 'act') return;
    it.live = it.steps.some((step) => step.state === 'going') || (working && i === list.length - 1);
    if (list[i + 1]) it.secs = Math.max(1, Math.round((list[i + 1].at - it.at) / 1000));
  });
  if (working && !list.at(-1)?.live && !open(list)) list.push({ id: 'thinking', k: 'act', live: true, steps: [], at: list.at(-1)?.at || 0, place: Infinity });
  return list;
}

/** The pieces of work that the owner is asked about in one question with this one, in the order they were proposed. None if it's
 *  asked by itself. Each is still answered for itself, as a yes is only for exactly that. One that's built from a design is
 *  always asked by itself, beside that design. */
export function inOne(decision, decisions) {
  const together = decision.state === 'open' && decision.outcome?.together, all = together && !fromDesign(decision) ? [...decisions].filter((one) => one?.state === 'open' && one.outcome?.together === together && !fromDesign(one)) : [];
  return all.length > 1 ? all.sort((a, b) => Number(a.about.ticket) - Number(b.about.ticket) || a.asked.localeCompare(b.asked)) : [];
}

/** The owner's message that a lead took for their yes to this, in a line. Empty if they pressed it themselves. */
export const onYour = (decision, most = 160) => (decision?.outcome?.yes ? `on your: “${short(decision.outcome.yes.words, most)}”` : '');
export const IN_THE_TALK = 60; // letters of it, as the message itself is right there
const short = (text, most) => { const all = [...inOneLine(text)]; return all.length > most ? `${all.slice(0, most).join('').trimEnd()}…` : all.join(''); };

/** Whether two proposals are for the same work, whoever does it. */
export function sameProposal(one, other) {
  const said = ({ about: { title, agreed } }) => JSON.stringify([title, Object.entries(agreed).filter(([name]) => !['network', 'changed', 'as_of', 'drawn'].includes(name)).sort()]);
  return said(one) === said(other);
}

/** The one design that this work is built from, as the owner is asked about it. */
export const fromDesign = (decision) => (decision?.kind === 'work' && decision.about.agreed?.design) || null;
/** Such as "B of version 1", or only the version if it's the only one there. */
export const which = ({ key, version, one_of: all }) => `${all > 1 ? `${key} of ` : ''}version ${version}`;

/** The last thing that needs the owner. */
export const open = (list) => list.findLast((it) => it.decision?.state === 'open');

/** Whether what the owner typed looks like an answer. It never is one: only a question's own choices are. */
export const likeAnAnswer = (words) => /^(y|yes|yep|ok|okay|sure|no|n|nope|approve( all| it)?|go ahead|do it|\d)[.! ]*$/i.test(words.trim());

/** What the lead was cut off in, so that the owner can have it carry on. */
export const canCarryOn = (list, it) => it.k === 'note' && it === list.at(-1) && it.how !== LIMIT;

/** How a set of ticket changes stands: open, none, replaced, making or done, and each change in it. */
export function set(decision) {
  const { about, choices, outcome, state } = decision;
  const rows = about.changes.map((row) => {
    const chosen = Boolean(choices?.includes(row.id)), how = outcome[row.id] || {};
    return { ...row, chosen, res: chosen ? how.state || 'going' : '', problem: how.why || '', made: how.made || [] };
  });
  const chosen = rows.filter((row) => row.chosen), count = (res) => chosen.filter((row) => row.res === res).length;
  const standing = { open: 'open', withdrawn: 'replaced' }[state] || (!chosen.length ? 'none' : count('going') ? 'making' : 'done');
  return { name: about.name, why: about.why, rows, state: standing, made: count('made'), failed: count('failed'), chosen: chosen.length };
}

/** The owner's yes for each repo where work can be built. As `ae.rules.decisions` has it: what's switched off names what it ends. */
export function switched(decisions, project) {
  const all = [...decisions].filter((one) => one.kind === 'switch' && one.project === project && one.state === 'answered'), over = new Set(all.filter((one) => one.choices[0] === 'off').flatMap((one) => one.about.ends));
  const on = new Map();
  for (const one of all.sort((a, b) => a.asked.localeCompare(b.asked))) if (one.choices[0] === 'yes' && !over.has(one.id)) on.set(one.about.repo, one);
  return [...on.values()];
}
/** The owner's yes for each folder outside the project that its lead may read in. As `ae.rules.decisions` has it. */
export function opened(decisions, project) {
  const all = [...decisions].filter((one) => one.project === project && one.state === 'answered'), over = new Set(all.filter((one) => one.kind === 'reads').flatMap((one) => one.about.ends));
  const on = new Map(all.filter((one) => one.kind === 'permission' && one.choices[0] === 'opens' && one.about.opens && !over.has(one.id)).map((one) => [one.about.opens, one]));
  return [...on.values()].sort((a, b) => a.about.opens.localeCompare(b.about.opens));
}
/** The press that lets everything through in this project, if that counts now. The same as `ripping` in ae's own rules. */
export function ripping(decisions, project) {
  const pressed = [...decisions].filter((one) => one.project === project && one.kind === 'rips' && one.state === 'answered'), over = new Set(pressed.filter((one) => one.choices[0] === 'off').flatMap((one) => one.about.ends));
  return pressed.findLast((one) => one.choices[0] === 'yes' && !over.has(one.id)) || null;
}
/** The last press, on or off. ae gets it with the next one, so that one that comes late undoes nothing. */
export const lastPress = (decisions, project) => [...decisions].filter((one) => one.project === project && one.kind === 'rips').sort((a, b) => a.rev - b.rev).at(-1)?.id || '';
/** What ae kept shut at this step, by its name, in a folder that the owner opened. */
export const keptShut = (step) => (step.state === 'failed' && step.kept) || '';
/** How the one try of its checks went: going, passed, failed or anyway. */
export function tried({ about, outcome }) {
  if (!about.setup && !about.checks) return 'passed';
  const how = outcome.try || {};
  return how.state === 'failed' && how.anyway ? 'anyway' : how.state || 'going';
}

export const DOING = { think: 'Thinking', run: 'Running', read: 'Reading', edit: 'Changing', search: 'Looking for', web: 'Looking up', helper: 'Asking a helper:', records: 'Going over what\'s on record', tickets: 'Reading tickets', asks: 'Writing a question', writes: 'Writing down', proposes: 'Writing up', starts: 'Asking a designer for', shows: 'Going back in', drops: 'Dropping', offers: 'Writing a question', notes: 'Changing the project\'s notes:', work: 'Looking at the work', other: 'Using' };
export const DID = { run: 'Ran', read: 'Read', edit: 'Changed', search: 'Searched', web: 'Looked up', helper: 'Helper', records: 'Records', tickets: 'Tickets', asks: 'Asked', writes: 'Kept', proposes: 'Proposed', starts: 'Designs', shows: 'Shown again', drops: 'Dropped', offers: 'Asked', notes: 'Notes', work: 'Work', ticks: 'Ticked', other: 'Used' };

/** What a line of actions comes down to, such as "Read 2 files, ran 1 command". */
export function sumUp(all) {
  const steps = all.filter((step) => !keptShut(step));
  if (all.length && !steps.length) return 'Read nothing';
  const count = (what) => steps.filter((step) => step.what === what).length, words = [];
  if (count('records')) words.push('went over the record');
  if (count('tickets')) words.push('read the tickets');
  if (count('search')) words.push('searched');
  if (count('read')) words.push(`read ${many(count('read'), 'file')}`);
  if (count('run')) words.push(`ran ${many(count('run'), 'command')}`);
  if (count('edit')) words.push(`changed ${many(count('edit'), 'file')}`);
  if (count('web')) words.push('looked on the web');
  if (count('helper')) words.push('asked a helper');
  if (count('asks') + count('offers')) words.push('wrote a question');
  if (count('writes')) words.push('wrote down what you agreed');
  if (count('proposes')) words.push('wrote up a proposal');
  if (count('starts')) words.push('asked a designer');
  if (count('shows')) words.push('went back to a design');
  if (count('drops')) words.push('dropped an idea');
  if (count('notes')) words.push('changed the project\'s notes');
  if (count('work')) words.push('looked at the work');
  if (count('other')) words.push(`used ${many(count('other'), 'tool')}`);
  const line = words.join(', ');
  return line.charAt(0).toUpperCase() + line.slice(1);
}

/** The answer to a question, in a few words. */
export function answered(decision) {
  const labels = Object.fromEntries(decision.options.map((one) => [one.id, one.label]));
  const chosen = decision.choices?.length ? decision.choices.map((id) => labels[id]).join(', ') : decision.choices ? 'None of them' : '';
  return [chosen, decision.words.trim()].filter(Boolean).join(': ');
}

// How a fenced block begins, also as the first thing in a point of a list. What's before the fence is its indentation.
const FENCE = /^((?:\s*(?:[-*]|\d+[.)])\s+)?[ \t]*)(`{3,}(?!.*`)|~{3,})/;

/** What a lead wrote, as parts: paragraphs, lists and blocks, with bold and code in the first two. Never HTML.
    A block has its lines just as they were written, also if its fence is indented.
    While it's `live`, the last line can still grow, so a fence there closes nothing yet. */
export function prose(text, live = false) {
  const parts = [], lines = text.split('\n'), whole = live ? lines.length - 1 : lines.length;
  let from = 0;
  for (let i = 0; i < lines.length; i++) {
    const [, before, fence] = lines[i].match(FENCE) || [];
    if (!fence) continue;
    addWords(parts, lines.slice(from, i).join('\n'));
    const indent = `^[ \\t]{0,${before.length + 3}}`, begins = new RegExp(`${indent}${fence[0]}+$`);
    const ends = new RegExp(`${indent}${fence[0]}{${fence.length},}\\s*$`);
    let end = i + 1;
    while (end < whole && !ends.test(lines[end])) end++;
    const closed = end < whole, inside = lines.slice(i + 1, closed ? end : lines.length), last = inside.at(-1) || '';
    if (live && !closed && (begins.test(last) || ends.test(last))) inside.pop(); // it can still become the end
    const block = inside.join('\n');
    parts.push({ block: closed ? block.replace(/\r$/, '') : block, closed }); // the line break before the end isn't part of it
    i = closed ? end : lines.length;
    from = i + 1;
  }
  addWords(parts, lines.slice(from).join('\n'));
  return parts;
}
function addWords(parts, text) {
  for (const block of text.split(/\n\s*\n/)) {
    let list = null, words = null;
    for (const line of block.split('\n')) {
      const point = line.match(/^\s*(?:[-*]|\d+[.)])\s+(.*)$/);
      if (point) {
        if (!list) parts.push(list = { list: [] });
        list.list.push(inline(point[1]));
      } else if (list && /^\s+\S/.test(line)) list.list.at(-1).push(...inline(` ${line.trim()}`));
      else if (line.trim()) {
        const more = inline(line.replace(/^#+\s+/, ''));
        if (words && !list) words.push({ text: ' ' }, ...more);
        else parts.push({ words: words = more });
        list = null;
      }
    }
  }
}
function inline(text) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*)/).filter(Boolean).map((part) => {
    if (/^`[^`]+`$/.test(part)) return { code: part.slice(1, -1) };
    if (/^\*\*[^*]+\*\*$/.test(part)) return { bold: part.slice(2, -2) };
    return { text: part };
  });
}

/** A command in one line, with all of its letters. */
export const inOneLine = (text) => text.replace(/\s+/g, ' ').trim();
export const oneLine = (text) => text.replace(/[*`#]/g, '').replace(/\s+/g, ' ').trim();

/** Where one project stands, in a few words: what needs the owner first. */
export function standing({ entries, list, session, seen, here, folder, work }) {
  const ask = open(list);
  const asks = ask && (ask.k === 'set' ? `${ask.decision.about.name}: ${many(ask.decision.about.changes.length, 'ticket change')} to approve` : heading(ask.decision) + (ask.decision.kind === 'permission' ? ` ${inOneLine(ask.decision.question)}` : ''));
  const said = list.findLast((it) => it.k === 'lead' || it.k === 'me'), about = said ? (said.k === 'me' ? 'You: ' : '') + oneLine(said.k === 'lead' ? said.text.replace(/^\s*(`{3,}|~{3,})[^`\n]*$/gm, '') : said.text) : '';
  if (ask || work?.you) return { you: true, about: about || asks || folder || '' };
  if (session?.state === 'working') return { work: 'Working', about };
  if (session?.state === 'starting') return { work: 'Starting', about };
  const fresh = entries.filter((one) => one.place > seen && isNews(one)).length;
  if (fresh && !here) return { fresh, about };
  if (work) return work;
  return { at: said?.at || 0, about: about || folder || 'Say hello to its lead' };
}
/** Something the owner may not have seen: not their own, and not what they were asked, which shows by itself. */
export const isNews = (one) => one.by !== 'owner' && ((one.kind === 'message' && one.state !== 'going') || (one.kind === 'note' && !one.data.over && one.data.how !== 'fresh'));

/** A question's own words. A permission says who wants it. */
export function heading(decision, who = 'the lead') {
  if (decision.kind !== 'permission') return decision.question;
  const what = { run: 'run this', edit: 'write this file', web: 'look at this address', read: 'read this', search: 'look for this' }[decision.about.what] || 'do this';
  return `May ${who} ${what}?`;
}

/** What stands under a permission question, in ae's own words: how much of it ae is sure of. `plainly` is from `ae.rules.plainly`. */
export function sure({ what, plainly, where }, folder) {
  if (what === 'read' || what === 'search') return 'It only looks, and changes nothing.';
  const runs = `It runs ${where ? 'there' : `in ${folder}`}, as you.`;
  if (plainly?.looks) return `${runs} As it's written, it only looks and changes nothing.`;
  return `${runs} It can read and change files there${plainly && !plainly.outside.length ? ', and ae can\'t tell whether it goes anywhere else' : ''}.`;
}
/** The same about the folders outside the project that it names. */
export const outside = ({ what, plainly }) => (!plainly?.outside.length ? null : { folders: plainly.outside, after: `${plainly.more ? 'And more folders. ' : ''}${plainly.looks || what !== 'run' ? '' : 'There may be more that ae can\'t see. '}What it reads there goes to the company of its AI tool.` });

/** A file in the folder that ae keeps for a project, without where that is. */
export const inPlace = (path) => path.replace(/^.*[\\/]service[\\/]places[\\/][^\\/]+[\\/]/, '');

/** The last part of a path, on a Mac or Windows. */
export const lastPart = (path) => path.split(/[\\/]/).filter(Boolean).at(-1) || '';

/** The commands that what's in the box can still become, or null if it isn't the beginning of one, such as a path. */
export const commandsFor = (typed, names) => (/^\/[^\s/]*$/.test(typed) ? names.filter((name) => name.startsWith(typed.toLowerCase())) : null);
