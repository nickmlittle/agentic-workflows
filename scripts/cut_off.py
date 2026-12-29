"""Which open agents may not be heard by ae any more. The installer runs this during an update, with the new ae's own
Python, as the update.py that's running can be an older one.

It only looks: no message is typed, and no record changes.
"""

from ae import agents

try:
    found = [agent.name for agent in agents.cut_off()]
except Exception as error:
    print(f"Couldn't tell whether an open agent has to be opened again ({error}). Once ae is updated, `ae list` says so.")
else:
    if found:
        print(agents.must_open_again(found))
