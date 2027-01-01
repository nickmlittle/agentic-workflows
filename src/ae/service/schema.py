"""The tables, and bringing a database from an older ae up to date."""

from __future__ import annotations

import json
import os
import sqlite3
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

from ae.errors import AeError

OURS = 0x61655F31  # written in the file, to tell it from another program's


def _note_what_streams_had(db: sqlite3.Connection) -> None:
    """For each stream that had started before ae noted what was in it: all that's in it now, without what was added by a
    plan after the owner's first yes to one. From here on, whatever else comes into it counts as added."""
    plans = db.execute("SELECT id, project, stream, content FROM plan").fetchall()
    yes = [json.loads(about) for about, choices in db.execute(
        "SELECT about, choices FROM decision WHERE kind = 'plan' AND state = 'answered' ORDER BY answered, rowid")
        if json.loads(choices) == ["yes"]]
    for stream in db.execute("SELECT id, project, epic FROM stream WHERE state != 'planned'").fetchall():
        mine = {one["id"]: json.loads(one["content"]) for one in plans}
        mine = {one["id"]: mine[one["id"]] for one in plans if one["stream"] == stream["id"]
                or (one["project"], mine[one["id"]]["epic"]) == (stream["project"], stream["epic"])}
        first = next((about for about in yes if about["plan"] in mine), None)
        added: set[str] = set()
        if first:
            agreed = {(first["plan"], ticket["id"]) for ticket in first["tickets"]}
            tickets = [(plan, one) for plan, content in mine.items() for one in content["tickets"] if one.get("ticket")]
            added = ({one["ticket"] for _, one in tickets}
                     - {one["ticket"] for plan, one in tickets if (plan, one["id"]) in agreed})
        there = db.execute("SELECT ticket FROM stream_ticket WHERE stream = ? ORDER BY rowid", (stream["id"],))
        had = [ticket for ticket, in there if ticket not in added]
        db.execute("UPDATE stream SET had = ? WHERE id = ?", (json.dumps(had), stream["id"]))


def _tie_features_to_their_streams(db: sqlite3.Connection) -> None:
    """A feature started from a stream's plan had a chat, and designs, of no stream. One that has started building has a
    stream of its own by now, and one of a stream that's done would be hidden under it, so both stay as they are."""
    built = {json.loads(about).get("flow") for (about,) in db.execute(
        "SELECT about FROM decision WHERE kind = 'plan' AND state = 'answered' AND choices = '[\"yes\"]'")}
    rev = db.execute("SELECT rev FROM clock").fetchone()[0] + 1
    for asked, about, outcome in db.execute(
            "SELECT conversation, about, outcome FROM decision WHERE kind = 'plan' AND state = 'answered' "
            "AND choices = '[\"feature\"]' ORDER BY rowid").fetchall():
        chat = json.loads(outcome).get("feature")
        stream = db.execute(
            "SELECT id FROM stream WHERE state NOT IN ('done', 'dropped') AND id = COALESCE("
            "(SELECT stream FROM plan WHERE id = ?), (SELECT stream FROM conversation WHERE id = ?))",
            (json.loads(about)["plan"], asked)).fetchone()
        flow = db.execute("SELECT id FROM flow WHERE conversation = ?", (chat,)).fetchone()
        if not stream or not flow or flow[0] in built:
            continue
        if db.execute("UPDATE conversation SET stream = ?, rev = ? WHERE id = ? AND stream IS NULL",
                      (stream[0], rev, chat)).rowcount:
            db.execute("UPDATE task SET stream = ?, rev = ? WHERE conversation = ? AND stream IS NULL AND ticket = ''",
                       (stream[0], rev, chat))
    db.execute("UPDATE clock SET rev = ?", (rev,))


# Each step makes the next version. Never change one that people have: add another.
STEPS: tuple[tuple[str | Callable[[sqlite3.Connection], None], ...], ...] = (
    (
        """CREATE TABLE clock (rev INTEGER NOT NULL)""",
        """INSERT INTO clock VALUES (0)""",
        """CREATE TABLE project (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            folders TEXT NOT NULL,
            settings TEXT UNIQUE,
            made TEXT NOT NULL,
            once TEXT UNIQUE,
            rev INTEGER NOT NULL
        )""",
        """CREATE TABLE conversation (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            title TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE TABLE session (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES conversation (id),
            tool TEXT NOT NULL,
            tool_id TEXT,
            state TEXT NOT NULL CHECK (state IN ('starting', 'ready', 'working', 'ended')),
            why TEXT NOT NULL,
            began TEXT NOT NULL,
            ended TEXT,
            rev INTEGER NOT NULL
        )""",
        """CREATE TABLE decision (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            conversation TEXT NOT NULL REFERENCES conversation (id),
            session TEXT REFERENCES session (id),
            ask TEXT,
            kind TEXT NOT NULL,
            question TEXT NOT NULL,
            about TEXT NOT NULL,
            options TEXT NOT NULL,
            many INTEGER NOT NULL,
            pick TEXT NOT NULL,
            pick_why TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('open', 'answered', 'withdrawn')),
            why TEXT NOT NULL,
            choices TEXT,
            words TEXT NOT NULL,
            asked TEXT NOT NULL,
            answered TEXT,
            told TEXT,
            rev INTEGER NOT NULL
        )""",
        """CREATE TABLE entry (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES conversation (id),
            place INTEGER NOT NULL,
            session TEXT REFERENCES session (id),
            event TEXT,
            kind TEXT NOT NULL CHECK (kind IN ('message', 'activity', 'question', 'note')),
            by TEXT NOT NULL CHECK (by IN ('owner', 'lead', 'ae')),
            text TEXT NOT NULL,
            data TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('waiting', 'going', 'done', 'failed', 'cut off')),
            decision TEXT REFERENCES decision (id),
            made TEXT NOT NULL,
            once TEXT UNIQUE,
            rev INTEGER NOT NULL,
            UNIQUE (conversation, place)
        )""",
        """CREATE INDEX entry_rev ON entry (rev)""",
        """CREATE INDEX entry_session ON entry (session, state)""",
        """CREATE INDEX decision_rev ON decision (rev)""",
        """CREATE INDEX decision_open ON decision (state) WHERE state = 'open'""",
        """CREATE INDEX decision_ask ON decision (session, ask)""",
    ),
    (
        # Which earlier decision this one would replace, and why. Only the owner's answer does it.
        """ALTER TABLE decision ADD COLUMN replaces TEXT REFERENCES decision (id)""",
        """ALTER TABLE decision ADD COLUMN replaces_why TEXT NOT NULL DEFAULT ''""",
        # What came of it, for one that ae carries out: how far each part is.
        """ALTER TABLE decision ADD COLUMN outcome TEXT NOT NULL DEFAULT '{}'""",
        """CREATE INDEX decision_project ON decision (project)""",
        # The last place that was on the owner's screen.
        """ALTER TABLE conversation ADD COLUMN seen INTEGER NOT NULL DEFAULT 0""",
        # What a new lead was told when it began.
        """ALTER TABLE session ADD COLUMN briefing TEXT NOT NULL DEFAULT ''""",
    ),
    (
        # A piece of work: what the owner is asked to approve, and where it's done.
        """CREATE TABLE task (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            conversation TEXT NOT NULL REFERENCES conversation (id),
            ticket TEXT NOT NULL,
            title TEXT NOT NULL,
            agreed TEXT NOT NULL,
            workflow TEXT NOT NULL,
            version INTEGER NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('proposed', 'going', 'done', 'dropped')),
            held TEXT NOT NULL,
            why TEXT NOT NULL,
            worktree TEXT,
            branch TEXT,
            base TEXT,
            made TEXT NOT NULL,
            ended TEXT,
            once TEXT UNIQUE,
            rev INTEGER NOT NULL
        )""",
        # `added_by` and `skipped_by` are the owner's decisions, if it was that.
        """CREATE TABLE stage (
            id TEXT PRIMARY KEY,
            task TEXT NOT NULL REFERENCES task (id),
            version INTEGER NOT NULL,
            place INTEGER NOT NULL,
            name TEXT NOT NULL,
            plan TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('waiting', 'going', 'done', 'skipped')),
            why TEXT NOT NULL,
            sha TEXT,
            added_by TEXT REFERENCES decision (id),
            skipped_by TEXT REFERENCES decision (id),
            tried_from INTEGER NOT NULL,
            began TEXT,
            ended TEXT,
            rev INTEGER NOT NULL,
            UNIQUE (task, version, name)
        )""",
        # `said` is the agent's word. `sessions` are the AI tool's own ids of its conversation.
        """CREATE TABLE attempt (
            id TEXT PRIMARY KEY,
            task TEXT NOT NULL REFERENCES task (id),
            stage TEXT NOT NULL REFERENCES stage (id),
            number INTEGER NOT NULL,
            role TEXT NOT NULL,
            tool TEXT NOT NULL,
            model TEXT NOT NULL,
            effort TEXT NOT NULL,
            sha TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('going', 'finished', 'failed', 'stopped', 'lost')),
            how TEXT NOT NULL,
            why TEXT NOT NULL,
            said TEXT NOT NULL,
            sessions TEXT NOT NULL,
            began TEXT NOT NULL,
            ended TEXT,
            rev INTEGER NOT NULL,
            UNIQUE (stage, number)
        )""",
        """CREATE UNIQUE INDEX attempt_going ON attempt (task) WHERE state = 'going'""",
        # What ae saw itself.
        """CREATE TABLE evidence (
            id TEXT PRIMARY KEY,
            task TEXT NOT NULL REFERENCES task (id),
            stage TEXT NOT NULL REFERENCES stage (id),
            attempt TEXT REFERENCES attempt (id),
            kind TEXT NOT NULL CHECK (kind IN ('look', 'main', 'checks', 'review', 'answers', 'merged')),
            sha TEXT NOT NULL,
            passed INTEGER NOT NULL,
            data TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE TABLE finding (
            id TEXT PRIMARY KEY,
            task TEXT NOT NULL REFERENCES task (id),
            stage TEXT NOT NULL REFERENCES stage (id),
            attempt TEXT NOT NULL REFERENCES attempt (id),
            number INTEGER NOT NULL,
            weight TEXT NOT NULL CHECK (weight IN ('must fix', 'should fix', 'note')),
            place TEXT NOT NULL,
            text TEXT NOT NULL,
            fix TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('open', 'fixed', 'left')),
            came TEXT NOT NULL,
            settled_by TEXT REFERENCES attempt (id),
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX task_project ON task (project)""",
        """CREATE INDEX attempt_task ON attempt (task)""",
        """CREATE INDEX evidence_task ON evidence (task)""",
        """CREATE INDEX evidence_rev ON evidence (rev)""",
        """CREATE INDEX finding_task ON finding (task)""",
        """ALTER TABLE decision ADD COLUMN task TEXT REFERENCES task (id)""",
        """CREATE INDEX decision_task ON decision (task)""",
        # A worker's conversation belongs to an attempt. A lead's doesn't.
        """ALTER TABLE conversation ADD COLUMN attempt TEXT REFERENCES attempt (id)""",
        """CREATE UNIQUE INDEX conversation_attempt ON conversation (attempt)""",
        # The same table, but for who can say something: a worker isn't a lead. SQLite can't change
        # that in place.
        """CREATE TABLE new_entry (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES conversation (id),
            place INTEGER NOT NULL,
            session TEXT REFERENCES session (id),
            event TEXT,
            kind TEXT NOT NULL CHECK (kind IN ('message', 'activity', 'question', 'note')),
            by TEXT NOT NULL CHECK (by IN ('owner', 'lead', 'worker', 'ae')),
            text TEXT NOT NULL,
            data TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('waiting', 'going', 'done', 'failed', 'cut off')),
            decision TEXT REFERENCES decision (id),
            made TEXT NOT NULL,
            once TEXT UNIQUE,
            rev INTEGER NOT NULL,
            UNIQUE (conversation, place)
        )""",
        """INSERT INTO new_entry SELECT id, conversation, place, session, event, kind, by, text, data, state,
            decision, made, once, rev FROM entry ORDER BY rowid""",
        """DROP TABLE entry""",
        """ALTER TABLE new_entry RENAME TO entry""",
        """CREATE INDEX entry_rev ON entry (rev)""",
        """CREATE INDEX entry_session ON entry (session, state)""",
    ),
    (
        # After the merge: `yes` once its worktree is gone, or why it's still there.
        """ALTER TABLE task ADD COLUMN tidied TEXT NOT NULL DEFAULT ''""",
        # The last status that ae gave its ticket.
        """ALTER TABLE task ADD COLUMN ticket_is TEXT NOT NULL DEFAULT ''""",
    ),
    (
        # How long everything takes. What has a record of its own only needs the times that weren't kept:
        # when an agent's action was over, and when a question wasn't open any more without an answer.
        """ALTER TABLE entry ADD COLUMN ended TEXT""",
        """ALTER TABLE decision ADD COLUMN withdrawn TEXT""",
        # All else is one of these, whatever it is, so a new kind needs no new table. `how` is `going` until
        # it's over. One that ae was killed in is `lost`, and nobody knows when it ended. `used` is what a turn
        # took. What a command was or what anyone said is never in here. Pages aren't told of these.
        """CREATE TABLE span (
            id TEXT PRIMARY KEY,
            kind TEXT NOT NULL,
            what TEXT NOT NULL,
            project TEXT REFERENCES project (id),
            task TEXT REFERENCES task (id),
            stage TEXT REFERENCES stage (id),
            session TEXT REFERENCES session (id),
            began TEXT NOT NULL,
            ended TEXT,
            how TEXT NOT NULL,
            used TEXT
        )""",
        """CREATE INDEX span_going ON span (session) WHERE how = 'going'""",
        # The checks that ae ran before this. Those that it was stopped in have no times.
        """INSERT INTO span (id, kind, what, project, task, stage, began, ended, how)
            SELECT * FROM (
                SELECT 'before-' || evidence.id, 'checks', '', task.project, task.id, evidence.stage,
                    strftime('%Y-%m-%dT%H:%M:%fZ', evidence.made, '-' || json_extract(data, '$.seconds') || ' seconds')
                        AS began,
                    evidence.made, CASE WHEN passed THEN 'passed' ELSE 'failed' END
                FROM evidence JOIN task ON task.id = evidence.task
                WHERE kind = 'checks' AND json_extract(data, '$.seconds') > 0
                ORDER BY evidence.rowid
            ) WHERE began IS NOT NULL""",
    ),
    (
        # What it waits for besides the owner, and that in words. Empty while it goes on.
        """ALTER TABLE task ADD COLUMN turn TEXT""",
    ),
    (
        # A version of a set of designs: which files of which commit. `failed` has each that didn't open, by its key.
        """CREATE TABLE design_set (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES conversation (id),
            name TEXT NOT NULL,
            version INTEGER NOT NULL,
            repo TEXT NOT NULL,
            sha TEXT NOT NULL,
            designs TEXT NOT NULL,
            pick TEXT NOT NULL,
            says TEXT NOT NULL,
            failed TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL,
            UNIQUE (conversation, name, version)
        )""",
        # Once it's kept, a version never changes.
        """CREATE TRIGGER design_set_stays
            BEFORE UPDATE OF conversation, name, version, sha, designs, pick, says, made ON design_set
            BEGIN SELECT RAISE(ABORT, 'A version of a design never changes.'); END""",
        # Where it is in the talk: a note with nothing in it but this.
        """ALTER TABLE entry ADD COLUMN design_set TEXT REFERENCES design_set (id)""",
    ),
    (
        # The prototypes that the owner moved, by hand, to the archive or out of it. All others are where their ticket says.
        """CREATE TABLE shelf (
            project TEXT NOT NULL REFERENCES project (id),
            prototype TEXT NOT NULL,
            place TEXT NOT NULL CHECK (place IN ('play', 'archive')),
            made TEXT NOT NULL,
            PRIMARY KEY (project, prototype)
        )""",
    ),
    (
        # What a lead hears of the work without asking: that it's merged, or what the owner is asked about it.
        """CREATE TABLE news (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES conversation (id),
            task TEXT NOT NULL REFERENCES task (id),
            what TEXT NOT NULL,
            decision TEXT REFERENCES decision (id),
            made TEXT NOT NULL,
            told TEXT,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX news_untold ON news (conversation) WHERE told IS NULL""",
    ),
    (
        # How long a project's tests may take, as the owner wants it. Without a row there's no limit.
        """CREATE TABLE test_limit (
            project TEXT PRIMARY KEY REFERENCES project (id),
            seconds INTEGER NOT NULL CHECK (seconds > 0)
        )""",
    ),
    (
        # What a builder says of a finding while it's still at it: fixed or left, and which try said so. It settles
        # nothing. The report does, once ae has read it.
        """ALTER TABLE finding ADD COLUMN ticked TEXT""",
        # The page asks for what a merge is doing every two seconds.
        """CREATE INDEX span_task ON span (task)""",
    ),
    (
        # Which designer made a set. A set from before there were any has none.
        """ALTER TABLE design_set ADD COLUMN task TEXT REFERENCES task (id)""",
        """CREATE TRIGGER design_set_is_whose
            BEFORE UPDATE OF task ON design_set
            BEGIN SELECT RAISE(ABORT, 'A version of a design never changes.'); END""",
    ),
    (
        # When the owner dropped the idea, on its newest version. Empty again once it's picked up. The designs stay.
        """ALTER TABLE design_set ADD COLUMN dropped TEXT""",
    ),
    (
        # A stream is an epic: `ae.rules.streams`. The title, the outcome and the status are as the epic last had them, so a
        # page needs no network. The rest is only here. `status` can say that it's begun on another laptop while `state` is
        # still planned here.
        """CREATE TABLE stream (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            epic TEXT NOT NULL,
            title TEXT NOT NULL,
            outcome TEXT NOT NULL,
            status TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('planned', 'under way', 'paused', 'done', 'dropped')),
            phases TEXT NOT NULL,
            phase TEXT NOT NULL,
            place INTEGER NOT NULL,
            comes_after TEXT NOT NULL,
            made TEXT NOT NULL,
            began TEXT,
            ended TEXT,
            rev INTEGER NOT NULL,
            UNIQUE (project, epic)
        )""",
        # Which stream a ticket is in, also once it's done: never two. None if it was in one before.
        """CREATE TABLE stream_ticket (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            ticket TEXT NOT NULL,
            stream TEXT REFERENCES stream (id),
            title TEXT NOT NULL,
            status TEXT NOT NULL,
            rev INTEGER NOT NULL,
            UNIQUE (project, ticket)
        )""",
        """CREATE INDEX stream_ticket_stream ON stream_ticket (stream)""",
        # A piece of work goes by its ticket. Without a stream it's a small fix.
        """ALTER TABLE task ADD COLUMN stream TEXT REFERENCES stream (id)""",
        # A chat of a stream. A lead's conversation without one is tied to nothing, and a worker's never has one.
        """ALTER TABLE conversation ADD COLUMN stream TEXT REFERENCES stream (id) CHECK (stream IS NULL OR attempt IS NULL)""",
        """ALTER TABLE conversation ADD COLUMN once TEXT""",
        """CREATE UNIQUE INDEX conversation_once ON conversation (once)""",
    ),
    (
        # Up to when the owner has seen what was done, as Now showed it. No page is told.
        """CREATE TABLE here (one INTEGER PRIMARY KEY CHECK (one = 1), seen TEXT NOT NULL)""",
    ),
    (
        # A stream's plan, as it's made and after: `ae.rules.planning`. What the owner was asked about is in that decision.
        # `conversation` is the one that it was changed in last.
        """CREATE TABLE plan (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            conversation TEXT NOT NULL REFERENCES conversation (id),
            stream TEXT REFERENCES stream (id),
            content TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
    ),
    (
        # When the owner paused a piece of work: nothing new begins in it. Apart from `held`, which says why it's stuck.
        """ALTER TABLE task ADD COLUMN paused TEXT""",
        # When the owner put a chat away. Empty again once something is said there.
        """ALTER TABLE conversation ADD COLUMN away TEXT""",
        # What the owner said to a builder: whether it's on the ticket yet, and whether the lead has heard. The words are the entry's.
        """CREATE TABLE aside (
            id TEXT PRIMARY KEY,
            entry TEXT NOT NULL UNIQUE REFERENCES entry (id),
            conversation TEXT NOT NULL REFERENCES conversation (id),
            task TEXT NOT NULL REFERENCES task (id),
            noted TEXT,
            told TEXT,
            rev INTEGER NOT NULL
        )""",
    ),
    (
        # Work merges by itself now, with no switch. What was asked about a merge before that stays the owner's to answer.
        """UPDATE decision SET outcome = json_set(coalesce(outcome, '{}'), '$.waits', json('true')) WHERE kind = 'merge' AND state = 'open'""",
        # Since when the owner has all work stopped. No row if they haven't.
        """CREATE TABLE stopped (one INTEGER PRIMARY KEY CHECK (one = 1), since TEXT NOT NULL)""",
        # What was added or decided without the owner, with what it takes to undo it.
        """CREATE TABLE decided (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            stream TEXT REFERENCES stream (id),
            what TEXT NOT NULL,
            why TEXT NOT NULL,
            back TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
    ),
    (
        # What stays on record of what `ae app --clear-old` deletes. `ae app --times` still says how long a deleted
        # chat's lead took, and on what kind of thing, but nothing of what was said or run.
        """CREATE TABLE gone_chat (id TEXT PRIMARY KEY, project TEXT NOT NULL REFERENCES project (id))""",
        """CREATE TABLE gone_session (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES gone_chat (id),
            tool TEXT NOT NULL,
            state TEXT NOT NULL,
            why TEXT NOT NULL,
            began TEXT NOT NULL,
            ended TEXT
        )""",
        """CREATE TABLE gone_step (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL REFERENCES gone_chat (id),
            session TEXT REFERENCES gone_session (id),
            what TEXT NOT NULL,
            went_on INTEGER NOT NULL,
            state TEXT NOT NULL,
            made TEXT NOT NULL,
            ended TEXT
        )""",
        # The session of a span, once that's deleted.
        """ALTER TABLE span ADD COLUMN was TEXT REFERENCES gone_session (id)""",
        # An epic whose stream was deleted. It gets none again just for the work it had.
        """CREATE TABLE cleared_epic (
            project TEXT NOT NULL REFERENCES project (id),
            epic TEXT NOT NULL,
            PRIMARY KEY (project, epic)
        )""",
    ),
    (
        # When the owner pressed an answer that can still be taken back, and that answer. It isn't in `choices` and
        # `words` yet, and the decision stays open, so that nothing that reads those can act on it.
        """ALTER TABLE decision ADD COLUMN pressed TEXT""",
        """ALTER TABLE decision ADD COLUMN pending TEXT""",
        # When an Undo began that hasn't finished: no work on the ticket begins while it says so.
        """ALTER TABLE decided ADD COLUMN undoing TEXT""",
        # The chat where it was decided, the ticket that was added by it, and whether the owner kept it or had it undone.
        """ALTER TABLE decided ADD COLUMN conversation TEXT REFERENCES conversation (id)""",
        """ALTER TABLE decided ADD COLUMN ticket TEXT""",
        """ALTER TABLE decided ADD COLUMN changed TEXT NOT NULL DEFAULT ''""",
        """ALTER TABLE decided ADD COLUMN how TEXT CHECK (how IN ('kept', 'undone'))""",
        # The tickets that were in a stream when its agreed plan was put in place, to count those that were added after.
        # None until then. A stream that was under way already starts from what's in it now.
        """ALTER TABLE stream ADD COLUMN had TEXT""",
        _note_what_streams_had,
    ),
    (
        # A piece of work going through one of the fixed flows, above any tickets: `ae.rules.flows`. A chat has at most one.
        """CREATE TABLE flow (
            id TEXT PRIMARY KEY,
            conversation TEXT NOT NULL UNIQUE REFERENCES conversation (id),
            kind TEXT NOT NULL,
            mode TEXT NOT NULL,
            at TEXT NOT NULL,
            face TEXT NOT NULL,
            face_why TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        # Where each of its steps stands, since when, and the owner's press that put it there. "" if ae did.
        """CREATE TABLE flow_step (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            block TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('done', 'now', 'skipped', 'stuck', 'todo')),
            changed TEXT NOT NULL,
            press TEXT NOT NULL,
            rev INTEGER NOT NULL,
            UNIQUE (flow, block)
        )""",
        # The flow that a piece of work belongs to. None for work outside a flow.
        """ALTER TABLE task ADD COLUMN flow TEXT REFERENCES flow (id)""",
    ),
    (
        # Since when the owner has paused it. None while it isn't.
        """ALTER TABLE flow ADD COLUMN paused TEXT""",
    ),
    (
        # What's written up of a step, for the owner to read beside the talk. "" until something is.
        """ALTER TABLE flow_step ADD COLUMN write_up TEXT NOT NULL DEFAULT ''""",
        # Work proposed in a flow's chat is the flow's. What was queued before this is too, or nothing would hold it.
        """UPDATE task SET flow = (SELECT id FROM flow WHERE flow.conversation = task.conversation)
        WHERE state IN ('proposed', 'going')""",
    ),
    (
        # A developer's reading of the project for a step of a flow: see `ae.service.reading`. `since` is the step's
        # `changed` as it began, so that going back to a step reads anew. `heard` are the owner's messages that it was told.
        """CREATE TABLE reading (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            block TEXT NOT NULL,
            since TEXT NOT NULL,
            heard TEXT NOT NULL,
            tool TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('going', 'done', 'failed', 'limit', 'lost')),
            how TEXT NOT NULL,
            why TEXT NOT NULL,
            report TEXT,
            made TEXT NOT NULL,
            ended TEXT,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX reading_flow ON reading (flow)""",
    ),
    # A quick bug fix: the ticket that ae made for it, or the one that it asks the owner to have made on GitHub.
    (
        "ALTER TABLE flow ADD COLUMN ticket TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE flow ADD COLUMN draft TEXT",
    ),
    # Each time the owner signed off a design for a flow: the version, its commit and files. The last one is the one.
    # `happened` says how much had happened to designs of that name by then. More since, and it counts no longer.
    (
        """CREATE TABLE flow_sign (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            design TEXT NOT NULL REFERENCES design_set (id),
            version INTEGER NOT NULL,
            key TEXT NOT NULL,
            sha TEXT NOT NULL,
            files TEXT NOT NULL,
            happened INTEGER NOT NULL,
            press TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX flow_sign_flow ON flow_sign (flow)""",
    ),
    # What a new feature's interview has agreed and what's still open, each a list. None until the lead has said.
    (
        "ALTER TABLE flow ADD COLUMN agreed TEXT",
        "ALTER TABLE flow ADD COLUMN still_open TEXT",
    ),
    # A back end only feature's worked example, and what of it the owner signed off, word for word.
    (
        "ALTER TABLE flow ADD COLUMN example TEXT",
        "ALTER TABLE flow ADD COLUMN example_signed TEXT",
    ),
    # A feature's build plan: what's written and what the review of it found. See `Store._read_plan`.
    (
        "ALTER TABLE flow ADD COLUMN plan TEXT",
    ),
    # What the owner said at Your check of each thing to try: see `Store.flow_tried`.
    (
        "ALTER TABLE flow ADD COLUMN tried TEXT",
    ),
    # A feature's tickets as they were when a developer was given them to plan again, by their numbers: see
    # `Store.replan_given`. None once building goes on.
    (
        "ALTER TABLE flow ADD COLUMN given TEXT",
    ),
    # Each take of a walkthrough's pictures: see `ae.service.pictures`. `since` is that of the step it was asked at.
    (
        """CREATE TABLE shoot (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            since TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('wanted', 'going', 'done', 'failed')),
            why TEXT NOT NULL,
            shots TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX shoot_flow ON shoot (flow)""",
    ),
    # A walkthrough's pins and picks. A pin is a spot on a picture, as a share of it: `x` and `y` are in thousandths. What
    # the owner said of it is in `notes`, and `asked` counts how often it was asked about again. A pick is one change that a
    # developer suggests there: `picked` once the owner wants it, `ticket` once one is made, `design` the name of its
    # designs once they're asked for, and `sign` what the owner signed off of it.
    (
        """CREATE TABLE pin (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            screen TEXT NOT NULL,
            path TEXT NOT NULL,
            picture TEXT NOT NULL,
            x INTEGER NOT NULL,
            y INTEGER NOT NULL,
            notes TEXT NOT NULL,
            asked INTEGER NOT NULL,
            press TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX pin_flow ON pin (flow)""",
        """CREATE TABLE pick (
            id TEXT PRIMARY KEY,
            flow TEXT NOT NULL REFERENCES flow (id),
            pin TEXT NOT NULL REFERENCES pin (id),
            text TEXT NOT NULL,
            face TEXT NOT NULL CHECK (face IN ('front', 'back')),
            risky INTEGER NOT NULL,
            picked INTEGER NOT NULL,
            files TEXT NOT NULL,
            example TEXT NOT NULL,
            ticket TEXT NOT NULL,
            design TEXT NOT NULL,
            sign TEXT,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
        """CREATE INDEX pick_flow ON pick (flow)""",
    ),
    # The practice copy of a flow's Your check, as it is now: see `ae.service.pictures`.
    (
        "ALTER TABLE flow ADD COLUMN practice TEXT",
    ),
    # Features that were started from a stream's plan are that stream's.
    (_tie_features_to_their_streams,),
    (
        # Fixes that the owner asked for in one line, held for a moment before they start: `ae.rules.oneline`.
        # `entry` is their message, and `at` when it starts, in seconds since 1970.
        """CREATE TABLE held_start (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL REFERENCES project (id),
            conversation TEXT NOT NULL REFERENCES conversation (id),
            entry TEXT NOT NULL,
            line TEXT NOT NULL,
            repo TEXT NOT NULL,
            parts TEXT NOT NULL,
            at REAL NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('held', 'starting', 'started', 'dropped')),
            why TEXT NOT NULL,
            made TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
    ),
    (
        # Where each ticket of a project stands on Plan and backlog, and its builds: `ae.rules.live`.
        """CREATE TABLE live (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL UNIQUE REFERENCES project (id),
            content TEXT NOT NULL,
            rev INTEGER NOT NULL
        )""",
    ),
)


PATIENCE = 2.0  # seconds


def connect(path: Path) -> sqlite3.Connection:
    """Open the database at `path`, made or brought up to date first if it has to be."""
    db = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        db, version = _first_look(path)
        if version < len(STEPS):
            if version:
                _keep_a_copy(db, path, version)
            _bring_up_to_date(db, version)
        db.execute("PRAGMA journal_mode = WAL")
        db.execute("PRAGMA synchronous = FULL")
        db.execute("PRAGMA foreign_keys = ON")
        return db
    except (sqlite3.Error, OSError) as error:
        if db:
            db.close()
        raise AeError(f"Can't open {path}: {error}", "Nothing in it was changed.") from error


def _first_look(path: Path) -> tuple[sqlite3.Connection, int]:
    """The database and its version. Windows may still be letting go of one killed just now."""
    end = time.monotonic() + PATIENCE
    while True:
        # Each thread has its turn: see `Store`. Nothing is begun or saved unless we say so.
        db = sqlite3.connect(path, isolation_level=None, check_same_thread=False)
        db.row_factory = sqlite3.Row
        try:
            return db, _version(db, path)
        except BaseException as error:
            db.close()
            if not isinstance(error, sqlite3.OperationalError) or time.monotonic() > end:
                raise
        time.sleep(0.05)


def _version(db: sqlite3.Connection, path: Path) -> int:
    """How many steps it has had. 0 is a new one. Refuses any that isn't for this ae."""
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if db.execute("PRAGMA application_id").fetchone()[0] != OURS:
        if version or db.execute("SELECT 1 FROM sqlite_master").fetchone():
            raise AeError(f"{path} isn't ae's.", "Move it away and try again.")
        return 0
    if version > len(STEPS):
        raise AeError(f"{path} was saved by a newer ae.", "Upgrade ae and try again.")
    return version


def keep_a_copy(db: sqlite3.Connection, path: Path) -> Path:
    """A copy of all of it, as it is now, for before something is deleted. Where it is."""
    try:
        return _keep_a_copy(db, path, len(STEPS))
    except (sqlite3.Error, OSError) as error:
        raise AeError(f"Couldn't keep a copy of {path}: {error}", "Nothing was deleted.") from error


def _keep_a_copy(db: sqlite3.Connection, path: Path, version: int) -> Path:
    folder = path.parent / "older"
    folder.mkdir(exist_ok=True, mode=0o700)
    half = folder / "half"
    if half.exists():  # from a copy that was stopped
        half.unlink()
    copy = sqlite3.connect(half)
    try:
        db.backup(copy)
    finally:
        copy.close()
    now = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    made = folder / f"{path.stem}-{version}-{now}.db"
    os.replace(half, made)
    return made


def _bring_up_to_date(db: sqlite3.Connection, version: int) -> None:
    """All of it or nothing."""
    db.execute("BEGIN IMMEDIATE")
    try:
        for step in STEPS[version:]:
            for statement in step:
                if isinstance(statement, str):
                    db.execute(statement)
                else:
                    statement(db)
        db.execute(f"PRAGMA application_id = {OURS}")
        db.execute(f"PRAGMA user_version = {len(STEPS)}")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
