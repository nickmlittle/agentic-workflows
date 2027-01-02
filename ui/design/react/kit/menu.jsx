import { useEffect, useLayoutEffect, useRef } from 'react';
import { Icon } from './marks.jsx';
import { names } from './names.js';

// The menu is menus.js's: this draws the button and the list the way that script asks for them, and tells it when
// React has drawn. So it looks and behaves as a plain page's does. The page loads menus.js and redraw.js.

const DOTS = <Icon><path d="M5 12h.01M12 12h.01M19 12h.01" /></Icon>;
const told = (el) => el.dispatchEvent(new CustomEvent('redraw:done', { bubbles: true }));

function Item({ item }) {
  const { label, run, href, icon, tail, danger, disabled, menu, className, ...more } = item;
  const inside = <>{icon}<span className="name">{label}</span>{tail && <span className="tail">{tail}</span>}</>;
  const shared = { className: names('nav', danger && 'danger', className), onClick: run, ...more };
  return href
    ? <a href={href} {...shared}>{inside}</a>
    : <button type="button" disabled={disabled} {...shared} {...(menu ? { 'data-menu': '' } : {})}>{inside}</button>;
}

/* A laptop has no second level, so an item that opens one stands there as its items, each with its `wide` name. */
const flat = (item, before) => (item === '-' ? ['-'] : item.items
  ? item.items.filter(Boolean).flatMap((one) => flat(one, item.label))
  : [{ ...item, label: before ? item.wide || `${before} ${item.label.toLowerCase()}` : item.label }]);
const named = (item) => item.key ?? item.label;

function List({ items }) {
  return (
    <ul className="menu" hidden>
      {items.filter(Boolean).flatMap((item, i) => {
        if (item === '-') return [<li key={`-${i}`} role="separator" />];
        const { items: more, wide, key, ...own } = item;
        if (!more) return [<li key={named(item)}><Item item={own} /></li>];
        return [
          ...flat(item).map((sub, j) => {
            if (sub === '-') return <li key={`wide:${named(item)}-${j}`} role="separator" className="wide-only" />;
            const { items: _, wide: __, key: ___, ...one } = sub;
            return <li key={`wide:${one.label}`} className="wide-only"><Item item={one} /></li>;
          }),
          <li key={named(item)} className="narrow-only"><Item item={{ ...own, menu: true }} /><List items={more} /></li>,
        ];
      })}
    </ul>
  );
}

/** A button that opens a menu: "⋯", or `children` if given. `label` says what it's a menu of.
 *  `items` are `{ label, run, icon, tail, danger, disabled, href, items }`, and '-' draws a divider. Give a `key`
 *  where a label changes while the menu is open. `items` inside an item is a second level on a phone. */
export function Menu({ label, items, className = 'icon-btn', children = DOTS, ...more }) {
  const button = useRef(null);
  const last = useRef(null); /* the button as it was last drawn: with nothing to show there is none */
  const list = items.filter(Boolean);
  const open = (el) => el?.getAttribute('aria-expanded') === 'true';
  useLayoutEffect(() => {
    const was = last.current, now = button.current;
    last.current = now;
    if (open(now)) told(now);
    else if (!now && open(was)) told(document); /* its button has gone, so what was open from it goes too */
  });
  /* The same where the whole menu goes: told once the button has left the page. */
  useEffect(() => () => {
    const was = last.current;
    if (open(was)) queueMicrotask(() => told(document));
  }, []);
  if (!list.length) return null;
  return (
    <>
      <button ref={button} type="button" className={className} data-menu="" aria-haspopup="menu" aria-expanded="false" aria-label={label} {...more}>{children}</button>
      <List items={list} />
    </>
  );
}
