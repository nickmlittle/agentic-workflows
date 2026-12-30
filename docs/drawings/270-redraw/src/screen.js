// ---- The first screen ----
const GLIDE = false;
const SAID = () => {}, ESCAPE = () => { if (shutMenus()) return; if (S.view === 'did') ACTS.home(); else if (S.view === 'now' && S.open.since) { S.open.since = false; focusOn('[data-do="open:since"]'); } else if (S.view !== 'now') ACTS.go((chat(S.view)?.kind === 'build' && chat(S.view).under) || 'now'); else for (const { project: p } of goals()) { const w = S.open[`list-${p}`]; if (w) { S.open[`list-${p}`] = ''; focusOn(`[data-do="list:${p}/${w}"]`); } } };
/** What the owner says next, and its answer, as if it had just happened. */
const spoken = (id) => { const n = (S.said[id] || []).filter((m) => m.say).length; say(id, { me: NEXT[id][n] }); say(id, { say: REPLIES[id][n] }); GROW[id]?.[n]?.(); S.drafts[id] = NEXT[id][n + 1] || ''; };
const next = (id) => { [S.drafts[id]] = NEXT[id]; };
const planned = () => { spoken('sale'); const p = 'sale'; S.decided[p] = 'yes'; grow(p, askOf(p).grow.yes); say(p, { chose: 'Show it', then: PLAN_ASKS.basket.added, tie: 'sale/basket' }); S.just = {}; };
const newsletter = () => { S.tabs.sale = ['news']; grow('sale', { agreed: ['The newsletter shows the same prices'], tickets: [{ t: 'Sale prices in the newsletter' }], from: 'Newsletter' }); say('sale', { note: 'From Newsletter: it shows the same prices.', to: 'news', word: 'Open it' }); };
const CASES = {
  four: () => {}, quiet: () => { S.quiet = true; S.wallet = 'ok'; }, stopped: () => { S.all = true; }, finished: () => { S.scene = 'finished'; }, empty: () => { S.scene = 'empty'; S.plans = {}; S.drafts = {}; }, five: () => { S.runs = 'five'; S.wallet = 'ok'; S.off = {}; }, did: () => { S.view = 'did'; },
  downnow: () => { S.scene = 'down'; }, two: () => { S.many = 2; }, single: () => { S.many = 1; }, one: () => { S.runs = 'one'; }, ends: () => { S.runs = 'ends'; S.ends = true; S.off = {}; }, thirty: () => { S.thirty = true; }, none: () => { S.runs = 'none'; S.limit = true; S.off = {}; },
  streams: () => { planned(); S.agreed.sale = S.started.sale = true; },
  // 267: the states that the liked changes brought
  since: () => { CASES.streams(); S.open.since = true; }, downstopped: () => { CASES.streams(); S.scene = 'down'; S.all = true; }, updating: () => { CASES.analyst(); S.drafts.late = ''; say('late', { me: 'add that the ferry sails on tuesdays' }); S.waits.late = true; },
  eight: () => { planned(); S.agreed.sale = S.started.sale = true; S.eight = true; S.runs = 'eight'; },
  fixes: () => { S.runs = 'fixes'; S.gone = ['walk']; fix('harbor-shop', 'Total is too low', '', { at: 2, now: true }); fix('trail-notes', 'Map is grey at night', '', { at: 0, now: true }); },
  quick: () => { S.made.push({ id: 'quick', name: 'How many buy on a phone', project: '', kind: 'quick', to: 'the lead', talk: [{ me: 'how many people buy on a phone?' }, { step: 'Read the orders of December' }, { say: '6 in 10, and it grows. In summer it was 5 in 10.' }] }); next('quick'); S.view = 'quick'; },
  draft: () => { spoken('late'); }, held: () => { S.paused['harbor-shop'] = true; rest('harbor-shop'); },
  begin: () => { S.made.push({ id: 'gift', name: 'Can people send an order as a gift', project: 'harbor-shop', kind: 'lead', to: 'the lead' }); next('gift'); S.view = 'gift'; },
  plan: () => { spoken('sale'); S.view = 'sale'; },
  other: () => { spoken('sale'); S.just = {}; S.tabs.sale = ['news']; S.waits.news = true; S.view = 'sale'; timers.news = setTimeout(() => { delete S.waits.news; newsletter(); draw(); }, 1800); },
  clash: () => { planned(); newsletter(); S.just = {}; spoken('news'); S.view = 'news'; },
  under: () => { next('guest'); S.view = 'guest'; },
  paused: () => { S.quiet = true; S.paused['harbor-shop'] = true; rest('harbor-shop'); S.view = 'guest'; },
  page: () => { next('checkout'); S.view = 'checkout'; S.pane = 'about'; }, plain: () => { next('grams'); S.view = 'grams'; }, analyst: () => { next('late'); spoken('late'); S.view = 'late'; },
  past: () => { S.view = 'rcpt'; }, down: () => { spoken('sale'); S.just = {}; S.scene = 'down'; say('sale', { me: 'and show how much you save' }); S.waits.sale = true; S.view = 'sale'; }, long: () => { S.long = true; next('cook'); S.view = 'cook'; }, again: () => {},
};

// The list on the left: the projects, and the chats that the first screen doesn't have. A project's name goes to its lead.
const LOUD = ['needs', 'new', 'stuck'], TWO = () => innerWidth >= 1600;
const row = (id, name, state, { kind = '', tail = '', said = '', on = S.view === id, two = false, sign = '', to = '' } = {}) => `<li class="row ${kind}" data-k="${id}"><button type="button" class="name" data-do="${to || `go:${id}`}"${on ? ' aria-current="page"' : ''}>${sign || mark(LOUD.includes(state) ? state : 'none')}<span>${esc(name)}</span>${tail ? `<small aria-hidden="true">${tail}</small><span class="unseen">, ${said || tail}</span>` : ''}</button>${two && TWO() && chat(S.view) && streamOf(S.view) !== id && S.beside !== id ? icon(`beside:${id}`, `Open ${esc(name)} beside`, 'beside') : ''}</li>`;
/** Each project with its streams, and the chats that aren't one. A builder is only there while it's open. */
function side() {
  const here = chat(S.view) ? S.view : '', up = here && streamOf(here), all = goals();
  const one = (id) => {
    const c = chat(id), g = all.find((x) => x.lead === id), f = g && far(g), tabs = (S.tabs[id] || []).some((t) => S.fresh[t]);
    const [tail, said] = c.past ? ['done'] : g ? (S.paused[g.project] && !ended() ? ['paused', `paused, ${f.done} of ${f.all} done`] : [`${f.done}/${f.all}`, `${f.done} of ${f.all} done`]) : S.plans[id] ? ['planning'] : [];
    return row(id, c.name, tabs ? 'new' : stateOf(id), { kind: 'in', tail: tail || (waitsHere(id) ? { plan: 'planning', design: 'design' }[S.back[c.project].s[id].state] : ''), said, two: true, to: waitsHere(id) ? `stream:${c.project}/${id}` : '', on: here === id || (up === id && chat(here).kind !== 'build') }) + (up === id && here !== id && chat(here).kind === 'build' ? row(here, chat(here).name, stateOf(here), { kind: 'deep' }) : '');
  };
  // As on Now: the streams under way, then what's being planned, then the rest.
  const order = (id) => { const i = all.findIndex((g) => g.lead === id); return i >= 0 ? i : S.plans[id] || waitsHere(id) ? 98 : 99; };
  const ids = (p) => [...(S.scene === 'empty' ? [] : Object.keys(CHATS)), ...S.made.map((m) => m.id), ...Object.keys(S.back[p].s).filter((id) => !CHATS[id])].filter((id) => { const c = chat(id); if (S.back[p].s[id]?.name && !all.some((g) => g.lead === id)) return waitsHere(id) || up === id; return c.project === p && (c.kind === 'lead' || c.kind === 'free') && (!c.past || up === id) && (!c.eight || S.eight || all.some((g) => g.lead === id)) && !S.gone.includes(id); }).sort((a, b) => order(a) - order(b)).concat(S.fixes.filter((f) => f.project === p && S.view === f.id && !f.under).map((f) => f.id));
  // A quick chat that was put away is under Finished, and only here while a ticket of its own is open.
  const quick = S.made.filter((m) => m.kind === 'quick' && (!S.away.includes(m.id) || (up === m.id && here !== m.id))).map((m) => m.id);
  const shows = S.scene === 'empty' ? going().filter((p) => ids(p).length) : going();
  const past = [...S.away, ...S.over, ...(S.scene === 'empty' ? [] : Object.keys(PAST).filter((id) => going().includes(chat(id).project)))];
  return `<nav class="side" aria-label="All work"><h1 class="first">Chats</h1><div class="lists" data-k="lists"><ul>${row('new', 'New', '', { sign: `<span class="mark">${ICON.plus}</span>` })}${row('now', 'Now', 'none')}</ul>${quick.length ? `<section class="project" data-k="l-quick"><h2>Quick chats</h2><ul>${quick.map(one).join('')}</ul></section>` : ''}${shows.map((p) => `<section class="project" data-k="l-${p}">${S.scene === 'empty' ? `<h2>${p}</h2>` : `<h2><button type="button" class="name" data-do="go:back/${p}"${S.view === `back/${p}` ? ' aria-current="page"' : ''}><span>${p}</span>${backWaits(p).length ? mark('needs') : S.fresh[`back/${p}`] ? mark('new') : ''}</button><button type="button" class="dots" data-do="menu:${p}" aria-haspopup="menu" aria-expanded="${!!S.open[`menu-${p}`]}" aria-label="More for ${p}" title="More">${ICON.more}</button></h2>${S.open[`menu-${p}`] ? menu(p, [[`go:back/${p}`, 'Backlog'], ['shutMenus', 'Project settings']]) : ''}`}<ul>${ids(p).map(one).join('')}</ul></section>`).join('')}</div><div class="foot" data-k="foot">${past.length ? `<div class="past">${S.open.past ? `<ul>${past.map((id) => row(id, chat(id).name, 'none', { kind: 'in', on: here === id && S.away.includes(id) })).join('')}</ul>` : ''}${act('open:past', `Finished, ${past.length}${DOWN}`, 'fold').replace('>', ` aria-expanded="${!!S.open.past}">`)}</div>` : ''}${stopAll()}</div></nav>`;
}

// ---- One project: what's done, what's in flight, what's lined up ----
/** One thin line that fills along the fixed flow. */
const along = (id) => { const n = at(id), is = !(rested(id) && !(id === 'wallet' && S.wallet !== 'ok')); return `<span class="along" aria-hidden="true"><i style="width: ${Math.min(100, Math.round((n + (is ? .5 : 0)) / FLOW.length * 100))}%"></i></span>`; };
function block(id) {
  const s = stateOf(id), away = S.scene === 'down' && !S.all && !S.paused[keyOf(id)] && !S.halted[id], why = id === 'wallet' && S.wallet === 'stuck' && (S.all || !!S.paused[keyOf(id)] || away), step = FLOW[at(id)], says = why ? (away ? `Bank busy, waits in ${step}` : `Bank busy, ${S.all ? 'stopped' : 'paused'}`) : rested(id) ? (id === 'wallet' && S.wallet !== 'ok' ? 'Bank busy, paused' : `${FLOW[at(id) - 1]} done`) : S.finishing[keyOf(id)] && s === 'work' ? `Finishing ${step}` : S.finishing[keyOf(id)] && id === 'wallet' && S.wallet !== 'ok' ? 'Bank busy, paused' : s === 'stuck' ? 'Bank busy, retries 14:30' : id === 'wallet' && S.wallet === 'aside' ? 'Set aside' : s === 'stopped' ? `${S.all ? 'Stopped' : away ? 'Waits' : 'Paused'} in ${step}` : step;
  return `<li data-k="b-${id}"><button type="button" class="block ${s}${why ? ' why' : ''}" data-do="go:${id}"><b>${s === 'stuck' || why ? mark('stuck') : ''}${esc(chat(id).name)}</b><span class="says">${says}<span class="unseen">, step ${Math.min(at(id) + 1, 6)} of 6</span></span>${along(id)}</button></li>`;
}
const DOWN = '<svg viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 3.5 5 6.5 8 3.5"/></svg>';
/** The whole stream as a bar: a part for each ticket, filled if it's done, and darkest if that was since the owner left. */
const whole = (g) => { const t = tickets(g), done = t.filter((x) => x.state === 'done'), k = (x) => esc(x.key || x.id || x.name); return `<span class="strips" aria-hidden="true">${done.map((x) => `<i data-k="t-${k(x)}"${x.landed ? ' class="new"' : ''}></i>`).join('')}${t.filter((x) => x.state !== 'done').map((x) => `<i class="open" data-k="u-${k(x)}"></i>`).join('')}</span>`; };
/** Done or lined up: a thin bar that fills its section, a strip for each ticket. Pressing it opens the list. */
function thin(g, which, l) {
  const open = S.open[`list-${g.project}`] === which, fresh = l.filter((t) => t.landed).length;
  if (!l.length) return `<div class="thin ${which} none" data-k="s-${which}">${which === 'done' ? whole(g) : '<span class="strips" aria-hidden="true"></span>'}<span class="of">${which === 'done' ? 'Nothing done yet' : 'Nothing lined up'}</span></div>`;
  return `<button type="button" class="thin ${which}" data-k="s-${which}" data-do="list:${g.project}/${which}" aria-expanded="${open}"${which === 'done' ? ` aria-label="Done: ${l.length}${fresh ? `, ${fresh} since you left` : ''}"` : ''}>${which === 'done' ? whole(g) : `<span class="strips" aria-hidden="true">${l.map((t) => `<i data-k="${esc(`t-${t.key || t.id || t.name}`)}"${S.off[t.key] ? ' class="off"' : ''}></i>`).join('')}</span>`}<span class="of">${which === 'done' ? 'Done' : `${l.length} lined up`}${DOWN}</span></button>`;
}
function list(g, done, next) {
  const which = S.open[`list-${g.project}`], holds = asksIn(g.project) && askOf(g.project).holds, mine = next.filter((t) => t.by === 'you').length;
  if (which === 'done' && done.length) return `<div class="list" data-k="list"><ul>${[...done].reverse().map((t) => `<li><span>${esc(t.name)}</span>${t.landed ? '<span class="fresh">since you left</span>' : ''}</li>`).join('')}</ul></div>`;
  if (which === 'next' && next.length) return `<div class="list" data-k="list">${mine ? `<p class="mine">You added ${many(mine, 'ticket', 'tickets')}. ${act(`undecide:${g.project}`, 'Undo', 'link')}</p>` : ''}<ol>${next.map((t, i) => `<li class="tick${S.off[t.key] ? ' off' : ''}" data-k="${esc(t.key)}"><span>${i + 1}. ${esc(t.name)}${S.off[t.key] ? ' <b>held off</b>' : (t.id && t.id === holds) || (S.runs === 'one' && asksIn(g.project)) ? ' <span class="quiet">after your answer</span>' : t.by === 'you' ? ` <span class="quiet">you added it</span>` : ''}</span><button type="button" class="link" data-do="off:${esc(t.key)}" aria-label="${S.off[t.key] ? 'Let it start' : 'Hold off'}: ${esc(t.name)}">${S.off[t.key] ? 'Let it start' : 'Hold off'}</button></li>`).join('')}</ol></div>`;
  return '';
}
const places = () => (narrow() ? 1 : TWO() ? 3 : 2);

// ---- What moves: an answer turns into work, and the rows close up behind it ----
/** What was just answered. It stands there for a few seconds, with Undo, and as high as the question was. */
const told = {}, clocks = {}, tall = {}, asOf = {};
let moved = 0, pressed = null, barWas = 0;
addEventListener('pointerdown', (e) => { pressed = e.target.closest?.('button'); }, true);
addEventListener('keydown', (e) => { pressed = null; if (e.repeat && (e.key === 'Enter' || e.key === ' ') && e.target.closest?.('button')) e.preventDefault(); }, true);
for (const e of ['pointermove', 'pointerdown', 'wheel', 'keydown']) addEventListener(e, () => { moved = performance.now(); }, { passive: true });
const hush = () => { for (const p of Object.keys(told)) { clearTimeout(clocks[p]); delete told[p]; } };
/** It closes by itself, but never while the mouse moves or is on a button: nothing slides away under a click. */
function close(p) {
  clearTimeout(clocks[p]); asOf[p] = performance.now();
  clocks[p] = setTimeout(function look() {
    if (performance.now() - moved < 700 || (matchMedia('(hover: hover)').matches && document.querySelector('button:hover'))) { clocks[p] = setTimeout(look, 300); return; }
    freeze();
    // Two answers given one right after the other close together.
    for (const q of Object.keys(told).filter((x) => x === p || performance.now() - asOf[x] > 3500)) { if (document.activeElement?.dataset.do === `undecide:${q}`) focusOn(`[data-do="list:${q}/next"], [data-do="list:${q}/done"]`); clearTimeout(clocks[q]); delete told[q]; }
    draw();
  }, 6000);
}
const calm = matchMedia('(prefers-reduced-motion: reduce)'), EASE = 'cubic-bezier(.4, 0, .15, 1)';
let seenAt = null;
const things = () => [...document.querySelectorAll('.now .blocks > li, .now .thin.next i')].map((el) => { const g = el.closest('.goal'); return { el, key: `${g.dataset.k} ${el.dataset.k}`, project: g.dataset.k, strip: el.tagName === 'I', r: el.getBoundingClientRect(), top: g.getBoundingClientRect().top }; });
/** Each project, and in it each row and line, measured from its project. */
const rows = () => new Map([...document.querySelectorAll('.now .proj, .now .rows > *')].map((el) => { const up = el.closest('.rows')?.closest('.proj'); return [el.dataset.k, { el, top: el.getBoundingClientRect().top - (up ? up.getBoundingClientRect().top : 0) }]; }));
/** How it stands before a change. `p` is the project whose question is answered, or taken back. */
function freeze(p = '') {
  if (S.view !== 'now') return;
  const asked = p ? document.querySelector(`.goal[data-k="${p}"] .asked`) : null;
  if (asked && !told[p]) tall[p] = asked.offsetHeight;
  barWas = p ? { p, high: document.querySelector(`.goal[data-k="${p}"] .bar-of`)?.offsetHeight } : null;
  if (calm.matches) return;
  const press = [pressed, document.activeElement].find((b) => b?.isConnected && b.dataset.do?.startsWith(`decide:${p}:`)) || asked;
  seenAt = { p, rows: rows(), things: new Map(things().map((t) => [t.key, { ...t, inside: t.strip ? '' : t.el.firstElementChild.innerHTML }])), from: press?.getBoundingClientRect() };
}
/** After the change: what was there goes on from where it was, what's new comes from the answer, and what's gone goes back into the question. */
function play() {
  const was = seenAt, bar = barWas; seenAt = barWas = null;
  // If a new block needs a line of its own, the answer gives up as much height, so that nothing below moves.
  if (bar && told[bar.p]) { const row = document.querySelector(`.goal[data-k="${bar.p}"]`), line = row?.querySelector('.asked.over'); if (line) { tall[bar.p] = Math.max(44, tall[bar.p] - (row.querySelector('.bar-of').offsetHeight - bar.high)); line.style.minHeight = `${tall[bar.p]}px`; } }
  if (!was || S.view !== 'now') return;
  document.querySelectorAll('.now .proj, .now .rows > *, .now .goal li, .now .goal i, .now .goal .count, .now .goal .block').forEach((el) => el.getAnimations().forEach((a) => a.cancel()));
  document.querySelectorAll('.ghost').forEach((el) => el.remove());
  for (const [k, { el, top }] of rows()) { const dy = was.rows.get(k)?.top - top; if (Math.abs(dy) > 1) el.animate([{ transform: `translateY(${dy}px)` }, { transform: 'none' }], { duration: 420, easing: EASE }); }
  const now = things(), keys = new Set(now.map((t) => t.key));
  let n = 0;
  for (const t of now) {
    const o = was.things.get(t.key);
    if (o) { const dx = o.r.left - t.r.left, dy = (o.r.top - o.top) - (t.r.top - t.top), sx = t.strip ? o.r.width / t.r.width : 1; if (Math.abs(dx) > .5 || Math.abs(dy) > .5 || Math.abs(sx - 1) > .01) t.el.animate([{ transformOrigin: '0 0', transform: `translate(${dx}px, ${dy}px) scaleX(${sx})` }, { transformOrigin: '0 0', transform: 'none' }], { duration: 420, easing: EASE }); continue; }
    // The bar of the whole stream only makes room: what flies is the ticket that's lined up.
    if (t.project !== was.p || !was.from || t.el.classList.contains('open')) continue;
    const f = was.from, dx = f.left - t.r.left + (t.strip ? n * f.width / 3 : 0), dy = f.top - t.r.top + (t.strip ? f.height / 2 : 0), sx = t.strip ? f.width / 3.4 / t.r.width : f.width / t.r.width, sy = t.strip ? 2.4 : f.height / t.r.height;
    const amber = getComputedStyle(document.documentElement).getPropertyValue('--needs-you'), start = { borderColor: amber, backgroundColor: t.strip ? amber : getComputedStyle(document.documentElement).getPropertyValue('--needs-tint') };
    t.el.animate([{ transformOrigin: '0 0', transform: `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})`, opacity: t.strip ? 1 : .5 }, { transformOrigin: '0 0', transform: 'none', opacity: 1 }], { duration: 680, easing: EASE });
    (t.strip ? t.el : t.el.firstElementChild).animate([start, { ...start, offset: .4 }, {}], { duration: 1600, easing: 'ease-out' });
    n += 1;
  }
  const to = document.querySelector(`.goal[data-k="${was.p}"] .asked`)?.getBoundingClientRect();
  if (to) for (const [k, o] of was.things) if (!keys.has(k) && o.project === was.p && !o.el.classList.contains('open')) {
    const ghost = Object.assign(document.createElement('div'), { className: `ghost ${o.strip ? 'strip' : 'block'}`, innerHTML: o.inside }); ghost.setAttribute('aria-hidden', 'true');
    Object.assign(ghost.style, { left: `${o.r.left}px`, top: `${o.r.top}px`, width: `${o.r.width}px`, height: `${o.r.height}px` }); document.body.append(ghost);
    ghost.animate([{ transform: 'none', opacity: 1 }, { transform: `translateY(${to.top + to.height / 2 - o.r.top}px) scale(.9)`, opacity: 0 }], { duration: 300, easing: 'cubic-bezier(.4, 0, .7, .2)' }).finished.finally(() => ghost.remove());
  }
  if (was.p && (n || keys.size < was.things.size)) document.querySelectorAll(`.goal[data-k="${was.p}"] .count`).forEach((el) => el.animate([{ backgroundColor: 'var(--fill)', boxShadow: '0 0 0 4px var(--fill)' }, { backgroundColor: 'transparent', boxShadow: '0 0 0 4px transparent' }], { duration: 1400, easing: 'ease-out' }));
}

/** To the left of the blocks, level with their three lines: the stream's name, what's done, and how far it is. */
function stem(g, done, all) {
  const p = g.project, id = g.lead, rests = S.paused[p] && !ended(), time = left(g, true), open = S.open[`list-${p}`] === 'done', since = done.filter((t) => t.landed).length;
  const far = `<span class="of"><span class="count">${rests ? '<b>Paused</b>, ' : ended() ? '' : `${g.phase || 'Build'}, `}<b>${done.length}</b> of ${all}${grown(g)}${!rests && time ? ', ' : ''}</span>${!rests && time ? `<span>${time}</span>` : ''}${done.length ? DOWN : ''}</span>`;
  const strips = whole(g);
  return `<div class="stem" data-k="stem"><h3><button type="button" class="link" data-do="go:${id}">${esc(chat(id).name)}</button>${stateOf(id) === 'new' || (S.tabs[id] || []).some((t) => S.fresh[t]) ? mark('new') : ''}</h3>${done.length ? `<button type="button" class="thin done" data-k="s-done" data-do="list:${p}/done" aria-expanded="${open}">${strips}${far}<span class="unseen">, what's done${since ? `, ${since} since you left` : ''}</span></button>` : `<div class="thin done none" data-k="s-done">${strips}${far}</div>`}${rests ? act(`pause:${p}`, 'Continue', 'link goes') : ''}</div>`;
}
/** One row. Its three sections are as wide in every row, and a question always stands under them. */
function stream(g) {
  const p = g.project, t = tickets(g), done = t.filter((x) => x.state === 'done'), next = waitingTickets(g), run = ended() ? [] : g.now.map(block), open = list(g, done, next), early = narrow() && S.open[`list-${p}`] === 'done';
  const asks = asksIn(p) || told[p] ? `<div class="asks" data-k="asks"><div class="asked${told[p] ? ' over' : ''}" data-k="wait"${told[p] && tall[p] ? ` style="min-height: ${tall[p]}px"` : ''}>${ask(p)}</div></div>` : '';
  return `<section class="goal${run.length ? '' : ' flat'}" data-k="${p}" aria-label="${esc(chat(g.lead).name)}"><div class="bar-of" data-k="bar">${stem(g, done, t.length)}${early ? open : ''}<div class="flight" data-k="flight">${flight(g, run)}</div>${narrow() ? asks : ''}${ended() ? '' : thin(g, 'next', next)}</div>
    ${early ? '' : open}${narrow() ? '' : asks}</section>`;
}
/** The tickets that belong to no stream. */
function fixesOf(p) {
  const all = ended() ? [] : S.fixes.filter((f) => f.project === p), run = all.filter((f) => f.now).map((f) => block(f.id)), later = all.filter((f) => !f.now);
  if (!all.length) return '';
  return `<section class="goal fixes${run.length ? '' : ' flat'}" data-k="fixes-${p}" aria-label="Small fixes"><div class="bar-of" data-k="bar"><div class="stem"><h3>Small fixes</h3></div><div class="flight" data-k="flight">${run.length ? `<ul class="blocks">${run.join('')}</ul>` : '<p class="idle">Starts when a builder is free</p>'}</div>${later.length ? `<div class="thin next"><span class="strips" aria-hidden="true">${later.map((f) => `<i data-k="t-${f.id}"></i>`).join('')}</span><span class="of">${later.length} lined up</span></div>` : ''}</div></section>`;
}
/** 267, 11: plans that aren't agreed yet. */
const openPlans = () => Object.keys(S.plans).filter((id) => planning(id) && !S.over.includes(id));
/** What waits and has no row: a plan, a lead's question, a draft. One line each. */
const waitLine = (id, what, to = `see:${id}`) => `<button type="button" class="asked plan-waits" data-k="w-${id}" id="w-${id}" data-do="${to}">${mark('needs')}<span><b>${esc(chat(id).name)}</b> has ${what}</span></button>`;
function project(p) {
  const all = goals().filter((g) => g.of === p).map(stream).join('') + fixesOf(p) + plansIn(p).map((m) => waitLine(m, !S.plans[m] || planAsks(m) ? 'a question' : 'a plan to agree')).join('') + backWaits(p).map((id) => waitLine(id, S.back[p].s[id].state === 'plan' ? 'a plan to agree' : 'a design to look at', `stream:${p}/${id}`)).join('') + (p === chat('late').project && draftWaits() ? waitLine('late', 'a draft to send') : '') + (ended() ? openPlans().filter((id) => chat(id).project === p).map((id) => `<button type="button" class="asked plan-waits later" data-k="o-${id}" data-do="see:${id}"><span><b>${esc(chat(id).name)}</b> is still being planned</span></button>`).join('') : '');
  return all ? `<section class="proj" data-k="p-${p}" aria-label="${p}"><h2>${p}</h2><div class="rows">${all}</div></section>` : '';
}
const flight = (g, run) => (run.length ? `<ul class="blocks">${run.join('')}</ul>` : `<p class="idle">${ended() ? 'All done' : idle(g)}</p>`);
/** "8 of 14", and how long still, or that it's paused. */
function howFar(g, here) {
  const f = far(g), rests = S.paused[g.project] && !ended();
  return `<span class="num">${ended() || rests ? '' : `<span class="phase">${g.phase || 'Build'},</span> `}<b>${f.done}</b> of <span class="all">${f.all}</span>${grown(g)}</span>${rests ? `<span class="num rests">Paused</span>` : left(g) ? `<span class="num quiet">${left(g)}</span>` : ''}${rests ? act(`pause:${g.project}`, 'Continue', 'link') : here && !ended() && !held() ? act(`pause:${g.project}`, 'Pause', 'link') : ''}`;
}
/** 267, 5: what landed since the owner left, under the stream it belongs to. */
function sinceList() {
  return `<div class="landed" data-k="landed">${goals().map((g) => { const l = tickets(g).filter((t) => t.landed); return l.length ? `<section data-k="d-${g.project}"><h3>${act(`go:${g.lead}`, esc(chat(g.lead).name), 'link')}<span class="quiet">${g.of}</span></h3><ul>${l.map((t) => `<li>${esc(t.name)}</li>`).join('')}</ul></section>` : ''; }).join('')}</div>`;
}
function now() {
  if (!goals().length && !S.fixes.length) return fresh();
  const n = waits(), todo = toLook().length, landed = goals().flatMap((g) => tickets(g)).filter((t) => t.landed).length;
  return `<section class="now page" data-k="now"><header><h1 aria-live="polite">${n ? `<button type="button" data-do="nextWait">${many(n, 'waits for you', 'wait for you')}</button>` : ended() ? (openPlans().length ? 'Everything agreed is done' : 'All of it is done') : 'Nothing waits for you'}</h1>${landed ? `<button type="button" class="since" data-do="open:since" aria-expanded="${!!S.open.since}"><i></i>${landed} done since you left${DOWN}</button>` : ''}${act('review', todo ? `${todo} decided without you` : 'What was decided without you', 'link')}${landed && S.open.since ? sinceList() : ''}</header>${(S.scene === 'empty' ? PROJECTS : going()).map(project).join('')}</section>`;
}

// What was decided without the owner, one after another.
function did() {
  const all = DID.filter((d) => goals().some((g) => g.lead === d.lead)), todo = toLook(), d = todo[0], n = S.looked.length, back = n ? act('oneBack', 'Back to the one before', 'link') : '';
  const top = `<header>${icon('home', 'Back to Now', 'back')}<h1>Decided without you</h1>${d ? `<span class="num quiet">${todo.length} left</span>` : ''}<div class="far" aria-hidden="true">${all.map((_, i) => `<i title="${name}" class="${i < n ? 'done' : i === n ? 'landed' : ''}"></i>`).join('')}</div></header>`;
  if (!d) { const gone = S.looked.filter((l) => l.how === 'undone'); return `<section class="did" data-k="did">${top}<div class="end"><h2 tabindex="-1" data-head>That was all of it</h2><p>${n - gone.length} kept, ${gone.length} undone. You can still change your mind.</p><ul>${S.looked.map((l) => `<li data-k="${l.id}"${l.how === 'undone' ? ' class="gone"' : ''}><span>${esc(DID.find((x) => x.id === l.id).what)}</span>${act(`flip:${l.id}`, l.how === 'kept' ? 'Undo' : 'Keep it after all', 'link')}</li>`).join('')}</ul><div class="acts">${act('home', 'Back to Now', 'btn go')}</div></div></section>`; }
  return `<section class="did" data-k="did">${top}<div class="one" data-k="${d.id}"><div class="pic">${shot(d.show, d.id)}${MARKED[d.id]?.[1] ? '' : '<p class="quiet nochange">Nothing on the page changes, only the order the work is done in.</p>'}</div><div class="what"><p class="quiet">${chat(d.lead).project}</p><h2 tabindex="-1" data-head>${esc(d.what)}</h2><dl><dt>Why</dt><dd>${esc(d.why)}</dd><dt>What it changed</dt><dd>${esc(d.did)}</dd></dl><div class="acts">${act(`keep:${d.id}`, 'Keep', 'btn go')}${act(`undoIt:${d.id}`, 'Undo')}${act(`talkOver:${d.id}`, 'Talk about it')}</div><p class="quiet back">${esc(d.back)}</p><div class="more">${todo.length > 1 ? act('keepAll', `Keep all ${todo.length}`, 'link') : ''}${back}</div></div></div></section>`;
}
const fresh = () => `<section class="page new" data-k="new"><div><h1>${S.scene === 'empty' && !S.made.length ? 'Nothing is going on yet' : 'What do you want done?'}</h1>${starter()}</div></section>`;
// ---- The chats: the talk, and beside it what it's about ----
const tag = (id, t, back) => (back && S.just[`${id}/${t}`] ? '<em>backlog, just added</em>' : S.from[`${id}/${t}`] && S.just[`${id}/${t}`] ? `<em>from ${esc(S.from[`${id}/${t}`])}</em>` : S.just[`${id}/${t}`] ? '<em>just added</em>' : '');
const item = (id, t, more = '', back = false) => `<li data-k="${esc(t)}"${S.just[`${id}/${t}`] ? ' class="just"' : ''}><span>${esc(t)}</span>${tag(id, t, back) || more}</li>`;
/** 267, 24: while a question is open, what a yes to the plan starts. */
const startsWhat = (p, a) => (a.holds && p.tickets.some((t) => t.t === a.holds) ? `Agree and start ${many(p.tickets.length - 1, 'ticket', 'tickets')}` : `Agree, start without ${a.short}`);
/** The plan while it's being made. It's the same in each tab. */
function planPane(id) {
  const p = S.plans[id], open = planAsks(id), a = open && askOf(id);
  return { name: 'Plan', head: '<h2>The plan so far</h2>', body: `<h3>Outcome</h3><p class="out">${esc(p.out)}</p>${p.agreed.length ? `<h3>Agreed</h3><ul class="agreed">${p.agreed.map((t) => item(id, t, a?.about === t ? '<em class="holds">after your answer</em>' : '')).join('')}</ul>` : ''}<h3>${many(p.tickets.length, 'ticket', 'tickets')}</h3><ol class="steps" data-fit="${id}">${p.tickets.map((t) => item(id, t.t, a?.holds === t.t ? '<em class="holds">after your answer</em>' : t.back ? '<em class="quiet">backlog</em>' : '', t.back)).join('')}</ol>${S.open[`all-${id}`] ? '' : `<button type="button" class="link more-tickets" data-do="open:all-${id}" hidden></button>`}`,
    foot: `${a || S.decided[id] ? `<div class="asked${a ? '' : ' over'}" data-k="wait">${ask(id)}</div>` : ''}<div class="start-it" data-k="agree">${act(`agree:${id}`, a ? startsWhat(p, a) : 'Agree and start', `btn${p.ready && !a ? ' yes' : ''}`)}<p class="quiet">${p.time[0].toUpperCase()}${p.time.slice(1)}. ${held() ? (S.scene === 'down' ? 'Starts once Claude is back.' : '') : a ? a.first : p.ready ? '' : 'Say what\'s missing, or start.'}</p></div>` };
}
/** A stream under way: as on Now, with what was agreed one press away. */
function wayPane(id) {
  const g = goals().find((x) => x.lead === id), p = g.project, t = tickets(g), done = t.filter((x) => x.state === 'done'), next = waitingTickets(g), run = ended() ? [] : g.now.map(block), was = S.plans[id] || AGREED[id], which = S.open[`list-${p}`], open = list(g, done, next);
  return { name: 'Plan', head: howFar(g, true), body: `${thin(g, 'done', done)}${which === 'done' ? open : ''}${done.length === t.length ? '' : `<div class="flight" data-k="flight">${flight(g, run)}</div>${thin(g, 'next', next)}${which === 'next' ? open : ''}`}${act(`open:was-${id}`, `What was agreed${DOWN}`, 'fold').replace('>', ` aria-expanded="${!!S.open[`was-${id}`]}">`)}${S.open[`was-${id}`] ? `<div class="recall" data-k="was"><p class="out">${esc(was.out)}</p><ul class="agreed">${was.agreed.map((x) => item(id, x)).join('')}</ul></div>` : ''}`,
    foot: `${S.shown === id ? `<p class="settled" data-k="begun"><span><b>${S.scene === 'down' ? 'Agreed.' : asksIn(p) ? esc(askOf(p).going) : S.started[id] ? 'Started.' : 'Agreed.'}</b></span>${act(`agree:${id}`, 'Undo', 'link')}</p>` : ''}${asksIn(p) || (S.decided[p] && !S.firm[p] && !ended()) ? `<div class="asked${S.decided[p] ? ' over' : ''}" data-k="wait">${ask(p)}</div>` : ''}` };
}
function pastPane(id) {
  const p = pastOf(id);
  return { name: 'Delivered', head: '<h2>Delivered</h2>', body: `${p.show ? `<div class="pic">${shot(p.show)}</div>` : ''}<p class="out">${esc(p.out)}</p><ul class="agreed">${p.got.map((t) => `<li><span>${esc(t)}</span></li>`).join('')}</ul><p class="quiet">${p.when}</p>${p.later ? `<h3>Left in the backlog</h3><p>${esc(p.later)}</p>` : ''}${act(`open:was-${id}`, `What was agreed${DOWN}`, 'fold').replace('>', ` aria-expanded="${!!S.open[`was-${id}`]}">`)}${S.open[`was-${id}`] ? `<div class="recall" data-k="was"><ul class="agreed">${p.agreed.map((x) => `<li><span>${esc(x)}</span></li>`).join('')}</ul></div>` : ''}`, foot: '' };
}
/** 267, 23: the page a builder makes. On a phone, at phone size; else it says that it's the big screen's, and opens large. */
function builtPage(id) {
  if (!narrow()) return shot(id);
  if (ON_PHONE.includes(id)) return shot(id, '', true);
  return `<p class="cap only">There's only a picture of the big screen so far.</p><button type="button" class="seen" data-do="open:large-${id}" aria-label="Look at the picture, large">${shot(id)}<span class="link">Look at it large</span></button>`;
}
const bigPage = (id) => (S.open[`large-${id}`] && narrow() && PAGES[id] ? `<div class="over-all" data-k="large" role="dialog" aria-label="The page, large">${act(`open:large-${id}`, 'Close')}<div class="pan" tabindex="0">${shot(id)}</div></div>` : '');
/** What a chat is about, or nothing. */
function paneOf(id) {
  const c = chat(id), up = streamOf(id);
  if (c.kind === 'build') return PAGES[id] ? { name: 'Page', head: '', body: `${builtPage(id)}${ended() ? '<p class="cap">The page as it was merged</p>' : stateOf(id) === 'stopped' ? `<p class="cap">The page as it was when it ${S.all ? 'stopped' : S.scene === 'down' && !S.halted[id] && !S.paused[keyOf(id)] ? 'began to wait' : 'paused'}</p>` : ''}`, foot: '' } : null;
  if (id === 'late' && !S.drafted) return null;
  if (id === 'late') return { name: 'Draft', head: '<h2>Draft for SHOP-212</h2>', body: draft(), foot: `<div class="start-it" data-k="send">${S.sent ? `<p class="settled"><span><b>Sent</b> to SHOP-212.</span>${act('unsend', 'Delete it there', 'link')}</p>` : S.waits.late ? `<button type="button" class="btn yes" data-do="sendDraft" disabled>Send to SHOP-212</button><p class="quiet" role="status">${S.scene === 'down' ? 'Updating draft once Claude is back' : 'Updating draft'}</p>` : act('sendDraft', 'Send to SHOP-212', 'btn yes')}</div>` };
  if (c.past) return pastPane(id);
  return goalOf(up) && goals().some((g) => g.lead === up) ? wayPane(up) : planning(up) ? planPane(up) : null;
}
/** 267, 25: the question that stands beside this talk on a laptop. A builder's chat has none. */
function openQuestion(id) {
  const up = streamOf(id); if (chat(id).kind === 'build' || chat(id).past) return '';
  if (goalOf(up) && goals().some((g) => g.lead === up)) { const p = goals().find((x) => x.lead === up).project; return asksIn(p) ? p : ''; }
  return planning(up) && planAsks(up) ? up : '';
}
/** The six steps, over the whole width, in the same place for each builder. */
const steps = (id) => { const n = at(id), s = stateOf(id), rests = rested(id) && !(id === 'wallet' && S.wallet !== 'ok'); return `<ol class="six ${s}" aria-label="Where it is">${FLOW.map((name, i) => `<li class="${i < n ? 'was' : i === n && !rests ? 'is' : ''}"${i === n ? ' aria-current="step"' : ''}><i></i><span>${name}</span></li>`).join('')}</ol>`; };
function conv(id, other) {
  const c = chat(id), up = streamOf(id), it = other ? null : paneOf(id), tight = narrow(), shows = it && tight && S.pane === 'about', builder = c.kind === 'build', wantsYou = it && (id === 'late' ? draftWaits() : goalOf(up) ? asksIn(keyOf(up)) : planWaits(up)) && !builder;
  const tabs = builder || c.kind === 'free' || c.past || !(S.plans[up] || goalOf(up)) ? [] : [up, ...(S.tabs[up] || [])];
  const tabOf = (t) => { const s = S.fresh[t] ? 'new' : S.waits[t] && t !== id ? 'work' : !tight && planning(up) && planAsks(up) && (askOf(up).at === t || (askOf(up).at !== up && !tabs.includes(askOf(up).at) && t === up)) ? 'needs' : ''; return `<button type="button" class="tab" data-k="tab-${t}" data-do="${tight && t === id ? 'pane:talk' : `go:${t}`}"${t === id && !shows ? ' aria-current="true"' : ''}>${s ? mark(s) : ''}${t === up ? (tabs.length > 1 ? 'Main' : 'Talk') : esc(chat(t).name)}</button>`; };
  const side = tight && it ? `<button type="button" class="tab last" data-do="pane:about"${shows ? ' aria-current="true"' : ''}>${wantsYou ? mark('needs') : ''}${it.name}${wantsYou && it.name === 'Plan' ? ', 1 question' : ''}</button>` : '';
  const row = tabs.length === 1 && !tight ? act(`tab:${up}`, `${ICON.plus}Side chat`, 'add') : tabs.length ? `<div class="tabs" role="group" aria-label="Chats in this stream">${tabs.map(tabOf).join('')}${icon(`tab:${up}`, 'New side chat', 'plus')}</div>` : side ? '<div class="tabs"><button type="button" class="tab" data-do="pane:talk"' + (shows ? '' : ' aria-current="true"') + '>Talk</button></div>' : '';
  const top = builder ? `${act(`go:${c.under || 'now'}`, c.under ? esc(chat(c.under).name) : 'Now', 'link up')}<svg class="to" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 2 6.5 5 3.5 8"/></svg><h1>${esc(c.name)}</h1>` : `<h1>${esc(chat(up).name)}</h1>`;
  const what = c.empty ? '<p class="step">Another chat about the same plan. It knows what was agreed, not what was said in Main.</p>' : '';
  return `<section class="conv${it && !tight ? ' two' : ''}${builder ? ' builder' : ''}" data-k="${id}"><header class="top">${top}${row}${side}<div class="tools">${stopOne(id)}${c.kind === 'quick' ? act(`away:${id}`, S.away.includes(id) ? 'Bring back' : 'Put away', 'link') : ''}${other ? icon('alone', 'Close', 'close') : ''}</div></header>${builder ? steps(id) : ''}
    ${shows ? '' : `<div class="chat" data-k="chat"><div class="scroll" data-end="${id}">${what}${talk(id)}</div><button type="button" class="btn to-end" data-do="toEnd"${up_(id) ? '' : ' hidden'}>To the end${DOWN}</button>${other && streamOf(S.view) !== up && (goalOf(up) ? asksIn(keyOf(up)) : planAsks(up) && planning(up)) ? `<div class="asked beside" data-k="wait">${ask(goalOf(up) ? keyOf(up) : up)}</div>` : ''}${tight && !other && openQuestion(id) ? `<div class="asked beside" data-k="wait">${ask(openQuestion(id))}</div>` : ''}${box(id, 'Say something', { build: 'Builder', free: 'Analyst' }[c.kind] || 'Lead')}</div>`}
    ${it && (!tight || shows) ? `<aside class="about a-${it.name.toLowerCase()}" data-k="about" aria-label="${it.name}">${it.head ? `<header>${it.head}</header>` : ''}<div class="body">${it.body}</div>${it.foot ? `<div class="foot-of">${it.foot}</div>` : ''}</aside>` : ''}${shows && builder ? bigPage(id) : ''}</section>`;
}
const up_ = (id) => up && S.view === id;
/** 270: a menu; on a phone it's a sheet from below. */
const menu = (k, items) => `<button type="button" class="scrim" data-do="shutMenus" aria-label="Close the menu" tabindex="-1"></button><div class="menu" role="menu" data-k="menu-${k}">${items.map(([to, words]) => `<button type="button" role="menuitem" data-do="${to}">${words}</button>`).join('')}</div>`;
/** 270: the places, at the bottom of a phone. */
function phoneBar() {
  const tab = (to, ic, words, on) => `<button type="button" data-do="${to}"${on ? ' aria-current="page"' : ''}>${ICON[ic]}<span>${words}</span></button>`;
  const back = isBack(S.view) ? S.view : `back/${(!isBack(S.view) && chat(S.view)?.project) || going()[0] || PROJECTS[0]}`;
  return `<nav class="tabbar" aria-label="Places">${tab('go:now', 'now', 'Now', !S.nav && S.view === 'now')}${tab('nav', 'chats', 'Chats', S.nav)}${tab(`go:${back}`, 'backlog', 'Backlog', !S.nav && isBack(S.view))}${tab('menu:more', 'more', 'More', S.open['menu-more'])}</nav><button type="button" class="fab" data-do="go:new" aria-label="New message">${ICON.plus}</button>${S.open['menu-more'] ? menu('more', [['review', 'Decided without you'], ...(stopAll() ? [['stopAll', 'Stop all work']] : [])]) : ''}`;
}
const view = (id, other) => (id === 'now' ? now() : id === 'did' ? did() : id === 'new' ? fresh() : isBack(id) ? backlog(id.slice(5)) : conv(id, other));
function RENDER() {
  const name = S.nav ? 'All work' : { now: 'Now', new: 'New', did: 'Now' }[S.view] || (isBack(S.view) && S.view.slice(5)) || chat(chat(S.view).kind === 'build' ? S.view : streamOf(S.view)).name;
  const inside = !S.nav && (isBack(S.view) ? talks() && narrow() : !!chat(S.view) || S.view === 'did');
  return `<button type="button" class="skip btn go" data-do="skip">To the work</button><div class="frame${S.nav ? ' nav' : ''}${inside ? ' in-page' : ' top-level'}${S.view === 'now' && !S.nav && !passed ? ' at-now' : ''}${S.view === 'did' && !S.nav ? ' at-did' : ''}"><div class="bar">${inside ? icon('nav', 'Back to Chats', 'back') : ''}<b>${esc(S.nav ? 'Chats' : name)}</b>${waits() && !S.nav && (S.view !== 'now' || passed) ? act(S.view === 'now' ? 'nextWait' : 'go:now', `<i aria-hidden="true"></i>${many(waits(), 'waits', 'wait')}`, 'link waiting') : ''}</div>${side()}<main id="main" tabindex="-1">${down()}<div class="views">${view(S.view)}${S.beside && TWO() && chat(S.view) ? view(S.beside, true) : ''}</div></main>${inside ? '' : phoneBar()}</div>`;
}
