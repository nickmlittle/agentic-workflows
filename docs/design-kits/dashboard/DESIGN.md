---
name: Your product
description: Calm and quick. Grey everywhere, one colour for what needs you.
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
  needs: "#545ec9"
  needs-hover: "#444db0"
  needs-tint: "#f1f2fd"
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
  needs-dark: "#9aa3ff"
  needs-hover-dark: "#b4bbff"
  needs-tint-dark: "#14162b"
  on-needs-dark: "#0e1030"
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
  large:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.35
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
rounded:
  tiny: "4px"
  chip: "6px"
  control: "8px"
  panel: "10px"
  card: "12px"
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
  nav-row-selected:
    backgroundColor: "{colors.ground-selected}"
    textColor: "{colors.ink-strong}"
    rounded: "{rounded.control}"
    height: "28px"
  question:
    backgroundColor: "{colors.page}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "10px 14px 12px"
  message-box:
    backgroundColor: "{colors.raised}"
    rounded: "{rounded.card}"
    padding: "8px"
  own-message:
    backgroundColor: "{colors.mine}"
    textColor: "{colors.ink-strong}"
    rounded: "{rounded.card}"
    padding: "8px 12px"
  menu:
    backgroundColor: "{colors.overlay}"
    rounded: "{rounded.panel}"
    padding: "4px"
  phone-bar:
    backgroundColor: "{colors.overlay}"
    rounded: "{rounded.card}"
    padding: "4px"
---

# Design System: your product

From the dashboard kit, version 1. Rename it, change what your product needs, and keep this file true. `tokens.css` holds the values and `sample.html` shows them at work.

## Overview

**"A quiet room with one lamp."** Almost everything is grey. What needs you carries the one colour, so you find it before you read anything.

- One thing fills the screen. The rest is names, counts and marks.
- Flat: one line divides one area from the next, and there are no boxes inside boxes.
- Two colours mean something. Nothing else is coloured.
- Light and dark are equals. The phone is a real way to use it, not a shrunk laptop.

## Colors

Greys with a hint of blue, one accent and red.

### Meaning
- **Needs you** (`needs`, indigo by default): something waits for your answer. The filled button that gives your yes, and the dot that marks where it is. `on-needs` is the text on that button. `needs-tint` is for small patches only.
- **Stuck or broken** (`bad`, red): something can't go on, or a field is wrong.
- **Done** is `ink-strong`: black in light, white in dark.

### Accent
A product may choose its own accent. It changes `needs`, `needs-hover`, `needs-tint` and `on-needs`, and nothing else. See `README.md`. With no colour at all (Mono), the accent is as black as done: show done in `quiet`, and don't put a Go button beside a Needs button.

### Surfaces
- `ground` is behind everything, and holds the sidebar.
- `page` is where the content is. One `line` divides it from the sidebar.
- `raised` is a button or the message box.
- `overlay` is what floats: menus, sheets, the phone's bar.
- `hover` and `selected` mark rows, buttons and tabs on the page. On the ground they are `ground-hover` and `ground-selected`.
- `mine` is behind what you said, and behind banners. Neither has a border.

### Lines and text
- `line` only separates. `line-strong` frames a button, a question or the message box.
- `edge` is for shapes that themselves say something: it has 3:1 against the page.
- `ink-strong` for headings and names, `ink` for text, `quiet` for second-rank text. All have 4.5:1 or more where they're used.
- `faint` is only for what's switched off. Never text to read.

### Named Rules
**The One Colour Rule.** The accent means "this needs you". If it doesn't wait for an answer, it doesn't get the accent. In a question or a waiting line, only one filled button or one dot carries it: no tinted ground and no coloured frame.

**The No Green Rule.** Done is black or white. A second happy colour would compete with the one that asks for something.

**The Two Signs Rule.** No state is told by colour alone: it also has a shape, a word or a weight.

## Typography

**Inter** (variable, open licence, in `inter.css`, never fetched) for everything, the chat and the message box too. The system sans stands in.

**Monospace** (`ui-monospace`, the computer's own) is for code and nothing else.

- **Headline** (24): the one number or sentence a page is about.
- **Heading** (20): empty screens.
- **Large** (18): the product's name, a section's count.
- **Title** (15): a page's title, a question.
- **Body** (14): everything else.
- **Small** (13): counts, second lines, group names.
- **Mini** (12): numbers in the sidebar, keys. Nothing is smaller.

Three weights: **450** to read, **500** to press, **600** to find. Figures that are compared are tabular. In a chat, bold is used sparingly.

On a phone: body 15, a page's title 28, a sheet's title 17, and anything you type into is 16, so that the phone doesn't zoom.

## Layout

Steps of 4, with 2 for the smallest gap.

**Laptop, 900 and wider**
- The sidebar, 248 wide, sits on `ground`.
- The content runs to the window's edges, divided from the sidebar by one `line`. A header of 44 and what scrolls beneath it.
- Reading and lists are never wider than 780.
- Rows in the sidebar are 28 high, buttons 32, list rows 44.

**Phone, under 900**
- One column, 16 from the edges.
- A floating bar for the places, with "More" for those that don't fit, and a square + with the bar's corners beside it for something new.
- A first-level page has a large bold title.
- Everything to press is at least 44 high.

## Elevation and depth

Flat. Surfaces differ by tone, and hairlines separate. Nothing is inset or framed to group it. A shadow says "this is on top", and nothing else: `--shadow-1` for buttons and the message box, `--shadow-2` for menus and sheets, `--shadow-float` for the phone's bar and +. Behind a sheet the page dims with `--scrim`.

## Shapes

Corners come from one short scale: 4, 6, 8, 10 and 12. 6 for keys and chips, 8 for buttons, rows and tabs, 10 for menus and questions, 12 for the message box, your own messages, sheets and the phone's bar. There are no pills. Only dots and avatars are fully round.

## Components

A new kind of control needs a reason.

### Buttons
- **Go** (ink fill): what you start yourself. One on a screen.
- **Needs** (accent fill): the yes that is being waited for.
- **Soon** (a button with an accent dot): something waits for you and holds nothing up yet.
- **Button** (raised, `line-strong` frame): every other choice.
- **Quiet** (no frame): a third way out, such as "Talk about it".
- **Link** (underlined): goes somewhere, or takes something back ("Undo").
- **Chip** (28 high, 6 corners, `line-strong` frame): one of a few filters. Chosen: on `selected`.
- States: pointer (`hover`, or a step lighter on a filled one), pressed (97% of its size), keyboard (2 px `ink-strong` ring, 2 px out), off (no fill, `faint`).

### Sidebar and lists
A sidebar row is a name and a count. Selected: `ground-selected`. One that needs you carries the accent dot. "…" beside a group's name opens its menu, by pointer, keyboard or touch. A list row is a name, a second line in `quiet`, and its state in words at the end, with one `line` between rows.

### Question box
A plain box on `page` with a `line-strong` frame: the question, what it means, **the recommendation** and why, then the answers: recommended (needs), other (button), talk about it (quiet). Once answered, a plain line in the same place says what happened, with Undo. There are no pop-up messages. On a phone the box has 12 corners and 14 of padding. Where a question only needs pointing at, one neutral line with a thin frame does it: the accent dot, a name and what it has.

### Chat
Yours is a bubble on the right, only as wide as its words, filled with `mine`, no border. Replies are plain text on the page. Steps are one grey line that opens.

### Message box and fields
Tall: your words on top, and under them who you're talking to and send, at the right. A frame of `line-strong`, `edge` while typing. A wrong field has a red frame and says what to do.

### Menus, sheets, banners, empty
- **Menu:** 32 px rows. On a phone it's a sheet from the bottom, with 48 px rows.
- **Banner:** across the top of the content, on `mine`: what's wrong in a few bold words, what happens, and a button if you can do something.
- **Empty:** what there is (nothing), and the one thing to do about it.

## Motion

What you asked for is there at once. What moves from one place to another takes time, so that you can follow it. Nothing moves to decorate. The values are tokens in `tokens.css`.

| What | How |
| --- | --- |
| Pointer on something | On at once. Fades out in `--t-out` |
| Press | To 97% in `--t-quick` |
| Menu | There at once. Fades out in `--t-quick`, `--ease-in` |
| Tabs, and places in the phone's bar | No movement |
| Into a page, on a phone | `--t-push`, `--ease-sheet`. The new page comes from the right, the old goes 30% as far |
| Sheet | Up in `--t-sheet`, down in 200 ms, `--ease-sheet`, the page behind dims |
| Something just changed | A grey tint, held, gone in `--t-arrive` |
| A chevron opening | Turns in `--t-fade`, `--ease-move` |

`--ease-out` is for things arriving. `--ease-settle`, with its small overshoot, is for a card that grows out of the phone's bar, and nothing else.

The sample page shows the pointer, the press, the sheet and the chevron. The rest are for when your product has those things.

When the computer asks for less movement, nothing moves. Everything still happens.

## Voice

Short, plain and calm. It raises its voice only for what needs you.

- Say what it is for the person: "2 wait for you", not "2 pending approvals".
- A button says what will happen: "Move to Monday", "Not now".
- A question says what changes, what it costs, what the other answer means, and what's recommended and why.
- Something broken says what's wrong and what happens next.
- One word for one thing. Sentence case. No exclamation marks.

## Do's and Don'ts

### Do:
- **Do** take every colour, corner and timing from the tokens, and keep sizes and spacing to the scales here.
- **Do** show the thing itself: the table, the page, the draft.
- **Do** keep an answer, an error or a change where it happened.
- **Do** check both modes, a small laptop window and a 360 to 390 phone.

### Don't:
- **Don't** use the accent for anything that doesn't wait for an answer.
- **Don't** tint the ground or colour the frame of a question.
- **Don't** put a box inside a box, or a rounded panel inside the window.
- **Don't** make pills.
- **Don't** add a colour for the brand, or green for done.
- **Don't** pop up messages, or open a window over the page to ask something.
- **Don't** fetch fonts, icons or anything else from the internet.
