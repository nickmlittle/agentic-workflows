'use strict';
// Made-up projects, tickets and dates. Nothing here is real.
const PROJECTS = ['harbor-shop', 'tide-tables', 'recipe-box'];
// [id, status, title, type, priority, more]. `more` has what only some tickets have.
const T = (id, status, title, type = 'feature', priority = 'medium', more = {}) => ({ id: String(id), status, title, type, priority, level: 'everyday', text: '', comments: [], stream: '', waits: [], made: '12 Dec', ...more });
const HARBOR = [
  T(61, 'needs decision', 'Choose how guests pay', 'feature', 'high', {
    text: 'Guests can fill a basket but can\'t pay without an account. There are two ways to add it, and they differ in what you pay each month.',
    question: { title: 'Which payment service for guests?', means: 'It changes the checkout and about 3 tickets after it.', why: 'Recommended: the one the shop already uses for accounts, as there is nothing new to sign up to.', options: ['Use the one we have', 'Add a second one'] },
    comments: ['The second one is cheaper for small orders, but needs its own sign-up.'] }),
  T(58, 'needs decision', 'Should sold-out goods stay in search?', 'improvement', 'medium', { text: 'They show today, with no way to buy them. Hiding them is simple. Keeping them needs a "tell me when it\'s back".' }),
  T(66, 'in progress', 'Saved addresses at checkout', 'feature', 'high', { stream: 'Faster checkout', step: 'Build', about: 'about 20 min left', part: 0, text: 'Someone who has ordered before picks an address instead of typing it again.' }),
  T(64, 'in review', 'Show delivery costs before the basket', 'improvement', 'medium', { stream: 'Faster checkout', step: 'First review', part: 1, text: 'The cost is only seen on the last step. Show it on each product\'s page.' }),
  T(52, 'in progress', 'Order emails arrive twice', 'bug', 'high', { step: 'Waits in Fix', stuck: 'The mail service is busy. Tries again at 14:30.', part: 2, text: 'Now and then a buyer gets two emails for one order.' }),
  T(70, 'ready', 'Gift notes on an order', 'feature', 'high', { text: 'A line at checkout for a note, printed on the packing slip. 200 letters at most.\n\nIt\'s right when a note shows on the slip and in the order, and an empty one prints nothing.', comments: ['Asked for twice last week.', 'No prices on the slip when there is a note.'] }),
  T(68, 'ready', 'Search forgets what was typed after going back', 'bug', 'medium', { text: 'Go to a product from the results and back: the box is empty.' }),
  T(63, 'ready', 'Returns page in the account', 'feature', 'medium', { stream: 'Returns', lined: true, text: 'A buyer starts a return from the order.' }),
  T(72, 'ready', 'Return labels as a file to print', 'feature', 'medium', { waits: ['63'], text: 'Once a return is started, the buyer can print its label.' }),
  T(59, 'ready', 'Faster product pictures on phones', 'improvement', 'low', { level: 'everyday', text: 'They are sent at full size.' }),
  T(65, 'ready', 'Move saved cards to the new payment service', 'improvement', 'low', { level: 'risky', text: 'Cards that buyers saved are moved over. A mistake could lose them or charge the wrong one.' }),
  ...[['Wish lists', 'feature'], ['Tell me when it\'s back', 'feature'], ['A dark look for the shop', 'improvement'], ['Gift cards', 'feature'], ['Reviews with pictures', 'feature'], ['Sort search by newest', 'improvement'], ['Bundles of three at a lower price', 'feature'], ['Recently viewed goods', 'improvement'], ['Print all packing slips at once', 'improvement'], ['Pay in three parts', 'feature'], ['A page for wholesale buyers', 'feature'], ['Shorter product addresses', 'improvement'], ['Warn when stock is low', 'feature'], ['Say when the shop is closed for holidays', 'feature'], ['A map of delivery areas', 'feature'], ['Remember the chosen size', 'improvement']]
    .map(([title, type], i) => T(73 + i, 'idea', title, type, i % 5 ? 'medium' : 'low')),
  T(31, 'later', 'A second language', 'feature', 'medium'),
  T(34, 'later', 'An app for phones', 'feature', 'low'),
  T(40, 'later', 'Ship abroad', 'feature', 'high'),
  ...[[57, 'Guest basket kept for a week', '30 Dec'], [55, 'Wrong total with two vouchers', '29 Dec'], [50, 'Order history in the account', '28 Dec'], [47, 'Product pages load slowly', '22 Dec'], [44, 'Search by product code', '18 Dec']]
    .map(([id, title, done]) => T(id, 'done', title, 'feature', 'medium', { done, since: id > 54 })),
  ...[[42, 'Chat with a helper bot', 'Too much upkeep for one person.'], [36, 'Loyalty points', 'Gift cards do the job.']]
    .map(([id, title, why]) => T(id, 'dropped', title, 'feature', 'low', { why })),
];
const TIDE = [
  T(12, 'in progress', 'Show the tide for tomorrow too', 'feature', 'medium', { step: 'Build', about: 'about 10 min left', part: 0 }),
  T(9, 'ready', 'Pick a harbour by name', 'feature', 'high', {}),
  T(14, 'idea', 'A widget for the home screen', 'feature', 'low'),
  T(15, 'needs decision', 'Which harbour opens first?', 'feature', 'medium'),
  T(4, 'done', 'Times in local time', 'bug', 'high', { done: '26 Dec' }),
];
const START = { 'harbor-shop': HARBOR, 'tide-tables': TIDE, 'recipe-box': [] };

// name, what it shows, what to try
const CASES = [
  ['normal', 'A usual day', 'Press "Gift notes on an order", then Start it, then approve.'],
  ['question', 'Needs you: a question', 'Answer it in the panel, or talk about it.'],
  ['progress', 'In progress', 'A ticket being built, and one that waits.'],
  ['blocked', 'Waits for another ticket', 'Start it is off, and says why.'],
  ['closed', 'Done and dropped opened', 'Folded away until you open them.'],
  ['talk', 'Talking about a ticket', 'The lead\'s chat, with the ticket in the box.'],
  ['lead', 'State: failed, the lead can\'t be asked', 'Press "Try again".'],
  ['undecided', 'Needs a decision, with no question yet', 'It can only be talked about.'], ['risky', 'A yes for risky work', ''],
  ['quiet', 'State: nothing needs you', ''],
  ['done', 'State: all of it is done', ''],
  ['empty', 'State: no tickets yet', ''],
  ['loading', 'State: still reading', ''],
  ['unread', 'State: tickets couldn\'t be read again', 'Such as GitHub Issues with no network.'], ['unreadfirst', 'State: tickets never read', ''],
  ['down', 'State: ae isn\'t running', 'The list is as it was. Nothing can be started.'],
  ['nomatch', 'State: nothing found', ''],
  ['switch', 'Another project (a phone picks it at the top)', ''],
];
