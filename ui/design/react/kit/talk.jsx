// What a conversation is made of: what an agent wrote, what it asks, what it found, and the counts that open.
import { Chevron, StateMark } from './marks.jsx';
import { names } from './names.js';

/** An agent's reply, as plain text on the page, with `who` said it over it. The app gives the words as elements. */
export function Reply({ who, children }) {
  return <div className="reply prose">{who && <p className="who">{who}</p>}{children}</div>;
}

/**
 * A question: what's asked (`title`, then `children`), then its `answers`, then `own` for your own words. A short
 * one has no title. With `stacked` the answers go under the words, and with `page` it is the only thing on a pane and
 * has no frame. `label` names it to someone who can't see it, where `title` isn't words.
 */
export function Question({ title, label = typeof title === 'string' ? title : undefined, stacked, page, answers, own, children }) {
  return (
    <div className={names('question', stacked && 'stacked', page && 'open-page')} role={label && 'group'} aria-label={label}>
      <div className="what">{title && <h3>{title}</h3>}{children}</div>
      {answers && <div className="acts">{answers}</div>}
      {own && <div className="own">{own}</div>}
    </div>
  );
}

/** What was found: `Finding`s, one under another. */
export const Findings = ({ children }) => <ul className="findings">{children}</ul>;

/**
 * One finding: how much it matters (`weight`, strong with `must`), a mark for what came of it (`state` and `label`,
 * as StateMark takes them), and what was said (`title`, then `children`).
 */
export function Finding({ title, weight, must, state = 'todo', label, children }) {
  return (
    <li>
      {weight && <span className={names('weight', must && 'must')}>{weight}</span>}
      <StateMark state={state} label={label} />
      <div><b>{title}</b>{children}</div>
    </li>
  );
}

/** What's so, one line for each `Fact`. */
export const Facts = ({ children }) => <ul className="facts">{children}</ul>;

/** One fact, with the app's own `mark` before it, such as a StateMark. */
export const Fact = ({ mark, children }) => <li>{mark}<div>{children}</div></li>;

/**
 * Counts that open what they count. `counts` are `{ key, words, bad, chevron }`, with `chevron: false` for one that
 * has something else after its words, such as a meter. `shown` is the key of the one that's open, and
 * `onShow(key)` is told of a press, also on that one.
 */
export function Counts({ label = 'So far', counts, shown, onShow }) {
  return (
    <div className="counts" role="group" aria-label={label}>
      {counts.map((one) => (
        <button key={one.key} type="button" className="count" data-f={`count:${one.key}`} aria-expanded={shown === one.key} onClick={() => onShow(one.key)}>
          {one.bad ? <span className="bad">{one.words}</span> : one.words}
          {one.chevron !== false && <Chevron />}
        </button>
      ))}
    </div>
  );
}
