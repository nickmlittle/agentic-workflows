# Your first piece of work on the page

From `ae app` to something merged. [Using ae](using-ae.md) has the details.

## Before you begin

- `ae setup` is done, and Claude Code is signed in. With Codex too, another tool reviews than the one that builds.
- The project has a folder with git in it. Its main branch is as you want work to begin from: what isn't committed, an agent doesn't get.
- If a lead or agents are open for this project in a terminal, let them finish or close them. A project has one lead at a time. The page names those that may still be open.

## From `ae app` to the first merge

1. **Type `ae app`** in a terminal of your own, and leave that window open. Choose your project on the page.
2. **Say what you'd like to have built.** Work is off in every project until you switch it on there, so the lead first looks up how the project is got ready and checked. You can also press "work: off" beside the project's name.
3. **Read the question, and say yes if it's right.** It shows the exact commands, what the checks leave out, whether work leaves this laptop, and what holds an agent and what doesn't. The yes is for this project only.
4. **`ae` tries those commands once**, in a folder of its own beside your project, which goes away afterwards. If they pass, the lead can propose work. If they don't, nothing new begins yet: see below.
5. **Approve the work.** You see what you'll have, how you can tell that it's right, and who does it.
6. **Wait, or go on talking.** One builds, others review, and `ae` runs the checks itself. Up to three pieces of work go on at once, over all your projects. Each has a row in the bar on the left, which opens it beside the talk.
7. **Say whether it's merged.** The question names one commit, and has a list of what nobody checked. Look at the result yourself first if it's something to look at: its branch is named under "What you agreed".

## If something looks stuck

- **"Needs you" at the top** is the first place to look. Nothing goes on without that answer, also in other projects.
- **"work: stuck"** means that the checks didn't pass when `ae` tried them, before anything was changed. Press it to read what they said. Often they need something that isn't there: a `.env` file, a sign-in, a browser, or a package that the setup doesn't install. Ask the lead to find other commands. "Try it again" is for when you put something right. "Use it as it is" goes on all the same, and then work can fail on it too.
- **"Waits until ... is over"** is another piece of work that goes first, such as one that changes the same files. **"It waits its turn"** means that as many go on as may. One that waits for you takes no place.
- **A usage limit** goes over by itself, and the work goes on.
- **The page says that `ae` isn't running.** Type `ae app` again. It goes on where it was.
- **None of these?** Open the work and press Stop, then "Carry on". Its folder and branch stay.

## Switching it off, and going back to the terminal

**Press "work: on" and then "Switch it off".** Whoever is at work there is stopped, and nothing more is built or merged in that project. Folders, branches and what was agreed stay. If something was already on its way into main at that moment, it can still arrive, and the page says so if it did. Once it's on again, work that had begun goes on at once, as you approved it, and a merge you had said yes to happens too. If you now have work stay on this laptop, what was agreed for GitHub waits until the lead proposes it anew.

**To work from the terminal again,** end `ae app` with Ctrl-C and use `ae` as before. Your tickets are the same ones. What an agent built on the page is an ordinary branch in an ordinary worktree beside your project, and "Tidy up" lists it. Whatever you had from the terminal is as you left it: `ae app` takes another name if one is taken.
