'use strict';
const KEEP = 'ae-335-v4';
const $ = (id) => document.getElementById(id);
const narrow = matchMedia('(max-width: 899px)');
function h(tag, props = {}, ...inside) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === false || v == null) continue;
    if (k.startsWith('on')) el[k] = v; else if (k === 'class') el.className = v; else if (k === 'value') el.value = v; else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...inside.flat(9).filter((one) => one !== false && one != null && one !== ''));
  return el;
}
const fresh = () => ({ look: 'now', done: {}, typed: {}, open: {}, ticks: {}, who: {} });
let S = fresh();
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEEP) || '{}') }; } catch { /* a private window: it forgets */ }
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };
let born = Date.now(); // a press within half a second of a screen's coming was meant for what was there before
const caseNow = () => CASES.find((c) => c[0] === S.look) || CASES[0];
const stateNow = () => caseNow()[5] || '';
const down = () => stateNow() === 'down';

function start(id) {
  const c = CASES.find((one) => one[0] === id) || CASES[0];
  S = { ...fresh(), look: c[0] };
  if (c[5] === 'done') S.done.merge = { said: 'You chose “Merge 3f9a1c2b”', at: Date.now() };
  if (c[5] === 'partly') S.done.run = { said: 'You chose “Yes”', at: Date.now() };
  keep();
  location.hash = c[3] === 'chat:trouble' ? '#chat/lead' : c[3] === 'chat:builder' ? '#chat/builder' : c[2].length === 1 && c[5] !== 'done' ? `#now/${c[2][0]}` : '#now';
  draw(true);
}

/* ---- all that a yes covers ---- */
const sec = (title, ...inside) => [h('h3', {}, title), ...inside];
const p = (words, cls) => h('p', { class: cls }, words);
const points = (list, cls = '') => h('ul', { class: `points ${cls}` }, list.map((one) => h('li', {}, one)));
const bullets = (list) => h('div', { class: 'prose' }, h('ul', {}, list.map((one) => h('li', {}, one))));
const fact = (mark, words, cls) => h('li', {}, h('i', { class: cls, 'aria-hidden': 'true' }, mark), h('span', {}, words));
const facts = (...rows) => h('ul', { class: 'facts' }, rows);
const fold = (key, head, ...inside) => h('details', { class: 'fold', open: S.open[key], ontoggle: (e) => { S.open[key] = e.target.open; keep(); } }, h('summary', {}, head), ...inside);
const code = (text) => h('code', {}, text);

function shot(one, small) {
  const field = (name) => h('label', {}, name, h('i'));
  const sum = [['Rope, 12 m', '18.00'], ['Cleat, 2', '14.50'], ['Lantern', '16.00'], ['Total', '48.50']].map(([a, b]) => h('p', {}, h('span', {}, a), h('span', {}, b)));
  return h('div', { class: one || small ? 'shot one' : 'shot', role: 'img', 'aria-label': 'The checkout page of the made-up shop' },
    h('div', { class: 'top' }, h('span', {}, 'Harbor Shop'), h('span', {}, 'Basket, 3')),
    h('div', { class: 'in' },
      h('div', {}, h('h4', {}, 'Where should it go?'), field('Email'), field('Name'), field('Street')),
      h('div', {}, h('h4', {}, 'Your order'), sum, field('Card number'), h('span', { class: 'pay' }, one === 'two' ? 'Go to payment' : 'Pay 48.50'))));
}

const TOOLS = ['Claude Code, sonnet, medium', 'Claude Code, opus, high', 'Codex, gpt-6.2-sol, medium'];
function who(id, missing) {
  const rows = [['builder', TOOLS[0]], ['first review', missing ? 'Gemini, pro, medium' : TOOLS[2]]];
  const chosen = (role, usual) => S.who[`${id}:${role}`] || usual;
  return [h('ul', { class: 'who' }, rows.map(([role, usual]) => {
    const now = chosen(role, usual), gone = now.startsWith('Gemini');
    return h('li', {}, h('b', {}, role[0].toUpperCase() + role.slice(1)),
      h('select', { 'aria-label': role, onchange: (e) => { S.who[`${id}:${role}`] = e.target.value; keep(); draw(); } },
        gone && h('option', { value: now, selected: true, disabled: true }, 'Gemini (not on this laptop)'), TOOLS.map((one) => h('option', { value: one, selected: one === now }, one))),
      gone && h('span', { class: 'bad' }, 'Gemini isn\'t on this laptop. Choose another.'));
  }))];
}
const reviewerGone = (id) => !S.who[`${id}:first review`];

const BODY = {
  work: (it, id) => [
    p(it.slip ? 'Ticket #418' : 'Ticket #412', 'muted'),
    sec('What you\'ll have', p(it.slip ? 'A slip to print for each order, with what goes in the parcel and where it goes.' : 'A guest gets a link in the order mail. It opens a page that says where the parcel is. No account and no password.')),
    sec('It\'s right when', bullets(it.slip ? ['Every line of the order is on the slip.', 'It fits on one sheet of A4.'] : ['The link shows one order and nothing else.', 'It stops working 90 days after delivery.', 'A wrong link says so, and shows nothing.'])),
    !it.slip && sec('Worth knowing', p('The carrier only tells where a parcel is twice a day.')),
    !it.slip && sec('Not in it', bullets(['Changing the address after ordering.'])),
    sec('Who does it', who(id, it.missing), p('The stages: build, review, fix, done.', 'muted'), p('One review, by an AI that didn\'t build it.', 'muted'), p('They may use the network.', 'muted')),
    sec('Where it goes', p('Built on a branch of its own. It\'s merged into main on GitHub by itself if all is fine. Otherwise you\'re asked.'), p('In the folder ~/Projects/harbor-shop.', 'muted')),
    sec('What gets a fresh copy ready', h('pre', {}, 'npm ci')),
    sec('What ae checks itself', h('pre', {}, 'npm run check'), p('After everything that\'s built or fixed.', 'muted')),
    it.slip && p('On this laptop, ae can\'t hold Codex inside its folder. It\'s told to stay there, but nothing stops it.'),
    it.slip && p('This project has no checks, so ae can\'t check the work itself. Only the reviewers look at it.', 'bad'),
  ],
  plan: () => [
    sec('Outcome', p('A guest can follow their order without writing to you.', 'outcome')),
    sec('Agreed', points(['By a link in the order mail, not an account.', 'The page says where the parcel is, and no more.'], 'agreed')),
    sec('4 tickets', h('ol', { class: 'points tickets' }, [
      ['A page for one order', 'new feature', 'Shows the parcel\'s place, from the carrier.'],
      ['The link in the order mail', 'new feature', 'One link for each order, hard to guess.'],
      ['Carrier asked twice a day', '#203, from the backlog', 'From the backlog, as written: ask the carrier at 09:00 and 15:00 about every parcel on its way.'],
      ['Old links stop working', '#207, from the backlog · costs money', 'From the backlog, as written: a link stops 90 days after delivery. The link service charges for each one kept.'],
    ].map(([title, note, text]) => h('li', {}, title, h('span', { class: 'muted note' }, ` · ${note}`), text ? h('span', { class: 'text' }, text) : null)))),
    p('About 3 hours.', 'muted'),
  ],
  design: (it, id) => [
    p('harbor-shop, ticket 397 · asked by the lead at 14:12', 'muted'),
    p(['Exactly this design, with what\'s said here: ', code('7c41e9'), '. If either changes, you\'re asked again.'], 'muted'),
    shot(), h('p', {}, h('button', { type: 'button', class: 'underlined', onclick: () => say('In ae, the design opens to try, on the whole screen.') }, 'Try it on the whole screen')),
    sec('Still loose: 1', facts(fact('?', [h('b', {}, 'Where the discount code goes. '), 'The lead\'s pick: under the total.'], 'bad')), p('Say nothing, and it goes by the lead\'s pick. To have it another way, write it below.', 'muted')),
    sec('Nobody checked', facts(fact('?', [h('b', {}, 'With a long street name. '), 'No agent has tried it.']))),
    sec('The design: everything on one page', p('Address on the left, payment on the right.'), facts(fact('+', 'Nobody has to press Next.'), fact('−', 'A lot to look at on a phone.'))),
    sec('From version 1', facts(fact('+', [h('b', {}, 'Changed: '), 'The total is on the pay button.']), fact('=', [h('b', {}, 'Stays: '), 'The order of the fields.']))),
    sec('What you\'ll have', p('Checkout on one page: address, order and card, then Pay.')),
    sec('It\'s right when', bullets(['It works with no account.', 'The total on the button is the total charged.'])),
    sec('Not in it', bullets(['Paying by phone.'])),
    sec('Who does it', who(id), p('One review, by an AI that didn\'t build it. They may use the network.', 'muted')),
    sec('Where it goes', p('Built on a branch of its own, for main on GitHub.')),
    sec('What ae checks itself', h('pre', {}, 'npm run check')),
    p('Once it\'s built it\'s merged by itself if all is fine. Then ae tells you what to look at.', 'muted'),
  ],
  pick: () => [
    p('Both are drawn and can be tried. The lead builds nothing until you choose.'),
    h('div', { class: 'shots' },
      h('figure', {}, h('figcaption', {}, h('b', {}, 'A. '), 'The card form on the page'), shot(false, true)),
      h('figure', {}, h('figcaption', {}, h('b', {}, 'B. '), 'A step of its own'), shot('two', true))),
    h('p', {}, h('button', { type: 'button', class: 'underlined', onclick: () => say('In ae, both designs open to try.') }, 'Try them')),
    p([h('b', {}, 'Recommended: A'), ', as there\'s one press less before paying.']),
  ],
  merge: (it) => [
    h('pre', {}, '3f9a1c2b7d10  into  main'),
    sec('New since you were last asked', p('Something else went into main after your yes, and ae brought it in. There was no conflict, and none of the work itself is different.')),
    sec('The finished screen', p('ae\'s picture: 1280×800 of /checkout, for the reviewer', 'muted'), shot(), h('p', {}, h('button', { type: 'button', class: 'underlined', onclick: () => say('In ae, the finished screen runs here, shut off, with made-up data.') }, 'Try it'))),
    sec('An agent looked at it on a screen', p('You don\'t have to look first. ae took pictures there. If you want to look too:', 'muted'), bullets(['The order of the fields on a phone.', 'The total on the Pay button.'])),
    it.drawn && sec('Different from what you chose', facts(fact('-', [h('b', {}, 'The total. '), 'It stands under the list, not on the button. Says the first reviewer. ', h('button', { type: 'button', class: 'underlined', onclick: () => { S.open.compare = !S.open.compare; keep(); draw(); } }, S.open.compare ? 'Hide' : 'Show it')])), S.open.compare && h('div', { class: 'shots' }, h('figure', {}, h('figcaption', {}, h('b', {}, 'As it was built')), shot(false, true)), h('figure', {}, h('figcaption', {}, h('b', {}, 'What you chose: version 2')), shot(false, true)))),
    sec('What changes', p('Checkout is one page: address, order and card, then Pay. Guests aren\'t asked for an account.'), p('As you approved it.', 'muted'),
      fold('mfiles', '14 files, +412 −188', h('pre', { class: 'diff' }, [['', 'src/checkout/page.tsx'], ['cut', '- <Steps current={step} />'], ['add', '+ <OnePage basket={basket} />'], ['add', '+ <PayButton total={basket.total} />'], ['', 'src/checkout/fields.tsx'], ['add', '+ <Field name="email" autoComplete="email" />'], ['', '12 more files']].map(([c, t]) => h('span', { class: c }, t))))),
    sec('Nobody checked', facts(fact('?', [h('b', {}, 'With a real card. '), 'The checks use a made-up bank.'], 'bad'), fact('?', [h('b', {}, 'Very long names. '), 'Says the builder.'], 'bad'))),
    sec('What the agents say they looked at on a screen', facts(fact('-', [h('b', {}, 'the first reviewer: '), 'Paid once with a made-up card, on a laptop and a phone.']))),
    sec('ae checked, for 3f9a1c2b', facts(fact('✓', [code('npm run check'), ', 318 passed in 52s']), fact('✓', 'It goes into main without conflicts'), fact('✓', 'Only main came in since the last review'))),
    sec('The review found 2 things', fold('mfound', '2 fixed. Show each', facts(fact('✓', 'A label was missing on the card number. Fixed.'), fact('✓', 'The fields were in the wrong order on a phone. Fixed.')))),
    p('Codex was out of usage, so Claude reviewed it.', 'muted'),
    p('A yes is for 3f9a1c2b only. If it changes, you\'re asked again.', 'muted'),
  ],
  unfit: () => [
    facts(fact('!', [h('b', {}, '.env.local. '), 'By its name, this file may hold a secret. It was deleted again, but the earlier commits of this work still have it.'], 'bad')),
    h('pre', {}, '9b20d4e81a55  into  main'),
    p([h('b', {}, 'It no longer fits main: it clashed in src/mail/order.ts.')]),
    sec('What changes', p('A guest gets a link in the order mail, and sees where the parcel is.'), p('As you approved it.', 'muted'), fold('ufiles', '6 files, +140 −22', h('pre', { class: 'diff' }, h('span', { class: 'add' }, '+ src/orders/track.tsx'), h('span', {}, '5 more files')))),
    sec('Nobody checked', facts(fact('?', [h('b', {}, 'The last changes. '), 'No reviewer has read what came after 7a11c09.'], 'bad'), fact('?', [h('b', {}, 'How it looks. '), 'No agent has seen this. Look first at what it was to change.'], 'bad'))),
    sec('ae checked, for 9b20d4e8', facts(fact('✓', [code('npm run check'), ', 302 passed in 49s']), fact('!', 'It can\'t go in as it is', 'bad'))),
    p('A yes is for 9b20d4e8 only. If it changes, you\'re asked again.', 'muted'),
  ],
  unread: () => [
    h('pre', {}, 'c44e0a9d1f22  into  main'),
    sec('What changes', p('A signed-in customer can keep an address and pick it next time.'), p('As you approved it.', 'muted'), fold('nfiles', '5 files, +96 −4', h('pre', { class: 'diff' }, h('span', { class: 'add' }, '+ src/account/address.tsx'), h('span', {}, '4 more files')))),
    sec('Nobody checked', facts(fact('?', [h('b', {}, 'The last changes. '), 'No reviewer has read what came after 51be7a0.'], 'bad'))),
    sec('ae checked, for c44e0a9d', facts(fact('✓', [code('npm run check'), ', 311 passed in 50s']), fact('✓', 'It goes into main without conflicts'))),
    sec('The review found 1 thing', p('1 fixed.')),
    p('A yes is for c44e0a9d only. If it changes, you\'re asked again.', 'muted'),
  ],
  checks: () => [
    p('It\'s for what\'s proposed from now on. Work that has begun keeps what you approved.'),
    sec('How it\'s done here', p('Gets a fresh copy ready:', 'muted'), h('pre', {}, 'npm ci'), p('Checks it:', 'muted'), h('pre', {}, 'npm run check && npm run e2e'), facts(fact('-', [h('b', {}, 'It goes to GitHub. '), 'ae pushes each piece of work as you, and opens a pull request for main.']))),
    p('After a yes, ae tries this once in a folder of its own. Nothing new is begun before it has passed.'),
    p('Or tell the lead what should be different.', 'muted'),
  ],
  switch: () => [
    p('Agents then build here what you approve, a few at once over all your projects. It\'s merged by itself once its reviews are done, nothing that must be fixed is open and the checks pass. Otherwise you\'re asked.'),
    sec('How it\'s done here', p('Gets a fresh copy ready:', 'muted'), h('pre', {}, 'uv sync'), p('Checks it:', 'muted'), h('pre', {}, 'uv run pytest'),
      facts(fact('?', [h('b', {}, 'The checks leave something out. '), 'The tests that ask the real weather service.'], 'bad'), fact('-', [h('b', {}, 'It goes to GitHub. '), 'ae pushes each piece of work as you, and opens a pull request for main.']))),
    sec('What holds an agent, and what doesn\'t', facts(fact('-', 'Each can only change files in a folder of its own. It can\'t use your sign-ins or your keychain.'), fact('!', 'It can read most other files on this laptop. What it reads goes to the company of its AI tool.', 'bad'), fact('?', [h('b', {}, 'Nobody has finished an independent check of this. '), 'If there\'s something sensitive in this project or on this laptop, that\'s yours to weigh.'], 'bad'))),
    sec('In this project now', facts(fact('-', 'Your .env file never gets into an agent\'s folder. So what needs it can\'t run there.'), fact('!', [h('b', {}, 'A lead may still be open in a terminal. '), 'This page can\'t see what it does, and both could change the same thing.'], 'bad'))),
    p('After a yes, ae tries this once in a folder of its own. Nothing new is begun before it has passed. Work that had begun here goes on at once, as you approved it. If you had said yes to a merge, that happens too.'),
    p('It\'s for this project only, and you can switch it off again. Or tell the lead what should be different.', 'muted'),
  ],
};

/* ---- answering ---- */
let said = '';
function say(words) { said = words; $('tell').textContent = words; draw(); }
function answer(id, words) {
  if (down() || Date.now() - born < 500) return;
  if (stateNow() === 'moved' && id === 'merge' && words.startsWith('You chose “Merge')) S.done[id] = { moved: true, at: Date.now() };
  else S.done[id] = { said: words, at: Date.now() };
  keep();
  setTimeout(draw, 8100);
  const at = route();
  // On Now, what comes after it in the list is opened. One that wasn't taken stays, to say so.
  if (at.view === 'now' && at.item === id && !S.done[id].moved) {
    const order = [...$('main').querySelectorAll('a[data-ask]')].map((a) => a.dataset.ask), i = order.indexOf(id);
    const next = [...order.slice(i + 1), ...order.slice(0, i)].find((one) => !S.done[one]);
    location.replace(next ? `#now/${next}` : '#now');
  } else draw(true);
}

/** What was last said here, while it can still be taken back. */
function receipt() {
  const [id, d] = Object.entries(S.done).filter(([one]) => fresh8(one)).sort((a, b) => b[1].at - a[1].at)[0] || [];
  if (!id) return h('p', { class: 'receipt', role: 'status' });
  if (d.moved) return h('p', { class: 'receipt', role: 'status' }, h('span', { class: 'bad' }, `Not taken, main moved: ${LINE[id][0]}`));
  const words = d.said.replace(/^You (chose|wrote) /, '').replace(/[“”]/g, '');
  const undo = () => { delete S.done[id]; keep(); if (route().view === 'now') location.hash = `#now/${id}`; draw(true); };
  return h('p', { class: 'receipt', role: 'status' }, h('span', {}, h('b', {}, words), ` · ${LINE[id][0]}: ${LINE[id][1]}`), h('button', { type: 'button', class: 'underlined', 'data-undo': true, onclick: undo }, 'Undo'));
}
function line(id, short) {
  const d = S.done[id], it = ITEMS[id];
  if (d.moved) return h('p', { class: 'answered bad', role: 'status' }, 'Your answer wasn\'t taken: main moved, so it\'s another commit now. You\'ll be asked about the new one.');
  // On Now it goes by the short name of its line.
  return h('p', { class: 'answered', role: 'status' }, `${d.said}: ${short ? LINE[id][0] : it.title} `,
    Date.now() - d.at < 8000 || stateNow() === 'done' || stateNow() === 'partly'
      ? [h('button', { type: 'button', class: 'underlined', onclick: () => { delete S.done[id]; keep(); draw(true); } }, 'Undo'), ' Nothing is done with it yet.']
      : 'ae has it now.');
}

/** The answers, their words of your own, and the way to talk it over. */
function buttons(id, where) {
  const it = ITEMS[id], sending = stateNow() === 'working' && id === 'merge', off = down() || sending;
  const gone = it.missing && reviewerGone(id);
  const unsent = it.what === 'design' && S.typed[`box:${it.chat}`]?.trim();
  const press = (label, cls, run, disabled) => h('button', { type: 'button', class: `btn ${cls}`, disabled: disabled || off, onclick: run }, label);
  const toggle = (key) => () => { S.open[key] = !S.open[key]; keep(); draw(); if (S.open[key]) document.querySelector(`[data-own="${key}"]`)?.focus(); };
  const box = (key, [, label, go]) => S.open[key] && h('div', { class: 'own' },
    h('label', { for: key }, label),
    h('textarea', { id: key, 'data-own': key, value: S.typed[key] || '', oninput: (e) => { S.typed[key] = e.target.value; keep(); e.target.nextSibling.disabled = !e.target.value.trim(); } }),
    h('button', { type: 'button', class: 'btn', disabled: off || !S.typed[key]?.trim(), onclick: () => answer(id, `You wrote “${S.typed[key].trim()}”`) }, go));
  let list;
  if (it.many) {
    const on = S.ticks[id] || it.ticks.map((one) => one[2]), n = on.filter(Boolean).length;
    list = [press(!n ? 'Nothing is ticked' : n === 1 ? 'Choose this one' : `Choose these ${n}`, 'yes', () => answer(id, `You chose ${it.ticks.filter((_, i) => on[i]).map((one) => `“${one[0]}”`).join(' and ')}`), !n), press('None of them', '', () => answer(id, 'You chose “None of them”'))];
  } else {
    list = it.answers.map(([label, cls]) => {
      const changes = it.change && label === it.change[0];
      const yes = cls === 'yes';
      return press(gone && yes ? 'Choose who reviews first' : label, yes ? 'yes' : '', changes ? toggle(`${id}:change`) : () => answer(id, `You chose “${label}”`), yes && (gone || unsent));
    });
  }
  const own = it.own && !gone && h('button', { type: 'button', class: 'btn', disabled: off, 'aria-expanded': String(Boolean(S.open[`${id}:own`])), onclick: toggle(`${id}:own`) }, it.own[0]);
  return [
    unsent && h('p', {}, 'What you wrote in the message box isn\'t in it yet. Send it or clear it first.'),
    sending && h('p', { class: 'muted', role: 'status' }, 'Sending your answer…'),
    it.write && h('div', { class: 'own' }, h('label', { for: `${id}:write` }, it.write[0]), h('textarea', { id: `${id}:write`, 'data-own': `${id}:write`, value: S.typed[`${id}:write`] || '', oninput: (e) => { S.typed[`${id}:write`] = e.target.value; keep(); e.target.nextSibling.disabled = !e.target.value.trim(); } }), h('button', { type: 'button', class: 'btn', disabled: off || !S.typed[`${id}:write`]?.trim(), onclick: () => answer(id, `You wrote “${S.typed[`${id}:write`].trim()}”`) }, it.write[1])),
    h('div', { class: 'do' }, list, own, where !== 'chat' && h('a', { class: 'btn quiet', href: `#chat/${it.chat}/${id}/talk` }, 'Talk about it')),
    it.own && box(`${id}:own`, it.own), it.change && box(`${id}:change`, it.change),
  ];
}

/** What each answer does, where it says something that isn't plain from its words. */
const effects = (it) => (it.answers || []).filter((one) => one[2]).map(([label, , detail]) => p(`${label}: ${detail}`, 'muted'));

/** The whole question, with all that a yes covers. `apart`: its answers are pinned elsewhere. */
function full(id, where, apart) {
  const it = ITEMS[id];
  return h('div', { class: 'asked whole', 'data-ask': id, role: 'group', 'aria-label': it.title },
    h('div', { class: 'nw' },
      h('h3', {}, it.title),
      it.pre && !it.text && h('pre', {}, it.pre),
      it.pre && it.text && h('pre', {}, it.pre),
      it.change && !it.what && h('pre', { class: 'diff' }, it.change.map((t) => h('span', { class: t[0] === '+' ? 'add' : t[0] === '-' ? 'cut' : '' }, t))),
      (it.text || []).map((t) => (t.startsWith('Recommended') ? p(h('b', {}, t)) : p(t))),
      it.bad && p(h('b', {}, it.bad)),
      it.many && [p(it.why, 'muted'), h('div', { class: 'picks' }, it.ticks.map(([label, detail], i) => {
        const on = S.ticks[id] || it.ticks.map((one) => one[2]);
        return h('label', { class: 'tick' }, h('input', { type: 'checkbox', checked: on[i], disabled: down(), onchange: () => { const next = [...on]; next[i] = !next[i]; S.ticks[id] = next; keep(); draw(); } }), h('span', {}, label, detail && h('small', {}, detail)));
      }))],
      it.what && h('div', { class: 'covered' }, BODY[it.what](it, id)),
      it.small && p(it.small, 'muted'),
      !apart && effects(it)),
    !apart && buttons(id, where));
}

/** What's pinned under it: what each answer does, the commit and what nobody checked, then the answers. */
const UNCHECKED = { merge: ['3f9a1c2b', 'with a real card, or very long names'], drawn: ['3f9a1c2b', 'with a real card, or very long names'], unread: ['c44e0a9d', 'the last changes'], unfit: ['9b20d4e8', 'the last changes, or how it looks'], design: ['7c41e9', 'with a long street name'] };
function foot(id, where) {
  const it = ITEMS[id], [commit, unchecked] = UNCHECKED[id] || [];
  return h('div', { class: 'foot asked whole', 'data-ask': id },
    commit && h('p', { class: 'covers' }, h('code', {}, commit), h('span', { class: 'bad' }, ` · Nobody checked ${unchecked}.`)),
    effects(it), buttons(id, where));
}

/** A long one, shut: what it is, and the way to all of it. Its yes is only there. */
function brief(id) {
  const it = ITEMS[id];
  const size = { unread: 'Nobody reviewed the last changes. Checks passed.', checks: 'The checks would also run the browser tests.', merge: '14 files. 1 review, 2 fixed. Checks passed.', unfit: 'It clashes with main, and a file in it may hold a secret.', work: 'What you\'ll have, when it\'s right, and who does it.', missing: 'An AI tool that would review it isn\'t on this laptop.', plan: '4 tickets, about 3 hours.', design: '1 point still loose. The design to try is with it.', pick: 'Two designs to try, A and B.', switch: 'What agents could then do here, and what holds them.' }[it.what === 'work' && it.missing ? 'missing' : it.what];
  const open = () => { location.hash = `#chat/${it.chat}/${id}`; };
  return h('div', { class: 'asked', 'data-ask': id, role: 'group', 'aria-label': it.title },
    h('div', { class: 'nw' }, h('h3', {}, h('span', { class: 'needsdot', role: 'img', 'aria-label': 'waits for you' }), it.title), p(size)),
    h('div', { class: 'do' },
      h('button', { type: 'button', class: 'btn', onclick: open }, 'Read and answer'),
      h('a', { class: 'btn quiet', href: `#chat/${it.chat}/${id}/talk` }, 'Talk about it')));
}

/** A question as it stands on Now or under a talk. */
function card(id, where) {
  const it = ITEMS[id];
  if (S.done[id]) return line(id);
  if (it.long) return brief(id);
  const el = full(id, where);
  if (!it.long) el.className = 'asked whole';
  return el;
}

/* ---- the screens ---- */
const waits = () => caseNow()[2];
const open = () => waits().filter((id) => !S.done[id]);

function side() {
  const n = open().length, dot = (yes) => yes && h('span', { class: 'dot', role: 'img', 'aria-label': 'waits for you' });
  const quiet = route().view === 'now';
  const row = (href, name, tail, needs, on) => h('li', {}, h('a', { class: `row${needs && !quiet ? ' needs' : ''}${on ? ' on' : ''}`, href }, dot(needs && !quiet), h('span', { class: 'nn' }, name), tail && (!quiet || name === 'Now') && h('span', { class: 'tail' }, tail)));
  const at = route(), shop = open().filter((id) => !ITEMS[id].tide).length, tide = open().filter((id) => ITEMS[id].tide).length;
  return [
    h('h1', { class: 'first' }, 'Chats'),
    h('ul', { class: 'top' }, row('#now', 'Now', quiet && open().length ? String(open().length) : '', false, at.view === 'now')),
    h('section', {}, h('h3', {}, h('span', { class: 'pname' }, P.shop)), h('ul', {},
      row('#chat/lead', 'Buy without an account', '8/14', shop > 0, at.view === 'chat' && at.chat === 'lead'),
      row('#chat/builder', 'Checkout on one page', '', false, at.view === 'chat' && at.chat === 'builder'),
      row('#chat/lead', 'Winter sale prices', 'planning'), row('#chat/lead', 'Late orders', '1/3'))),
    h('section', {}, h('h3', {}, h('span', { class: 'pname' }, P.tide)), h('ul', {}, row('#chat/lead', 'Tides a week ahead', '3/5', tide > 0))),
  ];
}

/** What a line says of each thing: what it is, and what it needs. */
const LINE = {
  run: ['Late orders', 'May the lead run a command?'], always: ['Late orders', 'May the lead run the tests?'], edit: ['Late orders', 'May the lead write a file?'], folder: ['Winter sale prices', 'May the lead read a folder?'],
  files: ['Save an address', 'Merged. Keep its folder?'], many: ['Winter sale prices', 'Which pages get the new header?'], keep: ['Buy without an account', 'Change what you decided?'], words: ['Buy without an account', 'Keep the basket at sign out?'], free: ['Winter sale prices', 'What should the sale be called?'],
  plan: ['Follow an order', 'A plan to agree, 4 tickets'], work: ['Track an order by link', 'Start this work?'], missing: ['Print a packing slip', 'Start it? An AI tool is missing'], design: ['Checkout on one page', 'Build this design?'], pick: ['Paying', 'Choose between 2 designs'],
  merge: ['Checkout on one page', 'Merge it?'], drawn: ['Checkout on one page', 'Merge it? It differs from the design'], unread: ['Save an address', 'Merge it? Not all was reviewed'], unfit: ['Track an order by link', 'It can\'t be merged as it is'],
  switch: ['Tides a week ahead', 'Switch building on?'], checks: ['Project checks', 'Check work this way from now on?'], tried: ['Project checks', 'The checks failed. Try again?'], stuck: ['Pay with a phone', 'Stuck: the checks failed 3 times'], signed: ['Order mail', 'Stuck: Codex is signed out'],
};
const fresh8 = (id) => S.done[id] && (Date.now() - S.done[id].at < 8000 || stateNow() === 'done' || stateNow() === 'partly');

/* The whole of Now is one list: each project once, a row for each of its streams, and each thing in it once. */
const PROJECTS = [
  { name: P.shop, streams: [
    { name: 'Buy without an account', done: 8, total: 14, flight: ['Checkout on one page', 'Fix'], next: ['Keep the basket for a week', 'Send the receipt again', 'Guest order mail', 'Pay with a bank card'], was: ['Postcode check', 'Remember the basket'] },
    { name: 'Late orders', done: 1, total: 3, flight: ['Mail when an order is late', 'Build'], next: ['List late orders for staff'], was: ['When is an order late'] },
    { name: 'Winter sale prices', done: 0, total: 4, next: ['Sale header', 'Old price struck through'], was: [] },
    { name: 'Follow an order', done: 0, total: 4, next: ['A link in the order mail', 'A page for one order'], was: [] },
  ], fixes: ['Footer link goes nowhere', 'Basket total rounds wrong'] },
  { name: P.tide, streams: [{ name: 'Tides a week ahead', done: 3, total: 5, next: ['Pick a harbor', 'Print a week'], was: ['Read the tide table', 'Show seven days', 'Mark high water'] }], fixes: [] },
];
/** The stream each thing is in. New work and the project's checks are in none, and sit under the project. */
const IN = { run: 'Late orders', always: 'Late orders', edit: 'Late orders', folder: 'Winter sale prices', files: 'Buy without an account', many: 'Winter sale prices', keep: 'Buy without an account', words: 'Buy without an account', free: 'Winter sale prices', plan: 'Follow an order', design: 'Buy without an account', pick: 'Buy without an account', merge: 'Buy without an account', drawn: 'Buy without an account', unread: 'Buy without an account', unfit: 'Follow an order', switch: 'Tides a week ahead', stuck: 'Buy without an account', signed: 'Follow an order' };
const STUCK = ['stuck', 'signed'];
const SINCE = [['Buy without an account', ['Postcode check', 'Remember the basket']], ['Small fixes', ['Typo on the receipt']]];
const toggle = (key) => () => { S.open[key] = !S.open[key]; keep(); draw(); };
const elsewhere = (what) => () => say(`${what} isn't part of this drawing.`);

const mark = (id) => (STUCK.includes(id) ? h('span', { class: 'nm bang', role: 'img', 'aria-label': 'stuck' }, '!') : h('span', { class: 'nm' }, h('span', { class: 'needsdot', role: 'img', 'aria-label': 'waits for you' })));
const none = () => h('span', { class: 'nm' });
const thin = (done, total) => h('span', { class: 'thin', 'aria-hidden': 'true' }, h('i', {}));
/** The small bar and count at a row's right. Pressed, it shows what's done and lined up there, and Pause. */
function count(key, label, done, total) {
  const el = h('button', { type: 'button', class: 'more', 'aria-expanded': String(Boolean(S.open[key])), 'aria-label': `${label}: ${total ? `${done} of ${total} done` : 'lined up'}`, onclick: toggle(key) },
    total ? thin(done, total) : h('span', { class: 'thin none' }), h('span', { class: 'n' }, total ? `${done}/${total}` : ''), h('span', { class: 'turn', 'aria-hidden': 'true' }, S.open[key] ? '⌄' : '›'));
  if (total) el.querySelector('i').style.width = `${(done / total) * 100}%`;
  return el;
}
const gap = () => h('span', { class: 'more nogap', 'aria-hidden': 'true' });

/** A row for one thing that waits: its name, unless the row above has just said it, and what it needs. */
function waitRow(id, at, { stream, tail, under } = {}) {
  const [name, need] = LINE[id];
  if (S.done[id] && !S.done[id].moved) return null;
  const same = name === stream, draft = ['own', 'change', 'write'].some((k) => S.typed[`${id}:${k}`]?.trim());
  return h('li', { class: `nr waits${under ? ' sub' : ''}${under && same ? ' lone' : ''}` }, h('a', { class: `nl${at.item === id ? ' on' : ''}`, href: `#now/${id}`, 'aria-current': at.item === id && 'true', 'data-ask': id },
    mark(id), !(under && same) && h('b', { class: 'nn' }, name), h('span', { class: 'nw' }, need, draft && h('span', { class: 'draft' }, ' · draft'))), tail || gap());
}
const flightRow = (name, step) => h('li', { class: 'nr sub making' }, h('a', { class: 'nl', href: '#chat/builder' }, none(), h('span', { class: 'nn' }, name), h('span', { class: 'nw' }, step)), gap());

/** What a row's count opens. */
function inside(key, s) {
  if (!S.open[key]) return null;
  const paused = S.open[`paused:${key}`];
  return h('li', { class: 'inside' },
    s.next.length > 0 && [h('h3', {}, `${s.next.length} lined up`), h('ul', {}, s.next.map((one) => h('li', {}, one)))],
    s.was?.length > 0 && [h('h3', {}, 'Done'), h('ul', {}, s.was.map((one) => h('li', {}, h('a', { class: 'underlined', href: '#chat/builder' }, one))))],
    !down() && s.total && h('p', {}, h('button', { type: 'button', class: 'btn', onclick: toggle(`paused:${key}`) }, paused ? 'Continue' : 'Pause'),
      paused && s.flight && h('button', { type: 'button', class: 'btn', onclick: elsewhere('Stopping the step that runs') }, 'Stop now')));
}

function streamRows(s, ids, at) {
  const key = `in:${s.name}`, paused = S.open[`paused:${key}`];
  const mine = ids.filter((id) => IN[id] === s.name && (!S.done[id] || S.done[id].moved));
  // What has just been answered isn't shown as being built: that would read as if the answer was refused.
  const merging = ids.some((id) => LINE[id][0] === s.flight?.[0]);
  const flight = s.flight && !merging ? s.flight : null;
  // One wait that is the stream's own goes on its row. Anything else is indented under it.
  const own = mine.length === 1 && LINE[mine[0]][0] === s.name ? mine[0] : '';
  const tail = count(key, s.name, s.done, s.total);
  const what = paused ? (flight ? 'Pausing after this step' : 'Paused') : '';
  const top = own ? waitRow(own, at, { tail })
    : h('li', { class: `nr${!mine.length && flight ? ' making' : ''}` }, h('a', { class: 'nl', href: '#chat/lead' }, none(), h('span', { class: 'nn' }, s.name),
      h('span', { class: 'nw' }, what || (!mine.length && flight ? `${flight[0]}: ${flight[1]}` : ''))), tail);
  return [top, inside(key, s), own ? [] : mine.map((id) => waitRow(id, at, { under: true, stream: s.name })), flight && (mine.length || own) ? flightRow(...flight) : null];
}

function group(project, ids, at) {
  const names = project.streams.map((s) => s.name);
  const loose = ids.filter((id) => (ITEMS[id].tide ? P.tide : P.shop) === project.name && !names.includes(IN[id]));
  const key = `in:fixes:${project.name}`;
  return h('section', { class: 'group' }, h('h2', {}, project.name), h('ul', { class: 'rowlist' },
    project.streams.map((s) => streamRows(s, ids, at)),
    loose.map((id) => waitRow(id, at)),
    project.fixes.length > 0 && [h('li', { class: 'nr' }, h('button', { type: 'button', class: 'nl', onclick: toggle(key) }, none(), h('span', { class: 'nn' }, 'Small fixes'), h('span', { class: 'nw' })), count(key, 'Small fixes', 0, 0)),
      inside(key, { next: project.fixes })]));
}

function now(at) {
  const n = open().length, ids = waits();
  return [
    down() && p('ae isn\'t running. This is how it was.', 'trouble'),
    said && p(said, 'muted'),
    h('header', { class: 'nowhead' }, h('h1', {}, n ? h('button', { type: 'button', class: 'jump', onclick: () => { location.hash = `#now/${open()[0]}`; } }, h('span', { class: 'needsdot', 'aria-hidden': 'true' }), `${n} ${n === 1 ? 'waits' : 'wait'} for you`) : 'Nothing waits for you'),
      receipt(),
      h('p', { class: 'asides' }, h('button', { type: 'button', 'aria-expanded': String(Boolean(S.open.since)), onclick: toggle('since') }, '3 done since you left'),
        h('button', { type: 'button', onclick: elsewhere('What was decided without you') }, '2 decided without you'))),
    S.open.since && h('div', { class: 'since-list' }, SINCE.map(([name, list]) => [h('h3', {}, name), h('ul', {}, list.map((one) => h('li', {}, h('a', { class: 'underlined', href: '#chat/builder' }, one))))])),
    PROJECTS.map((project) => group(project, ids, at)),
  ];
}

/** What a line opens, beside Now, or over all of a phone's screen. */
function beside(id) {
  const it = ITEMS[id];
  return [
    h('header', {}, h('a', { class: 'back', href: '#now', 'aria-label': 'Back to Now' }, '‹'),
      h('h2', {}, `${it.tide ? P.tide : P.shop}, ${LINE[id][0]}`), h('a', { class: 'underlined shut', href: '#now' }, 'Close')),
    narrow.matches && Object.keys(S.done).length > 0 && receipt(),
    h('div', { class: 'read', tabindex: '-1' }, S.done[id] ? [line(id), h('p', {}, h('a', { class: 'btn', href: '#now' }, 'Back to Now'))] : full(id, 'now', true)),
    !S.done[id] && foot(id, 'now'),
  ];
}

const route = () => { const [view, chat, item, talk] = location.hash.slice(1).split('/'); return view === 'chat' ? { view, chat: chat || 'lead', item: ITEMS[item] ? item : '', talk: Boolean(talk) } : { view: 'now', chat: '', item: ITEMS[chat] ? chat : '' }; };

const scrolled = {};
function chat(at) {
  const builder = at.chat === 'builder';
  // The lead's chat has its builders' questions too, and a builder's chat has those of its own piece of work.
  const tide = waits().some((id) => ITEMS[id].tide), of = ITEMS[at.item]?.task || ITEMS[waits().find((id) => ITEMS[id].chat === 'builder')]?.task;
  const streamOf = (id) => IN[id] || ITEMS[id].of, stream = !builder && at.item ? streamOf(at.item) : '';
  const mine = waits().filter((id) => (builder ? ITEMS[id].chat === 'builder' && ITEMS[id].task === of : !stream || streamOf(id) === stream));
  const trouble = TROUBLE[S.look];
  // In B, the long one that was asked for, or else the first long one of this chat, is beside the talk.
  const long = (mine.includes(at.item) && ITEMS[at.item].long ? at.item : mine.find((id) => ITEMS[id].long && !S.done[id])) || mine.find((id) => ITEMS[id].long);
  const reading = Boolean(long) && at.item === long && narrow.matches && !S.talking && !at.talk;
  if (reading) requestAnimationFrame(() => { const read = document.querySelector('.read'); if (read) { read.scrollTop = scrolled[long] || 0; read.onscroll = () => { scrolled[long] = read.scrollTop; }; } });
  const task = builder && (ITEMS[mine[0]]?.task || 'Checkout on one page');
  const merging = mine.some((id) => ['merge', 'unfit', 'drawn', 'unread'].includes(id));
  const step = merging || mine.includes('files') ? 5 : mine.includes('signed') ? 1 : 0;
  const steps = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
  const skipped = step === 5 ? [3, 4] : [];
  const tabTo = (talking) => () => { S.talking = talking; keep(); draw(true); };
  const talk = h('div', { class: 'talk' }, h('div', { class: 'column' },
    builder ? [p('Built the page, changed 14 files', 'quietline'), p('Everything is on one page now. Address on the left, payment on the right.')]
      : [h('div', { class: 'me' }, 'What\'s left before guests can buy?'), p('Six tickets. Two wait for you, and the rest goes on by itself.')],
    mine.map((id) => {
      const it = ITEMS[id];
      if (S.done[id]) return line(id);
      if (it.long) return narrow.matches ? brief(id) : h('p', { class: 'quietline' }, `${it.title} · `, h('a', { class: 'needs underlined', href: `#chat/${at.chat}/${id}` }, 'waits beside'));
      return card(id, 'chat');
    }),
    trouble && h('section', { class: `wrong ${trouble[3] || ''}` }, h('h3', {}, trouble[0]), p(trouble[1]), S.open.tried ? p('ae looked again, and it\'s the same.', 'muted') : '', h('button', { type: 'button', class: 'btn', onclick: () => { S.open.tried = true; keep(); draw(); } }, trouble[2]))));
  const box = h('textarea', { rows: 1, 'aria-label': 'Message', placeholder: trouble ? 'You can write. It can\'t be sent yet' : 'Say something', value: S.typed[`box:${at.chat}`] || '', oninput: (e) => { const had = Boolean(S.typed[`box:${at.chat}`]?.trim()); S.typed[`box:${at.chat}`] = e.target.value; keep(); if (had !== Boolean(e.target.value.trim()) && waits().includes('design')) { draw(); document.querySelector('.box textarea').focus(); } } });
  const el = $('chat');
  el.className = `chat${long ? ' flowed written' : ''}${reading ? ' on-pane' : ''}`;
  el.replaceChildren(
    h('header', { class: 'chathead' }, h('a', { class: 'back', href: '#now', 'aria-label': 'Now' }, '‹'),
      h('h1', {}, task || stream || (tide ? 'Tides a week ahead' : 'Buy without an account')),
      long && narrow.matches && h('nav', { class: 'chattabs readtab', 'aria-label': 'Talk or answer' },
        h('button', { type: 'button', 'aria-current': !reading && 'page', onclick: tabTo(true) }, 'Talk'),
        h('button', { type: 'button', 'aria-current': reading && 'page', onclick: () => { S.talking = false; keep(); location.hash = `#chat/${at.chat}/${long}`; draw(true); } }, 'To answer'))),
    h('div', { class: 'flowtop' }, builder && h('div', { class: 'steps' }, h('ol', { 'aria-label': 'Steps' }, steps.map((name, i) => h('li', { class: skipped.includes(i) ? 'skipped' : i < step ? 'done' : i === step ? 'current' : 'waiting' }, h('span', { class: 'seg' }), h('span', { class: 'label' }, h('b', {}, name), i === step && mine.length && open().some((id) => mine.includes(id)) ? h('span', { class: 'words you' }, 'waits for you') : '')))), skipped.length ? h('p', { class: 'skips' }, 'Second review and final fixes skipped') : '')),
    talk,
    h('div', { class: 'below' }, h('div', { class: 'box' }, box, h('div', { class: 'to' }, h('span', {}, builder ? 'Builder' : 'Lead'), h('button', { type: 'button', class: 'send', onclick: () => say(''), disabled: Boolean(trouble) }, h('span', { 'aria-hidden': 'true' }, '↑'), h('span', { class: 'unseen' }, 'Send'))))),
    long ? h('section', { class: 'writeup', 'aria-label': 'To answer' }, h('header', {}, h('h2', {}, 'To answer'), h('a', { class: 'underlined', href: '#now' }, 'Back to Now')), h('div', { class: 'read' }, S.done[long] ? line(long) : full(long, 'chat', true)), !S.done[long] && foot(long, 'chat')) : h('div', { hidden: true }));
  if (at.talk) requestAnimationFrame(() => el.querySelector(`.talk [data-ask="${at.item}"]`)?.scrollIntoView({ block: 'center' }));
}

let settling = 0;
function draw(arrived) {
  // For half a second after something new has come the answers show they aren't ready, as a press then isn't taken.
  if (arrived) { born = Date.now(); document.body.classList.add('settling'); clearTimeout(settling); settling = setTimeout(() => document.body.classList.remove('settling'), 500); }
  // Drawn again, the keyboard stays where it was, and so does the cursor in what's being written.
  const active = document.activeElement, box = active?.closest('#main, #beside, #chat, #side'), FOCUS = 'a[href], button, textarea, select, input, summary, [tabindex]';
  const spot = box && { id: box.id, i: [...box.querySelectorAll(FOCUS)].indexOf(active), from: active.selectionStart, to: active.selectionEnd };
  const at = route(), scroll = [...document.querySelectorAll('.read, .talk')].map((el) => el.scrollTop), was = $('beside').dataset.item;
  document.body.dataset.view = at.view;
  $('side').replaceChildren(...side().flat(9).filter(Boolean));
  if (at.view === 'now') { $('main').replaceChildren(...now(at).flat(9).filter(Boolean)); $('chat').replaceChildren(); $('chat').className = 'chat'; }
  else { $('main').replaceChildren(); chat(at); }
  const shown = at.view === 'now' && at.item;
  document.body.classList.toggle('opened', Boolean(shown));
  $('beside').replaceChildren(...(shown ? beside(at.item).flat(9).filter(Boolean) : []));
  $('beside').dataset.item = shown || '';
  if (!arrived || (shown && was === shown)) document.querySelectorAll('.read, .talk').forEach((el, i) => { el.scrollTop = scroll[i] || 0; });
  const read = shown && $('beside').querySelector('.read');
  if (read) {
    // What was read of a long one is found again when it's opened again.
    if (was !== shown) read.scrollTop = scrolled[`now:${shown}`] || 0;
    read.onscroll = () => { scrolled[`now:${shown}`] = read.scrollTop; };
  }
  if (read && was !== shown) read.focus({ preventScroll: true });
  else if (!shown && was) $('main').querySelector(`a[data-ask="${was}"]`)?.focus({ preventScroll: true });
  else if (spot && spot.i >= 0) {
    const el = $(spot.id).querySelectorAll(FOCUS)[spot.i];
    el?.focus({ preventScroll: true });
    if (el?.tagName === 'TEXTAREA' && spot.from != null) el.setSelectionRange(spot.from, spot.to);
  }
  $('tabs').replaceChildren(h('div', { class: 'bar' }, h('button', { type: 'button', class: 'on', onclick: () => { location.hash = '#now'; } }, 'Now'), ...['Chats', 'Backlog', 'More'].map((name) => h('button', { type: 'button', onclick: () => say(`${name} isn't part of this drawing.`) }, name))));
}
addEventListener('hashchange', () => { said = ''; S.talking = false; draw(true); window.scrollTo(0, 0); });
addEventListener('keydown', (e) => {
  const at = route();
  if (at.view !== 'now' || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'Escape' && at.item) { location.hash = '#now'; return; }
  const step = { ArrowDown: 1, j: 1, ArrowUp: -1, k: -1 }[e.key];
  if (!step || /^(TEXTAREA|SELECT|INPUT)$/.test(document.activeElement?.tagName)) return;
  const rows = [...$('main').querySelectorAll('a[data-ask]')], here = at.item || document.activeElement?.dataset?.ask;
  const i = rows.findIndex((a) => a.dataset.ask === here), next = rows[i < 0 ? 0 : (i + step + rows.length) % rows.length];
  if (!next) return;
  e.preventDefault();
  if (at.item) location.replace(next.getAttribute('href')); else next.focus();
});
addEventListener('message', (e) => {
  if (e.data?.look) start(e.data.look === 'again' ? 'now' : e.data.look);
  if (e.data?.mode) document.documentElement.dataset.mode = e.data.mode;
});
narrow.addEventListener('change', () => draw(true));
draw(true);
