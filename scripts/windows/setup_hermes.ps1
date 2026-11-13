#Requires -Version 5.1
<#
.SYNOPSIS
    Lanceur Windows natif pour setup_hermes.sh (Hermes Local).

.DESCRIPTION
    Délègue à setup_hermes.sh via le sh.exe de Git for Windows (Git Bash),
    en transmettant tous les arguments (ex. --dry-run, --skip-keys, -y).
    Une seule source de vérité : le script POSIX ; ce fichier n'est qu'un pont.
    Peut être compilé en setup_hermes.exe via build_exe.ps1.
#>
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$LauncherArgs
)
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$shScript = Join-Path (Split-Path -Parent $scriptDir) 'setup_hermes.sh'
if (-not (Test-Path -LiteralPath $shScript)) {
    Write-Error "setup_hermes.sh introuvable dans scripts/ : $shScript"
    exit 1
}

$shCandidates = @(
    (Join-Path $env:ProgramFiles 'Git\bin\sh.exe'),
    (Join-Path $env:ProgramFiles 'Git\usr\bin\sh.exe'),
    (Join-Path ${env:ProgramFiles(x86)} 'Git\bin\sh.exe'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Git\bin\sh.exe')
)
$shCmd = Get-Command sh.exe -ErrorAction SilentlyContinue
if ($shCmd) { $shCandidates += $shCmd.Source }
$sh = $shCandidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
if (-not $sh) {
    Write-Error "Git Bash (sh.exe) introuvable. Installez Git for Windows : https://git-scm.com/download/win"
    exit 1
}

& $sh $shScript @LauncherArgs
exit $LASTEXITCODE
