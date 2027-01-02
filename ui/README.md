# The screens that are built with React

Now, Decided, Health, New, Plan and backlog, Settings, a chat, a piece of work, and a phone's list of chats, on the design
system's layouts. A laptop's sidebar, and a phone's bar and +, are the design system's too (`screens/frame.jsx`). Trying a
design covers the page. That, and the page for a paired phone, are plain JavaScript in `src/ae/service/page`.

What's in a chat and on a piece of work is described there too, with `h`, and drawn here with React (`screens/card.jsx`),
so that the phone can draw its question cards from the same words. Only an agent's words, which may still be arriving, are
filled in by `redraw.js` (`screens/words.jsx`), which keeps what's selected in them.

    npm ci --ignore-scripts   # once
    npm run build             # after any change here. Commit what it builds, in `page/new/built`

| Folder | What's in it |
| --- | --- |
| `screens` | ae's screens. `screens.css` is the little that's ae's own |
| `design` | The design system's stylesheets and React parts, copied unchanged from its commit 0bd18f3 |

`page/new/redraw.js` and `page/new/menus.js` are the design system's files from the same commit.

A fix to a shared part is made in the design system and copied in here, never edited here.

ae itself needs no Node: it serves what was built and committed. `tests/test_page_react.py` says if that's out of date.
