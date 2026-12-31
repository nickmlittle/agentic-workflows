"""The health of a project: its tests, what its time goes to, and when ae says something about that."""

import datetime

import pytest
from test_service_times import a_day, clock, of, path, store  # noqa: F401
from test_service_work import World, propose

from ae.errors import AeError
from ae.rules import health as rules
from ae.service import health, times


@pytest.mark.parametrize("runs, said", [
    ([40] * 15 + [60] * 5, (40, 60)),
    ([40] * 15 + [59] * 5, None),  # not half as long again
    ([40] * 19 + [400], None),  # one slow run
    ([40] * 16 + [400] * 4, None),  # one of the five was as before
    ([40] * 15 + [41, 60, 60, 61, 900], (40, 60)),  # the middle one counts
    ([40] * 15 + [41, 41, 41, 900, 900], None),
    ([40] * 5 + [90] * 5, (40, 90)), ([40] * 4 + [90] * 5, None),  # too few to compare with
    ([90] * 5, None), ([], None), ([40] * 5 + [90] * 20, None),  # it's how it is by now
    ([10] * 30 + [40] * 15 + [50] * 5, None),  # only the last twenty
])
def test_the_tests_got_slower_only_if_the_last_five_runs_say_so(runs, said):
    assert rules.got_slower(runs) == said


@pytest.mark.parametrize("runs, limit, said", [
    ([61] * 5, 60, 61), ([60] * 5, 60, None), ([61] * 4, 60, None), ([50, 50, 50, 400, 400], 60, None), ([61] * 5, None, None),
])
def test_the_owners_limit_is_passed_by_the_middle_of_five(runs, limit, said):
    assert rules.over_limit(runs, limit) == said


def test_busy_only_if_that_is_what_is_new():
    assert rules.were_busy([False] * 5 + [True, True, True, False, False])
    assert not rules.were_busy([False] * 5 + [True, True, False, False, False])
    assert not rules.were_busy([True] * 10)


def a_piece(building, tests):
    return {**dict.fromkeys(rules.PARTS, 0.0), "building": building, "tests": tests}


def test_more_tests_than_building_takes_ten_pieces_and_most_of_them():
    assert rules.more_than_building([a_piece(10, 11)] * 10)
    assert not rules.more_than_building([a_piece(10, 11)] * 9)
    assert not rules.more_than_building([a_piece(10, 10)] * 10)
    assert not rules.more_than_building([a_piece(10, 5)] * 9 + [a_piece(10, 900)])  # only one of them


def test_each_moment_counts_once_and_all_of_it_is_the_whole():
    got = rules.share((0, 100), [("tests", [(10, 20)]), ("building", [(5, 40), (30, 50)]), ("tests", [(45, 60)]), ("owner", [(-9, 5), (90, 200)])])
    assert got == {"building": 35, "reviews": 0, "tests": 20, "owner": 15, "waiting": 0, "rest": 30}
    assert sum(got.values()) == 100


def test_what_is_left_without_others():
    assert rules.without([(0, 10), (20, 30)], [(25, 26), (2, 4), (3, 5), (9, 21)]) == [(0, 2), (5, 9), (21, 25), (26, 30)]


# From ae's own records


@pytest.mark.usefixtures("asks_first")
def test_the_numbers_are_those_of_the_table(store, a_day):  # noqa: F811
    (garden,) = store.state()["projects"]
    got = health.of(store, garden["id"])
    table = [float(one["seconds"]) for one in of(a_day, "checks", how="passed", project="Garden")]
    assert [one["seconds"] for one in got["runs"]] == table == [300, 300]
    assert (got["middle"], got["average"]) == (300, 300)
    (whole,) = of(a_day, "work", ticket="14")
    minutes = {part: seconds / 60 for part, seconds in got["share"].items()}
    assert minutes == {"building": 24, "reviews": 10, "tests": 11, "owner": 40, "waiting": 8, "rest": 3}
    assert sum(minutes.values()) * 60 == float(whole["seconds"]) and got["pieces"] == 1  # the other one isn't merged
    assert got["says"] == [] and got["limit"] is None


def test_an_agent_that_waits_for_a_yes_is_not_building(store, clock):  # noqa: F811
    rows = [
        {"kind": "turn", "agent": "builder", "began": "2027-03-01T09:00:00.000Z", "ended": "2027-03-01T10:00:00.000Z"},
        {"kind": "step", "what": "tests", "began": "2027-03-01T09:10:00.000Z", "ended": "2027-03-01T09:30:00.000Z"},
        {"kind": "question", "what": "question", "agent": "builder", "began": "2027-03-01T09:10:00.000Z", "ended": "2027-03-01T09:25:00.000Z"},
        {"kind": "question", "what": "held", "note": times.BY_ITSELF, "began": "2027-03-01T10:00:00.000Z", "ended": "2027-03-01T10:05:00.000Z"},
    ]
    rows = [{**dict.fromkeys(times.COLUMNS, ""), **one} for one in rows]
    got = rules.share((times.moment("2027-03-01T09:00:00.000Z"), times.moment("2027-03-01T10:10:00.000Z")), health._layers(rows))
    assert {part: seconds / 60 for part, seconds in got.items()} == {
        "building": 40, "reviews": 0, "tests": 5, "owner": 15, "waiting": 5, "rest": 5}


def ran(store, clock, project, runs, how="passed"):  # noqa: F811
    """One after the other, each this many seconds."""
    for seconds in runs:
        ran.minute += 20
        clock.at(f"0:{ran.minute}")
        one = store.begins("checks", project=project)
        clock.at(f"0:{ran.minute}:{seconds}")
        store.over(one, how)


@pytest.fixture
def garden(store):  # noqa: F811
    ran.minute = 0
    return store.make_project("Garden")["project"]["id"]


def test_five_slow_runs_are_said_and_one_is_not(store, clock, garden):  # noqa: F811
    ran(store, clock, garden, [40] * 8 + [90])
    assert health.of(store, garden)["says"] == []
    ran(store, clock, garden, [1, 1], how="failed")  # that says nothing about how long they take
    ran(store, clock, garden, [90] * 4)
    got = health.of(store, garden)
    assert got["says"] == [{"what": "slower", "was": 40, "now": 90, "busy": False}]
    assert (len(got["runs"]), got["middle"], got["average"]) == (13, 40, (8 * 40 + 5 * 90) / 13)


def test_it_says_that_other_tests_went_on_too(store, clock, garden):  # noqa: F811
    shed = store.make_project("Shed")["project"]["id"]
    ran(store, clock, garden, [40] * 5)
    for _ in range(5):
        ran.minute += 20
        clock.at(f"0:{ran.minute}")
        mine, other = store.begins("checks", project=garden), store.begins("checks", project=shed)
        clock.at(f"0:{ran.minute}:90")
        store.over(mine, "passed"), store.over(other, "failed")
    assert health.of(store, garden)["says"][0]["busy"] is True
    assert health.of(store, shed) == {"runs": [], "limit": None, "says": [], "pieces": 0, "share": dict.fromkeys(rules.PARTS, 0)}


def test_a_limit_is_the_projects_own_and_can_be_taken_away(store, clock, garden):  # noqa: F811
    shed = store.make_project("Shed")["project"]["id"]
    ran(store, clock, garden, [70] * 5)
    health.set_limit(store, garden, 90)
    assert health.of(store, garden)["says"] == []
    health.set_limit(store, garden, 60)
    got = health.of(store, garden)
    assert got["limit"] == 60 and got["says"] == [{"what": "limit", "now": 70}]
    assert store.test_limit(shed) is None
    health.set_limit(store, garden, 0)
    assert health.of(store, garden)["limit"] is None
    for wrong in (-1, rules.LONGEST + 1):
        with pytest.raises(AeError):
            health.set_limit(store, garden, wrong)


def test_two_projects_of_one_name_are_kept_apart(store, clock, garden):  # noqa: F811
    ran(store, clock, garden, [40] * 5 + [90] * 5)
    other = store.make_project("Garden")["project"]["id"]
    assert health.of(store, garden)["says"] and health.of(store, other)["runs"] == []


def merges(store, clock, chat, day, ends="12:00", turn="lost"):  # noqa: F811
    """A piece of work with an hour of building, in which half was the agent's own tests."""
    def at(text):
        clock.at(text)
        clock.now += datetime.timedelta(days=day)
    at("9:00")
    task = propose(store, chat, ticket=str(day))["id"]
    store.answer(store.ask_about(task, "work")["id"], ["yes"])
    store.placed(task, f"/garden-{day}", f"{day}-gate", World().sha)
    building = store.start(task, World().sha)
    talk = store.begin_session(store.talk_of(building["id"])["id"], "claude")["id"]
    store.record(talk, {"kind": "began", "session": f"s{day}"})
    store.record(talk, {"kind": "turn_began"})
    store.record(talk, {"kind": "doing", "id": "1", "what": "run", "about": "make check"})
    at("9:30")
    store.record(talk, {"kind": "did", "id": "1", "worked": True, "output": ""})
    at("10:00")
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    at(ends)
    with store._change():
        store._db.execute("UPDATE task SET state = 'done', ended = ? WHERE id = ?", (clock(), task))
        if turn == "lost":
            store._db.execute("UPDATE span SET how = 'lost', ended = NULL WHERE kind = 'turn' AND session = ?", (talk,))


def test_what_a_designer_made_is_no_piece_that_was_built(store, clock, garden):  # noqa: F811
    chat = store.state()["conversations"][0]["id"]
    store.over(store.begins("ae"), "finished")
    clock.at("9:00")
    agreed = {"what": "The gate.", "count": 1, "right": [], "setup": "", "checks": "", "repo": "garden", "into": "main", "lands": "laptop"}
    task = store.ask_for_designs(chat, ticket="", title="The gate", agreed=agreed, agent={"tool": "claude", "model": "big", "effort": "high"})["id"]
    store.placed(task, "/garden-design", "design-the-gate", World().sha, "docs/drawings/design-the-gate")
    made = store.start(task, World().sha)
    clock.at("10:00")
    store.ended(made["id"], "finished", said={"summary": "It's drawn."})
    with store._change():
        store._db.execute("UPDATE task SET state = 'done', ended = ? WHERE id = ?", (clock(), task))
    assert health.of(store, garden)["pieces"] == 0


def test_work_with_times_that_nobody_knows_is_left_out_and_the_tests_of_an_older_one_are_not(store, clock, garden):  # noqa: F811
    chat = store.state()["conversations"][0]["id"]
    store.over(store.begins("ae"), "finished")
    for day in range(1, 11):
        merges(store, clock, chat, day, turn="kept")
    merges(store, clock, chat, 11)  # ae was killed in it
    merges(store, clock, chat, 12, ends="8:00", turn="kept")  # the clock was put back
    got = health.of(store, garden)
    assert got["pieces"] == 10
    assert {part: seconds / 3600 for part, seconds in got["share"].items() if seconds} == {"tests": 5, "building": 5, "rest": 20}
