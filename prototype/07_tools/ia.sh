#!/bin/sh
# Lanceur pipeline — exécute un script avec le venv projet (Python 3.12).
#
# Usage : prototype/07_tools/ia.sh <script.py> [args...]
#
# Choix de l'interpréteur, par ordre de priorité :
#   1. $IA_VENV/Scripts/python.exe   (venv explicite, ex. Windows)
#   2. .venv du dépôt                (Scripts/python.exe sur Windows, bin/python sinon)
#   3. C:/Users/antho/iCloudDrive/ia/.venv/Scripts/python.exe  (venv du prototype PC)
#   4. python3 du PATH
#
# Les chemins MSYS /c/... passés en arguments sont convertis en C:/...
# (chemins Windows natifs exigés par git, python, node, etc.).
set -eu

REPO_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)

if [ -n "${IA_VENV:-}" ] && [ -x "$IA_VENV/Scripts/python.exe" ]; then
    PY="$IA_VENV/Scripts/python.exe"
elif [ -x "$REPO_ROOT/.venv/Scripts/python.exe" ]; then
    PY="$REPO_ROOT/.venv/Scripts/python.exe"
elif [ -x "$REPO_ROOT/.venv/bin/python" ]; then
    PY="$REPO_ROOT/.venv/bin/python"
elif [ -x "C:/Users/antho/iCloudDrive/ia/.venv/Scripts/python.exe" ]; then
    PY="C:/Users/antho/iCloudDrive/ia/.venv/Scripts/python.exe"
else
    PY=python3
fi

# Conversion /c/... -> C:/... : la liste de la boucle est développée une seule
# fois au départ ; on ajoute les arguments convertis après les originaux, puis
# on retire les originaux avec shift.
orig=$#
for a in "$@"; do
    case "$a" in
        /[a-zA-Z]/*)
            drive=$(printf '%s' "$a" | cut -c2 | tr '[:lower:]' '[:upper:]')
            a="$drive:$(printf '%s' "$a" | cut -c3-)"
            ;;
    esac
    set -- "$@" "$a"
done
while [ "$orig" -gt 0 ]; do
    shift
    orig=$((orig - 1))
done

exec "$PY" "$@"
