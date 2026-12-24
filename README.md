# ae

One command for running coding agents on a Mac or Windows laptop.

`ae` is being rebuilt. The [design](docs/superpowers/specs/2026-12-24-ae-design.md) says where it's going: a lead agent that writes tickets, gives each to a developer agent in its own git worktree, has the work reviewed and tidies up.

## Install

You need [git](https://git-scm.com/downloads). `ae` also uses [`uv`](https://docs.astral.sh/uv/) and Python 3.9 or newer. The installer uses the ones you have, and asks before downloading what's missing. It doesn't need administrator rights.

```sh
git clone https://github.com/nickmlittle/agentic-workflows.git
cd agentic-workflows
```

On a Mac:

```sh
./install.sh
```

On Windows, in PowerShell:

```powershell
powershell -ExecutionPolicy RemoteSigned -File .\install.ps1
```

Then open a new terminal and type `ae`.

**To upgrade**, run `git pull`, then the same install command again.

### If programs may only run from one folder

Some work laptops allow that. Give the installer a folder of its own inside the approved one:

```powershell
powershell -ExecutionPolicy RemoteSigned -File .\install.ps1 -Folder D:\Approved\ae
```

`ae`, its Python environment, `uv`'s cache and anything downloaded go in there. Your settings stay in your user folder.

### Options

| Mac | Windows | Does |
| --- | --- | --- |
| `--folder DIR` | `-Folder DIR` | Puts everything that runs in this folder |
| `--uv FILE` | `-Uv FILE` | Uses this `uv` |
| `--python FILE` | `-Python FILE` | Uses this Python |
| `--yes` | `-Yes` | Answers yes to every question, and doesn't open setup |

The folder, `uv` and Python you give are remembered in `~/.config/ae/install.txt`. Delete that file to start afresh.

### If something goes wrong

- **"Another ae comes first on the PATH."** Your terminal would run a different `ae`. Say yes to put this one first. The other isn't removed.
- **"This laptop wouldn't run…"** Something blocked that program. The installer stops there. Use a folder your laptop allows, or ask whoever manages it.

### Moving from the old installer

The old `install.sh` made a link at `~/bin/ae` that runs `ae` straight from your clone. It goes on working until you run the new one, which shows it to you and asks first. Your settings are kept.

## The menu

Type `ae`. The first time, it opens setup.

| | |
| --- | --- |
| **Start work** | Pick a project and open its lead, or go back to it |
| **Quick task** | Name a task and open one agent for it in a worktree: no lead, ticket or review |
| **What's running** | Pick an agent, then go to it or close it. One that has stopped can be opened again, if its worktree is still there |
| **Tidy up** | Pick finished worktrees to remove. It says why the others stay |
| **Setup** | AI tools, terminal and defaults |

Projects are the repos in your projects folder, the one used last first. The first time you use one, `ae` asks a few questions about it.

**Tidy up** only looks at worktrees where `ae` puts them, beside the project, in projects you've answered those questions for. It doesn't offer one that has work that isn't merged, or that may be in use: its agent is busy, or `ae` can't tell. Nor one with a `.env` file that git ignores and that isn't the same in the project's main folder: copy over what you need, or delete it. Other files git ignores are deleted with the worktree. If GitHub can't say whether something was merged, it's marked, and `ae` asks you to confirm before removing it.

## Commands

Everything in the menu, and what agents use. `ae review` needs [`gh`](https://cli.github.com).

| Command | Does |
| --- | --- |
| `ae setup` | Shows what's on the laptop, and saves your AI tool, terminal and defaults. `--defaults` accepts the suggestions |
| `ae setup <project>` | Asks the questions about one project, such as whether its work stays on this laptop |
| `ae start` | Opens the lead of the project you're in, or goes to it. `ae start shop` does it from anywhere |
| `ae task ABC-123` | Opens one agent in a worktree of that name, for a quick task. `--project shop` does it from anywhere |
| `ae review 45` | Opens an agent to review a pull request, in a worktree called `pr-45` |
| `ae doctor` | Checks what's installed |
| `ae ticket list` | Shows a project's tickets. `ae ticket --help` lists the rest |
| `ae open <name>` | Makes a worktree and opens an agent there. `--ticket 12` gives it a ticket. Opens one that has stopped again |
| `ae list` | Shows each agent and what it's doing |
| `ae send <name> "..."` | Messages an agent, once that's safe |
| `ae focus <name>`, `ae close <name>` | Goes to an agent, or closes it |
| `ae finish <name>` | Closes a finished agent and removes its worktree, only if nothing would be lost |

**The lead** is the agent you talk to: it writes tickets, opens agents for them and asks you before merging. It works in the project's main folder, not a worktree. If it has stopped, `ae start` offers to pick up its conversation. Only you can open or close it, and messages for it wait while it's closed. If you opened a lead yourself, without `ae`, close that one first: `ae` can't see it, and agents can't message it.

**An agent that has stopped**, such as when you closed VS Code or its tab, goes on where it was: run the same `ae open` or `ae task` again, or pick it in What's running. It picks up its conversation, and is told to look at what changed meanwhile. At a terminal, `ae` asks you first. `--new` starts a new conversation instead. `ae` also starts a new one, and says why, if the last one was for another ticket or role, or with another AI tool. A reviewer always starts new.

After a long break, the AI tool itself may ask whether to go on with the whole conversation or a summary. The agent then shows as `needs you`, and waits for your answer.

If `ae` can't tell whether an agent is still open, it won't open it again. That can happen when VS Code has crashed and left the agent running: `ae` then says which process to end.

Run `ae start`, `ae task`, `ae review` and `ae open` in the project's folder, after `ae setup`.

**With VS Code**, agents open in a window for the project, with a sidebar that shows which one needs you. A message waits while you're using that agent's window. If you leave something half-typed there and go away for more than about a minute, a message is added to it.

To keep agents together in a column, the extension stops VS Code locking columns that hold a terminal. So a file you open while you're in an agent's tab opens beside it in the same column. To have the lock back, with a column for each agent, set `"workbench.editor.autoLockGroups": { "terminalEditor": true }` in VS Code's settings.

**With cmux, on a Mac only**, each agent has a workspace, in a group for its project with the lead on top. Run `ae` in a terminal in cmux, as cmux doesn't listen to other programs unless you change its settings. A message waits while something is half-typed or a question is open there.

### Worktrees from before the menu

`ae work`, `ae clean`, `ae ctx` and `ae old` are gone, and so is opening Warp. The worktrees they made, in `.claude/worktrees` in each repo, are still there and `ae` leaves them alone. List them with `git worktree list`, and remove one with `git worktree remove <folder>`.

## Keeping a project's work on this laptop

If nothing may be pushed anywhere, run this once, with the name of the repo's folder:

```sh
ae setup shop
```

Say yes to "Keep all work on this laptop". It's suggested when the repo has no `origin`. From then on, `ae open` and `ae task` start from the laptop's own main branch, and `ae finish` and Tidy up remove a worktree only when its work is on that branch. None of them contacts a remote, even if the project has one, and agents are told never to push. It has no pull requests, so `ae review` refuses. Nothing stops an agent from pushing if it ignores that, so if it must be impossible, remove the remote.

Run it again to change an answer. Your answers are in `~/.config/ae/projects/shop.json`, never in the repo.

## Settings

`ae setup` saves them in `~/.config/ae/config.json`. Opening an agent needs them.

A file from an older `ae` is kept as `config.old.json` beside it.

## What agents are told

`ae setup` asks before adding a skill called `ae-lead` to your AI tool's skill folder. It tells the lead, developers, designers and reviewers how to work. Only `ae` starts it, and your other skills aren't touched.

It's kept up to date with `ae`. If you edit your copy, `ae` leaves it alone from then on. To go back to ae's version, delete the `ae-lead` folder and run `ae setup`.

## Working on ae

See [CONTRIBUTING.md](CONTRIBUTING.md).
