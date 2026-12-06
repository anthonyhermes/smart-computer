#!/bin/bash
# Script de mise à jour non bloquante pour Hermes Local
#
#   ./scripts/update.sh           mode "check" (défaut) : liste les mises à jour
#                         disponibles SANS rien modifier
#   ./scripts/update.sh --apply   applique les mises à jour (uv, dépendances Python,
#                         modèles Ollama), puis lance verify.sh
#
# Aucune étape n'est bloquante : un outil absent ou un échec réseau produit
# un avertissement, jamais un arrêt.
#
# Garantie d'emplacement : ce script n'écrit JAMAIS hors du dossier local
# smart-computer (le venv projet vit dans <smart-computer>/.venv). Les outils
# externes (uv, Ollama) restent gérés par leurs canaux officiels et leurs
# propres dossiers ; aucun fichier du projet n'est créé ailleurs.

SCRIPT_DIR=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
REPO_DIR=$(CDPATH= cd -P "$SCRIPT_DIR/.." && pwd)

# Stockage des modèles Ollama DANS le dossier local smart-computer.
export OLLAMA_MODELS="${OLLAMA_MODELS:-$REPO_DIR/.ollama/models}"

MODE="check"
if [ "$1" = "--apply" ]; then
    MODE="apply"
elif [ -n "$1" ] && [ "$1" != "--check" ]; then
    echo "Usage : $0 [--check|--apply]"
    exit 2
fi

VENV_DIR="${HERMES_VENV_DIR:-$REPO_DIR/.venv}"

warn() { echo "⚠ $*"; }
info() { echo "ℹ $*"; }

echo "=========================================="
echo "Hermes Local - mises à jour (mode: $MODE)"
echo "=========================================="
echo ""

echo "--- Versions actuelles ---"
echo "Python : $(python3 --version 2>/dev/null || echo 'non installé')"
echo "uv     : $(uv --version 2>/dev/null || echo 'non installé')"
echo "git    : $(git --version 2>/dev/null || echo 'non installé')"
echo "Ollama : $(ollama --version 2>/dev/null || echo 'non installé')"
echo ""

# 1. uv lui-même
if command -v uv > /dev/null 2>&1; then
    if [ "$MODE" = "apply" ]; then
        info "Mise à jour de uv (uv self update)..."
        uv self update || warn "uv self update a échoué (version inchangée, non bloquant)"
        echo "uv     : $(uv --version 2>&1)"
    else
        info "[check] uv : $(uv --version 2>&1) - mise à jour possible via 'uv self update'"
    fi
else
    warn "uv non installé : curl -LsSf https://astral.sh/uv/install.sh | sh"
fi
echo ""

# 2. Dépendances Python
if [ -f requirements.txt ]; then
    if [ "$MODE" = "apply" ]; then
        if [ -f "$VENV_DIR/bin/activate" ]; then
            info "Mise à jour des dépendances dans $VENV_DIR..."
            ( . "$VENV_DIR/bin/activate" && uv pip install --upgrade -r requirements.txt ) \
                || warn "Échec de la mise à jour des dépendances (versions actuelles conservées)"
        else
            warn "Venv $VENV_DIR introuvable : lancez d'abord ./install.sh"
        fi
    else
        if [ -f "$VENV_DIR/bin/activate" ]; then
            info "[check] dépendances Python (simulation --upgrade) :"
            ( . "$VENV_DIR/bin/activate" && uv pip install --dry-run --upgrade -r requirements.txt 2>&1 | grep -E '^\s*[-+] ' ) \
                || info "[check] aucune mise à jour disponible"
        else
            warn "[check] Venv $VENV_DIR introuvable : lancez d'abord ./install.sh"
        fi
    fi
else
    warn "requirements.txt introuvable (lancer depuis la racine du dépôt)"
fi
echo ""

# 3. Ollama + modèles requis
if command -v ollama > /dev/null 2>&1; then
    echo "Ollama installé : $(ollama --version 2>&1)"
    info "Pour mettre à jour Ollama lui-même : réexécutez l'installateur officiel"
    info "  Linux  : curl -fsSL https://ollama.com/install.sh | sh"
    info "  macOS  : brew upgrade ollama"
    info "  Windows: réinstaller depuis https://ollama.com/download"
    echo ""
    MODELS=$(python3 -c "from config import Config; print(' '.join(Config.OLLAMA_MODELS_REQUIRED))" 2>/dev/null)
    if [ -z "$MODELS" ]; then
        MODELS="qwen3.5:2b bge-m3 glm-ocr"
    fi
    for model in $MODELS; do
        if [ "$MODE" = "apply" ]; then
            info "ollama pull $model ..."
            ollama pull "$model" || warn "Échec du pull de $model (non bloquant)"
        else
            if ollama list 2>/dev/null | grep -q "$model"; then
                info "[check] $model : présent localement (un 'ollama pull $model' mettrait à jour le digest)"
            else
                info "[check] $model : ABSENT localement -> à télécharger"
            fi
        fi
    done
else
    warn "Ollama non installé : https://ollama.com/download ( requis pour l'IA locale )"
fi
echo ""

# 4. En mode apply, vérifier l'installation
if [ "$MODE" = "apply" ]; then
    echo "=========================================="
    echo "Vérification post-mise à jour (scripts/verify.sh)"
    echo "=========================================="
    if [ -f "$SCRIPT_DIR/verify.sh" ]; then
        bash "$SCRIPT_DIR/verify.sh" || warn "scripts/verify.sh signale des points à corriger (voir ci-dessus)"
    fi
else
    info "Mode check terminé : aucune modification effectuée."
    info "Pour appliquer : ./scripts/update.sh --apply"
fi

exit 0
