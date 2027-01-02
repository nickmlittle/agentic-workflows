import { useId } from 'react';
import { names } from './names.js';

/** A field, or with `rows` a box of several lines. `onChange` is given the words. */
export function TextField({ rows, onChange, className, ...more }) {
  const Tag = rows ? 'textarea' : 'input';
  return (
    <Tag className={names('field', className)} {...(rows ? { rows } : { type: 'text', autoComplete: 'off' })} {...more}
      onChange={onChange && ((e) => onChange(e.target.value, e))} />
  );
}

/** A tick, or with `radio` one of several, with its words beside it and a `hint` under them. `onChange` is given
 *  whether it's ticked. `answer` is for one that's part of an answer. */
export function Tick({ radio, answer, hint, onChange, className, children, ...more }) {
  return (
    <label className={names('tick', answer && 'answer', more.disabled && 'off', className)}>
      <input type={radio ? 'radio' : 'checkbox'} {...more} onChange={onChange && ((e) => onChange(e.target.checked, e))} />
      {(children || hint) && <span>{children}{hint && <small>{hint}</small>}</span>}
    </label>
  );
}

/** One of several, as radios. `value` is the chosen one and `onChange` is given the one picked. */
export function Choices({ name, value, onChange, options }) {
  const own = useId();
  return options.map((one) => (
    <Tick key={one.value} radio name={name || own} value={one.value} hint={one.hint} disabled={one.disabled} checked={value === one.value} onChange={() => onChange(one.value)}>{one.label}</Tick>
  ));
}
