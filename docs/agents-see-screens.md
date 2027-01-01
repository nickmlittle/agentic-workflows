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
- **`scripts/try_page.py --door`**, with its `none` state: the address it's given leads to the page, signed in, also a second time. With its `busy` state and `--still`, the address leads to the page's sign-in too, and what the page is then sent stays the same from one asking to the next, but for the time of day. Its other states weren't tried this way.
- **The set-up of `ae`'s own page**, in a fresh clone without `uv.lock`, with a new Python 3.12 environment and an empty home folder in place of the image. It was given what `ae` would send: the set-up command got the packages and built `claude-agent-sdk` from source. Then the page command, run on only the files listed below, served the page, and its sign-in worked. No browser opened it. `/tmp` and the certificates were pointed elsewhere for this, as the agent's sandbox needs.
- **What Codex is sent.** The shape of a tool's answer with a picture matches what `codex app-server generate-json-schema --experimental` says for Codex 0.180.0.
- **A Codex conversation from before the tool**, resumed with the real Codex 0.180.0 and a stand-in for the model on this laptop: it goes on in a new thread that has the tool and what was said before.
- **The script that runs in the container**, outside one, with a stand-in for the browser: a step that took effect is kept when what comes after it fails.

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

That tries the container. It doesn't try the agents or the merge record: the walkthrough below does.

## Trying it with real agents

This has a lead and a Codex agent look at a made-up shop, and has `ae` merge a change to it by itself. It needs a Mac with Docker running, Claude Code and Codex signed in, and `ae setup` done. It uses your AI tools, so it counts against your usage. **Nobody has run it yet.** What you should see is what the code is written to do.

1. In the checkout of `ae`, make the shop, in your projects folder (here `~/Projects`):

   ```
   uv run python scripts/try_screens.py --project ~/Projects/made-up-shop
   ```

2. Run `ae`, choose "Start on a repo I already have", pick `made-up-shop`, and have its work stay on this laptop.
3. Run `ae app`. In the shop's settings:

   | Setting | What to put |
   | --- | --- |
   | Command that starts its page | `node server.js` |
   | Where its page answers | `http://127.0.0.1:8000/` |
   | Files its page needs | `package.json, server.js, data` |
   | Command that fetches what its page needs | `npm install --no-audit --no-fund` |
   | Command that checks it | `git grep -q "Made-up shop" -- server.js` |

   The check only looks for a word, so that `ae` has one to pass before it merges by itself.
4. Run `ae screens set-up`.
5. **The lead looks.** Write to the shop's lead:

   > Open the shop's page with your look tool. Click "Add a box", then, on the same screen, "Add tape". Then take 5 frames of the moving square. Tell me what you see in each picture. Don't change anything.

   It should name a made-up crate and a made-up lantern (from the file that git doesn't track), say "No secret file here.", say that the basket reads "In the basket: a box and tape.", and that the square is at different places in the frames.
6. **A Codex agent builds.** Write to the lead:

   > Have this built by Codex, as everyday work: a third button, "Add a label", that puts "a label" in the basket like the other two. The builder has to open the page with its look tool, click all three buttons on one screen, and say in its report what it saw and what it didn't check.

   See that the work it proposes says Codex, and approve it. Say yes if `ae` asks to switch work on. If the lead can't have Codex build it, choose Codex as "The leads' AI tool" in the settings and write it again.
7. **`ae` merges it by itself,** once the review and the check have passed. On the page, the merged work should have, for example:

   ```
   Clicked, by the builder on /: clicked “#first”, then clicked “#second”, then clicked “#third”.
   Seen: 2 pictures, 2 of them of the files as they are now: / at 1200×800.
   Seen, in the build's own words: …
   Not checked, says the build: …
   ```

   The selectors, sizes, counts and words are the agent's, so yours will differ. There's a "Clicked" line for the reviewer too if it clicked something else.
8. **What can be public only has counts.** The shop has no pull request, as its work stays on this laptop. To see that text too, do steps 1 to 7 again with a new shop that has a private repo on GitHub, and let its work leave the laptop. The pull request and its squashed commit should end with something like:

   ```
   Looked at on a screen:
   - Clicked: 3 clicks, 0 texts typed and 0 keys pressed.
   - Seen: 2 pictures, 2 of them of the files as they are now, at 1200×800.
   - Not checked: The agents name 1 thing that they didn't check.
   - What was clicked and typed, on which page, and the agents' own words are kept only where ae runs, as a page can show the owner's own data.
   ```

9. **Where it can't look.** Quit Docker Desktop and ask the lead to look again. It should say that it couldn't, and why, and not try another way.

When you're done, you can delete `~/Projects/made-up-shop`.

## What holds a browser shut

The code that makes a page is an agent's, so the question isn't only what the browser does but what that code can reach while it's looked at.

**A browser on the laptop, held by its own settings, doesn't do it.** A proxy, a block on addresses or a fresh profile can all be got round from a page: [WebRTC](designs-shut-in.md#what-a-browser-cant-be-made-to-stop) connects to other computers without asking. And the server that makes the page would run on the laptop, with all of the owner's files and network.

**On a Mac, a container with no network does.** The page's server and the browser both run inside one container:

- `--network none`: it has only its own loopback. No internet, no other computer, and no server on the laptop, `ae`'s included.
- No folder of the Mac goes in, so no tabs, no sign-ins, no key and none of `ae`'s data. What goes in is sent through its input: only the files and folders that the owner named for the project's page. Of those, also files that git doesn't track, so **agents see the real data that you name there**. Files that usually hold secrets, by their names, are left out, no link is followed, and so is a file with a second name elsewhere. Some names only count where git ignores the file, such as `credentials/settings.py`, as they're usual for code too: ignored, it stays out.
- It can't write to its own system, has no rights to gain, runs as a plain user, and has limits on memory and processes.
- It's removed when the agent ends, after 15 minutes with nothing done on it, or when `ae` ends.
- It runs on this Mac. `ae` only uses Docker Desktop's own socket, whatever Docker context or `DOCKER_HOST` the owner has chosen, as those can name another machine. Where it can't find Docker Desktop there, it says so and takes no picture.

**Making a project ready isn't shut.** Its set-up command runs with the network, so that it can fetch packages. It sees only what's committed in the project's main folder, without files that usually hold secrets, and it starts only at your yes or your command. It does run the code of the packages that it fetches, and whatever of the project's own code it calls. Of the project's folder, the image the page runs in only keeps `node_modules` and `.venv`, so the rest of what's committed isn't there for the page to read.

This is only as strong as Docker's own walls, and Docker has no label on what it lets through beyond those flags. Whoever can change what's at that socket on the Mac can also change where it leads.

**This section is about the `look` tool.** A walkthrough's pictures, which `ae` takes itself, can also be taken on a Mac without Docker: see [below](#a-walkthroughs-pictures).

**On Windows, there's nothing yet.** Docker can't be had on the laptop this is for. A browser can start there, but nothing that was tried holds it and the page's server off the network and the owner's files. A sandbox of Windows' own (an AppContainer, or Windows Sandbox) may do it, but none of that was tried. So on Windows `ae` says it can't look. The same on Linux.

For the `look` tool `ae` never tries another way. If the container can't be had or a picture can't be taken, the agent is told why, and told to go on without and say that it hasn't seen it.

## A walkthrough's pictures

In a walkthrough, a developer of `ae`'s reads the code and names up to 8 screens, with what to click to get to each. Then `ae` takes a picture of each itself, outside any worker, at 390 by 844 points as on a phone. The screens show as tabs beside the talk, with "Take again", and why there's none where one couldn't be taken.

That developer doesn't get your data. Their copy of the project has only what git has, and the project's main folder is shut for them, as is wherever a data file that's a link really is. What you keep elsewhere isn't shut by this. Where the AI tool has no sandbox, as Claude Code on Windows, that developer isn't started.

**Where Docker is installed, they're taken in it,** as above, with a practice copy of your data. If it's stopped or not set up, `ae` says so.

**On a Mac with no Docker installed, `ae` takes them another way.** Ticket 189 chose never to do that. Ticket 330 reverses that choice for the walkthrough, and only for it: the `look` tool is as it was. The owner accepted it, with what's less tight, below. [What was tried first](superpowers/specs/pictures-without-docker.md) has the findings it rests on.

It needs `chrome-headless-shell`, which you install once:

```
playwright install --only-shell chromium
```

and, in the project's settings, besides what the `look` tool needs:

- **How the command takes the address and port**, with `{address}` and `{port}`, such as `--host {address} --port {port}`. It's added to the command. Begun with a name and `=`, such as `PORT={port} HOST={address}`, it's set for the command in place of that.
- **Which files are your data**, such as `data`. They needn't be listed among the files its page needs.

What the app runs on, and its packages in `node_modules` or `.venv`, have to be there already: it has no internet.

What holds it:

- **A new folder** in `ae`'s data folder that only you can read, with the files from the project's main folder. It's deleted afterwards.
- **A practice copy of the data.** A SQLite database is copied as it stands, also while the real one is in use, and other files are copied. No link is followed, and files that usually hold secrets stay out, by their names. So clicking changes nothing real. A database that's closed and can't be opened for reading alone stops it: open the app once and try again. A database server isn't covered.
- **One Mac sandbox** around the app and the browser, which lists what may be read, allows that run's port only and passes only `PATH`, `HOME`, `TMPDIR` and `LANG`. It isn't the sandbox of the checks.
- **It's first started without your data,** to see what it listens on, so the command that starts its page has to make up data when yours isn't there. With the data it's looked at again, as soon as it listens and before each page is opened. If it listens on anything but this Mac, it's stopped: no picture.
- **Everything it started is stopped,** also a child that took a session of its own, and what's left of a run when `ae` was killed is stopped when `ae` starts again.

**What's less tight than Docker:**

- **There's no walled-off network.** An app that listens on every address can be reached from your network until `ae` sees it, and the sandbox can't keep it from doing so. An app that begins to later is only seen before the next page, or at the end.
- **It runs on your Mac, as you,** held by the sandbox alone. Apple calls `sandbox-exec` deprecated. The browser runs without a sandbox of its own.
- **It can read the system's folders and what its programs are installed in,** which for Node from Homebrew is all of `/opt/homebrew`, and the names and sizes of other files whose path it guesses. A few of the Mac's own services can be called.
- **No limit** on memory, processor or disk.
- **The app and the browser share that sandbox,** so an app could spoil or fake its own pictures.
- **The browser has no WebGL.**

**On Windows and Linux** `ae` takes none, with Docker or without, as its Docker way is for a Mac only, and it says so.

## A practice copy at Your check

On a Mac with no Docker installed, `ae` starts a practice copy of the app for you to try, and the Your check step says where to open it:

- **For a bug fix**, of the exact commit that would merge, once every review and check that the work needs has passed. A newer commit stops it until that one has passed too.
- **For a new feature**, of what its tickets were merged into, with all of them.

It needs the same settings as a walkthrough's pictures, but no browser of `ae`'s. It's started as for those: the same sandbox, the same practice copy of your data and the same check on what it listens on, looked at again every 2 seconds. The code is that commit's; your data, and what git doesn't track of the page's files, come from the project's main folder, as do `node_modules` and `.venv`. So a change that adds a package may not start.

It stays up while the step is open. Leaving the step, pausing, stopping or switching work off, and closing `ae` stop it and all it started. Where it can't start, or ends by itself, the step says why and how to run it yourself, with "Try again". **With Docker installed, and on Windows and Linux, there's none**, and you run it yourself.

**What's less tight, besides what's above:**

- **Your own browser isn't held.** A script in the branch's page could send the practice data, which is your real data, anywhere. The step says so where it offers the copy.
- **It has no key.** Any program on your Mac can open it while it's up. Your browser also sends it the cookies that other apps on `127.0.0.1` have set.
- **If `ae` is killed**, the app goes on running until `ae` starts again.

## What was built

- **No setting per laptop.** Agents can look and steer wherever a project's app is set up. The yes that sets it up is the lead's one question about the project.
- **Per project, how its page is started**, as the lead found it and you said yes to: a command, the address on the container's own loopback where it then answers, and the files it needs, data included. Without all three, there's nothing to look at. A designer can still look at the drawing it's making, which is a single file.
- **Per project, a set-up command**, if the page needs more than Node, git and Python's standard library: packages, say.
- **The yes makes the images**, and so does `ae screens set-up`: one with a browser, and one more for each project with a set-up command. These are the only steps that fetch from the internet. Run the command again when a project's packages change. From what the set-up leaves in the project's folder, only `node_modules` and `.venv` are kept, besides what it installs on the system. So have it install what the project depends on and not the project itself (with `uv`, `uv sync --no-install-project`): anything that it builds elsewhere in the folder is gone. On a Mac, `ae doctor` says whether pictures can be taken.
- **A `look` tool** for the lead, designers, builders and reviewers, both with Claude and Codex. It takes a width, a height and a path. With "steer", also up to 20 steps: click, fill in, press a key. The screen stays open, and `go_on` does more on it as it is. `frames` gives up to 8 pictures of a movement. The pictures come with the answer, and `ae` keeps them in its own data folder.
- **A reviewer** also gets the last six pictures that others took for the work.
- **The record of a merge**, on the question and in the pull request, says what was clicked, what was seen and what wasn't checked. The pull request, and the commit that it's squashed into, only have counts and sizes, as they can be public and the words could hold your data. The full words are kept where `ae` runs. A step that took effect is in it also where no picture came after.
- **The question about a merge** shows the pictures. Where none of them is of the files as they are now, `ae` also says "No agent has seen this" and what to look at first. You don't have to look yourself.
- **For work built from a chosen design**, that question has the finished screen beside the design, and you can try both. Each runs in a shut container of its own, the finished one from the files of the commit that you're asked about. Your browser only gets pictures of them, and sends your clicks, keys and scrolling. So none of an agent's code runs on the laptop. Without a design, you can try the finished screen the same way.
- **"Show it"** on a difference opens the finished screen at the size and path of the agent's picture of that difference, and does its steps again. The design opens at its start, as it can't be told how to get there. Where no picture shows the difference, `ae` says so and opens both at their start.

## Looking at ae's own page

`ae`'s page needs its packages and git, and a way in without a sign-in. In the settings of the project that holds `ae`:

- **Command:** `python3 scripts/try_page.py busy --still --no-browser --door 8000`
- **Address:** `http://127.0.0.1:8000/`
- **Files:** `src, scripts, tests, pyproject.toml`
- **Set-up:** `pip install --root-user-action ignore uv && uv export --no-emit-project -o /tmp/needs.txt && pip install --root-user-action ignore --no-binary claude-agent-sdk -r /tmp/needs.txt`

The page shows made-up work from `scripts/try_page.py`, not yours: a busy day, with streams in several projects, work being built and questions that wait. No agent is at it, so nothing moves. For an empty page, give `none` in place of `busy --still`.

Set-up only sees what's committed, and `uv.lock` isn't. So uv picks the versions from `pyproject.toml` when the image is made: the newest that it allows, which may not be the ones on your laptop.

## What a picture can't tell you

- **The code that's looked at made the picture.** The page's server runs in the same container as the browser, so code that's made to deceive can show the browser something else than it shows you. A picture shows what the page did that once.
- **It's from the moment it was taken.** `ae` marks one that isn't of the files as they are now.
- **An agent that looked may have missed things.** The record says what it didn't check, as far as it said so itself.
- **The browser is Chromium on Linux,** without your fonts. It isn't what you or your users see.

## Not done

- **None of it was run with Docker.** See what was tried, above.
- **It's a screen through pictures,** not the page itself. You can't select or copy text, hovering shows nothing, and each click takes a moment.
- **A Codex conversation from before the tool** moves to a new thread to get it. What was said goes along, shortened if it's long, but not what its commands and tools answered.
- **At most 200 MB and 20,000 files** go in. More than that, and `ae` says it can't look.
- **Windows and Linux** have no way to look, and without Docker take no walkthrough pictures. Windows is [ticket 299](https://github.com/nickmlittle/agentic-workflows/issues/299).
- **Pictures aren't cleared away** when a piece of work is. They're in `screens` in `ae`'s data folder.
- **Images aren't cleared away** either. A changed set-up command makes a new one.
