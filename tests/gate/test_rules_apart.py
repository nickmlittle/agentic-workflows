"""What decides for ae in `src/ae/rules` is plain code: nothing in there comes from outside of it."""

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

# What may be in `src/ae/rules/`, where nothing needs more than the fast check.
PLAIN = {
    "__future__", "abc", "ae.errors", "ae.rules", "collections", "collections.abc", "dataclasses", "enum",
    "fnmatch", "functools", "hashlib", "itertools", "json", "math", "operator", "re", "shlex", "string", "types", "typing",
}
OUTSIDE = {"open", "input", "print", "exec", "eval", "compile", "breakpoint", "__import__", "__builtins__"}


def from_outside(text):
    """What a file of rules has that isn't plain code. The time and a place are handed to it."""
    found = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            found |= {one.name for one in node.names}
        elif isinstance(node, ast.ImportFrom) and not node.level:
            found |= {f"ae.{one.name}" for one in node.names} if node.module == "ae" else {node.module}
        elif isinstance(node, ast.ImportFrom) and node.level > 1:
            found.add("." * node.level + (node.module or ""))
        elif isinstance(node, ast.Name) and node.id in OUTSIDE:
            found.add(node.id)
    return {name for name in found if name not in PLAIN and not name.startswith("ae.rules.")}


def test_the_new_engines_rules_have_nothing_from_outside():
    rules = sorted((REPO / "src" / "ae" / "rules").rglob("*.py"))
    found = {str(file): from_outside(file.read_text(encoding="utf-8")) for file in rules}
    assert {name: some for name, some in found.items() if some} == {}


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("import re\nfrom ae import errors\nfrom ae.rules.stages import after\nfrom . import stages", set()),
        ("import os.path", {"os.path"}),
        ("def a():\n    from pathlib import Path", {"pathlib"}),
        ("from ae import process, rules", {"ae.process"}),
        ("from ae.service import store", {"ae.service"}),
        ("from .. import settings", {".."}),
        ("import datetime, time", {"datetime", "time"}),
        ("open(name)", {"open"}),
        ("__builtins__['open'](name)", {"__builtins__"}),
    ],
)
def test_knows_what_comes_from_outside(text, found):
    assert from_outside(text) == found
