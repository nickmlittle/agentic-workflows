<#
.SYNOPSIS
Try ae with the real Claude Code on this Windows laptop. It asks one thing: where programs may run.

.DESCRIPTION
For the branch 112-sessions only. It comes out before that's merged.

Run from a copy of the repo at ae-try in the temporary folder, it removes that copy when it's done.
The ae that's installed and its settings stay as they are.
#>
# The same limits as install.ps1: Windows PowerShell 5.1, only commands and plain operators, ASCII.
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$origin = 'https://github.com/nickmlittle/agentic-workflows.git'
$copy = Split-Path $PSScriptRoot -Parent
$note = Join-Path $env:TEMP 'ae-try-said.txt'
$last = 'Claude Code: stopped before the end'

# These four are as in install.ps1.
function Get-FullPath([string]$Path) {
    if (-not (Split-Path $Path -IsAbsolute)) { $Path = Join-Path $PWD.ProviderPath $Path }
    $Path = $Path -replace '/', '\' -replace '\\\.(?=\\|$)', ''
    $parent = '\\(?!\.\.(\\|$))[^\\]+\\\.\.(?=\\|$)'
    while ($Path -match $parent) { $Path = $Path -replace $parent, '' }
    $Path = $Path -replace '\\+$', ''
    if ($Path -match '^.:$') { return "$Path\" }
    return $Path
}

function Test-Run([string]$Program, [string[]]$Arguments) {
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = -1
    try { & $Program @Arguments 2>$null | Out-Null } catch { return $false }
    return $global:LASTEXITCODE -eq 0
}

function Find-Program([string]$Name) {
    $found = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($found) { return $found.Path }
    return ''
}

function Get-Remembered([string]$Name) {
    $settings = $env:AE_CONFIG_DIR
    if (-not $settings) { $settings = Join-Path $env:USERPROFILE '.config\ae' }
    $memory = Join-Path $settings 'install.txt'
    if (-not (Test-Path -LiteralPath $memory)) { return '' }
    foreach ($line in Get-Content -LiteralPath $memory -Encoding UTF8) {
        if ($line -match "^$Name=(.*)$") { return $Matches[1] }
    }
    return ''
}

# The one question. Empty means the usual places.
function Read-Folder([string]$Offered) {
    if ($Offered -and -not (Test-Path -LiteralPath $Offered -PathType Container)) { $Offered = '' }
    $question = 'Folder where programs may run (Enter if that is anywhere)'
    if ($Offered) { $question = "Folder where programs may run (Enter for $Offered)" }
    while ($true) {
        $said = "$(Read-Host $question)" -replace '^[\s"'']+|[\s"'']+$', ''
        if (-not $said) { return $Offered }
        $path = $said
        try { $path = Get-FullPath $said } catch { $path = $said }
        if (Test-Path -LiteralPath $path -PathType Container) { return $path }
        Write-Host "There's no folder $path. Try again."
    }
}

function Start-Trial {
    $folder = Read-Folder (Get-Remembered 'folder')
    $helper = Join-Path $PSScriptRoot 'try_on_windows.py'
    $options = @($helper, $note)
    if ($folder) { $options += '--folder', $folder }

    # The Python of an ae that's installed: in that folder, or else in the usual place.
    $places = @()
    if ($folder) { $places += Join-Path $folder 'tools' }
    if ($env:UV_TOOL_DIR) { $places += $env:UV_TOOL_DIR }
    if ($env:APPDATA) { $places += Join-Path $env:APPDATA 'uv\tools' }
    foreach ($place in $places) {
        $python = Join-Path $place 'agentic-workflows\Scripts\python.exe'
        if ((Test-Path -LiteralPath $python -PathType Leaf) -and (Test-Run $python '--version')) {
            # Without a pipe, or Ctrl+C would end it before it has ended Claude Code.
            $ErrorActionPreference = 'Continue'
            & $python @options
            return
        }
    }

    $places = @(Get-Remembered 'uv')
    if ($folder) {
        $places += Join-Path $folder 'uv\uv'
        $env:UV_CACHE_DIR = Join-Path $folder 'cache'
        $env:UV_PYTHON_INSTALL_DIR = Join-Path $folder 'python'
    }
    $places += 'uv', (Join-Path $env:USERPROFILE '.local\bin\uv')
    foreach ($place in $places) {
        $uv = ''
        if ($place) { $uv = Find-Program $place }
        if ($uv -and (Test-Run $uv '--version')) {
            $ErrorActionPreference = 'Continue'
            & $uv run --quiet --no-project python @options
            return
        }
    }
    $script:last = "Claude Code: not tried, as there's no ae and no uv here that may run"
}

function Read-Git([string[]]$Arguments) {
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = -1
    $said = & git -C $copy @Arguments 2>$null
    if ($global:LASTEXITCODE -ne 0) { return 'git failed' }
    return "$said"
}

# Whether the copy is right in the temporary folder. Windows can write one folder in two ways, as short
# names like PROGRA~1 show, so this doesn't compare names: a file put in one has to show up in the other.
function Test-InTemp {
    $name = "ae-try-$(Get-Random).txt"
    $mark = Join-Path $env:TEMP $name
    New-Item -ItemType File -Path $mark | Out-Null
    try { return Test-Path -LiteralPath (Join-Path (Split-Path $copy -Parent) $name) }
    finally { Remove-Item -LiteralPath $mark }
}

# Why this copy isn't removed. Empty if it's the one that was made for this, with nothing of anyone's in it.
function Get-ReasonToKeep {
    if ((Split-Path $copy -Leaf) -ne 'ae-try' -or -not (Test-InTemp)) {
        return "it isn't ae-try in the temporary folder"
    }
    if ("$((Get-Item -LiteralPath $copy -Force).Attributes)" -match 'ReparsePoint') { return "it's a link" }
    # Without its own .git, git would answer for a folder around it.
    if (-not (Test-Path -LiteralPath (Join-Path $copy '.git') -PathType Container)) { return "it isn't a clone" }
    if ((Read-Git 'remote', 'get-url', 'origin') -ne $origin) { return 'it was cloned from somewhere else' }
    if (Read-Git 'status', '--porcelain', '--ignored', '--untracked-files=all') {
        return "there's something in it that wasn't cloned"
    }
    if ((Read-Git 'log', '--oneline', 'HEAD', '--branches', '--not', '--remotes') -or (Read-Git 'stash', 'list')) {
        return 'it has work that is nowhere else'
    }
    return ''
}

function Remove-Copy {
    $why = Get-ReasonToKeep
    if (-not $why) {
        try { Remove-Item -LiteralPath $copy -Recurse -Force } catch { $why = "$_" }
        if (-not $why) { return }
    }
    Write-Host "This copy stays, as ${why}: $copy"
}

try {
    if (Test-Path -LiteralPath $note) { Remove-Item -LiteralPath $note }
    Start-Trial
} catch {
    Write-Host $_
} finally {
    # Also after Ctrl+C.
    if (Test-Path -LiteralPath $note) {
        $last = Get-Content -LiteralPath $note
        Remove-Item -LiteralPath $note
    }
    try { Remove-Copy } catch { Write-Host "This copy stays: $copy. $_" }
    Write-Host ''
    Write-Host $last
}
