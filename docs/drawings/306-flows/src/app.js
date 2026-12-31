'use strict';
// Everything here is made up: the projects, the tickets, the files and the figures. Nothing leaves this page.
const KEEP = 'ae-306-v1';
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const line = (d) => `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICON = { send: line('<path d="M8 13V3M3.5 7.5 8 3l4.5 4.5"/>'), plus: line('<path d="M8 3v10M3 8h10"/>'), back: line('<path d="M10 3 5 8l5 5"/>'), now: line('<path d="M2.5 7 8 2.5 13.5 7v6.5h-11z"/>'), chats: line('<path d="M2.5 3.5h11v8h-6l-3 2.5v-2.5h-2z"/>'), backlog: line('<path d="M5.5 4h8M5.5 8h8M5.5 12h8M2.5 4h.01M2.5 8h.01M2.5 12h.01"/>'), more: line('<path d="M3.5 8h.01M8 8h.01M12.5 8h.01" stroke-width="2.4"/>') };
const MARKS = { work: ['working', '<path d="M6 1a5 5 0 1 1-5 5"/>'], needs: ['needs you', '<circle cx="6" cy="6" r="4.6" fill="currentColor" stroke="none"/>'], stuck: ['blocked', '<path d="M6 1.2v5.6M6 10.6v.1" stroke-width="2.4"/>'], done: ['done', '<path d="m1.5 6.5 3 3 6-7"/>'], wait: ['not started', '<circle cx="6" cy="6" r="3.6"/>'], none: ['', ''] };
const mark = (s) => `<span class="mark ${s}"><svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${MARKS[s][1]}</svg><span class="unseen">${MARKS[s][0]}</span></span>`;
const act = (does, words, kind = 'btn', more = '') => `<button type="button" class="${kind}" data-do="${does}" ${more}>${words}</button>`;

// ---- The flows. A flow is a row of blocks; each says who does it and what moves it on. ----
const FLOWS = {
  feature: { name: 'New feature', steps: [
    ['interview', 'Interview', 'The lead asks, you answer. Moves on when the outcome and what\'s in it are agreed.'],
    ['design', 'Design', 'You and the designer go back and forth on the screens. Moves on when you say it\'s right.'],
    ['buildable', 'Can it be built', 'A developer looks only for what\'s impossible, costly or missing. You hear only what would change the design.'],
    ['approval', 'Your approval', 'You read it. Stops here until you approve.'],
    ['plan', 'Build plan', 'The developer writes the tickets from your approved design, their order and the files.'],
    ['review', 'Plan review', 'Someone new, who hasn\'t seen the talk, reads the plan. You\'re only asked if it changes what you approved.'],
    ['build', 'Build', 'Builders do the tickets, each reviewed. Moves on when all are merged.'],
    ['check', 'Your check', 'ae tries the whole thing against the design first. Then you do.'],
  ] },
  bug: { name: 'Quick bug fix', steps: [
    ['investigate', 'Investigate', 'A developer makes it happen and finds why.'],
    ['fix', 'Fix', 'A builder fixes it and adds a test.'],
    ['review', 'Review', 'A second model reads the change. Tests must pass.'],
    ['check', 'Your check', 'You try the fix before it merges.'],
  ] },
  walk: { name: 'App walkthrough', steps: [
    ['walk', 'Walk through', 'Tap a thing and say what\'s wrong. A designer and a developer answer about that spot.'],
    ['pick', 'Your pick', 'What you pick becomes tickets. Stops here until you choose.'],
    ['tickets', 'Tickets', 'The lead writes them. They wait in the backlog until you start them.'],
  ] },
  repo: { name: 'Repo review', later: true, steps: [
    ['investigate', 'Investigate', 'A developer reads the repo for history it no longer needs. Nothing changes yet.'],
    ['choose', 'Your choice', 'You pick which findings to act on. Stops here until you choose.'],
    ['build', 'Build', 'Builders make the changes you picked, each reviewed.'],
    ['check', 'Your check', 'You look at the result.'],
  ] },
};
/** Work marked back end only signs off a worked example where front end work signs off a design. */
const EXAMPLE = ['design', 'Example', 'What goes in, what comes out, and one failure. Moves on when you sign it off.'];
/** The made-up pieces of work. */
const WORK = {
  gift: { flow: 'feature', name: 'Gift cards', project: 'harbor-shop' },
  orders: { flow: 'feature', name: 'Orders to the warehouse', project: 'harbor-shop' },
  map: { flow: 'bug', name: 'Map is grey at night', project: 'trail-notes' },
  total: { flow: 'bug', name: 'Total is too low on phones', project: 'harbor-shop' },
  cook: { flow: 'walk', name: 'Walk through cooking', project: 'recipe-box' },
  weight: { flow: 'repo', name: 'Is the repo carrying too much?', project: 'tide-tables' },
};
const HOME = Object.fromEntries(Object.entries(WORK).map(([id, w]) => [id, w.project]));
const later = '<em class="later">Later</em>';
const PROJECTS = ['harbor-shop', 'tide-tables', 'recipe-box', 'trail-notes'];

const fresh = () => ({
  view: 'new', list: false, pick: '', mode: 'prove', drafts: {}, say: null, missing: false,
  w: {
    gift: { at: 0, see: 0, skipped: {}, said: [], answers: 0 }, orders: { at: 1, see: 1, skipped: {}, said: [], back: true }, map: { at: 0, see: 0, skipped: {}, said: [], mode: 'prove' }, total: { at: 3, see: 3, skipped: {}, said: [], mode: 'merge', money: true },
    cook: { at: 0, see: 0, skipped: {}, said: [], spot: '', picked: {}, pulled: false, size: 'phone', way: 'shots', scr: 'step', pins: [] }, weight: { at: 1, see: 1, skipped: {}, said: [], picked: { 0: true, 1: true } },
  },
  made: ['gift', 'orders', 'map', 'total', 'cook', 'weight'], pane: 'talk',
});
let S = fresh();
try { const kept = JSON.parse(localStorage.getItem(KEEP) || 'null'); if (kept) S = { ...S, ...kept }; } catch { /* it begins again */ }
S.w = { ...fresh().w, ...S.w };
const save = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };

const narrow = () => innerWidth < 900;
const stepsOf = (id) => { const s = FLOWS[WORK[id].flow].steps; return WORK[id].flow === 'feature' && S.w[id].back ? s.map((x) => (x[0] === 'design' ? EXAMPLE : x)) : s; };
const keyAt = (id, i) => stepsOf(id)[i]?.[0];
const over = (id) => S.w[id].at >= stepsOf(id).length;

// ---- What waits for the owner, and what runs ----
function stateOf(id) {
  const w = S.w[id], k = keyAt(id, w.at);
  if (over(id)) return 'done';
  if (w.stuck) return 'stuck';
  if (['design', 'approval', 'choose', 'pick', 'check', 'interview'].includes(k) || (k === 'buildable' && w.looked && !w.day && !w.clear) || w.asks || w.failed || (k === 'walk') || (k === 'tickets' && w.started && !w.signed) || (k === 'fix' && w.redesign && !w.signed)) return 'needs';
  return 'work';
}

// ---- Talk ----
const me = (t) => `<p class="me"><span class="unseen">You: </span>${esc(t)}</p>`;
const say = (who, t) => `<p class="say"><span class="who">${who}</span>${t}</p>`;
const step = (t) => `<p class="step">${t}</p>`;
const busy = (t) => `<p class="busy">${mark('work')}<span>${t}</span></p>`;
const saidBy = (id) => S.w[id].said.map((m) => (m.me !== undefined ? me(m.me) : m.step ? step(esc(m.step)) : say(m.who, esc(m.say)))).join('');
const box = (id, to, hint = 'Say something') => `<form class="box" data-box="${id}"><label class="unseen" for="box-${id}">Say something to the ${to.toLowerCase()}</label><textarea id="box-${id}" rows="1" data-draft="${id}" placeholder="${hint}">${esc(S.drafts[id] || '')}</textarea><div class="foot"><span class="to">${to}</span><button class="send" aria-label="Send">${ICON.send}</button></div></form>`;
const chat = (id, talk, to = 'Lead', hint, head = '') => `<section class="chat" aria-label="Talk">${head}<div class="scroll" data-keep="talk-${id}"><div class="talk" role="log">${talk}${saidBy(id)}</div></div><div class="compose">${box(id, to, hint)}</div></section>`;
const pane = (title, note, read, foot = '') => `<section class="pane" aria-label="${title}"><header><h2>${title}</h2><span>${note}</span></header><div class="read" data-keep="read">${read}</div><footer>${foot}</footer></section>`;
const list = (items, tag = 'ul') => `<${tag}>${items.map((i) => (Array.isArray(i) ? `<li><div>${i[0]}<small>${i[1]}</small></div></li>` : `<li><div>${i}</div></li>`)).join('')}</${tag}>`;

// ---- New feature ----
const draftText = (w) => `<p class="lead-line">People can buy a gift card and send it to someone by email.</p>
  <h3>In it</h3>${list(['Three amounts: 25, 50 and 100. No amount of your own.', w.day === 'now' ? 'A short message. It\'s sent as soon as it\'s bought.' : 'A short message, and the day it arrives.', 'The card is a code, typed at checkout. What\'s left stays on the card.'])}
  <h3>Not in it</h3>${list(['Printed cards', 'Topping a card up'])}
  ${w.back ? '' : `<h3>What you'll see</h3>${list(['A gift card page, reached from the menu', 'A box at checkout: "Have a gift card?"', 'The email the other person gets'])}`}
  <h3>Settled while designing</h3>${list([...(w.day === 'now' ? [] : ['The day it arrives starts at today.']), ...(w.ver > 1 ? ['The message box holds a few lines.'] : [])])}
  ${w.looked && !w.skipped[2] ? `<h3>After the developer's look</h3>${list(['A wrong code five times stops it for an hour.', ...(w.day === 'now' ? ['No picking a day: that needs a nightly job the shop doesn\'t have.'] : [])])}` : ''}`;
/** The screens as they stand, in the made-up shop's own look. */
const giftScreens = (w) => `<div class="pair"><figure><figcaption>Buying a card</figcaption><div class="shot"><div class="bar-top" style="background:#0d4f57">Harbor Shop</div><div class="giftform"><b>Give a gift card</b><span class="amounts"><i>25</i><i class="on">50</i><i>100</i></span><span class="in">Their email</span><span class="in ${w.ver > 1 ? 'tall' : ''}">A short message</span>${w.day === 'now' ? '' : '<span class="in">Arrives: today</span>'}<span class="buy">Buy for 50</span></div></div></figure><figure><figcaption>At checkout</figcaption><div class="shot"><div class="bar-top" style="background:#0d4f57">Harbor Shop</div><div class="giftform"><b>Total 62.00</b><span>Have a gift card?</span><span class="in">Type its code</span><span class="buy">Pay</span></div></div></figure></div>`;
const mailTicket = () => S.w.gift.day === 'now' ? 'Email the code once it\'s bought' : 'Email the code on the chosen day';
const tickets = () => [
  ['Sell a gift card', 'shop/cards.py, pages/gift.html'], [mailTicket(), 'shop/mail.py, shop/jobs.py'], ['Pay with a code at checkout', 'shop/checkout.py, pages/checkout.html'], ['Show what\'s left on a card', 'shop/cards.py, pages/balance.html'], ['Stop guessing of codes', 'shop/limits.py'],
];
const planText = (reviewed) => `<p class="lead-line">5 tickets, in this order. About a day.</p>${list(tickets(), 'ol')}<h3>Order</h3><p>2 and 3 wait for 1. 4 and 5 wait for 3.</p>${reviewed ? `<h3>Changed after the review</h3>${list([['Ticket 5 was inside ticket 3. It\'s on its own now, so it gets its own test.', 'Nothing you approved changes']])}` : ''}`;
const CHECKS = [['Buy a card for 25', 'The email arrives with a code.'], ['Pay part of a basket with it', 'The rest is left on the card.'], ['Type a wrong code five times', 'It stops you for an hour.']];

/** The mark: which it is, why, and the way to change it. */
const WHYMARK = {
  gift: ['You\'ll see and use it: a gift card page and a box at checkout.', 'Nothing new for anyone to see: the shop\'s till sells the cards, and this only makes and emails the code.'],
  orders: ['You\'ll use it: it now needs a "Resend a day" button on the orders page.', 'Nobody sees it in the shop. The warehouse\'s system reads it.'],
};
function markBox(id) {
  const w = S.w[id], back = !!w.back;
  const change = w.turned ? '<p class="small quiet">It can\'t be made back end only: the developer found a screen change.</p>' : over(id) ? '' : `<p>${act(`end:${id}`, back ? 'Change to front end' : 'Change to back end only', 'link')}</p>`;
  return `<div class="ends"><h3>${back ? 'Back end only' : 'Front end'}</h3><p>${WHYMARK[id][back ? 1 : 0]} ${back ? 'So you sign off a worked example.' : 'So you sign off a design before anything else happens.'}</p>${change}</div>`;
}
const EXAMPLES = {
  gift: [['Goes in', 'An amount of 50, an email address for Sam, and "Happy birthday".'], ['Comes out', 'An email to Sam with a code worth 50.'], ['A failure', 'The payment is declined: no card is made and no email is sent.']],
  orders: [['Goes in', 'The day\'s paid orders, say 3 of them.'], ['Comes out', 'At 02:00, a file for the warehouse with one line for each order.'], ['A failure', 'The warehouse can\'t be reached: it tries again each hour, and tells you after the third.']],
};
const exampleRead = (id) => `<dl class="example">${EXAMPLES[id].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>`;
const resendShot = () => '<figure class="one"><figcaption>The orders page</figcaption><div class="shot"><div class="bar-top" style="background:#0d4f57">Harbor Shop</div><div class="giftform"><b>Orders, 30 December</b><span>3 sent to the warehouse at 02:00</span><span class="buy">Resend this day</span></div></div></figure>';
function exampleStep(id, past, talk) {
  return { kind: 'doc', tab: 'The example', talk: chat(id, talk, 'Lead', 'Say what\'s wrong with it'), other: pane('Worked example', past ? 'You signed it off' : 'Waits for you', `${exampleRead(id)}<p class="small quiet">Say what\'s wrong in the talk. Nothing goes on until you sign it off.</p>`, past ? '' : `<div class="acts">${act(`next:${id}`, 'Sign off the example', 'btn yes')}</div>`) };
}

/** The second made-up feature: back end only, until the developer finds it needs a screen. */
const ORDER_TICKETS = [['Write the day\'s orders to a file', 'shop/orders.py, shop/jobs.py'], ['Send it, and try again if it fails', 'shop/warehouse.py']];
const orderTickets = (w) => (w.turned ? [...ORDER_TICKETS, ['Resend a day from the orders page', 'pages/orders.html']] : ORDER_TICKETS);
function orderStep(id, k, past) {
  const w = S.w[id], here = !past, tk = orderTickets(w), go = (words, kind = 'btn') => (here ? `<div class="acts">${act(`next:${id}`, words, kind)}</div>` : '');
  const asked = me('send each day\'s orders to the warehouse overnight');
  if (k === 'interview') return { kind: 'two', tab: 'So far', talk: chat(id, asked + say('Lead', 'What should happen if the warehouse can\'t be reached?') + me('keep trying, and tell me') + say('Lead', `I\'ve marked it ${w.back ? 'back end only' : 'front end'}. It\'s beside us, with why.`)), other: pane('So far', 'Agreed', `<p class="lead-line">The warehouse gets each day\'s paid orders overnight.</p>${markBox(id)}`, go(w.back ? 'Start the example' : 'Start the design', 'btn go')) };
  if (k === 'design') {
    if (w.back) return exampleStep(id, past, asked + say('Lead', 'This is what it will do, as one example. Is that right?'));
    return { kind: 'doc', tab: 'The screen', talk: chat(id, step('A developer found it needs a screen change') + say('Developer', 'If a night\'s file goes wrong, nobody can send it again. That needs a button on the orders page.') + say('Lead', 'So it\'s front end now, and it\'s back with the designer. Nothing after this starts until you sign the screen off.'), 'Designer', 'Say what to change'), other: pane('The screen', past ? 'You signed it off' : 'Version 1, waits for you', `${resendShot()}${exampleRead(id)}`, go('Sign off the design', 'btn yes')) };
  }
  if (k === 'buildable') return { kind: 'doc', tab: 'The look', talk: chat(id, step(w.back ? 'You signed off the example' : 'You signed off the screen') + (here && !w.looked ? busy('A developer is checking it can be built') : say('Developer', 'I found nothing else that changes what you signed off.')), 'Developer'), other: pane('Can it be built', here && !w.looked ? 'Being checked' : 'Checked', here && !w.looked ? '<p class="quiet">Nothing for you yet.</p>' : '<p class="lead-line">Nothing that changes it.</p>', w.looked ? go('Go on to your approval') : '') };
  if (k === 'approval') return { kind: 'doc', tab: 'What you signed', talk: chat(id, say('Lead', 'Here it is in one place. Approve it and the build plan starts.')), other: pane('Your approval', past ? 'You approved it' : 'Waits for you', `${w.back ? '' : resendShot()}${exampleRead(id)}`, go('Approve it', 'btn yes')) };
  if (k === 'plan' || k === 'review') return { kind: 'doc', tab: 'The plan', talk: chat(id, say(k === 'plan' ? 'Developer' : 'Reviewer', k === 'plan' ? 'The plan is written. Someone new reads it next.' : 'Nothing is missing. Nothing you approved changes.')), other: pane('Build plan', k === 'plan' ? 'Written' : 'Reviewed', `<p class="lead-line">${tk.length} tickets, in this order.</p>${list(tk, 'ol')}`, go(k === 'plan' ? 'Send it to review' : 'Start building', k === 'plan' ? 'btn' : 'btn go')) };
  if (k === 'build') return { kind: 'columns', talk: columns(id, allDone(tk)) };
  return { kind: 'doc', tab: 'Try it', talk: chat(id, say('Lead', over(id) ? 'Done.' : 'All merged. I ran the example on a practice copy: the file came out right.')), other: pane('Try it', 'A practice copy: nothing is sent', `<p class="lead-line">${over(id) ? 'Finished.' : 'Check it against the example.'}</p>${exampleRead(id)}`, over(id) || past ? '' : `<div class="acts">${act(`next:${id}`, 'It\'s right, finish', 'btn yes')}${act(`back:${id}:6`, 'Not right', 'btn plain')}</div>`) };
}

function featureStep(id, k, past) {
  if (id === 'orders') return orderStep(id, k, past);
  const w = S.w[id], here = !past;
  if (k === 'interview') {
    const agreed = ['Sent by email, not printed', 'Set amounts, not their own', ...(w.answers > 0 || past ? ['What\'s left stays on the card'] : [])];
    const talk = me('i want people to be able to buy gift cards') + say('Lead', 'Good. Two things first. Should a card be sent by email, or also printed? And can people choose their own amount?') + me('email is enough. set amounts') + say('Lead', 'One more. If someone spends less than the card holds, does the rest stay on the card, or is it lost?');
    return { kind: 'two', tab: 'So far', talk: chat(id, talk, 'Lead', w.answers || past ? 'Say something' : 'the rest stays on the card'), other: pane('So far', 'The lead adds as you talk', `<p class="lead-line">People can buy a gift card for someone else.</p><h3>Agreed</h3>${list(agreed)}<h3>Still open</h3><p>${w.answers || past ? 'Nothing.' : 'What happens to the rest of a card.'}</p>${markBox(id)}`, here ? `<div class="acts">${act('next:gift', w.back ? 'Start the example' : 'Start the design', w.answers ? 'btn go' : 'btn')}${w.answers ? '' : '<span class="small quiet">One thing is still open. You can go on anyway.</span>'}</div>` : '') };
  }
  if (k === 'design' && w.back) return exampleStep(id, past, say('Lead', 'Nothing here has a screen, so this is what you sign off: one example of what it does.'));
  if (k === 'design') {
    const talk = step('The lead passed your answers to the designer') + say('Designer', 'Here are the two screens. I start the arrival day at today, so most people never touch it. Try them and say what\'s off.') + (w.ver > 1 ? say('Designer', 'Version 2 has what you asked: more room for the message.') : '');
    return { kind: 'doc', tab: 'The screens', talk: chat(id, talk, 'Designer', 'the message box is too small'), other: pane('The screens', w.making && here ? 'The designer is changing it' : past ? 'You said it\'s right' : `Version ${w.ver || 1}, waits for you`, `${w.making && here ? `<p class="busy">${mark('work')}<span>Making version ${(w.ver || 1) + 1}</span></p>` : ''}${giftScreens(w)}<p class="small quiet">Say what to change in the talk. Each round is a new version; the earlier ones are kept.</p>`, here ? `<div class="acts">${act('next:gift', 'Sign off the design', 'btn yes')}${act('noop:practice', 'Open it to try')}</div>` : '') };
  }
  if (k === 'buildable') {
    const looking = here && !w.looked, asks = here && w.looked && !w.day && !w.clear;
    const found = 'Picking the day it arrives means a job that runs every night. The shop has none, so it\'s about a day more. Sending it when it\'s bought needs nothing new.';
    const talk = step(w.back ? 'You signed off the example' : 'You signed off the design') + (looking ? busy('A developer is checking it can be built') : w.clear ? say('Developer', 'I found nothing that changes your design.') : say('Developer', 'One thing would change your design. The rest I\'ll handle in the plan.'));
    const read = looking ? '<p class="quiet">Nothing for you yet. You only hear what would change your design.</p>'
      : w.clear ? '<p class="lead-line">Nothing that changes your design.</p>'
      : `<div class="${asks ? 'ask' : ''}"><h3>Keep picking the day?</h3><p>${found} <b>Recommended: keep it,</b> people buy these ahead of a birthday.</p>${asks ? `<div class="acts">${act('day:keep', 'Keep picking the day', 'btn yes')}${act('day:now', 'Send when bought')}</div>` : `<p class="settled"><span>You chose: ${w.day === 'now' ? 'send when bought' : 'keep picking the day'}.</span></p>`}</div>`;
    return { kind: 'doc', tab: asks ? 'The question' : 'The look', talk: chat(id, talk, 'Developer'), other: pane('Can it be built', looking ? 'Being checked' : asks ? 'Waits for you' : 'Checked', read, here && !looking && !asks ? `<div class="acts">${act('next:gift', 'Go on to your approval')}</div>` : '') };
  }
  if (k === 'approval') {
    return { kind: 'doc', tab: 'The design', talk: chat(id, say('Lead', (w.back ? 'It\'s ready for you: the example, and what it does in words.' : 'It\'s ready for you: the screens, and what they do in words.') + ' Say what\'s wrong here. Once you approve, you\'re only asked again if something you approved has to change.'), 'Lead', 'Say what to change'), other: pane('The design', past ? 'You approved it at 10:40' : 'Waits for you', (w.back ? exampleRead(id) : giftScreens(w)) + draftText(w), here ? `<div class="acts">${act('next:gift', 'Approve the design', 'btn yes')}<span class="small quiet">The build plan starts.</span></div>` : '') };
  }
  if (k === 'plan') {
    return { kind: 'doc', tab: 'The plan', talk: chat(id, step('You approved the design') + (here ? busy('The developer is writing the build plan') : say('Developer', 'The plan is written. Someone who hasn\'t seen our talk reads it next.'))), other: pane('Build plan', here ? 'Being written' : 'Written', here ? `<p class="lead-line">5 tickets so far.</p>${list(tickets(), 'ol')}` : planText(false), here ? `<div class="acts">${act('next:gift', 'Send it to review')}</div>` : '') };
  }
  if (k === 'review') {
    return { kind: 'doc', tab: 'The plan', talk: chat(id, step('The reviewer read the plan') + say('Reviewer', 'Guessing of codes was hidden inside checkout. It should be its own ticket, with its own test.') + say('Lead', 'Done. Nothing you approved changes, so I\'m not asking you again.')), other: pane('Build plan', 'Reviewed', planText(true), here ? `<div class="acts">${act('next:gift', 'Start building', 'btn go')}</div>` : '') };
  }
  if (k === 'build') return { kind: 'columns', talk: columns(id, past ? allDone(tickets()) : giftBuild(w)) };
  // Your check
  const bad = CHECKS.map((_, i) => w[`check${i}`]);
  const done = over(id);
  const items = CHECKS.map(([t, what], i) => `<div class="item"><div><b>${t}</b><p class="small">${what}</p></div>${done ? `<span class="small quiet">${bad[i] === 'no' ? 'Became a ticket' : 'Worked'}</span>` : `<div class="acts">${act(`check:gift:${i}:yes`, 'Works', 'btn', `aria-pressed="${bad[i] === 'yes'}"`)}${act(`check:gift:${i}:no`, 'Not right', 'btn', `aria-pressed="${bad[i] === 'no'}"`)}</div>`}</div>`).join('');
  const wrong = bad.filter((x) => x === 'no').length;
  const talk = say('Lead', 'All 5 tickets are merged. I tried it against the design: the three things below work for me.') + (wrong && !done ? say('Lead', 'Say here what wasn\'t right. It becomes a ticket in this same piece of work.') : '') + (done ? step('You checked it at 16:05') + say('Lead', 'Done. Gift cards are on for everyone.') : '');
  return { kind: 'doc', tab: 'Try it', talk: chat(id, talk, 'Lead', wrong ? 'what wasn\'t right?' : 'Say something'), other: pane('Try it', 'A practice copy: nothing is charged', `<p class="lead-line">${done ? 'Finished.' : 'Three things to try.'}</p><div class="items">${items}</div>`, done || past ? '' : `<div class="acts">${wrong ? act('back:gift:6', `Make ${wrong === 1 ? 'the ticket' : `${wrong} tickets`} and build`, 'btn go') : act('next:gift', 'It\'s right, finish', 'btn yes')}${act('noop:practice', 'Open the practice copy')}</div>`) };
}
const allDone = (tickets) => ({ lined: [], building: [], review: [], merged: tickets.map(([t]) => ({ t, s: 'Merged' })) });
function giftBuild(w) {
  const stuck = w.stuck, tried = w.tried;
  return {
    lined: [{ t: 'Stop guessing of codes', s: 'Waits for checkout' }, { t: 'Show what\'s left on a card', s: 'Waits for checkout' }],
    building: [{ t: 'Pay with a code at checkout', s: 'Building', p: 40 }, ...(stuck ? [{ t: mailTicket(), s: 'The test email never arrives. Tried twice.', p: 55, stuck: true }] : tried ? [{ t: mailTicket(), s: 'Trying again', p: 55 }] : [])],
    review: stuck || tried ? [] : [{ t: mailTicket(), s: 'Second model is reading it', p: 75 }],
    merged: [{ t: 'Sell a gift card', s: 'Merged at 11:52' }],
  };
}
function columns(id, c) {
  const col = (name, items, none) => `<section class="col" aria-label="${name}"><h2><span>${name}</span><span>${items.length}</span></h2>${items.length ? `<ul>${items.map((t) => `<li class="tk ${t.stuck ? 'stuck' : ''}"><b>${t.stuck ? mark('stuck') : ''}${t.t}</b><p>${t.s}</p>${t.p ? `<span class="along" aria-hidden="true"><i style="width:${t.p}%"></i></span>` : ''}${t.stuck ? `<div class="acts">${act(`retry:${id}`, 'Try again')}${act(`aside:${id}`, 'Set it aside', 'btn plain')}</div>` : ''}</li>`).join('')}</ul>` : `<p class="small quiet">${none}</p>`}</section>`;
  const all = !c.lined.length && !c.building.length && !c.review.length;
  return `<div class="stacked"><div class="columns" data-keep="columns">${col('Lined up', c.lined, 'Nothing waits.')}${col('Building', c.building, 'Nothing is being built.')}${col('In review', c.review, 'Nothing in review.')}${col('Merged', c.merged, 'Nothing yet.')}</div><div class="compose">${S.w[id].said.length ? `<div class="talk" style="margin-bottom:10px">${saidBy(id)}</div>` : ''}${all && S.w[id].see === S.w[id].at ? `<div class="acts" style="justify-content:center;margin-bottom:10px">${act(`next:${id}`, 'Go on to your check', 'btn go')}</div>` : ''}${box(id, 'Lead')}</div></div>`;
}

// ---- Quick bug fix ----
const mapShot = (dark) => `<div class="shot"><div class="bar-top">Trail Notes</div><svg viewBox="0 0 90 50" role="img" aria-label="${dark ? 'The map at night, all grey' : 'The map at night, with its paths'}"><rect width="90" height="50" fill="${dark ? '#8d9092' : '#1f2b24'}"/>${dark ? '' : '<path d="M0 38q20-14 42-6t48-12v30H0z" fill="#2c3d2c"/><path d="M8 44q8-16 20-14t18-10 16 2 18-12" fill="none" stroke="#ff8a75" stroke-width="1.4" stroke-dasharray="2.4 1.6"/><circle cx="80" cy="10" r="2.4" fill="#ff8a75"/>'}</svg></div>`;
const WHY = {
  map: { wrong: 'After 20:00 the map asks for a night style that was renamed. The server answers with nothing, so it shows grey.', did: 'It asks for the new name, and keeps the day map if a style is missing.', files: '2 files, 1 new test', before: () => mapShot(true), after: () => mapShot(false) },
  total: { wrong: 'On narrow screens the delivery line is left out of the total that\'s charged, not just off the screen.', did: 'The total is worked out in one place, for every screen.', files: '1 file, 2 new tests', before: () => '<div class="shot"><div class="bar-top" style="background:#0d4f57">Harbor Shop</div><p style="padding:12px;margin:0">Total<br><b style="font-size:24px">48.50</b><br>Delivery is missing</p></div>', after: () => '<div class="shot"><div class="bar-top" style="background:#0d4f57">Harbor Shop</div><p style="padding:12px;margin:0">Total<br><b style="font-size:24px">54.50</b><br>With delivery, 6.00</p></div>' },
};
function bugStep(id, k, past) {
  const w = S.w[id], here = !past, d = WHY[id], prove = w.mode === 'prove';
  const wrong = `<h3>What was wrong</h3><p>${d.wrong}</p>`;
  const front = `<div class="ends"><h3>Front end, ${w.redesign ? 'with a design' : 'no design'}</h3><p>${w.redesign ? 'You said it changes how the screen looks, so you sign that off before anything is built.' : 'It puts the screen back how it was meant to be.'}</p>${here && !w.signed ? `<p>${act(`redesign:${id}`, w.redesign ? 'It only puts it back' : 'It changes how it looks: design it first', 'link')}</p>` : ''}</div>`;
  if (k === 'fix' && here && w.redesign && !w.signed) return { kind: 'doc', tab: 'The design', talk: chat(id, step('The developer found the cause') + say('Designer', 'Here is how it would look. Nothing is built until you sign it off.'), 'Designer', 'Say what to change'), other: pane('The design', 'Waits for you', `<figure class="one"><figcaption>With the change</figcaption>${d.after()}</figure>${front}`, `<div class="acts">${act(`sign:${id}`, 'Sign off the design', 'btn yes')}</div>`) };
  const how = `<p class="small quiet">You chose "${prove ? 'prove it to me' : 'merge it'}". ${here && !over(id) ? act(`mode:${id}`, prove ? 'Merge it instead' : 'Prove it to me instead', 'link') : ''}</p>`;
  if (k === 'investigate') {
    if (here && w.failed) return { kind: 'doc', tab: 'What\'s known', talk: chat(id, step('Tried it 6 times') + say('Developer', 'I can\'t make it happen: the map shows every time here. What time was it, and was the phone on wifi?'), 'Developer', 'Say what you saw'), other: pane('What\'s known', 'Not found yet', '<p class="lead-line">It didn\'t happen here.</p><h3>Tried</h3><ul><li><div>Day and evening times, on three screen sizes</div></li><li><div>With a slow connection</div></li></ul>', `<div class="acts">${act(`found:${id}`, 'It was at night, on mobile data', 'btn go')}${act(`skip:${id}:0`, 'Fix from what you said')}</div>`) };
    return { kind: 'doc', tab: 'What was wrong', talk: chat(id, me('the map is grey when i look at night') + (here ? busy('The developer is making it happen') : say('Developer', 'Found it. It happens every time after 20:00.')), 'Developer'), other: pane('What was wrong', here ? 'Looking' : 'Found', here ? '<p class="quiet">Nothing yet. This fills in when the cause is found.</p>' : wrong + front + how, here ? `<div class="acts">${act(`next:${id}`, 'Go on')}</div>` : '') };
  }
  if (k === 'fix' && here && w.stuck) return { kind: 'doc', tab: 'The change', talk: chat(id, step('The developer found the cause') + say('Developer', 'Two tries, and an old test still fails: it expects the map to be blank when offline. I need to know which you want.'), 'Developer', 'Say which'), other: pane('The change', 'Blocked', `${wrong}<h3>In the way</h3><p>An older test says the map should be blank with no signal. The fix shows the day map there too.</p>`, `<div class="acts">${act(`again:${id}`, 'Show the day map offline', 'btn yes')}${act(`again:${id}`, 'Keep it blank offline')}</div>`) };
  if (k === 'fix' || k === 'review') {
    const rev = k === 'review';
    return { kind: 'doc', tab: 'The change', talk: chat(id, step('The developer found the cause') + (rev ? step('The builder fixed it') + (here ? busy('A second model is reading it, tests are running') : step('Review and tests passed')) : here && w.sent ? say('Reviewer', 'Sent back: with no signal it would ask for the style for ever.') + busy('The builder is fixing that. You aren\'t needed.') : here ? busy('A builder is fixing it') : step('The builder fixed it')), 'Developer'), other: pane('The change', rev ? (here ? 'In review' : 'Passed') : (here ? 'Being made' : 'Made'), `${wrong}<h3>The fix</h3><p>${d.did}</p><p class="small quiet">${d.files}</p>${front}${how}`, here ? `<div class="acts">${act(`next:${id}`, 'Go on')}</div>` : '') };
  }
  // Your check
  const skipped = w.skipped[3];
  if (w.money && !prove && !over(id)) return { kind: 'doc', tab: 'The question', talk: chat(id, step(w.skipped[2] ? 'Review skipped, tests passed' : 'Review and tests passed') + say('Lead', 'This one changes what people pay, so I ask before it merges, whatever was chosen.'), 'Lead'), other: pane('Before it merges', 'Waits for you', `<div class="ask"><h3>Merge a change to what people pay?</h3><p>From now on delivery is charged on phones too. Holding it back means phones keep being charged too little. <b>Recommended: try it first,</b> it's money.</p><div class="acts">${act(`mode:${id}`, 'Try it first', 'btn yes')}${act(`merge:${id}`, 'Merge it')}</div></div>${wrong}<h3>The fix</h3><p>${d.did}</p>`) };
  const done = over(id), passed = step(w.skipped[2] ? 'Review skipped, tests passed' : 'Review and tests passed');
  const pics = `<div class="pair"><figure><figcaption>Before</figcaption>${d.before()}</figure><figure><figcaption>With the fix</figcaption>${d.after()}</figure></div>`;
  const talk = passed + (done ? step(`Merged at 14:12${skipped || !prove ? ', without your check' : ', after your check'}`) + say('Lead', prove ? 'It\'s merged.' : 'It\'s merged. Say here if it\'s still grey and I\'ll open it again.') : say('Lead', 'Try it before it merges. The practice copy is set to 21:00.'));
  return { kind: 'doc', tab: done ? 'What happened' : 'Try it', talk: chat(id, talk, 'Lead', done ? 'Say something' : 'Say if it\'s still wrong'), other: pane(done ? 'What happened' : 'Try it', done ? 'Merged' : 'Waits for you', `${wrong}<h3>The fix</h3><p>${d.did}</p>${pics}${!prove || skipped ? `<p class="small quiet">Your check was skipped: ${w.byMode ? 'you chose "merge it"' : 'you pressed Skip'}. It's noted in this talk.</p>` : ''}`, done ? `<div class="acts">${act(`reopen:${id}:0`, 'It\'s still wrong')}</div>` : past ? '' : `<div class="acts">${act(`merge:${id}`, 'It works, merge', 'btn yes')}${act('noop:practice', 'Open the practice copy')}${act(`reopen:${id}:1`, 'Still wrong', 'btn plain')}</div>`) };
}

// ---- App walkthrough ----
const SPOTS = {
  head: { name: 'Top bar', opts: ['Show how far along as a line, not only "Step 3 of 7"', 'Keep the recipe\'s name here'], des: 'The name of the dish is gone once you start. With two things on the stove that matters.', dev: 'The name is already on the page. Showing it is small.' },
  text: { name: 'The step', opts: ['Show what you need for this step under it', 'Larger type, readable from a metre away'], des: 'You stop to look for the amount of flour. It belongs right here.', dev: 'Amounts are stored per recipe, not per step. That needs a change to how recipes are kept, so it\'s the bigger of the two.' },
  timer: { name: 'Timer', opts: ['Start the timer from the step itself', 'Keep it running when you move on'], des: 'Moving to the next step loses the timer. That\'s the worst one here.', dev: 'Both are small. It has to live outside the step.' },
  next: { name: 'Next step', opts: ['Make the button half the screen, for wet hands', 'Add "Back" beside it'], des: 'There\'s no way back without swiping, and nothing says you can swipe.', dev: 'A button is quick.' },
  search: { name: 'Search', opts: ['Search by what\'s in the cupboard too', 'Remember the last search'], des: 'People look for what they can make, not for a name they know.', dev: 'The ingredients are already stored, so this is cheap.' },
  rows: { name: 'Recipe list', opts: ['Show how long each one takes', 'Put the ones cooked lately first'], des: 'At six in the evening the time decides it.', dev: 'Both are small.' },
  amounts: { name: 'Ingredients', opts: ['Tick things off as they come out', 'Change the number of people, and the amounts follow'], des: 'You lose your place every time you look up.', dev: 'The second needs amounts stored as numbers. Today some are words.' },
  begin: { name: 'Start cooking', opts: ['Keep this button on screen while the list scrolls', 'Say how many steps there are'], des: 'On a long list it\'s out of sight.', dev: 'A small change.' },
};
const SCREENS = { list: ['Recipes', 'Recipe list'], ingr: ['Ingredients', 'Ingredients'], step: ['A step', 'Cooking step'] };
const OPTS = Object.entries(SPOTS).flatMap(([k, s]) => s.opts.map((o, i) => [`${k}-${i}`, o, s.name]));
function screenOf(w, live) {
  const spot = (k, inner, cls = '') => (live
    ? `<button type="button" class="spot ${cls} ${w.spot === k ? 'on' : ''}" data-name="${SPOTS[k].name}" data-do="spot:${k}" aria-label="${SPOTS[k].name}" aria-pressed="${w.spot === k}">${inner}</button>`
    : `<div class="spot ${cls}" data-spot="${k}">${inner}</div>`);
  const rows = (list) => `<span class="rows">${list.map(([a, b]) => `<span><span>${a}</span><b>${b}</b></span>`).join('')}</span>`;
  if (w.scr === 'list') return spot('search', '<b>Recipe Box</b><span>Search</span>', 'head') + spot('rows', rows([['Lemon cake', ''], ['Bean stew', ''], ['Flatbread', ''], ['Apple crumble', '']]));
  if (w.scr === 'ingr') return spot('head', '<b>Lemon cake</b><span>For 8</span>', 'head') + spot('amounts', rows([['Flour', '200 g'], ['Sugar', '150 g'], ['Eggs', '3'], ['Lemons', '2']])) + spot('begin', '<span class="pill">Start cooking</span>');
  return spot('head', '<b>Recipe Box</b><span>Step 3 of 7</span>', 'head') + spot('text', '<h4>Fold in the flour, a third at a time</h4><p>Stop as soon as you see no more white.</p>') + spot('timer', rows([['Timer', '04:00']])) + spot('next', '<span class="pill">Next step</span>');
}
const picks = (w) => OPTS.filter(([k]) => w.picked[k]);
/** What gets signed off before a picked change is built: a picture if it has a screen, an example if not. */
function walkDesign(front, back) {
  const now = screenOf({ scr: 'step' }, false), has = (k) => front.some(([key]) => key.startsWith(`${k}-`));
  let next = now;
  if (has('timer')) next = next.replace('04:00', '03:12, still running');
  if (has('next')) next = next.replace('<span class="pill">Next step</span>', '<span class="pill ghost">Back</span><span class="pill">Next step</span>');
  const shot = (name, inner) => `<figure><figcaption>${name}</figcaption><div class="app-page narrow">${inner}</div></figure>`;
  const example = ([key, o]) => `<h3>${o}</h3>${key === 'timer-1' ? '<dl class="example"><dt>Goes in</dt><dd>You move on with 3 minutes left.</dd><dt>Comes out</dt><dd>It still rings when they\'re up.</dd><dt>A failure</dt><dd>The app is shut, so it can\'t ring, and it says so next time.</dd></dl>' : '<p class="quiet">Its example goes here: what goes in, what comes out, one failure.</p>'}`;
  return `${front.length ? `<div class="pair">${shot('Now', now)}${shot('With your picks', next)}</div><p class="small quiet">Say what to change in the talk.</p>` : ''}${back.map(example).join('')}`;
}
function walkStep(id, k, past) {
  const w = S.w[id], here = !past, s = SPOTS[w.spot], n = picks(w).length, live = w.way === 'live';
  if (k === 'walk') {
    const opt = (key, o) => `<div class="item"><div>${o}</div>${act(`opt:${key}`, w.picked[key] ? 'Picked' : 'Pick', 'btn', `aria-pressed="${!!w.picked[key]}"`)}</div>`;
    const answered = s ? step(`You tapped: ${s.name}`) + say('Designer', s.des) + say('Developer', s.dev) + `<div class="items">${s.opts.map((o, i) => opt(`${w.spot}-${i}`, o)).join('')}</div>` : '';
    const intro = live ? step('A practice copy of recipe-box is running') + say('Lead', 'Use it as you would while cooking. Tap the thing that bothers you, then say why. Or just say it.')
      : w.taking ? step('recipe-box, the cooking screens') + busy('A developer is taking pictures of 3 screens')
        : w.down ? step('The pictures couldn\'t be taken') + say('Lead', 'The app didn\'t answer. You can still say what bothers you.')
          : (w.part ? me(w.part) : '') + step('3 screens pictured at 15:02') + say('Lead', 'Tap the picture where it bothers you, then say why. Or just say it. If you want to see something else, like what a button does, ask and I\'ll have it pictured.');
    const head = `<div class="sheet-bar"><span>${s ? `${s.name}: 2 suggestions` : 'Tap the thing, or say it'}${n ? `, ${n} picked` : ''}</span>${act(`pull:${id}`, w.pulled ? 'Show the app' : 'Show the talk', 'link')}</div>`;
    const ready = !w.taking && !w.down;
    const what = live ? `<span><b>Running app</b>, in Docker. A practice copy: tapping changes nothing real. ${later}</span>` : `<span><b>Screenshots.</b> <span class="long">This computer has no Docker, so you tap a picture of the app.</span><span class="short">No Docker here.</span></span>`;
    const tools = `<span class="acts">${ready && live ? `<span class="size">${act('size:cook', w.size === 'phone' ? 'Show wide' : 'Show as a phone', 'link')}</span>` : ''}${ready && !live ? act(`shoot:${id}`, 'Take again', 'link') : ''}${here ? act(`next:${id}`, `Choose${n ? `, ${n} picked` : ''}`, n ? 'btn go' : 'btn') : ''}</span>`;
    const tabs = ready && !live ? `<div class="screens" role="group" aria-label="Screen">${Object.entries(SCREENS).map(([key, [name]]) => { const c = w.pins.filter((p) => p.scr === key).length; return act(`scr:${key}`, `${name}${c ? ` <small>${c} marked</small>` : ''}`, 'btn plain', `aria-pressed="${w.scr === key}"`); }).join('')}</div>` : '';
    const pins = w.pins.map((p, i) => (p.scr === w.scr ? `<span class="pin ${w.spot === p.spot ? 'on' : ''}" style="left:${p.x}%;top:${p.y}%">${i + 1}</span>` : '')).join('');
    const broken = `<div><p><b>${live ? 'The practice copy didn\'t start.' : 'No pictures.'}</b></p><p class="quiet">${live ? 'The app asks for a setting that isn\'t in the copy: MAIL_FROM.' : 'The app didn\'t answer at its address after 60 seconds.'}</p><p class="acts" style="margin-top:10px">${act(`up:${id}`, 'Try again')}</p></div>`;
    const picture = live ? `<div class="app-page ${w.size === 'phone' ? 'narrow' : ''}">${screenOf(w, here)}</div>`
      : `<div class="app-page narrow picture">${screenOf(w, false)}${pins}${here ? `<button type="button" class="tapper" data-do="tap:" aria-label="Picture of ${SCREENS[w.scr][0]}. Tap where something is wrong."></button>` : ''}</div>`;
    const stage = `<section class="stage" aria-label="The app"><div class="stage-top"><header>${what}${tools}</header>${tabs}</div><div class="room" data-keep="room">${w.down ? broken : w.taking ? `<p class="busy-mid">${mark('work')} Taking pictures</p>` : picture}</div></section>`;
    return { kind: 'app', pulled: w.pulled, talk: chat(id, intro + answered, s ? `Designer and developer, about ${s.name}` : 'Designer and developer', s ? 'What\'s wrong with it?' : 'Say something', head), other: stage };
  }
  const end = (key) => (w.backs?.[key] ? 'Back end only' : 'Front end');
  if (k === 'pick') {
    const rows = OPTS.filter(([key]) => w.picked[key] !== undefined).map(([key, o, where]) => `<div class="item ${w.picked[key] ? '' : 'off'}"><div>${o}<p class="small">${where}. ${end(key)}${here ? `, ${act(`end:${id}:${key}`, 'change', 'link')}` : ''}</p></div>${here ? act(`opt:${key}`, w.picked[key] ? 'Picked' : 'Left out', 'btn', `aria-pressed="${!!w.picked[key]}"`) : ''}</div>`).join('');
    return { kind: 'doc', tab: 'Your pick', talk: chat(id, say('Lead', n ? 'These are what you picked. I\'ve marked each front end, because you\'ll see it. Change any I got wrong.' : 'Nothing is picked yet. Go back to the walkthrough and pick a suggestion.'), 'Lead'), other: pane('Your pick', `${n} picked`, rows ? `<div class="items">${rows}</div>` : `<p class="lead-line">Nothing picked yet.</p><p class="acts" style="margin-top:8px">${act(`back:${id}:0`, 'Back to the walkthrough')}</p>`, here && n ? `<div class="acts">${act(`next:${id}`, `Make ${n} ${n === 1 ? 'ticket' : 'tickets'}`, 'btn yes')}</div>` : '') };
  }
  const made = picks(w), front = made.filter(([key]) => !w.backs?.[key]).length;
  const what = !front ? 'the examples' : front === made.length ? (front === 1 ? 'the design' : 'the designs') : 'the designs and examples';
  const rows = made.map(([key, o, where]) => [o, `${w.way === 'live' ? where : `${where}, with the picture and your mark`}. ${end(key)}: ${w.signed ? 'signed off' : `${w.backs?.[key] ? 'an example' : 'a design'} to sign off`}`]);
  const foot = w.signed ? '<span class="settled"><span>Signed off. A builder takes the first.</span></span>'
    : w.started ? `${act(`sign:${id}`, `Sign off ${what}`, 'btn yes')}<span class="small quiet">Nothing is built until you do.</span>${act(`start:${id}`, 'Undo', 'link')}`
      : act(`start:${id}`, `Start on ${what}`, 'btn go');
  const waiting = w.started ? walkDesign(made.filter(([key]) => !w.backs?.[key]), made.filter(([key]) => w.backs?.[key])) : '';
  return { kind: 'doc', tab: 'Tickets', talk: chat(id, step('You picked at 15:20') + say('Lead', `${made.length === 1 ? 'The ticket is' : 'The tickets are'} in recipe-box's backlog. Nothing is built until you start and sign off ${what}.`), 'Lead'), other: pane('Tickets', w.signed ? 'Building' : w.started ? 'Waits for you' : 'In the backlog', made.length ? list(rows, 'ol') + waiting : '<p class="quiet">No tickets.</p>', `<div class="acts">${foot}${act(`back:${id}:0`, 'Keep walking through')}</div>`) };
}

// ---- Repo review ----
const FINDS = [
  ['Delete 41 old design notes', 'They describe screens that are gone. The code and README say what\'s true now.', 'Recommended'],
  ['Fold 3 change logs into the README', 'All three tell the same story in different words.', 'Recommended'],
  ['Remove the old tide source, switched off since March', 'Nothing calls it. Putting it back later means getting it from the history.', ''],
];
function repoStep(id, k, past) {
  const w = S.w[id], here = !past, n = FINDS.filter((_, i) => w.picked[i]).length;
  if (k === 'investigate') return { kind: 'doc', tab: 'Findings', talk: chat(id, me('is the repo carrying too much old stuff?') + (here ? busy('The developer is reading the repo') : say('Developer', 'Yes, some. Three findings.')), 'Developer'), other: pane('Findings', here ? 'Looking' : 'Found', here ? '<p class="quiet">Nothing yet. Findings appear here.</p>' : list(FINDS.map((f) => [f[0], f[1]])), here ? `<div class="acts">${act(`next:${id}`, 'Go on')}</div>` : '') };
  if (k === 'choose') {
    if (w.none) return { kind: 'doc', tab: 'Findings', talk: chat(id, say('Developer', 'I read all of it. Nothing is worth removing: every note matches what the code does now.'), 'Developer'), other: pane('Findings', 'None', '<p class="lead-line">Nothing to streamline.</p>', here ? `<div class="acts">${act(`finish:${id}`, 'Close it', 'btn go')}</div>` : '') };
    const rows = FINDS.map(([t, why, rec], i) => `<div class="item ${w.picked[i] ? '' : 'off'}"><div><b>${t}</b><p class="small">${why}${rec ? ' <b>Recommended.</b>' : ''}</p></div>${here ? act(`find:${i}`, w.picked[i] ? 'Do it' : 'Leave it', 'btn', `aria-pressed="${!!w.picked[i]}"`) : `<span class="small quiet">${w.picked[i] ? 'Chosen' : 'Left'}</span>`}</div>`).join('');
    return { kind: 'doc', tab: 'Findings', talk: chat(id, say('Developer', 'Yes, some. Three findings. The first two only remove words. The third removes code.'), 'Developer'), other: pane('Findings', `${n} chosen`, `<div class="items" style="margin-top:0">${rows}</div>`, here ? `<div class="acts">${n ? act(`next:${id}`, `Do ${n === 1 ? 'this one' : `these ${n}`}`, 'btn yes') : act(`finish:${id}`, 'Change nothing')}</div>` : '') };
  }
  const chosen = FINDS.filter((_, i) => w.picked[i]);
  if (k === 'build') return { kind: 'columns', talk: columns(id, past || w.built ? allDone(chosen) : { lined: chosen.slice(1).map(([t]) => ({ t, s: 'Waits its turn' })), building: chosen.slice(0, 1).map(([t]) => ({ t, s: 'Building', p: 35 })), review: [], merged: [] }) };
  const done = over(id);
  return { kind: 'doc', tab: 'The result', talk: chat(id, say('Lead', done ? 'Closed. The repo is as you left it here.' : 'Done. Have a look at what changed.'), 'Lead'), other: pane('The result', done ? 'Checked' : 'Waits for you', `<p class="lead-line">52 files fewer, 3,100 lines fewer.</p><h3>Done</h3>${list(chosen.map((f) => f[0]))}<h3>Still works</h3><p>All 214 tests pass, as before.</p>`, done || past ? '' : `<div class="acts">${act(`next:${id}`, 'It\'s right, finish', 'btn yes')}${act('noop:list', 'Show the files')}${act(`back:${id}:1`, 'Not right', 'btn plain')}</div>`) };
}
const BODY = { feature: featureStep, bug: bugStep, walk: walkStep, repo: repoStep };

// ---- The flow page: steps along the top, the step below ----
function flowPage(id) {
  const w = S.w[id], steps = stepsOf(id), flow = FLOWS[WORK[id].flow], see = Math.min(w.see, steps.length - 1), now = Math.min(w.at, steps.length - 1);
  const past = see < now, ahead = see > now;
  const bar = steps.map(([, name], i) => {
    const state = w.skipped[i] ? 'skip' : i < w.at ? 'done' : i === w.at ? (w.stuck || w.failed ? 'stuck' : 'now') : '';
    const words = { skip: 'skipped', done: 'done', now: 'where it is', stuck: 'blocked', '': 'not yet' }[state];
    return `<li class="${state} ${i === see ? 'shown' : ''}">${act(`see:${id}:${i}`, `<i aria-hidden="true"></i><span>${name}${w.skipped[i] ? ', skipped' : ''}<span class="unseen">, ${words}</span></span>`, '', `${i === see ? 'aria-current="step"' : ''} ${i > now ? 'aria-disabled="true"' : ''} title="${name}: ${words}"`)}</li>`;
  }).join('');
  const [k, name, about] = steps[see];
  const signs = (flow === FLOWS.feature && k === 'design') || (w.redesign && !w.signed && k === 'fix') || k === 'tickets';
  let note = `<div class="about-step ${flow === FLOWS.walk ? 'walking' : ''}"><span>${about}${signs ? ' It can\'t be skipped.' : ''}</span>${!signs && !over(id) && !past && !ahead && !(w.money && k === 'check') ? `<span class="end">${act(`skip:${id}:${see}`, 'Skip this step', 'link')}</span>` : ''}</div>`;
  if (w.skipped[see]) note = `<div class="about-step looking"><span><b>You skipped ${name}</b> on 31 Dec. It's noted.</span><span class="end">${act(`reopen:${id}:${see}`, 'Do it after all', 'link')}${act(`see:${id}:${now}`, over(id) ? 'Back to the end' : `Back to ${steps[now][1]}`, 'link')}</span></div>`;
  else if (past) note = `<div class="about-step looking"><span><b>Looking back at ${name}.</b> ${over(id) ? 'This is finished.' : `Work goes on at ${steps[now][1]}.`}</span><span class="end">${act(`reopen:${id}:${see}`, 'Go back to this step', 'link')}${act(`see:${id}:${now}`, over(id) ? 'Back to the end' : `Back to ${steps[now][1]}`, 'link')}</span></div>`;
  if (w.reopened !== undefined && see === w.at) note = `<div class="about-step looking"><span><b>Back at ${name}.</b> The steps after it are done again. What's built stays until then.</span><span class="end">${act(`unreopen:${id}`, 'Undo', 'link')}</span></div>` + note;
  if (w.turned && !w.back && see === w.at && k === 'design') note = '<div class="about-step looking"><span><b>Back at Design.</b> It was marked back end only, and it needs a screen change.</span></div>';
  const b = w.skipped[see] ? { kind: 'two', tab: 'Skipped', talk: chat(id, step(`You skipped ${name}`)), other: pane(name, 'Skipped', '<p class="quiet">This step wasn\'t done, so there\'s nothing to show.</p>') } : BODY[WORK[id].flow](id, k, past);
  const two = b.kind === 'two' || b.kind === 'doc';
  const tabs = two ? `<div class="tabs" role="group" aria-label="Show">${act('pane:talk', 'Talk', '', `aria-pressed="${S.pane === 'talk'}"`)}${act('pane:other', b.tab, '', `aria-pressed="${S.pane === 'other'}"`)}</div>` : '';
  const body = b.kind === 'columns' ? `<div class="body">${b.talk}</div>` : `<div class="body ${b.kind} ${two ? `on-${S.pane}` : ''} ${b.pulled ? 'pulled' : ''}">${b.talk}${b.other}</div>`;
  return `<header class="top">${act('list:', ICON.back, 'icon', 'aria-label="Back to chats"')}<h1>${esc(WORK[id].name)}</h1><span class="kind">${flow.name}, ${WORK[id].project} ${flow.later ? later : ''}</span>${flow === FLOWS.feature && w.at > 0 ? act(`see:${id}:0`, w.back ? 'Back end only' : 'Front end', 'link which', 'title="Why, and change it"') : ''}<span class="end">${over(id) ? '<span class="quiet">Finished</span>' : act(`hold:${id}`, w.held ? 'Continue' : 'Pause', 'link')}</span></header><ol class="steps" aria-label="Steps">${bar}</ol>${w.held ? '<div class="about-step looking"><span><b>Paused.</b> Nothing new starts until you continue.</span></div>' : ''}${note}${tabs}${body}`;
}

// ---- New work ----
const KINDS = [
  ['Shape', [['feature', 'New feature', 'Talk it through, approve a design, then it\'s built.']]],
  ['Improve', [['walk', 'App walkthrough', 'Point at what\'s wrong with your app, and pick what to change.'], ['repo', 'Repo review', 'Find old history the repo doesn\'t need, and pick what goes.']]],
  ['Fix', [['bug', 'Quick bug fix', 'Find why, fix it, try it.']]],
  ['Steer', []],
];
function setup(flow) {
  const project = `<div class="field"><label for="project">Project</label><select id="project" data-draft="project"><option value="">Choose a project</option>${PROJECTS.map((p) => `<option${S.drafts.project === p ? ' selected' : ''}>${p}</option>`).join('')}</select></div>`;
  const about = (label, hint) => `<div class="field"><label for="what">${label}</label><div class="box"><textarea id="what" rows="2" data-draft="what" placeholder="${hint}">${esc(S.drafts.what || '')}</textarea></div></div>`;
  const radio = (v, words, more) => `<label><input type="radio" name="mode" value="${v}"${S.mode === v ? ' checked' : ''}><span>${words}<small>${more}</small></span></label>`;
  const fields = { feature: about('What should people be able to do?', 'One line is enough. The lead asks the rest.'), bug: about('What goes wrong?', 'What you did, and what you saw') + `<fieldset><legend>When it's fixed</legend>${radio('prove', 'Prove it to me', 'You see what was wrong, and try the fix before it merges.')}${radio('merge', 'Merge it', 'It merges once review and tests pass.')}</fieldset>`, walk: about('Which part? (optional)', 'Cooking, from the list to the last step') + `<p class="small quiet">This computer has no Docker, so you'll tap screenshots of the app. ${later} With Docker: tap the running app.</p>`, repo: '<p class="small quiet">Only looking to begin with. Nothing changes until you choose.</p>' }[flow];
  const steps = FLOWS[flow].steps.map((s) => s[1]).join(', ').replace('Design', 'Design (or a worked example, if it\'s back end only)');
  return `<form class="setup" data-box="setup">${project}${fields}<p class="small quiet">Steps: ${steps}.</p>${S.missing ? `<p class="missing" role="alert">${S.missing}</p>` : ''}<div class="acts"><button class="btn go">Start</button></div></form>`;
}
function newPage() {
  const rows = KINDS.map(([kind, items]) => `<section class="kindrow"><h2>${kind}</h2><div>${items.length ? items.map(([key, name, what]) => `${act(`choose:${key}`, `<b>${name}${FLOWS[key].later ? ` ${later}` : ''}</b><span>${what}</span>`, 'pick', `aria-expanded="${S.pick === key}"`)}${S.pick === key ? setup(key) : ''}`).join('') : '<p class="nothing">No flow here yet. Say it in your own words below.</p>'}</div></section>`).join('');
  const sug = S.say ? `<div class="talk" style="margin-bottom:12px">${me(S.say.text)}${say('Lead', `This sounds like a <b>${FLOWS[S.say.flow].name.toLowerCase()}</b>: ${FLOWS[S.say.flow].steps.map((s) => s[1].toLowerCase()).join(', ')}.`)}<div class="acts">${act('take:', 'Start it that way', 'btn go')}${act('unsay:', 'Just talk about it')}</div></div>` : '';
  return `<header class="top">${act('list:', ICON.back, 'icon', 'aria-label="Back to chats"')}<span class="kind">New</span></header><div class="new" data-keep="new"><div><h1>What do you want done?</h1>${rows}<div class="free">${sug}${S.chatted ? `<div class="talk" style="margin-bottom:12px">${me(S.chatted)}${say('Lead', 'All right, we\'ll just talk. Nothing gets built from this unless you say.')}</div>` : ''}<label for="box-new">Or say it in your own words</label><form class="box" data-box="new"><textarea id="box-new" rows="1" data-draft="new" placeholder="the app loses my timer when i go to the next step">${esc(S.drafts.new || '')}</textarea><div class="foot"><span class="to">Lead</span><button class="send" aria-label="Send">${ICON.send}</button></div></form></div><p class="fine">Whatever you choose, anything touching data, money or sign-in still asks you first.</p></div></div>`;
}

// ---- The list on the left, or the Chats screen on a phone ----
function side() {
  const row = (id) => { const st = stateOf(id), w = S.w[id]; return `<li>${act(`open:${id}`, `${mark(st === 'done' ? 'done' : st)}<span class="nm">${esc(WORK[id].name)}</span><small>${over(id) ? 'done' : `${Math.min(w.at + 1, stepsOf(id).length)}/${stepsOf(id).length}`}</small>`, `row ${st === 'needs' || st === 'stuck' ? 'wants' : ''}`, S.view === id ? 'aria-current="page"' : '')}</li>`; };
  return `<nav class="side" aria-label="All work" data-keep="side"><h1>Chats</h1>${act('open:new', `${ICON.plus}<span class="nm">New</span>`, 'row wide', S.view === 'new' ? 'aria-current="page"' : '')}${PROJECTS.map((p) => { const mine = S.made.filter((id) => WORK[id].project === p); return mine.length ? `<h2>${p}</h2><ul>${mine.map(row).join('')}</ul>` : ''; }).join('')}</nav>`;
}

// ---- Drawing ----
let focusNext = '';
function draw() {
  const app = document.getElementById('app'), active = document.activeElement;
  const had = active && active !== document.body ? (active.id ? `#${active.id}` : active.dataset.do ? `[data-do="${active.dataset.do}"]` : '') : '';
  const scrolls = {}; app.querySelectorAll('[data-keep]').forEach((el) => { scrolls[el.dataset.keep] = el.scrollTop; });
  Object.keys(WORK).forEach((id) => { WORK[id].project = S.w[id].project || HOME[id]; });
  app.innerHTML = `<div class="frame ${S.list ? 'list' : ''}">${side()}<main tabindex="-1">${S.view === 'new' ? newPage() : flowPage(S.view)}</main><nav class="tabbar" aria-label="Screens">${[['Now', 'now', 'noop:'], ['Chats', 'chats', 'list:'], ['Backlog', 'backlog', 'noop:'], ['More', 'more', 'noop:']].map(([n, i, d]) => act(d, `${ICON[i]}${n}`, '', n === 'Chats' ? 'aria-current="page"' : '')).join('')}</nav>${act('open:new', ICON.plus, 'fab', 'aria-label="New"')}</div>`;
  app.querySelectorAll('[data-keep]').forEach((el) => { if (scrolls[el.dataset.keep] !== undefined) el.scrollTop = scrolls[el.dataset.keep]; });
  if (focusNext || had) app.querySelector(focusNext || had)?.focus({ preventScroll: !focusNext });
  focusNext = ''; save();
}
const toEnd = () => { const el = document.querySelector('.chat .scroll'); if (el) el.scrollTop = el.scrollHeight; };

// ---- Things that happen ----
const W = (id) => S.w[id];
const note = (id, words) => W(id).said.push({ step: words });
/** On to the next step. A bug set to "merge it" has no check, except for data, money and sign-in. */
function move(id, to) {
  const w = W(id); w.at = to; w.see = to; delete w.reopened; delete w.sent; S.pane = 'other';
  if (WORK[id].flow === 'bug' && to === 3 && w.mode === 'merge' && !w.money) { w.skipped[3] = true; w.byMode = true; w.at = 4; w.see = 3; delete w.skipped[3]; }
  if (WORK[id].flow === 'feature' && keyAt(id, to) === 'buildable') {
    w.looked = false; delete w.day; delete w.clear;
    // Marked back end, then found to need a screen: the flow itself sends it back to design.
    setTimeout(() => { if (id === 'orders' && w.back) { w.back = false; w.turned = true; move(id, 1); } else w.looked = true; draw(); }, 3000);
  }
  if (id === 'gift' && keyAt(id, to) === 'build') { w.stuck = true; delete w.tried; }
}
function shoot(id) { const w = W(id); Object.assign(w, { taking: true, down: false, pins: [], spot: '' }); setTimeout(() => { w.taking = false; draw(); }, 2500); }
const ACTS = {
  open: (id) => { S.view = id; S.list = false; S.pane = id !== 'new' && ['needs', 'stuck'].includes(stateOf(id)) && keyAt(id, W(id).at) !== 'interview' ? 'other' : 'talk'; if (id === 'new') { S.pick = ''; S.say = null; S.chatted = ''; S.missing = false; } focusNext = 'main'; },
  list: () => { S.list = true; }, noop: () => {},
  pane: (p) => { S.pane = p; },
  // The mark. Changing it after the interview goes back to what has to be signed off.
  end: (id, key) => {
    const w = W(id);
    if (typeof key === 'string') { w.backs = { ...w.backs, [key]: !w.backs?.[key] }; return; }
    w.back = !w.back;
    if (w.at > 0) { w.skipped = {}; w.stuck = false; note(id, `You changed it to ${w.back ? 'back end only' : 'front end'}`); move(id, 1); }
  },
  redesign: (id) => { const w = W(id); w.redesign = !w.redesign; if (w.redesign && w.at > 1) move(id, 1); },
  sign: (id) => { W(id).signed = true; },
  day: (v) => { W('gift').day = v; note('gift', v === 'now' ? 'You chose to send it when bought' : 'You kept picking the day'); },
  choose: (k) => { S.pick = S.pick === k ? '' : k; S.missing = false; },
  see: (id, i) => { if (+i <= W(id).at) W(id).see = Math.min(+i, stepsOf(id).length - 1); },
  next: (id) => { const w = W(id); w.stuck = false; move(id, w.at + 1); },
  finish: (id) => { const w = W(id); w.at = stepsOf(id).length; w.see = stepsOf(id).length - 1; },
  back: (id, i) => { move(id, +i); W(id).check0 = W(id).check1 = W(id).check2 = undefined; if (WORK[id].flow === 'feature' && +i === 6) { W(id).stuck = false; note(id, 'What wasn\'t right is a new ticket here'); } },
  skip: (id, i) => { const w = W(id); w.skipped[+i] = true; note(id, `You skipped ${stepsOf(id)[+i][1]}, 31 Dec`); w.stuck = false; w.failed = false; move(id, +i + 1); },
  reopen: (id, i) => { const w = W(id), before = { at: w.at, skipped: { ...w.skipped }, said: w.said.length, byMode: w.byMode }; delete w.skipped[+i]; Object.keys(w.skipped).forEach((s) => { if (+s > +i) delete w.skipped[s]; }); delete w.byMode; w.stuck = false; note(id, `You went back to ${stepsOf(id)[+i][1]}`); move(id, +i); w.looked = true; w.reopened = before; S.pane = 'other'; },
  unreopen: (id) => { const w = W(id), b = w.reopened; w.at = b.at; w.skipped = b.skipped; w.byMode = b.byMode; w.said.length = b.said; w.see = Math.min(b.at, stepsOf(id).length - 1); delete w.reopened; },
  check: (id, i, v) => { W(id)[`check${i}`] = v; },
  retry: (id) => { const w = W(id); w.stuck = false; w.tried = true; setTimeout(() => { w.built = true; delete w.tried; note(id, 'All 5 are merged'); draw(); }, 3000); },
  again: (id) => { W(id).stuck = false; note(id, 'You answered. The builder carries on'); },
  aside: (id) => { W(id).stuck = false; W(id).tried = true; note(id, 'You set the email ticket aside'); },
  mode: (id) => { const w = W(id); w.mode = w.mode === 'prove' ? 'merge' : 'prove'; note(id, `You changed it to "${w.mode === 'prove' ? 'prove it to me' : 'merge it'}"`); },
  merge: (id) => { const w = W(id); w.at = 4; w.see = 3; },
  found: (id) => { W(id).failed = false; move(id, 1); },
  spot: (k) => { const w = W('cook'); w.spot = k; w.pulled = true; setTimeout(toEnd); },
  tap: (_, e) => {
    const w = W('cook'), el = e.target.closest('.picture'), box = el.getBoundingClientRect(), parts = [...el.querySelectorAll('[data-spot]')];
    let x = e.clientX, y = e.clientY, part = parts.find((p) => { const r = p.getBoundingClientRect(); return y >= r.top && y < r.bottom; });
    // From a keyboard there is no place, so each press marks the next thing down.
    if (!e.detail || !part) { part = parts[(parts.findIndex((p) => p.dataset.spot === w.spot) + 1) % parts.length]; const r = part.getBoundingClientRect(); x = r.left + r.width * 0.7; y = r.top + r.height / 2; }
    const spot = part.dataset.spot, pin = { scr: w.scr, spot, x: Math.round(((x - box.left) / box.width) * 100), y: Math.round(((y - box.top) / box.height) * 100) };
    const i = w.pins.findIndex((p) => p.scr === w.scr && p.spot === spot); if (i < 0) w.pins.push(pin); else w.pins[i] = pin;
    w.spot = spot; w.pulled = true; setTimeout(toEnd);
  },
  scr: (k) => { const w = W('cook'); w.scr = k; w.spot = ''; },
  shoot: (id) => shoot(id),
  opt: (key) => { const w = W('cook'); w.picked[key] = !w.picked[key]; },
  size: (id) => { W(id).size = W(id).size === 'phone' ? 'wide' : 'phone'; }, pull: (id) => { W(id).pulled = !W(id).pulled; },
  up: (id) => { W(id).down = false; if (W(id).way !== 'live') shoot(id); }, start: (id) => { W(id).started = !W(id).started; delete W(id).signed; },
  find: (i) => { const w = W('weight'); w.picked[i] = !w.picked[i]; },
  hold: (id) => { W(id).held = !W(id).held; },
  take: () => { const { flow, text } = S.say; S.say = null; begin(flow, flow === 'walk' ? 'recipe-box' : flow === 'bug' ? 'trail-notes' : flow === 'repo' ? 'tide-tables' : 'harbor-shop', text); },
  unsay: () => { S.chatted = S.say.text; S.say = null; },
};
/** Each made-up flow has one story. Starting it opens that story at its first step. */
function begin(flow, project, text) {
  const id = { feature: 'gift', bug: 'map', walk: 'cook', repo: 'weight' }[flow];
  S.w[id] = { ...fresh().w[id], project, at: 0, see: 0, mode: flow === 'bug' ? S.mode : undefined, picked: {} };
  if (flow === 'repo') S.w[id].picked = { 0: true, 1: true };
  if (flow === 'walk') { S.w[id].part = text; shoot(id); } else if (text) S.w[id].said.push({ me: text });
  if (!S.made.includes(id)) S.made.push(id);
  S.view = id; S.pick = ''; S.pane = 'talk'; S.drafts.what = ''; S.drafts.project = ''; S.drafts.new = ''; focusNext = 'main';
}
function send(box) {
  if (box === 'setup') {
    const needs = S.pick === 'feature' || S.pick === 'bug';
    if (!S.drafts.project) { S.missing = 'Choose a project.'; return; }
    if (needs && !(S.drafts.what || '').trim()) { S.missing = S.pick === 'bug' ? 'Say what goes wrong.' : 'Say what people should be able to do.'; return; }
    S.missing = false; begin(S.pick, S.drafts.project, (S.drafts.what || '').trim()); return;
  }
  const text = (S.drafts[box] || '').trim(); if (!text) return;
  S.drafts[box] = '';
  if (box === 'new') { const t = text.toLowerCase(); S.chatted = ''; S.say = { text, flow: /wrong|broken|bug|loses|crash|grey|fail/.test(t) ? 'bug' : /repo|old|bloat|clean/.test(t) ? 'repo' : /screen|clunky|feels|walk|look/.test(t) ? 'walk' : 'feature' }; return; }
  const w = W(box), who = WORK[box].flow === 'walk' ? 'Designer' : WORK[box].flow === 'feature' || keyAt(box, w.see) === 'check' ? 'Lead' : 'Developer';
  w.said.push({ me: text });
  if (box === 'gift' && keyAt('gift', w.see) === 'design' && w.see === w.at) { w.making = true; setTimeout(() => { w.making = false; w.ver = (w.ver || 1) + 1; draw(); }, 2500); return; }
  const interview = keyAt(box, w.see) === 'interview';
  if (interview) w.answers = (w.answers || 0) + 1;
  setTimeout(() => { w.said.push({ who, say: interview ? `Got it. It\'s in the list beside us, marked ${w.back ? 'back end only' : 'front end'}. Start the ${w.back ? 'example' : 'design'} when you\'re ready.` : 'I\'ll take that in. Nothing changes until you say so.' }); draw(); toEnd(); }, 900);
  setTimeout(toEnd);
}
document.addEventListener('click', (e) => { const el = e.target.closest('[data-do]'); if (!el) return; const [name, ...rest] = el.dataset.do.split(':'); ACTS[name]?.(...rest, e); draw(); });
document.addEventListener('input', (e) => { if (e.target.dataset.draft) { S.drafts[e.target.dataset.draft] = e.target.value; save(); } if (e.target.name === 'mode') { S.mode = e.target.value; save(); } });
document.addEventListener('submit', (e) => { e.preventDefault(); send(e.target.dataset.box); draw(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.target.matches('textarea') && !narrow()) { e.preventDefault(); e.target.closest('form')?.requestSubmit(); } });

// ---- The states, for the page around this one ----
const at = (id, i, more = {}) => () => { Object.assign(W(id), { at: i, see: Math.min(i, stepsOf(id).length - 1), ...more }); S.view = id; S.pane = i === 0 && WORK[id].flow === 'feature' ? 'talk' : 'other'; };
const CASES = {
  new: () => {}, 'new-bug': () => { S.pick = 'bug'; S.drafts.project = 'trail-notes'; S.drafts.what = 'the map is grey when i look at night'; }, 'new-say': () => { S.say = { text: 'the app loses my timer when i go to the next step', flow: 'bug' }; }, 'new-missing': () => { S.pick = 'feature'; S.missing = 'Choose a project.'; }, 'new-first': () => { S.made = []; },
  chats: () => { S.list = true; },
  backend: () => { at('orders', 0)(); S.pane = 'other'; }, example: at('orders', 1), turned: at('orders', 1, { back: false, turned: true }), changed: at('gift', 1, { back: true }), mapdesign: at('map', 1, { redesign: true }), walksign: at('cook', 2, { picked: { 'timer-1': true, 'next-1': true }, started: true }),
  interview: at('gift', 0), design: at('gift', 1), design2: at('gift', 1, { ver: 2 }), looking2: at('gift', 2), question: at('gift', 2, { looked: true }), clear: at('gift', 2, { looked: true, clear: true }), approval: at('gift', 3, { looked: true, day: 'keep', ver: 2 }), plan: at('gift', 4), review: at('gift', 5), build: at('gift', 6), stuck: at('gift', 6, { stuck: true }), check: at('gift', 7), done: at('gift', 8),
  back: at('gift', 6, { see: 3, looked: true, day: 'keep' }), skipped: at('gift', 6, { see: 2, skipped: { 2: true } }),
  investigate: at('map', 0), notfound: at('map', 0, { failed: true }), fix: at('map', 1), sentback: at('map', 1, { sent: true }), bugstuck: at('map', 1, { stuck: true }), bugreview: at('map', 2), prove: at('map', 3), merged: at('map', 4, { see: 3, mode: 'merge', byMode: true }), money: at('total', 3),
  walk: at('cook', 0), taking: at('cook', 0, { taking: true }), noshots: at('cook', 0, { down: true }), spot: at('cook', 0, { spot: 'timer', pins: [{ scr: 'step', spot: 'timer', x: 70, y: 66 }], picked: { 'timer-1': true }, pulled: false }), pulled: at('cook', 0, { spot: 'timer', pins: [{ scr: 'step', spot: 'timer', x: 70, y: 66 }], picked: { 'timer-1': true }, pulled: true }),
  pick: at('cook', 1, { picked: { 'timer-0': true, 'timer-1': true, 'next-1': true } }), nopick: at('cook', 1), tickets: at('cook', 2, { picked: { 'timer-1': true, 'next-1': true } }),
  live: at('cook', 0, { way: 'live' }), livespot: at('cook', 0, { way: 'live', spot: 'timer', picked: { 'timer-1': true } }), appdown: at('cook', 0, { way: 'live', down: true }),
  looking: at('weight', 0), findings: at('weight', 1), nothing: at('weight', 1, { none: true }), repobuild: at('weight', 2), repocheck: at('weight', 3),
};
addEventListener('message', (e) => {
  const d = e.data || {};
  if (d.mode) document.documentElement.dataset.mode = d.mode;
  if (d.look) { if (d.look === 'again') { localStorage.removeItem(KEEP); S = fresh(); } else if (CASES[d.look] && d.look !== S.case) { S = fresh(); S.case = d.look; CASES[d.look](); } draw(); if (d.look === 'pulled') toEnd(); }
});
let wasNarrow = narrow();
addEventListener('resize', () => { if (narrow() !== wasNarrow) { wasNarrow = narrow(); draw(); } });
draw();
