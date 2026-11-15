#Requires -Version 5.1
<#
.SYNOPSIS
    Lanceur Windows de l'installation Hermes Local — autonome, aucun prérequis.

.DESCRIPTION
    Deux modes pour le dépôt :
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

    Shell POSIX : sh.exe de Git for Windows s'il est présent ; sinon PortableGit est
    téléchargé (version épinglable ci-dessous) et extrait automatiquement dans
    <parent de HERMES_SETUP_DIR>\PortableGit — aucun droit administrateur requis, et
    git.exe est ajouté au PATH pour le script. HERMES_FORCE_PORTABLE_GIT=1 force ce
    chemin (tests).

    Tous les arguments sont transmis à setup_hermes.sh (ex. --dry-run, --skip-keys, -y).
    Une seule source de vérité pour l'installation : scripts/setup_hermes.sh (POSIX).

.EXAMPLE
    .\setup_hermes.exe --dry-run
    .\setup_hermes.exe --skip-keys -y

.NOTES
    Pas de bloc param() : $args conserve les arguments bruts (un param avec
    ValueFromRemainingArguments ferait perdre un tiret : --help deviendrait -help).
    Le host ps2exe normalise --xxx en -xxx et ajoute un élément non-string à $args :
    on restaure les doubles tirets et on ne garde que les chaînes.
#>
$ErrorActionPreference = 'Stop'

# Console en UTF-8 : sans cela, Windows décode la sortie du lanceur et celle de
# sh.exe (messages français accentués de setup_hermes.sh) en page de code OEM
# (CP850) et les accents s'affichent brouillés ("tÃ©lÃ©chargement", "D├®p├┤t"...).
# Best effort : sans effet silencieux si la console ne le permet pas.
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }
try { $null = chcp.com 65001 } catch { }

# Remplacé au build (build_exe.ps1) par l'archive zip du dépôt en base64.
$RepoArchiveB64 = '__HERMES_REPO_ARCHIVE_B64__'

# PortableGit utilisé si Git for Windows est absent (version épinglée, testée en CI ;
# les assets des anciennes releases restent en ligne sur github.com).
$script:PortableGitTag = 'v2.56.1.windows.1'
$script:PortableGitVer = '2.56.1'

# Chemin du lanceur : .ps1 (MyCommand.Path) ou exe ps2exe (le process courant est l'exe,
# MyCommand.Path y est vide).
$selfPath = $MyInvocation.MyCommand.Path
if (-not $selfPath) { $selfPath = [System.Diagnostics.Process]::GetCurrentProcess().MainModule.FileName }
$scriptDir = Split-Path -Parent $selfPath

function Invoke-Native {
    # Commande native avec EAP=Continue localement : en PowerShell 5.1, un stderr natif
    # avec $ErrorActionPreference='Stop' provoquerait un arrêt fatal (ex. git écrit
    # "Cloning into ..." sur stderr). Le code de retour est propagé via $global:LASTEXITCODE
    # (une variable modifiée dans une fonction reste locale sinon).
    param([string]$Exe, [string[]]$Arguments)
    $ErrorActionPreference = 'Continue'
    & $Exe @Arguments
    $global:LASTEXITCODE = $LASTEXITCODE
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

function Find-PortableSh {
    # sh.exe dans un PortableGit extrait : à la racine de $pgDir (le sfx 7z extrait le
    # contenu sans dossier racine) ou dans un sous-dossier (archive zip).
    param([string]$PgDir)
    $candidates = @(
        (Join-Path $PgDir 'bin\sh.exe'),
        (Join-Path $PgDir 'usr\bin\sh.exe')
    )
    $found = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if ($found) { return $found }
    $inner = Get-ChildItem -LiteralPath $PgDir -Directory -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($inner) {
        foreach ($rel in @('bin\sh.exe', 'usr\bin\sh.exe')) {
            $c = Join-Path $inner.FullName $rel
            if (Test-Path -LiteralPath $c) { return $c }
        }
    }
    return $null
}

function Add-PortableGitToPath {
    param([string]$Sh)
    $gitRoot = Split-Path -Parent (Split-Path -Parent $Sh)  # <root>\bin\sh.exe -> <root>
    $env:PATH = "$gitRoot\cmd;$gitRoot\bin;$gitRoot\usr\bin;$env:PATH"
}

function Use-PortableGit {
    # Télécharge et extrait PortableGit dans $PgRoot\PortableGit, met git au PATH,
    # retourne le chemin de son sh.exe. Réutilise l'extraction existante si présente.
    param([string]$PgRoot)
    $pgDir = Join-Path $PgRoot 'PortableGit'
    $cached = Find-PortableSh $pgDir
    if ($cached) { Add-PortableGitToPath $cached; return $cached }
    Write-Host "Git for Windows (sh.exe) introuvable : téléchargement de PortableGit dans $pgDir ..."
    # Auto-extracteur 7z (les releases récentes ne fournissent plus de .zip portable) :
    # lancé en silencieux avec -y -o<dir>, aucune élévation requise.
    $assetName = "PortableGit-$script:PortableGitVer-64-bit.7z.exe"
    $assetUrl = "https://github.com/git-for-windows/git/releases/download/$script:PortableGitTag/$assetName"
    Write-Host "Téléchargement de $assetName (release $script:PortableGitTag) ..."
    $sfx = Join-Path $env:TEMP ("portablegit-" + [guid]::NewGuid().ToString('N') + '.exe')
    # WebClient (et pas Invoke-WebRequest) : en PS 5.1, Invoke-WebRequest peut ne pas suivre
    # la redirection 302 de github.com vers le CDN et écrire un fichier vide.
    $wc = New-Object System.Net.WebClient
    $wc.Headers.Add('User-Agent', 'hermes-local-setup')
    $wc.DownloadFile($assetUrl, $sfx)
    $sfxSize = (Get-Item -LiteralPath $sfx).Length
    if ($sfxSize -lt 1MB) { throw "Téléchargement incomplet de PortableGit ($sfxSize octets) : $assetUrl" }
    Write-Host "Téléchargé : $([math]::Round($sfxSize / 1MB, 1)) Mo"
    New-Item -ItemType Directory -Force -Path $pgDir | Out-Null
    Write-Host "Extraction de PortableGit vers $pgDir ..."
    $logSfx = Join-Path $env:TEMP 'portablegit-extract.log'
    cmd /c "`"$sfx`" -y `"-o$pgDir`" > `"$logSfx`" 2>&1"
    if ($LASTEXITCODE -ne 0) { throw "Extraction de PortableGit a échoué (code $LASTEXITCODE)" }
    Remove-Item -LiteralPath $sfx -Force
    $sh = Find-PortableSh $pgDir
    if (-not $sh) {
        Write-Host "Contenu de $pgDir après extraction :"
        Get-ChildItem -LiteralPath $pgDir -Force -ErrorAction SilentlyContinue | ForEach-Object { Write-Host ("  " + $_.Name) }
        throw "sh.exe introuvable après extraction de PortableGit dans $pgDir"
    }
    Add-PortableGitToPath $sh
    Write-Host "PortableGit prêt : $sh"
    return $sh
}

function Ensure-Sh {
    # sh.exe de Git for Windows si présent, sinon PortableGit auto-extrait.
    param([string]$PgRoot)
    if (-not $env:HERMES_FORCE_PORTABLE_GIT) {
        $found = Find-InGitInstall 'bin\sh.exe'
        if (-not $found) { $found = Find-InGitInstall 'usr\bin\sh.exe' }
        if ($found) { return $found }
    }
    return (Use-PortableGit $PgRoot)
}

$setupDirDefault = Join-Path $env:LOCALAPPDATA 'hermes-local\smart-computer'
$setupDir = if ($env:HERMES_SETUP_DIR) { $env:HERMES_SETUP_DIR } else { $setupDirDefault }
$pgRoot = Split-Path -Parent $setupDir

$sh = Ensure-Sh $pgRoot

$shScript = Join-Path (Split-Path -Parent $scriptDir) 'setup_hermes.sh'
if (-not (Test-Path -LiteralPath $shScript)) {
    # Mode autonome : obtenir le dépôt dans HERMES_SETUP_DIR.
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
        if (-not $git) { $git = (Get-Command git.exe -ErrorAction SilentlyContinue).Source }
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
# arguments ne sont pas altérés.
$msysScript = Convert-ToMsysPath $shScript
# Le host ps2exe normalise les doubles tirets en simples (--help -> -help) : on restaure
# -- pour toute option longue reçue en -xxx (sauf -h et -y, tirets simples légitimes).
$fixedArgs = @($args | Where-Object { $_ -is [string] } | ForEach-Object {
    if ($_ -match '^-[^-].+' -and $_ -notmatch '^-h$|^-y$') { '-' + $_ } else { $_ }
})
Write-Host ("[lanceur] args reçus: " + (($args | ForEach-Object { $_.ToString() }) -join ' | ') + " -> transmis: " + ($fixedArgs -join ' | '))
$quotedArgs = @($fixedArgs | ForEach-Object { "'" + ($_ -replace "'", "'\''") + "'" })
$cmdLine = "exec '$msysScript'" + $(if ($quotedArgs.Count -gt 0) { ' ' + ($quotedArgs -join ' ') } else { '' })
Invoke-Native $sh @('-c', $cmdLine)
exit $LASTEXITCODE
