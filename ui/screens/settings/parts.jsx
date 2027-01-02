// What the forms of Settings are made of, in the design system's classes.

import * as its from 'ae:settings';
import { Chevron, Tick } from '../../design/react/index.js';

export const names = (...all) => all.filter(Boolean).join(' ');

export const Mine = () => <span className="unsaved"><i className="dot-unsaved" aria-hidden="true" />not saved</span>;
export const isChanged = (scope, field) => its.edits.get(scope)?.[field] != null;
const changed = (scope, field) => isChanged(scope, field) && <Mine />;
export { changed };

export function Why({ scope, field }) {
  const words = its.ui.wrong[scope]?.[field];
  return words ? <p className="trouble" role="alert" id={`why-${field}`}>{words}</p> : null;
}
export const faulty = (scope, field) => (its.ui.wrong[scope]?.[field] ? { 'aria-invalid': 'true', 'aria-describedby': `why-${field}` } : {});

export const Part = ({ title, id, children }) => <section className="lp-part" id={id}>{title && <h3>{title}</h3>}{children}</section>;
export const Hint = ({ children }) => <p className="hint">{children}</p>;

/** A heading that opens and shuts what's under it. */
export const Fold = ({ f, id, title, open, unsaved }) => (
  <h3><button type="button" className="fold-head" data-f={f} aria-expanded={open} onClick={() => its.fold(id, open)}>{title}{unsaved && <Mine />}<Chevron /></button></h3>
);

const said = (words) => (Array.isArray(words) ? words.map((one, i) => (one.code ? <code key={i}>{one.code}</code> : one)) : words);
export const Under = ({ field, about }) => (about ? <p className="hint" id={`hint-${field}`}>{said(about)}</p> : null);

/** The box for a value. Enter saves, as Save does. */
export function Box({ context, scope, field, short, ...more }) {
  const described = names(its.HINTS[field] && `hint-${field}`, its.ui.wrong[scope]?.[field] && `why-${field}`);
  return (
    <input type="text" className={names('field', short && 'short')} autoComplete="off" spellCheck={false} data-f={`${scope}${field}`} placeholder={its.HINTS[field]?.[1]} {...faulty(scope, field)} {...more}
      aria-describedby={described || undefined} value={its.valueOf(scope, field) ?? ''} onChange={(e) => its.change(scope, field, e.target.value)}
      onKeyDown={(e) => { if (e.key === 'Enter' && !context.down) { e.preventDefault(); its.enter(scope, field); } }} />
  );
}

export function Text({ context, scope, field, label, about = its.HINTS[field]?.[0], ...more }) {
  return (
    <div className="set">
      <label><span className="label">{label}{changed(scope, field)}</span><Box context={context} scope={scope} field={field} {...more} /></label>
      <Why scope={scope} field={field} /><Under field={field} about={about} />
    </div>
  );
}

/** One of a few, all of them in sight. `options` has [value, words, whether it can't be chosen] for each. */
export function Choose({ scope, field, label, options, about, now = its.valueOf(scope, field), pick = (value) => its.change(scope, field, value) }) {
  return (
    <fieldset className="set" {...faulty(scope, field)}>
      <legend className="label">{label}{changed(scope, field)}</legend>
      <div className="segmented">{options.map(([value, words, off]) => (
        <label key={value}><input type="radio" name={`${scope}${field}`} value={value} checked={value === now} disabled={Boolean(off)} data-f={`${scope}${field}${value}`} onChange={() => pick(value)} /><span>{words}</span></label>
      ))}</div>
      <Why scope={scope} field={field} />
      {[about].flat().filter(Boolean).map((one) => <Hint key={one}>{one}</Hint>)}
    </fieldset>
  );
}

export function Select({ scope, field, options, className, ...more }) {
  return (
    <select className={names('field', className)} data-f={`${scope}${field}`} {...faulty(scope, field)} {...more} value={its.valueOf(scope, field) ?? ''} onChange={(e) => its.change(scope, field, e.target.value)}>
      {options.map(([value, words]) => <option key={value} value={value}>{words}</option>)}
    </select>
  );
}

export function YesNo({ scope, field, label, about, off = false }) {
  const on = its.valueOf(scope, field) === 'yes' && !off;
  return (
    <div className="set">
      <Tick checked={on} disabled={off} data-f={`${scope}${field}`} hint={about} {...faulty(scope, field)} onChange={() => its.change(scope, field, on ? 'no' : 'yes')}>{label}{changed(scope, field)}</Tick>
      <Why scope={scope} field={field} />
    </div>
  );
}
