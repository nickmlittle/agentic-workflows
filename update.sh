#!/usr/bin/env bash
# Update ae on a Mac, or go back to the one from before the last update. On Windows, use update.ps1.
#
#   ./update.sh          get what's on GitHub's main and install it
#   ./update.sh --back   go back, with the app's data from before the update
#
# It only finds a Python to run scripts/update.py with. That has to be another one than ae's own,
# which is replaced. Works with bash 3.2, the one macOS comes with.

set -euo pipefail

stop() {
  printf '%s\n' "$@" >&2
  exit 1
}

remembered() {
  if [ -f "$memory" ]; then sed -n "s/^$1=//p" "$memory" | head -n 1; fi
}

# All in one function, as bash reads a file bit by bit, and an update changes this one.
main() {
  local repo memory folder uv python
  repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
  memory="${AE_CONFIG_DIR:-$HOME/.config/ae}/install.txt"
  folder=$(remembered folder)
  uv=$(remembered uv)
  python=$(remembered python)
  [ "$folder" = / ] || folder=${folder%/}

  # The same places as in install.sh.
  if [ -n "$folder" ]; then
    export UV_TOOL_DIR="$folder/tools"
    export UV_TOOL_BIN_DIR="$folder/bin"
    export UV_CACHE_DIR="$folder/cache"
    export UV_PYTHON_INSTALL_DIR="$folder/python"
    export UV_PYTHON_BIN_DIR="$folder/bin"
  else
    export UV_TOOL_BIN_DIR="${UV_TOOL_BIN_DIR:-$HOME/.local/bin}"
  fi
  if [ -z "$uv" ]; then
    if [ -n "$folder" ] && [ -f "$folder/uv/uv" ]; then
      uv="$folder/uv/uv"
    elif [ -z "$folder" ] && [ -f "$HOME/.local/bin/uv" ]; then
      uv="$HOME/.local/bin/uv"
    elif ! uv=$(type -P uv); then
      uv="$HOME/.local/bin/uv"
    fi
  fi
  [ -f "$uv" ] || stop "There's no uv at $uv. Nothing was changed." "Run ./install.sh first."
  if [ -z "$python" ]; then
    python=$(UV_PYTHON_DOWNLOADS=never "$uv" python find --system --no-project '>= 3.10') ||
      stop "There's no Python 3.10 or newer. Nothing was changed." "Run ./install.sh first."
  fi
  exec "$python" -I -B "$repo/scripts/update.py" --uv "$uv" "$@"
}

main "$@"
