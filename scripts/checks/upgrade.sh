#!/usr/bin/env bash
# Install the release before this one, then this one over it, as someone who upgrades would.
#
#   bash scripts/checks/upgrade.sh <commit>
#
# Only for a machine that's thrown away afterwards, as GitHub's are: it installs for real.

set -euo pipefail

new=$1
settings=$HOME/.config/ae/config.json

install() {
  if [ "${RUNNER_OS:-}" = Windows ]; then
    powershell -NoProfile -ExecutionPolicy RemoteSigned -File ./install.ps1 -Yes
  else
    ./install.sh --yes
  fi
}

last=$(git describe --tags --abbrev=0 --match 'v*' "$new^" 2>/dev/null || true)
if [ -z "$last" ]; then
  echo "::notice::There's no release before this one, so there's nothing to upgrade from."
  exit 0
fi

echo "From $last"
git checkout --quiet "$last"
install
mkdir -p "$(dirname "$settings")"
echo '{"projects_folder": "~/Work"}' > "$settings"
cp "$settings" before.json

echo "To $new"
git checkout --quiet "$new"
install
export PATH="$HOME/.local/bin:$PATH"
ae --help > /dev/null
ae doctor | tee said.txt
grep -q 'Work' said.txt # it still knows the settings from before
cmp "$settings" before.json
