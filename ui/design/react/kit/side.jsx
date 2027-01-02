import { Menu } from './menu.jsx';
import { Icon, NeedsDot } from './marks.jsx';
import { names } from './names.js';

/** The list of places: a laptop's sidebar. `foot` stands at its end. */
export function Sidebar({ label = 'Places', title, foot, children }) {
  return (
    <nav className="side" aria-label={label}>
      <h1 className="side-title">{title || label}</h1>
      {children}
      {foot && <div className="side-foot">{foot}</div>}
    </nav>
  );
}

/** A place in the list, to put in a `ul`. With `waiting` it has the dot and stands out; `tail` is its count;
 *  `icon` stands before it; `plain` is one that lines up with the group names. */
export function NavItem({ href = '#', current, waiting, tail, icon, mark, plain, className, children, ...more }) {
  return (
    <li>
      <a href={href} className={names('nav', icon && 'with-ico', plain && 'plain', waiting && 'waiting', className)} aria-current={current ? 'page' : undefined} {...more}>
        {waiting && <NeedsDot />}{mark}{icon}<span className="name">{children}</span>{tail !== undefined && tail !== '' && <span className="tail">{tail}</span>}
      </a>
    </li>
  );
}

/** A project in the list, with its places under it and its menu. */
export function SideGroup({ name, href, current, menu, children }) {
  return (
    <section>
      <div className="side-group">
        <h3>{href ? <a className="side-name" href={href} aria-current={current ? 'true' : undefined}>{name}</a> : name}</h3>
        {menu && <Menu label={`${name} menu`} items={menu} />}
      </div>
      <ul>{children}</ul>
    </section>
  );
}

const MORE = <Icon><path d="M5 12h.01M12 12h.01M19 12h.01" /></Icon>;

/** A phone's bar of places. `places` are `{ label, icon, href, current }`; `more` are a menu's items. */
export function TabBar({ places, more }) {
  return (
    <nav className="tabbar" aria-label="Places">
      {places.map((one) => <a key={one.label} href={one.href} aria-current={one.current ? 'page' : undefined}>{one.icon}{one.label}</a>)}
      {more && <Menu label="More" className="" items={more}>{MORE}More</Menu>}
    </nav>
  );
}

/** The square + beside the bar, for something new. */
export function Fab({ label, href, children }) {
  return <a className="fab" href={href} aria-label={label}>{children || <Icon><path d="M12 5v14M5 12h14" /></Icon>}</a>;
}
