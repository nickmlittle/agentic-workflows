"""How the last night is judged (`scripts/checks/night.py`). One that failed, or never came, may not look well."""

import datetime
import re
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

CHECKS = Path(__file__).resolve().parents[2] / "scripts" / "checks"
sys.path.insert(0, str(CHECKS))  # as when it's run by itself
night = runpy.run_path(str(CHECKS / "night.py"))
sys.path.remove(str(CHECKS))
WELL, FAILED, NO_MACHINE, GOING, NONE = (night[name] for name in ("WELL", "FAILED", "NO_MACHINE", "GOING", "NONE"))
MAC, TIMING = "Everything / Tests (macOS, Python 3.13)", "Everything / Timing (macos-latest)"
NOW = datetime.datetime(2026, 3, 4, 8, tzinfo=datetime.timezone.utc)  # in the morning. The night began at 22:17


def job(name="Everything / Tests", conclusion="success", ran=True):
    return {"name": name, "conclusion": conclusion, "steps": [{"name": "Tests"}] if ran and conclusion != "skipped" else []}


PASSED = [job("Is it due?"), job(), job("Everything / Mac")]
A_TEST_FAILED = [job("Is it due?"), job(), job("Everything / Mac", "failure")]
OUT_OF_TIME = [job("Is it due?"), job(), job("Everything / Mac", "cancelled")]
NO_MAC = [job("Is it due?"), job(), job(MAC, "cancelled", ran=False), job(TIMING)]
MAC_RAN, MAC_FAILED = ([*NO_MAC[:2], job(MAC, how)] for how in ("success", "failure"))
NO_WINDOWS = [job("Is it due?"), job("Everything / Tests (Windows)", "cancelled", ran=False), job(MAC, "cancelled", ran=False)]
NO_MAC_AND_FAILED = [job("Is it due?"), job(conclusion="failure"), job(MAC, "cancelled", ran=False)]
NOT_DUE = [job("Is it due?"), job("Everything", "skipped")]
COULD_NOT_SAY = [job("Is it due?", "failure"), job("Everything", "skipped")]


def runs(*given):
    """The newest first, as (hours ago, commit, its jobs or None while it's going)."""
    made = [{"id": len(given) - number, "status": "in_progress" if jobs is None else "completed", "head_sha": commit,
             "jobs": jobs, "html_url": "there", "conclusion": "success",
             "created_at": (NOW - datetime.timedelta(hours=ago)).strftime("%Y-%m-%dT%H:%M:%SZ")}
            for number, (ago, commit, jobs) in enumerate(given)]
    return made, lambda run: run["jobs"]


@pytest.mark.parametrize("given, kind", [
    ([(9, "a", PASSED)], WELL),
    ([(1, "a", PASSED)], WELL),  # seven hours late
    ([(9, "a", A_TEST_FAILED)], FAILED),
    ([(9, "a", OUT_OF_TIME)], FAILED),
    ([(9, "a", NO_WINDOWS)], NO_MACHINE),
    ([(9, "a", NO_MAC)], night["NO_MAC"]),
    ([(9, "a", NO_MAC_AND_FAILED)], FAILED),
    ([], NONE),
    ([(11, "a", PASSED)], NONE),  # by hand, in the evening before it
    ([(33, "a", PASSED)], NONE),  # the night before went well, and the last one never came
    ([(1, "b", None), (9, "a", A_TEST_FAILED)], FAILED),  # another has begun, and isn't over
    ([(1, "b", None)], GOING),
    ([(1, "b", None), (33, "a", PASSED)], GOING),
    ([(3, "a", PASSED), (9, "a", NO_MAC)], WELL),
    ([(3, "a", PASSED), (9, "a", A_TEST_FAILED)], WELL),  # once more by hand
    ([(9, "a", [])], FAILED),  # the workflow itself is broken
    ([(9, "a", [job("Is it due?")])], FAILED),
    ([(9, "a", COULD_NOT_SAY)], FAILED),
    ([(5, "a", NOT_DUE), (9, "a", A_TEST_FAILED)], FAILED),  # the later one had nothing to do, which isn't well
    ([(5, "a", NOT_DUE), (29, "a", NOT_DUE), (80, "a", A_TEST_FAILED)], FAILED),
    ([(5, "a", NOT_DUE), (80, "a", PASSED)], WELL),  # main hasn't changed since
    ([(5, "b", NOT_DUE), (80, "a", PASSED)], GOING),
])
def test_how_the_last_night_went(given, kind):
    said, names, run = night["last_night"](*runs(*given), NOW)
    assert said == kind and bool(names) == (kind in (FAILED, NO_MACHINE, night["NO_MAC"]))
    words = night["in_words"](said, names, run)
    assert ("went well" in words) == (kind in (WELL, night["NO_MAC"]))
    assert all(name in words for name in names)


@pytest.mark.parametrize("now, day", [((4, 8, 0), 3), ((4, 4, 17), 3), ((4, 4, 16), 2), ((4, 23, 59), 3), ((5, 1, 0), 3)])
def test_it_goes_by_the_last_night_that_had_time_to_begin(now, day):
    day_now, hour, minute = now
    began = night["should_have_begun"](datetime.datetime(2026, 3, day_now, hour, minute, tzinfo=datetime.timezone.utc))
    assert (began.day, began.hour, began.minute) == (day, 22, 17)


def test_the_first_time_of_a_night_is_the_one_in_the_workflow():
    text = (Path(__file__).resolve().parents[2] / ".github" / "workflows" / "nightly.yml").read_text(encoding="utf-8")
    assert re.search(r'cron: "(\d+) (\d+) \* \* \*"', text).groups() == (str(night["FIRST"].minute), str(night["FIRST"].hour))


@pytest.mark.parametrize("given, due", [
    ([], True), ([(9, "b", PASSED)], True), ([(9, "a", PASSED)], False), ([(9, "a", None)], False),
    ([(9, "a", A_TEST_FAILED)], False), ([(9, "a", NO_WINDOWS)], True), ([(5, "a", NOT_DUE), (9, "a", PASSED)], False),
    ([(9, "a", NO_MAC)], False), ([(11, "a", NO_MAC)], True),  # tried again the next night, and not in the same one
    ([(5, "a", NOT_DUE)], True),
])
def test_a_commit_has_one_night_unless_only_a_machine_was_missing(given, due):
    assert night["is_due"]("a", *runs(*given), NOW) == due


def test_a_night_is_put_off_by_an_earlier_one_and_never_by_itself_or_a_later_one():
    three = runs((0, "a", None), (0, "a", None), (0, "a", None))
    assert [night["is_due"]("a", *three, NOW, own=own) for own in ("1", "2", "3")] == [True, False, False]


@pytest.mark.parametrize("given, may", [
    ([(9, "a", PASSED)], True), ([(90, "a", PASSED)], True), ([(9, "b", PASSED)], False), ([], False),
    ([(9, "a", NO_MAC)], False), ([(9, "a", A_TEST_FAILED)], False), ([(9, "a", None)], False), ([(9, "a", NOT_DUE)], False),
    ([(3, "a", A_TEST_FAILED), (9, "a", PASSED)], False), ([(3, "a", NOT_DUE), (9, "a", PASSED)], True)])
def test_only_a_commit_that_passed_all_of_it_can_be_released(given, may):
    assert night["of"]("a", *runs(*given))[0] == may


def checked(whole=140, linux=45, windows=95, conclusion="success"):
    """A run of the checks on main, with how long it, and the tests in it, took."""
    def after(seconds):
        return (NOW + datetime.timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def ran(name, seconds):
        steps = [{"name": "Tests", "conclusion": "success", "started_at": after(9), "completed_at": after(9 + seconds)}] if seconds else []
        return {"name": name, "conclusion": "success", "completed_at": after(9 + seconds), "steps": steps}

    jobs = [ran("Checks", linux), ran("Windows / 1/4", windows and 5), ran("Windows / 2/4", windows),
            {"name": "Install", "conclusion": "skipped", "completed_at": after(50), "steps": []},
            {"name": "Main is fine", "conclusion": conclusion, "completed_at": after(whole), "steps": []}]
    return {"status": "completed", "conclusion": conclusion, "head_sha": "a", "html_url": "there", "created_at": after(-999),
            "run_started_at": after(0), "jobs": jobs}


@pytest.fixture
def github(monkeypatch):
    """What GitHub says of the nights there were, how main and the last release are, and how long main took."""
    def has(*given, main="success", release="success", took=()):
        class Then(datetime.datetime):
            @classmethod
            def now(cls, zone):
                return NOW

        nights, _ = runs(*given)
        others = {name: [{"status": "in_progress", "conclusion": None, "head_sha": "b", "html_url": "there"},
                         {"status": "completed", "conclusion": how, "head_sha": "a", "html_url": "there", "jobs": []}]
                  for name, how in (("checks", main), ("release", release))}
        others["checks"] += [checked(*one) for one in took]
        told = night["main"].__globals__
        monkeypatch.setitem(told, "datetime", SimpleNamespace(datetime=Then, timezone=datetime.timezone, timedelta=datetime.timedelta))
        monkeypatch.setitem(told, "runs_of", lambda workflow, where="": {"nightly": nights, **others}[workflow])
        monkeypatch.setitem(told, "jobs_of", lambda run: run["jobs"])

    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    return has


@pytest.mark.parametrize("given, code", [
    ([(9, "a", PASSED)], 0), ([(9, "a", A_TEST_FAILED)], 1), ([(9, "a", NO_WINDOWS)], 1), ([(9, "a", NO_MAC)], 0), ([(9, "a", None)], 1), ([], 1)])
def test_only_a_good_night_is_green_on_main(github, given, code):
    github(*given)
    assert night["main"]([]) == code


@pytest.mark.parametrize("red", ["main", "release"])
def test_it_says_too_if_main_or_a_release_is_red(github, capsys, red):
    github((9, "a", PASSED), **{red: "failure"})
    assert night["main"]([]) == 1 and "RED" in capsys.readouterr().out


SLOW = (181,)


@pytest.mark.parametrize("took, says", [
    ([()] * 5, ""), ([SLOW] * 2, ""),  # too few to tell
    ([SLOW] * 3, "take 181 seconds, and may take 180"), ([SLOW, SLOW, (), (), ()], ""), ([SLOW, (), SLOW, (), SLOW], "181"),
    ([()] * 3 + [SLOW] * 9, ""),  # it's mended
    ([(140, 61)] * 5, "61 of 60 seconds in Checks"), ([(140, 45, 121)] * 5, "121 of 120 seconds in Windows"),
    ([(400, 0, 0)] * 4 + [()] * 3, ""),  # documents, where no test ran
    ([(400, 45, 200, "failure")] * 3 + [()] * 2, "400")])  # those that failed for another reason count too
def test_checks_that_have_become_too_slow_end_up_as_a_ticket(github, capsys, took, says):
    github((9, "a", PASSED), took=took)
    assert night["main"]([]) == (1 if says else 0)
    said = capsys.readouterr().out
    assert says in said and ("ae ticket new" in said) == bool(says)


@pytest.mark.parametrize("given, red", [
    ([(9, "a", NO_MAC), (33, "b", NO_MAC)], False),
    ([(9, "a", NO_MAC), (10, "a", NO_MAC), (33, "b", NO_MAC)], False),  # twice in one night
    ([(9, "a", NO_MAC), (33, "b", NO_MAC), (57, "c", NO_MAC)], True),
    ([(9, "a", NO_MAC), (33, "b", NOT_DUE), (57, "c", NO_MAC), (81, "d", NO_MAC)], True),
    ([(9, "a", NO_MAC), (33, "b", MAC_RAN), (57, "c", NO_MAC), (81, "d", NO_MAC)], False)])
def test_what_had_no_mac_is_said_and_is_red_after_three_nights(github, capsys, given, red):
    github(*given)
    assert night["main"]([]) == (1 if red else 0)
    said = capsys.readouterr().out
    assert f"didn't run:\n- {MAC}" in said and TIMING not in said and ("No Mac for 3 nights" in said) == red


@pytest.mark.parametrize("since", [
    [(9, "b", NO_MAC)], [(7, "a", NO_MAC)], [(5, "a", NOT_DUE), (9, "a", NO_MAC)], [(9, "c", NO_MAC), (33, "b", NO_MAC)],
    [(9 + 24 * n, "b", NO_MAC) for n in range(4)]])
def test_what_failed_on_a_mac_stays_red_until_it_passes_on_one(github, capsys, since):
    for how in (MAC_FAILED, [*NO_MAC[:2], job(MAC, "cancelled")]):  # the last ran out of time
        github(*since, (120, "a", how))
        assert night["main"]([]) == 1 and f"{MAC} FAILED when it last had a Mac, on a: there" in capsys.readouterr().out
    github((9, "c", NO_MAC), (33, "b", MAC_RAN), (57, "a", MAC_FAILED))
    assert night["main"]([]) == 0


def test_how_the_night_went_is_said_also_if_github_does_not_answer_the_rest(github, capsys, monkeypatch):
    github((9, "a", PASSED), took=[()] * 5)
    monkeypatch.setitem(night["main"].__globals__, "too_slow", lambda *_: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        night["main"]([])
    assert "went well" in capsys.readouterr().out


def test_what_runs_on_a_mac_is_known_by_its_name():
    text = (CHECKS.parents[1] / ".github" / "workflows" / "everything.yml").read_text(encoding="utf-8")
    names = [MAC, TIMING, "Everything / Install / macos-latest, usual places"]
    assert all(night["on_a_mac"](job(name)) for name in names) and not night["on_a_mac"](job("Everything / Install / windows-latest"))
    assert "Tests (macOS, Python ${{" in text and "Timing (${{ matrix.os }})" in text


@pytest.mark.parametrize("event, due", [("schedule", "no"), ("workflow_dispatch", "yes")])
def test_by_hand_there_is_a_night_whatever_there_was_before(github, monkeypatch, tmp_path, event, due):
    github((9, "a", PASSED))
    for name, value in (("GITHUB_EVENT_NAME", event), ("GITHUB_SHA", "a"), ("GITHUB_OUTPUT", str(tmp_path / "told"))):
        monkeypatch.setenv(name, value)
    assert night["main"](["due"]) == 0 and (tmp_path / "told").read_text() == f"due={due}\n"
