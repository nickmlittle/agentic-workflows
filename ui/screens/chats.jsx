// A phone's Chats: each project with its streams and chats, and what's finished or put away. On a laptop that's ae's
// own sidebar. What's listed is `page.js`'s, which the sidebar draws too.

import { Group, ListLayout, NeedsDot } from '../design/react/index.js';
import { Line } from './now.jsx';
import { asReact } from './card.jsx';
import { BAR, down, SIDE } from './shell.jsx';

const row = ({ f, name, tail, needs, href, make }) => (
  <Line key={f} f={f} href={href || undefined} onPress={make} needs={needs} mark={needs && <><NeedsDot /><span className="unseen">waits for you</span></>}
    name={name} why="" num={tail || undefined} />
);

export function Chats({ context, view }) {
  const { projects, finished } = view.list(), form = asReact(() => view.form());
  const open = view.isOpen();
  return (
    <ListLayout name="chats" side={SIDE} bar={BAR} head={<h1>Chats</h1>} banner={down(context)}>
      {projects.map(({ p, rows }) => (
        <Group key={p.id} title={<><a className="link" data-f={`name:${p.id}`} href={view.planAt(p.id)}>{p.name}</a>{view.needs(p.id) && <NeedsDot />}</>}
          acts={<button type="button" className="icon-btn" data-f={`menu:${p.id}`} aria-label={`${p.name} menu`} onClick={() => view.menu(p.id)}>…</button>}>
          {rows.map(row)}
          {view.healthAt(p.id) && <Line f={`sidehealth:${p.id}`} href={view.healthAt(p.id)} name="Health" why="" num="slow tests" />}
        </Group>
      ))}
      <div className="ae-look">{form && <div>{form}</div>}</div>
      {finished.length > 0 && <>
        <button type="button" className="link muted" data-f="finished" aria-expanded={open} onClick={view.toggle}>{`Finished, ${finished.length}`}</button>
        {open && <Group>{finished.map(row)}</Group>}
      </>}
      <Group><Line f="settings" href="#settings" name="Settings" why="" num={view.trouble() || undefined} /></Group>
    </ListLayout>
  );
}
