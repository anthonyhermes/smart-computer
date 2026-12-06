# Script d'installation pour Hermes Local (Windows 11, PowerShell natif)
# Utilisation : powershell -ExecutionPolicy Bypass -File install.ps1

$ErrorActionPreference = "Stop"

Write-Host "=========================================="
Write-Host "Installation de Hermes Local (Windows 11)"
Write-Host "=========================================="
Write-Host ""

# Forcer UTF-8 pour la console (affichage correct des accents/symboles)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"

# Vérifier Python
$python = Get-Command python3 -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command python -ErrorAction SilentlyContinue
}
if (-not $python) {
    Write-Host "Erreur : Python 3 non trouvé. Installez Python 3.12+ depuis https://python.org"
    exit 1
}
Write-Host "Python détecté : $($python.Source)"

# Vérifier uv
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installation de uv (installeur Windows officiel)..."
    powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
    $repoDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
    $env:UV_INSTALL_DIR = if ($env:UV_INSTALL_DIR) { $env:UV_INSTALL_DIR } else { Join-Path $repoDir ".local\bin" }
    $env:Path = "$env:UV_INSTALL_DIR;$env:USERPROFILE\.local\bin;$env:Path"
}
Write-Host "uv détecté : $(uv --version)"
Write-Host ""

# Créer l'environnement virtuel (Python 3.12, isolé)
$repoDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$venvDir = if ($env:HERMES_VENV_DIR) { $env:HERMES_VENV_DIR } else { Join-Path $repoDir ".venv" }
Write-Host "Création de l'environnement virtuel dans $venvDir..."
uv venv $venvDir --python 3.12

# Installer les dépendances
Write-Host "Installation des dépendances..."
uv pip install --python $venvDir\Scripts\python.exe -r requirements.txt

Write-Host ""
Write-Host "=========================================="
Write-Host "Vérification d'Ollama"
Write-Host "=========================================="
try {
    $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
    Write-Host "Ollama est en cours d'exécution. Modèles :"
    foreach ($m in $tags.models) { Write-Host "  - $($m.name)" }
} catch {
    Write-Host "Ollama n'est pas en cours d'exécution."
    Write-Host "Installez-le depuis https://ollama.com puis lancez : ollama serve"
}

Write-Host ""
Write-Host "=========================================="
Write-Host "Dossiers"
Write-Host "=========================================="
$baseDir = if ($env:HERMES_BASE_DIR) { $env:HERMES_BASE_DIR } else { Join-Path $repoDir ".hermes_local" }
New-Item -ItemType Directory -Force -Path "$baseDir\cache", "$baseDir\logs", "$baseDir\espace_pro\documents", "$baseDir\espace_prive\notes" | Out-Null

Write-Host ""
Write-Host "=========================================="
Write-Host "Installation terminée !"
Write-Host "=========================================="
Write-Host "Pour commencer :"
Write-Host "  1. Démarrez Ollama : ollama serve"
Write-Host "  2. Activez l'environnement : $venvDir\Scripts\Activate.ps1"
Write-Host "  3. Testez : python -c \"from hermes_local.core.ia_local import ia_manager; print(ia_manager.get_status())\""
Write-Host "  4. Vérifiez : bash scripts/verify.sh sous Git Bash (depuis la racine du dépôt)"
