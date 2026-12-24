# ae

One command for running coding agents on a Mac or Windows laptop.

`ae` is being rebuilt. The [design](docs/superpowers/specs/2026-12-24-ae-design.md) says where it's going: a lead agent that writes tickets, gives each to a developer agent in its own git worktree, has the work reviewed and tidies up. **The menu isn't built yet**, so each thing has its own command. `ae --help` lists them.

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

## Commands

These work today. The ones that make worktrees need [Claude Code](https://code.claude.com/docs), and `ae review` needs [`gh`](https://cli.github.com).

| Command | Does |
| --- | --- |
| `ae setup` | Shows what's on the laptop, and saves your AI tool, terminal and defaults. `--defaults` accepts the suggestions |
| `ae setup <project>` | Asks the questions about one project, such as whether its work stays on this laptop |
| `ae start` | Opens the lead of the project you're in, or goes to it. `ae start shop` does it from anywhere |
| `ae work "tidy the header"` | Makes a Claude worktree for work without a ticket |
| `ae task ABC-123` | Makes a Claude worktree for a ticket |
| `ae review 45` | Makes a Claude worktree to review a pull request |
| `ae clean` | Lets you pick Claude worktrees to remove |
| `ae old` | The older menu, with a way to resume a worktree it made |
| `ae ctx` | Shows the current repo and worktree |
| `ae doctor` | Checks what's installed |
| `ae ticket list` | Shows a project's tickets. `ae ticket --help` lists the rest |
| `ae open <name>` | Makes a worktree and opens an agent there. `--ticket 12` gives it a ticket |
| `ae list` | Shows each agent and what it's doing |
| `ae send <name> "..."` | Messages an agent, once that's safe |
| `ae focus <name>`, `ae close <name>` | Goes to an agent, or closes it |
| `ae finish <name>` | Closes a finished agent and removes its worktree, only if nothing would be lost |

**The lead** is the agent you talk to: it writes tickets, opens agents for them and asks you before merging. It works in the project's main folder, not a worktree. If it has stopped, `ae start` offers to pick up its conversation. Only you can open or close it, and messages for it wait while it's closed. If you opened a lead yourself, without `ae`, close that one first: `ae` can't see it, and agents can't message it.

Run `ae start` and `ae open` in the project's folder, after `ae setup`. Agents open in VS Code, in a window for the project, with a sidebar that shows which one needs you. A message waits while you're using that agent's window. If you leave something half-typed there and go away for more than about a minute, a message is added to it.

To keep agents together in a column, the extension stops VS Code locking columns that hold a terminal. So a file you open while you're in an agent's tab opens beside it in the same column. To have the lock back, with a column for each agent, set `"workbench.editor.autoLockGroups": { "terminalEditor": true }` in VS Code's settings.

`ae work` and `ae task` take `--branch <name>` when the branch should have a different name from the worktree.

## Keeping a project's work on this laptop

If nothing may be pushed anywhere, run this once, with the name of the repo's folder:

```sh
ae setup shop
```

Say yes to "Keep all work on this laptop". It's suggested when the repo has no `origin`. From then on, `ae open` starts from the laptop's own main branch, and `ae finish` removes a worktree only when its work is on that branch. Neither contacts a remote, even if the project has one, and agents are told never to push. Don't use `ae old`, `ae work`, `ae task` and `ae review` for such a project: they don't know about this, and may fetch and start from the remote. Nothing stops an agent from pushing if it ignores that, so if it must be impossible, remove the remote.

Run it again to change an answer. Your answers are in `~/.config/ae/projects/shop.json`, never in the repo.

## Settings

`ae setup` saves them in `~/.config/ae/config.json`. `ae start` and `ae open` need them. The older commands work without any.

The older commands (`old`, `work`, `task`, `review` and `clean`) have a few of their own, which you can only change by hand, in that file before the first `ae setup`. Setup keeps the old file as `config.old.json` beside it, and those commands read it there, except for the projects folder, which setup now decides:

```json
{
  "repos_root": "~/Projects",
  "editor": "code",
  "post_worktree_actions": ["editor", "warp_claude_quad"]
}
```

`post_worktree_actions` is what happens once a worktree is ready: open it in your editor, and open Warp with four Claude panes. [`config/config.example.json`](config/config.example.json) has every setting.

## What agents are told

`ae setup` asks before adding a skill called `ae-lead` to your AI tool's skill folder. It tells the lead, developers, designers and reviewers how to work. Only `ae` starts it, and your other skills aren't touched.

It's kept up to date with `ae`. If you edit your copy, `ae` leaves it alone from then on. To go back to ae's version, delete the `ae-lead` folder and run `ae setup`.

## Working on ae

See [CONTRIBUTING.md](CONTRIBUTING.md).
