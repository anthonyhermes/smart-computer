#Requires -Version 5.1
<#
.SYNOPSIS
    Lanceur Windows de l'installation Hermes Local — autonome ou adossé au dépôt.

.DESCRIPTION
    Deux modes :
    - Mode dépôt : si scripts/setup_hermes.sh existe à côté du lanceur (dossier du dépôt
      cloné), il est exécuté tel quel.
    - Mode autonome : sinon, le dépôt public est cloné (--depth 1) dans HERMES_SETUP_DIR
      (défaut %LOCALAPPDATA%\hermes-local\smart-computer) — ou mis à jour s'il y est déjà —
      puis c'est le scripts/setup_hermes.sh de ce clone qui est exécuté. L'exécutable
      compilé par ps2exe (build_exe.ps1) embarque ce script : il fonctionne donc depuis
      n'importe quel dossier, par simple double-clic.
    Dans les deux cas, l'exécution passe par le sh.exe de Git for Windows et tous les
    arguments sont transmis (ex. --dry-run, --skip-keys, -y).
    Une seule source de vérité pour l'installation : scripts/setup_hermes.sh (POSIX).

.PARAMETER LauncherArgs
    Arguments transmis tels quels à setup_hermes.sh.

.EXAMPLE
    .\setup_hermes.exe --dry-run
    .\setup_hermes.exe --skip-keys -y
#>
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$LauncherArgs
)
$ErrorActionPreference = 'Stop'

# Chemin du lanceur : .ps1 (MyCommand.Path) ou exe ps2exe (le process courant est l'exe,
# MyCommand.Path y est vide).
$selfPath = $MyInvocation.MyCommand.Path
if (-not $selfPath) { $selfPath = [System.Diagnostics.Process]::GetCurrentProcess().MainModule.FileName }
$scriptDir = Split-Path -Parent $selfPath

function Invoke-Native {
    # Commande native avec EAP=Continue localement : en PowerShell 5.1, un stderr natif
    # avec $ErrorActionPreference='Stop' provoquerait un arrêt fatal (ex. git clone
    # écrit "Cloning into ..." sur stderr). Le code de retour reste lisible via
    # $LASTEXITCODE après l'appel.
    param([string]$Exe, [string[]]$Arguments)
    $ErrorActionPreference = 'Continue'
    & $Exe @Arguments
}

function Find-InGitInstall {
    param([string]$Relative)
    $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)})
    if ($env:LOCALAPPDATA) { $roots += (Join-Path $env:LOCALAPPDATA 'Programs') }
    $candidates = foreach ($root in ($roots | Where-Object { $_ })) { Join-Path $root "Git\$Relative" }
    $found = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if ($found) { return $found }
    $cmd = Get-Command (Split-Path -Leaf $Relative) -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

$sh = Find-InGitInstall 'bin\sh.exe'
if (-not $sh) { $sh = Find-InGitInstall 'usr\bin\sh.exe' }
if (-not $sh) {
    Write-Error "Git Bash (sh.exe) introuvable. Installez Git for Windows : https://git-scm.com/download/win"
    exit 1
}

$shScript = Join-Path (Split-Path -Parent $scriptDir) 'setup_hermes.sh'
if (-not (Test-Path -LiteralPath $shScript)) {
    # Mode autonome : cloner (ou mettre à jour) le dépôt public.
    $repoUrl  = if ($env:HERMES_REPO_URL)  { $env:HERMES_REPO_URL }  else { 'https://github.com/anthonyhermes/smart-computer.git' }
    $branch   = if ($env:HERMES_BRANCH)    { $env:HERMES_BRANCH }    else { 'main' }
    $setupDir = if ($env:HERMES_SETUP_DIR) { $env:HERMES_SETUP_DIR } else { Join-Path $env:LOCALAPPDATA 'hermes-local\smart-computer' }
    $git = Find-InGitInstall 'cmd\git.exe'
    if (-not $git) { $git = Find-InGitInstall 'bin\git.exe' }
    if (-not $git) {
        Write-Error "git.exe introuvable (requis en mode autonome). Installez Git for Windows : https://git-scm.com/download/win"
        exit 1
    }
    if (Test-Path -LiteralPath (Join-Path $setupDir '.git')) {
        Write-Host "Mise à jour du dépôt existant : $setupDir"
        Invoke-Native $git @('-C', $setupDir, 'fetch', '--depth', '1', 'origin', $branch)
        Invoke-Native $git @('-C', $setupDir, 'reset', '--hard', 'FETCH_HEAD')
        if ($LASTEXITCODE -ne 0) { Write-Error "Échec de la mise à jour du dépôt dans $setupDir"; exit 1 }
    } else {
        Write-Host "Clonage de $repoUrl (branche $branch) dans $setupDir ..."
        $parent = Split-Path -Parent $setupDir
        if ($parent) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
        Invoke-Native $git @('clone', '--depth', '1', '--branch', $branch, $repoUrl, $setupDir)
        if ($LASTEXITCODE -ne 0) { Write-Error "git clone a échoué ($repoUrl -> $setupDir)"; exit 1 }
    }
    $shScript = Join-Path $setupDir 'scripts\setup_hermes.sh'
}

if (-not (Test-Path -LiteralPath $shScript)) {
    Write-Error "setup_hermes.sh introuvable : $shScript"
    exit 1
}

Invoke-Native $sh (@($shScript) + @($LauncherArgs))
exit $LASTEXITCODE
