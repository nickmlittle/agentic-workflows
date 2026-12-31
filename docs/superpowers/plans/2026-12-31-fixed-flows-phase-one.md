# Fixed Flows, Phase One: Build Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:test-driven-development for each ticket. Each ticket below is one branch and one pull request.

**Goal:** New work starts from a chosen flow (quick bug fix, new feature, app walkthrough by screenshots), and ae itself holds the order of its steps.

**Architecture:** A flow is data: a list of blocks, each saying who does it, which skill, and what must be true to leave it. A running flow is kept above tickets, in two new tables. One pure rules module decides every move; the database, the web presses and the lead's tools all ask it. Building stays as it is today (build, review, fix, merge) and is one block.

**Tech Stack:** Python 3.12, SQLite (`ae/service/schema.py` steps), plain browser JavaScript in `ae/service/page/new/`, pytest.

**Spec:** tickets 305, 306, 304 and 307; drawings `docs/drawings/306-flows/` on branch `306-flows` at commit `df940c8`. When this was written the designer had newer, uncommitted changes to them. Before F3 starts, the lead names the handed-over commit here.

## Global Constraints

- Skipping a step, signing off a design or example, and approving happen only by the owner's press: a web POST with no lead or worker tool behind it. Words in a chat don't count.
- Going back is always allowed. It never deletes work; the steps after it are to be done again.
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

## Shared names

F1 defines these; later tickets use them.

```python
# ae/rules/flows.py
Block(name, role, skill, stops, needs: tuple[str, ...], signs: bool)
FLOWS: dict[str, tuple[Block, ...]]          # "bug", "feature", "walk"
new(kind, *, mode="prove") -> Run            # Run: kind, at, mode, face, face_why, states: {block: state}
why_not_leave(run, facts) -> str             # facts: {check name: bool}; empty means it may move on
advance(run, facts) -> Run
back(run, block) -> Run
skip(run, facts) -> Run                      # raises for a block with signs=True
why_not_do(run, action) -> str               # action: "design" | "plan" | "build" | "merge"
```

States: `done`, `now`, `skipped`, `stuck`, `todo`.

## Tickets, in order

F1 to F12 change shared files (`flows.py`, `store.py`, `web.py`, `desk.py`, `workflow.py`, the flow page), so they go **one at a time, in number order**. Only S1 runs beside them.

### S1. Spike: pictures of an app without Docker
- **Delivers:** `docs/superpowers/specs/pictures-without-docker.md`: whether an app can be started and photographed at phone size on a Mac without Docker, from inside a worker's sandbox or else by ae itself; what it needs installed; what of the computer the app could reach; the way recommended. Tried on a made-up app. No product code.
- **Files:** that document only.
- **Waits for:** nothing. Do it early: it is the largest unknown.
- **Tests:** none. **Level:** risky: it decides where a project's code runs, which could expose secrets.
- **Right when:** it shows a real picture taken that way, or says plainly that it can't be done and why. F12 waits for the answer.

### F1. Flows as data, and their rules
- **Delivers:** the module above. Nothing uses it yet.
- **Files:** create `src/ae/rules/flows.py`, `tests/gate/test_rules_flows.py`.
- **Waits for:** nothing.
- **Tests:** can't leave a block while a `needs` check is false; `skip` raises on a signing block; `back` marks later blocks to be done again; `why_not_do(new("feature"), "build")` is not empty.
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
- **Delivers:** the page for a flow: header, steps bar, the step's note, "Go back to this step", "Skip this step" (noted, with "Do it after all"), Pause, talk beside the step's write-up.
- **Files:** create `service/page/new/flow.js`, `flow-rules.js`, `tests/test_page_flow.py`; `page.js`, `chat-rules.js` (`route`), `look.css`, `service/web.py` (`flow_back`, `flow_skip`, `flow_resume`, `flow_pause`), `store.py`.
- **Waits for:** F2.
- **Tests:** a skip is kept with the press and said in the talk; no skip offered on a signing block, and the POST refuses it; back and undo.
- **Level:** everyday: moves and shows a step; nothing builds from it yet.
- **Right when:** it matches the drawing's page at phone and desktop width.

### F4. ae holds the lead to the step
- **Delivers:** the lead is told the flow, the step and its skill. A new tool `step` writes the step's write-up and, where no press is needed, asks to move on. `propose_work`, `offer_work`, `plan`, `propose_tickets` and the design tools are refused when `why_not_do` says so, and what they make in a flow's chat is tied to that flow. No builder starts and nothing merges for a flow that isn't at build.
- **Files:** `service/desk.py`, `rules/lead.py`, `service/leads.py` (`_briefing`), `rules/workflow.py` (`_why_not_now` reads `task["flow_waits"]`), `service/store.py`, `service/work.py`; `tests/gate/test_rules_lead.py`, `test_rules_workflow.py`, `test_service_work.py`.
- **Waits for:** F3.
- **Tests:** each refused tool call; a yes given in words doesn't start a flow's work early; going back stops the next stage; `step` can't skip or sign.
- **Level:** risky: it decides whether work is built and merged.
- **Right when:** Review Focus 1, 3 and 5 pass as tests.

### F5. A step that reads and reports
- **Delivers:** one kind of worker run for a flow's own steps: given a brief and text, it reads the project, changes nothing, and reports a fixed shape (`found: bool`, `summary`, `items`, `question` with choices and a pick, `sensitive`: yes, no or unsaid). It can't commit, as a designer can't. Used first for "Make it happen".
- **Files:** `rules/worker.py`, `rules/workflow.py`, `service/workers.py`, `service/work.py`, `store.py`, `flow.js`; `tests/gate/test_rules_worker.py`, `test_service_work.py`.
- **Waits for:** F4.
- **Tests:** a run that changed a file is thrown out; an unreadable report is retried then shown as stuck; "I can't make it happen" offers "Fix from what you said", kept as a skip.
- **Level:** risky: a new agent run; if it could write, it could lose work.
- **Right when:** a Fix flow shows why the made-up bug happens and the worktree is untouched.

### F6. Quick bug fix, proven to the owner
- **Delivers:** "Fix it" makes an ordinary piece of work from the finding, tied to the flow. Fix, Review and Your check follow its stages. In "prove it to me", ae always asks before the merge: "It works, merge" or "Still wrong" (which goes back to step one). The check step lists what changed and what to try.
- **Files:** `rules/flows.py`, `rules/workflow.py` (`why_not_by_itself`), `service/store.py`, `service/work.py`, `desk.py`, `flow.js`; `tests/gate/test_only_what_was_approved_is_merged.py`, `test_service_work.py`.
- **Waits for:** F5.
- **Tests:** a clean, twice-approved, checked branch still doesn't merge without the press; "Still wrong" merges nothing and reopens step one.
- **Level:** risky: it decides merging.
- **Right when:** on a made-up project, one bug goes from New to merged with one press at the end.

### F7. "Merge it", and reopening a merged fix
- **Delivers:** "merge it" skips Your check ("you chose merge it") and merges when today's rules let work merge by itself. Changeable until the merge begins. The flow keeps whether the fix touches money, data, security or sign-in, from the finding, apart from the ticket's level. Unless it says plainly no, ae still asks. "It's still wrong" on a merged fix reopens the flow at step one.
- **Files:** `rules/flows.py`, `rules/workflow.py`, `service/store.py`, `web.py` (`flow_mode`), `flow.js`; `tests/gate/test_only_what_was_approved_is_merged.py`.
- **Waits for:** F6.
- **Tests:** merge mode merges clean work; asks for sensitive work and for unmarked work; asks when a review was skipped or a check is missing.
- **Level:** risky: it merges without a press.
- **Right when:** the two tests of sensitive and unmarked work hold.

### F8. New feature: interview, and front end or back end
- **Delivers:** Shape starts it. "So far" shows Agreed, Still open and the front/back mark with the lead's reason. The owner can change the mark; changing it after the interview goes back to design. "Start the design" is their press. A builder or reader who reports a screen change in back-end work sends it back to design, and it can't be marked back end again.
- **Files:** `rules/flows.py`, `service/desk.py` (`step` fields), `rules/lead.py`, `store.py`, `web.py` (`flow_face`), `flow.js`, `starter.js`; `tests/gate/test_rules_flows.py`, `test_service_web.py`.
- **Waits for:** F7.
- **Tests:** no leaving the interview without a mark and reason; the return to design.
- **Level:** everyday: nothing is built from it until F9's sign-off.
- **Right when:** the interview step matches the drawing.

### F9. Sign off the design or the example
- **Delivers:** the Design step shows designers' versions, and "Sign off the design" keeps the version, its commit and files. Back end only: the step is "Example", with what goes in, what comes out and one failure, all three needed. A bug fix that changes how a screen looks or works goes through the same sign-off before Fix. A change to what was signed unsigns it. Work built for the flow must name the signed version.
- **Files:** `rules/flows.py`, `service/schema.py` (what was signed), `store.py`, `service/designs.py`, `desk.py`, `web.py` (`flow_sign`), `flow.js`; `tests/gate/test_only_the_chosen_design_is_built.py`, `test_rules_flows.py`.
- **Waits for:** F8.
- **Tests:** no sign tool for lead or worker; an example missing one part can't be signed; a newer version unsigns; work naming another version is refused.
- **Level:** risky: what is signed decides what gets built and merged.
- **Right when:** front-end work can't reach step 3 without the press.

### F10. Can it be built, and their approval
- **Delivers:** a reader (F5) looks only for what's impossible, costly or missing. A finding that changes the design is shown as a question with its pick; otherwise "Nothing that changes your design". Then "Approve the design", their press.
- **Files:** `rules/flows.py`, `rules/worker.py`, `service/work.py`, `store.py`, `web.py` (`flow_approve`), `flow.js`; `tests/gate/test_service_work.py`.
- **Waits for:** F9.
- **Tests:** a design change returns to Design and unsigns; no approval while a question is open.
- **Level:** everyday: uses F5 and F9's gates.
- **Right when:** both endings match the drawing.

### F11a. Tickets in order, by files (304)
- **Delivers:** each ticket in a plan can name `files`; on start they're written to its `touches`, and `waits` to its `blocked_by`. A piece of work waits while a ticket that blocks it isn't done. Today `blocked_by` doesn't hold back building at all.
- **Files:** `rules/planning.py`, `service/planning.py`, `service/desk.py`, `rules/going.py` (a new wait), `service/work.py`; `tests/gate/test_rules_planning.py`, `test_rules_going.py`.
- **Waits for:** F10.
- **Tests:** two tickets with a common file go one after the other; a blocked ticket waits though it shares none; dropped blockers don't hold.
- **Level:** everyday: it only makes work wait.
- **Right when:** those hold.

### F11b. Build plan, review by someone new, build, check
- **Delivers:** a reader writes the tickets from the signed design, each with files and order; a fresh one, not told the talk, reviews the plan, with one round of fixes. The owner is asked only if it changes what they approved (outcome, or a costly or irreversible ticket, or time up 25% and an hour). "Start building" makes the stream and tickets and starts them. After all merge: a reader tries the result against the design, then "Works" or "Not right" per item; "Make N tickets and build" goes back to Build; "It's right, finish".
- **Files:** `rules/flows.py`, `rules/worker.py`, `service/work.py`, `service/planning.py`, `store.py`, `web.py`, `flow.js` (build's four columns); `tests/gate/test_service_work.py`, `tests/test_service_planning.py`.
- **Waits for:** F11a.
- **Tests:** no ticket made before the review; a plan ticket with no files is refused; the reviewer's brief has no talk in it; the flow leaves Build only when every ticket is over.
- **Level:** risky: it makes tickets and starts builders with no further yes.
- **Right when:** a made-up feature with three tickets goes from New to "It's right".

### F12. App walkthrough by screenshots
Split into two tickets once S1 has answered; both after F11b.
- **F12a, pictures (risky: runs a project's app, on made-up practice data):** the way S1 found; "Take again"; screens as tabs; failure shown with "Try again". Files: create `service/pictures.py`; `rules/worker.py`, `service/work.py`, `web.py`, `flow.js`; `tests/test_pictures.py`. Right when a made-up app's screens show without Docker, and it can't read a secret file.
- **F12b, pins, answers, picks (everyday):** tap a picture to pin a spot; the designer and developer each answer (F5 readers); "Choose" → Your pick, front or back end each, or left out; "Make N tickets" into the backlog, with Undo; "Start on the design" opens a feature flow at Design for the pick. Files: `rules/flows.py`, `schema.py`, `store.py`, `web.py`, create `page/new/walk.js`, `flow.js`; `tests/test_page_walk.py`. Right when a pin keeps its place at any width and a pick can't be built before sign-off.

## What ae can enforce, and what it can't

| Must be true | ae enforces? | How |
| --- | --- | --- |
| Steps in order; going back; skips only by press | Yes | `flows.py`, asked by store, web and tools |
| No build or merge before build step | Yes, for work tied to the flow | F4 |
| Design or example signed, unchanged | Yes | F9: the version and its files |
| Example has in, out, failure | Yes, that they're filled in; not that they're good | F9 |
| Plan reviewed by someone new | Yes: a separate run with no talk | F11b |
| Tickets name files and order | Yes that they're named; **not that they're right** | F11a; real changes aren't compared |
| Tests passed, reviews done | Yes, as today | existing checks |
| Proven to the owner before merge | Yes | F6 |
| Front or back end marked rightly | **No**: the lead judges, the owner can change it | |
| Work touches money, data, security, sign-in | **No**: a judgement; unmarked asks | F7 |
| "Can it be built" and the pre-check were done well | **No**: only that they ran and reported | |
| The named skill was followed | **No**: the brief names it | |
| The same work isn't done outside the flow, in another chat | **No** | |

## Order

As the lead proposed: bug fix (F1–F7), new feature (F8–F11b), walkthrough (F12). The code agrees: the bug fix builds the flow tables, page and gates on the smallest flow. One change: S1 runs at the start, because walkthrough pictures without Docker may not work, and today ae takes none that way.

## Not in phase one

Repo review, own-flow builder, release step, live walkthrough with Docker, and "Steer" as a flow.
