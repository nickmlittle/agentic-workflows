import sys


def test_fails_on_python_39():
    assert sys.version_info >= (3, 10), "on purpose, to see the check fail"
