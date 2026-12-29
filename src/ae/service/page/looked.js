// What the owner has looked at themselves, as no agent can: a list to tick, kept in this browser. It's only for them, so
// nothing hangs on it.

import { h, remember, remembered } from './kit.js';

const LOOKED = 'ae-looked', MOST = 100; // lists whose ticks are kept
const looked = remembered(LOOKED, {});

/** Which are ticked in this list. */
export const ticksOf = (id) => looked[id] || [];
/** The list. `id` is what it's about, and `then` runs once something in it changed. */
export const drawLooks = (id, look, then) => h('ul', { class: 'sets' }, look.map((words, i) => {
  const on = ticksOf(id).includes(i);
  return h('li', {}, h('label', {}, h('input', { type: 'checkbox', checked: on, 'data-f': `${id}look${i}`, onchange: () => {
    const all = ticksOf(id).filter((each) => each !== i);
    delete looked[id]; // so that the ones looked at last are the last ones
    looked[id] = on ? all : [...all, i];
    for (const old of Object.keys(looked).slice(0, -MOST)) delete looked[old];
    remember(LOOKED, looked);
    then();
  } }), h('span', { class: 'box', 'aria-hidden': 'true' }, on ? '[x]' : '[ ]'), h('span', {}, words)));
}));
