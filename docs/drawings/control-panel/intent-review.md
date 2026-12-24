# Control panel: what you're trying to do, moment by moment

Written before the drawings, to judge the first outline of the panel and the `ae` menu of that time. The owner chose the drawing beside this, one list, on 24 December 2026, and the corrections below were accepted with it. What to build is in the [design](../../superpowers/specs/2026-12-24-ae-design.md). To try the drawing, open `index.html` in a browser.

| Moment | You want | You know | See first | You do | You end up |
| --- | --- | --- | --- | --- | --- |
| Morning, work from yesterday | To carry on without working out where you were | Roughly which projects | What was wrapped up, each with its next step. Then anyone waiting | Pick one: its lead sums up and asks where to continue | Talking to that lead |
| Busy with one agent, another needs you | To finish this thought, then go | Nothing: the panel is hidden | A notice where you are now, with who and why | Go to it now, or carry on | With the other agent, then back |
| An idea and nothing else | To get it out of your head | One sentence. Not a name, maybe not a project | A place to type | Type it, then say where it belongs | Back where you were, or talking to a lead |
| Taking on a repo you have | To talk to a lead about it | Its name. Not how `ae` works | That repo, and the one question that matters | Say whether work may leave the laptop | In the lead's window |
| Giving a lead something to go on | It to start on the right thing | What you want, in a line or two | A box to type in, that may be left empty | Type or skip | In its window, already under way |
| A project left a week ago | To remember, then carry on | Almost nothing | Where you left it: the last thing said, what's open | Pick the lead up, or start it afresh | With a lead that says where things stand |
| Handed designs | To look, then say which | That you asked for some | That they're ready, and whose | Open them, then go to the designer | Having answered |
| Finishing for the day | To stop, and trust it's all kept | That things are running | One choice, "Wrap up", and who is waiting for you | Choose it, answer anything quick, walk away | Told when it's safe to shut the laptop |
| The very first run | To see it work | Nothing | What it found, and one thing to press | Accept, then pick a repo or an idea | Talking to a lead |

## What was wrong in the outline

1. **It would miss the lead's questions.** When a lead asks "Merge this?" and stops, `ae` records `done`, not `needs you`. So the panel must treat a lead or a quick task that has finished its turn as waiting for you, until you've gone to it. A developer that's done is its lead's business, unless no lead is open.
2. **"Show every project and its agents" is a wall of text.** Ten projects with four agents is 40 lines. Show in full only who needs you, and give each project one line.
3. **A panel can't tell you anything while it's hidden**, and the outline only said that getting back mustn't be hard. The notice and the way back have to be in the agent's window: `ae` pinned at the top of cmux's sidebar, and in VS Code's status bar. Today the VS Code extension only warns about agents in its own window.
4. **It asks for a name before the idea.** The idea comes first, and `ae` suggests a name from it.

## What's missing

- **An idea for a project you already have.** It's the more common kind. Keep it as an idea ticket without opening a lead.
- **Where you left it.** Nothing in the outline helped you remember a project. The note a lead writes when wrapping up does. Without one, show the last thing it said.
- **How designs are handed over.** An agent needs a command to do it, so that they show up as waiting for you. A tab left open must still work after the panel restarts.

## Wrapping up

The first proposal was right that nothing is merged or thrown away, and that quitting stays separate. Three things changed:

- **"Wait for it" can't work for an agent with a question.** It would wait all night, and `ae` can't message it safely. So ask before starting: answer it now, or leave it open with its question.
- **Don't ask about busy agents.** You may have walked away. Wait for them by default, and offer "leave it running" on the screen for whoever is still there.
- **A commit shouldn't hold it up.** With permissions on "ask me", committing can itself ask you something. Files stay in the worktree either way, so an agent that asks something on the way is left open with its question, and the rest go on.

"You can walk away" is true at once. "Safe to shut the laptop" is only true at the end, so they're said separately. In the morning, start one lead at a time: three at once would be three questions at once. The lead opens its developers again after you've said where to continue.

## In the way in the menu

- `ae` closes after every action, setup included, which then says to type `ae` again.
- Up to eight questions stand between a repo and its lead. Only one can do harm if it's wrong: whether work may leave the laptop. Ask that, and show the rest as suggestions.
- "Start work", "What's running" and "Quick task" make you know what's open before you choose. You think "harbor-shop", so choose the project first.

## Not needed on the first screen

Setup, and tidy up: leads already tidy after a merge. Working agents one by one: a count is enough until you ask.
