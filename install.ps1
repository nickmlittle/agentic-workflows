<#
.SYNOPSIS
Install or upgrade ae on Windows. On a Mac, use install.sh.

.PARAMETER Folder
Put ae, its Python environment, uv's cache and anything that has to be downloaded here.
Use a folder of its own.

.PARAMETER Uv
Use this uv.exe.

.PARAMETER Python
Use this python.exe, 3.10 or newer.

.PARAMETER Yes
Answer yes to every question, and don't open setup.

.DESCRIPTION
The folder, uv and Python you give are remembered for next time.
#>
# Works with Windows PowerShell 5.1, the one Windows comes with. A laptop that limits what
# scripts can do often blocks .NET calls, so this uses only commands and plain operators.
# Keep it to ASCII, which 5.1 always reads correctly.
[CmdletBinding()]
param(
    [string]$Folder = '',
    [string]$Uv = '',
    [string]$Python = '',
    [switch]$Yes
)

$ErrorActionPreference = 'Stop'

function Stop-Install([string[]]$Lines) {
    foreach ($line in $Lines) { Write-Host $line }
    exit 1
}

function Confirm-Step([string]$Question) {
    if ($Yes) {
        Write-Host "$Question yes"
        return $true
    }
    if (-not $terminal) {
        Stop-Install $Question, "There's no terminal to answer in. Run this in a terminal, or add -Yes."
    }
    return (Read-Host "$Question [y/N]") -match '^\s*(y|yes)\s*$'
}

# The full path of a file, whether or not it's there, spelled the way Windows spells it:
# later it's compared with paths Windows gives back.
function Get-FullPath([string]$Path) {
    if (-not (Split-Path $Path -IsAbsolute)) { $Path = Join-Path $PWD.ProviderPath $Path }
    $Path = $Path -replace '/', '\' -replace '\\\.(?=\\|$)', ''
    $parent = '\\(?!\.\.(\\|$))[^\\]+\\\.\.(?=\\|$)'
    while ($Path -match $parent) { $Path = $Path -replace $parent, '' }
    $Path = $Path -replace '\\+$', ''
    if ($Path -match '^.:$') { return "$Path\" }
    return $Path
}

# Run a program. True if it worked. What it says on stderr doesn't stop this script.
function Test-Run([string]$Program, [string[]]$Arguments, [switch]$Quiet) {
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = -1
    try {
        if ($Quiet) { & $Program @Arguments 2>$null | Out-Null }
        else { & $Program @Arguments | Out-Host }
    } catch { Write-Host $_ }
    return $global:LASTEXITCODE -eq 0
}

# The first program of this name on the PATH, or the one at this path without its ending.
function Find-Program([string]$Name) {
    $found = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($found) { return $found.Path }
    return ''
}

function Get-Remembered([string]$Name) {
    if (-not (Test-Path -LiteralPath $memory)) { return '' }
    foreach ($line in Get-Content -LiteralPath $memory -Encoding UTF8) {
        if ($line -match "^$Name=(.*)$") { return $Matches[1] }
    }
    return ''
}

# Where a new terminal looks for programs: the laptop's folders, then the person's.
function Get-NewPath {
    foreach ($key in 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment', 'HKCU:\Environment') {
        $value = (Get-ItemProperty $key -ErrorAction SilentlyContinue).Path
        foreach ($entry in "$value" -split ';') { if ($entry) { $entry -replace '[\\/]+$', '' } }
    }
}

function Stop-AsItRuns {
    Stop-Install 'ae is running. Nothing was changed.',
        'Press Ctrl-C in the window where `ae app` runs, and run this again.'
}

function Install-Ae {
    $terminal = $true
    try { $terminal = -not [Console]::IsInputRedirected } catch { $terminal = $true }

    $userFolder = $env:USERPROFILE
    $settings = $env:AE_CONFIG_DIR
    if (-not $settings) { $settings = Join-Path $userFolder '.config\ae' }
    $memory = Join-Path $settings 'install.txt'

    if ($Folder) { $Folder = Get-FullPath $Folder } else { $Folder = Get-Remembered 'folder' }
    if ($Uv) { $Uv = Get-FullPath $Uv } else { $Uv = Get-Remembered 'uv' }
    if ($Python) { $Python = Get-FullPath $Python } else { $Python = Get-Remembered 'python' }

    if (-not (Find-Program 'git') -or -not (Test-Run 'git' '--version' -Quiet)) {
        Stop-Install "ae needs git, and it isn't installed or won't run.", 'Install git, then run this again.'
    }

    $usualFolder = Join-Path $userFolder '.local\bin'
    if ($Folder) {
        $env:UV_TOOL_DIR = Join-Path $Folder 'tools'
        $env:UV_TOOL_BIN_DIR = Join-Path $Folder 'bin'
        $env:UV_CACHE_DIR = Join-Path $Folder 'cache'
        $env:UV_PYTHON_INSTALL_DIR = Join-Path $Folder 'python'
        $env:UV_PYTHON_BIN_DIR = Join-Path $Folder 'bin'
        $uvFolder = Join-Path $Folder 'uv'
    } else {
        if (-not $env:UV_TOOL_BIN_DIR) { $env:UV_TOOL_BIN_DIR = $usualFolder }
        $uvFolder = $usualFolder
    }
    # update.ps1 installs the new one in a folder of its own, and only puts it in use once it's sure that it
    # starts. So this changes nothing outside that folder then, and the app stays closed by update.ps1 itself.
    $updating = $env:AE_UPDATING
    if ($updating) {
        $env:UV_TOOL_DIR = Join-Path $updating 'tools'
        $env:UV_TOOL_BIN_DIR = Join-Path $updating 'bin'
    }
    $bin = Get-FullPath $env:UV_TOOL_BIN_DIR

    # uv: the one asked for, or one that's already here.
    $chosenUv = $Uv
    if ($Uv) {
        if (-not (Test-Path -LiteralPath $Uv -PathType Leaf)) {
            Stop-Install "There's no uv at $Uv.", 'Use -Uv to say where it is.'
        }
    } else {
        foreach ($place in (Join-Path $uvFolder 'uv'), 'uv', (Join-Path $usualFolder 'uv')) {
            if (-not $Uv) { $Uv = Find-Program $place }
        }
    }
    if ($Uv -and -not (Test-Run $Uv '--version')) {
        Stop-Install "This laptop wouldn't run $Uv.", 'Nothing was changed. Use -Uv to choose another one.'
    }

    # Python, if it was asked for. Otherwise uv looks for one, below.
    $chosenPython = $Python
    if ($Python) {
        if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
            Stop-Install "There's no Python at $Python.", 'Use -Python to say where it is.'
        }
        $check = 'import sys; sys.exit(3 if sys.version_info < (3, 10) else 0)'
        if (-not (Test-Run $Python '-c', $check)) {
            $problem = "This laptop wouldn't run $Python."
            if ($global:LASTEXITCODE -eq 3) { $problem = "$Python is older than Python 3.10." }
            Stop-Install $problem, 'Nothing was changed. Use -Python to choose another one.'
        }
    }

    # Another ae that a terminal would run instead of this one.
    $other = Find-Program 'ae'
    if ($updating -or ($other -and (Split-Path $other -Parent) -eq $bin)) { $other = '' }
    if ($other) {
        Write-Host "Another ae comes first on the PATH: $other"
        if (-not (Confirm-Step 'Install this one and put it first? The other stays where it is.')) {
            Stop-Install 'Nothing was changed.'
        }
    }

    $data = $env:AE_DATA_DIR
    if (-not $data) { $data = Join-Path $userFolder '.local\share\ae' }
    # As Python reads it for ae itself: ~ and ~\x are in your own home folder, ~someone in theirs.
    if ($data -match '^(?:\.[\\/]+)*~([^\\/]*)(.*)$') {
        $someone, $rest = $Matches[1], $Matches[2]
        $data = $userFolder
        if ($someone -and $someone -ne $env:USERNAME) { $data = Join-Path (Split-Path $userFolder -Parent) $someone }
        $data = "$data$rest"
    }
    # The running app keeps its lock open, and then Windows doesn't remove it. One that can be removed was
    # left behind, and the app makes it again. This only tells the owner early: see while_closed.py below.
    $lock = Join-Path $data 'service\lock'
    if (-not $updating -and (Test-Path -LiteralPath $lock)) {
        try { Remove-Item -LiteralPath $lock -Force } catch { Stop-AsItRuns }
    }

    # Windows can't replace the files of an open panel, nor remove the note that it keeps open.
    # One that can be removed is from a panel that's gone.
    foreach ($note in Get-ChildItem -Path (Join-Path $data 'panels') -Filter '*.txt' -ErrorAction SilentlyContinue) {
        try { Remove-Item -LiteralPath $note.FullName } catch {
            Stop-Install 'ae is open in another window. Nothing was changed.',
                'Close ae there (Something else, then Close ae), and run this again. Agents can stay open.'
        }
    }

    if ($Folder) {
        # Writing a file is the only sure way to know: the folder's own settings can mislead.
        $trial = Join-Path $Folder '.ae-install'
        try {
            New-Item -ItemType Directory -Force $Folder | Out-Null
            Set-Content -LiteralPath $trial 'ae'
            Remove-Item -LiteralPath $trial
        } catch {
            Stop-Install "Can't write to $Folder.", 'Use -Folder to choose another one.'
        }
    }

    if (-not $Uv) {
        if (-not (Confirm-Step "ae needs uv, which wasn't found. Download it from astral.sh into ${uvFolder}?")) {
            Stop-Install "ae wasn't installed. If uv is already here, use -Uv to say where."
        }
        $env:UV_UNMANAGED_INSTALL = $uvFolder
        $download = '-NoProfile', '-Command', 'irm https://astral.sh/uv/install.ps1 | iex'
        $worked = Test-Run 'powershell' $download
        Remove-Item Env:UV_UNMANAGED_INSTALL
        $Uv = Find-Program (Join-Path $uvFolder 'uv')
        if (-not $worked -or -not $Uv) { Stop-Install "Couldn't install uv. ae wasn't installed." }
        if (-not (Test-Run $Uv '--version')) {
            Stop-Install "This laptop wouldn't run $Uv. ae wasn't installed."
        }
    }

    if (Find-Program (Join-Path $bin 'ae')) {
        $ErrorActionPreference = 'Continue'
        $ours = & $Uv tool list 2>$null | Where-Object { $_ -match '^agentic-workflows ' }
        $ErrorActionPreference = 'Stop'
        if (-not $ours) {
            Stop-Install "There's another ae in $bin, where this one goes.",
                "ae wasn't installed. Move the other one away, then run this again."
        }
    }

    # UV_PYTHON_DOWNLOADS is only ever tightened: if it's set to never already, that stands.
    $downloads = $env:UV_PYTHON_DOWNLOADS
    $env:UV_PYTHON_DOWNLOADS = 'never'
    if (-not $Python) {
        # The space keeps Windows from reading > as "write to a file" when uv is a .cmd.
        if (Test-Run $Uv 'python', 'find', '--system', '--no-project', '>= 3.10' -Quiet) {
            $Python = '>= 3.10'
        } else {
            if (-not (Confirm-Step "ae needs Python 3.10 or newer, which wasn't found. Let uv download it?")) {
                Stop-Install "ae wasn't installed. If Python is already here, use -Python to say where."
            }
            $env:UV_PYTHON_DOWNLOADS = $downloads
            $Python = '3.13'
        }
    }

    Write-Host "Installing ae with $Uv"
    # The version number doesn't change with every commit, so always install it again. Ready-made, the
    # part for Claude Code brings a Claude Code of its own, of 150 MB. ae uses the one you have.
    $install = 'tool', 'install', '--quiet', '--python', $Python, '--no-binary-package', 'claude-agent-sdk',
        '--reinstall-package', 'agentic-workflows', $PSScriptRoot
    if (-not $updating) {
        # PowerShell's own commands can't hold the app's lock, so a Python does until uv is done. uv starts
        # it, as in update.ps1. It ends with 75 if the app has the lock.
        $install = @('run', '--no-project', '--python', $Python, 'python', '-I', '-B',
            (Join-Path $PSScriptRoot 'scripts\while_closed.py'), $Uv) + $install
    }
    if (-not (Test-Run $Uv $install)) {
        if (-not $updating -and $global:LASTEXITCODE -eq 75) { Stop-AsItRuns }
        Stop-Install "uv couldn't install ae. What it said is above."
    }
    $ae = Find-Program (Join-Path $bin 'ae')
    if (-not $ae -or -not (Test-Run $ae '--help' -Quiet)) {
        Stop-Install "ae was installed, but this laptop wouldn't run it from $bin."
    }
    $null = Test-Run $ae 'remove-vscode'  # VS Code support is gone: the extension goes too

    if ($updating) { # update.ps1 does the rest, and what's remembered stays as it is
        $itsPython = Join-Path $env:UV_TOOL_DIR 'agentic-workflows\Scripts\python.exe'
        $null = Test-Run $itsPython '-I', '-B', (Join-Path $PSScriptRoot 'scripts\cut_off.py')
        exit 0
    }

    try {
        New-Item -ItemType Directory -Force $settings | Out-Null
        # Beside it first, so there's never half a file.
        Set-Content -LiteralPath "$memory.new" -Encoding UTF8 -Value @(
            '# What install.ps1 was told. Delete this file to start afresh.'
            "folder=$Folder"
            "uv=$chosenUv"
            "python=$chosenPython"
        )
        Move-Item -LiteralPath "$memory.new" -Destination $memory -Force
    } catch {
        Stop-Install "ae was installed, but $memory couldn't be saved, so next time won't remember it."
    }

    Write-Host "Installed $ae"
    $first = Find-Program 'ae'
    if (-not $first -or (Split-Path $first -Parent) -ne $bin) {
        $added = Test-Run $Uv 'tool', 'update-shell'
        $places = @(Get-NewPath)
        if (-not $added -or $places -notcontains $bin) {
            Write-Host "Couldn't add $bin to your PATH. Until it's there, run $ae"
        } else {
            $next = $places | Where-Object { $_ -eq $bin -or ($other -and $_ -eq (Split-Path $other -Parent)) } |
                Select-Object -First 1
            if ($next -eq $bin) {
                Write-Host 'Open a new terminal, then type ae.'
            } else {
                Write-Host "Windows still finds $other first. Remove that one, or run $ae"
            }
        }
    }

    if ($terminal -and -not $Yes) {
        # Not through Test-Run: setup draws a screen, so it needs the terminal itself.
        $ErrorActionPreference = 'Continue'
        & $ae setup
    } else {
        Write-Host 'Next: ae setup'
    }
    exit 0
}

# Run from an open PowerShell window, what this sets would otherwise stay set there.
$names = 'UV_TOOL_DIR', 'UV_TOOL_BIN_DIR', 'UV_CACHE_DIR', 'UV_PYTHON_INSTALL_DIR',
    'UV_PYTHON_BIN_DIR', 'UV_PYTHON_DOWNLOADS', 'UV_UNMANAGED_INSTALL'
$before = @{}
foreach ($name in $names) { $before[$name] = (Get-Item "Env:$name" -ErrorAction SilentlyContinue).Value }
try {
    Install-Ae
} finally {
    foreach ($name in $names) { Set-Item "Env:$name" $before[$name] }
}
