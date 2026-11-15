#Requires -Version 5.1
<#
.SYNOPSIS
    Construit setup_hermes.exe à partir de setup_hermes.ps1 (module ps2exe, PSGallery).

.DESCRIPTION
    Installe le module ps2exe si absent (scope CurrentUser), puis compile le lanceur
    PowerShell en exécutable console. L'exe embarque setup_hermes.ps1 AVEC une archive
    zip du dépôt (git archive HEAD, injectée à la place du placeholder
    __HERMES_REPO_ARCHIVE_B64__) : il est donc autonome — hors d'un clone du dépôt, il
    extrait cette archive dans %LOCALAPPDATA%\hermes-local\smart-computer puis lance
    scripts/setup_hermes.sh via un sh.exe (Git for Windows si présent, sinon PortableGit
    téléchargé/extrait automatiquement — aucun prérequis, aucun droit admin).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\windows\build_exe.ps1
    .\setup_hermes.exe --dry-run
#>
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
# scripts\windows -> racine du dépôt (deux niveaux ; un seul niveau donnerait scripts/,
# et `git archive` depuis un sous-dossier n'archiverait que ce sous-dossier)
$repoDir = Split-Path -Parent (Split-Path -Parent $scriptDir)
if (-not (Test-Path -LiteralPath (Join-Path $repoDir '.git'))) { throw "Racine du dépôt introuvable depuis $scriptDir (attendu: $repoDir)" }

if (-not (Get-Module -ListAvailable -Name ps2exe)) {
    Write-Host "Installation du module ps2exe (CurrentUser)..."
    Install-Module -Name ps2exe -Scope CurrentUser -Force -AllowClobber
}
Import-Module ps2exe

$inFile  = Join-Path $scriptDir 'setup_hermes.ps1'
$outFile = Join-Path $scriptDir 'setup_hermes.exe'

# Archive zip du dépôt embarquée dans l'exe.
$archiveZip = Join-Path $env:TEMP ("hermes-repo-" + [guid]::NewGuid().ToString('N') + '.zip')
git -C $repoDir archive --format=zip -o $archiveZip HEAD
if ($LASTEXITCODE -ne 0) { throw "git archive a échoué dans $repoDir" }
$b64 = [Convert]::ToBase64String([System.IO.File]::ReadAllBytes($archiveZip))
Write-Host "archive zip: $((Get-Item -LiteralPath $archiveZip).Length) octets, blob base64: $($b64.Length) cars"

# Lecture explicite en UTF-8 : en PowerShell 5.1, Get-Content sans encoding suppose
# ANSI pour un fichier UTF-8 sans BOM et les accents français du lanceur se retrouvent
# brouillés dans l'exe ("tÃ©lÃ©chargement" au lieu de "téléchargement").
$src = Get-Content -Raw -Encoding UTF8 -LiteralPath $inFile
# Remplacement littéral (String.Replace, pas -replace regex) et UNIQUEMENT sur la ligne
# d'affectation : la comparaison "-ne '__HERMES_REPO_ARCHIVE_B64__'" de setup_hermes.ps1
# doit rester intacte pour détecter la présence de l'archive embarquée.
$marker = "`$RepoArchiveB64 = '__HERMES_REPO_ARCHIVE_B64__'"
if (-not $src.Contains($marker)) { throw "Ligne `$RepoArchiveB64 = '__HERMES_REPO_ARCHIVE_B64__' absente de setup_hermes.ps1" }
$src = $src.Replace($marker, "`$RepoArchiveB64 = '$b64'")
# Écriture en UTF-8 AVEC BOM : le compilateur (host PS 5.1) relit le .ps1 temporaire et
# décode correctement les accents grâce au BOM.
$tmpPs1 = Join-Path $env:TEMP ("setup_hermes-" + [guid]::NewGuid().ToString('N') + '.ps1')
[System.IO.File]::WriteAllText($tmpPs1, $src, (New-Object System.Text.UTF8Encoding $true))
Write-Host "ps1 embarqué: $((Get-Item -LiteralPath $tmpPs1).Length) octets"

try {
    Invoke-PS2EXE -InputFile $tmpPs1 -OutputFile $outFile
} finally {
    Remove-Item -LiteralPath $archiveZip, $tmpPs1 -Force -ErrorAction SilentlyContinue
}

$mo = [math]::Round((Get-Item -LiteralPath $outFile).Length / 1MB, 1)
Write-Host "Exécutable généré : $outFile ($mo Mo, archive du dépôt embarquée)"
Write-Host "Double-cliquez dessus ou lancez : .\setup_hermes.exe --help"
