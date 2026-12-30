# How agents see the screens they make

Agents that design, build and review a screen can get a picture of it. This says what was tried first, what was built on that, what holds it shut, and what isn't done.

## What was tried, and what wasn't

Tried on 30 December 2026, on macOS 26.6.2 on Apple silicon, from inside the sandbox that `ae` puts around an agent:

| Tried | What happened |
| --- | --- |
| Chromium's smaller browser without a window (`chrome-headless-shell`, build 1259), asked for a screenshot | It stopped as it started: `bootstrap_check_in ... MachPortRendezvousServer: Permission denied`. No picture |
| Google Chrome, without a window, asked for a screenshot | It stopped as it started: its crash reporter got `Operation not permitted`. No picture |
| A sandbox of its own inside that one (`sandbox-exec`) | `sandbox_apply: Operation not permitted` |

So no browser starts in an agent's sandbox on a Mac, and one can't be given a tighter sandbox from in there. A browser for an agent has to be started by `ae`, outside.

**Not tried at all**, so nothing below is known to work until someone runs it:

- **Docker itself, with any of this.** It can't be reached from an agent's sandbox, and it wasn't looked for a way round that. The image was never built, the container was never started, and no picture was ever taken. What Docker does with the shut flags was tried for [ticket 168](https://github.com/nickmlittle/agentic-workflows/issues/168) by `scripts/try_docker.py`, with a browser in the same image as here.
- **Windows.** Nothing was run there.
- **Linux.** Nothing was run there.
- **Safari, Firefox** and any browser started outside a sandbox on the laptop itself.

To try it on a Mac with Docker: run `ae screens set-up`, choose "take screenshots" in the page's settings, give a made-up project its command and address, and have a piece of work change its page.

## What holds a browser shut

The code that makes a page is an agent's, so the question isn't only what the browser does but what that code can reach while it's looked at.

**A browser on the laptop, held by its own settings, doesn't do it.** A proxy, a block on addresses or a fresh profile can all be got round from a page: [WebRTC](designs-shut-in.md#what-a-browser-cant-be-made-to-stop) connects to other computers without asking. And the server that makes the page would run on the laptop, with all of the owner's files and network.

**On a Mac, a container with no network does.** The page's server and the browser both run inside one container:

- `--network none`: it has only its own loopback. No internet, no other computer, and no server on the laptop, `ae`'s included.
- No folder of the Mac goes in, so no tabs, no sign-ins, no key and none of `ae`'s data. What goes in is sent through its input: only the files and folders that the owner named for the project's page, and of those only what git tracks. A data file that's only on the laptop stays there, also under an ordinary name. Files that usually hold secrets are left out, no link is followed, and so is a file with a second name elsewhere.
- It can't write to its own system, has no rights to gain, runs as a plain user, and has limits on memory and processes.
- It's removed once the picture is taken, or after 150 seconds. One that the owner has open for a merge question is removed when they close it, after 15 minutes with nothing done on it, or when `ae` ends.
- It runs on this Mac. `ae` only uses Docker Desktop's own socket, whatever Docker context or `DOCKER_HOST` the owner has chosen, as those can name another machine. Where it can't find Docker Desktop there, it says so and takes no picture.

This is only as strong as Docker's own walls, and Docker has no label on what it lets through beyond those flags. Whoever can change what's at that socket on the Mac can also change where it leads.

**On Windows, there's nothing yet.** Docker can't be had on the laptop this is for. A browser can start there, but nothing that was tried holds it and the page's server off the network and the owner's files. A sandbox of Windows' own (an AppContainer, or Windows Sandbox) may do it, but none of that was tried. So on Windows `ae` says it can't look. The same on Linux.

`ae` never tries another way. If the container can't be had or a picture can't be taken, the agent is told why, and told to go on without and say that it hasn't seen it.

## What was built

- **A setting per laptop, "How agents look at a screen":** none, only take screenshots, or steer the browser. It's none until you choose. With none, no agent has anything to look with, and `ae` doesn't even ask whether Docker is there. It's asked again at each look, so a change also holds for an agent that's already at work.
- **Per project, how its page is started with made-up data:** a command, the address on the container's own loopback where it then answers, and the files it needs for that, made-up data included. Said once, in the project's settings. Without all three, there's nothing to look at. A look that names no path opens the address as it's given. Where the page's server answers with an error, there's no picture. A designer can still look at the drawing it's making, which is a single file.
- **`ae screens set-up`** makes the image, on a Mac. It's the only step that fetches from the internet, and only you can run it. Once you've chosen a way to look, `ae doctor` says whether pictures can be taken.
- **A `look` tool** for designers, builders and reviewers, when the setting is on. It takes a width, a height and a path. With "steer", also up to 20 steps: click, fill in, press a key. `ae` takes the picture, keeps it in its own data folder and gives the agent a copy to read.
- **A reviewer** also gets the last six pictures that others took for the work.
- **The question about a merge** shows the pictures. Where none of them is of the files as they are now, `ae` also says "No agent has seen this" and what to look at first.
- **For work built from a chosen design**, that question has the finished screen beside the design, and you can try both. Each runs in a shut container of its own that stays open, the finished one from the files of the commit that you're asked about. Your browser only gets pictures of them, and sends your clicks, keys and scrolling. So none of an agent's code runs on the laptop. Without a design, you can try the finished screen the same way.
- **"Show it"** on a difference opens the finished screen at the size and path of the agent's picture of that difference, and does its steps again. The design opens at its start, as it can't be told how to get there. Where no picture shows the difference, `ae` says so and opens both at their start.

## What a picture can't tell you

- **The code that's looked at made the picture.** The page's server runs in the same container as the browser, so code that's made to deceive can show the browser something else than it shows you. A picture shows what the page did that once.
- **It's from the moment it was taken.** `ae` marks one that isn't of the files as they are now.
- **An agent that looked may have missed things.** `ae` still asks you to look.
- **The browser is Chromium on Linux,** without your fonts. It isn't what you or your users see.

## Not done

- **Trying a screen at a merge question was never run.** No Docker and no browser were to be had where it was built. It needs the setting to be other than none, and a Mac with Docker: without them there's no screen to try.
- **It's a screen through pictures,** not the page itself. You can't select or copy text, hovering shows nothing, and each click takes a moment.
- **The container only has Python's standard library.** A page that needs Node, or packages that aren't part of Python, doesn't start in there, and the agent is told what the server said. Running a project's own tools in Docker is [ticket 167](https://github.com/nickmlittle/agentic-workflows/issues/167).
- **Whether Codex reads the picture** from its file wasn't tried.
- **Windows and Linux** have no way to look.
- **Pictures aren't cleared away** when a piece of work is. They're in `screens` in `ae`'s data folder.
