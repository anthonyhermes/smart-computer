#!/bin/bash
# Script d'installation pour Hermes Local
# Ce script installe les dépendances et configure l'environnement

set -e

echo "=========================================="
echo "Installation de Hermes Local"
echo "=========================================="
echo ""

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "Erreur : Python 3 non trouvé"
    exit 1
fi

PYTHON=$(command -v python3)
PYTHON_VERSION=$($PYTHON --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1-2)

# Tout est contenu dans le dossier local smart-computer (aucun fichier hors du depot).
REPO_DIR=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd)
HERMES_BASE_DIR=${HERMES_BASE_DIR:-$REPO_DIR/.hermes_local}
export HERMES_BASE_DIR
export OLLAMA_MODELS="${OLLAMA_MODELS:-$REPO_DIR/.ollama/models}"

echo "Python détecté : $PYTHON ($PYTHON_VERSION)"

# Détection de l'OS (Git Bash / MSYS2 sur Windows 11 rapporte MINGW*/MSYS*)
OS_NAME="$(uname -s)"
IS_WINDOWS=0
case "$OS_NAME" in
    MINGW*|MSYS*|CYGWIN*) IS_WINDOWS=1 ;;
esac
if [ "$IS_WINDOWS" -eq 1 ]; then
    echo "Environnement Windows détecté (Git Bash/MSYS2)"
fi

# Vérifier uv
if ! command -v uv &> /dev/null; then
    echo "Installation de uv..."
    if [ "$IS_WINDOWS" -eq 1 ]; then
        # Installeur Windows officiel (PowerShell) : le script Linux ne convient pas sous Git Bash
        powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
    else
        curl -LsSf --proto '=https' --tlsv1.2 https://astral.sh/uv/install.sh | sh
    fi
    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"
fi

echo "uv détecté : $(uv --version)"
echo ""

# Créer l'environnement virtuel (Python 3.12, isolé de l'interpréteur système)
VENV_DIR="${HERMES_VENV_DIR:-$REPO_DIR/.venv}"
echo "Création de l'environnement virtuel dans $VENV_DIR..."
uv venv "$VENV_DIR" --python 3.12

# Activer l'environnement (Scripts/ sous Windows, bin/ sous POSIX)
if [ "$IS_WINDOWS" -eq 1 ]; then
    ACTIVATE_SCRIPT="$VENV_DIR/Scripts/activate"
else
    ACTIVATE_SCRIPT="$VENV_DIR/bin/activate"
fi
source "$ACTIVATE_SCRIPT"

# Installer les dépendances
echo "Installation des dépendances..."
uv pip install -r requirements.txt

echo ""
echo "=========================================="
echo "Vérification de l'installation"
echo "=========================================="
echo ""

# Vérifier Ollama
echo "Vérification d'Ollama..."
if command -v ollama &> /dev/null; then
    echo "Ollama est installé"
    if curl -s http://127.0.0.1:11434/api/tags &> /dev/null; then
        echo "Ollama est en cours d'exécution"
    else
        echo "Ollama n'est pas en cours d'exécution. Pour le démarrer :"
        echo "  ollama serve"
    fi
else
    echo "Ollama n'est pas installé. Pour l'installer :"
    echo "  curl -fsSL https://ollama.com/install.sh | sh"
fi

echo ""

# Vérifier les modèles requis (liste centralisée dans hermes_local/core/config.py)
echo "Vérification des modèles Ollama..."
REQUIRED_MODELS=$($PYTHON -c "from config import Config; print(' '.join(Config.OLLAMA_MODELS_REQUIRED))" 2>/dev/null || echo "qwen3.5:2b bge-m3 glm-ocr")
MISSING_MODELS=0
for model in $REQUIRED_MODELS; do
    # L'API Ollama renvoie du JSON compact ("name":"...") : autoriser l'espace éventuel
    if curl -s http://127.0.0.1:11434/api/tags | grep -q "\"name\": *\"$model\""; then
        echo "  ✓ $model est disponible"
    else
        echo "  ✗ $model n'est pas disponible"
        MISSING_MODELS=1
    fi
done

if [ $MISSING_MODELS -eq 1 ]; then
    echo ""
    echo "Pour installer les modèles manquants :"
    for model in $REQUIRED_MODELS; do
        echo "  ollama pull $model"
    done
fi

echo ""

# Vérifier Argos Translate
echo "Vérification d'Argos Translate..."
if $PYTHON -c "import argostranslate" 2> /dev/null; then
    echo "Argos Translate est installé"
else
    echo "Argos Translate n'est pas disponible"
fi

echo ""
echo "=========================================="
echo "Configuration"
echo "=========================================="
echo ""

# Créer le fichier de configuration
CONFIG_FILE="$HERMES_BASE_DIR/config_local.py"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "Création du fichier de configuration par défaut..."
    cat > "$CONFIG_FILE" << 'EOF'
from config import Config

# Personnaliser les paramètres ici
# Config.OLLAMA_HOST = "http://127.0.0.1:11434"
# Config.MISTRAL_API_KEY = "votre_clé_api"
# Config.BASE_DIR = "chemin/vers/votre/dossier"
EOF
    echo "Fichier de configuration créé : $CONFIG_FILE"
else
    echo "Fichier de configuration existant : $CONFIG_FILE"
fi

echo ""

# Créer les dossiers nécessaires
echo "Création des dossiers..."
mkdir -p "$HERMES_BASE_DIR/cache"
mkdir -p "$HERMES_BASE_DIR/logs"
mkdir -p "$HERMES_BASE_DIR/kb/vector_db"
mkdir -p "$HERMES_BASE_DIR/espace_pro/documents"
mkdir -p "$HERMES_BASE_DIR/espace_pro/notes"
mkdir -p "$HERMES_BASE_DIR/espace_pro/projets"
mkdir -p "$HERMES_BASE_DIR/espace_prive/notes"
mkdir -p "$HERMES_BASE_DIR/espace_prive/taches"
mkdir -p "$HERMES_BASE_DIR/espace_prive/idees"
mkdir -p "$HERMES_BASE_DIR/tri/input"
mkdir -p "$HERMES_BASE_DIR/espace_prive/verrouille"
chmod 700 "$HERMES_BASE_DIR"
chmod 700 "$HERMES_BASE_DIR/espace_prive/verrouille"

echo ""
echo "=========================================="
echo "Installation terminée !"
echo "=========================================="
echo ""
echo "Pour commencer :"
echo "  1. Démarrez Ollama : ollama serve"
echo "  2. Activez l'environnement : source $ACTIVATE_SCRIPT"
echo "  3. Testez l'installation : python3 -c \"from hermes_local.core.ia_local import ia_manager; print(ia_manager.get_status())\""
echo ""
echo "Sous Windows 11 natif (PowerShell) : powershell -ExecutionPolicy Bypass -File scripts/windows/install.ps1"
echo ""
