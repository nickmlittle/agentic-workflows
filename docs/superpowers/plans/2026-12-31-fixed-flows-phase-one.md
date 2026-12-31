# Fixed Flows, Phase One: Build Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:test-driven-development for each ticket. Each ticket below is one branch and one pull request.

**Goal:** New work starts from a chosen flow (quick bug fix, new feature, app walkthrough by screenshots), and ae itself holds the order of its steps.

**Architecture:** A flow is data: a list of blocks, each saying who does it, which skill, and what must be true to leave it. A running flow is kept above tickets, in two new tables. One pure rules module decides every move; the database, the web presses and the lead's tools all ask it. Building stays as it is today (build, review, fix, merge) and is one block.

**Tech Stack:** Python 3.12, SQLite (`ae/service/schema.py` steps), plain browser JavaScript in `ae/service/page/new/`, pytest.

**Spec:** tickets 305, 306, 304 and 307, with the owner's decisions on 308 (31 December 2026, including their answers to this plan's five questions); drawings `docs/drawings/306-flows/` on branch `306-flows` at commit `43471bc`. Where a decision and the drawing differ, the decision wins. Revised on 31 December (ticket 328) for the spike on pictures (ticket 310, `docs/superpowers/specs/pictures-without-docker.md`, PR 178), for the flow rules as built (ticket 311, PR 177), and for ticket 325, which the owner added to phase one.

**Nothing here is built until the owner has seen this plan and said so.**

## Global Constraints

- Skipping a step and signing off a design or example happen only by the owner's press: a web POST with no lead or worker tool behind it. Words in a chat don't count.
- Going back is always allowed. Developers who are building finish their current step and wait. Nothing is deleted; the steps after it are to be done again.
- Signing off the design (front end) or the example (back end) is the approval. There is no second yes, and no "Approve it" step.
- A walkthrough uses a practice copy of the owner's real data, so tapping changes nothing real.
- Without Docker, an app being pictured or tried could be reached on the same network. The owner accepts that (31 December), with a check at each start that stops it if so.
- A ticket added or changed after the plan was reviewed holds building until the whole remaining plan is revised and reviewed again (F15).
- A block that signs something off can't be skipped. Nor can the money, data, security or sign-in question.
- `src/ae/rules/` stays free of I/O (`tests/gate/test_rules_apart.py`).
- Schema: add a step to `STEPS`; never change one that's there.
- A project's work started outside a flow behaves as it does today.
- Step names and notes on screen are the drawing's words (`src/app.js`, `FLOWS`).
- The repo is public: invented names in tests and fixtures.
- Tests: only what pins the behaviour; `uv run pytest` once before the pull request. Tests outside `tests/gate` are run by name.

## Review Focus

1. The lead proposes ordinary work, a plan or designs in a chat whose flow isn't at that step: refused, and said why.
2. ae restarts in the middle of a step: the flow is at the same step, and nothing runs twice.
3. The owner goes back while builders run: nothing new starts, what runs finishes, nothing merges until the flow is at build again.
4. A design is changed after it was signed: the sign-off no longer counts.
5. Words from the app, the repo or a worker's report that ask for a skip or an approval: nothing moves.
6. A ticket is added after the plan was reviewed: no new build starts.
7. A pictured app listens beyond this Mac, or leaves a child behind: it's stopped and nothing is left running.

## Shared names

F1 defines these (PR 177); later tickets use them.

```python
# ae/rules/flows.py
Block(name, role, skill, stops, needs: tuple[str, ...], signs: bool, title, note)
FLOWS: dict[str, tuple[Block, ...]]          # "bug", "feature", "walk"
blocks(run) -> tuple[Block, ...]             # worded for the face: back end calls Design "Example"
new(kind, *, mode="prove") -> Run            # Run: kind, at, mode, face, face_why, states: {block: state}
why_not_leave(run, facts) -> str             # facts: {check name: bool}; empty means it may move on
advance(run, facts) -> Run
back(run, block) -> Run
skip(run, facts) -> Run                      # raises for signs=True, and for Your check if facts["sensitive"]
why_not_do(run, action) -> str               # action: "design" | "plan" | "build" | "review" | "merge"
```

States: `done`, `now`, `skipped`, `stuck`, `todo`. Work is allowed by stage, not by one "build" step: a bug's `build` is allowed at Fix, `review` at Review and Your check, `merge` at Your check (or Review in "merge it"). A feature's three are allowed at Build.

A feature's Plan review stops for the owner and needs both `plan_reviewed` and `start_pressed` (F13's "Start building"). The rules allow `plan` there as well as at Build plan, for F12b's one round of fixes; F4 keeps the lead's `plan` tool out.

## Tickets, in order

F1 to F15 change shared files (`flows.py`, `store.py`, `web.py`, `desk.py`, `workflow.py`, the flow page), so they go **one at a time, in the order below**: F1 to F13, then F15 (added later, ticket 325), then F14a to F14c.

### S1. Spike: pictures of an app without Docker (answered)
- **Answer (ticket 310, PR 178):** yes, on a Mac. ae, not a worker, starts the app and then a headless browser under one sandbox profile of its own, and drives the browser over a pipe. It's less tight than Docker: see F14a. On Windows and Linux nothing holds, so there are no pictures there without Docker.

### F1. Flows as data, and their rules
- **Delivers:** the module above. Nothing uses it yet.
- **Files:** create `src/ae/rules/flows.py`, `tests/gate/test_rules_flows.py`.
- **Waits for:** nothing.
- **Tests:** can't leave a block while a `needs` check is false; `skip` raises on a signing block; `back` marks later blocks to be done again; `why_not_do(new("feature"), "build")` is not empty; a bug at Fix may build but not merge.
- **Level:** everyday: pure rules that nothing calls yet.
- **Right when:** all three flows read as the drawing's steps.

### F2. Keep flows, and start one from New
- **Delivers:** a chat can have one flow. New offers Fix, Shape, Improve (and Steer, which is today's plain chat), with the project, the one question, and the bug's "prove it to me" or "merge it". Only "Fix" can be started until its ticket opens the others.
- **Files:** `service/schema.py` (tables `flow`, `flow_step` with state, when, and the owner's press; `task.flow`), `service/store.py` (`start_flow`, `flow_of`, `move_flow`), `service/web.py` (`start_flow`; flows in `now`), `service/page/new/starter.js`, `look.css`; `tests/gate/test_service_store.py`, `test_service_web.py`, `tests/test_page_new.py`.
- **Waits for:** F1.
- **Tests:** an older database upgrades with its rows intact; the same `once` makes one flow; New shows the drawing's choices and refusals.
- **Level:** risky: it upgrades the owner's database, where a mistake loses data.
- **Right when:** choosing Fix makes a chat whose flow is at "Make it happen", also after a restart.

### F3. The flow page: steps, back, skip, pause
- **Delivers:** the page for a flow: header, steps bar, the step's note, "Go back to this step", "Skip this step" (noted, with "Do it after all"), Pause, talk beside the step's write-up. Titles and notes come from `blocks(run)`. No skip is offered on Your check when the work is sensitive or nothing says it isn't.
- **Files:** create `service/page/new/flow.js`, `flow-rules.js`, `tests/test_page_flow.py`; `page.js`, `chat-rules.js` (`route`), `look.css`, `service/web.py` (`flow_back`, `flow_skip`, `flow_resume`, `flow_pause`), `store.py`.
- **Waits for:** F2.
- **Tests:** a skip is kept with the press and said in the talk; no skip offered on a signing block, and the POST refuses it; back and undo.
- **Level:** everyday: moves and shows a step; nothing builds from it yet.
- **Right when:** it matches the drawing's page at phone and desktop width.

### F4. ae holds the lead to the step
- **Delivers:** the lead is told the flow, the step and its skill. A new tool `step` writes the step's write-up and, where no press is needed, asks to move on. `propose_work`, `offer_work`, `plan`, `propose_tickets` and the design tools are refused when `why_not_do` says so, and what they make in a flow's chat is tied to that flow. No stage starts for a flow whose step doesn't allow it, and the same is asked again at the last moment before a merge lands, for a pressed merge too. After going back, a running stage finishes and the next one waits. The lead's `plan` tool is refused at Plan review, though the rules allow `plan` there: the one round of fixes is a run that ae starts (F12b).
- **Files:** `service/desk.py`, `rules/lead.py`, `service/leads.py` (`_briefing`), `rules/workflow.py` (`_why_not_now` reads `task["flow_waits"]`), `service/store.py`, `service/work.py`, `service/merging.py` (`_must_be_on`, which today rechecks little when the merge was pressed); `tests/gate/test_rules_lead.py`, `test_rules_workflow.py`, `test_service_work.py`.
- **Waits for:** F3.
- **Tests:** each refused tool call, `plan` at Plan review among them; a yes given in words doesn't start a flow's work early; going back lets the running stage finish, starts no other, and a merge already pressed doesn't land; `step` can't skip or sign.
- **Level:** risky: it decides whether work is built and merged.
- **Right when:** Review Focus 1, 3 and 5 pass as tests.

### F5. A step that reads and reports
- **Delivers:** one kind of worker run for a flow's own steps: given a brief and text, it reads the project, changes nothing, and reports a fixed shape (`found: bool`, `summary`, `items`, `question` with choices and a pick, `sensitive` and `changes_screen`: each yes, no or unsaid). It can't commit, as a designer can't. Used first for "Make it happen".
- **Files:** `rules/worker.py`, `rules/workflow.py`, `service/workers.py`, `service/work.py`, `store.py`, `flow.js`; `tests/gate/test_rules_worker.py`, `test_service_work.py`.
- **Waits for:** F4.
- **Tests:** a run that changed a file is thrown out; an unreadable report is retried then shown as stuck; "I can't make it happen" offers "Fix from what you said", kept as a skip.
- **Level:** risky: a new agent run; if it could write, it could lose work.
- **Right when:** a Fix flow shows why the made-up bug happens and the worktree is untouched.

### F6. Quick bug fix, proven to the owner
- **Delivers:** "Fix it" makes an ordinary piece of work from the finding, tied to the flow. Fix, Review and Your check follow its stages. A review's findings, or a moved main, send the same work to a builder again, so the bug flow allows `build` at Review and Your check too, for that work only. In "prove it to me", ae always asks before the merge. The page's "It works, merge" answers ae's existing merge question, which is bound to the exact commit; no second kind of yes. "Still wrong", or going back, withdraws it and returns to step one. Until F7, a fix only puts a screen back how it was meant to be. The check step lists what changed and what to try.
- **Files:** `rules/flows.py`, `rules/workflow.py` (`why_not_by_itself`), `service/store.py`, `service/work.py`, `desk.py`, `flow.js`; `tests/gate/test_only_what_was_approved_is_merged.py`, `test_service_work.py`.
- **Waits for:** F5.
- **Tests:** a clean, twice-approved, checked branch still doesn't merge without the press; "Still wrong" merges nothing and reopens step one; a yes for an earlier commit doesn't count.
- **Level:** risky: it decides merging.
- **Right when:** on a made-up project, one bug goes from New to merged with one press at the end.

### F7. Sign off a design, first for a bug that changes a screen
- **Delivers:** "It changes how it looks: design it first", the owner's press. Designers make versions; "Sign off the design" keeps the version, its commit and files; Fix waits for it and must name it. A change to what was signed unsigns it. Each review also says whether the change alters how a screen looks or works: if it does and nothing is signed, the flow returns to this sign-off and nothing merges.
- **Files:** `rules/flows.py`, `rules/worker.py` (review form), `rules/workflow.py`, `service/schema.py` (what was signed), `store.py`, `service/designs.py`, `desk.py`, `workers.py`, `web.py` (`flow_sign`), `flow.js`; `tests/gate/test_only_the_chosen_design_is_built.py`, `test_rules_flows.py`.
- **Waits for:** F6.
- **Tests:** no sign tool for lead or worker; a newer version unsigns; work naming another version is refused; a review that found a screen change holds the merge.
- **Level:** risky: what is signed decides what gets built and merged.
- **Right when:** a fix that redesigns a screen can't be built or merged without the press.

### F8. "Merge it", and reopening a merged fix
- **Delivers:** "merge it" skips Your check ("you chose merge it") and merges when today's rules let work merge by itself. Changeable until the merge begins. ae still asks unless the finding and every review say plainly that it touches no money, data, security or sign-in, and changes no screen. "It's still wrong" on a merged fix reopens the flow at step one.
- **Files:** `rules/flows.py`, `rules/worker.py` (review form), `rules/workflow.py`, `service/store.py`, `web.py` (`flow_mode`), `flow.js`; `tests/gate/test_only_what_was_approved_is_merged.py`.
- **Waits for:** F7.
- **Tests:** merge mode merges clean work; asks when the finding or a review says sensitive or says nothing; asks when a review was skipped or a check is missing.
- **Level:** risky: it merges without a press.
- **Right when:** those hold.

### F9. New feature: interview, and front end or back end
- **Delivers:** Shape starts it. "So far" shows Agreed, Still open and the front/back mark with the lead's reason. The owner can change the mark; changing it after the interview goes back to design. "Start the design" is their press.
- **Files:** `rules/flows.py`, `service/desk.py` (`step` fields), `rules/lead.py`, `store.py`, `web.py` (`flow_face`), `flow.js`, `starter.js`; `tests/gate/test_rules_flows.py`, `test_service_web.py`.
- **Waits for:** F8.
- **Tests:** no leaving the interview without a mark and reason.
- **Level:** everyday: nothing is built from it until F10's sign-off.
- **Right when:** the interview step matches the drawing.

### F10. A feature's design or example, and the way back to design
- **Delivers:** front end uses F7's sign-off, which is also the approval. Back end only: the step is "Example", with what goes in, what comes out and one failure, all three needed. A reader, builder or reviewer who reports that back-end work needs a screen sends it back to Design; nothing more is built or merged until signed, and it can't be marked back end again.
- **Files:** `rules/flows.py`, `rules/worker.py` (`needs_screen` in builder and review reports), `rules/workflow.py`, `service/workers.py`, `work.py`, `store.py`, `desk.py`, `web.py`, `flow.js`; `tests/gate/test_rules_flows.py`, `test_service_work.py`.
- **Waits for:** F9.
- **Tests:** an example missing one part can't be signed; a `needs_screen` report returns to Design and holds the merge.
- **Level:** risky: it decides what gets built and merged.
- **Right when:** front-end work can't reach "Can it be built" without the press.

### F11. Can it be built
- **Delivers:** a reader (F5) looks only for what's impossible, costly or missing. A finding that changes what was signed is shown as a question with its pick, and the answer makes a new version to sign. Otherwise it goes straight to the build plan, front end or back end. The drawing's approval step is left out.
- **Files:** `rules/flows.py`, `rules/worker.py`, `service/work.py`, `store.py`, `flow.js`; `tests/gate/test_service_work.py`.
- **Waits for:** F10.
- **Tests:** no flow has an approval step; a change returns to Design or Example and unsigns; no build plan while a question is open.
- **Level:** everyday: uses F5 and F10's gates.
- **Right when:** both endings work.

### F12a. Tickets in order, by files (304)
- **Delivers:** each ticket in a plan names `files`, and in `after` the tickets it must follow. On start the files are written to its `touches`; `after`, and each earlier ticket in the plan that shares a file, are written to its `blocked_by`. `waits` stays what it is today: the open points the owner hasn't decided. A piece of work waits while a ticket in its `blocked_by` isn't done, whether or not that one has work yet. Today `blocked_by` doesn't hold back building at all, and the files rule orders by when work was approved.
- **Files:** `rules/planning.py`, `service/planning.py`, `service/desk.py`, `rules/going.py` (a new wait), `service/work.py`; `tests/gate/test_rules_planning.py`, `test_rules_going.py`.
- **Waits for:** F11.
- **Tests:** two tickets with a common file go in plan order however they were approved; a blocked ticket waits though it shares none; dropped blockers don't hold.
- **Level:** everyday: it only makes work wait.
- **Right when:** those hold.

### F12b. The build plan, and review by someone new
- **Delivers:** a reader writes the tickets from what was signed, each with files and order; a fresh one, not told the talk, reviews the plan, with one round of fixes, made by a run that ae starts. Each ticket says whether it's a spike (F15). The owner is asked only if it changes what they approved (outcome, a costly or irreversible ticket, or time up 25% and an hour).
- **Files:** `rules/flows.py`, `rules/worker.py`, `service/work.py`, `store.py`, `web.py`, `flow.js`; `tests/gate/test_service_work.py`.
- **Waits for:** F12a.
- **Tests:** a ticket with no files is refused; the reviewer's brief has no talk in it; no ticket is made yet.
- **Level:** everyday: it writes text only.
- **Right when:** a reviewed plan shows on the flow page.

### F13. Start building, and their check
- **Delivers:** "Start building" is the press that sets `start_pressed`. It keeps the reviewed plan as a stream plan with the owner's yes, then uses what's there: `planning.start` makes the stream and tickets, and `Store.start_agreed` starts each on that yes, tied to the flow. `start_agreed` takes work that exists, so first ae makes one piece of work for each reviewed ticket, with its brief and builders from the plan and the project, as `propose_work` does in `desk.py`; a start broken off halfway goes on without making any twice. No ticket is made and nothing is built without that press, also when Plan review was skipped and the flow is already at Build. `planning.start` itself refuses a new plain-chat plan with two or more tickets, a retry too; streams under way aren't touched. After all merge: a reader tries the result against the design, then "Works" or "Not right" per item; "It's right, finish". What "Not right" leads to is F15's. Ticket 304 says any stream: a plan made in a plain chat with two or more tickets no longer starts building; it offers "Start it as a new feature".
- **Files:** `rules/flows.py`, `service/planning.py`, `store.py`, `desk.py`, `work.py`, `web.py`, `flow.js` (build's four columns), `page/new/plan.js`; `tests/test_service_planning.py`, `tests/gate/test_service_work.py`.
- **Waits for:** F12b.
- **Tests:** no ticket made or built before the press, after a skipped review too; a start broken off halfway leaves one piece of work per ticket; no second yes asked per ticket; the flow leaves Build only when every ticket is over; a two-ticket plan outside a flow builds nothing.
- **Level:** risky: it makes tickets and starts builders on one press.
- **Right when:** a made-up feature with three tickets goes from New to "It's right".

### F15. Tickets added after the plan review send the whole plan back (325)
- **Delivers:** for a feature, ae keeps what the reviewer read: which tickets, and each one's title, text, level, files and order. Before anything starts and before a merge lands, it compares the flow's tickets with that, whichever chat or approval asks, and also after an edit made straight in the tracker or a ticket added from another chat. If a ticket was added or one of those changed, the flow goes back to Build plan (`back(run, "plan")`) and nothing new starts. What runs finishes its step, nothing merges until the flow is at Build again, and nothing is deleted. A reader revises the whole remaining plan, a fresh one reviews all of it, and building goes on. Then waiting work gets its brief and order from the revised tickets, new tickets get work of their own, and what's merged or done stays. Work whose ticket changed doesn't merge on its old brief: it's briefed again and reviewed again. This review can't be skipped. The owner's "Start building" still counts, unless the revised plan changes what they approved (as in F12b): then they're asked. "Make N tickets and build" at Your check goes this way too, not straight to Build. A spike always leads back: when a ticket marked as one is over, the flow returns to Build plan before anything that waited for it starts, also if it added nothing.
- **Files:** `rules/flows.py`, `service/schema.py` (what was reviewed), `store.py`, `service/planning.py`, `desk.py`, `work.py`, `web.py`, `flow.js`; `tests/gate/test_rules_flows.py`, `test_service_work.py`.
- **Waits for:** F13.
- **Tests:** a ticket added, and one changed, after the review each start no new build; also one edited in the tracker while its work waits, and one added from another chat; a comment or a status doesn't count; after the new review no work runs on an old brief; after a fresh review of the whole plan building goes on; a finished spike leads back.
- **Level:** everyday, as ticket 325 says.
- **Right when:** on a made-up flow, adding a ticket after the review starts no new build, and after a fresh review of the whole plan building goes on.

### F14. App walkthrough by screenshots, and trying the result
Three tickets, all after F15, in this order.

#### F14a. Pictures (risky: runs a project's app on a practice copy of real data)
- **Delivers:** a reader (F5) says which screens and what to click; ae, outside any worker, takes the pictures. "Take again"; screens as tabs; a failure shown with "Try again". This is for the walkthrough; the `look` tool stays as it is. Where Docker is installed, pictures are taken in it, as `looking.py` does, and if it's stopped or not set up ae says so: the owner accepted a looser way only where there's none. On a Mac with no Docker installed, the way S1 found:
  - `chrome-headless-shell`, which the owner installs once (`playwright install --only-shell chromium`), driven over a pipe with standard library Python: no new package and no debugging port. It needs `--single-process --no-sandbox --disable-breakpad --disable-crash-reporter` to start inside the profile, so only the Mac's sandbox holds it. It has no WebGL. Pictures are 390 by 844 points, mobile and touch.
  - A new run folder that only the owner can read, inside ae's data folder, with the branch's files and the practice copy. It's deleted afterwards.
  - One sandbox profile of its own, not the checks' one: it lists what may be read, allows only the run's port, and passes only `PATH`, `HOME`, `TMPDIR` and `LANG`.
  - The project's settings stay the owner's: `page_command` (starts it with made-up data), `page_address` and `page_files` as today, and new ones for how the command takes the address and port and which its data files are. What it runs on and its packages are there beforehand: the run has no internet.
  - The practice copy: a SQLite database by `mode=ro` and `backup()`; other files as plain copies; never following a link, never a secret-named file. A closed database that can't be opened so stops the run: "open the app once and try again". A database server isn't covered.
  - Listening: ae passes `127.0.0.1`. Before the app gets real data it has been run without it and seen to listen on `127.0.0.1` only. At every start ae looks, with `lsof`, as soon as it listens and before the page is opened, and stops it if it listens anywhere else: then there's no picture and no link. S1 didn't try this check.
  - At the end ae stops everything the app started, also a child that took a session of its own.
  - Windows and Linux without Docker: ae says it takes no pictures.
- **Also:** this reverses ticket 189's choice never to take pictures another way. Say so in the pull request and in `docs/agents-see-screens.md`, with what's less tight than Docker (the doc's "What the app can reach").
- **Files:** create `service/pictures.py`; `settings.py`, `rules/worker.py`, `service/work.py`, `web.py`, `flow.js`, `docs/agents-see-screens.md`; `tests/test_pictures.py`.
- **Waits for:** F15.
- **Right when:** a made-up app's screens show without Docker, at phone size; it can't read a secret file; the real data is unchanged; an app that listens beyond this Mac is stopped; and nothing is left running.

#### F14b. Pins, answers, picks (risky: the picks are built from what's signed here)
- **Delivers:** tap a picture to pin a spot; the designer and developer each answer (F5 readers); "Choose" → Your pick, front or back end each, or left out; "Make N tickets" into the backlog, with Undo. As drawn, the picks stay on the walkthrough's Tickets step: sign off each design or example there, then start the first ticket, with F12a's order. The rules allow only design and plan at Tickets, so this ticket also allows build, review and merge there, for signed picks only. A walkthrough has no plan review, so F15 doesn't apply to it.
- **Files:** `rules/flows.py`, `schema.py`, `store.py`, `desk.py`, `web.py`, create `page/new/walk.js`, `flow.js`; `tests/test_page_walk.py`.
- **Waits for:** F14a.
- **Right when:** a pin keeps its place at any width and a pick can't be built before sign-off.

#### F14c. Try it at "Your check" (risky: runs a branch's code on a practice copy of real data)
- **Delivers:** on a Mac without Docker, ae starts a practice copy for Your check: for a bug fix, of the exact commit that would merge, once every review and check that work needs has passed; for a feature, of main with all its tickets merged. The check step says where to open it. It starts it F14a's way without the browser, with the same listening check, and stops it and all it started when the step is left. **The owner's own browser isn't held:** a script in the branch's page could send the practice data, which is real data, anywhere. The step says so where it offers the copy. If it can't start, the step says why and how to run it.
- **Files:** `service/pictures.py`, `service/work.py`, `store.py`, `web.py`, `flow.js`; `tests/test_pictures.py`.
- **Waits for:** F14b.
- **Right when:** a made-up fix can be tried before the press; nothing of it starts before its reviews and checks pass; a finished feature can be tried from main; the real data is unchanged; an app that listens beyond this Mac is stopped; and nothing is left running. Anywhere else, the owner runs it themself.

## What ae can enforce, and what it can't

| Must be true | ae enforces? | How |
| --- | --- | --- |
| Steps in order; going back; skips only by press | Yes | `flows.py`, asked by store, web and tools |
| No build or merge before its step | Yes, for work tied to the flow | F4 |
| Design or example signed, unchanged | Yes | F7, F10: the version and its files |
| Example has in, out, failure | Yes, that they're filled in; not that they're good | F10 |
| Plan reviewed by someone new | Yes: a separate run with no talk; the owner can skip the first one by press | F12b |
| A reviewed plan's tickets added to or changed: reviewed again before more is built | Yes for its tickets; **not for what's only said in a comment or a chat** | F15 |
| Tickets name files and order | Yes that they're named; **not that they're right** | F12a; real changes aren't compared |
| Tests passed, reviews done | Yes, as today | existing checks |
| Proven to the owner before merge | Yes | F6 |
| Front or back end marked rightly | **No**: the lead judges, the owner can change it | |
| Work touches money, data, security, sign-in, or changes a screen | **No**: a judgement; unsaid asks | F7, F8 |
| "Can it be built" and the pre-check were done well | **No**: only that they ran and reported | |
| The named skill was followed | **No**: the brief names it | |
| The same work isn't done outside the flow, in another chat | **No** | |
| A pictured app reads only its own copy, not secret files | Yes, on a Mac | F14a: Docker, or the Mac's sandbox |
| A pictured app listens only on this Mac | **Without Docker, not fully**: ae looks at each start and stops it; it could be reached in that moment, or if it opens another later | F14a |

## Order

As the lead proposed: bug fix (F1–F8), new feature (F9–F13, then F15), walkthrough and trying the result (F14). The code agrees: the bug fix builds the flow tables, page and gates on the smallest flow. "Merge it" (F8) comes after sign-off (F7), so nothing changes a screen unseen. S1 ran at the start, because walkthrough pictures without Docker might not have worked. It found a way on a Mac.

## Not in phase one

Repo review, own-flow builder, release step, live walkthrough with Docker, and "Steer" as a flow. Pictures on Windows or Linux without Docker, and ae starting a practice copy anywhere but a Mac without Docker.
