# The sources of `backlog2a.html`

The whole drawing (Now, the chats and the backlog) is one page, put together from the files here. Change these and build, rather than the page. From the root of the repo:

    python3 docs/drawings/255-directions/src/build.py
    bash docs/drawings/255-directions/src/steps/steps.sh
    node docs/drawings/255-directions/src/steps/new.mjs

`steps.sh` needs `uv` and Google Chrome. `new.mjs` needs Node and finds Chrome where a Mac keeps it, or where `CHROME` says. Each line that fails starts with `FAIL`.

The content is made up: keep it so.
