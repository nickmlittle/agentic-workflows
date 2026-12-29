// ---- The made-up work ----
const PROJECTS = ['harbor-shop', 'tide-tables', 'recipe-box', 'trail-notes', 'bird-log'];
const FLOW = ['Build', 'First review', 'Fix', 'Second review', 'Final fixes', 'Merge'];
const lead = (name, project) => ({ name, kind: 'lead', project, to: 'the lead' });
const tab = (name, project, under) => ({ name, kind: 'tab', project, under, to: 'the lead' });
const build = (name, project, under, at) => ({ name, kind: 'build', project, under, to: 'the builder', at });
const CHATS = {
  guest: lead('Buy without an account', 'harbor-shop'), checkout: build('Checkout on one page', 'harbor-shop', 'guest', 2), track: build('Track an order by link', 'harbor-shop', 'guest', 3), wallet: build('Pay with a phone', 'harbor-shop', 'guest', 0),
  words: build('Shorter words at checkout', 'harbor-shop', 'guest', 0), days: build('Receipt link ends after 30 days', 'harbor-shop', 'guest', 1),
  sale: lead('Winter sale prices', 'harbor-shop'), late: { name: 'Late orders, SHOP-212', kind: 'free', project: 'harbor-shop', to: 'the analyst' },
  week: lead('Tides a week ahead', 'tide-tables'), tides: build('A week on one screen', 'tide-tables', 'week', 0), both: build('Tides for two harbours', 'tide-tables', 'week', 0),
  cook: lead('Cook from the phone', 'recipe-box'), grams: build('Grams in old recipes', 'recipe-box', 'cook', 0),
  rcpt: { ...lead('Receipts by email', 'harbor-shop'), past: true }, paper: { ...lead('Print a recipe', 'recipe-box'), past: true },
  refund: tab('Refunds', 'harbor-shop', 'guest'), news: tab('Newsletter', 'harbor-shop', 'sale'),
  gifts: { ...lead('Send it as a gift', 'harbor-shop'), eight: true }, storm: { ...lead('Storm warnings', 'tide-tables'), eight: true }, forecast: build('Read the forecast', 'tide-tables', 'storm', 3), menu: { ...lead('Plan the week', 'recipe-box'), eight: true },
  walk: lead('Share a walk', 'trail-notes'), link: build('A link for a walk', 'trail-notes', 'walk', 0),
};
/** What each project is working towards. `run` is what can run: which of them do is in RUNS. `hours` is what's left, by how long its done tickets took. */
const GOALS = [
  { project: 'harbor-shop', lead: 'guest', hours: 5, more: 3, done: ['Skip the sign-in page', 'Address in one step', 'Basket for guests', 'Guest orders in the back office', 'Refunds for guests'],
    landed: [['tab', 'Basket survives a closed tab', 'ae'], ['receipt', 'Receipt by email'], ['town', 'Postcode fills in the town']], run: ['checkout', 'track', 'wallet', 'words', 'days'], next: [['switch', 'Switch it on for everyone']], extra: ['Customs form', 'Duty in the total', 'A test order from abroad'] },
  { project: 'tide-tables', lead: 'week', hours: 1, more: 1, done: ['Seven days of data', 'Works offline'], landed: [['harbour', 'Pick a harbour']], run: ['tides'], next: [['calendar', 'High water in the calendar']], extra: ['Tides for two harbours'], starts: 'both' },
  { project: 'recipe-box', lead: 'cook', hours: 0, done: ['Bigger type', 'Screen stays on', 'Pictures load first'], landed: [['step', 'One step at a time'], ['shopping', 'A shopping list']], run: ['grams'], next: [['timer', 'A timer in the step'], ['voice', 'Read a step out loud'], ['photos', 'Photos for each step']] },
  { project: 'trail-notes', lead: 'walk', hours: 0, done: ['A walk has a page'], landed: [], run: ['link'], next: [['photo', 'Photos along the way'], ['print', 'A walk on paper'], ['away', 'Take a link away again'], ['who', 'See who opened it']] },
];
/** Three more, for eight streams at a time. */
const EXTRA = [
  { project: 'gifts', of: 'harbor-shop', lead: 'gifts', phase: 'Design', hours: 2, done: [], landed: [], run: [], next: [['g1', 'Gift message at checkout'], ['g2', 'Packing slip without prices'], ['g3', 'Gifts from guests']] },
  { project: 'storm', of: 'tide-tables', lead: 'storm', hours: 6, done: ['A sign for each strength', 'Pick when to be warned'], landed: [], run: ['forecast'], next: [['s1', 'Warning on the phone'], ['s2', 'Quiet at night'], ['s3', 'Warning per harbour'], ['s4', 'Works offline']] },
  { project: 'menu', of: 'recipe-box', lead: 'menu', phase: 'QA', hours: 1, done: ['A week on one page', 'Drag a recipe to a day', 'Leftovers', 'Shopping list for the week'], landed: [], run: [], next: [['m1', 'Try it on three phones'], ['m2', 'Print the week']] },
];
const all_goals = () => (S.eight ? [...GOALS, ...EXTRA] : GOALS).filter((g) => !S.gone.includes(g.lead));
/** Sixteen more, for a large outcome. */
const MORE = { done: ['Guests get a number', 'A guest can come back', 'Email checked as you type', 'Shorter address form', 'Terms on one line', 'Errors say what to do', 'Card kept safe', 'Works without a mouse', 'Faster first page', 'Prices with tax'], next: ['Gift message', 'Order as a company', 'Ask for a review', 'Change the address later', 'Cancel an order', 'Help beside the form'] };
/** What runs at the moment, in each case. Never more than five over all projects. */
const RUNS = { four: ['checkout', 'track', 'wallet', 'tides', 'grams'], three: ['checkout', 'tides', 'grams'], one: ['grams'], ends: ['checkout', 'track', 'tides', 'grams', 'link'], eight: ['checkout', 'wallet', 'tides', 'forecast'], fixes: ['checkout', 'wallet', 'tides', 'grams'], five: ['checkout', 'track', 'wallet', 'words', 'days'], none: [] };
const ASKS = {
  'harbor-shop': { short: 'guests abroad', holds: 'switch', what: 'Let guests abroad buy without an account?', brief: '3 tickets, 3 h. If not, they must sign in.', means: 'It needs a customs form: 3 more tickets, about 3 hours. If not, guests abroad still have to sign in.', advice: ['not now', '94 in 100 orders don\'t need it'],
    why: 'From a reviewer who doesn\'t do the work. The direction says "a guest buys in one minute". Customs asks 5 more questions, so it\'s better as an outcome of its own.', no: 'Not now', yes: 'Add it', short_no: '<b>Not now.</b> Guests abroad still sign in.', short_yes: '<b>Added.</b> 3 tickets more, ', left: 'Guests abroad still sign in.', added: 'Guests abroad are in. About 3 hours more.', reply: '**Three tickets, about 3 hours.** It helps 6 in 100 orders.' },
  'tide-tables': { short: 'the two harbours', holds: 'calendar', what: 'Buy a week of tides for two harbours?', brief: '40 euros a year. If not, today\'s tides only.', tip: 'unused since summer', means: 'It costs 40 euros a year. If not, the two harbours show today\'s tides only.', advice: ['don\'t buy', 'nobody has opened them since summer'],
    why: 'From a reviewer who doesn\'t do the work. The direction says "free to use, and cheap to run".', no: 'Don\'t buy', yes: 'Buy it', short_no: '<b>Not bought.</b> Both show only today.', short_yes: '<b>Bought.</b> 1 ticket more, ', left: 'Two harbours show only today.', added: 'The data gets bought. An hour more.', reply: '**You can still buy it later.** Nothing else depends on it.' },
};
/** Questions that belong to a plan. `grow` is what the answer does to it. */
const PLAN_ASKS = {
  basket: { short: 'the basket', at: 'sale', what: 'Show the sale price in the basket too?', brief: 'Else it shows the full price until you pay.', means: 'Without it, the basket shows the full price until you pay.', advice: ['show it', 'it\'s one ticket more, about an hour'], best: 'yes', first: 'Starts without the basket.', going: 'Started, without the basket.',
    why: 'Shops that don\'t show it get questions about it. The basket has its own price code, that\'s why it\'s a ticket.', yes: 'Show it', no: 'Leave it out', short_no: '<b>Left out.</b> The basket shows the full price.', short_yes: '<b>The basket shows it too.</b>', left: '**All right,** the basket stays as it is. Nothing is open any more.', added: '**It\'s in the plan.** Nothing is open any more.', reply: '**It\'s one ticket, about an hour.**',
    grow: { yes: { agreed: ['The basket shows it too'], tickets: [{ t: 'Sale price in the basket' }], time: 'about 5 hours', hours: 5, ready: true }, no: { ready: true } } },
  end: { short: 'the end of the sale', at: 'news', what: 'When does the sale end?', brief: 'The plan says 31 January, you said 7 February.', means: 'The plan says 31 January. In Newsletter you said 7 February.', advice: ['7 February', 'you said that last'], best: 'yes', holds: 'Start and end by date', first: '"Start and end by date" waits for your answer.', going: 'Started. One ticket waits for your answer.', about: 'It ends by itself on 31 January', main: 'Newsletter says 7 February, the plan says 31 January. You decide.',
    why: 'Both tabs work on the same plan, so only one of the two can be in it.', yes: '7 February', no: '31 January', short_no: '<b>It ends on 31 January.</b>', short_yes: '<b>It ends on 7 February.</b>', left: '**It stays 31 January.** The newsletter says so too.', added: '**It\'s 7 February now,** in both tabs.', reply: '**Either works.** It\'s one date in one place.',
    grow: { yes: { swap: ['It ends by itself on 31 January', 'It ends by itself on 7 February'], ready: true }, no: { ready: true } } },
};
/** The question that is open in a stream. */
const askOf = (key) => (S.plans[key] ? PLAN_ASKS[S.plans[key].q] : ASKS[key]);
/** What was agreed, for the streams that are under way. */
const AGREED = {
  guest: { out: 'Anybody can buy without an account, in one minute.', agreed: ['Only an email address is needed', 'No phone number', 'It goes on for everybody at once, at the end'] },
  week: { out: 'You see the tides of a whole week on one screen.', agreed: ['Free to use, and cheap to run', 'It works offline'] },
  cook: { out: 'You can cook with only your phone beside you.', agreed: ['One step fills the screen', 'Old recipes get grams', 'The screen stays on'] },
  gifts: { out: 'An order can be sent as a gift.', agreed: ['A message, no gift wrap', 'No price on the packing slip'] }, storm: { out: 'You get a warning before a storm.', agreed: ['Six hours ahead', 'Never at night, unless it\'s severe'] }, menu: { out: 'You plan a week of cooking on one page.', agreed: ['One shopping list for the week'] },
  walk: { out: 'You can send a walk to a friend.', agreed: ['No account needed', 'A link can be taken away again'] },
};
const PAST = {
  rcpt: { out: 'Everybody gets a receipt by email.', when: '7 tickets, 22 and 23 December', show: 'receipt', got: ['A receipt a minute after paying', 'A link that shows where the order is', 'Also without an account'], agreed: ['No advertising in it', 'It comes from the shop\'s own address'], later: 'Receipts as a PDF' },
  paper: { out: 'A recipe prints on one page.', when: '4 tickets, 19 December', show: '', got: ['One page, without the pictures', 'Two columns if it\'s long'], agreed: ['Black on white, always'], later: '' },
};
/** What the owner could say next. It's in the box already, so that trying it takes one key. */
const NEXT = {
  sale: ['use the lowest of 30 days, yes. it should end by itself on 31 january'], news: ['the sale runs until 7 february by the way'], gift: ['a message is enough. and leave the price off', 'also without an account'],
  guest: ['can we save the address for next time?'], checkout: ['put the total on the pay button', 'can people also pay by invoice?'], grams: ['round to 5 grams please'], late: ['draft a comment for the ticket', 'add that the ferry sails on tuesdays'], quick: ['the total is wrong there, it counts one lantern if you have two', 'thanks! which phone do most of them have?'], refund: ['and for half an order?'], rcpt: ['could it be a pdf too?'], cook: ['can the timer ring louder?'],
};
/** What an answer does besides being an answer. */
const GROW = {
  late: [() => { S.drafted = true; }],
  quick: [() => fix('harbor-shop', 'Total is too low', 'quick')],
  sale: [() => grow('sale', { out: 'Winter sale prices show in the shop, and end by themselves.', agreed: ['It ends by itself on 31 January'], tickets: [{ t: 'Start and end by date' }, { t: 'Sale prices in the list', back: true }], time: 'about 4 hours', hours: 4, q: 'basket' })],
  news: [() => { delete S.decided.sale; grow('sale', { q: 'end', ready: false }); say('sale', { note: PLAN_ASKS.end.main, to: 'news', word: 'Open it' }); }],
  gift: [() => { S.plans.gift = { out: '', agreed: [], tickets: [], time: '' }; const m = chat('gift'); m.name = 'Send it as a gift'; m.to = 'the lead'; grow('gift', { out: 'An order can be sent as a gift.', agreed: ['A message, no gift wrap', 'No price on the packing slip'], tickets: [{ t: 'Gift message at checkout', back: true }, { t: 'Packing slip without prices' }], time: 'about 2 hours', hours: 2 }); },
    () => grow('gift', { agreed: ['Also without an account'], tickets: [{ t: 'Gifts from guests' }], time: 'about 3 hours', hours: 3, ready: true })],
  guest: [() => { S.more['harbor-shop'] = ['Save the address for next time']; }],
};
/** Three days of talking, for a long one. */
const LONG = [
  { day: '27 December', of: [{ me: 'I want to cook with only my phone beside me.' }, { say: '**That\'s mostly about size and staying awake.** I\'d show one step at a time.' }, { me: 'yes one step. but i need to see the ingredients too' }, { say: '**One press away,** from every step.' }, { me: 'fine' }, { say: '**Here\'s the plan:** 9 tickets, about a day and a half.' }, { me: 'agreed' }, { step: 'Started 2 builders' }] },
  { day: 'Yesterday', of: [{ me: 'the type is still small on my phone' }, { say: '**It follows the phone\'s own setting now.**' }, { me: 'better!' }, { say: '**Bigger type and the screen that stays on are live.**' }, { me: 'cups are useless to me, i weigh everything' }, { say: '**Old recipes get grams.** I\'ve added a ticket.' }, { me: 'also for butter?' }, { say: '**Yes,** by what\'s in the cup. A cup of butter is 225 grams.' }] },
  { me: 'did the pictures get faster?' }, { step: 'Measured 5 recipes', of: ['Before: 3.1 seconds', 'Now: 0.8 seconds'] }, { say: '**Yes, from 3 seconds to under one.** They load before the text now.' }, { me: 'can it read a step out loud? my hands are full of dough' }, { say: '**It can, with the phone\'s own voice.** That\'s free, and works offline. I\'ve lined it up after the timer.' }, { me: 'and stop when i say stop?' }, { say: '**Listening is a different thing.** It needs the microphone all the time. A press anywhere stops it, that\'s easy with an elbow.' }, { me: 'ok a press is fine' },
  { since: 1 }, { step: '2 tickets done', of: ['One step at a time', 'A shopping list'] }, { say: '**One step fills the screen now, and there\'s a shopping list.**' }, { say: '**The old recipes get their grams now.** 140 of 212 are done, on a copy.' },
];
const TALK = {
  guest: [{ me: 'Let people buy without an account. Yes to the plan, go.' }, { step: 'Wrote 12 tickets, started 3 builders', work: ['checkout', 'track', 'wallet'] }, { say: '**Started.** Twelve tickets, about a day. I only ask if that changes.' }, { me: 'How is it going?' },
    { say: '**8 of 14 are done.** I added two small ones: a closed tab lost the basket, and receipt links never ended.' }, { say: '**One thing needs you:** guests who order from abroad. They can\'t buy yet.' }],
  week: [{ me: 'Show the tides for a week, not only today.' }, { step: 'Wrote 5 tickets, started 1 builder', work: ['tides'] }, { say: '**The week fits on one screen.** One ticket is left after that.' }],
  cook: [{ me: 'I want to cook with only my phone beside me.' }, { step: 'Wrote 9 tickets, started 1 builder', work: ['grams'] }, { say: '**One step fills the screen now.** The old recipes get grams now.' }],
  walk: [{ me: 'Let me send a walk to a friend.' }, { step: 'Wrote 6 tickets, started 1 builder', work: ['link'] }, { say: '**The link opens the map first.** The photos come after it.' }],
  sale: [{ me: 'We need sale prices for winter. Old price crossed out, new one beside it.' }, { step: 'Read the price rules, 4 product pages and the backlog', of: ['The shop keeps every price for 90 days', 'One ticket about this is in the backlog'] }, { say: '**Easy to add.** Shops have to show the lowest price of the last 30 days as the old one. We keep those already.' }, { say: 'I\'ve begun a plan with that.' }],
  news: [{ me: 'The newsletter of 12 January should show the sale too.' }, { say: '**It can show the same prices by itself.** I\'ve put that in the plan.' }],
  refund: [{ me: 'How does somebody without an account get their money back?' }, { step: 'Read how refunds work' }, { say: '**With the link in the receipt.** The money goes back to the card they paid with. That ticket is done.' }],
  rcpt: [{ me: 'Everybody should get a receipt by email, also without an account.' }, { step: 'Wrote 7 tickets' }, { say: '**All of it is live.** The first 40 receipts went out, and none came back.' }],
  paper: [{ me: 'I want to print a recipe on one page.' }, { step: 'Wrote 4 tickets' }, { say: '**All of it is live.** Long recipes get two columns.' }],
  gift: [{ me: 'can people send an order as a gift?' }, { step: 'Read the checkout and the backlog' }, { say: '**Not yet.** What would you want for it: a message, gift wrap, or both?', q: 1 }],
  late: [{ me: 'Read SHOP-212. What\'s the current state, and what do we need to test?' }, { step: 'Read SHOP-212 and 3 saved queries' }, { say: '**The fix is live since Monday, and nobody has checked it.** To test: are fewer orders late, and is that so for every carrier?' }, { me: 'Let\'s look at both.' }, { step: 'Ran 2 queries, 4 seconds', of: ['late-by-carrier, the week before', 'late-by-carrier, this week'] }, { table: 1 },
    { say: '**It works, but not for Island Freight.** Their ferry day still isn\'t counted. That\'s 11 orders this week.' }],
  gifts: [{ me: 'I want to send an order as a gift.' }, { say: '**Three tickets, about 2 hours.** The drawing comes first.' }], storm: [{ me: 'Warn me before a storm.' }, { say: '**Two of 7 are done.** The forecast is read every hour.' }], menu: [{ me: 'Let me plan a week of cooking.' }, { say: '**It\'s built, and being tried out now.**' }], forecast: [{ step: 'Built it, changed 4 files' }, { say: '**It reads the forecast every hour.** A second reviewer is looking at it.' }],
  checkout: [{ step: 'Built the page, changed 14 files', of: ['Read 9 files', 'Changed 14 files', 'Ran 31 tests, all passed'] }, { say: '**Everything is on one page now.** Address on the left, payment on the right.' }, { step: 'First review found 2 things', of: ['The postcode has no label', 'On a phone, the card comes before the address'] }, { say: '**Fixing both:** a missing label, and the order of the fields on a phone.' }],
  track: [{ step: 'Built it, first review, fixed 1 thing', of: ['Changed 8 files', 'The link also worked for somebody else\'s order. It doesn\'t now.'] }, { say: '**The link in the receipt now shows where the order is.** A second reviewer is looking at it.' }],
  wallet: [{ step: 'Wrote the payment, changed 6 files', of: ['Changed 6 files', 'Asked the test server 6 times, from 13:58'] }, { say: '**I\'m stuck.** The bank\'s test server has said "busy" six times in 12 minutes, so I can\'t try what I built.' }, { say: 'I try again at 14:30. No other ticket waits for this one.' }, { stuck: 1 }],
  words: [{ step: 'Read the checkout' }, { say: '**The button says "Pay", the errors say what to do.** Seven texts get shorter.' }], days: [{ step: 'Built it, changed 3 files' }, { say: '**An old link says it has ended, and how to get a new one.** A reviewer is trying old ones.' }],
  grams: [{ step: 'Read 212 recipes' }, { say: '**Each cup gets its grams, by what\'s in it.** A cup of flour isn\'t a cup of sugar.' }, { step: 'Changed 140 recipes, on a copy', of: ['Flour: 125 grams a cup', 'Sugar: 200 grams a cup', '3 recipes to look at by hand'] }, { examples: [['Pancakes', 'flour, 1½ cups', '188 g'], ['Lemon cake', 'sugar, 1 cup', '200 g'], ['Scones', 'butter, ½ cup', '113 g']] }, { say: 'There\'s no page to see here. The copy goes live once a reviewer has checked twenty of them.' }],
  both: [{ me: 'Buy the week for the two harbours.' }, { say: '**I\'ve started.** First I read how the new data is kept.' }],
  tides: [{ step: 'Read the tide data' }, { say: '**The week fits on one screen.** Next: the times of high water.' }],
  step: [{ step: 'Built it, changed 5 files' }, { say: '**One step fills the screen.** The next one is one press away.' }], timer: [{ step: 'Read how the steps are kept' }, { say: '**The timer takes its minutes from the step.** You only press Start.' }],
  link: [{ step: 'Read how a walk is kept' }, { say: '**A friend opens the link and sees the map.** No account needed.' }],
};
const REPLIES = {
  quick: ['**You\'re right, it counts one.** I\'ve made it a ticket. It\'s small and belongs to no stream, so it\'s under Small fixes.', '**An iPhone, 7 in 10.** The rest is nearly all Samsung.'], gifts: ['**Yes.** It\'s lined up.'], storm: ['**Yes.** It\'s lined up.'], menu: ['**Yes.** It\'s lined up.'], forecast: ['**All right,** I\'m on it.'],
  guest: ['**Added as a ticket.** It comes before the switch, and takes half an hour.', '**Yes.** I\'ll tell the builders it concerns.'], week: ['**All right,** I\'ll do it that way. It still fits in the hour.', '**Yes.** The builder knows.'],
  cook: ['**Good idea, I added it.** It\'s small.', '**Yes.** It comes after the timer.'], walk: ['**Clear.** The link gets that from the start.', '**Yes.** I\'ll tell the builder.'], sale: ['**Both are in the plan.** One of the tickets was in the backlog already. One question is left, it\'s in the plan too.', '**It\'s in the plan.**'],
  news: ['**The plan says 31 January.** So that\'s a question for you. It\'s in the plan, the same one in every tab.', '**It\'s in the plan.** Main knows too.'], refund: ['**Yes.** It\'s in the plan, Main knows too.'], rcpt: ['**Yes, that can be added.** It\'s in the backlog now. Say the word and it becomes a stream of its own.'], paper: ['**I\'ve put it in the backlog.**'],
  gift: ['**That\'s something to build, so I\'ve begun a plan.** A message on the packing slip, and no price on it.', '**That\'s in too.** Nothing is open any more. It\'s 3 tickets, about 3 hours.', '**It\'s in the plan.**'], late: ['**Here it is.** Nothing is sent until you press Send.', '**It\'s in the draft,** as the last line but one. Read it once more before you send it.', '**Done.** The draft has it.'],
  checkout: ['**Done, have a look.** The total is on the button now. I\'m going on with the fixes.', '**That\'s more than this ticket,** so I\'ve given it to the lead. I\'m going on with the fixes.'], track: ['**All right.** I\'ll do it as soon as the reviewer is done.'], wallet: ['**All right.** I\'ll keep that in mind when the server answers.'], tides: ['**All right,** I\'m on it.'], both: ['**All right,** I\'m on it.'], words: ['**All right,** I\'m on it.'], days: ['**All right,** I\'m on it.'], grams: ['**All right.** I\'ll do that for the recipes still to come, and go back over the rest.'], step: ['**All right,** I\'m on it.'], timer: ['**All right,** I\'m on it.'], link: ['**All right,** I\'m on it.'],
};
const DRAFT = 'Checked on 29 December. For Northpost and Bluevan, late orders fell from 9 in 100 to 2 in 100.\n\nIsland Freight hasn\'t changed: 11 of 97 orders were late this week, because the ferry day isn\'t counted.\n\nI suggest a ticket for Island Freight, and closing this one.';
/** What ae decided by itself. First what a buyer or reader would notice, last what only changes the order of the work. */
const DID = [
  { id: 'phone', back: 'Undo puts the field back.', lead: 'guest', show: 'checkout', what: 'The checkout no longer asks for a phone number', why: 'Nothing used it, and the direction says to ask for less.', did: 'Guests fill in one field less.' },
  { id: 'onestep', back: 'Undo shows the whole recipe again.', lead: 'cook', show: 'step', what: 'A recipe shows one step, not all of them', why: 'On a phone the whole recipe didn\'t fit.', did: 'The full list is one press away.' },
  { id: 'round', back: 'Undo shows the exact minute again.', lead: 'week', show: 'tides', what: 'Tide times are rounded to 5 minutes', why: 'The data isn\'t more exact than that.', did: '14:32 shows as 14:30.' },
  { id: 'days', back: 'Undo takes the ticket out.', lead: 'guest', show: 'receipt', what: 'Added a ticket: receipt links end after 30 days', why: 'They never ended, so an old email still opened an order.', did: 'One small ticket more, the same day.' },
  { id: 'tab', back: 'Undo takes it out. The basket goes with the tab again.', lead: 'guest', show: 'tab', what: 'Added a ticket: the basket survives a closed tab', why: 'Guests lost their basket in the test.', did: 'It took 20 minutes and has landed.' },
  { id: 'last', back: 'Undo starts it as soon as a builder is free.', lead: 'guest', show: 'checkout', what: '"Switch it on for everyone" comes last', why: 'Else some guests would see half a checkout.', did: 'Nothing takes longer.' },
];

// ---- What has happened in it, kept in this browser ----
const FRESH = () => ({ view: 'now', beside: '', drafts: { sale: NEXT.sale[0], late: NEXT.late[0] }, said: {}, waits: {}, fresh: {}, decided: {}, undone: {}, looked: [], halted: {}, all: false, wallet: 'stuck', built: 0, total: false, draft: DRAFT, sent: false, agreed: {}, made: [], open: {}, plans: { sale: { out: 'Winter sale prices show in the shop.', agreed: ['The old price is the lowest of the last 30 days'], tickets: [{ t: 'Sale price for a product', back: true }, { t: 'Old price crossed out' }], time: 'about 2 hours', hours: 2 } }, before: {}, just: {}, from: {}, started: {}, tabs: { guest: ['refund'] }, more: {}, paused: {}, finishing: {}, step: {}, pane: 'talk', shown: '', back: BACK(), row: {}, tick: '', edit: '', texts: {}, over: [], shut: false, almost: false, trail: {}, big: '', tell: '', wrote: 0, lead: {}, kept: {}, away: [], eight: false, gone: [], fixes: [], drafted: false, reason: {}, firm: {}, long: false, scene: '', quiet: false, runs: 'four', limit: false, thirty: false, off: Object.fromEntries(['link', 'photo', 'print', 'away', 'who'].map((id) => [`trail-notes-${id}`, true])), began: {}, ends: false, many: 4, on: 'harbor-shop', nav: false });
let S = FRESH();
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEEP) || '{}') }; } catch { /* it begins afresh */ }
let mode = '';
try { mode = localStorage.getItem('ae-255-mode') || ''; } catch { /* the system's */ }
const dress = () => { document.documentElement.dataset.mode = mode || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'); };
const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S)); } catch { /* it forgets */ } };

/** A small fix: a ticket that belongs to no stream. `under` is the quick chat it came from, if it did. */
const small = (id) => { const f = S.fixes.find((x) => x.id === id); return f && { ...f, kind: 'build', small: true, to: 'the builder', talk: [{ step: 'Read the ticket' }, { say: f.found || '**I can see it happen.** Now I look for where it goes wrong.' }], replies: ['**All right,** I\'m on it.'] }; };
const fix = (project, name, under = '', more = {}) => { const id = `fix${S.fixes.length + 1}`; S.fixes.push({ id, name, project, under, at: 0, now: free(), ...more }); return id; };
/** The first ticket of a plan that was agreed has a builder of its own. */
const chat = (id) => { const c = CHATS[id] || S.made.find((m) => m.id === id) || small(id) || backChat(id); if (c && S.over.includes(id)) return { ...c, past: true }; if (c || !/-1$/.test(id)) return c; const up = id.slice(0, -2), p = S.plans[up]; return p && { name: p.tickets[0].t, kind: 'build', project: chat(up).project, under: up, to: 'the builder', at: 0, talk: [{ step: 'Read the plan' }, { say: '**I\'ve started.** First I look at how it works today.' }], replies: ['**All right,** I\'m on it.'] }; };
/** The stream that a chat belongs to: a tab and a builder are in one. */
const streamOf = (id) => chat(id)?.under || id;
const ended = () => S.scene === 'finished';
const held = () => S.all || S.scene === 'down';
/** An outcome as it is now: what could run but doesn't is lined up. */
const planGoal = (id) => { const p = S.plans[id], now = S.started[id] && !ended() ? [`${id}-1`] : []; return { project: id, of: chat(id).project, lead: id, hours: p.hours, more: 0, done: [], landed: [], now, next: p.tickets.slice(now.length).map((t) => [t.t, t.t, '']) }; };
const goals = () => {
  const plans = Object.keys(S.plans).filter((id) => S.agreed[id] && !S.over.includes(id)).map(planGoal);
  if (S.scene === 'empty') return plans;
  const all = all_goals().filter((g) => !g.of || S.eight).filter((g) => PROJECTS.indexOf(g.of || g.project) < S.many).map((g) => {
    const big = S.thirty && g.lead === 'guest', first = S.ends && g.lead === 'walk', last = S.ends && g.lead === 'week';
    const run = S.began[g.project] ? [...g.run, g.starts] : g.run, now = ended() ? run : run.filter((id) => id === g.starts || RUNS[S.runs].includes(id));
    if (S.almost && g.lead === 'guest') return { ...g, of: g.project, now: ['words'], hours: 0, next: [], done: [...g.done, 'Checkout on one page', 'Track an order by link', 'Pay with a phone', 'Receipt link ends after 30 days', 'Switch it on for everyone'] };
    const next = [...run.filter((id) => !now.includes(id)).map((id) => [id, CHATS[id].name, id === 'days' ? 'ae' : '']), ...(last ? [] : g.next), ...(S.more[g.project] || []).map((name) => [name, name]), ...(big ? MORE.next.map((name) => ['', name]) : [])];
    return { ...g, of: g.of || g.project, now, hours: big ? 11 : g.hours, done: first ? [] : [...g.done, ...(big ? MORE.done : [])], next: next.sort((a, b) => ((b[0] === 'switch') - (a[0] === 'switch')) * (S.undone.last ? 1 : -1)) };
  });
  // The streams of a project stand together, in the order they were started.
  const late = (g) => EXTRA.some((x) => x.lead === g.lead);
  return PROJECTS.flatMap((p) => [...all.filter((g) => !late(g)), ...plans, ...all.filter(late)].filter((g) => g.of === p));
};
/** What a plan gets from an answer. What's new says so until the owner leaves the stream, also which tab it came from. */
function grow(id, { out, agreed = [], tickets: more = [], swap, from = '', ...rest }) {
  const p = S.plans[id], fresh = (t) => { S.just[`${id}/${t}`] = true; if (from) S.from[`${id}/${t}`] = from; };
  if (out && out !== p.out) p.out = out;
  if (swap) { p.agreed = p.agreed.map((t) => (t === swap[0] ? swap[1] : t)); fresh(swap[1]); }
  for (const t of agreed) if (!p.agreed.includes(t)) { p.agreed.push(t); fresh(t); }
  for (const t of more) if (!p.tickets.some((x) => x.t === t.t)) { p.tickets.push(t); fresh(t.t); }
  Object.assign(p, rest);
}
/** The key of a stream's row: its project's name, or its own for one that was agreed later. */
const keyOf = (id) => all_goals().find((g) => g.lead === streamOf(id))?.project || streamOf(id);
const leadOf = (key) => all_goals().find((g) => g.project === key)?.lead || key;
const free = () => !held() && !S.limit && [...goals().flatMap((x) => x.now), ...S.fixes.filter((f) => f.now).map((f) => f.id)].filter((id) => stateOf(id) === 'work').length < 5;
/** Does it start at once? Only if a builder is free, and if nothing in flight is in its way. */
const startsNow = (project) => { const g = goals().find((x) => x.project === project); return !!g?.starts && !S.paused[project] && free(); };
const goalOf = (id) => all_goals().find((g) => g.lead === id) || (S.agreed[id] && S.plans[id] && !S.over.includes(id) ? { project: id, lead: id } : undefined);
/** The tickets of an outcome, in order. */
function tickets(g) {
  const has = ([id]) => !S.undone[id], more = S.decided[g.project] === 'yes' && !S.began[g.project] ? g.extra || [] : [];
  const all = [...g.done.map((name) => ({ name, state: 'done' })), ...g.landed.filter(has).map(([id, name, by]) => ({ id, name, by, state: 'done', landed: true })), ...g.now.map((id) => ({ id, name: chat(id).name, state: stateOf(id) })), ...g.next.filter(has).map(([id, name, by]) => ({ id, name, by, state: id === 'words' && S.undone.words ? 'work' : 'wait' })), ...more.map((name) => ({ name, state: 'wait', by: 'you' }))].sort((a, b) => (S.undone.last ? 0 : (a.id === 'switch') - (b.id === 'switch'))).map((t) => (asksIn(g.project) && t.id === askOf(g.project).holds ? { ...t, asks: true } : t));
  return ended() ? all.map((t) => ({ ...t, state: 'done', landed: !!t.id })) : all;
}
function far(g) { const t = tickets(g); return { t, done: t.filter((x) => x.state === 'done').length, all: t.length, added: t.filter((x) => x.by === 'ae').length, yours: t.filter((x) => x.by === 'you').length, landed: t.filter((x) => x.landed) }; }
/** 267, 4: how many the stream has grown by, said after "8 of 14". */
const grown = (g) => { const f = far(g), n = f.added + f.yours; return n && !ended() ? `, ${n} added` : ''; };
/** How long still, roughly. Nothing is said if there's nothing to go by. */
function left(g, short) {
  if (!g.hours || ended() || held() || S.paused[g.project] || (!g.now.length && (S.limit || waitingTickets(g).every((t) => S.off[t.key])))) return '';
  const h = g.hours + (S.decided[g.project] === 'yes' ? g.more : 0);
  return short ? (h > 8 ? '1½ days left' : `${h} h left`) : h > 8 ? 'About a day and a half left' : `About ${many(h, 'hour', 'hours')} left`;
}
/** The projects at work. Something new goes to one of these, or to any if there are none yet. */
const going = () => (S.scene === 'empty' ? PROJECTS.slice(0, 4).filter((p) => !S.made.length || S.made.some((m) => m.project === p)) : PROJECTS.slice(0, S.many));
const asksIn = (key) => !!askOf(key) && !S.quiet && !ended() && !S.decided[key] && goals().some((g) => g.project === key);
/** A plan that isn't agreed yet. It waits for the owner with a question, or once nothing is open any more. */
const planning = (id) => !!S.plans[id] && !S.agreed[id];
const planAsks = (id) => !!askOf(id) && !S.decided[id];
/** A lead's question in a talk that has no plan yet. */
const asksHere = (id) => !S.plans[id] && !S.waits[id] && !!words(id).at(-1)?.q;
const planWaits = (id) => asksHere(id) || (planning(id) && !ended() && (planAsks(id) || !!S.plans[id].ready));
const plansIn = (project) => [...new Set([...Object.keys(S.plans), ...S.made.map((m) => m.id)])].filter((id) => chat(id)?.project === project && planWaits(id));
/** A draft that's ready, and that only the owner sends. */
const draftWaits = () => S.drafted && !S.sent && S.scene !== 'empty' && !ended() && going().includes('harbor-shop');
/** What waits in a backlog: a plan to agree, or a design to look at. */
const backWaits = (p) => (ended() || S.scene === 'empty' ? [] : Object.entries(S.back[p].s).filter(([id, s]) => ['plan', 'design'].includes(s.state) && !S.plans[id]).map(([id]) => id));
const waitsHere = (id) => { const p = chat(id)?.project; return !!p && backWaits(p).includes(id); };
const waitsIn = (key) => Number(asksIn(key)) + plansIn(key).length;
const waits = () => goals().filter((g) => asksIn(g.project)).length + (S.scene === 'empty' ? PROJECTS : going()).reduce((n, p) => n + plansIn(p).length + backWaits(p).length, 0) + Number(draftWaits());
function stateOf(id) {
  const c = chat(id), g = goalOf(id);
  if (S.fresh[id]) return 'new';
  if (c.past) return 'done';
  if (id === 'late' && draftWaits()) return 'needs';
  if (!g && waitsHere(id)) return 'needs';
  if (g ? asksIn(g.project) : c.kind === 'lead' && planWaits(id)) return 'needs';
  if (S.waits[id]) return 'work';
  if (g) return ended() ? 'done' : held() || S.paused[g.project] ? 'stopped' : 'work';
  if (c.kind !== 'build') return 'none';
  if (ended()) return 'done';
  if (held() || S.halted[id]) return 'stopped';
  if (S.paused[keyOf(id)]) return S.finishing[keyOf(id)] && !(id === 'wallet' && S.wallet !== 'ok') ? 'work' : 'stopped';
  if (id === 'both' || /-1$/.test(id)) return 'work';
  if (c.small) return c.now ? 'work' : 'wait';
  if (!RUNS[S.runs].includes(id)) return 'wait';
  if (id === 'wallet') return { stuck: 'stuck', aside: 'stopped' }[S.wallet] || 'work';
  return 'work';
}
/** Paused: a step that was running has been finished, and the next one hasn't begun. */
const rested = (id) => !!S.paused[keyOf(id)] && !S.finishing[keyOf(id)] && !ended();
const at = (id) => (ended() ? FLOW.length : id === 'wallet' && S.wallet === 'ok' ? 1 : chat(id).at + (S.step[id] || 0));
/** Where it stands, in a word or two. */
function word(id) {
  const s = stateOf(id);
  if (s === 'done') return 'Landed';
  if (id === 'wallet' && S.wallet === 'aside') return 'Set aside';
  if (rested(id)) return 'Paused';
  if (s === 'stopped') return S.scene === 'down' ? 'Waits for Claude' : 'Stopped';
  if (s === 'stuck') return '<span class="long">Blocked, retries 14:30</span><span class="short">Retries 14:30</span>';
  return id === 'wallet' && S.wallet === 'trying' ? 'Trying again' : FLOW[at(id)];
}
/** Why nothing runs in a project that still has work. */
const idle = (g) => (S.paused[g.project] ? 'Paused' : (!held() && !S.limit || held() && waitingTickets(g).length) && waitingTickets(g).every((t) => S.off[t.key]) ? 'All held off by you' : held() || S.limit ? 'Nothing in flight' : S.runs === 'one' ? (asksIn(g.project) ? 'Starts after your answer' : 'Starts in a minute') : 'Starts when a builder is free');
/** What's lined up, in the order it will start. */
const waitingTickets = (g) => tickets(g).filter((t) => t.state === 'wait').map((t) => ({ ...t, key: `${g.project}-${t.id || t.name}` }));
const toLook = () => DID.filter((d) => goals().some((g) => g.lead === d.lead) && !S.looked.some((l) => l.id === d.id));

