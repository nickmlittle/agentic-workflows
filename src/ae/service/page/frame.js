// The frame that a design runs in, for every screen that shows one. A design is code that an agent wrote, so the browser
// shuts it in, and the page never sends it anything. See docs/designs-shut-in.md.

import { h } from './kit.js';

/** The one place where the page makes a frame for a design, wherever it's shown. */
export function shutFrame(address, title, onload, more) {
  return h('iframe', { sandbox: 'allow-scripts', referrerpolicy: 'no-referrer', title, ...more, onload, src: address });
}
