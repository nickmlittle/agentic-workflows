"""Whether the installed ae opens the app's data and serves its page. `update.py` runs this with that ae's own Python.

It makes all that `ae app` makes. But no agent begins, nothing is done in a project's folder, and no page is opened.
AE_DATA_DIR has to be a copy: a newer ae brings the data up to date.
"""

from ae.commands import app

with app.starts(port=0, open_page=lambda url: None, runs=False):
    print("It starts.")
