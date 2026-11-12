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

echo "Python détecté : $PYTHON ($PYTHON_VERSION)"

# Vérifier uv
if ! command -v uv &> /dev/null; then
    echo "Installation de uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

echo "uv détecté : $(uv --version)"
echo ""

# Créer l'environnement virtuel
VENV_DIR="${HOME}/.hermes_local/.venv"
echo "Création de l'environnement virtuel dans $VENV_DIR..."
uv venv $VENV_DIR

# Activer l'environnement
source $VENV_DIR/bin/activate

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

# Vérifier les modèles requis (liste centralisée dans config.py)
echo "Vérification des modèles Ollama..."
REQUIRED_MODELS=$($PYTHON -c "from config import Config; print(' '.join(Config.OLLAMA_MODELS_REQUIRED))" 2>/dev/null || echo "qwen2.5:3b-instruct-q4_K_M bge-m3 qwen2.5vl:3b")
MISSING_MODELS=0
for model in $REQUIRED_MODELS; do
    if curl -s http://127.0.0.1:11434/api/tags | grep -q "\"name\": \"$model\""; then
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
CONFIG_FILE="${HOME}/.hermes_local/config_local.py"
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
mkdir -p "${HOME}/.hermes_local/cache"
mkdir -p "${HOME}/.hermes_local/logs"
mkdir -p "${HOME}/.hermes_local/kb/vector_db"
mkdir -p "${HOME}/.hermes_local/espace_pro/documents"
mkdir -p "${HOME}/.hermes_local/espace_pro/notes"
mkdir -p "${HOME}/.hermes_local/espace_pro/projets"
mkdir -p "${HOME}/.hermes_local/espace_prive/notes"
mkdir -p "${HOME}/.hermes_local/espace_prive/taches"
mkdir -p "${HOME}/.hermes_local/espace_prive/idees"
chmod 700 "${HOME}/.hermes_local"

echo ""
echo "=========================================="
echo "Installation terminée !"
echo "=========================================="
echo ""
echo "Pour commencer :"
echo "  1. Démarrez Ollama : ollama serve"
echo "  2. Activez l'environnement : source ${VENV_DIR}/bin/activate"
echo "  3. Testez l'installation : python3 -c \"from ia_local import ia_manager; print(ia_manager.get_status())\""
echo ""
