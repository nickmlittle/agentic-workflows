# The screens that are built with React

Now, Decided, Health, New, Plan and backlog, Settings, a chat, and a phone's list of chats, on the design system's layouts.
A laptop's list is ae's own sidebar. The rest of ae's page is plain JavaScript in `src/ae/service/page`, and so are a
chat's steps, flow write-up, build panel and plan pane, until the work screens move. The page for a paired phone isn't
touched.

    npm ci --ignore-scripts   # once
    npm run build             # after any change here. Commit what it builds, in `page/new/built`

| Folder | What's in it |
| --- | --- |
| `screens` | ae's screens. `screens.css` is the little that's ae's own |
| `design` | The design system's stylesheets and React parts, copied unchanged from its commit 5db9ae8 |

`page/new/redraw.js` and `page/new/menus.js` are the design system's files from the same commit.

A fix to a shared part is made in the design system and copied in here, never edited here.

ae itself needs no Node: it serves what was built and committed. `tests/test_page_react.py` says if that's out of date.
