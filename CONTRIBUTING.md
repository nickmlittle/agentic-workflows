# Working on ae

The target is [PRODUCT.md](PRODUCT.md). The older design is in `docs/superpowers/specs/2026-12-24-ae-design.md`: where they differ, PRODUCT.md wins.

## Checks

Run only what you need:

- **While building:** the tests that go with what you changed, such as `uv run pytest tests/test_panel.py`.
- **Once, before the pull request:** the set, and the privacy check.

  ```sh
  uv run pytest
  python3 scripts/privacy_check.py origin/main..HEAD
  ```

**All the rest is GitHub's and the night's.** Don't run every test (`pytest tests`), another Python or the long engine tests yourself, unless the ticket asks for it.

`pytest` by itself runs `tests/gate`: a small set of tests that decides whether something may merge. It takes about a minute on a Mac. All other tests are in `tests`, and run at night.

| When | What runs |
| --- | --- |
| Every pull request, and main after each merge | `Checks` and `Windows`: the set, on Linux and on Windows, and the privacy check. Two machines share it on Linux and six on Windows, where what's marked `night_on_windows` waits for the night. For documents only, just the privacy check |
| It touches installing | The real installer on Windows too, and an update and going back with it |
| Each night, unless that commit had one in which every test ran | `Everything`: every test on Linux, Windows and Macs, on the oldest and the newest Python, the tests marked `timing` five times over, the installers and the real VS Code |
| A tag such as `v1.2` | `Everything` on exactly that commit, and an upgrade from the release before |
| By hand | `gh workflow run everything.yml --ref <branch>`, only if the ticket asks for more than the set |

Main asks for one check on GitHub, `Ready to merge`. It passes once the set did, and the installer where `scripts/checks/needs.py` says so. It says which kind of red it is. **A regression:** fix it. **GitHub's trouble:** nothing is known to be wrong, so run the job it names again. If it can't tell, it says a regression. **Over budget** is only ever a warning: see "Staying quick". A pull request into another branch gets `Ready, but not for main` instead. Once it goes to main, push to it, or close and reopen it, to have it checked for main.

**No merge waits for a Mac,** as GitHub's can take long to come. What only a Mac can show is in the set too, such as what its sandbox holds, so run the set on one before asking for a merge.

### What belongs in the set

Only what must never go wrong, one file for each:

| In `tests/gate` | What must never happen |
| --- | --- |
| `test_only_what_was_approved_is_merged.py`, `test_a_branch_that_was_there.py`, `test_merging_guards.py`, `test_rules_*.py` | Main gets something that the owner didn't say yes to or that wasn't checked, or gets it twice. Or something goes to another place than origin |
| `test_nothing_is_lost.py`, `test_finish_loses_nothing.py`, `test_tidying_loses_nothing.py`, `test_trying_guards.py`, `test_service_store.py`, `test_ticket_files.py`, `test_settings.py`, `test_update_loses_nothing.py`, `test_designs_stay.py` | Work, files, words or records are gone, or an older version of a design isn't what it was |
| `test_worker_limits.py`, `test_only_drawings_are_taken.py`, `test_engine_guards.py`, `test_page_to_agents.py`, `test_safeguards.py`, `test_service_checks.py`, `test_nothing_planted_runs.py`, `test_service_web.py`, `test_owner.py`, `test_local_only.py`, `test_rules_plainly.py`, `test_plainly_and_a_real_shell.py`, `test_page_permission.py`, `test_rules_reading.py`, `test_reading_in_an_opened_folder.py`, `test_designs_shut_in.py`, `test_settings_page.py`, `test_a_yes_in_the_talk.py`, `test_what_only_looks.py`, `test_only_the_chosen_design_is_built.py` | An agent, or a design it made, does, reads or sends what it may not, goes on after the owner stopped it, or starts something on words that weren't the owner's. Or the owner is asked about it in words that aren't so |
| `test_not_in_each_others_way.py`, `test_service_sharing.py` | Two agents, or two programs, change the same thing |
| `test_it_comes_back.py`, `test_leftovers.py` | After `ae` was ended, something is lost, done twice or doesn't go on |
| `test_privacy_check.py` | Something personal gets into this repo |
| `test_app.py`, `test_sessions.py`, `test_service_leads.py`, `test_service_work.py`, `test_service_copies.py`, `test_page_rules.py`, `test_page_work.py`, `test_plain.py`, `test_ticket_commands.py` | It doesn't work at all |
| `test_needs.py`, `test_ready.py`, `test_workflows.py`, `test_parts.py`, `test_night.py` | The checks themselves let something through |

A new test goes in `tests`, unless without it one of these could happen and nothing in the set would notice. To see that it does notice, break the code in that place and look. If a new test takes the set over its budget, make another one quicker, or take one out that no longer finds anything the others don't.

Tests of a whole piece of work begin from a state that's made once and then copied, as one from start to end starts git about two hundred times: `world.at("merge")` is just before the owner's yes to the merge. See `tests/gate/conftest.py`.

### Staying quick

From a push to `Ready to merge`, and from a merge to `Main is fine`, may take three minutes. Each part of the set may take 60 seconds on Linux, and 120 on Windows. Both are in `scripts/checks`, in `night.py` and `times.py`. GitHub's machines aren't all as quick, so one slow run says little. This is how going over is noticed:

- **In the pull request:** it's a warning, however long it took. A slow machine never stands in the way of a merge. A test that fails does, and so does one that hangs until the job's own limit.
- **On main:** `night.py` takes the last five runs in which tests ran. If the middle one is over, it says so and ends with 1, so `Last night` is red too, the next morning. Whoever sees that makes a ticket of it, with the command it gives, unless there is one.

A small change gets one review, of about five minutes, on what could now go wrong without anyone noticing. Mend what it finds that matters, and don't have that reviewed again. Making a test nicer after that waits for another time, unless it hides a real fault: each new push means another round of checks.

### The night

GitHub starts a night when it has time. That can be hours late, so there are three times, and one that isn't needed any more does nothing. It isn't always seen by itself either: GitHub puts no cross on main for it. So look in the morning, before anything merges:

```sh
python3 scripts/checks/night.py
```

It says how the last night went and which jobs failed, or that it never came or isn't over. It also says if main itself is red, as two changes that are each fine can break it together, or if the last release is. `Last night` says the same on main once each morning, and when run by hand: `gh workflow run last-night.yml`. GitHub often has no Mac to give. If only Macs were missing, the night counts as well, and it says what didn't run. Once the same job had none for three nights, or if it failed when it last had one, that's red. If another machine was missing, or no night came, start one: `gh workflow run nightly.yml`. If a test failed, that's a bug to mend first, in ae or in the test: that commit gets no other night by itself.

### A release

Only a commit that passed every test, on every system, Macs too, gets a tag. Ask first, and if it hasn't, start a night and wait for it:

```sh
python3 scripts/checks/night.py of origin/main
```

### Tests for the new engine

- **Rules apart from the outside.** Stages, decisions and permissions are plain code in `src/ae/rules/`, tested without a process, the network or a real wait. Hand the time in, and never sleep. A test refuses an import from outside, such as `os` or `ae.settings`.
- **Simulate the AI tools in the same process** for nearly everything, as `tests/gate/test_sessions.py` does. Use a stand-in program that speaks the real protocol only for what needs a real process: starting, ending and being killed. Those are in `tests/test_session_programs.py`.
- **The real Claude Code and Codex never run on GitHub,** as they need the owner's sign-in.

The marks:

| Mark | For |
| --- | --- |
| `timing` | What depends on how fast things go. At night it runs five times over |
| `night_on_windows` | A file of the set, or one test, that Windows leaves to the night, as it starts git or Node a lot and what it checks is the same on every system |
| `old` | What only protects the terminal ae. Never on Linux, where that never ran. Not for new tests |
| `unheld` | What a Mac's sandbox refuses: looking at other programs with `ps`, or having a sandbox of its own. It's skipped in there, which is where `ae` runs the checks of a change to itself, and runs everywhere else |

`slow` and `git` say what a test is like. They no longer decide where it runs.

### Writing tests

Starting git is slow on Windows. So at night the tests run there in parts, which `everything.yml` lists, and a test that needs a repo takes a copy: use the `repo` and `origin` fixtures.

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
| `installed.py` | Which of the installed `ae`s is in use. The service asks it, once it has its lock, whether the owner just went back from this one: then it leaves the data alone. |
| `scripts/update.py`, not in `src/ae` | What `update.sh` and `update.ps1` run. It has to work on any Python and while `ae` is replaced, so it uses only what comes with Python, and `files.py`, `installed.py`, `settings.py`, `owner.py`, `errors.py`, `process.py`, `modules.py` and `sessions/program.py` with its `__init__.py`: keep those that way. Each new `ae` goes in a folder of its own, and what's in use is only ever switched by replacing `ae` on the PATH. An older `update.py` runs the newer installer, with the folder to use in `AE_UPDATING`, and then the newer `scripts/starts.py`, with only `AE_DATA_DIR` set. That tries the new `ae` on a copy of the data: it makes all that `ae app` makes, and nothing begins. `scripts/while_closed.py` keeps the app closed while `install.ps1` has `uv` replace it, with the same limits on what it uses. |
| `worktrees.py` | Making a task's worktree, and removing it only when nothing would be lost (`finish`). Also `look_everywhere`, `delete` and `put_right`, for the owner in the panel, with looser rules: never use those for an agent. A `Base` is what work starts from and is merged into: `origin`, or this laptop when the work stays here. |
| `owner.py` | Questions only the owner can answer. |
| `sessions/` | AI tools run by ae itself, without a terminal: `claude.py` through Anthropic's Agent SDK, `codex.py` through `codex app-server`. `__init__.py` is the interface and its events. `program.py` runs the tool with an environment of its own, and ends everything it started. A start with a `Sandbox` is held to it by the tool itself. If a tool has none on some system it says so in `no_sandbox`, and ae asks about its commands instead. One that `judges` its commands itself, as Claude Code in auto mode, isn't asked about for a builder: `Limits.judged` has what ae still refuses, in a hook that runs before each command, as auto mode lets most go without asking ae. `Over` from `send` says that the message didn't go in for sure, so it can go to the next session. After any other error it may have arrived, so never send it again by itself. One that's at work can be sent something too, with an `id`: `Heard` says when it has it, and until then it doesn't count as given. |
| `service/` | ae's own service, for the page in the browser. `store.py` is the only thing that reads or changes its database: each change is whole, and has a number that a page asks from. Whether anything can be built in a project is the owner's yes to a decision of the kind `switch`: `rules/decisions.py` says which one counts, `rules/workflow.py` refuses all else, and `trying.py` tries its commands once. `schema.py` has the tables: to change them, add a step and never edit one that people have. `times.py` has how long everything took: to keep that of something new, put `with timed(store, "its kind", task=...)` around it, and nothing else is needed. It holds up nothing and never fails, and what it keeps is kinds and times, never what anyone wrote. It also reads the database, without changing it, to take all of that out as one table. `health.py` works out how a project's tests are doing from those same rows, and `rules/health.py` when that's worth saying. `clearing.py` lists a project's worktrees and clears those that the owner ticked. `ae.worktrees` says what's merged and removes them, as for Tidy up. It can only refuse more than that, never less. A piece of work is kept as a task with its stages, attempts, evidence and findings. `saw` is only for what ae saw itself, never for what an agent says, and a worker's conversation belongs to its attempt. `checks.py` runs a project's own setup and checks in a worktree, in a sandbox on a Mac. `copies.py` makes the folder that a reviewer reads in while those run, with exactly one commit and what's installed linked in, and removes it: never what a link leads to. `merging.py` does what comes before and after the agents: it makes the worktree, looks at it, runs the checks, brings in what's new on main, merges the approved commit and tidies up. It records what it saw in the same go, and only `_push` there pushes. Work that's on a branch already is taken up there too, as `agreed["branch"]` has it: `place` begins at exactly that commit, and the branch itself is never changed. `web.py` is the server, whose rules each have a test that tries to break them. `__init__.py` starts it, and has the `Runner`, which is all that the server knows of the agents. `leads.py` runs each project's lead, and passes on what's said while it works. `store.news` has what a lead hears of the work without asking. Each is saved in the same change as what happened, in `ask_about` and `finish`, and `rules/going.py` has the words. `desk.py` has the tools a lead gets from ae, and `making.py` makes the ticket changes that were approved. While the owner lets her rip, a lead can name one of their messages as their yes. `Store.start_on` and `make_on` are the only ways in for that, and `rules/rip.py` says when a message doesn't count. The decision is answered with that message in its `outcome`, so it never looks like a press. `notes.py` changes the project's notes, which is the one file of the owner's that a lead can change here: never let a path into it. `workers.py` runs an agent for one stage, a builder, a reviewer or a designer, and says how it went. `pythons.py` says which Python one in its folder is made from, as a standing yes for tests by its path counts only while that's the same. A worker saves nothing and doesn't know which stage comes next: that's for `work.py`, which keeps the work going. Each piece of work has a `Lane` in `Works`, which does whatever `next_step` names there, one thing after another in a thread of its own, and only the checks beside a reviewer (`Beside`) have one more. `Works._decide` is the only place that says which may go on, by the rules in `rules/going.py`: how many at once, who's first, and what two of them would both change. `sharing.py` has what they share: one lock for each project's git and its merge, and the turns for tests. Locks are always taken in the order that's written there. Each thing is on record before it begins and once it's over. `Team` there is the `Runner` that the service gets, with the leads and the work. A designer's work is a piece of work too, with one stage and no yes: `store.ask_for_designs` begins it, `workflow.is_design` tells it apart, and nothing in it can merge. `drawn.py` has its folder, and commits what it drew: exactly the files that were asked for, or none if anything else is different. `designs.py` has the designs to try: `take` is the one way in, for what a designer reported and `ae` has looked at, and no request or tool may lead to it. A version is a commit and its files, never what's in a folder. Building one takes the owner's press for exactly that version and its words. `Store.to_build` puts it into what's agreed, from the records alone. `workflow.why_not_this_design` says why such a yes doesn't count any more, by `designs.Idea`, which counts all that happened with the idea and never goes back. It's only asked until the work has begun. No words start it: `Store._why_not_on_words` refuses those, also for a ticket that `ae` knows is for designs. `Store._drawn_for` finds that in all that was ever recorded, also through a split or a join, so nothing a lead changes later takes it away. Each agent gets the page as `design.html` in its own temporary folder, and never in the worktree. `prototypes.py` has the list of all of them in a project, with those from before, which only git has, and says by the tickets which are in play. It reads, and keeps only what the owner moved. A stream is an epic, by `rules/streams.py`: what it's for and its tickets are the tickets' to say, and its order, its state and its chats are only in the store. `streams.py` brings the two in line. A lead has it `look` there after tickets changed or work was proposed, in the background, as GitHub can be slow: nothing fails by it, and the next look catches up. `Store.know_streams` is the only way in for a stream or for what's in it, so to make one, make its epic. `shut_in.py` has how a design is shut in, and `in_a_design.js` is what goes before it: read [docs/designs-shut-in.md](docs/designs-shut-in.md) before changing either, or `frame-src` in `web.py`. `preferences.py` has the settings for the page. It reads and saves them with `settings.py`, `setup.py` and `projects.py`, as Setup does, and only `web.py` may use it: a test looks for that. A new setting needs its field there and in `page/settings.js`, with what it may be. `changed.py` gives the page what changed, also while someone is still at it. `page/` is the page itself: `mode.js` sets light or dark before anything is drawn, `look.css` has each colour by its name, once for dark and once for light, `rules.js` works out what to show, `api.js` talks to the service and `page.js` draws. `asks.js` draws the answers of every question as a numbered list, and is the one place that keeps a press by accident from counting: a new question goes through it, and never has buttons of its own. `designs.js` has the frames that designs run in, and takes only two words from one. It also has the only button that starts building one. `prototypes.js` has the list of them. `settings.js` has the settings, and keeps what isn't saved yet. `alerts.js` has the browser's alerts, and `alert-rules.js` works out what happened from the same rows that the page draws, so there's no second record of it. Its words are only ae's own, with the project's name and the title of the work. Whatever an agent wrote goes in as text, never as HTML. Its address has the key: never log it, save it or give it to an agent. |
| `rules/` | What ae decides, as plain code: which decision counts, what a lead or a worker may do, what a worker has to report, which ticket changes a yes covers. `workflow.py` has the stages of a piece of work: `next_step` says what comes next, and each `why_not_...` why something is refused. `going.py` has what each agent is asked, what comes of its report, and how the work goes in words. `counting.py` has how far a run of the tests is, by what they print: only numbers come out of it, and none where that isn't sure. To count another tool, add the lines it really writes to its test. Nothing here touches a file, a database, the network, the clock or a program. What it needs is handed in. |
| `service/looking.py` | The pictures that agents get of screens. The browser and the page's server only ever run in a shut container, as the code is an agent's: see [docs/agents-see-screens.md](docs/agents-see-screens.md). |
| `service/screens_tried.py` | The screens that the owner tries at a merge question, in the same shut containers. The page only gets pictures of them. |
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

After changing what a worker may do, or how its sandbox is set up, also run `uv run --no-project python scripts/try_worker.py`. It tries all that a builder, a reviewer and a designer can't do in each real tool's sandbox, in a made-up project: Claude Code's agent runs the tries itself, and for Codex, whose agent declined to, `codex sandbox` does. Claude Code's designer has no commands, so that one only tries its tools for files. It opens nothing of yours, so keep it that way: a new place goes in `SIGN_INS` or `REMEMBERS`, and gets a made-up one there. With `--stop` it stops one in the middle, and with `--as-on-windows` it shows what Claude Code asks where it has no sandbox. It takes a little of your allowance too.

After changing how a piece of work goes on, the tests in `tests/test_service_engine*.py` that go with it are enough. The night tries some more, others each day. Only if the ticket asks for the long ones, run `AE_EVERY_MOMENT=1 uv run pytest tests/test_service_engine_killed.py`, which ends `ae` at every moment there is, with one piece of work and with three, and takes a while, and `AE_SEEDS=200 uv run pytest tests/test_service_engine_random.py`. If a seed fails there, `AE_SEED=` with its number runs only that one. `AE_BUSY=40 uv run pytest tests/test_service_engine_busy.py` has the owner press things while several go on with real threads.

After such a change, also run `uv run python scripts/try_work.py`: a real Claude Code builds something small there and a real Codex reviews it, in a made-up project. With `--yes --model haiku` it answers itself and takes the least. With `--designs` too, a real designer makes three designs there from a thought, and `ae` is closed and opened again afterwards. After changing how a design is built, add `--build`: then the changed one is taken, built and merged.

After changing how the page shows a piece of work, run `uv run python scripts/try_page.py` and look at it. Its projects and agents are made up, so it takes nothing of your allowance and needs no network, but the service, git and the merge are real. `--list` tells which states it can begin in, and `--still` keeps it there. Look at each in a wide window and at the size of a phone. After changing how designs are shown or shut in, begin in `designs`, `versions`, `unopened`, `prototypes` and `hostile`: the last one tries to get out in your own browser, and nothing else shows that it can't. Do that one in each browser you have. Its designs are in `scripts/designs`.

To see whether a project's tests can run in Docker, also those in a browser, run `python3 scripts/try_docker.py` with Docker running. It sends a made-up project into a container that's shut, tries to get out from inside, and kills runs halfway to see what stays behind. It removes what it adds to Docker, and nothing else. With `--of` and `--checks` it runs another project's last commit. ae itself doesn't use Docker.

To have ae do real work on itself, run `uv run python scripts/try_real.py` in a terminal of your own, on a Mac. It opens a second ae with one project, where you switch work on as anywhere else: a fresh copy of this repo from GitHub. **A yes to a merge there merges into the real main,** and its agents use your allowance. Its settings, data, tickets and projects are all in `ae-real` in your home folder, and it says how to throw that away. The first time, it runs the set in the sandbox, as ae will for each piece of work. Commits there have the name and no-reply address of the copy you start it from.

To see the page with a real lead, run `uv run --no-project python scripts/try_lead.py`. It has made-up projects, and data of its own.

Tests never open real tools or terminals: use the `standin_tool`, `standin_terminal` and `gh` fixtures. Every test has its own home folder. `tests/own_home.py` fails one that would use your real ae folders, or that ends while a thread it started is still at work: end that thread in the test or its fixture.
