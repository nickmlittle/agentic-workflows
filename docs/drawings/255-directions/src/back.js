
// ---- The backlog: the streams of a project as a map, the same as rows, and a talk beside it ----
const talks = () => (narrow() ? S.pane === 'talk' : !S.shut);
const back = (p) => S.back[p], nameOf = (id) => chat(id).name;
const goalIn = (id) => goals().find((g) => g.lead === id);
/** What a stream comes after, as far as that's still in the backlog. */
const afterOf = (p, id) => back(p).s[id].after.filter(([a]) => back(p).s[a]);
const isDone = (p, id) => back(p).s[id].state === 'done';
const isTurn = (p, id) => afterOf(p, id).every(([a]) => isDone(p, a));
const listed = (l) => (l.length < 2 ? l.join('') : `${l.slice(0, -1).join(', ')} and ${l.at(-1)}`);
/** How it stands: one word for its look, one for the bubble, one for the row, and what it needs from the owner. */
function standing(p, id) {
  const s = back(p).s[id], g = goalIn(id), turn = isTurn(p, id), open = afterOf(p, id).filter(([a]) => !isDone(p, a)).map(([a]) => nameOf(a)), after = open.length ? ` after ${listed(open)}` : '';
  const need = (kind, says, phase) => ({ look: turn ? 'holds' : 'needs', kind, need: says, bubble: turn ? 'Waiting for you' : says, row: turn ? `${phase}. <b>Its turn is here</b>` : `${phase},${after}` });
  if (s.state === 'done') return { look: s.just ? 'done just' : 'done', bubble: 'Done', row: 'Done', fill: 1, tickets: `${s.tickets.length} of ${s.tickets.length} tickets` };
  if (g) {
    const f = far(g), rests = S.all ? 'Stopped' : S.scene === 'down' ? 'Waits for Claude' : S.paused[g.project] ? 'Paused' : '', time = left(g, true), asks = asksIn(g.project);
    return { look: `${rests ? 'halts' : 'builds'}${asks ? ' wants' : ''}`, bubble: asks || S.scene !== 'down' ? `${rests === 'Waits for Claude' ? 'Waits' : rests || g.phase || 'Build'}, ${f.done} of ${f.all}` : rests, ...(asks ? { says: 'Answer a question' } : {}), row: rests ? rests : `${g.phase || 'Build'}${time ? `, ${time}` : ''}`, fill: f.done / f.all, tickets: `${f.done} of ${f.all} tickets`, ...(asks ? { need: 'Answer a question', kind: 'ask' } : {}) };
  }
  if (planning(id)) return planAsks(id) ? need('ask', 'Answer a question', 'Plan') : S.plans[id].ready ? need('plan', 'Agree the plan', 'Plan') : { look: 'prep', bubble: 'Plan, being made', row: 'Plan, being made' };
  const next = afterOf(p, id).every(([a]) => goalIn(a) || isDone(p, a));
  return ({ plan: () => need('plan', 'Agree the plan', 'Plan'), design: () => need('design', 'Look at the design', 'Design'), drawing: () => ({ look: 'prep', bubble: 'Design, being drawn', row: `Design, being drawn,${after}` }), planning: () => ({ look: 'prep', bubble: 'Plan, being made', row: `Plan, being made${after ? `,${after}` : ''}` }), ready: () => ({ look: 'ready', bubble: next ? 'Next, by itself' : 'Starts by itself', row: turn ? (S.scene === 'down' ? 'Starts once Claude is back' : S.all ? 'Starts once work goes on' : 'Starts when a builder is free') : `Starts${after}` }), later: () => ({ look: 'later', bubble: 'Later', row: `Later${after ? `,${after}` : ''}` }) }[s.state] || (() => ({ look: 'prep', bubble: 'Plan, being made', row: 'Plan, being made' })))();
}
/** Its tickets, as they are now. */
function ticketsOf(p, id) {
  const s = back(p).s[id], g = goalIn(id), from = { sale: 41, guest: 81, week: 1, cook: 1, walk: 1 }[id] || 1;
  if (g) return tickets(g).map((t, i) => { const own = s.tickets?.find((x) => x.t === t.name); return { n: own?.n || from + i, t: t.name, state: t.state === 'done' ? 'done' : t.id && chat(t.id)?.kind === 'build' && g.now.includes(t.id) ? 'now' : 'wait', id: g.now.includes(t.id) ? t.id : '', late: t.id ? !!S.off[`${g.project}-${t.id}`] : false }; });
  if (!s.tickets && S.plans[id]) return S.plans[id].tickets.map((t, i) => ({ n: from + i, t: t.t, state: 'wait' }));
  return (s.tickets || []).map((t) => ({ ...t, state: s.state === 'done' ? 'done' : 'wait' }));
}

// Where each bubble stands. To the right of all it comes after, and no line runs behind a bubble it has nothing to do with.
const pen = document.createElement('canvas').getContext('2d');
/** How many lines a name takes in a bubble. */
function linesOf(name, wide) { pen.font = `650 14px ${getComputedStyle(document.body).fontFamily}`; let n = 1, had = ''; for (const w of name.split(' ')) { const next = had ? `${had} ${w}` : w; if (had && pen.measureText(next).width > wide) { n += 1; had = w; } else had = next; } return n; }
function plot(p) {
  const s = back(p).s, ids = Object.keys(s), deep = {}, up = (id) => afterOf(p, id).map(([a]) => a);
  const depth = (id) => (deep[id] ??= up(id).length ? 1 + Math.max(...up(id).map(depth)) : 0);
  ids.forEach(depth); const most = Math.max(0, ...Object.values(deep));
  // What's for later and waits for nothing doesn't stand among what's being built.
  for (const id of ids) if (s[id].state === 'later' && !up(id).length && !ids.some((x) => up(x).includes(id))) deep[id] = Math.max(1, most);
  const over = (a, b) => up(b).some((x) => x === a || over(a, x)), edges = ids.flatMap((b) => up(b).filter((a) => !up(b).some((x) => x !== a && over(a, x))).map((a) => ({ a, b, via: [] })));
  const cols = Math.max(0, ...Object.values(deep)) + 1, lane = {};
  for (let c = 0; c < cols; c += 1) {
    const here = [...edges.filter((e) => deep[e.a] < c && deep[e.b] > c).map((e) => ({ e, want: e.via.at(-1)?.l ?? lane[e.a] })), ...ids.filter((id) => deep[id] === c).map((id) => { const l = edges.filter((e) => e.b === id).map((e) => e.via.at(-1)?.l ?? lane[e.a]); return { id, want: l.length ? l.reduce((x, y) => x + y, 0) / l.length : Math.min(ids.indexOf(id), Math.max(-1, ...Object.values(lane)) + 1) }; })];
    const taken = new Set();
    here.map((x, i) => ({ ...x, i })).sort((x, y) => x.want - y.want || x.i - y.i).forEach((x) => {
      const base = Math.round(x.want); let l = c ? base : 0; if (c) for (let d = 0; ; d += 1) { if (!taken.has(base + d)) { l = base + d; break; } if (base - d >= 0 && !taken.has(base - d)) { l = base - d; break; } } else while (taken.has(l)) l += 1;
      taken.add(l); if (x.id) lane[x.id] = l; else x.e.via.push({ c, l });
    });
  }
  return { ids, deep, lane, edges, cols };
}
const mapWide = () => innerWidth - 260 - (S.shut ? 0 : innerWidth >= 1600 ? 400 : 320);
function map(p) {
  const { ids, deep, lane, edges, cols } = plot(p), room = mapWide() - 40, big = innerWidth >= 1600, most = big ? 208 : 184;
  const even = (room - (Math.max(cols, 4) - 1) * 28) / Math.max(cols, 4), w = even < 156 ? 172 : Math.floor(Math.min(most, even)), gap = cols > 1 ? Math.floor(Math.min(big ? 84 : 60, Math.max(28, (room - cols * w) / (cols - 1)))) : 0;
  const tallest = Math.max(...ids.map((id) => 30 + 18 * Math.min(3, linesOf(nameOf(id), w - 36)) + (standing(p, id).says ? 17 : 0))), high = Object.fromEntries(ids.map((id) => [id, tallest])), lanes = Math.max(...Object.values(lane), ...edges.flatMap((e) => e.via.map((v) => v.l))) + 1, tops = [];
  let y = 14; for (let l = 0; l < lanes; l += 1) { const h = Math.max(20, ...ids.filter((id) => lane[id] === l).map((id) => high[id])); tops.push([y, h]); y += h + 12; }
  const x = (c) => 20 + c * (w + gap), mid = (l) => tops[l][0] + tops[l][1] / 2;
  const wires = edges.map((e) => `<path data-k="e-${e.a}-${e.b}" data-a="${e.a}" data-b="${e.b}" class="wire ${standing(p, e.b).look === 'later' ? 'later' : standing(p, e.a).look.startsWith('builds') ? 'live' : ''}" data-via="${e.via.map((v) => `${x(v.c)},${mid(v.l)},${x(v.c) + w}`).join(';')}"></path>`).join('');
  return `<div class="atlas" data-k="atlas"><div class="map" data-k="map" role="group" aria-label="The streams, in the order they're built"><div class="field" style="width:${x(cols - 1) + w + 20}px;height:${y + 2}px"><svg class="wires" aria-hidden="true">${wires}</svg>${ids.sort((a, b) => deep[a] - deep[b] || lane[a] - lane[b]).map((id) => {
    const st = standing(p, id), l = lane[id];
    return `<button type="button" class="bub ${st.look}" data-k="n-${id}" data-s="${id}" data-do="stream:${p}/${id}" aria-expanded="${S.row[p] === id}" style="left:${x(deep[id])}px;top:${tops[l][0] + (tops[l][1] - high[id]) / 2}px;width:${w}px;height:${high[id]}px">${st.fill ? `<i style="width:${st.fill * 100}%"></i>` : ''}<span class="nm"><b>${esc(nameOf(id))}</b><small>${st.bubble}</small>${st.says ? `<small class="says">${st.says}</small>` : ''}${afterOf(p, id).length ? `<span class="unseen">, after ${esc(listed(afterOf(p, id).map(([a]) => nameOf(a))))}</span>` : ''}</span></button>`;
  }).join('')}${ids.filter((id) => back(p).s[id].moved || back(p).s[id].fresh).map((id) => `<em class="tag" data-k="g-${id}" style="left:${x(deep[id]) + 16}px;top:${tops[lane[id]][0] + (tops[lane[id]][1] - high[id]) / 2 - 10}px">${back(p).s[id].moved ? 'moved' : 'new'}</em>`).join('')}</div></div><div class="ends" data-k="ends"></div><div class="goers" data-k="goers">${act('behind', '', 'ahead behind').replace('>', ' hidden>')}${act('ahead', '', 'ahead').replace('>', ' hidden>')}</div></div>`;
}

// ---- The rows: the same plan, a line for each stream ----
function ticketRow(p, id, t) {
  const key = `${p}/${t.n}`, open = S.tick === key, edits = open && S.edit === key, title = S.texts[key]?.t || t.t, going = !!goalIn(id), half = S.drafts[`text-${key}`] ?? S.drafts[`name-${key}`], tag = half !== undefined && !edits ? 'not saved yet' : S.texts[key] ? 'you changed it' : t.tag;
  const where = t.state === 'now' ? (t.id === 'wallet' && S.wallet === 'stuck' ? '<em class="bad">Bank busy</em>' : `<em class="quiet">${FLOW[at(t.id)] || ''}</em>`) : t.late ? '<em class="quiet">held off</em>' : '';
  const text = textOf(key, t.t), said = text.split('\n').filter((x) => x.trim()).map((x) => (x.startsWith('- ') ? `<li>${esc(x.slice(2))}</li>` : `<p>${esc(x)}</p>`)).join('').replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
  return `<li class="tk${open ? ' open' : ''}${edits ? ' edits' : ''}${t.tag ? ' just' : ''}" data-k="t-${t.n}" data-t="${t.n}"><button type="button" class="line" data-do="tick:${p}/${t.n}" aria-expanded="${open}"><span>${t.state === 'done' ? mark('done') : ''}${esc(title)}</span>${tag ? `<em>${tag}</em>` : where}</button>${open ? `<div class="text">${edits ? `${going ? '' : `<label class="unseen" for="name-${key}">Name</label><input id="name-${key}" data-draft="name-${key}" value="${esc(S.drafts[`name-${key}`] ?? title)}">`}<label class="unseen" for="text-${key}">What it says</label><textarea id="text-${key}" data-draft="text-${key}" rows="${Math.min(12, text.split('\n').length + 2)}">${esc(S.drafts[`text-${key}`] ?? text)}</textarea><div class="acts">${act(`save:${key}`, 'Save', 'btn go')}${act('unedit', 'Cancel')}</div>${S.empty ? '<p class="bad" role="alert">It needs a name and a text.</p>' : t.state === 'now' ? '<p class="quiet">Its builder is told.</p>' : ''}` : `${said}<div class="acts">${t.state === 'done' ? '' : act(`edit:${key}`, 'Change it', 'link')}${t.id ? act(`go:${t.id}`, 'Open its builder', 'link') : ''}${S.texts[key] ? act(`unsave:${key}`, 'Undo your change', 'link') : ''}<span class="quiet">Ticket ${t.n}</span></div>`}</div>` : ''}</li>`;
}
/** What a row opens to: the outcome, why it stands here, the design, the tickets, and then what's asked. */
function inside(p, id, st) {
  const s = back(p).s[id], all = ticketsOf(p, id), done = all.filter((t) => t.state === 'done'), rest = all.filter((t) => t.state !== 'done').sort((a, b) => (b.state === 'now') - (a.state === 'now')), shows = S.open[`done-${id}`] || !rest.length, why = afterOf(p, id), g = goalIn(id), ways = g || planning(id) || s.state === 'done';
  const asks = st.kind === 'ask' || (g && S.decided[g.project]) ? `<div class="asked${S.decided[g ? g.project : id] ? ' over' : ''}" data-k="wait">${ask(g ? g.project : id)}</div>` : '';
  const agreed = s.was && s.state !== 'done' ? `<p class="settled"><span><b>Agreed.</b> ${g ? (S.started[id] ? 'A builder has started.' : 'It starts when a builder is free.') : held() ? `It starts ${isTurn(p, id) ? '' : `after ${esc(listed(why.map(([a]) => nameOf(a))))}, `}once ${S.scene === 'down' ? 'Claude is back' : 'work goes on'}.` : isTurn(p, id) ? 'It starts when a builder is free.' : `It starts by itself, after ${esc(listed(why.filter(([a]) => !isDone(p, a)).map(([a]) => nameOf(a))))}.`}</span>${act(`disagree:${p}/${id}`, 'Undo', 'link')}</p>` : '';
  const acts = [st.kind === 'plan' ? act(`yes:${p}/${id}`, isTurn(p, id) ? 'Agree and start' : 'Agree', 'btn yes') : st.kind === 'design' ? act(`yes:${p}/${id}`, isTurn(p, id) ? 'Looks good, start' : 'Approve design', 'btn yes') : '', ways ? act(`go:${id}`, s.state === 'done' ? 'See what was delivered' : 'Open its chat', st.need && st.kind !== 'ask' ? 'btn' : 'link') : act(`speak:${p}/${id}`, st.kind === 'design' ? 'Change something' : 'Talk about it', st.need ? 'btn' : 'link'), g && !ended() && !held() ? act(`pause:${g.project}`, S.paused[g.project] ? 'Continue' : 'Pause', 'link') : ''].join('');
  const pic = s.design && ['design', 'ready'].includes(s.state) ? `<button type="button" class="pic" data-do="big:${p}/${id}" aria-label="Look at the design, large">${shot(s.design)}<span>Look at it large</span></button>` : '', does = `<div class="acts">${acts}</div>`, first = !!st.need && st.kind !== 'ask' || !!s.was;
  return `<div class="inside" data-k="in">${asks}<div class="gist${pic ? ' seen' : ''}"><div>${s.out ? `<p class="out">${esc(s.out)}</p>` : ''}${s.agreed?.length ? `<ul class="agreed">${s.agreed.map((x) => `<li><span>${esc(x)}</span></li>`).join('')}</ul>` : ''}${why.map(([a, w]) => `<p class="quiet">After ${esc(nameOf(a))}: ${esc(w)}.</p>`).join('')}${st.kind === 'design' && !isTurn(p, id) ? '<p class="quiet">Once you approve the design, it\'s built by itself.</p>' : ''}${agreed}${first ? does : ''}</div>${pic}</div>
    <ul class="tks">${rest.map((t) => ticketRow(p, id, t)).join('')}</ul>${done.length && rest.length ? act(`open:done-${id}`, `${done.length} done${DOWN}`, 'fold').replace('>', ` aria-expanded="${!!shows}">`) : ''}${shows && done.length ? `<ul class="tks was">${done.map((t) => ticketRow(p, id, t)).join('')}</ul>` : ''}
    ${first ? '' : does}</div>`;
}
const chevron = '<svg class="chev" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 2 6.5 5 3.5 8"/></svg>';
function streamRow(p, id) {
  const st = standing(p, id), open = S.row[p] === id, s = back(p).s[id], n = ticketsOf(p, id).length;
  return `<section class="brow ${st.look}${open ? ' open' : ''}${s.moved ? ' moved' : ''}" data-k="r-${id}" data-s="${id}" aria-label="${esc(nameOf(id))}"><i class="dot" aria-hidden="true"><i style="height:${(st.fill || 0) * 100}%"></i></i><div class="head"><button type="button" class="line" data-do="stream:${p}/${id}" aria-expanded="${open}">${chevron}<b>${esc(nameOf(id))}</b><span class="how">${open ? st.row.replace(/(, | )after .*$/, '').replace(/^Starts$/, 'Starts by itself') : st.row}${s.moved ? ' <em>moved</em>' : s.fresh ? ' <em>new</em>' : ''}</span><span class="n">${st.tickets || many(n, 'ticket', 'tickets')}</span></button><span class="slot">${st.need && !open ? act(`stream:${p}/${id}`, `${st.need}<span class="unseen">: ${esc(nameOf(id))}</span>`, `btn${st.look === 'holds' ? ' yes' : ' soon'}`).replace('>', ' aria-expanded="false">') : ''}</span></div>${open ? inside(p, id, st) : ''}</section>`;
}
/** In the order they're built: what's under way, what comes after it, and at the end what's for later. */
function inOrder(p) { const { ids, deep, lane } = plot(p), rank = (id) => ({ builds: 0, halts: 0, done: 1, later: 3 })[standing(p, id).look.split(' ')[0]] ?? 2; return ids.sort((a, b) => rank(a) - rank(b) || deep[a] - deep[b] || lane[a] - lane[b]); }
/** The design, as large as the room. The talk stays beside it. */
function large(p, id) {
  const s = back(p).s[id], asks = s.state === 'design';
  return `<div class="board big" data-k="big"><header class="aim">${icon('big:', 'Back to the backlog', 'back')}<h1>${esc(nameOf(id))}</h1><div class="acts">${asks ? `${isTurn(p, id) ? '' : '<span class="then">Once approved, it\'s built by itself.</span>'}` + act(`yes:${p}/${id}`, isTurn(p, id) ? 'Looks good, start' : 'Approve design', 'btn yes') + act(`speak:${p}/${id}`, 'Change something') : ''}</div></header><div class="sheet" tabindex="0" role="group" aria-label="The design">${shot(s.design)}</div></div>`;
}
function backlog(p) {
  const b = back(p), ids = Object.keys(b.s).length ? inOrder(p) : [], id = `back/${p}`, tight = narrow(), talking = talks(), only = !ids.length, open = S.row[p] === 'loose' || only;
  const loose = b.loose.length ? `<section class="brow loose${open ? ' open' : ''}" data-k="r-loose" aria-label="Not in a stream yet"><div class="head"><button type="button" class="line" data-do="stream:${p}/loose" aria-expanded="${open}">${chevron}<b>Not in a stream yet</b><span class="how"></span><span class="n">${many(b.loose.length, 'ticket', 'tickets')}</span></button><span class="slot"></span></div>${open ? `<div class="inside" data-k="in"><ul class="tks">${b.loose.map((t) => ticketRow(p, '', { ...t, state: 'wait' })).join('')}</ul></div>` : ''}</section>` : '';
  const head = `<header class="aim"><h1>${p}</h1><p>${esc(b.dir)}</p>${!talking && !tight ? act('shut', `${S.fresh[id] ? mark('new') : ''}Talk`) : ''}</header>`;
  const tabs = tight ? `<div class="tabs two" role="group" aria-label="The backlog and its talk"><button type="button" class="tab" data-do="pane:about"${talking ? '' : ' aria-current="true"'}>Backlog</button><button type="button" class="tab" data-do="pane:talk"${talking ? ' aria-current="true"' : ''}>${S.fresh[id] ? mark('new') : ''}Talk</button></div>` : '';
  const aside = `<aside class="chat" data-k="chat" aria-label="Talk about the backlog">${tight ? '' : `<header><h2>Talk about the backlog</h2>${icon('shut', 'Close the talk', 'close')}</header>`}<div class="scroll" data-end="${id}">${talk(id)}</div>${box(id, 'Say something', 'Lead')}</aside>`;
  if (S.big.startsWith(`${p}/`) && back(p).s[S.big.slice(p.length + 1)]?.design) return `<section class="backlog${talking && !tight ? ' two' : ''}" data-k="${id}" data-p="${p}">${tabs}${tight && talking ? '' : large(p, S.big.slice(p.length + 1))}${talking ? aside : ''}</section>`;
  const tells = `<p class="unseen" role="status" data-k="tell">${esc(S.tell)}</p>`;
  const plan = `<div class="board" data-k="board">${head}${ids.length > 2 && !tight ? map(p) : ''}<div class="streams" data-k="streams">${tight && ids.length ? '<svg class="rail" data-k="rail" aria-hidden="true"></svg>' : ''}${ids.map((x) => streamRow(p, x)).join('')}${loose}${!ids.length && !loose ? '<p class="none">Nothing here yet. Say in the talk what you want to have, and it becomes tickets. Tickets that belong together become a stream, and the streams are built in order.</p>' + (tight ? act('pane:talk', 'Talk') : '') : ''}</div></div>`;
  return `<section class="backlog${talking && !tight ? ' two' : ''}" data-k="${id}" data-p="${p}">${tells}${tabs}${tight && talking ? '' : plan}${talking ? aside : ''}</section>`;
}

// ---- What happens in it ----
const cutAt = (x) => { const i = x.lastIndexOf('/'); return [x.slice(0, i), x.slice(i + 1)]; };
Object.assign(ACTS, {
  /** From anywhere to a stream in the backlog. Pressed there, it opens and closes. */
  stream: (key) => { const [p, id] = cutAt(key), here = S.view === `back/${p}`; if (!here) { ACTS.go(`back/${p}`); focusOn(`[data-k="r-${id}"] .line`); S.row[p] = ''; } S.row[p] = S.row[p] === id ? '' : id; S.tick = ''; S.edit = ''; S.big = ''; focusOn(`[data-k="r-${id}"] .line`); if (S.row[p]) bring = '.brow.open'; },
  big: (key) => { const [p, id] = S.big ? cutAt(S.big) : []; S.big = key; focusOn(key ? '[data-do="big:"]' : `[data-do="big:${p}/${id}"]`); },
  ahead: () => { const m = document.querySelector('.map'); m.scrollBy({ left: m.clientWidth * .7, behavior: calm.matches ? 'auto' : 'smooth' }); },
  behind: () => { const m = document.querySelector('.map'); m.scrollBy({ left: -m.clientWidth * .7, behavior: calm.matches ? 'auto' : 'smooth' }); },
  goto: (id) => { sight(document.querySelector(`.bub[data-s="${id}"]`)); focusOn(`[data-k="n-${id}"]`); },
  shut: () => { S.shut = !S.shut; if (!S.shut) { delete S.fresh[S.view]; focusOn(`box-${S.view}`); } else focusOn('[data-do="shut"]'); },
  tick: (key) => { S.tick = S.tick === key ? '' : key; S.edit = ''; bring = '.tk.open'; },
  edit: (key) => { S.edit = key; S.empty = false; focusOn(`text-${key}`); bring = '.tk.open'; },
  unedit: () => { const key = S.edit; delete S.drafts[`text-${key}`]; delete S.drafts[`name-${key}`]; S.edit = ''; S.empty = false; focusOn(`[data-do="edit:${key}"]`); bring = '.tk.open'; },
  save: (key) => { const body = S.drafts[`text-${key}`], t = S.drafts[`name-${key}`]; S.empty = (body !== undefined && !body.trim()) || (t !== undefined && !t.trim()); if (S.empty) { focusOn(body !== undefined && !body.trim() ? `text-${key}` : `name-${key}`); return; } if (body || t) S.texts[key] = { ...S.texts[key], ...(body?.trim() ? { body } : {}), ...(t?.trim() ? { t: t.trim() } : {}) }; S.edit = ''; delete S.drafts[`text-${key}`]; delete S.drafts[`name-${key}`]; focusOn(`[data-do="tick:${key}"]`); },
  unsave: (key) => { delete S.texts[key]; focusOn(`[data-do="tick:${key}"]`); },
  /** The owner agrees the plan, or the design. If its turn is here it starts, and else once all it comes after is done. */
  yes: (key) => { const [p, id] = cutAt(key); S.big = ''; if (planning(id)) { back(p).s[id].was = 'going'; ACTS.agree(id); } else { const s = back(p).s[id]; s.was = s.state; s.state = 'ready'; if (isTurn(p, id) && !held()) starts(p, id); } focusOn(`[data-do="disagree:${key}"]`); },
  disagree: (key) => { const [p, id] = cutAt(key), s = back(p).s[id], was = s.was; delete s.was; if (was === 'going') ACTS.agree(id); else { s.state = was; delete S.plans[id]; delete S.agreed[id]; delete S.started[id]; } focusOn(`[data-do="yes:${key}"]`); },
  speak: (key) => { const [p, id] = cutAt(key), at = `back/${p}`; const had = S.drafts[at] || ''; S.drafts[at] = about(nameOf(id), (NEXT[at] || []).includes(had) ? '' : had.replace(/^About [^:]*: /, '')); S.shut = false; S.pane = 'talk'; delete S.fresh[at]; focusOn(`box-${at}`); },
/** Takes back the lead's last change. What was agreed or answered since stays. */
  unback: () => {
    const p = S.view.slice(5), w = S.trail[p].pop(), now = back(p), b = JSON.parse(w.back), l = S.said[S.view], i = l.findIndex((m) => m.undo === w.id); let from = i; while (from > 0 && !l[from].me) from -= 1;
    for (const x of Object.keys(b.s)) if (now.s[x]) b.s[x] = { ...now.s[x], after: b.s[x].after, moved: false, fresh: false }; S.back[p] = b; S.row[p] = b.s[w.row] || w.row === 'loose' ? w.row : ''; S.big = '';
    if (!S.drafts[S.view] || NEXT[S.view]?.includes(S.drafts[S.view])) S.drafts[S.view] = l[from].me; l.splice(from, i - from + 1); settle(p); focusOn(`box-${S.view}`);
  },
});
const seenTalk = ACTS.pane;
ACTS.pane = (which) => { seenTalk(which); if (!isBack(S.view)) return; if (which === 'talk') delete S.fresh[S.view]; else { bring = S.lead[S.view.slice(5)] || ''; delete S.lead[S.view.slice(5)]; } };
/** Work goes on: what was agreed meanwhile starts. */
const stopsAll = ACTS.stopAll;
ACTS.stopAll = () => { stopsAll(); if (!S.all) for (const p of PROJECTS) onward(p); };
const starts = (p, id) => { S.trail[p] = []; const s = back(p).s[id]; for (const t of s.tickets) { const key = `${p}/${t.n}`, own = S.texts[key]; if (own?.t) { TEXT[t.t] && !own.body && (own.body = TEXT[t.t]); t.t = own.t; delete own.t; } } S.plans[id] = { out: s.out, agreed: s.agreed || [], tickets: s.tickets.map((t) => ({ t: t.t })), time: '', hours: s.hours, ready: true }; S.started[id] = free(); S.agreed[id] = true; s.state = 'going'; };
/** Escape closes one thing at a time. */
function closeOne() {
  const p = S.view.slice(5);
  if (S.big) ACTS.big(''); else if (S.edit) { focusOn(`[data-do="edit:${S.edit}"]`); S.edit = ''; } else if (S.tick) { focusOn(`[data-do="tick:${S.tick}"]`); S.tick = ''; } else if (S.row[p] && !document.activeElement?.closest?.('.chat')) { focusOn(`[data-k="r-${S.row[p]}"] .line`); S.row[p] = ''; } else return false;
  return true;
}
/** Leaving it: what's finished has been seen, and what was new isn't any more. */
function leaveBack(from, to) {
  if (!isBack(from) || from === to) return;
  const b = back(from.slice(5)); S.big = ''; S.tick = ''; S.edit = '';
  for (const [id, s] of Object.entries(b.s)) { if (s.state === 'done') delete b.s[id]; delete s.was; delete s.moved; delete s.fresh; delete s.just; for (const t of s.tickets || []) delete t.tag; }
  for (const t of b.loose) delete t.tag;
  onward(from.slice(5));
}
/** Each thing that was said gets its own answer, right beneath it. */
function backAnswers(id) { const l = S.said[id] || []; for (const m of l.filter((x) => x.me && !x.heard)) { m.heard = true; const rest = l.splice(l.indexOf(m) + 1), had = [...l, ...rest].filter((x) => x.say && !x.aside).length; backAnswer(id, m.me, had); l.push(...rest); } settle(id.slice(5)); }
/** A change can make it somebody's turn. Not while one has just finished: that has its own moment. */
const settle = (p) => { if (!Object.values(back(p).s).some((s) => s.just)) onward(p); };
/** What the lead answers here. What was drawn changes the plan, and so does a ticket that's asked for. */
function backAnswer(id, last, had) {
  const p = id.slice(5), b = back(p), was = { id: Date.now() + (S.trail[p] || []).length, back: JSON.stringify(b), row: S.row[p] || '' }, keep = () => { (S.trail[p] ||= []).push(was); return was.id; }, drawn = last === NEXT[id]?.[had];
  const gifts = p === 'harbor-shop' && drawn && had === 1 && (!b.s.gifts || ['going', 'done'].includes(b.s.gifts.state) ? 'Send it as a gift is already under way' : !b.s.returns ? 'There\'s no stream about returns' : '');
  if (gifts) { say(id, { say: `**${gifts},** so the order stays as it is.` }); S.drafts[id] = S.drafts[id] || NEXT[id][had + 1] || ''; return; }
  if (drawn) {
    say(id, { say: REPLIES[id][had] }); const did = GROW[id][had](); S.drafts[id] = S.drafts[id] || NEXT[id][had + 1] || '';
    if (did) { say(id, { note: did, undo: keep() }); if (S.row[p]) { bring = '.brow.open'; S.lead[p] = bring; } } return;
  }
  const t = last.toLowerCase(), about = Object.keys(b.s).filter((x) => t.includes(nameOf(x).toLowerCase())).at(-1), why = about && afterOf(p, about);
  if (/\bwhy\b|\bwait/.test(t) && about) { say(id, { say: why.length ? `**${nameOf(about)} comes after ${listed(why.map(([a]) => nameOf(a)))},** because ${why.map(([, w]) => w).join('. And ')}.` : `**It waits for nothing.** ${standing(p, about).need ? 'Only for you.' : ''}`, aside: 1 }); return; }
  if (/^(please )?(add|write|make|also|we need|there should|i want)\b/.test(t) || broken(t)) {
    const n = 101 + S.wrote++, name = short(last.replace(/^(please )?(add|write|make|also|we need|i want)( a ticket)?( to| for| that)?:? /i, '')).replace(/[.!]+$/, ''); b.loose.push(T(n, name, 'new')); S.row[p] = 'loose';
    say(id, { say: '**Written.** It isn\'t in a stream yet. Say so if you know where it goes.', aside: 1 }); say(id, { note: 'Wrote 1 ticket.', undo: keep() }); bring = `[data-t="${n}"]`; S.lead[p] = bring; return;
  }
  say(id, { say: '**I\'ll look into that.** Nothing in the backlog has changed.', aside: 1 });
}
const pastOf = (id) => PAST[id] || { out: S.kept[id]?.out || Object.values(S.back).map((b) => b.s[id]?.out).find(Boolean) || AGREED[id]?.out || S.plans[id]?.out || '', when: 'Finished today', show: { guest: 'checkout' }[id] || '', got: { guest: ['Checkout on one page', 'Paying with a phone', 'A link that shows where the order is'] }[id] || S.kept[id]?.got || [], agreed: S.plans[id]?.agreed || AGREED[id]?.agreed || [], later: '' };
/** A stream is finished, and what only waited for that starts by itself. */
function finish(p, id) { back(p).s[id].tickets = ticketsOf(p, id).map(({ n, t }) => ({ n, t })); back(p).s[id].state = 'done'; back(p).s[id].just = true; delete back(p).s[id].was; S.tell = `${nameOf(id)} is done.`; S.over.unshift(id); S.kept[id] = { name: nameOf(id), project: p, out: back(p).s[id].out, got: back(p).s[id].tickets.map((t) => t.t) }; if (GOALS.some((g) => g.lead === id)) S.gone.push(id); S.almost = false; S.trail[p] = []; delete S.fresh[id]; }
const onward = (p) => { if (held() || !back(p)) return; const was = Object.keys(back(p).s).filter((x) => back(p).s[x].state === 'ready' && isTurn(p, x)), waits = Object.keys(back(p).s).some((x) => back(p).s[x].just) ? Object.keys(back(p).s).filter((x) => ['plan', 'design'].includes(back(p).s[x].state) && isTurn(p, x)) : []; if (was.length || waits.length) S.tell = `${S.tell} ${[...was.map((x) => `${nameOf(x)} started.`), ...waits.map((x) => `${nameOf(x)} waits for you.`)].join(' ')}`; for (const s of Object.values(back(p).s)) delete s.just; for (const id of Object.keys(back(p).s)) if (back(p).s[id].state === 'ready' && isTurn(p, id)) starts(p, id); };
/** Time passes: the first stream that's being built is finished. */
function time() {
  const p = isBack(S.view) ? S.view.slice(5) : 'harbor-shop', id = Object.keys(back(p).s).length && inOrder(p).find((x) => standing(p, x).look === 'builds'); if (!id) return;
  if (document.activeElement?.closest?.(`[data-k="r-${id}"]`)) focusOn(`[data-k="r-${id}"] .line`); S.tell = ''; finish(p, id); draw(); clearTimeout(timers.onward); timers.onward = setTimeout(() => { onward(p); draw(); }, 1100);
}

// ---- What moves: a change can be followed with the eye, in the map and in the rows ----
let hot = '';
/** A line goes from the right of one bubble to the left of the next, over the free places between them. */
function wires() {
  const field = document.querySelector('.field'); if (!field) return rail(); queueMicrotask(ahead);
  const o = field.getBoundingClientRect(), at = (id) => field.querySelector(`.bub[data-s="${id}"]`)?.getBoundingClientRect();
  for (const w of field.querySelectorAll('.wire')) {
    const a = at(w.dataset.a), b = at(w.dataset.b); if (!a || !b) continue;
    let x = a.right - o.left, y = a.top + a.height / 2 - o.top, d = `M${x} ${y}`; const to = (nx, ny) => { const m = (nx - x) / 2; d += `C${x + m} ${y} ${nx - m} ${ny} ${nx} ${ny}`; x = nx; y = ny; };
    for (const v of w.dataset.via ? w.dataset.via.split(';') : []) { const [l, vy, r] = v.split(',').map(Number); to(l, vy); d += `L${r} ${vy}`; x = r; }
    to(b.left - o.left, b.top + b.height / 2 - o.top); w.setAttribute('d', d);
  }
}
/** What's out of sight to either side of the map says how much (267, 33). */
function ahead() {
  const m = document.querySelector('.map'), b = document.querySelector('.ahead:not(.behind)'), back_ = document.querySelector('.behind'); if (!b) return;
  const mids = [...m.querySelectorAll('.bub')].map((x) => x.offsetLeft + x.offsetWidth / 2), n = mids.filter((x) => x > m.scrollLeft + m.clientWidth).length, k = mids.filter((x) => x < m.scrollLeft).length;
  b.hidden = !n; b.textContent = `${n} more →`; back_.hidden = !k; back_.textContent = `← ${k} more`; m.classList.toggle('on', !!n);
  offMap();
}
/** 267, 36: a line with one end out of sight carries that stream's name at the edge. Pressing it goes there. */
function offMap() {
  const m = document.querySelector('.map'), layer = document.querySelector('.ends'); if (!layer) return;
  // One that's partly in sight can be read, and isn't named.
  const bubs = new Map([...m.querySelectorAll('.bub')].map((x) => [x.dataset.s, x])), gone = (x) => (x.offsetLeft + x.offsetWidth - m.scrollLeft < 40 ? -1 : x.offsetLeft - m.scrollLeft > m.clientWidth - 40 ? 1 : 0);
  const found = new Map();
  for (const w of m.querySelectorAll('.wire[data-a]')) {
    const a = bubs.get(w.dataset.a), b = bubs.get(w.dataset.b); if (!a || !b || !w.getAttribute('d')) continue;
    const ga = gone(a), gb = gone(b); if (!!ga === !!gb) continue;
    const side = ga || gb, to = ga ? w.dataset.a : w.dataset.b, seen = ga ? b : a, edge = side < 0 ? m.scrollLeft + 70 : m.scrollLeft + m.clientWidth - 70;
    // Where the line meets the edge. It runs from left to right all the way, so it can be halved.
    let lo = 0, hi = w.getTotalLength(); for (let i = 0; i < 24; i += 1) { const t = (lo + hi) / 2; if (w.getPointAtLength(t).x < edge) lo = t; else hi = t; }
    const y = w.getPointAtLength(lo).y - m.scrollTop;
    if (!found.has(`${side}/${to}`) && y > 8 && y < m.clientHeight - 8 && seen) found.set(`${side}/${to}`, { side, to, y });
  }
  const put = [], view = m.getBoundingClientRect();
  for (const f of found.values()) { const from = f.side > 0 ? m.scrollLeft + m.clientWidth - 190 : m.scrollLeft, on = [...bubs.values()].find((x) => x.offsetLeft < from + 190 && x.offsetLeft + x.offsetWidth > from && x.offsetTop < f.y + m.scrollTop && x.offsetTop + x.offsetHeight > f.y + m.scrollTop); if (on) f.y = on.offsetTop + on.offsetHeight - m.scrollTop; }
  for (const f of [...found.values()].sort((x, y) => x.y - y.y)) { const last = put.filter((x) => x.side === f.side).at(-1); if (last && f.y - last.y < 24) f.y = last.y + 24; put.push(f); }
  const html = put.map((f) => `<button type="button" class="end ${f.side < 0 ? 'left' : 'right'}" data-do="goto:${f.to}" style="top:${Math.min(f.y, view.height - 40)}px">${f.side < 0 ? '← ' : ''}${esc(nameOf(f.to))}${f.side > 0 ? ' →' : ''}</button>`).join('');
  if (layer.innerHTML !== html) layer.innerHTML = html;
}
document.addEventListener('scroll', (e) => { if (e.target.classList?.contains('map')) ahead(); }, true);
/** On a phone the rows are the map: each has its bubble as a dot, and the lines run beside them. */
function rail() {
  const svg = document.querySelector('.rail'); if (!svg) return;
  const box = svg.parentElement, p = box.closest('.backlog').dataset.p, ids = [...box.querySelectorAll('.brow[data-s]')].map((el) => el.dataset.s), { edges } = plot(p), lanes = [], of = {}, lane = {};
  for (const id of ids) {
    const mine = lanes.map((x, i) => (x === id ? i : -1)).filter((i) => i >= 0); let l = mine[0]; if (l === undefined) { l = lanes.findIndex((x) => !x); if (l < 0) l = lanes.length; } mine.forEach((i) => { lanes[i] = ''; }); lane[id] = l; lanes[l] = '';
    for (const e of edges.filter((x) => x.a === id)) { let to = lanes.indexOf(e.b); if (to < 0) { to = !lanes[l] ? l : lanes.findIndex((x) => !x); if (to < 0) to = lanes.length; lanes[to] = e.b; } of[`${e.a}/${e.b}`] = to; }
  }
  const o = box.getBoundingClientRect(), x = (l) => 11 + l * 15, wide = Math.max(1, lanes.length);
  box.style.setProperty('--rail', `${wide * 15 + 10}px`);
  for (const id of ids) box.querySelector(`.brow[data-s="${id}"] > .dot`).style.left = `${x(lane[id]) - 7}px`;
  const y = (id) => { const r = box.querySelector(`.brow[data-s="${id}"] > .dot`).getBoundingClientRect(); return r.top + r.height / 2 - o.top + box.scrollTop; };
  svg.style.height = `${box.scrollHeight}px`; svg.innerHTML = edges.map((e) => { const l = x(of[`${e.a}/${e.b}`]), xa = x(lane[e.a]), xb = x(lane[e.b]), ya = y(e.a) + 7, yb = y(e.b) - 7; return `<path class="wire ${standing(p, e.b).look === 'later' ? 'later' : standing(p, e.a).look.startsWith('builds') ? 'live' : ''}" d="M${xa} ${ya}${xa === l ? '' : `C${xa} ${ya + 14} ${l} ${ya + 6} ${l} ${ya + 22}`}L${l} ${yb - (xb === l ? 0 : 22)}${xb === l ? '' : `C${l} ${yb - 6} ${xb} ${yb - 14} ${xb} ${yb}`}"/>`; }).join('');
}
const movers = () => [...document.querySelectorAll('.bub, .streams > .brow, .streams .tk')];
/** How it stands before a change. */
function snap() { if (!isBack(S.view) || !document.querySelector('.streams')) return null; const m = document.querySelector('.map'); return { at: S.view, tags: [...document.querySelectorAll('.tag')].map((t) => t.dataset.k).join(), open: document.querySelector('.bub[aria-expanded="true"]')?.dataset.s || '', things: new Map(movers().map((el) => [el.dataset.k, el.getBoundingClientRect()])), wires: new Set([...document.querySelectorAll('.map .wire')].map((w) => w.dataset.k)), map: m?.offsetHeight || 0, rows: document.querySelector('.streams').getBoundingClientRect().top, loose: document.querySelector('.brow.loose > .head')?.getBoundingClientRect(), look: new Map([...document.querySelectorAll('.bub')].map((b) => [b.dataset.s, b.className])) }; }
/** First the map, then the rows: so the eye has one thing to follow at a time. */
function moveBack(was) {
  if (!isBack(S.view)) return;
  wires(); warm(); const box = document.querySelector('.streams'), m = document.querySelector('.map'), open = S.row[S.view.slice(5)]; if (!box) return;
  if (m && open && was?.open !== open) sight(m.querySelector(`.bub[data-s="${open}"]`));
  else if (m && was && was.tags !== [...document.querySelectorAll('.tag')].map((t) => t.dataset.k).join()) sight(m.querySelector(`.bub[data-s="${[...document.querySelectorAll('.tag')].find((t) => !was.tags.split(',').includes(t.dataset.k))?.dataset.k.slice(2)}"]`));
  if (!was || was.at !== S.view || calm.matches) return;
  // What was still moving stops. It goes on from where it was seen.
  for (const el of [...movers(), m]) for (const a of el?.getAnimations() || []) if (a.constructor === Animation) a.cancel();
  const top = box.getBoundingClientRect().top, high = m?.offsetHeight || 0, late = was.look.size && m ? 180 : 0, made = document.querySelector('.tk.just') && [...document.querySelectorAll('.bub')].some((b) => !was.look.has(b.dataset.s)); let some = false, n = 0; const still = new Map([...document.querySelectorAll('.streams > .brow')].map((x) => [x, x.getBoundingClientRect()]));
  // All is measured first: what begins to move changes where the rest stands.
  for (const [el, r] of movers().map((x) => [x, x.getBoundingClientRect()])) {
    const o = was.things.get(el.dataset.k), tk = el.classList.contains('tk'), bub = el.classList.contains('bub'), from = o || (tk && el.classList.contains('just') && was.loose) || null;
    if (from) {
      const row = tk && o && el.closest('.brow'), ro = row && was.things.get(row.dataset.k), rr = row && still.get(row), dx = from.left - r.left, dy = row ? from.top - r.top - (ro ? ro.top - rr.top : 0) : from.top - r.top - (bub ? 0 : was.rows - top);
      if (Math.abs(dx) < .5 && Math.abs(dy) < .5) continue;
      if (bub) some = true; el.animate(tk && !o ? [{ transform: `translate(${dx}px, ${dy}px)`, opacity: 0 }, { opacity: 1, offset: .4 }, { transform: 'none' }] : [{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }], { duration: 560, delay: bub ? 0 : tk && !o ? late + 40 * n++ : tk ? 0 : late, fill: 'backwards', easing: EASE }); continue;
    }
    if (bub) el.animate([{ transform: 'scale(.7)', opacity: 0 }, { transform: 'scale(1.04)', opacity: 1, offset: .7 }, { transform: 'none' }], { duration: 420, delay: made ? 420 : 160, fill: 'backwards', easing: EASE });
    else if (!tk) el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320, delay: late + 200, fill: 'backwards' });
    if (bub && made && was.loose) into(el, was.loose);
  }
  if (m && was.map && was.map !== high) { some = true; m.animate([{ height: `${was.map}px` }, { height: `${high}px` }], { duration: 560, easing: EASE }); }
  for (const w of document.querySelectorAll('.map .wire')) if (!was.wires.has(w.dataset.k)) w.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, delay: made ? 700 : 420, fill: 'backwards' });
  for (const t of document.querySelectorAll('.tag')) t.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, delay: 500, fill: 'backwards' });
  for (const b of document.querySelectorAll('.bub.builds')) if (was.look.has(b.dataset.s) && !/builds|halts/.test(was.look.get(b.dataset.s))) lights(b);
  if (some) { const t0 = performance.now(); (function go() { wires(); if (performance.now() - t0 < 800) requestAnimationFrame(go); })(); }
}
/** Loose tickets become a stream: they go up from their row into the new bubble. */
function into(bub, from) {
  const r = bub.getBoundingClientRect(), many = document.querySelectorAll('.tk.just').length;
  for (let i = 0; i < Math.min(5, many); i += 1) { const t = document.createElement('i'); t.className = 'slip'; t.style.cssText = `left:${from.left + 22 + i * 34}px;top:${from.top + 18}px`; document.body.append(t); const dx = r.left + r.width / 2 - 14 - from.left - 22 - i * 34, dy = r.top + r.height / 2 - 3 - from.top - 18; t.animate([{ transform: 'none', opacity: 0 }, { opacity: 1, offset: .2 }, { transform: `translate(${dx}px, ${dy}px)`, opacity: 1, offset: .9 }, { transform: `translate(${dx}px, ${dy}px)`, opacity: 0 }], { duration: 460, delay: i * 45, fill: 'both', easing: EASE }).finished.then(() => t.remove(), () => t.remove()); }
}
/** What was finished lights up the next: the light runs along the line, and the bubble comes on. */
function lights(bub) {
  const w = [...document.querySelectorAll(`.map .wire[data-b="${bub.dataset.s}"]`)].find((x) => document.querySelector(`.bub.done[data-s="${x.dataset.a}"]`)); let wait = 0;
  if (w) { const l = w.getTotalLength(), run = w.cloneNode(); delete run.dataset.k; run.classList.add('run'); w.after(run); wait = 380; run.animate([{ strokeDasharray: `0 ${l}` }, { strokeDasharray: `${l} 0` }], { duration: wait, easing: 'ease-in' }); setTimeout(() => run.remove(), 1100); }
  bub.animate([{ borderColor: 'var(--edge)', transform: 'none' }, { borderColor: 'var(--bright)', transform: 'scale(1.05)', offset: .4 }, { transform: 'none' }], { duration: 460, delay: wait, fill: 'backwards', easing: EASE });
}
/** Pointing at a stream shows what it waits for, and what waits for it. */
function kin(p, id) { const s = back(p).s, up = (x) => afterOf(p, x).flatMap(([a]) => [a, ...up(a)]), down = (x) => Object.keys(s).filter((y) => afterOf(p, y).some(([a]) => a === x)).flatMap((y) => [y, ...down(y)]); return new Set([id, ...up(id), ...down(id)]); }
function warm() {
  const el = document.querySelector('.board'); if (!el) return; const p = S.view.slice(5), on = hot && back(p)?.s[hot] ? kin(p, hot) : null;
  for (const x of el.querySelectorAll('[data-s]')) { x.classList.toggle('dim', !!on && x.matches('.bub') && !on.has(x.dataset.s)); x.classList.toggle('hot', !!on && x.dataset.s === hot); }
  for (const w of el.querySelectorAll('.wire[data-a]')) { const mine = on && on.has(w.dataset.a) && on.has(w.dataset.b); w.classList.toggle('dim', !!on && !mine); w.classList.toggle('on', !!mine); }
}
/** A bubble that's partly out of sight comes into it. */
function sight(b) { const m = document.querySelector('.map'); if (!m || !b) return; const l = b.offsetLeft - m.scrollLeft, over = l + b.offsetWidth + 40 - m.clientWidth; if (over > 0 || l < 20) m.scrollTo({ left: m.scrollLeft + (over > 0 ? over : l - 40), behavior: calm.matches ? 'auto' : 'smooth' }); }
const point = (e) => { if (!isBack(S.view)) return; const id = (e.target.closest?.('.bub') || e.target.closest?.('.brow > .head')?.parentElement)?.dataset.s || ''; if (id !== hot) { hot = id; clearTimeout(timers.warm); timers.warm = setTimeout(warm, e.type === 'focusin' ? 0 : 90); } };
document.addEventListener('mouseover', point); document.addEventListener('focusin', (e) => { if (e.target.matches?.(':focus-visible')) { point(e); if (e.target.matches('.bub')) sight(e.target); } }); document.addEventListener('focusout', () => { if (hot && !document.querySelector('.bub:hover, .brow > .head:hover')) { hot = ''; warm(); } });

// ---- The cases of the backlog ----
const onBack = (p = 'harbor-shop') => { planned(); S.agreed.sale = S.started.sale = true; S.view = `back/${p}`; S.pane = 'about'; [S.drafts[`back/${p}`]] = NEXT[`back/${p}`] || ['']; if (p === 'harbor-shop') S.back[p].s.gifts.state = 'design'; };
const only = (ids, loose = LOOSE) => { const b = S.back['harbor-shop']; b.s = { ...Object.fromEntries(['guest', 'sale'].filter((x) => ids.includes(x)).map((x) => [x, b.s[x]])), ...plannedOf(ids.filter((x) => !['guest', 'sale'].includes(x))) }; b.loose = loose.map((t) => ({ ...t })); };
/** Something was said, and has been answered. */
const heard = (id) => { const n = (S.said[id] || []).filter((m) => m.say && !m.aside).length, last = NEXT[id][n]; say(id, { me: last, heard: true }); S.drafts[id] = ''; backAnswer(id, last, n); bring = ''; };
const calmTalk = () => { S.back['harbor-shop'].hello = 'All of it has an order. 3 tickets aren\'t in a stream yet, and they have nothing to do with each other.'; };
const noSale = () => { delete S.plans.sale; delete S.agreed.sale; };
Object.assign(CASES, {
  bmap: () => onBack(),
  bnew: () => { onBack(); heard('back/harbor-shop'); }, border: () => { onBack(); heard('back/harbor-shop'); heard('back/harbor-shop'); },
  bnext: () => { onBack(); heard('back/harbor-shop'); S.row['harbor-shop'] = ''; S.back['harbor-shop'].s.gifts.state = 'ready'; S.trail = {}; S.decided['harbor-shop'] = 'no'; S.almost = true; S.step.words = 5; S.wallet = 'ok'; timers.time = setTimeout(time, 1800); },
  bturn: () => { onBack(); S.decided['harbor-shop'] = 'no'; finish('harbor-shop', 'guest'); delete S.back['harbor-shop'].s.guest; },
  bone: () => { onBack(); only(['guest']); noSale(); S.gone.push('sale'); S.said = {}; S.drafts['back/harbor-shop'] = NEXT['back/harbor-shop'][0]; }, btwo: () => { onBack(); only(['guest', 'gifts']); noSale(); S.gone.push('sale'); S.back['harbor-shop'].s.gifts.state = 'design'; },
  bloose: () => { S.many = 5; onBack('bird-log'); heard('back/bird-log'); S.trail = {}; }, bnothing: () => { S.many = 5; onBack('bird-log'); },
  beight: () => { onBack(); only(['guest', 'sale', 'returns', 'letter', 'gifts', 'cards', 'abroad', 'reviews'], LOOSE.slice(4)); const s = S.back['harbor-shop'].s; s.returns.state = 'ready'; s.gifts.state = 'plan'; S.said = {}; S.drafts['back/harbor-shop'] = ''; calmTalk(); },
  bmany: () => { onBack(); only(['guest', 'sale', 'returns', 'gifts', 'letter', 'cards', 'reviews', 'points', 'club', 'app', 'hours'], LOOSE.slice(4)); calmTalk(); const s = S.back['harbor-shop'].s; s.returns.state = 'ready'; s.gifts.state = 'ready'; S.drafts['back/harbor-shop'] = ''; },
  bshut: () => { onBack(); S.shut = true; }, bdown: () => { onBack(); S.scene = 'down'; const id = 'back/harbor-shop'; say(id, { me: NEXT[id][0] }); S.drafts[id] = ''; S.waits[id] = true; },
});
