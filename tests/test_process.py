import sys

import pytest

from ae import process
from ae.errors import AeError


def test_gives_back_what_the_program_said_in_any_language():
    code = "import sys; sys.stdout.buffer.write('é—✓'.encode()); sys.exit(3)"

    done = process.run([sys.executable, "-c", code])

    assert (done.returncode, done.stdout) == (3, "é—✓")


def test_passes_text_in_and_runs_in_the_folder(tmp_path):
    code = "import os, sys; print(os.getcwd()); print(ascii(sys.stdin.buffer.read().decode()))"

    done = process.run([sys.executable, "-c", code], cwd=tmp_path, text="a\né")

    folder, read = done.stdout.split()
    assert folder.endswith(tmp_path.name)
    assert read == r"'a\n\xe9'"


def test_a_program_that_asks_a_question_gets_no_answer_and_does_not_wait():
    done = process.run([sys.executable, "-c", "input('Sure? ')"])

    assert done.returncode != 0
    assert "EOFError" in done.stderr


def test_a_missing_program_is_named():
    with pytest.raises(AeError, match="no-such-program"):
        process.run(["no-such-program"])
