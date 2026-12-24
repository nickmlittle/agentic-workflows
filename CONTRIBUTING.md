# Working on ae

The design is in `docs/superpowers/specs/2026-12-24-ae-design.md`.

## Checks

GitHub runs these on macOS and Windows. Run them before pushing:

```sh
uv run pytest
uv run --isolated --python 3.9 pytest
python3 scripts/privacy_check.py origin/main..HEAD
```

This repo is public. Use invented examples, and commit with a GitHub no-reply address.

## Where things go

| Where in `src/ae` | What |
| --- | --- |
| `cli.py`, `commands/` | The commands, one file per group. They refuse by raising `AeError`. |
| `settings.py` | Settings and project settings. Reading never writes. |
| `tools/`, `terminals/`, `tickets/` | The three kinds of module. Each package's `__init__.py` is its interface. |
| `worktrees.py` | Making a task's worktree, and removing it only when nothing would be lost. |
| `owner.py` | Questions only the owner can answer. |
| `process.py` | Running other programs. Use it for `gh`, so tests can answer in its place. |
| `old.py` | The commands from before the design, until the menu replaces them. |

## Adding a module

1. Add a file named as in the package's `NAMES`, such as `tools/claude.py`, with a class for the interface, and end it with `MODULE = YourClass`.
2. Put anything it can't do in `cannot`, with what the owner does by hand instead.
3. In a test file, subclass `ToolContract`, `TerminalContract` or `StoreContract` from `tests/contracts.py` and give it what it asks for. A tool that reports status also needs its own test that it does.

Tests never open real tools or terminals: use the `standin_tool`, `standin_terminal` and `gh` fixtures. Every test has its own home folder.
