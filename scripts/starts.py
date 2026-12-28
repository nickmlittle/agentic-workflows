"""Whether the installed ae opens the app's data and serves its page. `update.py` runs this with that ae's own Python.

AE_DATA_DIR has to be a copy: a newer ae brings the data up to date. No agent begins, and no page is opened.
"""

from pathlib import Path

from ae import service
from ae.service.work import Team  # noqa: F401  # with `program`, all that `ae app` loads
from ae.sessions import program  # noqa: F401

with service.start(Path(service.__file__).with_name("page"), port=0):
    print("It starts.")
