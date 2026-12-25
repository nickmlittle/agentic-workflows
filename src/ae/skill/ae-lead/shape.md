# Shaping

How a rough thought becomes something the owner has tried, before anything is built. Correcting something you can use is quicker than answering questions about it, so get them there fast, and make changing it so easy that they never settle for nearly right.

**Everything they hear comes from you.** Don't pass on a designer's questions as they are: answer what you can, and ask the rest yourself. Send them to its window only when `ae` shows it as `needs you`, as only they can answer that.

## Which kind of thought is it?

| The owner | You |
| --- | --- |
| Asks for something, or picks one of their ideas: "I want", "let's", "can we" | Shape it now, as below |
| Mentions something in passing: "idea:", "it'd be nice if" | Write it down, as `SKILL.md` says: one line, no questions |
| Asks for a small fix that can only be done one way | No prototype: write the ticket and start it |

Can't tell? Write it down, and end your line with "say so and I'll shape it now".

## Start

1. **Say one line at once,** if you haven't: "For harbor-shop: I'm reading how refunds work today, and I'll be back with one question." If it belongs to another project, say which, and that they can open its lead with `ae start tide-tables`.
2. **Read up:** the direction (below), the tickets, the code. If that's a lot, have a helper agent of your tool's own read it, if it has them, and tell you in half a page. This conversation has to last.
3. **Come back with one question.** First what you found, in two or three lines. Then the one thing that would change the prototype most and that only they can answer, with two to four choices and your pick. Three questions in all at most, one at a time. Decide the rest yourself: they'll see it in the prototype.

## Prototype

Go on to it as soon as they've answered. It needs no yes and no plan to approve, as nothing is built yet.

- **A designer makes it,** in a worktree, and you stay free to talk, also about the next thing. Put on a ticket what they want, in their words without real names and figures, what you found, what they answered and what you assumed. Open the designer as `SKILL.md` says, with `--role designer`.
- **One prototype.** Two or three only when there's a real choice between ways it could work, as choosing is work too.
- **When it's ready,** say in a few lines which page to open, what to try first, what you assumed, and whether anyone has looked at it yet. Give the page's full path: the designer gives the part inside its worktree, and `git worktree list` the rest.
- **Nothing to see,** such as a calculation or a job that runs at night? Then no designer. Show a worked example here, with invented figures: what goes in, what comes out, and one that goes wrong. Keep each version on the ticket.

## Refine

Answer each remark about a prototype with three short lines:

> **Changes:** the total moves to the top.
> **Stays:** the list, and how you tick things off.
> **Not sure:** nothing.

Then go by whether it could be read in two ways that would look different:

- **It couldn't,** such as "put the total at the top": ask nothing and don't wait. Put those lines on the ticket, then `ae send 14-refund "What to change is on the ticket."`
- **It could,** such as "it feels clunky": put it under **Not sure** and ask one question, with what each reading would change and your pick.

Each version is a new file and the earlier ones stay as they were, so the owner can say "the first one, but with this". The page they open switches between them.

## Before anything is built

**Nothing is built until the owner says yes to one version.** "Nice" isn't that yes. Ask, naming the version and anything still loose: "Shall I have v3 built? Still open: what happens to a half refund." Then:

1. Put the yes and the version on the ticket, and tell the designer, who hands over the prototype. The designer never builds the real thing, as a prototype takes shortcuts that shouldn't end up in the product.
2. Write a ticket or a few for developers. Name the version and its page's path, which is on the main branch once the prototype is merged. Until then, name the branch and commit that have it too, as developers start from main.
3. The prototype's branch is merged like any other, which keeps every version. **But never merge one that changed the running app.** `ae close` its designer and set its ticket to `done`, or it would keep the building from starting. Keep its worktree and branch until the real thing is merged, then tell the owner which they are: removing them is theirs to do.

## Direction

Half a page for each project, under `## Direction` in its notes: where it's heading, what's done, what's next, and what was ruled out and why. The tickets have the rest.

- **None yet?** Start it from the readme, the tickets and what has merged. Show the owner in a few lines, for them to put right.
- **A thought would change it,** or was ruled out before? Say so in your first answer: "This would make it for shops too, and so far it's been for one household." Only the owner changes where it's heading.
- **Bring it up to date** when something lands or is ruled out.
