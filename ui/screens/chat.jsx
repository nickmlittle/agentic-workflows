// A chat, and the screen of a piece of work that has no builder's chat, on the design system's layout of a talk with a
// pane beside it. What they say and do is `chat.js`'s and `work.js`'s, which hand over what to draw as React elements.

import { Pane, TalkLayout } from '../design/react/index.js';
import { pinned } from './now.jsx';
import { SIDE } from './shell.jsx';

/** Held in an element of its own, which `look.css` draws as it always has. */
const held = (inside, className = 'ae-look') => <div className={className}>{inside}</div>;

export function Chat({ view }) {
  const { beside } = view;
  const pane = beside && (beside.answering
    ? <Pane key="answering" title="To answer" actions={beside.answering.shut} foot={beside.answering.foot}>{beside.answering.read}</Pane>
    : <aside key={beside.key} className="pane"><div className="ae-look hosted"><div className={beside.className}>{beside.nodes}</div></div></aside>);
  return (
    <TalkLayout name={view.name} side={SIDE} title={view.title} from={view.from} tabs={view.tabs} actions={view.actions} onBack={view.onBack}
      banner={held(view.banner)} top={<>{held(view.top)}{view.pictured && held(view.pictured, 'ae-look pictured')}</>}
      below={<>{view.asks}{view.box && <div className="below-box">{view.box}</div>}</>}
      start={view.start} pane={pane} size={beside?.size} onPane={view.onPane} answering={Boolean(beside?.answering)}>
      {view.talk}
    </TalkLayout>
  );
}

export { pinned };
