import { names } from './names.js';

/**
 * The bar of steps under a talk's header. `steps` are `{ key, name, state, note }`, with `state` 'done', 'current',
 * 'stuck', 'skipped' or none for one not begun. With `onShow(key)` a step can be pressed to see it, and `shown` is the
 * one that is. A build's stage that has not begun can't be. `stages` is a build's bar, with its names alone; otherwise it's a piece of work's, with a `note` each.
 */
export function Steps({ label = 'Steps', steps, shown, onShow, stages }) {
  return (
    <ol className={names('steps', stages ? 'pressed' : 'band')} aria-label={label}>
      {steps.map((one) => {
        const here = shown === one.key;
        const inside = <><i />{stages
          ? <span>{one.name}</span>
          : <span className="step-label"><b>{one.name}</b>{one.note && <> <span className="muted">{one.note}</span></>}</span>}</>;
        return (
          <li key={one.key} className={names(one.state, stages && here && 'shown')}>
            {onShow
              ? <button type="button" data-f={`step:${one.key}`} onClick={() => { if (one.state || !stages) onShow(one.key); }}
                  {...(stages ? { 'aria-current': here ? 'step' : undefined, 'aria-disabled': one.state ? undefined : true } : { 'aria-pressed': here })}>{inside}</button>
              : inside}
          </li>
        );
      })}
    </ol>
  );
}
