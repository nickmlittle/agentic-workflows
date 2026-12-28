<#
.SYNOPSIS
Update ae on Windows, or go back to the one from before the last update. On a Mac, use update.sh.

.PARAMETER Back
Go back to the ae from before the last update, with the app's data from then. It says what that
means, and asks first.

.DESCRIPTION
Without -Back it gets what's on GitHub's main and installs it. Close the app first.
#>
# It only finds a Python to run scripts\update.py with. That has to be another one than ae's own, which
# is replaced: Windows keeps the files of a program that runs locked.
# As in install.ps1: for Windows PowerShell 5.1, with only commands and plain operators, in ASCII.
[CmdletBinding()]
param([switch]$Back)

$ErrorActionPreference = 'Stop'

function Stop-Update([string[]]$Lines) {
    foreach ($line in $Lines) { Write-Host $line }
    exit 1
}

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

function Update-Ae {
    $settings = $env:AE_CONFIG_DIR
    if (-not $settings) { $settings = Join-Path $env:USERPROFILE '.config\ae' }
    $memory = Join-Path $settings 'install.txt'
    $folder = Get-Remembered 'folder'
    $uv = Get-Remembered 'uv'
    $python = Get-Remembered 'python'

    # The same places as in install.ps1.
    $usualFolder = Join-Path $env:USERPROFILE '.local\bin'
    if ($folder) {
        $env:UV_TOOL_DIR = Join-Path $folder 'tools'
        $env:UV_TOOL_BIN_DIR = Join-Path $folder 'bin'
        $env:UV_CACHE_DIR = Join-Path $folder 'cache'
        $env:UV_PYTHON_INSTALL_DIR = Join-Path $folder 'python'
        $env:UV_PYTHON_BIN_DIR = Join-Path $folder 'bin'
        $uvFolder = Join-Path $folder 'uv'
    } else {
        if (-not $env:UV_TOOL_BIN_DIR) { $env:UV_TOOL_BIN_DIR = $usualFolder }
        $uvFolder = $usualFolder
    }
    foreach ($place in (Join-Path $uvFolder 'uv'), 'uv', (Join-Path $usualFolder 'uv')) {
        if (-not $uv) { $uv = Find-Program $place }
    }
    if (-not $uv -or -not (Test-Path -LiteralPath $uv -PathType Leaf)) {
        Stop-Update "There's no uv. Nothing was changed.", 'Run install.ps1 first.'
    }

    $does = '-I', '-B', (Join-Path $PSScriptRoot 'scripts\update.py'), '--uv', $uv
    if ($Back) { $does += '--back' }
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = 1
    if ($python) {
        & $python @does
    } else {
        # uv starts the one it finds. Asked where that is, PowerShell could misread its path.
        $env:UV_PYTHON_DOWNLOADS = 'never'
        & $uv run --no-project --python '>= 3.10' python @does
    }
    exit $global:LASTEXITCODE
}

# Run from an open PowerShell window, what this sets would otherwise stay set there.
$names = 'UV_TOOL_DIR', 'UV_TOOL_BIN_DIR', 'UV_CACHE_DIR', 'UV_PYTHON_INSTALL_DIR',
    'UV_PYTHON_BIN_DIR', 'UV_PYTHON_DOWNLOADS'
$before = @{}
foreach ($name in $names) { $before[$name] = (Get-Item "Env:$name" -ErrorAction SilentlyContinue).Value }
try {
    Update-Ae
} finally {
    foreach ($name in $names) { Set-Item "Env:$name" $before[$name] }
}
