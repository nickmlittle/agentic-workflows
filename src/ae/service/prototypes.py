"""The prototypes of a project: those that ae keeps, and those from before, which are only in the project's git.

It says which are in play and which are in the archive, by the tickets and by what the owner moved. It only reads. What
the owner moved is all that's kept, in ae's own records.

One from before is a file in a commit, never what's in a folder now. The page names it by what `Prototypes.of` told, and
it's looked for in git again. So nothing can be opened that isn't in that list. It's shown like any other design: see
`ae.service.shut_in`.
"""

from __future__ import annotations

import html
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from ae import process
from ae.errors import AeError
from ae.rules import designs as shows
from ae.rules import prototypes as rules
from ae.service import designs, shut
from ae.service.desk import as_row, tickets_of
from ae.service.known import with_folders
from ae.service.store import Store

Row = dict[str, Any]

BRANCHES = 100  # the ones that changed last
AT_ONCE = 8  # looked up at the same time
TITLE = re.compile(r"<title(?:\s[^>]*)?>([^<]*)", re.I)
TITLE_WITHIN = 20_000  # bytes, from the beginning of the file
BEFORE = "before"  # what the id of a version begins with that ae doesn't keep


@dataclass(frozen=True)
class Place:
    """Where a design from before is, for good."""

    repo: Path
    sha: str
    file: str


@dataclass(frozen=True)
class Folder:
    """A prototype from before. `files` has the place of each of its files, by its name."""

    id: str
    path: str
    files: dict[str, Place]

    @property
    def name(self) -> str:
        return self.path.rpartition("/")[2]

    @property
    def versions(self) -> dict[int, list[tuple[str, str]]]:
        return {number: rules.lettered(names) for number, names in rules.versions(self.files).items()}

    @property
    def shown(self) -> list[str]:
        return [name for names in rules.versions(self.files).values() for name in names]


class Prototypes:
    def __init__(self, store: Store) -> None:
        self.store = store
        self._closed: dict[tuple[str, str], Row] = {}  # tickets that aren't open. One that is again is in that list

    def of(self, project: str) -> Row:
        """All of them, and what's wrong if the tickets can't be read."""
        about = self.store.project(project)
        with ThreadPoolExecutor(AT_ONCE) as pool:
            asked = pool.submit(self._open_tickets, about)
            folders, kept = self._from_before(about), self.store.designs_of(project)
            sets: dict[tuple[str, str], list[Row]] = {}
            for one in kept:
                sets.setdefault((one["conversation"], one["name"]), []).append(one)
            covered = {(one["repo"], each["file"]) for one in kept for each in one["designs"]}
            folders = [one for one in folders if not all((str(place.repo), place.file) in covered
                                                         for name, place in one.files.items() if name in one.shown)]
            titles = list(pool.map(_title, folders))
            opened, problem = asked.result()
            numbers = {rules.ticket_of(each["file"]) for all_ in sets.values() for each in all_[-1]["designs"]}
            numbers |= {rules.ticket_of(one.path) for one in folders}
            known = self._tickets(pool, about, numbers - {""}, opened)
            opened = opened and {**opened, **self._parents(pool, about, known, opened)}
        found = [self._kept(key, all_, known, opened) for key, all_ in reversed(sets.items())]
        found += [self._before(project, one, title, known, opened) for one, title in zip(folders, titles)]
        hand = self.store.shelved(project)
        for one in found:
            archived, forget = rules.moved(one["archived"], hand.get(one["id"]))
            if forget and opened is not None:  # or its ticket may say something else
                self.store.shelve(project, one["id"], None)
            one.update(archived=archived, by_hand=one["id"] in hand and not (forget and opened is not None))
        return {"prototypes": found, "problem": problem}

    def place(self, project: str, id: str, version: int, key: str) -> Place:
        """Where one from before is. Refuses any that `of` doesn't list."""
        folder = next((one for one in self._from_before(self.store.project(project)) if one.id == id), None)
        name = dict(folder.versions.get(version, ())).get(key) if folder else None
        if name is None:
            raise AeError("There's no such prototype any more.")
        return folder.files[name]

    def move(self, project: str, id: str, archived: bool) -> None:
        """The owner puts it in the archive or takes it out again. Nothing of the prototype itself changes."""
        about = self.store.project(project)
        ids = {_id_of(one["conversation"], one["name"]) for one in self.store.designs_of(project)}
        if id not in ids and id not in {one.id for one in self._from_before(about)}:
            raise AeError("There's no such prototype any more.")
        self.store.shelve(project, id, rules.ARCHIVE if archived else rules.PLAY)

    # What's in git.

    def _from_before(self, project: Row) -> list[Folder]:
        """The newest ticket first. All are looked for each time, as a commit can bring one at any moment."""
        found: list[Folder] = []
        called: dict[str, Path] = {}
        for one in with_folders([project])[0][0]["folders"]:
            main = shut.main_of(Path(one["path"])) if one["repository"] else None
            if not main or main in called.values():
                continue
            name = main.name if main.name not in called else f"{main.name}~{len(called) + 1}"
            called[name] = main
            found += [Folder(f"{name}/{path}", path, files) for path, files in _folders_in(main).items() if rules.versions(files)]
        return sorted(found, key=lambda one: (-int(rules.ticket_of(one.path) or 0), one.path))

    # What the tickets say.

    def _open_tickets(self, project: Row) -> tuple[dict[str, Row] | None, str]:
        try:
            return {one.id: as_row(one) for one in tickets_of(project).open_tickets()}, ""
        except AeError as error:
            return None, f"ae can't read the tickets now, so it can't tell which of these are built. {error}"

    def _tickets(self, pool: ThreadPoolExecutor, project: Row, numbers: Iterable[str], opened: dict[str, Row] | None, keep: bool = True,
                 ) -> dict[str, Row | None]:
        """Each of these tickets, or None if there's none. One that couldn't be read is left out."""
        if opened is None:
            return {}
        numbers = list(numbers)
        return {number: one for number, one in zip(numbers, pool.map(lambda one: self._ticket(project, one, opened, keep), numbers)) if one != {}}

    def _ticket(self, project: Row, number: str, opened: dict[str, Row], keep: bool = True) -> Row | None:
        at = (project["id"], number)
        if number in opened:
            self._closed.pop(at, None)
            return opened[number]
        if at not in self._closed:
            try:
                one = as_row(tickets_of(project).show(number))
            except AeError as error:
                return None if str(error).startswith("There's no ticket") else {}
            if one["status"] not in rules.CLOSED or not keep:
                return one
            self._closed[at] = one
        return self._closed[at]

    def _parents(self, pool: ThreadPoolExecutor, project: Row, known: dict[str, Row | None], opened: dict[str, Row]) -> dict[str, Row]:
        """The open tickets that a closed one is part of, with their comments: what was agreed often stands in one there.
        A list of tickets may come without comments, and looking up every open one would take too long."""
        numbers = {one["parent"] for one in known.values() if one and one["status"] in rules.CLOSED} & set(opened)
        return {number: one for number, one in self._tickets(pool, project, numbers, {}, keep=False).items() if one}

    def _stands(self, path: str, files: Iterable[str], known: dict[str, Row | None], opened: dict[str, Row] | None) -> Row:
        number = rules.ticket_of(path)
        if number and number not in known:
            return {"ticket": number, "archived": False, "why": "ae can't read its ticket now"}
        folder = re.search(r"(?:^|/)drawings/([^/]+)", path)
        now = rules.stands(folder[1] if folder else "", files, known.get(number), (opened or {}).values())
        if number and known[number] is None and not now["archived"] and now["why"].startswith("No ticket"):
            now["why"] = f"There's no ticket {number} to go by"
        return {"ticket": number, **now}

    # What's told of each.

    def _kept(self, key: tuple[str, str], sets: list[Row], known: dict[str, Row | None], opened: dict[str, Row] | None) -> Row:
        last = sets[-1]
        files = [one["file"] for one in last["designs"]]
        return {"id": _id_of(*key), "name": last["name"], "version": last["version"], "kept": [one["id"] for one in sets], "sets": [],
                "where": "", **self._stands(files[0], [file.rpartition("/")[2] for file in files], known, opened)}

    def _before(self, project: str, one: Folder, title: str, known: dict[str, Row | None], opened: dict[str, Row] | None) -> Row:
        """Its versions look like those that ae keeps, for the page. What nobody wrote down is empty."""
        name, versions = title or rules.called(one.name), one.versions
        sets = [{
            "id": f"{BEFORE}:{project}:{number}:{one.id}", "before": one.id, "project": project, "name": name, "version": number,
            "designs": [{"key": key, "name": name if len(files) < 2 else "" if rules.VERSION.fullmatch(file) else file[:-len(".html")],
                         "line": "", "good": "", "bad": "", "look": [], "file": one.files[file].file, "sha": one.files[file].sha}
                        for key, file in files],
            "pick": "", "says": "", "failed": {},
        } for number, files in versions.items()]
        return {"id": one.id, "name": name, "version": max(versions), "kept": [], "sets": sets, "where": one.path,
                **self._stands(one.path, one.shown, known, opened)}


def read(place: Place) -> bytes:
    """Exactly as its commit has it. Refuses what can't be shown."""
    return designs.content(place.repo, place.sha, place.file)


def problem(place: Place) -> str:
    try:
        read(place)
    except AeError as error:
        return str(error)
    return ""


def _id_of(conversation: str, name: str) -> str:
    return f"kept:{conversation}:{name}"


def _folders_in(main: Path) -> dict[str, dict[str, Place]]:
    """Each folder with pages in it, by its path. The last commit of the main folder counts first, and then the other
    branches here: one that isn't merged yet is only there. An older branch only adds what no newer one has."""
    said = designs.said(main, "for-each-ref", "--sort=-committerdate", f"--count={BRANCHES}", "--format=%(objectname)", "refs/heads")
    shas = list(dict.fromkeys([designs.said(main, "rev-parse", "--verify", "--quiet", "HEAD^{commit}").strip(), *said.split()]))
    asked = [(sha, place) for sha in shas if sha for place in rules.PLACES]
    trees = process.run([*designs.GIT, "cat-file", "--batch-check"], cwd=main, timeout=designs.WITHIN,
                        text="".join(f"{sha}:{place}\n" for sha, place in asked)).stdout.splitlines()
    found: dict[str, dict[str, Place]] = {}
    seen = set()  # most branches have the same drawings
    for (sha, place), about in zip(asked, trees):
        tree, _, kind = about.partition(" ")
        if not kind.startswith("tree ") or (tree, place) in seen:
            continue
        seen.add((tree, place))
        for name in designs.said(main, "ls-tree", "-r", "-z", "--name-only", tree).split("\0"):
            folder, _, file = name.partition("/")
            if file.lower().endswith(".html") and "/" not in file and name.isprintable():
                found.setdefault(f"{place}/{folder}", {}).setdefault(file, Place(main, sha, f"{place}/{name}"))
    return found


def _title(folder: Folder) -> str:
    """What its own page calls it. An agent wrote that, so it's only text."""
    place = folder.files.get(rules.INDEX)
    try:
        return title_of(read(place)) if place else ""
    except AeError:
        return ""


def title_of(page: bytes) -> str:
    found = TITLE.search(page[:TITLE_WITHIN].decode("utf-8", "ignore"))
    words = html.unescape(found[1]) if found else ""
    return " ".join("".join(one if one.isprintable() else " " for one in words).split())[:shows.LONGEST["name"]].strip()
