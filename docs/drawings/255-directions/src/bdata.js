
// ---- The backlog: what each project is for, its streams in order, and the tickets that are in none ----
const T = (n, t, tag = '') => ({ n, t, ...(tag ? { tag } : {}) });
const LOOSE = [T(12, 'Send a return label by email'), T(17, 'Refund goes back by itself'), T(23, 'Search finds misspelled words'), T(26, 'Say why something is returned'), T(29, 'Darker text in the footer'), T(35, 'Pictures load faster on a phone'), T(38, 'Export orders for the bookkeeper')];
/** What the lead wrote about each stream that isn't under way. `after` says what it comes after, and why. */
const PLANNED = {
  gifts: { name: 'Send it as a gift', state: 'drawing', hours: 3, after: [['guest', 'both change the checkout']], out: 'An order can be sent as a gift, with a message and without prices.', agreed: ['A message, no gift wrap', 'No price on the packing slip'], design: 'gift', tickets: [T(52, 'Gift message at checkout'), T(53, 'Packing slip without prices'), T(54, 'Gifts from guests')] },
  letter: { name: 'Sale in the newsletter', state: 'ready', hours: 1, after: [['sale', 'it shows the sale prices, so they have to be there first']], out: 'The newsletter shows the sale prices, and goes out by itself.', agreed: ['Once a week, on Friday morning'], tickets: [T(47, 'Sale prices in the newsletter'), T(48, 'Send it by itself')] },
  reviews: { name: 'Reviews on products', state: 'later', hours: 4, after: [['gifts', 'both change the page of a product']], out: 'People see what others think before they buy.', agreed: [], tickets: [T(31, 'Write a review'), T(32, 'Stars in the list')] },
  returns: { name: 'Easy returns', state: 'plan', hours: 3, after: [['guest', 'both change the page of an order']], out: 'Sending something back takes one minute, and you see where your money is.', agreed: ['Only the return label is by email', 'The money goes back the way it was paid'], tickets: [T(12, 'Send a return label by email'), T(17, 'Refund goes back by itself'), T(26, 'Say why something is returned'), T(61, 'See how far a return is')] },
  cards: { name: 'Gift cards', state: 'design', hours: 5, after: [['returns', 'a card has to take a refund']], out: 'You can buy a gift card, and pay with it.', agreed: ['A card never runs out'], design: 'card', tickets: [T(63, 'Buy a gift card'), T(64, 'Pay with a gift card'), T(65, 'See what is left on a card')] },
  abroad: { name: 'Sell abroad', state: 'later', hours: 9, after: [['returns', 'returns from abroad need the same label']], out: 'People in four more countries can order.', agreed: [], tickets: [T(66, 'Customs form'), T(67, 'Duty in the total'), T(68, 'A test order from abroad')] },
  stock: { name: 'Show what\'s in stock', state: 'planning', hours: 3, after: [], out: 'Nobody orders what isn\'t there.', agreed: [], tickets: [T(71, 'Count what is sold'), T(72, 'Say when it\'s back')] },
  pickup: { name: 'Pick it up in the shop', state: 'later', hours: 4, after: [['stock', 'the shop has to know what it has']], out: 'You order at home and pick it up the same day.', agreed: [], tickets: [T(73, 'Choose a shop'), T(74, 'A message when it\'s ready')] },
  hours: { name: 'Shops change their own opening hours', state: 'later', hours: 2, after: [['pickup', 'the hours are shown when you choose a shop']], out: 'A shop changes its hours without asking anyone.', agreed: [], tickets: [T(75, 'Hours for each day')] },
  points: { name: 'Thank the regulars', state: 'later', hours: 4, after: [['cards', 'points are paid out as a gift card']], out: 'Who comes back gets something for it.', agreed: [], tickets: [T(76, 'Points for an order'), T(77, 'Points become a card')] },
  club: { name: 'Members see the sale first', state: 'later', hours: 3, after: [['points', 'who has points is a member'], ['letter', 'they hear of it in the newsletter']], out: 'Regulars can buy a day earlier.', agreed: [], tickets: [T(78, 'A day earlier for members')] },
  app: { name: 'An app for regulars', state: 'later', hours: 20, after: [['club', 'it shows what members get']], out: 'The shop is one press away.', agreed: [], tickets: [T(79, 'The shop as an app'), T(80, 'A message when the sale starts')] },
  // A new project
  note: { name: 'Note a bird', state: 'plan', hours: 3, after: [], out: 'A member notes a bird in ten seconds, also without a connection.', agreed: ['A picture isn\'t needed'], tickets: [T(1, 'Note a bird'), T(2, 'Pick the bird from a list'), T(3, 'Works without a connection')] },
  onmap: { name: 'Birds on a map', state: 'plan', hours: 2, after: [['note', 'without notes the map is empty']], out: 'The club sees what was spotted, and where.', agreed: ['Rare birds only show the region'], tickets: [T(4, 'A map with what was seen'), T(5, 'Only this week')] },
  members: { name: 'A page for each member', state: 'plan', hours: 2, after: [['note', 'it lists what somebody noted']], out: 'You see your own birds, and everybody else\'s.', agreed: [], tickets: [T(6, 'All the birds of a member', 'new'), T(7, 'How many kinds this year', 'new')] },
};
const plannedOf = (ids) => Object.fromEntries(ids.map((id) => [id, JSON.parse(JSON.stringify(PLANNED[id]))]));
const own = (out, after = []) => ({ state: 'going', after, out });
const BACK = () => ({
  'harbor-shop': { dir: 'Anyone can buy in under a minute, and is happy to come back.', s: { guest: own('Anyone can buy without an account.'), sale: own('Winter sale prices show in the shop, and end by themselves.'), ...plannedOf(['gifts', 'letter', 'reviews']) }, loose: LOOSE.map((t) => ({ ...t })) },
  'tide-tables': { dir: 'You know when to leave the harbour, without doing sums.', s: { week: own('You see the tides of a whole week.') }, loose: [T(21, 'Say when it\'s safe to swim'), T(22, 'Feet as well as metres')] },
  'recipe-box': { dir: 'Cooking with your hands full.', s: { cook: own('You can cook with only your phone beside you.') }, loose: [T(18, 'Search by what\'s in the fridge')] },
  'trail-notes': { dir: 'A walk is worth keeping.', s: { walk: own('You can send a walk to a friend.') }, loose: [] },
  'bird-log': { dir: '', s: {}, loose: [] },
});
/** What a ticket says. The owner can change it. */
const TEXT = {
  'Send a return label by email': 'Whoever sends something back gets a label by email, to print or to show on the phone.\n\nIt\'s done when:\n- the label comes within a minute\n- it also works without an account\n- the shop sees that something is on its way',
  'Refund goes back by itself': 'Once a return is scanned, the money goes back the way it was paid. Nobody in the shop has to press anything.\n\nIt\'s done when:\n- a scan starts the refund\n- the customer gets one email about it\n- a refund never goes out twice',
  'Say why something is returned': 'One question with four answers, and room for a line of your own. It can be skipped.\n\nIt\'s done when:\n- the shop sees the reasons of a month in one list',
  'See how far a return is': 'On the page of an order you see three steps: sent, arrived, money back.\n\nIt\'s done when:\n- each step shows its day\n- it needs no account',
  'Gift message at checkout': 'A box for a message of at most 200 letters. It\'s printed on a card in the parcel.\n\nIt\'s done when:\n- you see how the card looks before you pay\n- an empty box prints no card',
  'Packing slip without prices': 'If it\'s a gift, the slip in the parcel shows what\'s in it, and no prices.\n\nIt\'s done when:\n- the receipt still goes to who paid',
  'Gifts from guests': 'Sending a gift also works without an account.\n\nIt\'s done when:\n- a guest can send to another address',
  'Search finds misspelled words': 'Who types "lantren" finds the lanterns.\n\nIt\'s done when:\n- one wrong letter never gives an empty page',
  'Checkout on one page': 'Address, delivery and paying stand on one page.\n\nIt\'s done when:\n- it takes under a minute on a phone\n- a mistake is shown beside the box it\'s in',
  'Pay with a phone': 'Hold the phone near the reader, or press once on the phone itself.\n\nIt\'s done when:\n- it works with the bank\'s test server\n- a payment that fails can be tried again',
  'Sale prices in the newsletter': 'The newsletter takes the prices from the shop, so they\'re never different.\n\nIt\'s done when:\n- a price that changes in the shop changes in the draft',
  'Note a bird': 'One button, and the place and time are filled in.\n\nIt\'s done when:\n- it takes ten seconds',
};
const textOf = (key, t) => S.texts[key]?.body ?? TEXT[t] ?? `${t}.\n\nIt's done when:\n- it works as agreed in the plan, on a phone too`;
/** The talk about a backlog has the name of its project. */
const isBack = (id) => typeof id === 'string' && id.startsWith('back/');
const backChat = (id) => { const gone = S.kept[id]; if (gone && !S.back[gone.project].s[id]) return { name: gone.name, project: gone.project, kind: 'lead', to: 'the lead', past: true, talk: [], replies: ['**It\'s finished.** Say what should be different, and I write a ticket.'] }; if (isBack(id)) return { name: 'Backlog', project: id.slice(5), kind: 'back', to: 'the lead', talk: (S.back[id.slice(5)].hello && [{ say: S.back[id.slice(5)].hello }]) || BTALK[id.slice(5)] || [{ say: 'Say what you want to have, and I sort it in.' }], replies: ['**I\'ll look into that.** Nothing in the backlog has changed.'] }; for (const [p, b] of Object.entries(S.back)) if (b.s[id]?.name) return { name: b.s[id].name, project: p, kind: 'lead', to: 'the lead', talk: [{ step: 'Took the plan from the backlog' }, { say: '**I\'ve read the plan,** and I only ask if it changes.' }], replies: ['**All right,** I\'ll fit it in.'] }; };
const BTALK = {
  'harbor-shop': [{ say: '7 tickets aren\'t in a stream yet. **Three are about returns.** Shall I make that a stream?' }],
  'bird-log': [{ say: '**What should it do, and for whom?** From that I write the direction and the first tickets.' }],
};
Object.assign(NEXT, {
  'back/harbor-shop': ['yes. and customers should see how far their return is', 'returns before gifts', 'why does the newsletter wait for the sale?'],
  'back/bird-log': ['our bird club wants to see who spotted what, and where', 'yes', 'every member wants their own page too'],
});
Object.assign(REPLIES, {
  'back/harbor-shop': ['**Easy returns comes after Buy without an account,** as both change the page of an order. It can be built beside the gifts. The plan is ready to read.', '**Done.** Gifts wait for returns now, and reviews move along. All of it takes about 3 hours longer, as those two were side by side.', '**It shows the sale prices,** so they have to be there first. Nothing else in it waits.'],
  'back/bird-log': ['**Here\'s a start:** a direction, and 5 tickets. I see two streams in them, noting a bird and the map. Shall I make them?', '**Done.** The map comes after the notes, as it\'s empty without them.', '**It\'s a stream of its own,** and it can be built beside the map.'],
});
/** Moves tickets into a new stream, and says so on each. */
const toStream = (p, id) => { const b = S.back[p], had = b.loose.map((t) => t.n), s = JSON.parse(JSON.stringify(PLANNED[id])); s.fresh = true; s.tickets = s.tickets.map((t) => ({ ...t, tag: had.includes(t.n) ? 'moved here' : 'new' })); b.loose = b.loose.filter((t) => !s.tickets.some((x) => x.n === t.n)); b.s[id] = s; };
Object.assign(GROW, {
  'back/harbor-shop': [() => { toStream('harbor-shop', 'returns'); S.row['harbor-shop'] = 'returns'; return 'Moved 3 tickets, wrote 1.'; }, () => { const b = S.back['harbor-shop']; for (const s of Object.values(b.s)) delete s.moved; b.s.gifts.after = [['returns', 'you want returns first']]; for (const x of ['gifts', 'reviews']) if (b.s[x]) b.s[x].moved = true; if (b.s.returns) for (const t of b.s.returns.tickets) delete t.tag; S.row['harbor-shop'] = ''; return 'Moved 2 streams.'; }, () => ''],
  'back/bird-log': [() => { const b = S.back['bird-log']; b.dir = 'The club sees what everybody spotted, and where.'; b.loose = [...PLANNED.note.tickets, ...PLANNED.onmap.tickets].map((t) => ({ ...t, tag: 'new' })); S.row['bird-log'] = 'loose'; return 'Wrote the direction and 5 tickets.'; }, () => { toStream('bird-log', 'note'); toStream('bird-log', 'onmap'); S.row['bird-log'] = 'note'; return 'Made 2 streams of 5 tickets.'; }, () => { toStream('bird-log', 'members'); S.row['bird-log'] = 'members'; return 'Wrote 2 tickets.'; }],
});
