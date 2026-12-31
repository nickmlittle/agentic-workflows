#!/usr/bin/env bash
# Install or upgrade ae on a Mac. On Windows, use install.ps1.
#
# Works with bash 3.2, the one macOS comes with.

set -euo pipefail

usage() {
  cat <<'HELP'
Install or upgrade ae.

  ./install.sh [options]

  --folder DIR    Put ae, its Python environment, uv's cache and anything that has to
                  be downloaded in DIR. Use a folder of its own.
  --uv FILE       Use this uv.
  --python FILE   Use this Python, 3.10 or newer.
  --yes           Answer yes to every question, and don't open setup.
  -h, --help      Show this.

The folder, uv and Python you give are remembered for next time.
HELP
}

say() { printf '%s\n' "$*"; }

stop() {
  printf '%s\n' "$@" >&2
  exit 1
}

# ask QUESTION: true if the answer is yes.
ask() {
  if [ "$yes" = 1 ]; then
    say "$1 yes"
    return 0
  fi
  if [ ! -t 0 ]; then
    stop "$1" "There's no terminal to answer in. Run this in a terminal, or add --yes."
  fi
  local answer=""
  printf '%s [y/N] ' "$1"
  read -r answer || true
  case "$answer" in [yY] | [yY][eE][sS]) return 0 ;; *) return 1 ;; esac
}

# The full path of a file, whether or not it's there.
full_path() {
  case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "$PWD" "${1#./}" ;; esac
}

remembered() {
  if [ -f "$memory" ]; then sed -n "s/^$1=//p" "$memory" | head -n 1; fi
}

# The line that puts $bin first on the PATH.
path_line() {
  local quoted
  quoted=$(printf '%s' "$bin" | sed "s/'/'\\\\''/g")
  printf "export PATH='%s':\"\$PATH\"" "$quoted"
}

startup_file() {
  local name
  case "${SHELL##*/}" in
    zsh) printf '%s' "${ZDOTDIR:-$HOME}/.zshrc" ;;
    bash)
      if [ "$(uname)" != Darwin ]; then
        printf '%s' "$HOME/.bashrc"
        return
      fi
      # Bash reads only the first of these it finds, so don't add one in front.
      for name in .bash_profile .bash_login .profile; do
        if [ -f "$HOME/$name" ]; then
          printf '%s' "$HOME/$name"
          return
        fi
      done
      printf '%s' "$HOME/.bash_profile"
      ;;
  esac
}

put_on_path() {
  local file line
  file=$(startup_file)
  line=$(path_line)
  if [ -n "$file" ] && [ -f "$file" ]; then
    if [ -z "$other" ] && grep -Fqx "$line" "$file"; then return; fi
    # Something later in the file may put the other ae first, so ours has to be last.
    if [ "$(tail -n 1 "$file")" = "$line" ]; then return; fi
  fi
  if [ -n "$file" ] && printf '\n# ae\n%s\n' "$line" 2>/dev/null >>"$file"; then
    say "Added $bin to the PATH in $file."
  else
    say "Add this to the end of your shell's startup file, so it finds ae:"
    say "  $line"
  fi
}

folder="" uv="" python="" yes=0
while [ $# -gt 0 ]; do
  case "$1" in
    --folder | --uv | --python)
      [ -n "${2:-}" ] || stop "$1 needs a value."
      case "$1" in
        --folder) folder=$(full_path "$2") ;;
        --uv) uv=$(full_path "$2") ;;
        --python) python=$(full_path "$2") ;;
      esac
      shift 2
      ;;
    --yes)
      yes=1
      shift
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    *) stop "I don't know the option $1." "Run ./install.sh --help to see them." ;;
  esac
done

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
memory="${AE_CONFIG_DIR:-$HOME/.config/ae}/install.txt"
[ -n "$folder" ] || folder=$(remembered folder)
[ -n "$uv" ] || uv=$(remembered uv)
[ -n "$python" ] || python=$(remembered python)
[ "$folder" = / ] || folder=${folder%/}

git --version >/dev/null 2>&1 ||
  stop "ae needs git, and it isn't installed or won't run." "Install git, then run this again."

if [ -n "$folder" ]; then
  export UV_TOOL_DIR="$folder/tools"
  export UV_TOOL_BIN_DIR="$folder/bin"
  export UV_CACHE_DIR="$folder/cache"
  export UV_PYTHON_INSTALL_DIR="$folder/python"
  export UV_PYTHON_BIN_DIR="$folder/bin"
  uv_folder="$folder/uv"
else
  export UV_TOOL_BIN_DIR="${UV_TOOL_BIN_DIR:-$HOME/.local/bin}"
  uv_folder="$HOME/.local/bin"
fi
# update.sh installs the new one in a folder of its own, and only puts it in use once it's sure that it
# starts. So this changes nothing outside that folder then, and the app stays closed by update.sh itself.
updating=${AE_UPDATING:-}
if [ -n "$updating" ]; then
  export UV_TOOL_DIR="$updating/tools"
  export UV_TOOL_BIN_DIR="$updating/bin"
fi
bin=$UV_TOOL_BIN_DIR

# uv: the one asked for, or one that's already here.
chosen_uv=$uv
if [ -n "$uv" ]; then
  [ -f "$uv" ] || stop "There's no uv at $uv." "Use --uv to say where it is."
elif [ -f "$uv_folder/uv" ]; then
  uv="$uv_folder/uv"
elif ! uv=$(type -P uv); then
  uv=""
  [ ! -f "$HOME/.local/bin/uv" ] || uv="$HOME/.local/bin/uv"
fi
if [ -n "$uv" ]; then
  "$uv" --version >/dev/null ||
    stop "This laptop wouldn't run $uv." "Nothing was changed. Use --uv to choose another one."
fi

# Python, if it was asked for. Otherwise uv looks for one, below.
chosen_python=$python
if [ -n "$python" ]; then
  [ -f "$python" ] || stop "There's no Python at $python." "Use --python to say where it is."
  result=0
  "$python" -c 'import sys; sys.exit(3 if sys.version_info < (3, 10) else 0)' || result=$?
  case $result in
    0) ;;
    3) stop "$python is older than Python 3.10." "Nothing was changed. Use --python to choose another." ;;
    *) stop "This laptop wouldn't run $python." "Nothing was changed. Use --python to choose another." ;;
  esac
fi

# Another ae that a terminal would run instead of this one.
other=$(type -P ae || true)
if [ -n "$updating" ] || [ "$other" -ef "$bin/ae" ]; then other=""; fi
if [ -n "$other" ]; then
  say "Another ae comes first on the PATH: $other"
  ask "Install this one and put it first? The other stays where it is." ||
    stop "Nothing was changed."
fi

# The running app holds a lock on this file. So does this script once it has it, and all that it starts,
# so the app can't be opened meanwhile. The file itself stays behind, so it says nothing.
data="${AE_DATA_DIR:-$HOME/.local/share/ae}"
# As Python reads it for ae itself: ~ and ~/x are in your own home folder, ~someone in theirs.
case "$data" in "~"* | ./*)
  data=$(AE_DATA="$data" perl -e '
    $_ = $ENV{AE_DATA};
    s{^(?:\./+)+(?=~)}{};
    if (s{^~([^/]*)}{}) {
      my $home = $1 eq "" ? $ENV{HOME} : (getpwnam $1)[7];
      defined $home or exit 1;
      $home =~ s{/+$}{};
      $_ = "$home$_" || "/";
    }
    print') || stop "AE_DATA_DIR is $AE_DATA_DIR, and nobody here has that name. Nothing was changed." ;;
esac
holds=""
hold_app() {
  exec 9>>"$data/service/lock"
  local result=0
  perl -e 'use Errno; open(F, ">>&=9") && flock(F, 6) and exit 0; exit($!{EWOULDBLOCK} ? 2 : 3)' || result=$?
  case $result in
    0) ;;
    2) stop "ae is running. Nothing was changed." \
      "Press Ctrl-C in the window where \`ae app\` runs, and run this again." ;;
    *) stop "Couldn't tell whether ae is running. Nothing was changed." ;;
  esac
  holds=1
}
if [ -n "$updating" ]; then
  holds=1 # update.sh does
elif [ -d "$data/service" ]; then
  hold_app
fi

# An open panel would go on with parts of the old ae and parts of the new one. It leaves a note
# with its process number. A note older than the process is from a panel that's gone.
for note in "$data/panels"/*.txt; do
  number=$(basename "$note" .txt)
  case "$number" in *[!0-9]*) continue ;; esac
  began=$(LC_ALL=C ps -o lstart= -p "$number" 2>/dev/null) || continue
  began=$(LC_ALL=C date -j -f '%a %b %d %T %Y' "$(printf '%s' "$began" | xargs)" +%s 2>/dev/null) || continue
  if [ "$began" -le "$(stat -f %m "$note")" ]; then
    stop "ae is open in another window. Nothing was changed." \
      "Close ae there (Something else, then Close ae), and run this again. Agents can stay open."
  fi
done

if [ -n "$folder" ]; then
  { mkdir -p "$folder" && [ -w "$folder" ]; } ||
    stop "Can't write to $folder." "Use --folder to choose another one."
fi

if [ -z "$uv" ]; then
  ask "ae needs uv, which wasn't found. Download it from astral.sh into $uv_folder?" ||
    stop "ae wasn't installed. If uv is already here, use --uv to say where."
  installer=$(curl -fsSL https://astral.sh/uv/install.sh) ||
    stop "Couldn't download uv from astral.sh. ae wasn't installed."
  printf '%s\n' "$installer" | env UV_UNMANAGED_INSTALL="$uv_folder" sh ||
    stop "Couldn't install uv. ae wasn't installed."
  uv="$uv_folder/uv"
  "$uv" --version >/dev/null || stop "This laptop wouldn't run $uv. ae wasn't installed."
fi

if [ -e "$bin/ae" ] && ! "$uv" tool list 2>/dev/null | grep -q '^agentic-workflows '; then
  stop "There's another ae at $bin/ae, where this one goes." \
    "ae wasn't installed. Move the other one away, then run this again."
fi

# UV_PYTHON_DOWNLOADS is only ever tightened: if it's set to never already, that stands.
if [ -n "$python" ]; then
  export UV_PYTHON_DOWNLOADS=never
elif UV_PYTHON_DOWNLOADS=never "$uv" python find --system --no-project '>= 3.10' >/dev/null 2>&1; then
  export UV_PYTHON_DOWNLOADS=never
  python='>= 3.10'
else
  ask "ae needs Python 3.10 or newer, which wasn't found. Let uv download it?" ||
    stop "ae wasn't installed. If Python is already here, use --python to say where."
  python=3.13
fi

# Without that folder the app was never opened, but it could be now.
if [ -z "$holds" ]; then
  { mkdir -p "$data" && mkdir -p -m 700 "$data/service"; } || stop "Can't make $data/service. ae wasn't installed."
  hold_app
fi

say "Installing ae with $uv"
# The version number doesn't change with every commit, so always install it again. Ready-made, the
# part for Claude Code brings a Claude Code of its own, of 150 MB. ae uses the one you have.
"$uv" tool install --quiet --python "$python" --no-binary-package claude-agent-sdk \
  --reinstall-package agentic-workflows "$repo" ||
  stop "uv couldn't install ae. What it said is above."
"$bin/ae" --help >/dev/null ||
  stop "ae was installed, but this laptop wouldn't run $bin/ae."
"$bin/ae" remove-vscode || true # VS Code support is gone: the extension goes too

if [ -n "$updating" ]; then # update.sh does the rest, and what's remembered stays as it is
  "$UV_TOOL_DIR/agentic-workflows/bin/python" -I -B "$repo/scripts/cut_off.py" || true
  exit 0
fi

# Beside it first, so there's never half a file.
{
  mkdir -p "$(dirname "$memory")" &&
    printf '%s\n' "# What install.sh was told. Delete this file to start afresh." \
      "folder=$folder" "uv=$chosen_uv" "python=$chosen_python" >"$memory.new" &&
    mv -f "$memory.new" "$memory"
} || stop "ae was installed, but $memory couldn't be saved, so next time won't remember it."

say "Installed $bin/ae"
if [ ! "$(type -P ae || true)" -ef "$bin/ae" ]; then
  put_on_path
  say "Open a new terminal, then type ae."
fi

exec 9>&- # setup can stay open for long
if [ -t 0 ] && [ "$yes" = 0 ]; then
  "$bin/ae" setup || true
else
  say "Next: ae setup"
fi
