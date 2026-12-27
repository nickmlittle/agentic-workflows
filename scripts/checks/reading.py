"""What of a Python file runs, for `needs.py`: words anywhere else say nothing about the system.

What it isn't sure of, it leaves in.
"""

import ast
import io
import re
import tokenize

# Text that's printed still counts for these.
UNUSUAL = re.compile(r"\\[uUxN][0-9a-fA-F{]|[^\x00-\x7f]")


def what_runs(text):
    """Each line of it, without comments and plain text, but with what it's passed to.

    Raises SyntaxError or ValueError for what can't be read.
    """
    tree, lines = ast.parse(text), text.split("\n")
    if len(lines) != len(text.replace("\r\n", "\n").replace("\r", "\n").split("\n")):
        raise ValueError("Python counts its lines in another way.")
    left, more = list(lines), [[] for _ in lines]

    def take_out(first, start, last, end, printed=True):
        """Spaces instead, so that everything else keeps its place."""
        for at in range(first - 1, last):
            begins, ends = start if at == first - 1 else 0, end if at == last - 1 else len(lines[at])
            if printed:
                more[at] += UNUSUAL.findall(lines[at][begins:ends])
            left[at] = left[at][:begins] + " " * (ends - begins) + left[at][ends:]

    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        # The first two lines can tell the system or Python something.
        if token.type == tokenize.COMMENT and token.start[0] > 2:
            take_out(*token.start, *token.end, printed=False)
    for node in _plain_text(tree):
        take_out(
            node.lineno, _letters(lines[node.lineno - 1], node.col_offset),
            node.end_lineno, _letters(lines[node.end_lineno - 1], node.end_col_offset),
        )
        for value in getattr(node, "values", ()):  # what's between the braces of an f"..." runs
            if isinstance(value, ast.FormattedValue):
                for at in range(node.lineno - 1, node.end_lineno):
                    more[at].append(ast.unparse(ast.JoinedStr([value])))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for at in range(node.func.end_lineno, node.end_lineno):
                more[at].append(f"{_name(node.func)}(_)")
            for given in node.keywords:
                for at in range(given.lineno, given.end_lineno):
                    more[at].append(f"{given.arg}=")
    return [
        " ".join([re.sub(r"\bdef test_\w+", "def", line), *some]) for line, some in zip(left, more)
    ]


def _plain_text(tree):
    """Text that's only for people: what a function is for, and what an error says."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            yield from _texts(node.value)
        elif isinstance(node, ast.Raise) and node.exc:
            yield from _texts(node.exc)
        elif isinstance(node, ast.Call) and _name(node.func).endswith("Error"):
            yield from _texts(node)
        elif isinstance(node, ast.Assert) and node.msg:
            yield from _texts(node.msg)


def _texts(node):
    if isinstance(node, ast.JoinedStr) or isinstance(node, ast.Constant) and isinstance(node.value, str):
        yield node
        return
    for inner in ast.iter_child_nodes(node):
        if not isinstance(inner, ast.Call):  # what's given to another function may do something
            yield from _texts(inner)


def _name(function):
    """`subprocess.run`, or only `run` if it's of something that has no name."""
    if isinstance(function, ast.Attribute):
        return f"{_name(function.value)}.{function.attr}"
    return function.id if isinstance(function, ast.Name) else ""


def _letters(line, size):
    """Python tells a place in bytes."""
    return len(line.encode("utf-8")[:size].decode("utf-8"))


def marks_of(text, numbers):
    """Where those lines of a test file have their marks: a test's own, and for anything else,
    such as a fixture or an import, all in the file."""
    own = {}
    for node in ast.parse(text).body if "pytestmark" not in text else ():
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            marks = [ast.unparse(one) for one in node.decorator_list]
            # Another name can stand for a mark.
            if all(one.startswith("pytest.mark.") and "marks=" not in one for one in marks):
                first = min([node.lineno, *(one.lineno for one in node.decorator_list)])
                own.update(dict.fromkeys(range(first, node.end_lineno + 1), "\n".join(marks)))
    return {own.get(number, text) for number in numbers}
