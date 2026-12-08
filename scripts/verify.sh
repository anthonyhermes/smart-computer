#!/bin/bash
# Script de vérification pour Hermes Local
# Vérifie que tout est correctement installé et configuré

echo "=========================================="
echo "Vérification de Hermes Local"
echo "=========================================="
echo ""

# Couleurs pour l'affichage
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

REPO_DIR=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd)
cd "$REPO_DIR" || exit 1

PASS=0
FAIL=0

check() {
    local name="$1"
    local command="$2"
    
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $name"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} $name"
        ((FAIL++))
    fi
}

check_with_message() {
    local name="$1"
    local command="$2"
    local expected="$3"
    
    result=$(eval "$command" 2>&1)
    if [[ "$result" == *"$expected"* ]]; then
        echo -e "${GREEN}✓${NC} $name"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} $name"
        echo "  Attendu : $expected"
        echo "  Obtenu : $result"
        ((FAIL++))
    fi
}

echo "Versions des outils..."
echo "-------------------------------------------"
echo "  Python : $(python3 --version 2>&1)"
echo "  uv     : $(uv --version 2>&1 || echo 'non installé')"
echo "  git    : $(git --version 2>&1 || echo 'non installé')"
echo "  Ollama : $(ollama --version 2>/dev/null || echo 'non installé')"
echo "  (dernières versions connues : uv 0.13.x, git 2.56.x, Ollama 0.40.x - voir ./update.sh)"
echo ""
echo "Vérification des dépendances..."
echo "-------------------------------------------"

check "Python 3" "command -v python3"
check "pip" "command -v pip"
check "uv" "command -v uv"
check "Git" "command -v git"

echo ""
echo "Vérification des modules Python..."
echo "-------------------------------------------"

check "requests" "python3 -c 'import requests'"
check "argostranslate" "python3 -c 'import argostranslate'"
check "pymupdf" "python3 -c 'import pymupdf'"
check "python-docx" "python3 -c 'import docx'"
check "python-pptx" "python3 -c 'import pptx'"
check "beautifulsoup4" "python3 -c 'import bs4'"
check "chromadb (optionnel, fallback SQLite sinon)" "python3 -c 'import chromadb' || true"
check "rapidocr (OCR par défaut, pack latin téléchargé au 1er usage)" "python3 -c 'import rapidocr_onnxruntime' || true"
check "pytesseract (fallback OCR, binaire tesseract requis)" "python3 -c 'import pytesseract' || true"
check "cryptography" "python3 -c 'import cryptography'"
check "pytest" "python3 -c 'import pytest'"

echo ""
echo "Vérification d'Ollama..."
echo "-------------------------------------------"

check "Ollama CLI" "command -v ollama"
check "Ollama serveur" "curl -s http://127.0.0.1:11434/api/tags | grep -q models"

if command -v ollama &> /dev/null; then
    echo ""
    echo "Modèles Ollama requis (hermes_local/core/config.py) :"
    REQUIRED_MODELS=$(python3 -c "from hermes_local.core.config import Config; print('\n'.join(Config.OLLAMA_MODELS_REQUIRED))" 2>/dev/null || echo "qwen3.5:2b\nbge-m3\nglm-ocr")
    echo "$REQUIRED_MODELS" | tr -d '\r' | while read -r model; do
        if [ -z "$model" ]; then continue; fi
        if curl -s http://127.0.0.1:11434/api/tags 2>/dev/null | grep -qE "\"name\": ?\"$model(:latest)?\""; then
            echo -e "  ${GREEN}✓${NC} $model"
        else
            echo -e "  ${RED}✗${NC} $model manquant (ollama pull $model)"
        fi
    done
    echo ""
    echo "Modèles Ollama disponibles :"
    models=$(curl -s http://127.0.0.1:11434/api/tags 2>/dev/null | python3 -c "import sys, json; data=json.load(sys.stdin); print('\n'.join([m['name'] for m in data.get('models', [])]))" 2>/dev/null || echo "Indisponible")
    
    if [ -z "$models" ]; then
        echo "  Aucun modèle trouvé (Ollama peut ne pas être démarré)"
    else
        echo "$models" | while read -r model; do
            if [[ "$model" == "qwen3.5:2b" || "$model" == "bge-m3" ]]; then
                echo -e "  ${GREEN}$model${NC}"
            else
                echo "  $model"
            fi
        done
    fi
fi

echo ""
echo "Vérification des modules Hermes Local..."
echo "-------------------------------------------"

# Vérifier que le code peut être importé
check "package" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.core.ia_local import ia_manager'"
check "hermes_integration" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.core.hermes_integration import bridge'"
check "config" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.core.config import Config'"
check "knowledge_base" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.knowledge.knowledge_base import KnowledgeBase, chunk_text'"
check "taches" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.espaces.taches import TaskManager'"
check "crypto" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.securite.crypto import LocalCrypto'"
check "office_addin" "python3 -c 'import sys; sys.path.insert(0, \".\"); from hermes_local.interfaces.office_addin import build_manifest, assist, safe_addin_path'"
check "cli" "python3 cli.py status > /dev/null"

echo ""
echo "Exécution des tests unitaires..."
echo "-------------------------------------------"

if python3 -c "import pytest" 2> /dev/null; then
    if python3 -m pytest tests/ -q > /tmp/hermes_pytest.log 2>&1; then
        echo -e "${GREEN}✓${NC} Tests unitaires réussis"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} Tests unitaires échoués (voir /tmp/hermes_pytest.log)"
        ((FAIL++))
    fi
else
    echo -e "  ${YELLOW}⚠${NC} pytest non installé, tests ignorés (uv pip install pytest)"
fi

echo ""
echo "Vérification de la configuration..."
echo "-------------------------------------------"

CONFIG_DIR="${HERMES_BASE_DIR:-$REPO_DIR/.hermes_local}"
check "Dossier de configuration" "test -d $CONFIG_DIR"
check "Dossier de cache" "test -d ${CONFIG_DIR}/cache"
check "Dossier de logs" "test -d ${CONFIG_DIR}/logs"

echo ""
echo "Test des fonctionnalités..."
echo "-------------------------------------------"

# Tester la génération locale
if command -v ollama &> /dev/null && curl -s http://127.0.0.1:11434/api/tags &> /dev/null; then
    echo "Test de la génération avec Ollama..."
    result=$(python3 -c "
import sys
sys.path.insert(0, '.')
from hermes_local.core.ia_local import ia_manager
response, source = ia_manager.generate('Dis bonjour', temperature=0.7)
print('OK' if response else 'FAIL')
" 2>&1)
    
    if [[ "$result" == "OK" ]]; then
        echo -e "  ${GREEN}✓${NC} Génération locale fonctionne"
        ((PASS++))
    else
        echo -e "  ${RED}✗${NC} Génération locale échouée"
        echo "  $result"
        ((FAIL++))
    fi
else
    echo -e "  ${YELLOW}⚠${NC} Ollama non disponible, test de génération ignoré"
fi

# Tester la traduction
if python3 -c "import argostranslate" 2> /dev/null; then
    echo "Test de la traduction avec Argos..."
    result=$(python3 -c "
import sys
sys.path.insert(0, '.')
from hermes_local.core.ia_local import ia_manager
response, source = ia_manager.translate('Hello', 'en', 'fr')
print('OK' if response else 'FAIL')
" 2>&1)
    
    if [[ "$result" == "OK" ]]; then
        echo -e "  ${GREEN}✓${NC} Traduction locale fonctionne"
        ((PASS++))
    else
        echo -e "  ${RED}✗${NC} Traduction locale échouée"
        echo "  $result"
        ((FAIL++))
    fi
else
    echo -e "  ${YELLOW}⚠${NC} Argos Translate non disponible, test de traduction ignoré"
fi

echo ""
echo "=========================================="
echo "Résumé"
echo "=========================================="
echo -e "${GREEN}Réussis : $PASS${NC}"
echo -e "${RED}Échecs : $FAIL${NC}"
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}Toutes les vérifications ont réussi !${NC}"
    exit 0
else
    echo -e "${YELLOW}Certaines vérifications ont échoué.${NC}"
    echo "Consultez les messages ci-dessus pour résoudre les problèmes."
    exit 1
fi
