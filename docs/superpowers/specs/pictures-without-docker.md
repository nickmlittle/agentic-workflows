# Pictures of an app without Docker

A spike (ticket 310), tried on 31 December 2026 with a made-up shop app and made-up data.

## The answer

**Yes, on a Mac.** ae can start an app and photograph it at phone size without Docker, with both held by the Mac's sandbox (`sandbox-exec`, which ae's checks already use).

**One gap matters for real data:** the sandbox can't make an app listen to this Mac only. See "Before real data".

**ae should do the starting.** That is what worked. In Codex's writable sandbox, as set up on this Mac, a browser started but a server couldn't listen (`PermissionError`). Claude Code's own worker sandbox wasn't tried.

This picture was taken that way, after a click on "Sell one", made by the driver's script (`.click()`), not by touch (390 by 844 points, three pixels to a point):

<img src="pictures-without-docker.png" width="390" alt="A made-up shop at phone size: Paper lantern 6 left, Enamel mug 3 left, Linen apron 12 left, each with a Sell one button">

It's less tight than Docker: see "What the app can reach".

## The way recommended

ae, outside any worker:

1. Makes a new folder that only the owner can read, inside its own data folder. ae's checks can't read that folder. A branch's code, run by a check, mustn't find a copy of real data.
2. Puts the branch's files there, and a practice copy of the data (below).
3. Picks a free port and starts, under one sandbox profile, a small driver that starts the app and then a headless browser.
4. The driver talks to the browser over a pipe (`--remote-debugging-pipe`: file descriptors 3 and 4, JSON ended by a NUL). No debugging port, and nothing to add to ae: standard library Python did it.
5. It sets the size (`Emulation.setDeviceMetricsOverride`, mobile and touch), opens the page, clicks, and takes the picture (`Page.captureScreenshot`).
6. Stops everything and deletes the folder.

Between starting the app and opening the page, it must also check what the app listens on (below). That check wasn't tried.

A run took 7 to 9 seconds here. In 20 runs in a row the driver finished without an error each time (their pictures weren't compared). Those runs and the heavier page below were under a looser profile, tried first, that allowed reading anything outside `/Users`, the volumes and the temporary folders. Under the one recommended, the shop app ran 5 times and the Node app once.

### The browser

Playwright's `chrome-headless-shell` (tried: Chrome 160.0.8195.19), with `--single-process --no-sandbox --disable-breakpad --disable-crash-reporter`.

- Without these flags it dies at start inside the profile (`MachPortRendezvousServer: Permission denied`). Google Chrome, as installed, died too.
- `--single-process` isn't a mode Chrome supports. A heavier made-up page (600 cards with blur and shadows, frames, storage, a worker, a service worker) ran without an error 10 times in 10, and the one picture looked at was right. It had **no WebGL**: a page that draws with it will look wrong.
- `--no-sandbox` turns off Chrome's own sandbox, so only the Mac's holds it.

### The profile

ae's checks profile isn't tight enough: it lets a command read most of the computer and reach every other server on it. The one recommended starts from the same base (`checks.SYSTEM`, without its `(allow file-read*)`) and **lists what may be read**, so everything else is shut:

```
(allow file-read* (literal "/") (subpath "/System") (subpath "/usr") (subpath "/bin") (subpath "/sbin")
  (subpath "/Library/Developer/CommandLineTools") (subpath "/private/var/db") (subpath "/private/var/select") (subpath "/dev"))
(allow file-read-metadata)
(allow file-read* (subpath "<the browser's folder>") (subpath "<the run's folder>"))
(allow file-write* (subpath "<the run's folder>"))
(allow network-bind (local ip "localhost:<port>"))
(allow network-inbound (local ip "localhost:<port>"))
(allow network-outbound (remote ip "localhost:<port>"))
```

The environment holds only `PATH`, `HOME`, `TMPDIR` and `LANG`, with the home and temporary folders inside the run's folder.

## What needs installing

- `chrome-headless-shell`, once, by the owner: `playwright install --only-shell chromium`. It was already on this Mac, so installing it wasn't tried. About the newer or older builds, nothing is known.
- What the app runs on. `/usr/bin/python3` worked with the list above. Node from `/opt/homebrew` worked with that folder added to it. Any other runtime (uv's Pythons, nvm) needs its own folder added, and nothing wider: not tried.
- The app's packages, before the run: it has no internet.

## What the app can reach

Tried from inside the app, under the profile above. (The probes of files outside the run, the network and programs were also run with nothing holding them, to see that they work.)

| | Held |
| --- | --- |
| Its practice copy | Yes |
| The real database, the real `.env`, a secret file elsewhere | No |
| Listing the home folder, `~/.ssh`, the keychains | No |
| Writing in the home folder or the real project | No |
| The internet | No |
| `/Library/Preferences`, `/private/etc`, `/Applications` | No |
| Another server on this Mac, a unix socket outside | No |
| Looking up a name (tried under the looser profile) | No |
| The keychain, opening a program, listing processes, Apple events | No |
| A made-up secret in the environment | Not there |

The page in the browser also got nowhere: no internet, no other local server, no WebRTC address, no `file://` of the secret.

What is **not** held:

- **An app that listens on every address can be reached from the network.** The profile allowed it to bind `0.0.0.0`, and it answered on this Mac's network address (tried from this Mac, not from another device). The profile can name only "localhost" or everything, and "localhost" covers all of this Mac's addresses. See "Before real data".
- **A child can outlive the run.** One that takes a session of its own survived killing the process group. ae has to find and stop the app's children itself.
- The system folders in the list can be read, and any runtime's folder added to it (all of `/opt/homebrew` for Node). So can the names and sizes of other files whose path is guessed.
- A few of the Mac's own services can be called (those in `checks.SYSTEM`).
- No limit on memory, processor or disk.
- The app, the driver and the browser share one sandbox, so an app could spoil or fake its own pictures. Separate profiles weren't tried.
- Apple calls `sandbox-exec` deprecated. ae already depends on it.

## Before real data

An app that listens on `0.0.0.0` serves its practice copy to anyone on the same network, and ae can't prevent that from the start. So:

- ae passes the app the address `127.0.0.1`.
- Before an app gets real data, it has been run on made-up data and seen to listen on `127.0.0.1` only.
- At every start ae looks as soon as the app listens (`lsof`), and stops it if it listens anywhere else.

That still leaves a moment, and a branch can change where its app listens. Accepting this, or waiting until something can hold it, is the owner's choice.

## The practice copy

The project names its data files. For each, into the run's folder, never following a link, never a secret-named file:

- A SQLite database: open the real one with `mode=ro` and use `backup()`. This was tried while another connection had it open: the copy took under a second, the click changed only the copy, and the real database and its `-wal` file were byte for byte unchanged.
- **A closed database in WAL mode, with its `-wal` and `-shm` files gone, couldn't be opened with `mode=ro`** ("unable to open database file"). Then ae stops and says so: open the app once and try again. `immutable=1` did copy it, but it turns off locking, so a program that started writing during the copy could leave it wrong.
- Other files: plain copies.

The app is then started from the run's folder with the project's start command and the port. It must take both from outside. A database server (Postgres and the like) isn't covered: this way neither copies nor reaches one. An app that needs a sign-in key to start won't have it.

## Not here

- **Windows and Linux:** nothing above holds anything there. ae should say it takes no pictures.
- **A real project:** only made-up apps were tried.

## What this changes in the plan

- **F14a** can be built without Docker, with no new Python package. It needs: the headless shell installed; a profile of its own (not the checks' one) that lists what may be read; the listening check, and the owner's answer on the gap it leaves; stopping children; and each project saying its start command, how it takes the port, and its data files. Its "Right when" should add: an app that listens beyond this Mac is stopped, and nothing is left running.
- **It reverses a decision.** `looking.py` (ticket 189) takes pictures with Docker and, without it, takes none and never tries another way (`docs/agents-see-screens.md`). The owner should be told that the new way is less tight, in the ways listed above.
- **F14b:** nothing. The pictures are 390 by 844 points.
- **F14c** can start the practice copy the same way, leaving out the browser. **The owner's own browser isn't held**: a script in the branch's page could send practice data, which is real data, anywhere. The server stays held. F14c should say this where it offers the copy.
