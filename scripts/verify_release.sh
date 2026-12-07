#!/bin/sh
# verify_release.sh — vérifie un manifeste SHA256SUMS d'une release Hermes Local (C17).
#
# Usage :
#   scripts/verify_release.sh [MANIFESTE] [DOSSIER]
#     MANIFESTE : chemin du fichier SHA256SUMS (défaut : ./SHA256SUMS)
#     DOSSIER   : répertoire contenant les fichiers à vérifier
#                 (défaut : répertoire du manifeste)
#
# Exemples :
#   # depuis la racine du dépôt, après téléchargement des assets d'une release v* :
#   ./scripts/verify_release.sh SHA256SUMS ~/Téléchargements
#   # vérification du manifeste publié sur la release :
#   gh release download v0.7.0 --pattern 'SHA256SUMS' --dir ~/Téléchargements
#   gh release download v0.7.0 --dir ~/Téléchargements
#   ./scripts/verify_release.sh ~/Téléchargements/SHA256SUMS ~/Téléchargements
#
# Code de sortie : 0 = tous les fichiers correspondent, 1 = écart d'intégrité,
# 2 = manifeste introuvable ou outil de hash absent.
# Compatible POSIX sh (Linux, macOS, Git Bash Windows) : sha256sum ou shasum.

set -eu

MANIFESTE=${1:-SHA256SUMS}
DOSSIER=${2:-$(dirname "$MANIFESTE")}

if [ ! -f "$MANIFESTE" ]; then
    echo "ERREUR : manifeste introuvable : $MANIFESTE" >&2
    exit 2
fi
if [ ! -d "$DOSSIER" ]; then
    echo "ERREUR : dossier introuvable : $DOSSIER" >&2
    exit 2
fi

cd "$DOSSIER"

echo "Vérification de $MANIFESTE dans $DOSSIER"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c "$MANIFESTE"
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 -c "$MANIFESTE"
else
    echo "ERREUR : ni sha256sum ni shasum disponible sur ce système" >&2
    exit 2
fi

echo "OK : tous les fichiers correspondent au manifeste $MANIFESTE"
