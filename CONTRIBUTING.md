# Working on ae

The target is [PRODUCT.md](PRODUCT.md). The older design is in `docs/superpowers/specs/2026-12-24-ae-design.md`: where they differ, PRODUCT.md wins.

## Checks

Run these before pushing. They are all the tests, also the ones GitHub leaves for later:

```sh
uv run --isolated --python 3.10 pytest
python3 scripts/privacy_check.py origin/main..HEAD
```

Main asks for one check on GitHub, `Ready to merge`. It passes once every job that the change needs has passed. `scripts/checks/needs.py` sorts that out from the files, and from words in the changed lines such as `os.environ` or `encoding=`.

| When | What runs |
| --- | --- |
| Every pull request | `Checks`, on Linux: the privacy check, then the tests. For documents only, just the privacy check |
| It touches programs, files and locks, the local server, time, encoding, the environment or permissions | `Windows` too, with the same tests and the slow ones, but not those marked `git` |
| It touches installing | `Windows`, and the real installer there |
| It touches the terminal ae, worktrees, what decides the checks, or a file that no rule names | `Windows`, and `Everything`: the tests that `Checks` and `Windows` leave out, the installer and the real VS Code |
| After merging | `Everything`: all tests on Linux and Windows, the installer and the real VS Code there |
| Each night, if main changed | The same, on Macs and the newest Python too, and the tests marked `timing` five times over |
| A tag such as `v1.2` | The same as at night, and an upgrade from the release before |

Each test runs once on each system, on Python 3.10, the oldest that the new engine runs on. Only a night and a release also use the newest.

**No pull request waits for a Mac,** as GitHub's can take long to come. The full tests on the owner's Mac, on the exact commit that merges and with the latest main in it, stand in for them. That's a habit and not enforced: GitHub can't tell whether it was done, so whoever asks for the merge makes sure of it. Those tests try the Mac's installer with a stand-in for `uv`. The real one runs at night.

**A night that failed** puts no cross on main. To see how the last one went: `gh run list --workflow Nightly --limit 1`. To try all of it again, or before a night: `gh workflow run everything.yml -f thorough=true`.

To see what your change needs, once it's committed: `python3 scripts/checks/needs.py origin/main`. A new file needs a rule there, or a test fails.

`Ready to merge` says which kind of red it is. **A regression:** fix it. **GitHub's trouble:** nothing is known to be wrong, so run the job it names again. If it can't tell, it says a regression. **Over budget** is only a warning.

A pull request into another branch gets `Ready, but not for main` instead. Once it goes to main, push to it, or close and reopen it, to have it checked for main.

### Tests for the new engine

- **The budget** on GitHub is 20 seconds for the tests in `Checks` and 30 for the whole job, without the wait for a machine. The job's summary has both, and the slowest tests.
- **Rules apart from the outside.** Stages, decisions and permissions are plain code in `src/ae/rules/`, tested without a process, the network or a real wait. Hand the time in, and never sleep. A change there needs only `Checks`, so a test refuses an import from outside, such as `os` or `ae.settings`.
- **Simulate the AI tools in the same process** for nearly everything, as `tests/test_sessions.py` does. Use a stand-in program that speaks the real protocol only for what needs a real process: starting, ending and being killed. Those are in `tests/test_session_programs.py`.
- **The real Claude Code and Codex never run on GitHub,** as they need the owner's sign-in.

A test without a mark runs in `Checks`. The marks:

| Mark | For |
| --- | --- |
| `slow` | Over a second by nature, or a whole file that takes long. It's left out of `Checks`, but `Windows` runs it. One that guards against lost work or a wrong approval stays in `Checks`, however slow, and so does one that Windows skips |
| `git` | Real git throughout, which is slow on Windows. It's in `Checks`, and on Windows only in `Everything` |
| `timing` | What depends on how fast things go |
| `old` | What only protects the terminal ae. Not for new tests |
| `unheld` | What a Mac's sandbox refuses: looking at other programs with `ps`, or having a sandbox of its own. It's skipped in there, which is where `ae` runs the checks of a change to itself, and runs everywhere else |

### Writing tests

Starting git is slow on Windows. So in `Everything` the tests run there in parts, which `everything.yml` lists, and a test that needs a repo takes a copy: use the `repo` and `origin` fixtures.

Tests run in parallel, so one must not use a folder, port or lock that another does. Add `-n 0` to run them one at a time, such as for a debugger.

Never wait for another thread or program with a limit of your own, such as `thread.join(10)`: a slow machine fails that. Use `until`, `comes` or `ends` in `tests/patience.py`. They give up once nothing moves any more, and say where everything stood. `AE_STANDS=5` with `-n 0 -s` prints that every five seconds.

After changing the control panel, also press its keys in a real terminal: `uv run --with pyte python scripts/panel_in_a_terminal.py`. It has projects of its own.

This repo is public. Use invented examples, and commit with a GitHub no-reply address.

## Where things go

| Where in `src/ae` | What |
| --- | --- |
| `cli.py`, `commands/` | The commands, one file per group. They refuse by raising `AeError`. `commands/menu.py` is what `ae` alone opens. |
| `overview.py` | What the panel shows: who needs the owner and why, and how each project is doing. |
| `panel.py`, `window.py`, `pages.py` | The control panel: its frame, the terminal it's in, and its pages. Each choice calls the function of a command, so both do the same. A page is made afresh each time it's drawn, so making one must be quick: use `find` or `do` for anything slow, and never print. A page with `fits_a_phone` also works from 36 by 14, with a number for each choice: at most nine, each with an id of its own that changes with what it does. |
| `lead_break.py`, `break_pages.py` | A break taken in the panel. The first goes on in its own thread, from asking the lead for its handover to what the fresh one says. The second has its page. |
| `tidy_pages.py` | The panel's pages for tidying up: the list of every worktree, and what's shown before something is lost. A small window has pages of its own there. |
| `tidy_lead.py`, `lead_dev.py` | Tidy up's lead dev. `lead_dev.py` asks it about one worktree and checks its answer: only text, and one of the fixes ae knows. `tidy_lead.py` keeps what it was asked and said for as long as the panel is open, and has the fixes done once the owner accepts them. It gets names of settings, never a value. |
| `setup_pages.py` | The panel's pages for settings: the first run, Setup and one project's answers. |
| `plain.py` | Text for a screen. Anything an agent wrote goes through it. |
| `settings.py` | Settings and project settings. Reading never writes. |
| `tools/`, `terminals/`, `tickets/` | The three kinds of module. Each package's `__init__.py` is its interface. |
| `checks.py` | What's on the laptop, for setup and `ae doctor`. It says only what it tried. |
| `setup.py`, `screen.py` | Suggesting settings and what they need added, and the screen of `ae setup`, which the installers open. |
| `projects.py` | The questions about a project, asked the first time it's used and by `ae setup <project>`. Get a project's settings with `settings_for`. The panel changes them as `Answers`, which keep whether work stays apart from the branch: settings without a `local_main` say it may be pushed. |
| `agents.py`, `status.py` | Each agent's record: its status, and when a message may be typed. Open agents with `agents.launch`, never by calling a terminal yourself. Ask `why_not_pick_up` before giving one its last conversation. |
| `terminals/input_box.py` | What's half-typed in an AI tool's input box, by what its terminal shows. For a terminal that would type over it, such as cmux. A new tool's box has to be one it can read, or its messages wait forever: add its screens to `tests/test_input_box.py`. |
| `vscode_extension/` | The VS Code extension, in plain JavaScript. `terminals/vscode.py` packs it, installs it and talks to it. |
| `hook.py` | What an AI tool runs to report an event. It must be quick, never fail and never print. |
| `skill/` | The `ae-lead` skill, and copying it to an AI tool's folder. It may only name `ae` commands that exist, and no AI tool or terminal. |
| `briefing.py` | The first message for each role: what the skill can't know, such as the ticket and the owner's settings. |
| `files.py` | Files that several programs change at once. |
| `worktrees.py` | Making a task's worktree, and removing it only when nothing would be lost (`finish`). Also `look_everywhere`, `delete` and `put_right`, for the owner in the panel, with looser rules: never use those for an agent. A `Base` is what work starts from and is merged into: `origin`, or this laptop when the work stays here. |
| `owner.py` | Questions only the owner can answer. |
| `sessions/` | AI tools run by ae itself, without a terminal: `claude.py` through Anthropic's Agent SDK, `codex.py` through `codex app-server`. `__init__.py` is the interface and its events. `program.py` runs the tool with an environment of its own, and ends everything it started. A start with a `Sandbox` is held to it by the tool itself. If a tool has none on some system it says so in `no_sandbox`, and ae asks about its commands instead. `Over` from `send` says that the message didn't go in for sure, so it can go to the next session. After any other error it may have arrived, so never send it again by itself. |
| `service/` | ae's own service, for the page in the browser. `store.py` is the only thing that reads or changes its database: each change is whole, and has a number that a page asks from. Whether anything can be built in a project is the owner's yes to a decision of the kind `switch`: `rules/decisions.py` says which one counts, `rules/workflow.py` refuses all else, and `trying.py` tries its commands once. `schema.py` has the tables: to change them, add a step and never edit one that people have. `times.py` has how long everything took: to keep that of something new, put `with timed(store, "its kind", task=...)` around it, and nothing else is needed. It holds up nothing and never fails, and what it keeps is kinds and times, never what anyone wrote. It also reads the database, without changing it, to take all of that out as one table. A piece of work is kept as a task with its stages, attempts, evidence and findings. `saw` is only for what ae saw itself, never for what an agent says, and a worker's conversation belongs to its attempt. `checks.py` runs a project's own setup and checks in a worktree, in a sandbox on a Mac. `copies.py` makes the folder that a reviewer reads in while those run, with exactly one commit and what's installed linked in, and removes it: never what a link leads to. `merging.py` does what comes before and after the agents: it makes the worktree, looks at it, runs the checks, brings in what's new on main, merges the approved commit and tidies up. It records what it saw in the same go, and only `_push` there pushes. `web.py` is the server, whose rules each have a test that tries to break them. `__init__.py` starts it, and has the `Runner`, which is all that the server knows of the agents. `leads.py` runs each project's lead. `desk.py` has the tools a lead gets from ae, and `making.py` makes the ticket changes that were approved. `workers.py` runs an agent for one stage, a builder or a reviewer, and says how it went. It saves nothing and doesn't know which stage comes next: that's for `work.py`, which keeps the work going. Each piece of work has a `Lane` in `Works`, which does whatever `next_step` names there, one thing after another in a thread of its own, and only the checks beside a reviewer (`Beside`) have one more. `Works._decide` is the only place that says which may go on, by the rules in `rules/going.py`: how many at once, who's first, and what two of them would both change. `sharing.py` has what they share: one lock for each project's git and its merge, and the turns for tests. Locks are always taken in the order that's written there. Each thing is on record before it begins and once it's over. `Team` there is the `Runner` that the service gets, with the leads and the work. `changed.py` gives the page what changed, also while someone is still at it. `page/` is the page itself: `rules.js` works out what to show, `api.js` talks to the service and `page.js` draws. Whatever an agent wrote goes in as text, never as HTML. Its address has the key: never log it, save it or give it to an agent. |
| `rules/` | What ae decides, as plain code: which decision counts, what a lead or a worker may do, what a worker has to report, which ticket changes a yes covers. `workflow.py` has the stages of a piece of work: `next_step` says what comes next, and each `why_not_...` why something is refused. `going.py` has what each agent is asked, what comes of its report, and how the work goes in words. Nothing here touches a file, a database, the network, the clock or a program. What it needs is handed in. |
| `process.py` | Running other programs. Use it for `gh`, so tests can answer in its place. |

## Adding a module

1. Add a file named as in the package's `NAMES`, such as `tools/claude.py`, with a class for the interface, and end it with `MODULE = YourClass`.
2. Put anything it can't do in `cannot`, with what the owner does by hand instead.
   If it needs something added to another program's folder, `setup_question` asks for it and is empty once it's there, `adds` names it in a few words, and `set_up` adds it. Setup calls them.
3. In a test file, subclass `ToolContract`, `TerminalContract` or `StoreContract` from `tests/contracts.py` and give it what it asks for. A tool that reports status also gives `events`, and needs its own test that it really reports: run the hooks it was launched with, as in `tests/test_claude.py`.

A tool gets the skill by naming its `skill_folder`. Its `use_skill` is the message that starts it. The skill must never start by itself: test that with the real tool, and that agents can read the files beside `SKILL.md` without asking.

A start with `reads` is for an agent that only reads. The tool itself has to hold it to that, and keep it from opening the files named in `never`, whatever it's told or finds in a file. If it can't, it says so in `cannot`, and ae doesn't open one. Try that with the real tool.

A tool's `report` says what each event means. If a question to the owner can be on screen before the event that says so, report `MAY_COME` when the step begins and `NONE` when it ends. Messages wait in between, as typing one could answer the question.

Report something after the start once the message an agent was opened with has gone in. Messages wait until then too: Claude Code clears its input as it takes that one in, and a message typed just before would be lost.

The VS Code tests run the real extension in a stand-in for VS Code, which needs [Node.js](https://nodejs.org). After changing it, also run `uv run python scripts/try_vscode.py`, which tries it in the real VS Code, in a profile of its own.

An AI tool in `sessions/` subclasses `SessionContract` and `ProgramContract` from `tests/session_contract.py`, with a stand-in in `tests/standin_sessions.py` that speaks its protocol. The first has it in the test's own process, the second as a program. Both tools have to pass the same tests, so what one can't do isn't in the interface. After changing one, or the version of `claude-agent-sdk`, also run `uv run --no-project python scripts/try_sessions.py`. It has a short real conversation with each, which takes a little of your allowance.

After changing what a worker may do, or how its sandbox is set up, also run `uv run --no-project python scripts/try_worker.py`. It tries all that a builder and a reviewer can't do in each real tool's sandbox, in a made-up project: Claude Code's agent runs the tries itself, and for Codex, whose agent declined to, `codex sandbox` does. It opens nothing of yours, so keep it that way: a new place goes in `SIGN_INS` or `REMEMBERS`, and gets a made-up one there. With `--stop` it stops one in the middle, and with `--as-on-windows` it shows what Claude Code asks where it has no sandbox. It takes a little of your allowance too.

After changing how a piece of work goes on, also run `AE_EVERY_MOMENT=1 uv run pytest tests/test_service_engine_killed.py`, which ends `ae` at every moment there is, with one piece of work and with three, and takes a while, and `AE_SEEDS=200 uv run pytest tests/test_service_engine_random.py`. If a seed fails there, `AE_SEED=` with its number runs only that one. `AE_BUSY=40 uv run pytest tests/test_service_engine_busy.py` has the owner press things while several go on with real threads. Then run `uv run python scripts/try_work.py`: a real Claude Code builds something small there and a real Codex reviews it, in a made-up project. With `--yes --model haiku` it answers itself and takes the least.

After changing how the page shows a piece of work, run `uv run python scripts/try_page.py` and look at it. Its projects and agents are made up, so it takes nothing of your allowance and needs no network, but the service, git and the merge are real. `--list` tells which states it can begin in, and `--still` keeps it there. Look at each in a wide window and at the size of a phone.

To see whether a project's tests can run in Docker, also those in a browser, run `python3 scripts/try_docker.py` with Docker running. It sends a made-up project into a container that's shut, tries to get out from inside, and kills runs halfway to see what stays behind. It removes what it adds to Docker, and nothing else. With `--of` and `--checks` it runs another project's last commit. ae itself doesn't use Docker.

To have ae do real work on itself, run `uv run python scripts/try_real.py` in a terminal of your own, on a Mac. It opens a second ae with one project, where you switch work on as anywhere else: a fresh copy of this repo from GitHub. **A yes to a merge there merges into the real main,** and its agents use your allowance. Its settings, data, tickets and projects are all in `ae-real` in your home folder, and it says how to throw that away. The first time, it runs the full tests in the sandbox, as ae will for each piece of work. Commits there have the name and no-reply address of the copy you start it from.

To see the page with a real lead, run `uv run --no-project python scripts/try_lead.py`. It has made-up projects, and data of its own.

Tests never open real tools or terminals: use the `standin_tool`, `standin_terminal` and `gh` fixtures. Every test has its own home folder. `tests/own_home.py` fails one that would use your real ae folders, or that ends while a thread it started is still at work: end that thread in the test or its fixture.
