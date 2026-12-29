// ---- Parts ----
const PAGES = {
  checkout: (m) => `<div class="top"><b>Harbor Shop</b><span>Basket, 3 things</span></div><div class="in two"><div><h4>Where should it go?</h4>${['Email', 'Name', 'Postcode and town', 'Street and number'].map((f, i) => `<span class="f">${i === 2 && S.built < 1 ? '' : `<small class="${i === 2 ? 'hit' : ''}">${f}</small>`}<i><span>${['mara@example', 'Mara Lind', S.built > 1 ? '1016 Westhaven' : '1016', 'Quay 14'][i]}</span></i></span>`).join('')}${m === 'phone' ? '<div class="chg gone"><b>Phone number was here</b></div>' : ''}</div>
    <div><h4>Your order</h4><div class="sum"><div><span>Rope, 12 m</span><span>18.00</span></div><div><span>Cleat, 2</span><span>14.50</span></div><div><span>Lantern</span><span>16.00</span></div><div><span>Total</span><span>48.50</span></div></div><span class="f"><small>Card number</small><i></i></span><span class="pay ${S.total ? 'hit' : ''}">${S.total ? 'Pay 48.50' : 'Pay'}</span></div></div>`,
  track: () => `<div class="top"><b>Harbor Shop</b><span>Order 5521</span></div><div class="in"><h4>On its way, here by Thursday</h4><svg viewBox="0 0 82 30" style="display:block;width:100%;margin-top:2em"><path d="M4 10h74" stroke="#cbd8da" stroke-width="1.6"/><path d="M4 10h49" stroke="#0d4f57" stroke-width="1.6"/>${[4, 28.6, 53, 78].map((x, i) => `<circle cx="${x}" cy="10" r="${i === 2 ? 2.6 : 1.8}" fill="${i > 2 ? '#fff' : i === 2 ? '#c8402f' : '#0d4f57'}" stroke="${i > 2 ? '#7d979b' : 'none'}" stroke-width=".5"/>`).join('')}<g font-size="2.5" fill="#14303a"><text x="2" y="17">Packed</text><text x="24" y="17">With Northpost</text><text x="49" y="17">Westhaven</text><text x="72" y="17">At yours</text></g></svg></div>`,
  wallet: () => `<div class="top"><b>Harbor Shop</b><span>Pay</span></div><div class="in" style="text-align:center;padding-top:6em"><h4>Hold your phone near the reader</h4><svg viewBox="0 0 60 26" style="width:60em"><rect x="24" y="2" width="12" height="21" rx="2" fill="none" stroke="#14303a" stroke-width=".9"/><path d="M39 8c2 3 2 6 0 9M42.5 6c3 4 3 9 0 13" fill="none" stroke="#c8402f" stroke-width=".9" stroke-linecap="round"/></svg><p style="font-size:2.2em">${S.wallet === 'ok' ? 'Paid, 48.50' : 'Waiting for the bank'}</p></div>`,
  tides: (m) => `<div class="top" style="background:#23315e"><b>Tide Tables</b><span>Westhaven</span></div><div class="in"><h4>This week</h4>${m === 'round' ? chg(m, 'round', '<p style="margin:0;font-size:2.4em">High water Monday, <b>14:30</b></p>', 'fit') : ''}<svg viewBox="0 0 82 32" style="display:block;width:100%"><path d="M0 14${Array.from({ length: 14 }, (_, i) => `q2.93 ${(i % 2 ? 1 : -1) * (9 + (i % 5) * 1.5)} 5.86 0`).join('')}V32H0Z" fill="#9fb4ea"/><g font-size="2.5" fill="#14203a">${['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((d, i) => `<text x="${2 + i * 11.7}" y="30">${d}</text>`).join('')}</g></svg></div>`,
  town: () => `<div class="top"><b>Harbor Shop</b><span>Checkout</span></div><div class="in" style="width:62em"><h4>Where should it go?</h4><span class="f"><small>Postcode</small><i><span>1016</span></i></span><span class="f"><small>Town, filled in for you</small><i style="background:#e3ecec"><span>Westhaven</span></i></span></div>`,
  gift: () => `<div class="top"><b>Harbor Shop</b><span>Checkout</span></div><div class="in two"><div><h4>Is it a gift?</h4><span class="f"><small>To</small><i><span>Jon Vale</span></i></span><span class="f"><small>Your message</small><i style="height:11em"><span>Happy birthday, sailor!</span></i></span></div><div><h4>The card in the parcel</h4><div style="margin-top:1em;border:1px solid #cbd8da;border-radius:1em;padding:3.4em 3em;font-size:2.4em;text-align:center;color:#0d4f57">Happy birthday,<br>sailor!</div><span class="pay">Send it</span></div></div>`,
  card: () => `<div class="top"><b>Harbor Shop</b><span>Gift card</span></div><div class="in two"><div><h4>How much?</h4><span class="f"><i><span>25.00</span></i></span><span class="f"><small>Send it to</small><i><span>jon@example</span></i></span><span class="pay">Buy it</span></div><div style="display:grid;align-content:center"><div style="background:#0d4f57;color:#fff;border-radius:1.4em;padding:5em 4em;font-size:2.2em"><b>Harbor Shop</b><br>25.00</div></div></div>`,
  receipt: (m) => `<div class="paper"><h4>Thank you, Mara</h4><div class="sum"><div><span>Rope, 12 m</span><span>18.00</span></div><div><span>Cleat, 2</span><span>14.50</span></div><div><span>Lantern</span><span>16.00</span></div><div><span>Total</span><span>48.50</span></div></div>${chg(m, 'days', '<span class="pay" style="background:#0d4f57">See where it is</span>')}</div>`,
  tab: (m) => `<div class="top"><b>Harbor Shop</b><span>Basket, 3 things</span></div><div class="in">${chg(m, 'tab', '<h4>Your basket is still here</h4><div class="sum"><div><span>Rope, 12 m</span><span>18.00</span></div><div><span>Cleat, 2</span><span>14.50</span></div><div><span>Lantern</span><span>16.00</span></div></div>')}</div>`,
  harbour: () => '<div class="top" style="background:#23315e"><b>Tide Tables</b><span>Harbours</span></div><div class="in"><h4>Which harbour?</h4><div class="sum" style="font-size:2.4em"><div><span>Westhaven</span><span>High 14:30</span></div><div><span>Oldquay</span><span>High 14:55</span></div><div><span>Saltmarsh</span><span>High 15:10</span></div><div><span>North Pier</span><span>High 15:40</span></div></div></div>',
  step: (m) => `<div class="top" style="background:#5a2b5c"><b>Recipe Box</b><span>Step 3 of 7</span></div><div class="in" style="padding-top:5em">${chg(m, 'onestep', '<h4 style="font-size:6em">Fold in the flour,<br>a third at a time</h4><p style="font-size:2.4em;margin:0">Stop as soon as you see no more white.</p>')}<span class="pay" style="background:#5a2b5c;margin-top:1.6em">Next step</span></div>`,
  timer: () => '<div class="top" style="background:#5a2b5c"><b>Recipe Box</b><span>Step 5 of 7</span></div><div class="in two"><div><h4 style="font-size:4.4em">Bake until the top is golden</h4><p style="font-size:2.2em">In the middle of the oven, at 180.</p></div><svg viewBox="0 0 40 40" style="width:32em"><circle cx="20" cy="20" r="17" fill="none" stroke="#e8dbe9" stroke-width="3"/><path d="M20 3a17 17 0 1 1-16.2 11.8" fill="none" stroke="#5a2b5c" stroke-width="3" stroke-linecap="round"/><text x="20" y="23.5" text-anchor="middle" font-size="9" font-weight="700" fill="#14303a">24:00</text></svg></div>',
  shopping: () => '<div class="top" style="background:#5a2b5c"><b>Recipe Box</b><span>To buy, 4</span></div><div class="in"><h4>For Saturday</h4><div class="sum" style="font-size:2.5em"><div><span>Flour</span><span>500 g</span></div><div><span>Eggs</span><span>6</span></div><div><span>Butter</span><span>250 g</span></div><div><span>Lemons</span><span>2</span></div></div></div>',
  link: () => '<div class="top" style="background:#34521f"><b>Trail Notes</b><span>From Mara</span></div><svg viewBox="0 0 90 53" style="display:block;width:100%;background:#e4ecd6"><path d="M0 40q20-14 42-6t48-12v31H0z" fill="#cddbb5"/><path d="M58 0q-6 14 4 24t2 29" fill="none" stroke="#9cc3dc" stroke-width="3"/><path d="M8 44q8-16 20-14t18-10 16 2 18-12" fill="none" stroke="#c8402f" stroke-width="1.4" stroke-dasharray="2.4 1.6" stroke-linecap="round"/><circle cx="8" cy="44" r="2" fill="#34521f"/><circle cx="80" cy="10" r="2.4" fill="#c8402f"/><g font-size="3" fill="#14303a"><text x="12" y="47">Start</text><text x="62" y="8">Lookout</text></g></svg>',
};
const PICTURED = { gift: 'The checkout, with a message for a gift', card: 'The page to buy a gift card', checkout: 'The checkout: address on the left, order and payment on the right', track: 'A page that shows where an order is', wallet: 'A page to pay by phone', tides: 'The tides of a week as a curve', harbour: 'A list of harbours', step: 'One step of a recipe, large', timer: 'A step with a timer', shopping: 'A shopping list', link: 'A walk on a map', town: 'The town filled in from the postcode', receipt: 'A receipt by email', tab: 'A basket that\'s still there' };
const shot = (id, m = '', phone = false) => (PAGES[id] ? `<div class="shot s-${id}${phone ? ' phone' : ''}" role="img" aria-label="${PICTURED[id]}${MARKED[m]?.[1] ? `. Marked: ${MARKED[m][1]}` : ''}"><div class="pg ${id === 'receipt' ? 'mail' : ''}" aria-hidden="true">${PAGES[id](m)}</div></div>` : '');
/** 267, 6: what "Decided without you" marks in its picture: the words on the label. */
const MARKED = { phone: ['checkout', 'Phone number was here'], onestep: ['step', 'Only one step now'], round: ['tides', 'Was 14:32'], days: ['receipt', 'This link now ends after 30 days'], tab: ['tab', 'Still here after the tab was closed'], last: ['checkout', ''] };
/** 267, 23: pages that are drawn for a phone too. Of the others there's only a picture of the big screen. */
const ON_PHONE = ['checkout', 'gift', 'card', 'receipt', 'tab', 'town', 'harbour', 'step', 'timer', 'shopping'];
/** An outline round a part of a page, with its label. */
const chg = (on, m, inner, side = '') => (on === m ? `<div class="chg ${side}">${inner}<b>${MARKED[m][1]}</b></div>` : inner);
const act = (name, words, kind = 'btn') => `<button type="button" class="${kind}" data-do="${name}">${words}</button>`;
const icon = (name, words, which) => `<button type="button" class="icon" data-do="${name}" aria-label="${words}" title="${words}">${ICON[which]}</button>`;
const flow = (id) => `<ol class="flow ${stateOf(id)}" aria-label="Where it is">${FLOW.map((name, i) => `<li class="${i < at(id) ? 'was' : i === at(id) ? 'is' : ''}"${i === at(id) ? ' aria-current="step"' : ''}>${name}</li>`).join('')}</ol>`;
const table = () => `<div class="data"><table><caption>Late orders, the week before and this week</caption><tr><th>Carrier</th><th>Orders</th><th>Before</th><th>Now</th></tr><tr><td>Northpost</td><td>1,204</td><td>9.1%</td><td>2.3%</td></tr><tr><td>Bluevan</td><td>846</td><td>8.4%</td><td>2.0%</td></tr><tr class="same"><td>Island Freight</td><td>97</td><td>11.9%</td><td>11.3%</td></tr></table></div>`;
const draft = () => `<label class="unseen" for="the-draft">Comment for SHOP-212</label><textarea id="the-draft" data-draft="draft"${S.sent ? ' readonly' : ''}>${esc(S.draft)}</textarea>`;
function ask(project) {
  const a = askOf(project), now = S.decided[project], why = S.open[`why-${project}`], both = [['no', a.no], ['yes', a.yes]];
  if (told[project] || now) return `<p class="settled"><span>${now === 'yes' ? `${a.short_yes}${a.grow ? '' : S.began[project] ? 'started.' : 'lined up.'}` : a.short_no}</span>${act(`undecide:${project}`, 'Undo', 'link')}</p>`;
  if (a.best === 'yes') both.reverse();
  const buttons = both.map(([what, words], i) => act(`decide:${project}:${what}`, words, i ? 'btn' : 'btn yes')).join('');
  // On Now a question is a title and one line. The reason is in the talk.
  if (S.view === 'now') return `<div class="ask" data-k="ask-${project}" id="ask-${project}" tabindex="-1"><div class="q"><h3>${a.what}</h3><p>${a.brief} <b>Recommended: ${a.advice[0]},</b> ${a.tip || a.advice[1]}.</p></div><div class="acts">${buttons}${act(`about:${project}`, 'Talk about it', 'btn plain')}</div></div>`;
  return `<div class="ask" data-k="ask-${project}" id="ask-${project}" tabindex="-1"><div class="q"><h3>${a.what}</h3><p>${a.means} <b>Recommended: ${a.advice[0]},</b> ${a.advice[1]}.</p>${why ? `<p class="quiet reason">${a.why}</p>` : ''}</div><div class="acts">${buttons}${act(`open:why-${project}`, why ? 'Less' : 'Why', 'link')}</div></div>`;
}
const stuck = () => (S.wallet === 'stuck' ? `<div class="acts">${act('retry', 'Try now')}${act('aside', 'Set it aside')}</div>` : S.wallet === 'aside' ? `<div class="acts">${act('retry', 'Take it up again')}</div>` : '');
/** What was said. Once all is done, the talk ends with that. */
function words(id) {
  const c = chat(id), base = (S.long && id === 'cook' ? LONG : TALK[id] || c.talk || []).filter((m) => !(m.say?.startsWith('**One thing needs you') && (S.quiet || S.decided['harbor-shop']))), said = S.said[id] || [];
  if (!ended() || !(goalOf(id) || c.kind === 'build')) return [...base, ...said];
  return [...base.filter((m) => !m.stuck).slice(0, 2), ...said, { say: c.kind === 'build' ? 'It\'s done. The checks passed.' : `All of it is done. It's on for everyone.` }];
}
/** 267, 26: the sentences of a lead that are about the open question. */
const ABOUT_IT = /One question is left, it&#?\w*;?s in the plan too\.|One question is left, it's in the plan too\.|So that(?:'|&#39;)s a question for you\.|<b>One thing needs you:<\/b>[^.]*\./;
function talk(id) {
  const part = (m) => {
    switch (Object.keys(m)[0]) {
      case 'me': return `<p class="me"><span class="unseen">You: </span>${esc(m.me)}</p>`;
      case 'say': return `<p class="say">${narrow() && openQuestion(id) ? rich(m.say).replace(ABOUT_IT, (words) => `<span role="button" tabindex="0" class="link to-it" data-do="pane:about">${words}</span>`) : rich(m.say)}</p>`;
      // On a phone the question stands behind the other tab, so its answers stand here too.
      case 'why': return `<p class="say">${rich(m.why)}</p>`;
      case 'chose': return `<p class="me"><span class="unseen">You chose: </span>${esc(m.chose)}</p><p class="say">${rich(m.then)}</p>`;
      case 'step': return m.work ? `<details class="step"><summary>${esc(m.step)}</summary><ul>${m.work.map((w) => `<li>${act(`go:${w}`, esc(chat(w).name), 'link')}</li>`).join('')}</ul></details>` : m.of ? `<details class="step"><summary>${esc(m.step)}</summary><ul>${m.of.map((s) => `<li>${esc(s)}</li>`).join('')}</ul></details>` : `<p class="step">${esc(m.step)}</p>`;
      // One line about another chat: what the lead was told, or what came from another tab.
      case 'note': return `<p class="step">${esc(m.note)}${m.undo && S.trail[id.slice(5)]?.at(-1)?.id === m.undo ? ` ${act('unback', 'Undo', 'link')}` : ''}${m.to ? `${m.note ? ' ' : ''}${act(`go:${m.to}`, esc(m.word), 'link')}` : ''}</p>`;
      case 'day': { const k = `day-${m.day}`, n = m.of.filter((x) => x.me || x.say).length; return `<div class="day" data-k="${k}">${act(`open:${k}`, `${m.day}, ${n} messages${DOWN}`, 'fold').replace('>', ` aria-expanded="${!!S.open[k]}">`)}</div>${S.open[k] ? m.of.map(part).join('') : ''}`; }
      case 'since': return '<p class="line"><span>New since you left</span></p>';
      case 'table': return `<div class="part">${table()}</div>`;
      // 267, 27
      case 'examples': return `<div class="part data"><table><caption>Three of the 140</caption><tr><th>Recipe</th><th>Was</th><th>Now</th></tr>${m.examples.map(([a, b, c]) => `<tr><td>${a}</td><td>${b}</td><td>${c}</td></tr>`).join('')}</table></div>`;
      case 'stuck': return rested(id) || S.paused[keyOf(id)] ? '' : stuck();
      default: return '';
    }
  };
  const s = stateOf(id), busy = S.waits[id] ? (S.scene === 'down' ? 'Answers once Claude is back' : 'Answering') : chat(id).kind === 'build' && s === 'work' ? (S.finishing[keyOf(id)] ? `Finishing ${FLOW[at(id)]}, then it pauses` : id === 'wallet' && S.wallet === 'trying' ? 'Trying again' : 'Working') : chat(id).kind === 'build' && rested(id) ? `Paused, with its stream.${id === 'wallet' && S.wallet === 'stuck' ? ' It tries again once you continue.' : ''}` : '';
  const goOn = busy.startsWith('Paused') && S.paused[keyOf(id)] ? ` ${act(`pause:${keyOf(id)}`, 'Continue', 'link')}` : '';
  return `<div class="talk" role="log" aria-label="The talk about ${esc(chat(id).name)}">${words(id).map(part).join('')}${busy ? `<p class="busy">${S.scene === 'down' || rested(id) ? mark('stopped') : mark('work')}<span>${busy}${goOn}</span></p>` : ''}</div>`;
}
const box = (id, hint, to = '') => `<form class="box${to ? ' told' : ''}" data-k="box-${id}" data-box="${id}">${to ? `<span class="to">${to}</span>` : ''}<label class="unseen" for="box-${id}">Say something to ${chat(id).to}</label><textarea id="box-${id}" rows="1" data-draft="${id}" placeholder="${hint || `Say something to ${chat(id).to}`}">${esc(S.drafts[id] || '')}</textarea><button class="send" aria-label="Send">${ICON.send}</button></form>`;
const starter = (hint = 'In your own words. A question is fine too.') => `<form class="box start" data-box="new"><label class="unseen" for="box-new">What do you want done?</label><textarea id="box-new" rows="2" data-draft="new" placeholder="${hint}">${esc(S.drafts.new || '')}</textarea><div class="foot"><label class="unseen" for="where">Where it goes</label><select id="where" data-draft="where">${['ae picks the project', 'None, a quick chat', ...going()].map((p) => `<option${(S.drafts.where || '') === p ? ' selected' : ''}>${p}</option>`).join('')}</select><button class="btn go">Start chat</button></div></form>`;
const stopAll = () => ((S.scene === 'empty' && !goals().length) || ended() ? '' : (S.all ? '' : act('stopAll', 'Stop all work', 'link')));
const stopOne = (id) => (chat(id).kind === 'build' && !S.paused[keyOf(id)] && ['work', 'stopped'].includes(stateOf(id)) && !S.all && S.scene !== 'down' && !(id === 'wallet' && S.wallet === 'aside') ? act(`stop:${id}`, S.halted[id] ? 'Continue' : 'Pause', 'link') : '') + (id === 'both' && S.began['tide-tables'] && !ended() ? act('undecide:tide-tables', 'Undo buying', 'link') : '');
const GO_ON = () => act('stopAll', 'Continue all work');
const down = () => (S.scene === 'down' ? `<p class="down" role="status"><b>Claude can't be reached since 14:08.</b> Nothing is lost. ${S.all ? `<span class="halt">All work is stopped,</span> and stays stopped once it's back. ${GO_ON()}` : "Work goes on by itself once it's back."}</p>` : S.limit ? '<p class="down" role="status"><span class="halt">Claude\'s limit is reached.</span> Work starts again at 15:10.</p>' : S.all ? `<p class="down" role="status"><span class="halt">All work is stopped.</span> ${GO_ON()}</p>` : '');

// ---- Things that happen ----
const say = (id, one) => { (S.said[id] ||= []).push(one); };
const seen = (id) => (S.view === id && !(isBack(id) && !talks())) || S.beside === id;
const timers = {};
const short = (text) => { const t = text.replace(/\s+/g, ' ').trim(); return `${t[0].toUpperCase()}${t.slice(1, 70)}${t.length > 70 ? '…' : ''}`; };
/** An answer comes also when the owner has gone elsewhere. Then its name has a mark. */
function answer(id, after = 2600) {
  S.waits[id] = true; clearTimeout(timers[id]);
  if (S.scene === 'down') return;
  timers[id] = setTimeout(() => {
    delete S.waits[id];
    const had = (S.said[id] || []).filter((m) => m.say && !m.aside).length, c = chat(id), list = REPLIES[id] || c.replies, key = keyOf(id), last = (S.said[id] || []).filter((m) => m.me).at(-1)?.me || '';
    const q = goalOf(id) && asksIn(key) && last.startsWith(`About ${askOf(key).short}`);
    // A question gets an answer. It's not something that was agreed.
    const wonders = /\?\s*$|^(what|how|why|who|when|which|can|could|is|are|do|does|should|would)\b/i.test(last), plain = wonders && planning(streamOf(id)) && c.kind !== 'build' && !GROW[id]?.[had];
    // What's typed about a stream under way only becomes a ticket if it's the thing that was drawn, never because of a question.
    if (c.kind === 'back') { backAnswers(id); if (!seen(id)) S.fresh[id] = true; draw(); return; }
    const other = !q && goalOf(id) && GROW[id]?.[had] && last !== NEXT[id][had], more = !q && !other && GROW[id]?.[had];
    say(id, { say: q ? askOf(key).reply : other ? 'I\'ll look into that. Nothing changes until you say so.' : id === 'late' && S.sent ? 'It\'s already in SHOP-212. Delete it there first, or I write a second one.'   : c.kind === 'quick' && !GROW[id]?.[had] && broken(last) ? 'I\'ve made it a ticket. It\'s under Small fixes in harbor-shop.' : plain ? 'I\'ll look into that. It isn\'t in the plan. Say so if you want it in.' : list[Math.min(had, list.length - 1)], ...(q || other ? { aside: 1 } : {}) });
    // The answer to something typed freely in New: a plan, unless it was a question.
    if (c.first && !S.plans[id]) { S.plans[id] = { out: '', agreed: [], tickets: [], time: '' }; grow(id, { ...c.first, ready: true }); }
    else if (more) more();
    else if (!q && !plain && planning(streamOf(id)) && c.kind !== 'build' && last) grow(streamOf(id), { agreed: [short(last)], from: c.kind === 'tab' ? c.name : '' });
    // A quick chat about something that's broken: it becomes a ticket.
    if (c.kind === 'quick' && !GROW[id]?.[had] && broken(last)) fix('harbor-shop', short(last).replace(/[.!]+$/, ''), id);
    if (c.kind === 'quick' && S.fixes.at(-1)?.under === id && !S.fixes.at(-1).told) { S.fixes.at(-1).told = true; say(id, { note: '', to: S.fixes.at(-1).id, word: S.fixes.at(-1).now ? 'A builder has started' : 'It starts when a builder is free' }); }
    if (id === 'checkout') S.total = true;
    // What was said to a builder: the lead knows, in a line.
    if (c.kind === 'build' && c.under) { say(id, { note: '', to: c.under, word: 'The lead knows' }); say(c.under, { note: `You told the builder of "${c.name}": ${short(last)}` }); }
    if (id === 'late' && !S.sent && S.drafted && had) S.draft = S.draft.replace('\n\nI suggest', ` ${last === NEXT.late[1] ? 'The ferry only sails on Tuesdays.' : `${short(last).replace(/[.]$/, '')}.`}\n\nI suggest`);
    if (!(S.drafts[id] || '') && NEXT[id]?.[had + 1]) S.drafts[id] = NEXT[id][had + 1];
    if (!seen(id)) S.fresh[id] = true;
    draw();
  }, after);
}
const broken = (text) => /\b(wrong|broken|bug|crash\w*|fails?|error|doesn't work|not work\w*)\b/i.test(text);
function start(text) {
  if (/^None/.test(S.drafts.where || '')) { const id = `n${Date.now()}`, name = short(text).split(' ').slice(0, 6).join(' ').replace(/[.,?!…]+$/, ''); S.made.push({ id, name, project: '', kind: 'quick', to: 'the lead', talk: [{ me: text }], replies: ['I\'ll look at that. Nothing gets built from this, unless you want it.', 'Yes. Say so if you want it done.'] }); S.drafts.new = ''; S.drafts.where = ''; return id; }
  const t = text.toLowerCase(); let where = PROJECTS.includes(S.drafts.where) ? S.drafts.where : /tide|water/.test(t) ? 'tide-tables' : /recipe|gram|cook/.test(t) ? 'recipe-box' : /walk|trail|map/.test(t) ? 'trail-notes' : 'harbor-shop';
  if (!going().includes(where)) where = going()[0];
  const free = /^(why|what|how|which|who|when|is|are|do|does|find|look|check|compare|read|explain)\b/.test(t), id = `n${Date.now()}`, name = text.replace(/\s+/g, ' ').replace(/[.?!]+$/, '').slice(0, 40).trim();
  S.made.push({ id, name: name[0].toUpperCase() + name.slice(1), project: where, kind: free ? 'free' : 'lead', to: free ? 'the analyst' : 'the lead', talk: [{ me: text }, { step: `${PROJECTS.includes(S.drafts.where) ? 'In' : 'ae picked'} ${where}` }],
    first: free ? null : { out: `${name[0].toUpperCase() + name.slice(1)}.`, time: 'about 2 hours', hours: 2, tickets: [{ t: 'How it works today' }, { t: 'The change itself' }, { t: 'Try it on a phone' }] },
    replies: free ? ['I\'m looking into it. Nothing gets built from this. I\'ll begin with what the project already has, and show you the figures here.', 'All right, I\'ll look at that too.'] : ['I\'ve begun a plan. Say what\'s wrong with it, or agree and it starts.', 'It\'s in the plan.'] });
  S.drafts.new = ''; S.drafts.where = ''; if (S.scene) S.scene = S.scene === 'empty' ? 'empty' : '';
  return id;
}
/** What it's about stands in front of what was half written already. */
const about = (what, had = '') => (had.startsWith(`About ${what}`) ? had : `About ${what}: ${had}`);
/** What an answer or an agreement has put into the talks, so that Undo can take it out. */
const tied = (p) => `${p}/${S.plans[p]?.q || ''}`;
function unsaid(tie) { for (const k of Object.keys(S.said)) S.said[k] = S.said[k].filter((m) => m.tie !== tie); }
let bring = '';
/** 270: one menu at a time; anything else that's pressed closes it. */
const shutMenus = (quiet) => { const open = Object.keys(S.open).filter((k) => k.startsWith('menu-') && S.open[k]); open.forEach((k) => { delete S.open[k]; if (!quiet) focusOn(`[data-do="menu:${k.slice(5)}"]`); }); return !!open.length; };
document.addEventListener('click', (e) => { const does = e.target.closest('[data-do]')?.dataset.do; if (does?.startsWith('menu:') || does === 'shutMenus') return; if (shutMenus(true) && !does) draw(); }, true);
const ACTS = {
  menu: (k) => { const was = S.open[`menu-${k}`]; shutMenus(); if (!was) { S.open[`menu-${k}`] = true; focusOn('.menu [role="menuitem"]'); } }, shutMenus,
  go: (id) => {
    const from = S.view, c = chat(from); if (id !== 'now') hush();
    // A side chat that was never used goes away again, and what was just added is old news once the owner leaves the stream.
    if (c?.empty && id !== from && !(S.said[from] || []).length && !(S.drafts[from] || '').trim()) { S.tabs[c.under] = S.tabs[c.under].filter((t) => t !== from); S.made = S.made.filter((m) => m.id !== from); }
    if (streamOf(id) !== streamOf(from)) { S.just = {}; S.pane = 'talk'; S.shown = ''; }
    if (chat(id)?.kind === 'build') S.pane = PAGES[id] ? 'about' : 'talk';
    focusOn(id === 'now' ? `[id="main"] [data-do="go:${from}"], [id="main"] [data-do="see:${from}"], [id="main"]` : (chat(id) || id === 'new') && !narrow() ? `box-${id}` : 'main');
    if (isBack(id)) { S.pane = 'about'; if (narrow() || S.shut) focusOn('main'); } leaveBack(from, id);
    S.view = id; S.nav = false; if (S.beside === id) S.beside = ''; delete S.fresh[id];
  },
  beside: (id) => { if (S.view === id) return; S.beside = id; S.nav = false; delete S.fresh[id]; focusOn(`box-${id}`); }, alone: () => { S.beside = ''; },
  /** Another chat in the same stream. It knows the plan. */
  tab: (under) => { const id = `t${Date.now()}`; S.made.push({ id, name: 'New side chat', kind: 'tab', empty: true, project: chat(under).project, under, to: 'the lead', talk: [], replies: ['It\'s in the plan. Main knows too.', 'That\'s in as well.'] }); (S.tabs[under] ||= []).push(id); ACTS.go(id); S.pane = 'talk'; focusOn(`box-${id}`); },
  pane: (which) => { S.pane = which; focusOn(`[data-do="pane:${which}"]`); },
/** A quick chat the owner is done with. It goes to Finished, which opens so that they see where. */
  away: (id) => { const there = S.away.includes(id); S.away = there ? S.away.filter((x) => x !== id) : [id, ...S.away]; if (!there) S.open.past = true; focusOn(`[data-do="away:${id}"]`); },
  toEnd: () => { up = false; const el = document.querySelector(`[data-end="${S.view}"]`); if (el) el.scrollTop = el.scrollHeight; focusOn(`box-${S.view}`); }, open: (key) => { S.open[key] = !S.open[key]; if (key.startsWith('was-')) bring = '.about .recall'; }, nav: () => { S.nav = !S.nav; },
  decide: (p, what) => {
    freeze(p); const a = askOf(p); if (what === 'yes' && startsNow(p)) S.began[p] = true; S.decided[p] = what;
    if (a.grow) { S.before[p] = JSON.stringify(S.plans[p]); S.just = {}; grow(p, a.grow[what]); }
    // The answer stands in the tab where it was given, and in a line in the other ones it concerns.
    const tabs = [leadOf(p), ...(S.tabs[leadOf(p)] || [])], at = tabs.includes(S.view) ? S.view : leadOf(p), tie = tied(p);
    say(at, { chose: a[what], then: S.scene === 'down' ? 'Saved. The lead sees it once Claude is back.' : what === 'yes' ? (a.grow ? a.added : `All right. ${a.added}`) : a.grow ? a.left : `All right. ${a.left}`, tie });
    for (const t of new Set([leadOf(p), a.at])) if (t && t !== at && tabs.includes(t)) say(t, { note: `You chose "${a[what]}" in ${at === leadOf(p) ? 'Main' : chat(at).name}.`, to: at, word: 'Open it', tie });
    if (S.view === 'now') { told[p] = what; close(p); } focusOn(`[data-do="undecide:${p}"]`);
  },
  undecide: (p) => { freeze(p); clearTimeout(clocks[p]); delete told[p]; delete S.decided[p]; delete S.began[p]; if (S.before[p]) { S.plans[p] = JSON.parse(S.before[p]); delete S.before[p]; } unsaid(tied(p)); if (S.view === 'both') ACTS.go('now'); focusOn(`[data-do="decide:${p}:${askOf(p).best || 'no'}"]`); },
  /** Agreed: it's a stream under way, and what doesn't wait for an answer starts. */
  agree: (id) => { if (S.agreed[id]) { delete S.agreed[id]; delete S.started[id]; delete S.firm[id]; unsaid(`agree/${id}`); S.shown = ''; focusOn(`[data-do="agree:${id}"]`); return; } S.started[id] = free(); S.agreed[id] = true; S.shown = id; if (S.decided[id]) S.firm[id] = true; say(id, { step: `You agreed. ${S.started[id] ? '1 builder started' : S.scene === 'down' ? 'It starts once Claude is back' : 'It starts when a builder is free'}.`, tie: `agree/${id}` }); S.just = {}; focusOn(`[data-do="agree:${id}"]`); },
  /** Paused: nothing new starts, and what runs finishes its step. */
  pause: (key) => {
    clearTimeout(timers[`p-${key}`]); focusOn(`[data-do="pause:${key}"], [data-do="list:${key}/done"], [id^="box-"]`);
    say(leadOf(key), { step: S.paused[key] ? 'You let it continue.' : 'You paused it. What runs finishes its step.' }); if (S.paused[key]) { delete S.paused[key]; delete S.finishing[key]; return; }
    S.paused[key] = true; S.finishing[key] = true; timers[`p-${key}`] = setTimeout(() => { rest(key); draw(); }, 5000);
  },
  // Going through what was decided without the owner, one after another.
  keep: (id) => { S.looked.push({ id, how: 'kept' }); focusOn('[data-head]'); }, undoIt: (id) => { S.looked.push({ id, how: 'undone' }); S.undone[id] = true; focusOn('[data-head]'); },
  keepAll: () => { toLook().forEach((d) => S.looked.push({ id: d.id, how: 'kept' })); focusOn('[data-head]'); }, flip: (id) => { const l = S.looked.find((x) => x.id === id); l.how = l.how === 'kept' ? 'undone' : 'kept'; if (l.how === 'undone') S.undone[id] = true; else delete S.undone[id]; focusOn(`[data-do="flip:${id}"]`); }, review: () => { ACTS.go('did'); focusOn('[data-head]'); }, home: () => { ACTS.go('now'); focusOn('[data-do="review"]'); }, skip: () => { focusOn('main'); }, oneBack: () => { const l = S.looked.pop(); if (l) delete S.undone[l.id]; focusOn('[data-head]'); },
  talkOver: (id) => { const d = DID.find((x) => x.id === id); S.drafts[d.lead] = about(`"${d.what}"`, S.drafts[d.lead]); ACTS.go(d.lead); focusOn(`box-${d.lead}`); },
  about: (project) => { const id = askOf(project).at && S.tabs[project]?.includes(askOf(project).at) ? askOf(project).at : goals().find((g) => g.project === project).lead, a = askOf(project); if (!S.reason[project]) { S.reason[project] = true; say(id, { why: `Why I'd say ${a.advice[0]}: ${a.why}`, of: project }); } S.drafts[id] = about(a.short, S.drafts[id]); ACTS.go(id); S.pane = 'talk'; focusOn(`box-${id}`); },
  /** A stack opens its list. One of the two at a time. */
  list: (key) => { const [project, which] = key.split('/'); S.open[`list-${project}`] = S.open[`list-${project}`] === which ? '' : which; bring = '.list'; },
  /** From a line on Now to what waits: on a phone that's the other tab. */
  see: (id) => { ACTS.go(id); S.pane = 'about'; },
  off: (key) => { S.off[key] = !S.off[key]; },
  /** To what waits: the first, or the one after it. */
  nextWait: () => { const all = [...document.querySelectorAll('.now [id^="ask-"], .now .plan-waits')]; if (!all.length) return; const el = all[(all.findIndex((x) => x.id === hop) + 1) % all.length]; hop = el.id; goTo = narrow() ? el.dataset.k : el.closest('.goal, .proj').dataset.k; focusOn(hop); },
  sendDraft: () => { S.sent = true; focusOn('[data-do="unsend"]'); }, unsend: () => { S.sent = false; focusOn('[data-do="sendDraft"]'); },
  stopAll: () => { S.all = !S.all; focusOn('[data-do="stopAll"]'); }, stop: (id) => { S.halted[id] = !S.halted[id]; say(id, { step: S.halted[id] ? 'You paused it.' : 'You let it continue.' }); }, aside: () => { S.wallet = 'aside'; },
  retry: () => { S.wallet = 'trying'; setTimeout(() => { S.wallet = 'ok'; say('wallet', { say: 'It answered. Paying by phone works. On to the first review.' }); draw(); }, 2400); },
};
/** The step that was running is done, and nothing begins the next one. */
function rest(key) { delete S.finishing[key]; for (const id of goals().find((g) => g.project === key)?.now || []) if (!(id === 'wallet' && S.wallet !== 'ok') && at(id) < 5) S.step[id] = (S.step[id] || 0) + 1; }
let focusNext = '', goTo = '', hop = '';
const focusOn = (id) => { focusNext = id; };
function run(what) { const [name, ...rest] = what.split(':'); ACTS[name]?.(...rest); draw(); }
function send(id) {
  const text = (S.drafts[id] || '').trim();
  // Only the subject that was filled in isn't a message yet.
  if (/^About [^:]*:$/.test(text)) { focusOn(`box-${id}`); draw(); return; }
  if (!text) return;
  if (id === 'new') { const made = start(text); ACTS.go(made); answer(made); focusOn(`box-${made}`); } else { S.drafts[id] = ''; S.away = S.away.filter((x) => x !== id); S.shown = ''; S.just = {}; const c = chat(id); if (c.empty) { c.empty = false; c.name = short(text).split(' ').slice(0, 3).join(' ').replace(/[.,?!…]+$/, ''); } say(id, { me: text }); SAID(id); answer(id); }
  draw();
}
document.addEventListener('click', (e) => { const b = e.target.closest('[data-do]'); if (b) run(b.dataset.do); });
document.addEventListener('submit', (e) => { e.preventDefault(); send(e.target.dataset.box); });
document.addEventListener('input', (e) => { const k = e.target.dataset.draft; if (!k) return; if (k === 'draft') S.draft = e.target.value; else S.drafts[k] = e.target.value; keep(); });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.target.closest?.('.box textarea')) { e.preventDefault(); send(e.target.closest('.box').dataset.box); }
  if (e.key === 'Escape' && isBack(S.view) && !S.nav) { if (closeOne()) draw(); else e.target.blur?.(); return; }
  if (e.key === 'Escape') { if (e.target.tagName === 'TEXTAREA' && !S.beside) { if (!chat(S.view) || narrow()) { e.target.blur(); return; } } if (S.beside) S.beside = ''; else ESCAPE(); draw(); }
});

/** Changes only what's different, so that the keyboard's place and what's half written stay. */
function morph(from, to) {
  if (from.nodeType === 3) { if (from.data !== to.data) from.data = to.data; return; }
  for (const { name, value } of [...to.attributes]) if (from.getAttribute(name) !== value) from.setAttribute(name, value);
  for (const { name } of [...from.attributes]) if (!to.hasAttribute(name) && !(name === 'open' && from.tagName === 'DETAILS')) from.removeAttribute(name);
  if (from.tagName === 'TEXTAREA') { if (from.value !== to.value) from.value = to.value; return; }
  if (from.tagName === 'SELECT') { from.value = to.value; return; }
  const b = [...to.childNodes];
  b.forEach((n, i) => {
    let o = from.childNodes[i];
    const k = n.nodeType === 1 && n.dataset.k;
    // A part that has only moved stays the same part, so that the keyboard keeps its place in it.
    if (k && o && o.dataset?.k !== k) {
      const same = [...from.children].find((c) => c.dataset.k === k), wanted = o.dataset?.k && b.some((x) => x.dataset?.k === o.dataset.k);
      if (same) { while (from.childNodes[i] !== same) from.childNodes[i].remove(); o = same; } else if (wanted) { o.before(n); return; }
    }
    if (!o) from.append(n);
    else if (o.nodeType !== n.nodeType || o.nodeName !== n.nodeName || (o.nodeType === 1 && (o.dataset.k !== n.dataset.k || o.id !== n.id || o.classList[0] !== n.classList[0]))) o.replaceWith(n);
    else morph(o, n);
  });
  while (from.childNodes.length > b.length) from.lastChild.remove();
}
const ends = {};
let atEnd = '', up = false, wasNew = '';
/** On a phone "2 wait for you" scrolls away. Then it stands in the bar at the top. */
let passed = false;
function pass() { const el = document.querySelector('.now.page'), over = !!el && narrow() && el.querySelector('h1').getBoundingClientRect().bottom < el.getBoundingClientRect().top; if (over !== passed) { passed = over; draw(); } }
addEventListener('scroll', (e) => { if (e.target.matches?.('.now')) { pass(); return; } const k = e.target.dataset?.end; if (!k) return; const el = e.target; ends[k] = { top: el.scrollTop, high: el.clientHeight, all: el.scrollHeight }; const far = el.scrollHeight - el.scrollTop - el.clientHeight > 60; if (k === S.view && far !== up) { up = far; draw(); } }, true);
let title = '', was = '';
function paint() {
  const next = document.createElement('div'), before = was === S.view ? snap() : null;
  next.innerHTML = RENDER();
  const app = document.getElementById('app');
  morph(app, Object.assign(next, { id: 'app' }));
  // A talk stays at its end, unless the owner has scrolled up in it.
  for (const el of app.querySelectorAll('[data-end]')) { const k = el.dataset.end, before = ends[k]; if (atEnd !== k && S.view === k && !before) el.scrollTop = el.scrollHeight; else if (atEnd !== k || !before || before.top + before.high > before.all - 60) el.scrollTop = el.scrollHeight; ends[k] = { top: el.scrollTop, high: el.clientHeight, all: el.scrollHeight }; if (S.view === k) atEnd = k; }
  // What was just added is brought into sight.
  const news = Object.keys(S.just).join(), last = news !== wasNew && [...app.querySelectorAll('.about .just')].at(-1); wasNew = news;
  if (last) { const b = last.closest('.body'), under = last.getBoundingClientRect().bottom + 14 - b.getBoundingClientRect().bottom; if (under > 0) requestAnimationFrame(() => b.scrollTo({ top: b.scrollTop + under, behavior: calm.matches ? 'auto' : 'smooth' })); }
  // 267, 22
  fit();
  // And so is what was just opened.
  if (isBack(S.view)) wires();
  const shown = bring && app.querySelector(bring); bring = '';
  if (shown) { const b = shown.closest('.body, .now, .streams'), r = shown.getBoundingClientRect(), n = b.getBoundingClientRect(), under = Math.min(r.bottom + 14 - n.bottom, r.top - (b.matches('.now') ? 130 : b.matches('.streams') ? (shown.matches('.tk') ? 48 : 0) : 34) - n.top); if (under > 0) requestAnimationFrame(() => b.scrollTo({ top: b.scrollTop + under, behavior: calm.matches ? 'auto' : 'smooth' })); }
  const on = app.querySelector('nav [aria-current]'), bar = on?.closest('nav');
  if (bar && was !== S.view) { const r = on.getBoundingClientRect(), n = bar.getBoundingClientRect(); if (r.right > n.right - 20) bar.scrollLeft += r.right - n.right + 200; else if (r.left < n.left) bar.scrollLeft += r.left - n.left - 100; }
  was = S.view;
  if (focusNext) { const el = (/^\[/.test(focusNext) ? focusNext : `#${CSS.escape(focusNext)}`).split(', ').flatMap((q) => [...document.querySelectorAll(q)]).find((x) => x.offsetWidth); if (el) { el.focus(); el.setSelectionRange?.(el.value.length, el.value.length); } focusNext = ''; }
  if (goTo) { const el = app.querySelector(`[data-k="${goTo}"]`); const box = el?.closest('.scroll, .page'); if (box) box.scrollTop += el.getBoundingClientRect().top - box.getBoundingClientRect().top - (box.querySelector(':scope > header')?.offsetHeight || 0) - 8; goTo = ''; }
  play(); moveBack(before); requestAnimationFrame(pass);
  const now = `${waits() ? `(${waits()}) ` : ''}ae`; if (now !== title) document.title = title = now;
}
/** 267, 22: tickets that don't all fit end after a whole line, and say how many more there are. */
function fit() {
  for (const list of document.querySelectorAll('.about [data-fit]')) {
    const body = list.closest('.body'), more = list.nextElementSibling, all = [...list.children];
    all.forEach((li) => { li.hidden = false; }); if (!more?.classList.contains('more-tickets')) continue; more.hidden = true;
    const end = () => body.getBoundingClientRect().bottom + 0.5;
    if (!body.offsetHeight || list.getBoundingClientRect().bottom + body.scrollTop <= end()) continue;
    more.hidden = false; more.textContent = '2 more tickets';
    const room = end() - more.offsetHeight - 2; let n = 0;
    for (let i = all.length - 1; i >= 0 && (n < 2 || all[i].getBoundingClientRect().bottom + body.scrollTop > room); i -= 1) { all[i].hidden = true; n += 1; }
    const fresh = all.filter((li) => li.hidden && li.classList.contains('just')).length;
    more.textContent = `${many(n, 'more ticket', 'more tickets')}${fresh ? `, ${fresh} just added` : ''}`;
  }
}
addEventListener('resize', () => fit());
let last = '', popped = false;
addEventListener('popstate', (e) => { const v = e.state?.view; if (v && (['new', 'did', 'now'].includes(v) || chat(v))) { popped = true; if (v !== 'now') hush(); leaveBack(S.view, v); if (isBack(v)) delete S.fresh[v]; focusOn(v === 'now' ? `[id="main"] [data-do="go:${S.view}"], [id="main"] [data-do="see:${S.view}"], [id="main"]` : 'main'); S.view = v; S.beside = ''; draw(); } });
function draw() {
  keep(); dress();
  const moved = last && last !== S.view && GLIDE && document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches;
  // The browser's Back goes to what was open before.
  if (last && last !== S.view && !popped) history.pushState({ view: S.view }, ''); else history.replaceState({ view: S.view }, '');
  popped = false; last = S.view;
  if (moved) document.startViewTransition(paint); else paint();
}
/** One of the cases to look at, from the page around this one or from the address. */
function look(name) {
  Object.values(timers).forEach(clearTimeout); was = '';
  hush(); S = FRESH(); up = false; atEnd = ''; for (const k of Object.keys(ends)) delete ends[k]; CASES[name]?.(); draw();
}
addEventListener('message', (e) => { const d = e.data || {}; if (d.look) look(d.look); if (d.time) time(); if ('mode' in d) { mode = d.mode; try { localStorage.setItem('ae-270-mode', mode); } catch { /* it forgets */ } draw(); } });
matchMedia('(prefers-color-scheme: light)').addEventListener('change', draw);
let wide = innerWidth, wideOf = 0;
const narrow = () => innerWidth < 900;
addEventListener('resize', () => { if ((wide < 900) !== narrow() || wideOf !== places()) { wideOf = places(); draw(); } else if (isBack(S.view)) draw(); wide = innerWidth; });
addEventListener('hashchange', () => look(location.hash.slice(1)));
function begin() {
  wideOf = places();
  for (const id of [...Object.keys(S.said), ...S.made.map((m) => m.id)]) if (chat(id) && words(id).at(-1)?.me !== undefined || S.waits[id]) answer(id);
  if (S.wallet === 'trying') ACTS.retry();
  for (const key of Object.keys(S.finishing)) rest(key);
  if (location.hash.length > 1) look(location.hash.slice(1)); else draw();
  // What was agreed starts, also if the page was closed just before.
  for (const p of PROJECTS) onward(p); draw();
  setInterval(() => { if (S.built < 2 && !document.hidden && stateOf('checkout') === 'work') { S.built += 1; draw(); } }, 7000);
}
addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches?.('span[role="button"]')) { e.preventDefault(); e.target.click(); } });
