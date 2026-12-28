"""How the last night is judged (`scripts/checks/night.py`). One that failed, or never came, may not look well."""

import datetime
import re
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

night = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts" / "checks" / "night.py"))
WELL, FAILED, NO_MACHINE, GOING, NONE = (night[name] for name in ("WELL", "FAILED", "NO_MACHINE", "GOING", "NONE"))
NOW = datetime.datetime(2026, 3, 4, 8, tzinfo=datetime.timezone.utc)  # in the morning. The night began at 22:17


def job(name="Everything / Tests", conclusion="success", ran=True):
    return {"name": name, "conclusion": conclusion, "steps": [{"name": "Tests"}] if ran and conclusion != "skipped" else []}


PASSED = [job("Is it due?"), job(), job("Everything / Mac")]
A_TEST_FAILED = [job("Is it due?"), job(), job("Everything / Mac", "failure")]
OUT_OF_TIME = [job("Is it due?"), job(), job("Everything / Mac", "cancelled")]
NO_MAC = [job("Is it due?"), job(), job("Everything / Mac", "cancelled", ran=False)]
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
    ([(9, "a", NO_MAC)], NO_MACHINE),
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
    assert said == kind and bool(names) == (kind in (FAILED, NO_MACHINE))
    words = night["in_words"](said, names, run)
    assert ("went well" in words) == (kind == WELL)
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
    ([(9, "a", A_TEST_FAILED)], False), ([(9, "a", NO_MAC)], True), ([(5, "a", NOT_DUE), (9, "a", PASSED)], False),
    ([(5, "a", NOT_DUE)], True),
])
def test_a_commit_has_one_night_unless_only_a_machine_was_missing(given, due):
    assert night["is_due"]("a", *runs(*given)) == due


def test_a_night_is_put_off_by_an_earlier_one_and_never_by_itself_or_a_later_one():
    three = runs((0, "a", None), (0, "a", None), (0, "a", None))
    assert [night["is_due"]("a", *three, own=own) for own in ("1", "2", "3")] == [True, False, False]


@pytest.mark.parametrize("given, may", [
    ([(9, "a", PASSED)], True), ([(90, "a", PASSED)], True), ([(9, "b", PASSED)], False), ([], False),
    ([(9, "a", NO_MAC)], False), ([(9, "a", A_TEST_FAILED)], False), ([(9, "a", None)], False), ([(9, "a", NOT_DUE)], False),
    ([(3, "a", A_TEST_FAILED), (9, "a", PASSED)], False), ([(3, "a", NOT_DUE), (9, "a", PASSED)], True)])
def test_only_a_commit_that_passed_all_of_it_can_be_released(given, may):
    assert night["of"]("a", *runs(*given))[0] == may


@pytest.fixture
def github(monkeypatch):
    """What GitHub says of the nights there were, and how main and the last release are."""
    def has(*given, main="success", release="success"):
        class Then(datetime.datetime):
            @classmethod
            def now(cls, zone):
                return NOW

        nights, _ = runs(*given)
        others = {name: [{"status": "in_progress", "conclusion": None, "head_sha": "b", "html_url": "there"},
                         {"status": "completed", "conclusion": how, "head_sha": "a", "html_url": "there"}]
                  for name, how in (("checks", main), ("release", release))}
        told = night["main"].__globals__
        monkeypatch.setitem(told, "datetime", SimpleNamespace(datetime=Then, timezone=datetime.timezone, timedelta=datetime.timedelta))
        monkeypatch.setitem(told, "runs_of", lambda workflow, where="": {"nightly": nights, **others}[workflow])
        monkeypatch.setitem(told, "jobs_of", lambda run: run["jobs"])

    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    return has


@pytest.mark.parametrize("given, code", [
    ([(9, "a", PASSED)], 0), ([(9, "a", A_TEST_FAILED)], 1), ([(9, "a", NO_MAC)], 1), ([(9, "a", None)], 1), ([], 1)])
def test_only_a_good_night_is_green_on_main(github, given, code):
    github(*given)
    assert night["main"]([]) == code


@pytest.mark.parametrize("red", ["main", "release"])
def test_it_says_too_if_main_or_a_release_is_red(github, capsys, red):
    github((9, "a", PASSED), **{red: "failure"})
    assert night["main"]([]) == 1 and "RED" in capsys.readouterr().out


@pytest.mark.parametrize("event, due", [("schedule", "no"), ("workflow_dispatch", "yes")])
def test_by_hand_there_is_a_night_whatever_there_was_before(github, monkeypatch, tmp_path, event, due):
    github((9, "a", PASSED))
    for name, value in (("GITHUB_EVENT_NAME", event), ("GITHUB_SHA", "a"), ("GITHUB_OUTPUT", str(tmp_path / "told"))):
        monkeypatch.setenv(name, value)
    assert night["main"](["due"]) == 0 and (tmp_path / "told").read_text() == f"due={due}\n"
