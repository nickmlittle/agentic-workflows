"""The prototypes of a project: those that ae keeps, and those from before, which are only in the project's git.

It says which are in play and which are in the archive, by the tickets and by what the owner moved. It only reads. What
the owner moved is all that's kept, in ae's own records.

One from before is a file in a commit, never what's in a folder now. The page names it by what `Prototypes.of` told, with
that commit, and gets exactly that one or none. So nothing can be opened that isn't in that list. It's shown like any
other design: see `ae.service.shut_in`.
"""

from __future__ import annotations

import hashlib
import html
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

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
TREE = "040000"  # a folder, to git
AT_A_TIME = 200  # folders asked for in one command, as that can only be so long
TITLE = re.compile(r"<title(?:\s[^>]*)?>([^<]*)", re.I)
TITLE_WITHIN = 20_000  # bytes, from the beginning of the file
BEFORE = "before"  # what the id of a version begins with that ae doesn't keep


@dataclass(frozen=True)
class Place:
    """Where a design from before is, for good."""

    repo: Path
    sha: str
    file: str

    def word(self, project: str) -> str:
        """What the page calls it. It stands for exactly this file in this commit, whatever else comes into the folder."""
        return hashlib.sha256("\0".join((project, str(self.repo), self.sha, self.file)).encode("utf-8", "surrogateescape")).hexdigest()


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
        self._told: dict[str, Place] = {}  # each one from before that was in a list, by its word, until ae stops

    def of(self, project: str) -> Row:
        """All of them, and what's wrong if the tickets can't be read."""
        about = self.store.project(project)
        hand = self.store.shelved(project)  # before the tickets, or what they said earlier could undo a newer move
        with ThreadPoolExecutor(AT_ONCE) as pool:
            asked = pool.submit(self._open_tickets, about)
            kept = self.store.designs_of(project)
            folders = self._not_kept(about, kept)
            sets: dict[tuple[str, str], list[Row]] = {}
            for one in kept:
                sets.setdefault((one["conversation"], one["name"]), []).append(one)
            titles = list(pool.map(_title, folders))
            opened, problem = asked.result()
            numbers = {rules.ticket_of(all_[-1]["designs"][0]["file"]) for all_ in sets.values()} | {rules.ticket_of(one.path) for one in folders}
            known = self._tickets(pool, about, numbers - {""}, opened)
        found = [self._kept(key, all_, known, opened) for key, all_ in reversed(sets.items())]
        found += [self._before(project, one, title, known, opened) for one, title in zip(folders, titles)]
        for one in found:
            place, made = hand.get(one["id"], (None, ""))
            sure = opened is not None and (not one["ticket"] or one["ticket"] in known)  # or its ticket may say something else
            archived, forget = rules.moved(one["archived"], place)
            if place and forget and sure:
                self.store.unshelve(project, one["id"], place, made)
            one.update(archived=archived, by_hand=bool(place) and not (forget and sure))
        return {"prototypes": found, "problem": problem}

    def place(self, project: str, asked: str) -> Place:
        """Where one from before is, by its word. Refuses any that isn't in the list."""
        if asked not in self._told:  # ae has been stopped since
            about = self.store.project(project)
            self._remember(project, self._not_kept(about, self.store.designs_of(project)))
        if asked not in self._told:
            raise AeError("This one isn't in the list any more, or has changed since. Go back and look at the list again.")
        return self._told[asked]

    def move(self, project: str, id: str, archived: bool, take_up: Callable[[str], None] | None = None) -> None:
        """The owner puts it in the archive or takes it out again. Nothing of the prototype itself changes."""
        about = self.store.project(project)
        ids = {rules.id_of(one["conversation"], one["name"]): one for one in self.store.designs_of(project)}  # the newest of each
        if id not in ids and id not in {one.id for one in self._from_before(about)}:
            raise AeError("There's no such prototype any more.")
        if not archived and id in ids and ids[id]["dropped"]:
            (take_up or self.store.take_up)(ids[id]["id"])
        self.store.shelve(project, id, rules.ARCHIVE if archived else rules.PLAY)

    # What's in git.

    def _not_kept(self, project: Row, kept: list[Row]) -> list[Folder]:
        """The ones from before, without those that ae keeps all versions of."""
        covered = {(one["repo"], each["file"]) for one in kept for each in one["designs"]}
        return [one for one in self._from_before(project)
                if not all((str(one.files[name].repo), one.files[name].file) in covered for name in one.shown)]

    def _remember(self, project: str, folders: Iterable[Folder]) -> None:
        for one in folders:
            for name in one.shown:
                self._told[one.files[name].word(project)] = one.files[name]

    def _from_before(self, project: Row) -> list[Folder]:
        """The newest ticket first. All are looked for each time, as a commit can bring one at any moment."""
        found: list[Folder] = []
        looked = set()
        for one in with_folders([project])[0][0]["folders"]:
            main = shut.main_of(Path(one["path"])) if one["repository"] else None
            if not main or main in looked:
                continue
            looked.add(main)
            name = f"{main.name}-{hashlib.sha256(str(main).encode('utf-8', 'surrogateescape')).hexdigest()[:8]}"  # another can have that name too
            found += [Folder(f"{name}/{path}", path, files) for path, files in _folders_in(main).items() if rules.versions(files)]
        return sorted(found, key=lambda one: (-int(rules.ticket_of(one.path) or 0), one.path))

    # What the tickets say.

    def _open_tickets(self, project: Row) -> tuple[dict[str, Row] | None, str]:
        try:
            return {one.id: as_row(one) for one in tickets_of(project).open_with_comments()}, ""
        except AeError as error:
            return None, f"ae can't read the tickets now, so it can't tell which of these are built. {error}"

    def _tickets(self, pool: ThreadPoolExecutor, project: Row, numbers: Iterable[str], opened: dict[str, Row] | None) -> dict[str, Row | None]:
        """Each of these tickets, or None if there's none. One that couldn't be read is left out."""
        if opened is None:
            return {}
        numbers = list(numbers)
        return {number: one for number, one in zip(numbers, pool.map(lambda one: self._ticket(project, one, opened), numbers)) if one != {}}

    def _ticket(self, project: Row, number: str, opened: dict[str, Row]) -> Row | None:
        at = (project["id"], number)
        if number in opened:
            self._closed.pop(at, None)
            return opened[number]
        if at not in self._closed:
            try:
                one = as_row(tickets_of(project).show(number))
            except AeError as error:
                return None if str(error).startswith("There's no ticket") else {}
            if one["status"] not in rules.CLOSED:
                return one
            self._closed[at] = one
        return self._closed[at]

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
        files = [one["file"] for each in (last, *sets[:-1]) for one in each["designs"]]  # a ticket can go by an earlier version
        stands = self._stands(files[0], [file.rpartition("/")[2] for file in files], known, opened)
        if last["dropped"]:
            stands.update(archived=True, why="This idea was dropped")
        return {"id": rules.id_of(*key), "name": last["name"], "version": last["version"], "kept": [one["id"] for one in sets], "sets": [],
                "where": "", **stands}

    def _before(self, project: str, one: Folder, title: str, known: dict[str, Row | None], opened: dict[str, Row] | None) -> Row:
        """Its versions look like those that ae keeps, for the page. What nobody wrote down is empty."""
        self._remember(project, [one])
        name, versions = title or rules.called(one.name), one.versions
        sets = [{
            "id": f"{BEFORE}:{project}:{number}:{one.id}", "before": one.id, "project": project, "name": name, "version": number,
            "designs": [{"key": key, "name": name if len(files) < 2 else "" if rules.VERSION.fullmatch(file) else file[:-len(".html")],
                         "line": "", "good": "", "bad": "", "look": [], "file": one.files[file].file, "sha": one.files[file].sha, "place": one.files[file].word(project)}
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


def _folders_in(main: Path) -> dict[str, dict[str, Place]]:
    """Each folder with pages in it, by its path. The last commit of the main folder counts first, and then the other
    branches here: one that isn't merged yet is only there. An older branch only adds what no newer one has."""
    said = designs.said(main, "for-each-ref", "--sort=-committerdate", f"--count={BRANCHES}", "--format=%(objectname)", "refs/heads")
    shas = list(dict.fromkeys([designs.said(main, "rev-parse", "--verify", "--quiet", "HEAD^{commit}").strip(), *said.split()]))
    asked = [(sha, place) for sha in shas if sha for place in rules.PLACES]
    trees = designs.said(main, "cat-file", "--batch-check", text="".join(f"{sha}:{place}\n" for sha, place in asked)).splitlines()
    found: dict[str, dict[str, Place]] = {}
    seen = set()  # most branches have the same drawings
    for (sha, place), about in zip(asked, trees):
        tree, _, kind = about.partition(" ")
        if not kind.startswith("tree ") or (tree, place) in seen:
            continue
        seen.add((tree, place))
        inside = [name for kind, name in _listed(main, tree) if kind == TREE]
        for start in range(0, len(inside), AT_A_TIME):  # only what's right in each, however much is below
            for how, name in _listed(main, tree, *(f"{one}/" for one in inside[start:start + AT_A_TIME])):
                folder, _, file = name.partition("/")
                if how in designs.FILES and file.lower().endswith(".html") and name.isprintable():
                    found.setdefault(f"{place}/{folder}", {}).setdefault(file, Place(main, sha, f"{place}/{name}"))
    return found


def _listed(main: Path, tree: str, *inside: str) -> list[tuple[str, str]]:
    """The mode and the name of each thing right in a folder, or right in these folders of it."""
    lines = designs.said(main, "ls-tree", "-z", tree, "--", *inside).split("\0")
    return [(about.split(" ")[0], name) for about, _, name in (line.partition("\t") for line in lines) if name]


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
