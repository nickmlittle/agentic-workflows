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
    ([*XDIST], (), "", (0, 400, False)),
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
    # TAP
    (["TAP version 13", "ok 1 - a day", "not ok 2 - a year", "    ok 7 - inside of one"], (612,), "", (2, 612, True)),
    (["1..4", "ok 1 - a day"], (), "", (1, 4, False)),
    (["ok 1 - a day"], (), "", None),
    (["ok 306 - a day"], (), "# tests 612\n# pass 612", (306, 612, True)),
    (["ok 700 - a day"], (612,), "", None),  # more than there were
    (["ok 3 packages installed"], (612,), "", None),
    # vitest says it for each file
    ([" ✓ src/a.test.ts (12 tests) 30ms", " ❯ src/b.test.ts (3 tests | 1 failed) 5ms"], (30,), "", (15, 30, True)),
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
