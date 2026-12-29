"""Where `ae` begins.

An agent waits for `ae hook` at each of its steps. So that goes without the commands, which take longer to load
than all that it does.
"""

import sys


def main() -> None:
    args = sys.argv[1:]
    if args[:1] != ["hook"] or args[1:] in (["--help"], ["-h"]):
        from ae import cli

        cli.main()
        return
    try:
        from ae import hook

        hook.main(args[1:])
    except BaseException:  # some tools take a failure as "stop"
        pass


if __name__ == "__main__":
    main()
