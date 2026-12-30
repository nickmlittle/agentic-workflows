# How agents see and use the screens they make

Agents that design, build, review or lead can open a project's running page, click through it and get pictures of it. This says what was tried, what holds it shut, what was built and what isn't done.

## What was tried, and what wasn't

Tried on 30 December 2026, on macOS 26.6.2 on Apple silicon, from inside the sandbox that `ae` puts around an agent:

| Tried | What happened |
| --- | --- |
| Chromium's smaller browser without a window (`chrome-headless-shell`, build 1259), asked for a screenshot | It stopped as it started: `bootstrap_check_in ... MachPortRendezvousServer: Permission denied`. No picture |
| Google Chrome, without a window, asked for a screenshot | It stopped as it started: its crash reporter got `Operation not permitted`. No picture |
| A sandbox of its own inside that one (`sandbox-exec`) | `sandbox_apply: Operation not permitted` |

So no browser starts in an agent's sandbox on a Mac, and one can't be given a tighter sandbox from in there. A browser for an agent has to be started by `ae`, outside.

Also tried, on this laptop and without Docker:

- **A made-up Node project**, as `scripts/try_screens.py` makes it: its files pack with the data file that git doesn't track and without the `.env` beside it, `npm install` adds its package, and its server serves the page.
- **`scripts/try_page.py --door`**, with its `none` state: the address it's given leads to the page, signed in, also a second time. Its other states weren't tried this way.
- **What Codex is sent.** The shape of a tool's answer with a picture matches what `codex app-server generate-json-schema --experimental` says for Codex 0.180.0.

**Not tried at all**, so nothing below is known to work until someone runs it:

- **Docker, with any of this.** It can't be reached from an agent's sandbox, and no way round that was looked for. No image was ever built, no container was ever started, and no picture was ever taken: not of `ae`'s page, not of a Node project, and no clicks or frames. What Docker does with the shut flags was tried for [ticket 168](https://github.com/nickmlittle/agentic-workflows/issues/168) by `scripts/try_docker.py`, with a browser in the same image as here.
- **A real Claude or Codex model with the tool**, so whether it reads the pictures well. The tests have stand-ins for both.
- **Windows and Linux.** Nothing was run there.
- **Safari, Firefox** and any browser started outside a sandbox on the laptop itself.

To try it on a Mac with Docker, run this from a checkout of `ae`:

```
ae screens set-up
uv run python scripts/try_screens.py
```

The second command makes the images it needs, also for a made-up Node project, takes pictures of that and of `ae`'s own page, clicks on both, says what passed and keeps the pictures. `ae`'s page is made ready from what's committed. The images stay: `docker image ls --filter label=ae.screens`.

## What holds a browser shut

The code that makes a page is an agent's, so the question isn't only what the browser does but what that code can reach while it's looked at.

**A browser on the laptop, held by its own settings, doesn't do it.** A proxy, a block on addresses or a fresh profile can all be got round from a page: [WebRTC](designs-shut-in.md#what-a-browser-cant-be-made-to-stop) connects to other computers without asking. And the server that makes the page would run on the laptop, with all of the owner's files and network.

**On a Mac, a container with no network does.** The page's server and the browser both run inside one container:

- `--network none`: it has only its own loopback. No internet, no other computer, and no server on the laptop, `ae`'s included.
- No folder of the Mac goes in, so no tabs, no sign-ins, no key and none of `ae`'s data. What goes in is sent through its input: only the files and folders that the owner named for the project's page. Of those, also files that git doesn't track, so **agents see the real data that you name there**. Files that usually hold secrets, by their names, are left out, no link is followed, and so is a file with a second name elsewhere.
- It can't write to its own system, has no rights to gain, runs as a plain user, and has limits on memory and processes.
- It's removed when the agent ends, after 15 minutes with nothing done on it, or when `ae` ends.
- It runs on this Mac. `ae` only uses Docker Desktop's own socket, whatever Docker context or `DOCKER_HOST` the owner has chosen, as those can name another machine. Where it can't find Docker Desktop there, it says so and takes no picture.

**Making a project ready isn't shut.** Its set-up command runs with the network, so that it can fetch packages. It sees only what's committed in the project's main folder, without files that usually hold secrets, and only you can start it. It does run the code of the packages that it fetches, and whatever of the project's own code it calls.

This is only as strong as Docker's own walls, and Docker has no label on what it lets through beyond those flags. Whoever can change what's at that socket on the Mac can also change where it leads.

**On Windows, there's nothing yet.** Docker can't be had on the laptop this is for. A browser can start there, but nothing that was tried holds it and the page's server off the network and the owner's files. A sandbox of Windows' own (an AppContainer, or Windows Sandbox) may do it, but none of that was tried. So on Windows `ae` says it can't look. The same on Linux.

`ae` never tries another way. If the container can't be had or a picture can't be taken, the agent is told why, and told to go on without and say that it hasn't seen it.

## What was built

- **A setting per laptop, "How agents look at a screen":** none, only take screenshots, or steer the browser. It's none until you choose. With none, no agent has anything to look with, and `ae` doesn't even ask whether Docker is there. It's asked again at each look, so a change also holds for an agent that's already at work.
- **Per project, how its page is started:** a command, the address on the container's own loopback where it then answers, and the files it needs, data included. Without all three, there's nothing to look at. A designer can still look at the drawing it's making, which is a single file.
- **Per project, a set-up command**, if the page needs more than Node, git and Python's standard library: packages, say.
- **`ae screens set-up`** makes the image, and one more for each project with a set-up command. It's the only step that fetches from the internet, and only you can run it. Run it again when a project's packages change. From what the set-up leaves in the project's folder, only `node_modules` and `.venv` are kept, besides what it installs on the system. Once you've chosen a way to look, `ae doctor` says whether pictures can be taken.
- **A `look` tool** for the lead, designers, builders and reviewers, both with Claude and Codex. It takes a width, a height and a path. With "steer", also up to 20 steps: click, fill in, press a key. The screen stays open, and `go_on` does more on it as it is. `frames` gives up to 8 pictures of a movement. The pictures come with the answer, and `ae` keeps them in its own data folder.
- **A reviewer** also gets the last six pictures that others took for the work.
- **The record of a merge**, on the question and in the pull request, says what was clicked, what was seen and what wasn't checked. Where the pictures had files that aren't in the commit, such as your data, the pull request only has counts, as the words could hold that data.
- **The question about a merge** shows the pictures. Where none of them is of the files as they are now, `ae` also says "No agent has seen this" and what to look at first. You don't have to look yourself.
- **For work built from a chosen design**, that question has the finished screen beside the design, and you can try both. Each runs in a shut container of its own, the finished one from the files of the commit that you're asked about. Your browser only gets pictures of them, and sends your clicks, keys and scrolling. So none of an agent's code runs on the laptop. Without a design, you can try the finished screen the same way.
- **"Show it"** on a difference opens the finished screen at the size and path of the agent's picture of that difference, and does its steps again. The design opens at its start, as it can't be told how to get there. Where no picture shows the difference, `ae` says so and opens both at their start.

## Looking at ae's own page

`ae`'s page needs its packages and git, and a way in without a sign-in. In the settings of the project that holds `ae`:

- **Command:** `python3 scripts/try_page.py none --no-browser --door 8000`
- **Address:** `http://127.0.0.1:8000/`
- **Files:** `src, scripts, tests, pyproject.toml, uv.lock`
- **Set-up:** `pip install --root-user-action ignore uv && uv export --frozen --no-emit-project -o /tmp/needs.txt && pip install --root-user-action ignore --no-binary claude-agent-sdk -r /tmp/needs.txt`

The page shows made-up work from `scripts/try_page.py`, not yours.

## What a picture can't tell you

- **The code that's looked at made the picture.** The page's server runs in the same container as the browser, so code that's made to deceive can show the browser something else than it shows you. A picture shows what the page did that once.
- **It's from the moment it was taken.** `ae` marks one that isn't of the files as they are now.
- **An agent that looked may have missed things.** The record says what it didn't check, as far as it said so itself.
- **The browser is Chromium on Linux,** without your fonts. It isn't what you or your users see.

## Not done

- **None of it was run with Docker.** See what was tried, above.
- **It's a screen through pictures,** not the page itself. You can't select or copy text, hovering shows nothing, and each click takes a moment.
- **A lead's Codex conversation that's resumed** may not get the tool. A new one does.
- **Windows and Linux** have no way to look. Windows is [ticket 299](https://github.com/nickmlittle/agentic-workflows/issues/299).
- **Pictures aren't cleared away** when a piece of work is. They're in `screens` in `ae`'s data folder.
- **Images aren't cleared away** either. A changed set-up command makes a new one.
