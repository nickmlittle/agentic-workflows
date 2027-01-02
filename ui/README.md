# The screens that are built with React

Now, Decided, Health, New, Plan and backlog, and Settings, on the design system's two layouts. The rest of ae's page is plain
JavaScript in `src/ae/service/page`.

    npm ci --ignore-scripts   # once
    npm run build             # after any change here. Commit what it builds, in `page/new/built`

| Folder | What's in it |
| --- | --- |
| `screens` | ae's six screens. `screens.css` is the little that's ae's own |
| `design` | The design system's stylesheets and React parts, copied unchanged from its commit 0d5e6d3 |

`page/new/redraw.js` and `page/new/menus.js` are the design system's files from the same commit.

A fix to a shared part is made in the design system and copied in here, never edited here.

ae itself needs no Node: it serves what was built and committed. `tests/test_page_react.py` says if that's out of date.
