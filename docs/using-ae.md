# Using ae

One command for running coding agents on a Mac or Windows laptop.

This is how `ae` works today. [PRODUCT.md](../PRODUCT.md) says where it's going.

## Install

You need [git](https://git-scm.com/downloads). `ae` also uses [`uv`](https://docs.astral.sh/uv/) and Python 3.10 or newer. The installer uses the ones you have, and asks before downloading what's missing. It doesn't need administrator rights.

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

### Update

Close the app first: press Ctrl-C in the window where `ae app` runs. Then, in the folder with `ae`'s code, on a Mac:

```sh
./update.sh
```

On Windows, in PowerShell:

```powershell
powershell -ExecutionPolicy RemoteSigned -File .\update.ps1
```

It backs up the app's data, gets what's on GitHub's main, installs that beside the `ae` you have, and checks that it starts with a copy of your data. Only then does it switch to the new one. After that, open the app again with `ae app`. It uses the folder, `uv` and Python that the installer remembers.

If your folder doesn't have `update.sh` yet, run `git pull` once to get it, and don't install by hand: going back then works from the first update on.

- **If something fails, or you press Ctrl-C,** you still have the `ae` from before, and it says what went wrong. Your data isn't touched by an update. The code in the folder may be newer already, which is no problem: `ae` doesn't run from there.
- **If it was cut off,** such as by a power cut, `ae` still opens. The next time you update or go back, it first puts right what was left.
- **Agents in a terminal can stay open.** One that was opened before `ae` could keep hearing it through updates has to be closed and opened again. If there's any, the update says which, and so does `ae list`.
- **If the code has changes of its own, or isn't on main,** it says so and stops. It never throws anything away.

### Go back

To have the `ae` from before the last update again, close the app and run `./update.sh --back`, or on Windows:

```powershell
powershell -ExecutionPolicy RemoteSigned -File .\update.ps1 -Back
```

The app's data goes back too, as an older `ae` can't open what a newer one saved. So what was said and done in the app since the update isn't in there. It says so, and asks first. Merges, tickets and settings stay as they are. You can go back one update, not two, and not once you've run the installer yourself after that update.

If going back was cut off, `ae` may open with the older data already. Run the same command again: nothing is lost, and it says where the newer data is or puts it back.

The newer data is kept, and it says where: a folder with a date in `~/.local/share/ae/updates`. `ae` doesn't add it to the old data. The data from before each update stays in there as well. It's never removed by itself, so delete the oldest folders if they take too much room. Leave the newest two, as going back may need them.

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

- **"ae is running."** or **"ae is open in another window."** Close the app or the panel, then run it again. Installing, updating and going back all wait for that.
- **"Another ae comes first on the PATH."** Your terminal would run a different `ae`. Say yes to put this one first. The other isn't removed.
- **"This laptop wouldn't run…"** Something blocked that program. The installer stops there. Use a folder your laptop allows, or ask whoever manages it.

### Moving from the old installer

The old `install.sh` made a link at `~/bin/ae` that runs `ae` straight from your clone. It goes on working until you run the new one, which shows it to you and asks first. Your settings are kept.

## The panel

Type `ae`. If nothing is set up yet, it shows what it found, how it will start and what it would add to other programs. Choose "Use these and start", or change something first. Then it opens a panel that stays open, and keeps itself up to date:

```
 ae                                                      3 need you, 3 working

 Needs you
 » ! harbor-shop 14-refund            wants to run npm test              4 min
     tide-tables lead                 "Which harbour should open..."    26 min
     harbor-shop lead                 "Merge it?"                       12 min

 Projects
     harbor-shop                      2 need you, 1 working
     tide-tables                      1 needs you, 1 working
     recipe-box                       1 working

   Start something new
   Start on a repo I already have
   Something else
```

**Needs you** has the agents that can't go on without you (`!`), those `ae` can't read (`?`), and those that ended their turn and wait for your answer. A lead, a quick task or a review you asked for waits until you've gone to it from the panel. Agents that work for a lead are listed only if they have a question, or if their lead isn't open. Press enter to go to one.

**A project** has its agents, and what you can do there: open its lead, or carry on with it, and say what it should start with; take a break, which gives it a fresh lead; close its lead; start a developer or designer on a ticket that's ready; give one agent a quick task; close an agent, or open one that has stopped, if its worktree is still there. Closing asks first.

**Start something new** is for an idea without a project. Give it a name and say what the idea is, in a sentence. `ae` shows the folder's name, makes the folder in your projects folder, starts git there and opens its lead with your idea. The work stays on this laptop. `ae setup <project>` can change that later.

**Start on a repo I already have** lists the other repos in your projects folder. `ae` asks one question, whether its work may leave this laptop, and suggests the rest. You can change those first.

If the repo is on GitHub and `gh` works, `ae` looks for tickets it already has: a repo called `<repo>-tickets` beside it, then issues on the repo itself. If its work may leave this laptop, it suggests those, and asks once whether AI tools may read and write them. Issues that strangers can write are only mentioned, for you to choose. If nothing answers within a few seconds, tickets go in files on this laptop. `ae` only looks: it makes no repo, label or issue.

git signs each change with your name and email, and anyone you share the project with can see them. If git doesn't have them yet, `ae` asks before it makes a project's first commit, and saves them in git's own settings (`git config --global`). It isn't a sign-in, `ae` sends them nowhere, and it never changes a name or email that's already set.

**Something else** has Quick task, Tidy up, Setup and Close. In Setup you can also change one project's answers. Nothing changes until you choose Save, and it asks before adding anything to another program. Closing the panel, or its window, leaves every agent running.

**On a phone**, or in any window smaller than 80 by 20, each choice has a number, and 0 goes back. So you can use it through your terminal's phone app with only the number keys. Choosing an agent shows it in the terminal on your computer, and says what to tap to see it on the phone. It works from 36 by 14. Setup, Start something new and Start on a repo I already have need 80 by 20. In Tidy up, each worktree has a page of its own there, and ticking several needs the larger window.

**Tidy up** lists every worktree in your projects folder, also of repos `ae` has never worked on, grouped by whether it can go: merged, nothing in it yet, pull request open, can't tell, not merged. It finds repos in the projects folder itself and up to three folders deeper. Nothing is deleted until you do it. Move to one and press `d`, or tick several with enter and choose Delete. The lines at the bottom say what `d` would do.

- **Merged:** the folder and its branch go, here and on GitHub. GitHub's stays if another pull request still needs it, or if `gh` can't say. A squash merge counts only if the branch's last commit is the one that was merged.
- **Not merged, or a pull request is open:** the folder goes, and its branch is kept with its commits. Branches that others start from, such as `main`, `develop` and `release/2.1`, are always kept.
- **Something would be lost that no branch keeps:** `ae` asks first, and says what. That's files that aren't committed, commits on no branch, or a `.env` file that git ignores and that isn't the same in the project's main folder. Files in a folder such as `.envs` count too, but not a Python environment. It never shows what's in a `.env` file. Other files git ignores are deleted with the folder. It also asks first if an agent is at work there. It only knows of agents it opened itself, and says when it can't tell.
- **It can't be deleted safely,** such as a locked one, or one with submodules or another repo in it: `ae` says why, and leaves it.

`ae` looks again just before it deletes one, and leaves it if anything has changed since you looked. To see what's merged it asks GitHub, with [`gh`](https://cli.github.com), and brings in the latest main branch. It only reads. If GitHub can't be reached, it says it can't tell. A project whose work stays on this laptop is compared with its own main branch: GitHub isn't asked, and a branch that's already there stays there.

**Not sure about one?** Press `a` on it, or choose "Ask a lead dev about all". A lead dev is an agent in a window of its own that reads the worktree and says in a line whether it can go. It ticks some only if you asked about all of them. If something is in the way it can suggest a fix, and `ae` does that once you press `f`:

- **A `.env` file that's only there** is copied to the project's main folder. If that has another one of that name, yours goes beside it, as `.env.from-18-import`. `ae` never copies over a file, nor to where git would commit it. If the main folder doesn't have the folder it's in, you copy it by hand. If either file changes after the advice, the advice is dropped.
- **Files that aren't committed** are committed to the worktree's branch, which is then kept. Nothing is pushed. The repo's own commit checks don't run. `ae` won't commit a file that by its name may hold secrets, such as `.env` or a key.
- **Leftovers** may go with the folder. They stay until you delete it.

The lead dev can only read. With Claude Code, it gets no tools to change or run anything, and can't open `.env` files, or keys and credentials that have a usual name. `ae` compares `.env` files itself, and tells it only the names of settings. A secret in an ordinary file, such as a password in the code, it can see. Claude Code itself enforces this, not your system. The first time, it may ask whether to trust the empty folder that the lead dev works from: the page says so, and takes you there. Its window stays open, also after you close the panel, until you close it or ask again from another panel.

## The page in the browser

`ae app` opens a page where you talk to your projects' leads. It's the first part of [where `ae` is going](../PRODUCT.md), and works beside the panel. It needs Claude Code or Codex, signed in, and `ae setup` done once.

Type `ae app` in a terminal of your own, and keep that window open: `ae` runs until you press Ctrl-C there or close it. Type it again elsewhere to open the page once more. It only answers this laptop.

**What was said is kept on this laptop**, with your decisions and what the lead did. If `ae` stops in the middle of an answer, the page shows how far it came, and "Carry on" goes on from there.

**You can go on writing while the lead works.** It gets what you write at its next step, without stopping, and answers it there. While it's only writing an answer, it reads yours right after. A message counts as read once the lead's AI tool says that it has it. If `ae` or the lead ends before that, the next lead gets it. If you stop a lead that runs on Codex, it answers what you wrote meanwhile only with your next message.

**A question has numbered answers.** Take one with the arrows and Enter, with its number, with the mouse or with a finger. A number answers only while the box is empty and the question is in view: in the box it's text. A press in the first half second after a question came or changed doesn't count, and the page says so. A key that's held down never answers. An open question stays above the box until you answer it.

**When the lead has something for you to decide**, the question is a short title, one line on what it means, and the choices with what happens for each. One choice is marked "recommended", with why in a few words. That's from another AI agent, not the lead: it's new to your talk, and judges by your project's direction and by what the work is for. ae waits up to two minutes for it, and asks without one if there's none. It takes a little of your allowance. The whole reason is kept: ask the lead about the question.

To give `ae` your project's direction, put a sentence or two under a heading `## Direction` in the project's notes, `~/.config/ae/projects/<project>.md`. A project that was made on the page has no notes. Questions that are only about approving something, such as ticket changes, a plan, a piece of work or a merge, have no recommendation.

**Each step of the lead has a line**, with the first three lines of what came of it. "show" has the rest. What it only read or looked up is folded into one line. Above the box it says what it's doing and for how long, and Esc stops it.

**The lead tells you by itself how work goes**: when it's merged, when it can't go on, and when it waits for you. `ae` waits a few seconds with that, so that what happens together is one message. Each such message takes a little of your allowance.

**A lead here reads and works with tickets. It can't edit a project's files, commit, push or merge**, also if you have allowed that in Claude Code or Codex. It can't use your add-ons (MCP servers) either. [What it runs and reads never becomes a question](#what-goes-by-itself). It proposes work, and [`ae` has that built](#how-a-piece-of-work-goes-on) once you've switched it on for the project and approved it.

**It can't open the project's files that usually hold secrets**, such as `.env`, `server.pem` and what's in `secrets/`. They're the same ones as for [the agents that build](#what-holds-an-agent-that-ae-runs-for-one-piece-of-work), and what git has committed stays open. What a lead reads goes to the company of its AI tool.

- **Its own tools** for reading refuse such a file, and searching leaves them out.
- **A command that names one,** such as `cat .env`, is refused. The lead is told why, so it can tell you.
- **A command that could show one,** such as `grep -r` over the project or `cat *`, runs in the sandbox on a Mac with Claude Code, where those files can't be read. Where there's no sandbox, `ae` refuses it.

**What isn't held** where a lead has no sandbox, with Codex or on Windows:

- A secret in a file with an ordinary name.
- What git has, also in a stash that you made: `git log -p --all` shows that.
- A command that you always allow in Codex's own rules: Codex doesn't ask `ae` about it.
- With a company's policy for Claude Code, `ae`'s rules may not count. If the policy allows neither `ae`'s rules nor its hooks, its own tools for files aren't held.
- PowerShell on Windows was only tried with made-up commands, and not with a real agent there.

**A folder that you opened for a lead** stays open. "reads: 1 folder" at the top of the page shows which, and you can take it back there. `ae` doesn't offer that any more, as a lead may look outside the project without it.

- **What usually holds secrets stays shut there,** by its name: `.env` files, `server.pem`, `credentials.json` and the others [listed for builders](#what-holds-an-agent-that-ae-runs-for-one-piece-of-work), and what git keeps in `.git`. Here that goes for examples and code with such a name too. A secret in a file called `notes.txt` can be read.
- **A search that would go over such files is refused,** and the lead is told to read file by file.

**The page can alert you on your desktop** when something changes while you're elsewhere. Press `alerts: off` at the top once, and allow notifications when the browser asks. They come from the page, so keep it open. It can be behind other windows. A press on an alert goes to what it's about.

- **On to begin with:** something needs you, work is ready to merge or has merged, something failed or got stuck, the tests on main broke, and the lead has answered. Each stage that begins or ends is off. Press `alerts: on` to switch each kind, or all of them.
- **The tests on main** are looked at when `ae` is about to merge something by itself. So that alert comes then, and not at the moment they break.
- **What happens at once is one alert,** and what you're looking at gives none.
- **An alert has the project's name, the title of the work and what happened,** and nothing that a file or an agent says. It can show on a locked screen, as your computer's own settings say.
- **It's kept in the browser.** With the page open in two browsers, each has a switch of its own, and with both on you hear of things twice.
- **No alerts, though they're on?** Your computer can hold them back: look at the notifications of that browser in its settings, and at its focus or do not disturb.

<a id="the-settings-on-the-page"></a>**`settings` at the top has all that `ae setup` asks**, but for the terminal programs: your projects folder, how many agents work at once, the AI tools with their models, and each project's answers. It changes the same files as `ae setup`.

- **Nothing counts before you press Save.** It then says what changed, and when that counts. Most of it is for what starts from then on. A lead that's open keeps the tool and model it began with, until you type `/fresh` there, and work you approved keeps what you approved.
- **Where work is on, your yes from then goes on counting**: whether it leaves this laptop, its main branch, its checks and how it's got ready. The page shows what that is. What you change about those counts once you switch work off and on again, at the top of the project. Only "stays on this laptop" counts at once: `ae` then pushes nothing.
- **Your projects folder, agents at once and where tickets are kept count at once,** also for what's open. `ae` moves no repos and no tickets.
- **Where a project keeps its tickets can't be changed on the page while work or ticket changes go by them.** Work knows its ticket by the number, and that's another ticket in the new place. `ae setup` doesn't look for that, so change it there only when nothing is going.
- **A command that checks a project is only kept.** Saving never runs it.
- **It asks first** before a project's work may leave this laptop, and before agents use GitHub Issues.
- **If the file was changed elsewhere meanwhile,** such as with `ae setup`, nothing is saved. It says so, and you can read it again.
- **"Only for agents in a terminal"** is what no agent of the app goes by: Permissions, copying `.env` files, and whether the lead may merge small fixes.
- **Only you can change them,** on this page or in `ae setup`. A lead can't, whatever it's asked.
- **With Codex as the leads' AI tool,** `ae` in a terminal can't open agents, as it has no Codex yet. Saving in `ae setup` puts Claude Code back, also for the leads here.

**Light or dark** is there too, under General: dark, light, or like this computer. It's dark until you choose. It counts at once, without saving, and each browser keeps its own. A design that you try keeps its own colours. If it has a dark and a light look itself, it goes by your computer, not by what you chose for `ae`: that's how Chrome does it, and Safari may do it another way.

**Ticket changes come as one set.** You see each with its reason and exactly what would change, and untick what you don't want. `ae` then makes those you approved, and only those. If a ticket has changed since you were asked, that one isn't made, and the page says so.

**Designs to try come in the talk too.** Tell the lead a thought, such as "I keep walking back for the milk", and it can have a designer make one, or three when there's a real choice or you ask for more. You approve nothing for that and work can be off, as nothing is built. While a designer is at it, it has a row below its lead in the bar on the left: press it to look in, tell it something or stop it. A project has three designers at most that aren't done, and after three the lead can't start more until you've said something. Each counts as one of the [pieces of work](#how-a-piece-of-work-goes-on) that go on at once, and it goes on where it was if `ae` is closed meanwhile. Its drawings are kept on a branch of their own, and never go into main by themselves. That you like one builds nothing: that takes your press, as said below.

Each design has a card, and opens in the page: one at a time or side by side, at the size of a phone or a laptop, or in the whole window. No agent has seen them, so you look yourself, and beside the design it says at what first. If one doesn't open, `ae` says so there and to the lead, and the others go on.

**Change a design by saying what should be different,** in the line below it or in the talk, such as "B, but with A's list". `ae` tells the lead which one you had on the screen. A designer then makes the next version, without another yes from you, as nothing is built. The lead says what changes, what stays and what it isn't sure you meant, and that stands beside the new one too. If it can be read in two ways, it asks first.

- **Nothing you've seen is gone.** Every earlier version stays what it was, and you can go on trying it while the next one is made. Choose another above the design, or ask the lead to go back to one: then it's on your screen again.
- **None of these:** press that, and the lead asks what's wrong with them. Press an answer, or write your own below the design. Then three others are made that go by it. "Show me three" gives you three to choose from at any time.
- **One version at a time.** What you write while one is being made is for the version after it. The lead can only have one made on something you said since the last one was begun, so it never goes on changing by itself.
- **Drop the idea** with the button beside the design, or tell the lead. A designer that's at it is stopped, and the designs stay, in the archive. The talk says that it's dropped, and if the lead did it, on which words of yours, with "Pick it up again" beside it. If a version was being made then, it's begun again too.

**Take the one you want built** with the button below it, such as "Take B", or say so. That builds nothing yet. If the designs were only a thought, the lead first proposes a ticket for them. Then you're asked "Build version 2?" beside that design, with all that goes with it: what it does and when it's right, what changed in it, what stays and what isn't sure, what's left out, and what's still loose, each with the lead's pick. If you say nothing about those, it goes by the picks. To have one another way, write it below, and you're asked again with your words in it. Until the lead has read that, the button is off, and if you had said yes already, nobody begins before that.

- **Only that button starts it.** A "yes" that you write, there or in the talk, builds nothing, and the page says which button to press. That goes for a ticket that ever had designs, also if you dropped them since or want it without: then you're asked with the button of the work itself. Whatever never had to do with designs starts on your words as before.
- **Your yes is for exactly that version and those words.** A short code on the page stands for both. If a newer version is begun, the idea is dropped or anything in the words changes before building has begun, that yes doesn't count any more, and nothing is built until you've said yes again. If you're asked about one design for two tickets, each has a question of its own.
- **The builder and the reviewers get that one version,** as a copy to read, with all its words. What comes after it changes nothing for work that has begun.
- **No agent has seen how it looks once it's built.** So when you're asked about the merge, it says what to look at first, and what the agents say is different from the design. That's also so if an agent claims that it looked, as `ae` can't tell. Where `ae` merges it by itself, the lead tells you what to look at, and it stands with the work too.
- **A dropped idea can't be built** until you pick it up again. Nor can a design that didn't open on your page the last time.
- **Work and tickets that have nothing to do with your designs** go on as always. While there are designs that nothing was built from yet, the lead has to say of each new ticket and piece of work whether it's for them. If it says not, that stands with the ticket or the work.

What you write beside a design is only about that one. It's no yes to any other work.

These are for designs that a designer in the app made. Those from before can only be looked at.

**All prototypes of a project are in one list:** press `prototypes` at the top. What's in play comes first, and the archive is below. Press one to use it, in the same place as those from the talk. It also has the ones from before: `ae` looks in `docs/drawings` and `drawings`, in the last commit of the project and of the 100 branches on this laptop that changed last. There, `v1.html` and `v2.html` are versions, and `v1a.html` and `v1b.html` two designs of one.

- **In play** is what isn't built yet, by its ticket: the number that its folder's name begins with. It also stays in play while another open ticket names the version it goes by, in its text or a comment, such as `docs/drawings/12-refund/v2.html`. Without a ticket, or if the tickets can't be read, it's in play too, and says so.
- **The archive** has those whose ticket is done or dropped, and ideas that you dropped.
- **You can move one yourself,** to the archive and back. That counts over its ticket, until both say the same.
- Opening one changes nothing: not its files, its ticket or where it is in the list. For one from the talk, `ae` does note whether it opened.
- One from before is shown by itself, so one that needs scripts or pictures from other files looks different here, or doesn't work.

A design is code that an agent wrote, so it's [shut in](designs-shut-in.md): it can't reach `ae` or anything of yours. It works in every browser. The page's rules keep it from the internet too, but not in every way: one that's made to do harm could get round them, with what you type in it. So don't type anything secret in a design. One that takes the keyboard while it's in the talk isn't shown there, so that it doesn't get what you write to the lead. You can still try it.

**Type "/" to see the commands**, each with what it does.

**The lead answers in about five lines.** "/more", or just "more", gives the rest of its last answer. Something that's wrong, or that only you can decide, is in the short answer too.

**Nothing is built in a project until you switch work on there**, each by itself. [Your first piece of work](first-work.md) goes through it from the start. The lead looks up how a fresh copy is got ready and checked, and asks you. Before your yes you see those commands, what the checks leave out, whether work leaves this laptop, what holds an agent, and who may still be open in a terminal. A yes that you write in the talk doesn't count, only the button does. "work: on" beside the project's name shows it again, and switches it off.

**`ae` tries those commands once, before anyone builds.** It does so on your main branch, in a folder beside the project that goes away afterwards, and with the same sandbox as later. Until that has passed no new work begins, unless you say to use them as they are. They're kept with the project, so no piece of work can bring others. To change them, ask the lead: you're asked again, and work that has begun keeps what you approved for it. Only if work is to stay on this laptop from then on, what was agreed for GitHub waits until the lead proposes it again.

**What can't run there is written down with them,** such as tests in a real browser, which crash in the sandbox on a Mac. It stands under "Nobody checked" each time you're asked about a merge.

**Something bigger can become a stream.** While you talk it through, the lead writes a plan: what you'll have, roughly how long it takes, the tickets and what's still open. Only what you decided stands under "Agreed", and the lead asks before it changes that. "Agree and start" is one yes to all of it: `ae` makes an epic and its tickets, and builds those that wait for nothing open without asking about each. Work that's built from a design, or lands somewhere else, still takes its own yes.

**The stream then goes on without you.** The lead adds small tickets as they come up, and `ae` makes them and they're built. You're asked again only when much changes: the outcome, more than a quarter and at least an hour more time than you last agreed to, or a ticket that costs money or can't be undone. Time and those two marks are the lead's own estimate. What you said "Not now" to isn't added. Each thing that was added or decided without you is kept on record, with what it takes to undo it.

**"/fresh" starts a fresh lead** when a conversation gets long. Everything said so far stays on the page. The new lead is told what's on record, and can look up the rest. It says so when something isn't recorded.

**A project can be only a conversation**, without a folder or git, such as for moving house. `ae` then keeps a folder for it, and the lead may write notes there if you say yes.

**A project has one lead at a time**, on the page or in a terminal, never both. While one is open, the other says so and waits until you close it.

**How a project's tests are doing** is under `health` at the top: the middle and the average of the last 20 runs, a line of how they went, and what the time of the last 10 merged pieces of work went to: building, reviews, tests, waiting for you, other waiting, and all else. It's worked out from what `ae` keeps anyway, so the numbers are those of `ae app --times`.

- **Runs** are those that `ae` did itself and that passed. One that fails can end at once, so it says nothing about how long they take.
- **It speaks up** only once that's sure, and then the button says `health: slow tests`: each of the last five runs took longer than usual and the middle one half as long again, or the middle one is over a limit that you set there. Or the last 10 pieces of work together, and most of them, took more time for tests than for building. One slow run says nothing. It says so if other tests ran at the same time, or that it can't tell why.
- **"Have the lead look into it"** asks the lead to find out and to propose a ticket. Nothing else comes of it.

**Clearing worktrees** is below that, in the same place: how many the project has in your projects folder, how big they are, when each last changed, and whether it can go. The rules are those of Tidy up in the terminal.

- **Those that are merged are ticked for you.** One with nothing in it yet can be ticked too, but isn't: someone may be about to begin there.
- **One with work in it that's nowhere else can't be cleared here**, and it says why: it isn't merged, has a file that nobody committed, or has a `.env` that isn't the same in the main folder. `ae` says only that file's name. Tidy up in the terminal can do more about those.
- **`ae` looks at each again before it clears it.** If anything about it is different from what you saw, it stays.
- **Clearing deletes the folder, with what git ignores in it**, and its branch, here and on GitHub, if all of the branch is on main. An agent in there that's done is closed. `ae` only knows of agents that it opened itself, so close any other first.

**`ae` keeps how long everything takes**, on this laptop only: each agent's turns and steps, the tests, the parts of a merge, and what waited for you, for a usage limit or for other work. To look at it with another program, such as Excel, run `ae app --times times.csv`. It writes a table and changes nothing else, also while `ae` runs. It never writes over a file that isn't such a table.

- **Each row is one thing**, with its kind, when it began and ended, how many seconds that was, and how it ended. `inside` has the `id` of what it's a part of, so a turn is inside a session, and that inside a try at a stage. Don't add up rows that are inside one another. A turn or a step goes on while the agent waits for your answer, and that has a row too: the question. A lead's session can be closed and picked up again, so look at its turns to see how long it worked.
- **Waiting for you** is the rows of the kind `question`. When a usage limit is reached you're asked too, but the work goes on by itself afterwards: leave those out. Their `note` says so.
- **Two things at once** each have their own row. Add up `seconds` for the work done. For the time that passed, count each moment once.
- **What isn't known is empty**, never zero, and `note` says why. That's so for what `ae` was killed in, and for some of what's from before `ae` kept this.
- **An agent's command is called `tests`** only if it surely runs them, so that's the least it can be. Otherwise it's `run`, such as when it's one of several commands on a line. The table has the names of your projects and the numbers of your tickets, and never what a command was or what anyone wrote.
- **A turn** has its tokens, how much of your allowance was gone by then, and the model and effort it really ran with. Claude Code doesn't say its effort if you leave that to it.
- **`ae` as a kind** is `ae` itself running, so you can tell a wait from a night in which it was off. If the laptop sleeps, that counts as time.

**Projects no longer have a lead chat of their own**, only streams with their chats, and quick chats. To delete what's left from before, stop `ae` and run `ae app --clear-old`. It deletes each project's old lead chat, with what was said there, and each stream that was made from an epic and never got a plan. It keeps every ticket, decision and piece of work. An old lead chat stays if it has any of those, a plan, designs, a message that's still waiting, or is a chat of a stream with a plan, or if its lead was at work when `ae` stopped, and `ae` says which stayed and why. `ae app --times` still has how long the leads of the deleted chats took. A deleted stream stays away until its epic has a plan, or new work is proposed for one of its tickets.

- **A copy of all of it is made first**, and `ae` says where: in `service/older` in `ae`'s data folder, such as `~/.local/share/ae`. If the copy can't be made, nothing is deleted.
- **To go back**, stop `ae`, delete `ae.db-wal` and `ae.db-shm` in `service` if they're there, and copy that file over `ae.db`. What happened since the copy is gone then.

If `ae` is killed outright instead of stopped, on a Mac what an agent had started may go on running. The next `ae app` ends what it finds. It can miss one of macOS's own programs, such as `tail`, that went off by itself. Windows ends all of it at once.

## Commands

Everything in the panel, and what agents use. `ae review` needs [`gh`](https://cli.github.com).

| Command | Does |
| --- | --- |
| `ae setup` | Shows what's on the laptop, and saves your AI tool, terminal and defaults. `--defaults` accepts the suggestions |
| `ae setup <project>` | Asks the questions about one project, such as whether its work stays on this laptop, and suggests tickets it already has on GitHub |
| `ae start` | Opens the lead of the project you're in, or goes to it. `ae start shop` does it from anywhere |
| `ae break` | Swaps the lead for a fresh one that carries on where it was. First say "break" to the lead. The panel's "Take a break" does both. `ae break shop` does it from anywhere |
| `ae app` | Opens the page where you talk to your projects' leads in the browser. `--times <file>` only writes how long everything took to that file |
| `ae task ABC-123` | Opens one agent in a worktree of that name, for a quick task. `--project shop` does it from anywhere |
| `ae review 45` | Opens an agent to review a pull request, in a worktree called `pr-45` |
| `ae doctor` | Checks what's installed |
| `ae screens set-up` | Makes what `ae` [looks at a screen](#agents-looking-at-screens) with, on a Mac with Docker |
| `ae ticket list` | Shows a project's tickets. `ae ticket --help` lists the rest |
| `ae open <name>` | Makes a worktree and opens an agent there. `--ticket 12` gives it a ticket. Opens one that has stopped again |
| `ae list` | Shows each agent and what it's doing |
| `ae send <name> "..."` | Messages an agent, once that's safe |
| `ae focus <name>`, `ae close <name>` | Goes to an agent, or closes it |
| `ae finish <name>` | Closes a finished agent and removes its worktree, only if nothing would be lost |

**The lead** is the agent you talk to: it writes tickets, opens agents for them and asks you before merging. It works in the project's main folder, not a worktree. If it has stopped, `ae start` offers to pick up its conversation. Only you can open or close it, and messages for it wait while it's closed. If you opened a lead yourself, without `ae`, close that one first: `ae` can't see it, and agents can't message it.

**When a conversation with the lead gets long**, it slows down and drifts. Choose "Take a break" on the project's page in the panel. The lead writes down what's only in that conversation, such as half an idea or the question it had for you. Then `ae` closes it and opens a fresh one, which plays that back in a few lines and waits for your answer. The page shows how far it is, and then what the fresh lead says and asks. If the lead is busy, the break waits. If it's asking you something, or you've half typed something to it in cmux, that comes first. If it writes nothing down, it stays open. The other agents keep working, and their messages to the lead wait until you've answered. You can also do it by hand: say "break" to the lead, and then run `ae break` in a terminal of your own. `ae break` refuses if the lead is in the middle of something, or if something came in after it wrote its handover: say "break" again. The panel's "Start with a fresh lead" and a new conversation from `ae start` use the last handover too, and tell the lead if it may be out of date.

**Ask the lead for something new**, in a sentence. It reads up, comes back with a question, and has a prototype made: a page you open with a double-click and can really use. Say what's wrong with it in your own words, and you get the next version, with the earlier ones still there. Nothing is built until you say yes to one version: what's still loose, what it does and doesn't do, and a few examples of when it's right. When it's finished, you get a page with pictures of it beside the version you agreed to, and what's the same, different, missing or not checked. Start with "idea:" to have a thought written down for later instead.

**An agent that has stopped**, such as when you closed its tab, goes on where it was: run the same `ae open` or `ae task` again, or pick it on its project's page. It picks up its conversation, and is told to look at what changed meanwhile. At a terminal, `ae` asks you first. `--new` starts a new conversation instead. `ae` also starts a new one, and says why, if the last one was for another ticket or role, or with another AI tool. A reviewer always starts new.

**Agents at once**, in Setup, is how many developers and designers each project may have open, 3 at first. On the page the number is for [pieces of work](#how-a-piece-of-work-goes-on), over all projects. `ae open` refuses one more, also when it's one that had stopped, and says who is open. One counts until it's closed or finished, even when it's done. Leads, reviewers and quick tasks don't count.

After a long break, the AI tool itself may ask whether to go on with the whole conversation or a summary. The agent then shows as `needs you`, and waits for your answer.

If `ae` can't tell whether an agent is still open, it won't open it again. That can happen with an agent that was opened in VS Code, which `ae` no longer works with: close its tab there, then run `ae close` with its name.

Run `ae start`, `ae task`, `ae review` and `ae open` in the project's folder, after `ae setup`.

**VS Code** isn't supported any more. An update takes `ae`'s extension out of it. If it was your terminal, choose another in `ae setup`, or use `ae app`. To go back to an `ae` that had it, run `ae setup` there to add the extension again.

**With cmux, on a Mac only**, each agent has a workspace, in a group for its project with the lead on top. It needs cmux 2.0 or later. Just before `ae` types a message, it looks at what the agent's terminal shows. The message waits while you have something half-typed there, or while a question or a menu is open. If you begin to type at the very moment it does, the message can still be added to yours.

`ae` can be started from any terminal, and opens cmux if it isn't running when an agent should open. If you have more than one cmux, agents open in the one that `ae` runs in. From another terminal, that's the first one that's new enough, starting with the `cmux` on your PATH. If you close an agent's workspace in cmux, cmux ends the agent about half a minute later, unless you reopen it.

### Worktrees from the old version

`ae work`, `ae clean`, `ae ctx` and `ae old` are gone, and so is opening Warp. The worktrees they made, in `.claude/worktrees` in each repo, are still there. Tidy up lists them with the others, and `ae` leaves them alone until you delete one there.

## Keeping a project's work on this laptop

If nothing may be pushed anywhere, run this once, with the name of the repo's folder:

```sh
ae setup shop
```

Say yes to "Keep all work on this laptop". It's suggested when the repo has no `origin`. From then on, `ae open` and `ae task` start from the laptop's own main branch, `ae finish` removes a worktree only when its work is on that branch, and Tidy up keeps the branch of any other. None of them contacts a remote, even if the project has one, and agents are told never to push. It has no pull requests, so `ae review` refuses. Claude Code also refuses the usual ways to push (see [What agents can't do by themselves](#what-agents-cant-do-by-themselves)), but that isn't watertight. If pushing must be impossible, remove the remote.

Run it again to change an answer, or use Setup in the panel or [the settings on the page](#the-settings-on-the-page). Your answers are in `~/.config/ae/projects/shop.json`, never in the repo.

## Settings

`ae setup` saves them in `~/.config/ae/config.json`, and so does `settings` on the page. Opening an agent needs them.

A file from an older `ae` is kept as `config.old.json` beside it.

## Agents looking at screens

Agents that design, build, review or lead can open a project's page, click through it and get pictures of it. It needs a Mac with Docker. [How it works, what holds it shut and what it can't tell](agents-see-screens.md).

You type none of it. A project's lead finds how its app starts and asks you once, in the same question that switches work on. Say yes and `ae` makes the image, fetches what the app needs and shows you a picture of it. It asks again when the start command or the files that go into the browser change, and uses the new ones only after your yes.

Each time a lead starts planning, `ae` takes the picture again. While there's none, or while the question about the app waits for you, the plan can't be agreed: the chat says why, what to do and has "Try again". A laptop that can't take pictures only gets a warning. A project with no screen plans as usual, and is asked when its first screen appears.

What it asks about:

1. How the app starts: the command, the port where it then answers, and the files it needs, such as `demo.py, web`. It starts without network, with only the named files. Those go in also where git doesn't track them, so agents see any data that you name. Files that usually hold secrets never go.
2. If the app needs more than Node, git and Python's standard library, a set-up command too, such as `npm install`. It should only install what the project depends on: of the project's folder, only `node_modules` and `.venv` are kept from it.
When packages change, run `ae screens set-up`, with Docker running. It makes the images again, and fetches from the internet for that.

The question about a merge then shows what the agents saw, clicked and didn't check, and so does merged work that `ae` merged by itself. A pull request only has counts, as it can be public. You can try the finished screen there, beside the chosen design if there is one. Where nothing of the files as they are now was looked at, it says "No agent has seen this".

## What agents are told

`ae setup` asks before adding a skill called `ae-lead` to your AI tool's skill folder. It tells the lead, developers, designers and reviewers how to work. The designer uses the Impeccable and Intent skills if you have them, and doesn't need them. Only `ae` starts it, and your other skills aren't touched.

It's kept up to date with `ae`. If you edit your copy, `ae` leaves it alone from then on. To go back to ae's version, delete the `ae-lead` folder and run `ae setup`.

## What agents can't do by themselves

With Claude Code, `ae` adds a few rules for the agents it opens. They hold in automatic mode too:

- **A lead** has to ask you before it merges or pushes. The question shows the whole command, such as `gh pr merge 31 --squash`. If you chose in Setup that the lead may merge small fixes, `ae` has it merge without asking you, and only pushing still asks. `ae` can't tell a small fix from a large one: the lead is told to ask you about the rest, but nothing holds it to that. `ae` only leaves out its own question. With Permissions on "ask me", Claude Code may still ask, as it does for any command, and in automatic mode its own check may still refuse a merge. A lead can't change files in the project's main folder with its editing tools. It may write its handover without asking you, and no other file.
- **Developers, designers and reviewers**, and quick tasks that an agent opened, can't merge a pull request or push to the main branch. If the project's work stays on this laptop, they can't push at all. The same goes for one you opened with `ae review`: if you want that pull request merged, do it yourself or ask the lead.
- **Quick tasks you open yourself**, in the panel or with `ae task` in a terminal, have no such rules, as you work with those agents yourself. That goes for one an agent opened too, once you open it again.

**What never needs your yes:** any agent may use `ae list`, `ae wait`, `ae focus` and `ae send`, and read and write tickets with `ae ticket`. A lead may also open agents, with `ae open`, `ae task` and `ae review`: it's told to open only what you agreed to. This holds with Permissions on "ask me" too. If one of these is joined to another command, that one is still checked. With "ask me", Claude Code may still ask about a long ticket comment, mostly in PowerShell, as it can't check every way of writing one.

**These catch slips. They aren't a sandbox.** They go by how a command is written, so an agent could still get past them, such as from inside a script. If the work stays on this laptop, nothing stops a developer from merging in the project's main folder. Your own Claude Code settings stay as they are.

An agent gets its rules when it's opened. After an upgrade, or after changing whether a project's work stays on this laptop or whether its lead may merge, close the ones that are open and open them again.

A company policy can make Claude Code ignore these rules. `ae doctor` says so if it finds one.

### How a piece of work goes on

This is a part of [where `ae` is going](../PRODUCT.md). It's off in each project until you switch it on there: see [the page in the browser](#the-page-in-the-browser).

Once you approve a piece of work, `ae` takes it through its stages by itself: build, review, fix, done. It goes on with the page closed, for as long as `ae` runs. Each review is by a new agent that knows nothing of the others. `ae` looks at the worktree itself after each stage, runs the checks itself on each commit, and [merges by itself](#what-goes-by-itself) what's reviewed and checked.

**The ticket's level says who does it.** A ticket is everyday unless it's marked risky, which is for work where a mistake could expose secrets, lose work or data, or merge or delete the wrong thing. You see the level with the ticket and can change it, and the lead can't raise it without you. Everyday work goes to Sonnet at medium and risky work to Opus, unless you chose otherwise in `settings`.

**Work gets one review.** Risky work gets a second only if the first finds a way to lose work or data, expose secrets, or merge or delete the wrong thing, and it checks only that fix. The other fixes aren't reviewed again. Work you approved before tickets had a level keeps what you approved.

**The checks run while the reviewer reads,** so you don't wait for one and then the other. The builder only runs the tests that go with what it changed, and the reviewer is told what `ae`'s own run gave. If the checks fail during a review, the review is still finished, and the next fix gets both. If `ae` is stopped in the middle of them, a file that a test had there at that moment stays, and the next fix is told of it. `ae` never merges, or asks you about it, unless the checks passed on exactly that commit, if the project has any.

On the page the bar on the left has every project with its lead, and below it a row for each piece of work: its name, the step it's at and a tiny bar. What the bar shows depends on what can be counted: one track while tests run that say how many they are, a piece for each finding while those are fixed, and otherwise only a dot for each minute. Point at a row, or go to it with the keyboard, and it says the rest, such as "143 of 214". A row that needs you says so, and one that's stopped too. What was merged is one line per project, and goes once you've looked at it. Press the arrow beside a project to fold it.

**Press a row and that one opens beside the talk**: what it's doing now, its files, any question it has for you, and a line to write to it. What you've begun to write to the lead stays, and so does what you've begun for each of the others. Option (or Alt) with the up and down arrows goes from one to the next, F6 goes between the bar, the talk and what's open, and Escape closes it. In a narrow window it opens in place of the talk, and on a phone the bar is the first page.

**On a big screen the work is always beside the talk**, from a window 1600 pixels wide: a card for each piece of work of that project, with how far it is, who is at it, its files and its steps. Press "Open" and that one takes the place of the cards, and the talk doesn't move. From 2200 it has two columns: what it's about, and what it does right now. The first page has the work of all your projects beside the bar, from 1100. A piece of work that needs you has its whole question on its card, and you can answer it there. A number only answers the card that the keyboard is in, so it can't be meant for another one. Go there with F6 and Tab, or with the mouse.

"Whole page" shows the steps from left to right, with one pane beneath that follows the work. A review and the tests that run at the same time stand in one frame. Press a step to look at that one: the pane then stays there until you press "Go there". It also stays if you've scrolled up, opened something or begun to write. While the tests run, you see how many have run, such as "212 of 4,433", if they're run by pytest or vitest, or print it as `[120/600]` or as numbered `ok` lines. A `~` means that how many there are is from the last run. For all others you see how long they've been at it beside what the last run that passed took, and the first time only the time so far. It says which of these it is. While something is being fixed, each finding is ticked once the builder says that it's done with it. That's only its word: the checks and the next review come after it. The merge shows each of its steps, and how many of GitHub's checks are fine. "needs you" at the top opens the next one that does, across your projects, and "see all" beside it lists them. Only a question's own choices answer it: writing "yes" doesn't, but for ticket changes and starting work, where your yes in the talk counts.

The question about the merge names one commit. It keeps apart what `ae` checked, what the agents say and what nobody checked. If nobody reviewed the last changes, it says so in the choice itself.

- **Several can start with one press.** If the lead proposes some that can go side by side, they're one question. Take the tick off what you don't want yet, and press once for the rest.
- **Up to three pieces of work go on at once,** over all your projects, also two in one project: each has its own worktree and branch. The rest wait their turn, and the page says what for. The number is "Agents at once" in the settings, from 1 to 6. A higher one counts as 6 here.
- **What waits for you takes no place,** so others go on meanwhile. Once you answer, it goes on as soon as there's a place, before new work. If it has to wait for one, the page says so. A merge you approved comes before all else, and of new work, that of a project where nothing goes on comes first.
- **Two that change the same files go one after the other,** if their tickets say what they touch: the second waits until the first is merged or stopped. A ticket that doesn't say so can start. If both changed the same place after all, the second finds that main has moved on when it's merged, and a builder repairs it.
- **The checks of one piece of work run at a time in each project,** and two at most over all. One that waits for that says so.
- **What you do to one touches only that one.** One that fails, is stopped or waits for a usage limit doesn't hold up the others, except those that use the same AI tool when its limit is reached.
- **It asks when it can't go on:** an agent failed three times or says that it isn't finished, a stage has begun ten times for whatever reason, the AI tool is missing or signed out, or something is in the way of the merge. You can have it carry on, use the other AI tool, skip a review, or stop the work.
- **It never changes the AI tool by itself.** If you choose the other one when it asks, that's your yes to exactly that: for one review, or for all the building from then on. If a usage limit is reached, it waits and goes on with the same tool, unless you choose the other.
- **If main moved on and the work no longer fits,** a builder repairs it by itself, at most twice in a row. Your earlier yes doesn't count for the result: you're asked again, and told that nobody reviewed the repair.
- **You can want something else first** when you're asked about the merge. Someone builds that, and you're asked again.
- **Where GitHub wants somebody else's review,** `ae` waits for it, looks again now and then, and merges once it's there.
- **You can talk to the agent that's at work,** stop it, and let it carry on. What you say as it ends isn't lost: whoever is next hears it.
- **Stopping the work keeps its worktree and its branch.** After a merge both go. If there are files in it that nobody committed, you choose: keep the folder, or delete it with exactly those files.
- **The ticket follows:** `in progress` when the work starts, `in review` when you're asked about the merge, and `done` once it's merged. If the ticket can't be changed, the work goes on, and `ae` tries again later.

If `ae` is ended in the middle, start it again. It ends what its agents left running, looks at the worktree, and goes on where it was. If that happened just as it made a worktree, a second one can be left over, with nothing in it.

### What goes by itself

Working by itself is how `ae` works. There's nothing to switch on, and you aren't asked about what agents run or read, as you may be asleep.

- **The lead looks around.** It reads files outside the project, opens web pages and searches.
- **The lead runs commands,** also joined ones, with Claude Code on a Mac. They run in a sandbox of `ae`'s own: they can read and use the network, but change nothing except in a folder of their own that goes away, not even in the project. They get none of your sign-ins, and can't talk to other programs on this laptop, such as a database. A few that only look run as you, such as `gh run list` and `git fetch`. With Codex, or on Windows, there's no such sandbox, so only commands that surely just look go. What doesn't go is refused, and the agent goes on without it.
- **Your yes in the conversation is enough.** Write "do them all", and the lead makes the tickets and starts the work itself, as many side by side as the settings allow. It says what it started, and what waits for what. `ae` checks that the message it names is your own, from this conversation, and that it starts a ticket only once. What you press after you wrote it goes first: a stop, a no, or changes that you left out. Whether your words really were a yes, `ae` can't tell: that's up to the lead. It's told that a question isn't one, and nothing that you only quote or paste. At the work you see "Started on your: “…”", with one press that stops it.
- **The lead writes the project's notes,** and no other file of yours. If someone changed them since it read them, nothing is written. The version before each change is kept in `ae`'s data folder, under `service/notes`.
- **Builders, reviewers and checks use the network.**
- **Work that you agreed to is merged.** Only once its reviews are done, nothing that must be fixed is open, the last changes were seen by a reviewer and the checks passed on exactly that commit. If no reviewer saw the last changes, one more looks at just those, at most twice. In all other cases you're asked, such as when a review was skipped, the project has no checks or a file may hold a secret. A merge that you were asked about before `ae` did this by itself still waits for you. One that went by itself is shown as "merged by itself", never as something you approved.

What stays:

- **Only what you agreed to begins.** You're still asked, with a press, before work is switched on in a project or set up and checked in another way, before it may leave this laptop, and before a review is skipped.
- **Files that usually hold secrets stay shut,** by their names, in the project and outside it. A secret in a file with an ordinary name can be read, and with the network it can be sent out. So can a password in the address that the project's git has, as git needs that itself. If yours has one, take it out first.
- **Apart from those notes, nobody changes or deletes anything outside the project, and nobody force pushes.** A lead still can't edit, commit, push or merge.
- **Nothing is merged by itself while main is broken:** when a check failed there on GitHub that also runs for pull requests. If `ae` can't tell, such as when a check there has no result yet, it counts as broken. You're asked, and your yes still counts, as this work may be what mends it. `ae` looks again every ten minutes. A check that never runs for a pull request, such as one each night, doesn't stop it, and the page says that it failed.

### What holds an agent that `ae` runs for one piece of work

A **builder** may write and commit in its own worktree and nowhere else. A **reviewer** only reads. Neither may push, merge or change a ticket. Only a builder that has to settle a conflict with main may merge that into its own branch. Both use the network. Neither may read your sign-ins, keys, files that usually hold secrets or what `ae` keeps.

A **designer** may only write the drawings it was asked for, in a folder of `docs/drawings` that's new, in a worktree of its own. It never has the network, and it can't commit. With Claude Code it runs no commands at all: it only reads, searches and writes those files. Codex can't read a file without a command, so there its sandbox holds it, to that folder. In both, `ae` looks at everything in the worktree afterwards and commits exactly the drawings. If there's anything else, such as another file or a link, it takes none of them, and says why. What it draws is code, and runs only [shut in](designs-shut-in.md).

**Nobody has finished an independent check of this.** Whoever built it tried each thing that's listed here, in a made-up project. Someone else began to look for ways out, but didn't finish. An agent can read most files on your laptop, and what it reads goes to the company of its AI tool. So if a project or the laptop has something sensitive on it, whether agents work there is your own choice, and you make it for each project. The page says this too before you switch work on.

What makes sure of that depends on the AI tool and the laptop:

| | On a Mac | On Windows |
| --- | --- | --- |
| **Codex** | Its own sandbox. | Its own sandbox, once someone has set it up as an administrator. `ae` doesn't start one without it. |
| **Claude Code** | Its own sandbox. | **It has no sandbox there, so nothing holds what it runs.** A builder runs in Claude Code's own auto mode, which judges each command, as when you run it yourself. See below. For a reviewer `ae` goes by how a command is written: only what looks goes, and you get no questions. That catches slips. It isn't a wall. |

On Windows, choose Codex for work where that matters.

**A builder with Claude Code on Windows** runs in Claude Code's auto mode. A second model there judges what isn't surely harmless, and blocks what looks risky. The builder is told, and goes on in another way. You're asked only once Claude Code asks itself, after three blocks in a row.

- **What `ae` still refuses,** if the command says it plainly: a push, a merge, a change to main or another branch, and showing a file that usually holds a secret. Its tool for editing only changes files in its worktree.
- **What `ae` leaves to auto mode,** where it asked you before: the network, installing, writing or deleting outside the worktree, new branches and tags, git's settings and hooks, how AI tools are set up, and whatever a script does inside. When this was tried, auto mode let a plain command write and delete in the project's main folder and add a git hook. It blocked scripts that read a file with secrets, but that's a judgement each time.
- **If auto mode isn't there,** as a company can turn it off and older models don't have it, `ae` goes by how a command is written, as it did before: it lets through what only looks, commits, and the checks you've allowed, and asks you about the rest. The first time, it gives the command back to the builder and says so. You see that in its steps. It does the same if your company lets only its own hooks or permission rules count, as `ae`'s wouldn't then, or if your Claude Code is from before auto mode.
- **It was tried with the real Claude Code on a Mac without its sandbox,** and not yet on Windows, nor with PowerShell.

On a Mac, the sandboxes also hold these, for a builder and a reviewer:

- **Files that usually hold secrets,** in the worktree and in the project's main folder: `.env` files of any name, `server.pem`, `service_account.json`, `prod.env`, `.npmrc` and what's in `secrets/` or `.envs/`, also under another name or in a folder that was moved. The whole list is in `src/ae/rules/secrets.py`. See below for what stays open.
- **`.env` files elsewhere,** such as in another project, by their usual names: `.env.local`, `.env.uat`, `.envrc`.
- **What browsers, shells and AI tools keep** in your home folder: history, cookies, conversations and settings, in their usual places. The tool itself still reads its own, to run and sign in. An agent's commands can't, so it can't look up your skills there, or a very long output that Claude Code put aside. It's told to keep such output short.
- **Your open terminals.** What you type there can't be read, and nothing can be written there.
- **Your proxy.** The AI tool uses it to get out. What the agent runs gets its address only if the work has the network.
- **The worktree's cache of packages.** What's in it can change, but it can't be moved, deleted or replaced.

Some files with such a name stay open, as a project can't be built without them:

- **What's in the last commit, with exactly that content,** such as a `.npmrc` or a made-up key for tests, also under another name. An agent can read that in git anyway. Once the file has something else in it, it's shut from the next start on. An `.env` file with a usual name is always shut.
- **Examples and source code,** such as `.env.example` and `secrets.py`, unless git ignores them. An `.env.php` or `.env.js` isn't taken for code. Code of such a name in a submodule is shut.
- **What a build made,** in a folder such as `dist`, `target` or `.next` that git ignores as a whole. Keys, `.env` files and links in there stay shut, and so does a file with the same name as a shut one, as it can be a copy. A copy with another name, such as `dist/credentials.json`, can be read.
- **Installed packages,** in `node_modules` and `site-packages`, in a `vendor`, `deps` or `Pods` that git ignores as a whole, and a Python environment, also one called `.env`. So keep no secrets of your own in there. If git ignores only part of such a folder, as with `vendor/*` and `!vendor/ours/`, only that part is open.

So if a test needs a file that's shut and holds no secret, commit it. `ae` goes by names: a secret in a file called `notes.txt` can be read. It looks at what's there when an agent or the checks begin. So don't put a secret in the project while one is at work: in a new file it's only shut by name if that's an `.env` file, and in one that's committed, such as `.npmrc`, it isn't shut at all until the next start. In a folder outside the project that a link leads to, `ae` looks at the first 20,000 files, and doesn't follow links in there. And if an agent is stopped before it commits a made-up key that it wrote itself, that's shut for the next one: delete it, or commit it.

With Claude Code this was tried with a real agent. With Codex it was tried with Codex's own command for its sandbox, `codex sandbox`, and variables that the test set itself. So it wasn't tried what a real Codex agent's own commands can do.

**Your hooks in Claude Code and Codex are off for these agents,** as both tools run those outside their sandbox. If one of them formats code after each change, that doesn't happen here. Your add-ons (MCP servers) are off too.

What a sandbox leaves open:

- **What `ae` or you run later.** A builder writes the project's code and tests. Whoever runs those outside the sandbox runs what it wrote.
- **What's new in the project's git folder, in Claude Code.** `ae` has to shut each thing there by name. A builder can't change a branch or worktree that's there when it starts, but it can make a branch, or change one made after that. So with several pieces of work in one project, it can move the branch of one that began later. Whatever is on a branch, only the commit you approved is merged. It can't change what git keeps for the other's worktree: that was tried with a real agent, on a Mac.
- **git's store of files,** which all worktrees of a project share. A commit has to write in it.
- **On Windows, what isn't there yet.** Codex's sandbox can only shut a file that exists, so a builder could add a new `.codex` or `.mcp.json`, or a branch next to its own. Look for those in what it changed.
- **Your company's own hooks** in Claude Code or Codex. `ae` can't switch those off, and they run outside the sandbox.
- **Keys in variables that don't look like one.** `ae` takes away those whose name says so, such as `SHOP_TOKEN`, and addresses with a password in them, but not a proxy's. What Claude Code or Codex itself signs in with stays, so its commands can read that too. If a program of yours fetches a key for Claude Code (`apiKeyHelper`) and needs a variable for that, name the variable in that setting.
- **Keys in the terminal where you start `ae`.** On a Mac, a command in the sandbox can still look at what a running program was started with. So don't start `ae` from a terminal with a GitHub token or another key set.
- **Files with secrets on Windows** are shut in the worktree and the project's main folder. Elsewhere only the folders with sign-ins and keys are. Claude Code has no sandbox there: its own tools for files refuse them, and so does `ae` if a command plainly shows one, but a script that it runs can read them.
- **What browsers, shells and AI tools keep, with Codex on Windows.** Only Codex's and Claude Code's sign-ins are shut there. Codex's sandbox needs some of Codex's own folder, and nobody could try yet what it does without the rest.
- **Linux.** Nobody tried any of this there, with either tool. Codex may also miss something of its own folder, which is shut there.
- **What an AI tool keeps somewhere else,** if you moved its folder with `CODEX_HOME` or `CLAUDE_CONFIG_DIR`.
- **Servers on this laptop,** for a builder, as a project's tests often start one. It can reach any that runs, such as a database without a password. If one of them passes things on to the internet, such as a proxy, that's a way out. The page of `ae` needs its key, which no agent gets. A server that a builder starts for the whole network may be open to it while it runs. A reviewer can't reach any unless the work has the network.
- **What a project's checks have downloaded.** A builder can change the worktree's own copy of that, as it can change the code.

With Claude Code on Windows there's one more: a commit runs the project's own git hooks. A builder can't change those, but it can change the settings that some of them read, such as pre-commit's.

**Codex can't always let a builder reach servers on this laptop.** On a Mac it needs a part of Codex that's still experimental. If that's gone, or if your settings or the project's let Codex reach sites through it, `ae` shuts this laptop's servers too, as they'd open the internet with it. On Windows it can't at all yet. Tests that start a server then fail, and the builder says so. Codex can also end a command at once when it tries to reach the internet, and what it had printed is lost.

A project's tests may need what's shut, such as looking at other programs or opening a terminal of their own. Installing packages can too, if that sets up git hooks. Then the agent says in its report what it couldn't try.

**With Codex on a Mac, a builder can't rename or delete a folder,** only files. That comes with how its sandbox keeps `.env` files shut. So for work that moves folders around, or checks that clear one, choose Claude Code.

**While the checks run in the worktree, a reviewer reads in a copy of its own.** It's a folder next to the worktree with `-review` at the end, with exactly the commit it's asked about. So nothing that a test leaves behind, or changes for a moment, shows up in the review. What's installed in the worktree is linked in there, but no file that usually holds secrets, and it's as closed to writing as the rest. If it can't be linked, the reviewer only reads and is told so. `ae` removes the copy after the review. If it can't be removed then, that stops nothing, and `ae` tries again when it starts. A project without checks has no copy. The copy goes by your own git settings, not by those that only this project's `.git/config` has. So if one of those changes files as git reads them, such as a filter, the reviewer sees them without that.

### What holds a project's checks

`ae` runs the project's own checks on each piece of work, as an agent's word that they passed counts for nothing. An agent wrote some of what runs then, such as a test. So the checks, and the command that gets a worktree ready, don't get your sign-ins and keys from `ae`, nor its own settings and data.

**On a Mac a sandbox holds them.** They write only in the worktree, a temporary folder and a cache of the worktree's own. They can't read your keychain, the same files with secrets as an agent (also not once they or their folder were moved), any `.env` file elsewhere but an example, the usual places for sign-ins and keys, or what browsers, shells and AI tools keep. They can't use your open terminals, or have another program do something for them. They use the network, as does the command that gets the worktree ready.

**On Windows and Linux nothing holds them.** A test that an agent wrote can do whatever you can, so it can also read every file with secrets. `ae` keeps that with each result.

What the sandbox leaves open:

- **Servers on this laptop.** Many tests start one and talk to it, and the sandbox can't tell whose a server is. So they can also reach others that run here, such as a database without a password. The page of `ae` is one too, but it takes its key, which they don't get.
- **Your other files.** They can be read, but not changed. That includes a key that you keep in an unusual place. Without the network they can't be sent beyond this laptop, unless a server that runs here passes them on.
- **What git ignores in the worktree,** such as installed packages. An agent may have changed those too, so checks can pass there and fail elsewhere.

Some of what git does with a project isn't held either, as `ae` runs git itself:

- **Filters in your own git settings.** If one runs a script from the project, `ae` runs it too when it looks at a worktree, as an agent may have changed it. Git LFS isn't like that.
- **Hooks that the project keeps in git.** `ae` runs none in a worktree. But when work lands on this laptop, git runs yours in the main checkout as always, and that includes a hook that came with the work you approved.

If your checks need something that's shut, they fail and say so. If that can be because of a file that usually holds secrets, `ae` names it. That also goes for one that your tests left in the project the last time, such as a key that they made: have them make it in the temporary folder. The same goes for a private package server that you sign in to, and `ps`. Files that they leave behind have to be ignored by git, or they count as failed.

When something new comes onto main with a new package, `ae` gets that ready in a copy of main. Tools that keep packages in the worktree itself, such as npm in `node_modules`, don't have it there yet, so the checks fail unless their command installs it. The same goes for uv if the setup uses another version of Python than the checks, so give both the same one.

### How finished work lands

- If any commit of the work has a file that usually holds secrets, the question about the merge names it first, also if it was deleted again. `ae` goes by the name and never shows what's in it.
- `ae` merges the commit you said yes to, by its number, or the one that goes by itself. Anything that's committed later stays out, and if it's there before the merge begins, you're asked again.
- If main moved on, `ae` brings that in, runs the checks again and asks again, unless it goes by itself. If that conflicts, or the checks fail with it, a builder repairs it first.
- Work that stays on this laptop is never pushed, and nothing is asked of `origin`.
- git refuses to touch a file of yours that isn't committed. If one is in the way, nothing is merged, and `ae` says which.
- On GitHub it opens one pull request, waits for its checks and squashes it. If GitHub has no machine for a check in 20 minutes, or never begins one that the repo has for each pull request, it says that and stops waiting. If Actions is switched off for the repo, merge it by hand.
- If you merge it by hand meanwhile, `ae` sees that and doesn't merge it again.
- GitHub only makes sure of the commit that's merged. If someone else's lands in the same second, both are on main, and `ae` says so afterwards. To rule that out, have GitHub require that a branch is up to date before it merges.

It needs git 2.38 or newer.

## Working on ae

See [CONTRIBUTING.md](../CONTRIBUTING.md).
