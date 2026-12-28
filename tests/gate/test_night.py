"""How the last night is judged (`scripts/checks/night.py`). One that failed, or never came, may not look well."""

import datetime
import runpy
from pathlib import Path

import pytest

night = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts" / "checks" / "night.py"))
WELL, FAILED, NO_MACHINE, NONE = (night[name] for name in ("WELL", "FAILED", "NO_MACHINE", "NONE"))
NOW = datetime.datetime(2026, 3, 4, 8, tzinfo=datetime.timezone.utc)


def job(name="Everything / Tests", conclusion="success", ran=True):
    return {"name": name, "conclusion": conclusion, "steps": [{"name": "Tests"}] if ran and conclusion != "skipped" else []}


PASSED = [job("Is it due?"), job(), job("Everything / Mac")]
A_TEST_FAILED = [job("Is it due?"), job(), job("Everything / Mac", "failure")]
OUT_OF_TIME = [job("Is it due?"), job(), job("Everything / Mac", "cancelled")]
NO_MAC = [job("Is it due?"), job(), job("Everything / Mac", "cancelled", ran=False)]
NOT_DUE = [job("Is it due?"), job("Everything", "skipped")]


def runs(*given):
    """The newest first, as (hours ago, commit, its jobs or None while it's going)."""
    made = [{"id": number, "status": "completed" if jobs else "in_progress", "head_sha": commit, "jobs": jobs, "html_url": "there",
             "created_at": (NOW - datetime.timedelta(hours=ago)).strftime("%Y-%m-%dT%H:%M:%SZ")}
            for number, (ago, commit, jobs) in enumerate(given, 1)]
    return made, lambda run: run["jobs"]


@pytest.mark.parametrize("given, kind", [
    ([(9, "a", PASSED)], WELL),
    ([(9, "a", A_TEST_FAILED)], FAILED),
    ([(9, "a", OUT_OF_TIME)], FAILED),
    ([(9, "a", NO_MAC)], NO_MACHINE),
    ([], NONE),
    ([(40, "a", PASSED)], NONE),
    ([(1, "b", None), (9, "a", A_TEST_FAILED)], FAILED),  # another has begun, and isn't over
    ([(1, "b", None)], NONE),
    ([(3, "a", PASSED), (9, "a", NO_MAC)], WELL),
    ([(5, "a", NOT_DUE), (9, "a", A_TEST_FAILED)], FAILED),  # the later one had nothing to do, which isn't well
    ([(5, "a", NOT_DUE), (29, "a", NOT_DUE), (80, "a", A_TEST_FAILED)], FAILED),
    ([(5, "a", NOT_DUE), (80, "a", PASSED)], WELL),  # main hasn't changed since
    ([(5, "b", NOT_DUE), (80, "a", PASSED)], NONE),
])
def test_how_the_last_night_went(given, kind):
    said, names, run = night["last_night"](*runs(*given), NOW)
    assert said == kind and bool(names) == (kind in (FAILED, NO_MACHINE))
    words = night["in_words"](said, names, run)
    assert ("went well" in words) == (kind == WELL)
    assert ("Everything / Mac" in words) == (kind in (FAILED, NO_MACHINE))


@pytest.mark.parametrize("given, due", [
    ([], True), ([(9, "b", PASSED)], True), ([(9, "a", PASSED)], False), ([(9, "a", None)], False),
    ([(9, "a", A_TEST_FAILED)], False), ([(9, "a", NO_MAC)], True), ([(5, "a", NOT_DUE), (9, "a", PASSED)], False),
    ([(5, "a", NOT_DUE)], True),
])
def test_a_commit_has_one_night_unless_only_a_machine_was_missing(given, due):
    assert night["is_due"]("a", *runs(*given)) == due


def test_a_night_is_not_put_off_by_itself():
    assert night["is_due"]("a", *runs((0, "a", None)), own="1")
