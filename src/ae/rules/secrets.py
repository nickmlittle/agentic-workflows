"""Files that usually hold secrets, by their names. All of ae goes by this: what's shut for an agent and for what the
checks run, what a reviewer's copy leaves out, and what the owner is told before a merge.
"""

from __future__ import annotations

import re
from fnmatch import translate
from functools import lru_cache
from typing import Sequence

# Files, and folders of such a name with all that's in them, whatever the capitals.
NAMES = (
    ".env*", "*.env", "*.env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.p8", "*.ppk", "*.jks", "*.keystore",
    "*.kdbx", "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", "*_rsa", "*_ed25519", ".netrc", "_netrc", ".npmrc",
    ".yarnrc.yml", ".pypirc", ".pgpass", ".htpasswd", ".git-credentials", ".dockercfg",
    "credentials", "credentials.*", "*credential*.json", "*credentials*.csv", "*credentials*.y*ml",
    "secret.*", "secrets.*", "*.secret", "*.secrets", "*secrets*.json", "*secrets*.y*ml",
    "*service-account*.json", "*service_account*.json", "*serviceaccount*.json",
    "*firebase-adminsdk*.json", "client_secret*.json", "client-secret*.json", "*accesskeys*.csv", "rootkey*.csv", "kubeconfig*", "*.tfvars",
    "*.tfvars.json", "*.tfstate*", "*.ovpn", ".vault*", ".my.cnf", ".s3cfg",
)
FOLDERS = (".aws", ".ssh", ".gnupg", ".kube", ".docker", ".azure", "secrets", ".secrets")

ANY = re.compile("|".join(map(translate, NAMES)))  # at once, as a project can have very many files

# What's installed in here is no secret, and needed: certifi has a `cacert.pem`, and botocore a `credentials.py`.
PACKAGES = ("node_modules", "site-packages", "dist-packages")
PYTHON = re.compile(r"python\d+(\.\d+)?t?")  # in `lib`, with Python's own `secrets.py`
# Some call their Python environment `.env`. Then this is in it, and only its other names count.
ENVIRONMENT = ("bin", "lib", "lib64", "include", "share", "scripts", "pyvenv.cfg")
# There to be read, or the project's own code. They only count as secret if git ignores them.
EXAMPLES = (".example", ".sample", ".template")
CODE = frozenset(
    "py pyi js mjs cjs jsx ts mts cts tsx vue svelte java kt kts scala groovy go rs rb php c h cc cpp hpp cs fs vb "
    "swift m mm dart ex exs erl hs clj lua pl r jl tf graphql proto css scss html md mdx rst "
    "class o obj pyc pyo map".split())
# Where a build puts what it made of the project, and where other tools install packages. They only count as that if git
# ignores the whole folder, as they can also be the project's own.
BUILT = ("dist", "build", "_build", "out", "target", "obj", "coverage", ".next", ".nuxt", ".output", ".svelte-kit", ".turbo",
         ".tox", ".nox")
VENDORED = ("vendor", "deps", "pods", "carthage", "bower_components")
# In what was built, these can come from a page called `/secrets`. A build has to be able to clear them.
WORDS = ("credentials", "credentials.*", "*credential*.json", "*credentials*.y*ml", "secret.*", "secrets.*", "*.secret",
         "*.secrets", "*secrets*.json", "*secrets*.y*ml")
ENV = re.compile("|".join(map(translate, ("*.env", "*.env.*"))))
CLEAR = re.compile("|".join(translate(one) for one in NAMES if one not in WORDS))

# By these names a sandbox shuts them also where ae doesn't look at each file, such as in another project, and if one is
# added later. An AI tool's own can't take "every `.env.*` but the examples", so for those it's the usual ends.
ENV_FILES = (".env", ".envrc", ".env.local", ".env.*.local", *(f".env.{name}" for name in (
    "dev", "development", "test", "testing", "ci", "qa", "uat", "acc", "acceptance", "int", "integration", "preview",
    "stage", "staging", "demo", "sandbox", "live", "prod", "production", "private", "secret", "secrets", "keys",
    "bak", "backup", "old")))


def usual(name: str) -> bool:
    """As far as the names of a file and its folders say, and nothing else."""
    parts = _parts(name)
    if any(folder in FOLDERS for folder in parts[:-1]):
        return True
    return bool(ANY.match(parts[-1])) or any(map(_is_named, parts[:-1]))


@lru_cache(maxsize=10_000)  # a folder is asked about for each file in it
def _is_named(folder: str) -> bool:
    return bool(ANY.match(folder))


def may_hold(name: str, ignored: bool = False, packages: bool = False, made: str = "") -> bool:
    """Whether this file of a project may hold one. `ignored` is whether git ignores it there, or for what Python
    keeps of a file whether it ignores that one: see `source_of`. `packages` is for installed ones to count too.
    `made` is the one of `made_in` that git ignores, if any."""
    *folders, last = _parts(name)
    if not packages and is_installed(folders):
        return False
    if ".env" in folders:
        after = [*folders, last][folders.index(".env") + 1:]
        if after[0] in ENVIRONMENT:
            return may_hold("/".join(after), ignored, packages)
    if not usual(name):
        return False
    code = last.rpartition(".")[2] in CODE and not last.startswith(".env.")  # some frameworks keep them in `.env.php`
    if made and not usual(f"{made}/"):
        if last.endswith(EXAMPLES):
            return False
        within = _parts(name)[len(_parts(made)):]
        if _parts(made)[-1] not in BUILT:
            return any(part.startswith(".env") for part in within) or not code and bool(ENV.match(last))
        return not code and any(CLEAR.match(part) or part in FOLDERS and part != "secrets" for part in within)
    if last.endswith(EXAMPLES):
        return ignored
    return not code or ignored


def made_in(name: str) -> list[str]:
    """The folders above it that can be for what was built or installed, as far as their names say."""
    parts, found = name.split("/"), []
    for at, part in enumerate(parts[:-1], 1):
        if part.lower() in (*BUILT, *VENDORED):
            found.append("/".join(parts[:at]))
            if part.lower() == "vendor" and parts[at].lower() == "bundle" and at < len(parts) - 1:
                found.append("/".join(parts[:at + 1]))  # of Ruby, beside what the project has in `vendor` itself
    return found


def is_installed(folders: Sequence[str]) -> bool:
    folders = [folder.lower() for folder in folders]
    return any(folder in PACKAGES for folder in folders) or any(
        before == "lib" and PYTHON.fullmatch(folder) for before, folder in zip(folders, folders[1:]))


def source_of(name: str) -> str:
    """The file that Python made this one of, as it has the same in it. git ignores all that it makes."""
    made = re.fullmatch(r"(.*/)?__pycache__/([^/.]+)\.[^/]*\.py[co]", name)
    return f"{made[1] or ''}{made[2]}.py" if made else name


def _parts(name: str) -> list[str]:
    return name.replace("\\", "/").lower().split("/")
