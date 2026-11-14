#Requires -Version 5.1
<#
.SYNOPSIS
    Lanceur Windows de l'installation Hermes Local — autonome ou adossé au dépôt.

.DESCRIPTION
    Deux modes :
    - Mode dépôt : si scripts/setup_hermes.sh existe à côté du lanceur (dossier du dépôt
      cloné), il est exécuté tel quel.
    - Mode autonome : sinon, l'archive zip du dépôt embarquée dans l'exe (placeholder
      __HERMES_REPO_ARCHIVE_B64__, remplacée au build par build_exe.ps1 via git archive)
      est extraite dans HERMES_SETUP_DIR (défaut %LOCALAPPDATA%\hermes-local\smart-computer),
      puis c'est le scripts/setup_hermes.sh extrait qui est exécuté. Aucun accès réseau
      n'est nécessaire pour le code lui-même (le dépôt étant privé, pas de clone anonyme).
      Si le script est lancé brut (.ps1, sans archive embarquée), c'est un clone git du
      dépôt qui est utilisé à la place (HERMES_REPO_URL / HERMES_BRANCH) — réservé aux
      collaborateurs ayant accès au dépôt.
    Dans tous les cas, l'exécution passe par le sh.exe de Git for Windows et tous les
    arguments sont transmis (ex. --dry-run, --skip-keys, -y).
    Une seule source de vérité pour l'installation : scripts/setup_hermes.sh (POSIX).

.EXAMPLE
    .\setup_hermes.exe --dry-run
    .\setup_hermes.exe --skip-keys -y

.NOTES
    Pas de bloc param() : $args conserve les arguments bruts (un param avec
    ValueFromRemainingArguments ferait perdre un tiret : --help deviendrait -help).
#>
$ErrorActionPreference = 'Stop'

# Remplacé au build (build_exe.ps1) par l'archive zip du dépôt en base64.
$RepoArchiveB64 = '__HERMES_REPO_ARCHIVE_B64__'

# Chemin du lanceur : .ps1 (MyCommand.Path) ou exe ps2exe (le process courant est l'exe,
# MyCommand.Path y est vide).
$selfPath = $MyInvocation.MyCommand.Path
if (-not $selfPath) { $selfPath = [System.Diagnostics.Process]::GetCurrentProcess().MainModule.FileName }
$scriptDir = Split-Path -Parent $selfPath

function Invoke-Native {
    # Commande native avec EAP=Continue localement : en PowerShell 5.1, un stderr natif
    # avec $ErrorActionPreference='Stop' provoquerait un arrêt fatal (ex. git écrit
    # "Cloning into ..." sur stderr). Le code de retour reste lisible via $LASTEXITCODE.
    param([string]$Exe, [string[]]$Arguments)
    $ErrorActionPreference = 'Continue'
    & $Exe @Arguments
}

function Convert-ToMsysPath {
    # C:\foo\bar -> /c/foo/bar pour sh.exe (MSYS comprend nativement /c/...).
    param([string]$Path)
    if ($Path -match '^([A-Za-z]):[\\/](.*)$') {
        return '/' + $Matches[1].ToLower() + '/' + ($Matches[2] -replace '\\', '/')
    }
    return $Path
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
    # Mode autonome : obtenir le dépôt dans HERMES_SETUP_DIR.
    $setupDir = if ($env:HERMES_SETUP_DIR) { $env:HERMES_SETUP_DIR } else { Join-Path $env:LOCALAPPDATA 'hermes-local\smart-computer' }
    if ($RepoArchiveB64 -and ($RepoArchiveB64 -ne '__HERMES_REPO_ARCHIVE_B64__')) {
        # Archive embarquée dans l'exe : extraire puis copier (écrase les fichiers du dépôt,
        # conserve le reste : .venv, etc.).
        Write-Host "Extraction du dépôt embarqué dans $setupDir ..."
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = Join-Path $env:TEMP ("hermes-repo-" + [guid]::NewGuid().ToString('N') + '.zip')
        $extract = Join-Path $env:TEMP ("hermes-repo-" + [guid]::NewGuid().ToString('N'))
        [System.IO.File]::WriteAllBytes($zip, [Convert]::FromBase64String($RepoArchiveB64))
        [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $extract)
        New-Item -ItemType Directory -Force -Path $setupDir | Out-Null
        Copy-Item -Path (Join-Path $extract '*') -Destination $setupDir -Recurse -Force
        Remove-Item -LiteralPath $zip, $extract -Recurse -Force
    } else {
        # .ps1 lancé brut (pas d'archive embarquée) : clone git (accès dépôt requis).
        $repoUrl = if ($env:HERMES_REPO_URL) { $env:HERMES_REPO_URL } else { 'https://github.com/anthonyhermes/smart-computer.git' }
        $branch  = if ($env:HERMES_BRANCH)  { $env:HERMES_BRANCH }  else { 'main' }
        $git = Find-InGitInstall 'cmd\git.exe'
        if (-not $git) { $git = Find-InGitInstall 'bin\git.exe' }
        if (-not $git) {
            Write-Error "git.exe introuvable. Installez Git for Windows : https://git-scm.com/download/win"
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
    }
    $shScript = Join-Path $setupDir 'scripts\setup_hermes.sh'
}

if (-not (Test-Path -LiteralPath $shScript)) {
    Write-Error "setup_hermes.sh introuvable : $shScript"
    exit 1
}

# Appel via `sh -c` avec le chemin du script en POSIX : la conversion de chemins MSYS
# sur la ligne de commande est imprévisible (MSYS_NO_PATHCONV, guillemets de pwsh) et
# peut empêcher sh de trouver le script ; en -c, bash reçoit le chemin tel quel et les
# arguments (--help, --dry-run, ...) ne sont pas altérés.
$msysScript = Convert-ToMsysPath $shScript
# Le host ps2exe normalise les doubles tirets en simples (--help -> -help) : on restaure
# -- pour toute option longue reçue en -xxx (sauf -h et -y qui sont bien des tirets simples).
$fixedArgs = @($args | Where-Object { $_ -is [string] } | ForEach-Object {
    if ($_ -match '^-[^-].+' -and $_ -notmatch '^-h$|^-y$') { '-' + $_ } else { $_ }
})
Write-Host ("[lanceur] args reçus: " + ($args -join ' | ') + " -> transmis: " + ($fixedArgs -join ' | '))
$quotedArgs = @($fixedArgs | ForEach-Object { "'" + ($_ -replace "'", "'\''") + "'" })
$cmdLine = "exec '$msysScript'" + $(if ($quotedArgs.Count -gt 0) { ' ' + ($quotedArgs -join ' ') } else { '' })
Invoke-Native $sh @('-c', $cmdLine)
exit $LASTEXITCODE
