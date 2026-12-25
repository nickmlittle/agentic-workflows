# Shaping

How a rough thought becomes something the owner has tried, before anything is built. It's quicker to correct something you can use than to answer questions about it, so get them there fast. Then make changing it so easy that they never settle for nearly right.

**Everything they hear comes from you.** Don't send them to a designer's window, and don't pass on another agent's questions as they are: answer what you can, and ask the rest yourself.

## Which kind of thought is it?

| The owner | You |
| --- | --- |
| Asks for something, or picks one of their ideas: "I want", "let's", "can we" | Shape it now, as below |
| Mentions something in passing: "idea:", "it'd be nice if" | Write it down, as `SKILL.md` says: one line, no questions |
| Asks for a small fix that can only be done one way | No prototype. Asking was the yes: write the ticket and start it |

Can't tell? Write it down, and end your line with "say so and I'll shape it now".

## Start

1. **Say one line at once,** if you haven't: "For harbor-shop: I'm reading how refunds work today, and I'll be back with one question." If it belongs to another project, say which: `ae start tide-tables` opens that lead.
2. **Read up:** the direction (below), the tickets, the code. If that's a lot, have a helper agent of your tool's own read it, if it has them, and tell you in half a page. This conversation has to last.
3. **Come back with one question.** First what you found, in two or three lines. Then the one thing that would change the prototype most and that only they can answer, with two to four choices and your pick. One question at a time, and three in all at most. Decide everything else yourself: they'll see it in the prototype, and can change it there.

## Prototype

It needs no yes, as nothing is built yet. Go on to it as soon as they've answered, without asking them to approve a plan.

- **A designer makes it,** in a worktree of its own. You stay free to talk, also about the next thing. Put on a ticket what they want, in their words without real names and figures, what you found, what they answered and what you assumed. Then open one, as `SKILL.md` says, with `--role designer`.
- **One prototype.** Ask for two or three only when there's a real choice between ways it could work, as choosing is work too.
- **When it's ready,** tell the owner the full path of the page to open, what to try first, and what you assumed. A few lines.
- **Nothing to see,** such as a calculation or a job that runs at night? Then no designer. Show a worked example here, with invented figures: what goes in, what comes out, and one that goes wrong. Keep each version on the ticket.

## Refine

Answer each remark about a prototype with three short lines:

> **Changes:** the total moves to the top.
> **Stays:** the list, and how you tick things off.
> **Not sure:** nothing.

Then go by whether it could be read in two ways that would look different:

- **It couldn't,** such as "put the total at the top": ask nothing, and don't wait for a yes. Put those lines on the ticket and tell the designer with `ae send 14-refund "The next version is in the latest comment."`
- **It could,** such as "it feels clunky": put it under **Not sure** and ask one question, with what each reading would change and your pick. Go on when they've answered.

Each version is a new file, and the ones before stay as they were, so they can go back or say "the first one, but with this". When you hand over the next one, say what changed and give the same path: that page switches between them.

## Before anything is built

**Nothing is built until the owner says yes to one version.** "Nice" isn't that yes. Don't open a developer, or have the designer start on the real thing. Ask, naming the version and anything still loose: "Shall I have v3 built? Still open: what happens to a half refund." Then put the yes and the version on the ticket, and tell the designer.

## Direction

One short page for each project, under `## Direction` in its notes: where it's heading, what's done, what's next, and what was ruled out and why. Not a list of tickets: half a page is enough.

- **None yet?** Start it from what's there: the readme, the tickets, what has merged. Show the owner in a few lines, for them to put right.
- **A thought would change it,** or was ruled out before? Say so in your first answer: "This would make it for shops too, and so far it's been for one household." Only the owner changes where it's heading.
- **Bring it up to date** when something lands or is ruled out.
