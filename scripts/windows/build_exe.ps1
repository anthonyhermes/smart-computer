#Requires -Version 5.1
<#
.SYNOPSIS
    Construit setup_hermes.exe à partir de setup_hermes.ps1 (module ps2exe, PSGallery).

.DESCRIPTION
    Installe le module ps2exe si absent (scope CurrentUser), puis compile le
    lanceur PowerShell en exécutable console. L'exe généré embarque
    setup_hermes.ps1 et appelle setup_hermes.sh via le sh.exe de Git for Windows :
    il doit rester dans scripts/windows, à côté de setup_hermes.ps1 (setup_hermes.sh est dans scripts/).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\windows\build_exe.ps1
    .\setup_hermes.exe --dry-run
#>
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Get-Module -ListAvailable -Name ps2exe)) {
    Write-Host "Installation du module ps2exe (CurrentUser)..."
    Install-Module -Name ps2exe -Scope CurrentUser -Force -AllowClobber
}
Import-Module ps2exe

$inFile  = Join-Path $scriptDir 'setup_hermes.ps1'
$outFile = Join-Path $scriptDir 'setup_hermes.exe'
Invoke-PS2EXE -InputFile $inFile -OutputFile $outFile

Write-Host "Exécutable généré : $outFile"
Write-Host "Double-cliquez dessus ou lancez : .\setup_hermes.exe --help"
