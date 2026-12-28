"""Files that usually hold secrets, by their names. All of ae goes by this: what's shut for an agent and for what the
checks run, what a reviewer's copy leaves out, and what the owner is told before a merge.
"""

from __future__ import annotations

import re
from fnmatch import translate
from functools import lru_cache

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
# There to be read, or the project's own code. They only count as secret if git ignores them.
EXAMPLES = (".example", ".sample", ".template")
CODE = frozenset(
    "py pyi js mjs cjs jsx ts mts cts tsx vue svelte java kt kts scala groovy go rs rb php c h cc cpp hpp cs fs vb "
    "swift m mm dart ex exs erl hs clj lua pl r jl tf graphql proto css scss html md mdx rst".split())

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


def may_hold(name: str, ignored: bool = False) -> bool:
    """Whether this file of a project may hold one. `ignored` is whether git ignores it there."""
    *folders, last = _parts(name)
    if any(folder in PACKAGES for folder in folders) or not usual(name):
        return False
    return ignored or not (last.endswith(EXAMPLES) or last.rpartition(".")[2] in CODE)


def _parts(name: str) -> list[str]:
    return name.replace("\\", "/").lower().split("/")
