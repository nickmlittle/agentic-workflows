// The question card and what's on it are said once, in the page's own `ask.js`, `sheet.js` and `covered.js`, which chats,
// the screens of work and the phone draw too. Here the same description is drawn with React: this stands in for the
// page's `h` while it's built.

import { createElement, Fragment } from 'react';
import { drawWith } from 'ae:kit';
import { Reply } from '../design/react/index.js';
import { Old } from './old.jsx';

const NAMES = { class: 'className', tabindex: 'tabIndex', autocomplete: 'autoComplete', onclick: 'onClick', onchange: 'onChange', oninput: 'onInput',
  onkeydown: 'onKeyDown', onsubmit: 'onSubmit', ontoggle: 'onToggle' };

/** What's typed, ticked or chosen is the reader's until what's said for it changes, as `redraw.js` has it elsewhere. */
const said = (name, value) => (el) => {
  if (!el || el.saidAs === String(value)) return;
  el.saidAs = String(value);
  if (el[name] !== value) el[name] = value;
};

function element(tag, props = {}, ...inside) {
  // What the page draws itself, such as a turning mark or an agent's words (`old.jsx`).
  if (tag === 'ae-host') return <Old key={props.name} className={props.class} build={props.build} />;
  if (tag === 'ae-reply') return <Reply key={props.name} who={props.who}>{inside}</Reply>;
  if (tag === 'ae-block') return <Fragment key={props.name}>{inside}</Fragment>;
  const given = { key: props['data-f'] || props['data-row'] || undefined };
  for (const [name, value] of Object.entries(props)) {
    if (value === false || value == null) continue;
    // A wheel that's heard through React can't be stopped from scrolling the page.
    if (name === 'onwheel') given.ref = (el) => { if (el) el.onwheel = value; };
    else if (name === 'value' && tag === 'textarea') { given.defaultValue = value; given.ref = said('value', value); }
    else if (name !== 'selected') given[NAMES[name] || name] = value;
    // The one yes goes by the design system's name for it too, and a box for words by its field's.
    if (name === 'class' && value === 'btn yes') given.className = 'btn needs yes';
    if (name === 'class' && value === 'underlined') given.className = 'link underlined';
  }
  if (tag === 'input' && ['checkbox', 'radio'].includes(props.type)) {
    given.checked = Boolean(props.checked);
    given.onChange ||= () => {};
  }
  if (tag === 'textarea') given.className = 'field';
  if (tag === 'select') {
    const chosen = inside.flat(9).find((one) => one?.props?.['data-chosen'])?.props.value;
    if (chosen !== undefined) { given.defaultValue = chosen; given.ref = said('value', chosen); }
  }
  if (tag === 'option' && props.selected) given['data-chosen'] = true;
  return createElement(tag, given, ...inside);
}

/** What `build` says, as React elements. */
export const asReact = (build) => drawWith(element, build);
