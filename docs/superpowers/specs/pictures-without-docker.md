# Pictures of an app without Docker

A spike (ticket 310), tried on 31 December 2026 with a made-up shop app and made-up data.

## The answer

**Yes, on a Mac.** ae can start an app and photograph it at phone size without Docker, with both held by the Mac's sandbox (`sandbox-exec`, which ae's checks already use).

**ae has to do the starting, not a worker.** In Codex's writable sandbox a browser started, but a server there couldn't listen on the Mac (`PermissionError`). Claude Code's own worker sandbox wasn't tried.

This picture was taken that way, after a tap on "Sell one" (390 by 844 points, three pixels to a point):

<img src="pictures-without-docker.png" width="390" alt="A made-up shop at phone size: Paper lantern 6 left, Enamel mug 3 left, Linen apron 12 left, each with a Sell one button">

It's less tight than Docker: see "What the app can reach".

## The way recommended

ae, outside any worker:

1. Makes a new folder that only the owner can read, inside its own data folder. ae's checks can't read that folder. A branch's code, run by a check, mustn't find a copy of real data.
2. Puts the branch's files there, and a practice copy of the data (below).
3. Picks a free port and starts, under one sandbox profile, a small driver that starts the app and then a headless browser.
4. The driver talks to the browser over a pipe (`--remote-debugging-pipe`: file descriptors 3 and 4, JSON ended by a NUL). No debugging port, and nothing to add to ae: standard library Python did it.
5. It sets the size (`Emulation.setDeviceMetricsOverride`, mobile and touch), opens the page, taps, and takes the picture (`Page.captureScreenshot`).
6. Checks what the app listens on (below), then stops everything and deletes the folder.

A run took 7 to 9 seconds here. 20 runs in a row all worked.

### The browser

Playwright's `chrome-headless-shell` (tried: Chrome 160.0.8195.19), with `--single-process --no-sandbox --disable-breakpad --disable-crash-reporter`.

- Without these flags it dies at start inside the profile (`MachPortRendezvousServer: Permission denied`). Google Chrome, as installed, died too.
- `--single-process` isn't a mode Chrome supports. A heavier made-up page (600 cards with blur and shadows, frames, storage, a worker, a service worker) worked 10 times in 10. It had **no WebGL**: a page that draws with it will look wrong.
- `--no-sandbox` turns off Chrome's own sandbox, so only the Mac's holds it.

### The profile

ae's checks profile isn't tight enough: it lets a command read most of the computer and reach every other server on it. The one tried starts from the same base (`checks.SYSTEM`, without its `(allow file-read*)`) and adds, in this order:

```
(allow file-read*)
(deny file-read* file-write* (subpath "/Users") (subpath "/Volumes") (subpath "/private/tmp") (subpath "/private/var/folders"))
(allow file-read-metadata)
(allow file-read* (subpath "<the browser's folder>") (subpath "<the run's folder>"))
(allow file-write* (subpath "<the run's folder>"))
(allow network-bind (local ip "localhost:<port>"))
(allow network-inbound (local ip "localhost:<port>"))
(allow network-outbound (remote ip "localhost:<port>"))
```

The later rule wins. The environment holds only `PATH`, `HOME`, `TMPDIR` and `LANG`, with the home and temporary folders inside the run's folder.

## What needs installing

- `chrome-headless-shell`, once, by the owner: `playwright install --only-shell chromium`. It was already on this Mac, so installing it wasn't tried. About the newer or older builds, nothing is known.
- What the app runs on. `/usr/bin/python3` and Node from `/opt/homebrew` both worked. A runtime inside `/Users` (uv's Pythons, nvm) needs a rule that lets the profile read it: not tried.
- The app's packages, before the run: it has no internet.

## What the app can reach

Tried from inside the app, held and then not held, to see that each probe works:

| | Held |
| --- | --- |
| Its practice copy | Yes |
| The real database, the real `.env`, a secret file elsewhere | No |
| Listing the home folder, `~/.ssh`, the keychains | No |
| Writing in the home folder or the real project | No |
| The internet, looking up a name | No |
| Another server on this Mac, a unix socket outside | No |
| The keychain, opening a program, listing processes, Apple events | No |
| A made-up secret in the environment | Not there |

The page in the browser also got nowhere: no internet, no other local server, no WebRTC address, no `file://` of the secret.

What is **not** held:

- **An app that listens on every address can be reached from the network.** The profile allowed it to bind `0.0.0.0`, and it answered on this Mac's network address (tried from this Mac, not from another device). The profile can name only "localhost" or everything, and "localhost" covers all of this Mac's addresses. So ae should pass the address `127.0.0.1` to the app, look after it starts (`lsof`), and stop it if it listens anywhere else.
- **A child can outlive the run.** One that takes a session of its own survived killing the process group. ae has to find and stop the app's children itself.
- System files outside `/Users` can be read (`/Applications`, `/opt/homebrew`, `/etc`), and the names and sizes of other files whose path is guessed.
- A few of the Mac's own services can be called (those in `checks.SYSTEM`).
- No limit on memory, processor or disk.
- The app, the driver and the browser share one sandbox, so an app could spoil or fake its own pictures. Separate profiles weren't tried.
- Apple calls `sandbox-exec` deprecated. ae already depends on it.

## The practice copy

The project names its data files. For each, into the run's folder, never following a link, never a secret-named file:

- A SQLite database: open the real one with `mode=ro` and use `backup()`. This was tried while the app had it open: the copy took a few milliseconds, the tap changed only the copy, and the real database and its `-wal` file were byte for byte unchanged.
- **A closed database may have no `-wal` and `-shm` files, and then `mode=ro` fails** ("unable to open database file"). With no `-wal` file, `mode=ro&immutable=1` copied it. Never use `immutable` while a `-wal` file is there.
- Other files: plain copies.

The app is then started from the run's folder with the project's start command and the port. It must take both from outside. A database server (Postgres and the like) isn't covered: this way neither copies nor reaches one. An app that needs a sign-in key to start won't have it.

## Not here

- **Windows and Linux:** nothing above holds anything there. ae should say it takes no pictures.
- **A real project:** only made-up apps were tried.

## What this changes in the plan

- **F14a** can be built without Docker, with no new Python package. It needs: the headless shell installed; a profile of its own (not the checks' one); the listening check; stopping children; and each project saying its start command, how it takes the port, and its data files. Its "Right when" should add: the app isn't reachable from the network, and nothing is left running.
- **It reverses a decision.** `looking.py` (ticket 189) takes pictures with Docker and, without it, takes none and never tries another way (`docs/agents-see-screens.md`). The owner should be told that the new way is less tight, in the ways listed above.
- **F14b:** nothing. The pictures are 390 by 844 points.
- **F14c** can start the practice copy the same way, leaving out the browser. **The owner's own browser isn't held**: a script in the branch's page could send practice data, which is real data, anywhere. The server stays held. F14c should say this where it offers the copy.
