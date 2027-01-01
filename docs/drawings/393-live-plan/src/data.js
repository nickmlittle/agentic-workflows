'use strict';
// A made-up shop. Nothing here is real.
const K = (id, title, kind, min, text, more = {}) => ({ id, title, kind, min, text, level: 'everyday', st: 'todo', ...more });
const LOOK = [
  K(101, 'New header and menu', 'look', 40, 'The header and menu in the new look, on every page.'),
  K(102, 'Product page in the new look', 'look', 60, 'Pictures, price and the buy button as in the signed-off design.'),
  K(103, 'Basket in the new look', 'look', 45, 'The basket page and the small basket at the top.'),
  K(104, 'Checkout in the new look', 'look', 75, 'Address, delivery and payment steps.', { level: 'risky' }),
  K(105, 'Empty and error pages', 'look', 30, 'No results, page not found and something went wrong.'),
  K(106, 'Search on a phone', 'look', 40, 'The search box and results fit a phone.'),
];
const NEW = [
  K(107, 'Wishlist', 'new', 60, 'Save a product for later.'),
  K(108, 'Share a wishlist', 'new', 35, 'A link someone else can open.'),
  K(109, 'Gift cards', 'new', 90, 'Buy a card and send it by email.', { level: 'risky' }),
  K(110, 'Product reviews', 'new', 55, 'Stars and a few words from people who bought it.'),
  K(111, '"Back in stock" emails', 'new', 30, 'Ask to be told when a sold-out thing returns.'),
];
const LATER = [
  K(112, 'Order emails arrive twice', 'bug', 30, 'Now and then a buyer gets two emails for one order.'),
  K(113, 'Show delivery costs on the product page', 'better', 35, 'The cost is only seen on the last step today.'),
  K(114, 'Saved addresses', 'new', 50, 'Pick an address instead of typing it again.'),
  K(115, 'Sort search by price', 'better', 20, 'Cheapest or dearest first.'),
];
const copy = (x) => JSON.parse(JSON.stringify(x));
const LOOK_OUTCOME = 'Every page of the shop, through checkout, has the new look.';

function world(name) {
  const w = { tickets: {}, builds: [], backlog: [], finished: [], dropped: [], nextId: 120, chat: [], design: name !== 'empty' && !name.startsWith('draft') };
  const add = (list) => copy(list).map((t) => (w.tickets[t.id] = t).id);
  const say = (text) => w.chat.push({ who: 'lead', text });
  const look = (more = {}) => ({ id: 'b1', name: 'New look', outcome: LOOK_OUTCOME, core: [104], status: 'building', ...more });
  const follow = (ids) => ({ id: 'b2', name: 'Wishlists, gift cards and reviews', outcome: 'Shoppers can save, give and review products.', core: [], status: 'planned', tickets: ids, agreedIds: [...ids], agreed: 270 });
  const started = (b) => Object.assign(b, { agreedIds: [...b.tickets], agreed: b.tickets.reduce((s, i) => s + w.tickets[i].min, 0) });
  const set = (id, st, more = {}) => Object.assign(w.tickets[id], { st }, more);

  if (name === 'empty') { say('Nothing is in the backlog yet. Tell me what you want the shop to do.'); return w; }
  if (name.startsWith('draft')) return draft(w, name.slice(6), add, say);
  const a = add(LOOK), n = add(NEW); w.backlog = add(LATER);
  if (name === 'before') {
    const b = look({ name: 'New look and new features', outcome: 'The shop has the new look, and shoppers can save, give and review products.', status: 'planned', tickets: [...a, ...n] });
    w.builds = [started({ ...b, look: 'ready' })];
    say('The plan is written: 11 tickets, about 9 h 20. Start it as it is, or change it first, here or by telling me.');
    return w;
  }
  w.builds = [started(look({ tickets: [...a] })), follow(n)];
  set(101, 'merged'); set(102, 'merged'); set(103, 'review'); set(104, 'building');
  say('New look is being built. The new features wait as the next build, on the same design.');
  if (name === 'added') {
    const more = add([
      K(116, 'Fix the menu closing by itself', 'bug', 15, 'Found while building the header.', { by: 'ae' }),
      K(117, 'Redo the payment form', 'look', 90, 'The old form can\'t take the new look without being rebuilt.', { by: 'ae', level: 'risky' }),
      K(118, 'Move card checks to the new form', 'look', 60, 'Follows from the new payment form.', { by: 'ae', level: 'risky' }),
    ]);
    w.builds[0].tickets.push(...more);
    w.builds[0].agreed += 15; w.builds[0].agreedIds.push(116);
    say('I added one small fix to New look by myself. The payment form is more than small, so I ask you.');
  }
  if (name === 'stuck') {
    set(104, 'stuck', { why: 'The checks fail: the payment test can\'t reach its test server. Tries again at 14:30.' });
    set(103, 'review', { merging: true });
    say('Checkout is stuck on its checks. The rest goes on.');
  }
  if (name === 'partly') {
    set(103, 'merged'); w.tickets[104].st = 'todo';
    const left = [104, 105, 106];
    w.builds.shift(); w.backlog.unshift(...left);
    w.finished.push({ id: 'b1', name: 'New look', outcome: LOOK_OUTCOME, tickets: [101, 102, 103], note: '3 merged. 3 went back to the top of the backlog.' });
    w.chat = []; say('You finished New look here. Checkout, empty pages and phone search are at the top of the backlog.');
  }
  if (name === 'done') {
    for (const i of a) set(i, 'merged');
    const b = w.builds.shift();
    w.finished.push({ id: b.id, name: b.name, outcome: b.outcome, tickets: b.tickets, note: 'All 6 merged.' });
    w.chat = []; say('New look is all merged. Nothing waits for you. The next build starts when you say.');
  }
  for (const b of w.builds) b.look = 'ready';
  return w;
}
/** One jotted ticket in a build that hasn't started, at each thing the lead can come back with. */
function draft(w, how, add, say) {
  const titles = { adding: 'Order emails arrive twice', looking: 'Order emails arrive twice', ready: 'Order emails arrive twice', plan: 'Gift cards', question: 'Search', failed: 'Sort search by price' };
  const kinds = { adding: 'bug', looking: 'bug', ready: 'bug', plan: 'new', question: '', failed: 'better' };
  const [id] = add([K(130, titles[how], kinds[how], how === 'ready' ? 30 : null, 'No words yet.')]);
  const more = how === 'adding' ? add([K(131, 'Delivery date shows the wrong day', 'bug', null, 'No words yet.')]) : [];
  if (how === 'adding') w.backlog = add([K(132, 'Sort search by price', 'better', null, 'No words yet.'), K(133, 'Gift cards', 'new', null, 'No words yet.')]);
  w.builds = [{ id: 'b1', name: titles[how], outcome: how === 'ready' ? 'A buyer gets one email for each order.' : '', core: [], status: 'planned', tickets: [id, ...more], agreedIds: [id], agreed: 0, look: how === 'adding' ? 'draft' : how, auto: true }];
  w.hold = how === 'looking';
  say({ question: 'What should change about Search? The title alone doesn\'t say, so nothing can start yet.', plan: '“Gift cards” is more than one piece of work: a screen, saving it and an email. It needs a plan first.', failed: 'I couldn\'t look at “Sort search by price”: Claude is out of reach. Your ticket is kept, and I try again at 14:30.' }[how] || 'Put in what belongs together, then ask me to review it.');
  return w;
}
const STATES = [
  ['before', 'Planned, not started: split it'],
  ['building', 'Being built'],
  ['added', 'ae found more: asks you'],
  ['stuck', 'Stuck, and a change that fails'],
  ['partly', 'Finished with leftovers'],
  ['done', 'All merged'],
  ['empty', 'Empty'],
  ['draft-adding', 'Draft: still adding tickets'],
  ['draft-looking', 'Draft: the lead is reviewing'],
  ['draft-ready', 'Draft: small, ready to start'],
  ['draft-plan', 'Draft: needs planning'],
  ['draft-question', 'Draft: the lead asks'],
  ['draft-failed', 'Draft: the lead couldn\'t review'],
];
