// ae's sidebar, and on a phone its bar and +, on the design system's parts. They have one root of their own, which
// lies over the empty column that each screen's layout leaves for them, so that the sidebar keeps the reader's place
// from screen to screen. What's listed is `page.js`'s, which a phone's Chats draws too.

import { Bang, Chevron, Fab, Icon, Menu, NavItem, NeedsDot, SideGroup, Sidebar, Spinner, StateMark, TabBar } from '../design/react/index.js';
import { asReact } from './card.jsx';

const SHAPES = {
  gear: 'M12 9a3 3 0 1 0 .01 0zM12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2', pulse: 'M3 12h4l3-7 4 14 3-7h4',
  plus: 'M12 5v14M5 12h14', now: 'M4 11l8-7 8 7v9H4z', chats: 'M5 5h14v10H10l-5 4z', backlog: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  check: 'M5 12l4 4 10-10',
};
const icon = (name) => <Icon><path d={SHAPES[name]} /></Icon>;

/** What `page.js` says for a menu, as the shared one takes it. */
export const items = (list) => list.filter(Boolean).map(({ f, icon: name, ...one }) => ({ ...one, 'data-f': f, ...(name && { icon: icon(name) }) }));

/** A dot and words, where a setting isn't saved yet. */
const NotSaved = () => <><i className="dot-ink" aria-hidden="true" />not saved</>;

/** How an agent stands, as a mark with a word for a screen reader. */
function Stands({ needs, stuck, stands }) {
  if (stuck) return <Bang />;
  if (needs) return <NeedsDot />;
  if (!stands) return null;
  const [shape, word] = stands;
  if (shape === 'turn') return <Spinner label={word} />;
  return <StateMark state={shape === 'ring' ? 'todo' : 'paused'} label={word} />;
}

/** A stream or a chat, and under a project an agent at work. One with no chat yet is a button that makes it. */
function Place({ f, name, tail, needs, current, href, make, agent, title }) {
  if (agent) {
    return (
      <NavItem href={href} data-f={f} title={title} className={agent.stuck ? 'agent bad' : 'agent'} tail={tail}
        mark={<span className="agent-mark"><Stands {...agent} /></span>}>{name}</NavItem>
    );
  }
  // One with no chat yet has no address: pressing it makes the chat.
  const press = href ? undefined : (e) => { e.preventDefault(); make(); };
  return <NavItem href={href || '#'} onClick={press} data-f={f} title={name} current={current} waiting={needs} tail={tail}>{name}</NavItem>;
}

function Foot({ foot }) {
  const { form, finished, open, toggle, held, decided, health, settings, stops, newProject } = foot;
  return (
    <>
      {form && <div className="side-add">{asReact(form)}</div>}
      {finished.length > 0 && <>
        <button type="button" className="text-btn" data-f="finished" aria-expanded={open} onClick={toggle}>{`Finished, ${finished.length}`}<Chevron /></button>
        {open && <ul>{finished.map((one) => <Place key={one.f} {...one} />)}</ul>}
      </>}
      {held && <p className="held" role="status">{held}</p>}
      <ul>
        <NavItem href="#decided" data-f="decided" plain current={decided}>Decided without you</NavItem>
        <NavItem href="#health" data-f="health" plain current={health}>Health</NavItem>
        <NavItem href="#settings" data-f="settings" plain current={settings.current} tail={settings.unsaved ? <NotSaved /> : settings.trouble}>Settings</NavItem>
      </ul>
      <div className="side-group all-work">
        <div className="work-stops">{stops.map((one) => <button type="button" key={one.f} className="text-btn" data-f={one.f} onClick={one.run}>{one.words}</button>)}</div>
        <Menu label="Projects menu" title="Projects menu" data-f="menu:projects" items={[{ label: 'New project', run: newProject, 'data-f': 'addproject' }]} />
      </div>
    </>
  );
}

function Side({ side }) {
  const { isNew, isNow, waiting, projects, foot } = side;
  return (
    <Sidebar label="All work" title="Chats" foot={<Foot foot={foot} />}>
      <ul>
        <NavItem href="#new" data-f="new" icon={icon('plus')} current={isNew}>New</NavItem>
        <NavItem href="#now" data-f="gonow" className="gonow" plain current={isNow} tail={waiting}>Now</NavItem>
      </ul>
      {projects.map(({ id, name, href, menu, rows }) => (
        <SideGroup key={id} name={name} href={href} menu={items(menu)}>{rows.map((one) => <Place key={one.f} {...one} />)}</SideGroup>
      ))}
    </Sidebar>
  );
}

function Bar({ bar }) {
  const { view, backlog, more } = bar;
  const place = (name, href, label, shape) => ({ label, href, icon: icon(shape), current: view === name });
  return (
    <>
      <TabBar places={[place('now', '#now', 'Now', 'now'), place('chats', '#chats', 'Chats', 'chats'), place('backlog', backlog, 'Backlog', 'backlog')]} more={items(more)} />
      <Fab label="New" href="#new" />
    </>
  );
}

export function Frame({ side, bar }) {
  return (
    <div className="app">
      <div className="frame">
        {side && <Side side={side} />}
        {bar && <Bar bar={bar} />}
      </div>
    </div>
  );
}
