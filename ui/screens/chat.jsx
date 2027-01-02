// A chat, on the design system's layout of a talk with a pane beside it. What it says and does is `chat.js`'s, which
// hands over what to draw: React elements for the header, the talk and what's asked, and for the rest the page's own
// elements, which `Old` holds.

import { Pane, TalkLayout } from '../design/react/index.js';
import { pinned } from './now.jsx';
import { Old } from './old.jsx';
import { SIDE } from './shell.jsx';

/** Held in an element of its own, which `look.css` draws as it always has. */
const held = (build, className = 'ae-look') => <Old className={className} build={() => build} />;

export function Chat({ view }) {
  const { beside } = view;
  const pane = beside && (beside.answering
    ? <Pane key="answering" title="To answer" actions={beside.answering.shut} foot={beside.answering.foot}>{beside.answering.read}</Pane>
    : <aside key={beside.key} className="pane"><div className="ae-look hosted"><Old className={beside.className} build={() => beside.nodes} /></div></aside>);
  return (
    <TalkLayout name={view.name} side={SIDE} title={view.title} from={view.from} tabs={view.tabs} actions={view.actions} onBack={view.onBack}
      banner={held(view.banner)} top={<>{held(view.top)}{view.pictured && held(view.pictured, 'ae-look pictured')}</>}
      below={<>{view.asks}<Old className="below-box" build={() => view.box} /></>}
      pane={pane} size={beside?.size} onPane={view.onPane} answering={Boolean(beside?.answering)}>
      {view.talk}
    </TalkLayout>
  );
}

export { pinned };
