---
name: ae
description: Calm and quick. A lot is spinning around you, and you are in control of it.
colors:
  ground: "#eeeff1"
  ground-hover: "#e6e7ea"
  ground-selected: "#dfe0e4"
  page: "#fbfbfc"
  raised: "#ffffff"
  overlay: "#ffffff"
  hover: "#f0f0f3"
  selected: "#e6e6ea"
  mine: "#ececef"
  line: "#e6e6ea"
  line-strong: "#d4d4da"
  edge: "#85858f"
  ink-strong: "#111114"
  ink: "#2c2c31"
  quiet: "#5c5c66"
  faint: "#9c9ca4"
  needs: "#a84a00"
  needs-hover: "#8a3c00"
  needs-tint: "#fff5ea"
  on-needs: "#ffffff"
  bad: "#b00028"
  ground-dark: "#09090b"
  ground-hover-dark: "#141418"
  ground-selected-dark: "#202026"
  page-dark: "#101013"
  raised-dark: "#17171b"
  overlay-dark: "#1e1e23"
  hover-dark: "#1c1c21"
  selected-dark: "#27272d"
  mine-dark: "#222228"
  line-dark: "#232329"
  line-strong-dark: "#34343c"
  edge-dark: "#73737e"
  ink-strong-dark: "#f7f7f9"
  ink-dark: "#e1e1e6"
  quiet-dark: "#9b9ba5"
  faint-dark: "#66666f"
  needs-dark: "#ffb84d"
  needs-hover-dark: "#ffc870"
  needs-tint-dark: "#211806"
  on-needs-dark: "#2a1a00"
  bad-dark: "#ff9c8c"
typography:
  headline:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.022em"
  heading:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.018em"
  large:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 450
    lineHeight: 1.43
  small:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 450
    lineHeight: 1.4
  mini:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.4
    fontFeature: "tnum"
  talk:
    fontFamily: "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, 'Cascadia Mono', Consolas, monospace"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.57
rounded:
  part: "3px"
  chip: "5px"
  control: "8px"
  panel: "12px"
  card: "16px"
  pill: "999px"
spacing:
  hair: "2px"
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "24px"
  3xl: "32px"
components:
  button:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.ink-strong}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "32px"
  button-go:
    backgroundColor: "{colors.ink-strong}"
    textColor: "{colors.page}"
    rounded: "{rounded.control}"
  button-needs:
    backgroundColor: "{colors.needs}"
    textColor: "{colors.on-needs}"
    rounded: "{rounded.control}"
  button-needs-hover:
    backgroundColor: "{colors.needs-hover}"
  list-row:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "28px"
    padding: "0 8px"
  list-row-selected:
    backgroundColor: "{colors.ground-selected}"
    textColor: "{colors.ink-strong}"
  content-panel:
    backgroundColor: "{colors.page}"
    rounded: "{rounded.panel}"
  ticket-block:
    backgroundColor: "{colors.raised}"
    rounded: "{rounded.control}"
    padding: "8px 10px"
  question:
    backgroundColor: "{colors.needs-tint}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "10px 14px 12px"
  message-box:
    backgroundColor: "{colors.raised}"
    rounded: "{rounded.panel}"
    padding: "6px 6px 6px 12px"
  tab-selected:
    backgroundColor: "{colors.selected}"
    textColor: "{colors.ink-strong}"
    rounded: "{rounded.pill}"
    height: "28px"
  menu:
    backgroundColor: "{colors.overlay}"
    rounded: "{rounded.panel}"
    padding: "4px"
  phone-bar:
    backgroundColor: "{colors.overlay}"
    rounded: "{rounded.pill}"
    padding: "4px"
---

# Design System: ae

**Proposed, version 1 (ticket 269). Not agreed yet.** This is the look of the new app, the one in `docs/drawings/255-directions/`. Today's page doesn't follow it. To see and try it all, open `docs/drawings/269-guidelines/index.html`.

## Overview

**Creative North Star: "A quiet room with one lamp."** Much goes on at once, and almost all of it is grey. What needs you is lit, so you find it before you read anything.

The craft takes after Linear's app, on a laptop and a phone: cool greys with hardly any colour, one clear sans, soft lines, a content panel set into a darker surround, and movement that is quick and doesn't ask to be watched. It takes the feel, not the brand. No mark, name or picture of theirs belongs in ae.

What is ae's own is how work is shown: one block for each ticket, six parts for each ticket's six steps, and a question that says what changes and what is recommended.

**Key characteristics:**
- Shows the work, and doesn't report on it.
- One thing fills the screen. The rest is names, counts and marks.
- Two colours mean something. Nothing else is coloured.
- Light and dark are equals. The phone is a real way to use it, not a shrunk laptop.

## Colors

Greys with a hint of blue, and amber and red.

### Meaning
- **Needs you** (`needs`, amber): a question, a plan or a draft that waits for your answer, the button that gives your yes to it, the headline that counts them, the mark in the list, the dot on the phone's bar. `needs-tint` is the ground of a question. `on-needs` is the text on an amber button.
- **Stuck or broken** (`bad`, red): a ticket that can't go on, Claude out of reach, a field that's wrong.
- **Done** is `ink-strong`: black in light, white in dark. Done since you left is `ink-strong`, done before that is `edge`.

### Surfaces
- `ground` is behind everything, and holds the list on the left.
- `page` is the content panel.
- `raised` is a card, a button or a box on the page.
- `overlay` is what floats: menus, sheets, the phone's bar.
- `hover` and `selected` mark rows, buttons and tabs on the page. On the ground they are `ground-hover` and `ground-selected`.
- `mine` is behind what you said, and behind banners.

### Lines and text
- `line` only separates. `line-strong` frames a button or a card.
- `edge` is for shapes that themselves say something (progress, the backlog's map): it has 3:1 against the page.
- `ink-strong` for headings and names, `ink` for text, `quiet` for second-rank text. All have 4.5:1 or more where they're used.
- `faint` is only for what's switched off. Never text to read.

### Named Rules
**The Amber Rule.** Amber means "this needs you". If it doesn't wait for the owner's answer, it isn't amber.

**The No Green Rule.** Done is black or white. A second happy colour would compete with the one that asks for something.

**The Two Signs Rule.** No state is told by colour alone: it also has a shape, a word or a weight.

## Typography

**Inter** (variable, open licence, shipped with the app, never fetched) for everything you press and scan. The system sans stands in.

**The talk** with a lead or a builder, and the box you type it in, stay in the computer's terminal font. It reads well there, and it sets the talk apart from the app around it.

### Hierarchy
- **Headline** (24): Now's "2 wait for you".
- **Heading** (20): New, and empty screens.
- **Large** (18): a stream's count, "Build, 8 of 14".
- **Title** (15): names of streams and tickets, a question.
- **Body** (14): everything else.
- **Small** (13): counts, second lines, project names.
- **Mini** (12): numbers in the list, keys. Nothing is smaller.

Three weights: **450** to read, **500** to press, **600** to find. Figures that are compared are tabular.

On a phone: body 15, headline 28, a page's title 17, and anything you type into is 16, so that the phone doesn't zoom.

## Layout

Steps of 4, with 2 between the blocks of a progress bar. Ticket blocks are 8 apart.

**Laptop, 900 and wider**
- The list, 248 wide (220 under 1200), sits on `ground`.
- The content is one panel, inset 8 from the window, with a hairline and round corners. A header of 44 and what scrolls beneath it.
- Now: a project's name, then the stream with its blocks, up to three tickets in flight side by side, and what's lined up. A question runs the whole width under its row.
- A stream: the talk, and the plan 372 wide beside it (300 under 1200). Talk and box never wider than 780.
- A builder: the six steps across the top, the talk, and the page it's making as the larger half.
- Backlog: the map, the rows beneath, and a narrow talk that can be closed.
- Rows in the list are 28 high, buttons 32.

**Phone, under 900**
- One column, 16 from the edges, without the inset panel.
- A floating bar for the places (Now, Chats, Backlog, More), and a round + beside it for something new. It goes away inside a chat, where the message box has the bottom.
- A page has a round back button and a round "more". A first-level page has a large bold title.
- A stream has two tabs, Talk and Plan. An open question also stands above the message box.
- Ticket blocks are one line each, with the six parts as a thin strip.
- The backlog's rows are the map: a dot for each stream.
- Everything to press is at least 44 high.

## Elevation & Depth

Flat. Surfaces differ by tone, and hairlines separate. A shadow says "this is on top", and nothing else.

### Shadow Vocabulary
- **1** `0 1px 2px rgba(16,16,24,.05)`: the content panel, cards, buttons.
- **2** `0 8px 28px rgba(16,16,24,.14), 0 0 0 1px rgba(16,16,24,.08)`: menus and sheets.
- **float** `0 6px 22px rgba(16,16,24,.12)`: the phone's bar and +.

In the code these are `--shadow-1`, `--shadow-2`, `--shadow-float` and `--scrim`.

In dark: `0 1px 2px rgba(0,0,0,.4)`, `0 12px 32px rgba(0,0,0,.6), 0 0 0 1px rgba(255,255,255,.09)` and `0 8px 24px rgba(0,0,0,.55)`. Behind a sheet the page dims: `rgba(12,12,16,.28)` in light, `rgba(0,0,0,.55)` in dark.

## Shapes

Round, and rounder the larger it is: 3 for the parts of a block, 5 for keys, 8 for buttons, rows and ticket blocks, 12 for the panel, questions and menus, 16 for a phone's cards and sheets, 28 for the card that the phone's bar grows into. Tabs, chips, the phone's bar and the map's bubbles are fully round.

## Components

A new kind of control needs a reason. These cover Now, the chats and the backlog.

### Buttons
- **Go** (ink fill): what you start yourself, such as "Start chat", or "Keep". One on a screen.
- **Needs** (amber fill): the yes that ae is waiting for: the recommended answer to a question, agreeing a plan that's ready ("Agree and start 5 tickets"), sending a draft. While a plan still has a question open, its start is a plain button.
- **Soon** (amber frame): on the backlog, something waits for you and holds nothing up yet ("Answer a question", "Look at the design").
- **Button** (raised, `line-strong` frame): every other choice.
- **Quiet** (no frame): a third way out, such as "Talk about it".
- **Link** (underlined): goes somewhere, or takes something back ("Undo").
- States: pointer (`hover`, or a step lighter on a filled one), pressed (97% of its size), keyboard (2 px `ink-strong` ring, 2 px out), off (no fill, `faint`).

### Marks
12 px, one shape for each state, with its word for a screen reader: working (a turning arc), needs you (amber dot), something new (small ink dot), stuck (red !), done (tick), not started (ring), stopped (two bars).

### List row
A mark, a name, a count. Selected: `ground-selected`. A stream that needs you is 600 with an amber dot. A project's name has "Backlog" beside it. Chats that belong to no project are under "Quick chats". "Finished" and "Stop all work" stay at the bottom.

### Progress
- **A stream:** one block for each ticket. `edge` done earlier, `ink-strong` done since you left, half for being built, red stuck, outline to come, dashed held off.
- **A ticket:** six parts for Build, First review, Fix, Second review, Final fixes, Merge. Full, half for where it is, empty. In a builder's chat each part has its name.

### Ticket block
Name, six parts, the step in words. Frame `line-strong`. Stuck: red frame, red !, what's wrong and when it tries again. Claude away, or paused by you: grey parts, "Waits in Fix" or "Paused in Fix". A ticket that was stuck already keeps saying why: "Bank busy, waits in Build".

### Question
Amber frame on `needs-tint`: the question, what it means, **the recommendation** and why, then the answers: recommended (needs), other (button), talk about it (quiet). Once answered, a plain line in the same place says what happened, with Undo. There are no pop-up messages.

### A plan or a draft that waits
One amber line on Now: the amber dot, the stream's name, what it has ("has a plan", "has a draft"). The whole line opens it.

### Counts that open
"8 of 14", "3 lined up", "done since you left" and "Finished" carry a small chevron, and open their list in place.

### Decided without you
One decision at a time: what was decided in the heading, what it changed, then Keep (go), Undo and Talk about it, with a picture of the page beside it on a laptop.

### Backlog row
A chevron, the stream, how far it is and what it comes after, its number of tickets, and a soon or needs button when it waits for you. It opens in place to its tickets.

### Talk
Yours on `mine`, full width. The lead's plain, with the first words strong. Steps are one grey line that opens. "Since you left" is a ruled line. Working: the turning mark and a word.

### Message box and fields
Who you're talking to, what you type, send. A frame of `line-strong`, `edge` while typing. When Claude is away the box says the words are kept, and send is off. A wrong field has a red frame and says what to do.

### Tabs, menus, sheets, banners, empty
- **Tabs:** pills. The chosen one is on `selected`.
- **Menu:** 32 px rows with an icon. On a phone it's a sheet from the bottom, with 48 px rows.
- **Banner:** across the top of the content, on `mine`: what's wrong in a few bold words, what happens, and a button if you can do something. Claude out of reach, Claude's limit reached, all work stopped.
- **Empty:** what there is (nothing), and the one thing to do about it.

### Bubble
A stream on the backlog's map, all one height. It fills as it's built. Ink frame: being built. Dashed: later. Grey fill: done. Amber frame: it has a question. Solid amber: only you are holding it up. A line means "comes after".

### Icons
16 px grid, 1.5 stroke, round ends, `currentColor`. 22 on the phone's bar.

## Motion

What you asked for is there at once. What moves from one place to another takes time, so that you can follow it. Nothing moves to decorate.

| What | How |
| --- | --- |
| Pointer on something | On at once. Fades out in 150 ms |
| Press | To 97% in 100 ms |
| Menu | There at once. Fades out in 100 ms, ease-in |
| Tabs, and places in the phone's bar | No movement |
| Into a page, on a phone | 380 ms. The new page comes from the right, the old goes 30% as far |
| Sheet | Up in 300 ms, down in 200 ms, the page behind dims |
| The phone's bar into "More" | The bar squashes (70 ms), a card grows upward about 5% too far and settles (330 ms), rows fade in from the top, 45 ms apart |
| Something just changed | A grey tint, held, gone in 1.6 s |
| A step is finished | The part fills in 250 ms |
| Working | The mark turns once in 1.6 s |
| A chevron opening | Turns in 180 ms |
| The page dimming | 250 ms |

### Motion tokens

| Token | Value |
| --- | --- |
| `--t-quick` | 100 ms |
| `--t-out` | 150 ms |
| `--t-fade` | 180 ms |
| `--t-regular` | 250 ms |
| `--t-sheet` | 300 ms |
| `--t-push` | 380 ms |
| `--t-arrive` | 1600 ms |
| `--ease-sheet` | `cubic-bezier(.32,.72,0,1)` |
| `--ease-out` | `cubic-bezier(.16,1,.3,1)` |
| `--ease-in` | `cubic-bezier(.4,0,1,1)` |
| `--ease-move` | `cubic-bezier(.45,0,.55,1)` |
| `--ease-settle` | `cubic-bezier(.34,1.25,.64,1)` |

Curves: going into a page and sheets `cubic-bezier(.32,.72,0,1)`; things arriving `cubic-bezier(.16,1,.3,1)`; leaving `cubic-bezier(.4,0,1,1)`; a change of place `cubic-bezier(.45,0,.55,1)`; the one with the small overshoot `cubic-bezier(.34,1.25,.64,1)`, used nowhere but the phone's More.

When the computer asks for less movement, nothing moves. Everything still happens.

## Voice

Short, plain and calm. It raises its voice only for what needs you.

- Say what it is for the person: "2 wait for you", not "2 pending approvals".
- A button says what will happen: "Agree and start 5 tickets", "Not now".
- A question says what changes, what it costs, what the other answer means, and what's recommended and why.
- Something broken says what's wrong and what happens next: "Bank busy, retries 14:30".
- One word for one thing: **Stop all work** and **Continue all work**; **Pause** and **Continue** for a stream; **Waits** when ae can't go on, **Paused** only when you paused it.
- The same few words everywhere: lead, builder, stream, ticket, plan, backlog, lined up, held off, done since you left, decided without you.
- Sentence case. No exclamation marks. "ae" is always small letters.

## Do's and Don'ts

### Do:
- **Do** take every colour, size and timing from the tokens.
- **Do** show the thing itself: the page being made, the table, the draft.
- **Do** keep an answer, an error or a change where it happened.
- **Do** check both modes, 1366 x 650 and a 360 to 390 phone.

### Don't:
- **Don't** use amber for anything that doesn't wait for you.
- **Don't** add a colour for the brand, or green for done.
- **Don't** pop up messages, or open a window over the page to ask something.
- **Don't** add modes or switches for how much ae may do by itself.
- **Don't** let routine work be as loud as a question or a fault.
- **Don't** fetch fonts, icons or anything else from the internet.
- **Don't** use Linear's mark, name or screens in the app or in this repository.
