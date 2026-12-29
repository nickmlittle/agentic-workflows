"""How far a run of the tests is, by what they print. It's a stranger's text: only numbers come out of it, and a wrong
one is worse than none. What pytest prints here is copied from the real one."""

import pytest

from ae.rules.counting import Counting

ROW = "." * 72
XDIST = ["=" * 29 + " test session starts " + "=" * 30, "created: 3/3 workers", "3 workers [400 items]", ""]


def far(lines, before=(), said=""):
    counting = Counting()
    for line in lines:
        counting.hear(line)
    found = counting.far(before, said)
    return found and (found.n, found.all, found.about)


@pytest.mark.parametrize("lines, before, said, found", [
    # pytest with -n, which prints its dots without the files
    ([*XDIST, f"{ROW} [ 18%]", f"{ROW} [ 36%]"], (), "", (144, 400, False)),
    # Until there's a line with a result nobody knows whether ae can read this one's
    ([*XDIST], (), "", None),
    ([XDIST[0], "collected 150 items", "", "tests/test_a.py ....", "tests/test_b.py ......"], (150,), "", None),  # its classic look
    ([XDIST[0], "collected 150 items", "", "tests/test_a.py hello", ".hello", "."], (150,), "", None),  # -s
    ([*XDIST, f"{ROW} [ 18%]", "ok 3 - a", "1..9", f"{ROW} [ 36%]"], (), "", (144, 400, False)),  # printed by a test
    # A test that ran again counts once
    ([*XDIST, "R" + ROW[1:] + " [ 18%]"], (), "", (71, 400, False)),
    ([XDIST[0], "collected 4 items", "t.py::test_a RERUN [ 25%]", "t.py::test_a PASSED [ 25%]"], (), "", (1, 4, False)),
    # A row that ae can't read, among those it can
    ([*XDIST, f"{ROW} [ 18%]", "," * 71 + "u [ 36%]", f"{ROW} [ 54%]"], (), "", None),
    ([f"{ROW[1:]}, [ 18%]", f"{ROW} [ 36%]"], (400,), "", None),
    ([*XDIST, "F.s" + "." * 69 + " [ 18%]"], (400,), "", (72, 400, False)),
    # Its total is what's there now, whatever the last run had
    ([*XDIST, f"{ROW} [ 18%]"], (380,), "380 passed", (72, 400, False)),
    # one after the other, by file
    ([XDIST[0], "collected 400 items", "", "tests/test_a.py . [  0%]", f"{ROW} [ 18%]"], (), "", (73, 400, False)),
    ([XDIST[0], "collected 410 items / 10 deselected / 400 selected", "tests/test_a.py .... [  1%]"], (), "", (4, 400, False)),
    # -v
    ([XDIST[0], "collecting ... collected 4 items", "tests/test_a.py::test_a[a b] PASSED [ 25%]",
      "tests/test_a.py::test_b SKIPPED (no Node) [ 50%]"], (), "", (2, 4, False)),
    ([*XDIST[:2], "2 workers [4 items]", "tests/test_a.py::test_a ", "[gw1] [ 25%] PASSED tests/test_a.py::test_a "], (), "", (1, 4, False)),
    # -q says no total, so that's from the last run
    ([f"{ROW} [ 18%]"], (400,), "", (72, 400, True)),
    ([f"{ROW} [ 18%]"], (), "400 passed in 3s", (72, 400, True)),
    ([f"{ROW} [ 18%]"], (), "", None),
    ([f"{ROW} [ 72%]"], (400,), "", None),  # there are far fewer now
    # Its own percentage says otherwise, so something else printed dots, or nobody knows what
    ([*XDIST, f"{ROW} [ 72%]"], (), "", None),
    # Escapes for colours
    ([*XDIST, f"\x1b[32m.\x1b[0m\x1b[32m{ROW[1:]}\x1b[0m\x1b[32m [ 18%]\x1b[0m"], (), "", (72, 400, False)),
    ([*XDIST, "\x1b[32m.\x1b[0m" * 72 + "\x1b[32m [ 18%]\x1b[0m"], (), "", (72, 400, False)),  # each dot with its own
    # TAP
    (["1..4", "ok 1 adds", "not ok 2 takes away"], (), "", (2, 4, False)),  # as bats says it
    (["1..4", "ok 1 a", "ok 2 b", "ok 3 c", "ok 4 d", "1..6", "ok 1 a", "ok 2 b"], (4, 6), "", (6, 10, False)),
    (["ok 1 - a", "ok 2 - b", "1..2", "ok 1 - c"], (2, 5), "", (3, 7, True)),  # as Node says it
    (["TAP version 13", "ok 1 - a day", "not ok 2 - a year", "    ok 7 - inside of one"], (612,), "", (2, 612, True)),
    (["1..4", "ok 1 - a day"], (), "", (1, 4, False)),
    (["ok 1 - a day"], (), "", None),
    (["ok 306 - a day"], (), "# tests 612\n# pass 612", (306, 612, True)),
    (["ok 700 - a day"], (612,), "", None),  # more than there were
    (["ok 3 packages installed"], (612,), "", None),
    # vitest says it for each file
    ([" ✓ src/a.test.ts (12 tests) 30ms", " ❯ src/b.test.ts (3 tests | 1 failed) 5ms"], (30,), "", (15, 30, True)),
    ([" ✓ src/a.test.ts (12 tests) 30ms", " ↓ src/b.test.ts (3 tests | 3 skipped)"], (30,), "", (15, 30, True)),
    # A count that they print themselves. Other things count too, so it has to be about as many as before
    (["✓ one", "[300/616] shop"], (), "612 passed", (300, 616, False)),
    (["( 300/616) shop", "something else 3/4"], (612,), "", (300, 616, False)),
    (["[300/616]", "Compiling (3/10)"], (612,), "", (300, 616, False)),
    (["[300/616]"], (), "", None),
    (["[1/4] Resolving packages", "[2/4] Fetching packages"], (612,), "", None),
    (["On 3/4/2026, and [9/3]"], (6,), "", None),
    ([], (612,), "", None),
    (["212 of 4433 tests have run, says a test", "x" * 100_000, "[" * 5_000], (4433,), "4433 passed", None),
])
def test_how_far_it_is(lines, before, said, found):
    assert far(lines, before, said) == found


def test_two_suites_one_after_the_other_are_one_count():
    """So the bar doesn't fill up twice. How many the second has is from the last run, until it says so itself."""
    first = [XDIST[0], "2 workers [100 items]", "." * 72 + " [ 72%]", "." * 28 + " " * 44 + " [100%]"]
    assert far(first[:3], (100, 50)) == (72, 150, True)
    first.append("=" * 20 + " 100 passed in 1.2s " + "=" * 20)
    assert far(first, (100, 50)) == (100, 150, True)
    second = [*first, XDIST[0], "2 workers [60 items]", "." * 30 + " [ 50%]"]
    assert far(second, (100, 50)) == (130, 160, False)


def test_what_a_failed_test_had_printed_counts_for_nothing():
    """After the dots pytest shows it, and it can have anything in it: also what another pytest said."""
    run = [XDIST[0], "2 workers [100 items]", "." * 71 + "F [ 72%]", "." * 28 + " [100%]",
           "=" * 30 + " FAILURES " + "=" * 30, *XDIST, f"{ROW} [ 18%]", "ok 1 - a day", "[5/90]"]
    assert far(run, (100,)) == (100, 100, False)


def test_at_its_end_a_suite_says_itself_how_many_ran():
    """So one that ae couldn't follow is right from then on."""
    first = [XDIST[0], "collected 150 items", "tests/test_a.py ...."]
    assert far(first, (150, 50)) is None
    assert far([*first, "=== 148 passed, 2 skipped, 3 warnings in 1.50s ==="], (150, 50)) == (150, 200, True)
    assert far([*first, "=== 3 passed, 1 failed in 1.50s ==="], (150, 50)) == (4, 200, True)


def test_the_end_of_another_run_that_a_failed_test_had_printed_is_not_its_own():
    run = [XDIST[0], "2 workers [100 items]", "." * 71 + "F [ 72%]", "." * 28 + " [100%]", "=" * 30 + " FAILURES " + "=" * 30,
           "=== 1 passed in 0.10s ===", "[gw0] [ 50%] PASSED x", "ok 1 - a", "=== 1 failed, 99 passed in 1.00s ==="]
    assert far(run[:-1], (100, 50)) == (100, 150, True) == far(run, (100, 50))


def test_what_a_run_had_is_kept_for_the_next_one():
    counting = Counting()
    for line in [*XDIST, f"{ROW} [ 18%]"]:
        counting.hear(line)
    assert counting.had() == (400,)
    counting = Counting()
    for line in [f"{ROW} [ 90%]", "." * 8 + " [100%]", "80 passed in 1s"]:
        counting.hear(line)
    assert counting.had() == (80,)
    assert Counting().had() == ()
