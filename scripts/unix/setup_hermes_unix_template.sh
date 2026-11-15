#!/bin/sh
# setup_hermes_unix.sh — installateur autonome Hermes Local (Ubuntu / macOS 13+).
#
# Équivalent POSIX du setup_hermes.exe Windows : l'archive tar.gz du dépôt est
# EMBARQUÉE à la suite de cet en-tête (le placeholder d'offset ci-dessous est
# remplacé au build par scripts/unix/build_setup_sh.sh), extraite dans
# HERMES_SETUP_DIR (défaut : ~/.local/share/hermes-local/smart-computer), puis
# scripts/setup_hermes.sh est exécuté : il installe et prépare tout
# l'environnement IA (uv, Python 3.12, venv + dépendances, agent Hermes,
# Ollama + modèles adaptés à la machine, clés API). Connexion Internet
# requise au moment de l'installation.
#
# Usage :
#   sh setup_hermes_unix.sh              # installation interactive
#   sh setup_hermes_unix.sh --help       # options de setup_hermes.sh
#   sh setup_hermes_unix.sh --check      # compatibilité machine, rien n'est installé
#   sh setup_hermes_unix.sh --dry-run    # simulation complète
#   HERMES_SETUP_DIR=/chemin/absolu sh setup_hermes_unix.sh ...
#
# Mode dépôt : si scripts/setup_hermes.sh existe à côté de ce lanceur (dossier
# du dépôt cloné), il est exécuté tel quel et l'archive embarquée est ignorée.

set -u

PAYLOAD_OFFSET=__HERMES_PAYLOAD_OFFSET__

die() { printf 'setup_hermes_unix : %s\n' "$*" >&2; exit 1; }

case "$PAYLOAD_OFFSET" in
    ''|*[!0-9]*) die "archive embarquée absente (template non compilé — lancez scripts/unix/build_setup_sh.sh)" ;;
esac

SCRIPT_DIR=$(CDPATH= cd -P "$(dirname "$0")" 2>/dev/null && pwd) || SCRIPT_DIR=.

if [ -f "$SCRIPT_DIR/scripts/setup_hermes.sh" ]; then
    # Mode dépôt : lanceur placé à la racine d'un clone du dépôt.
    REPO_DIR="$SCRIPT_DIR"
else
    [ "$PAYLOAD_OFFSET" -gt 0 ] || die "archive embarquée absente"
    REPO_DIR="${HERMES_SETUP_DIR:-$HOME/.local/share/hermes-local/smart-computer}"
    case "$REPO_DIR" in
        /*) ;;
        *) die "HERMES_SETUP_DIR doit être un chemin absolu : $REPO_DIR" ;;
    esac
    mkdir -p "$REPO_DIR" || die "impossible de créer $REPO_DIR"
    printf 'Extraction du dépôt embarqué dans %s ...\n' "$REPO_DIR"
    tail -c +"$PAYLOAD_OFFSET" "$0" | tar -xzf - -C "$REPO_DIR" \
        || die "extraction de l'archive embarquée impossible"
    [ -f "$REPO_DIR/scripts/setup_hermes.sh" ] \
        || die "archive invalide : scripts/setup_hermes.sh absent"
fi

exec sh "$REPO_DIR/scripts/setup_hermes.sh" "$@"
