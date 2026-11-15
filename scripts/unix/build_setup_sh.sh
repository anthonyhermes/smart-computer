#!/bin/sh
# Construit l'installateur autonome POSIX (Ubuntu / macOS 13+, Intel et Apple
# Silicon) : scripts/unix/setup_hermes_unix_template.sh + archive git du
# dépôt, assemblés en un script self-extracting mono-fichier — équivalent
# POSIX du setup_hermes.exe Windows (même mode autonome, même mode dépôt).
#
# Usage : sh scripts/unix/build_setup_sh.sh [sortie] [ref]
#   sortie : chemin du script généré (défaut : ./setup_hermes_unix.sh)
#   ref    : commit/branche archivé (défaut : HEAD)
#
# L'archive tar.gz est collée APRÈS l'en-tête POSIX : le shell s'arrête au
# `exec` final et n'interprète jamais le binaire ; l'offset du payload
# (PAYLOAD_OFFSET, largeur fixe de 24 caractères) pointe sur le premier octet
# de l'archive et `tail -c +N` l'extrait.

set -eu

ROOT=$(CDPATH= cd -P "$(dirname "$0")/../.." && pwd)
TEMPLATE="$ROOT/scripts/unix/setup_hermes_unix_template.sh"
OUT="${1:-setup_hermes_unix.sh}"
REF="${2:-HEAD}"

command -v git >/dev/null 2>&1 || { echo "git est requis (git archive)" >&2; exit 1; }
[ -f "$TEMPLATE" ] || { echo "template introuvable : $TEMPLATE" >&2; exit 1; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM

git -C "$ROOT" archive --format=tar.gz --output="$TMP/payload.tar.gz" "$REF"

# Passe 1 : substitution du placeholder par un padding neutre de MÊME largeur
# (24 caractères) pour mesurer la taille de l'en-tête.
awk -v rep='0 #                     ' '{ gsub(/__HERMES_PAYLOAD_OFFSET__/, rep); print }' \
    "$TEMPLATE" > "$TMP/header1"
size=$(wc -c < "$TMP/header1")
offset=$((size + 1))   # tail -c +N est 1-based : le payload commence à size + 1

# Passe 2 : offset réel, paddé à la même largeur (la taille de l'en-tête est
# donc identique à celle mesurée en passe 1).
d=${#offset}
pad=$((24 - d - 2))
spaces=''
i=0
while [ "$i" -lt "$pad" ]; do spaces="$spaces "; i=$((i + 1)); done
awk -v rep="${offset} #${spaces}" '{ gsub(/__HERMES_PAYLOAD_OFFSET__/, rep); print }' \
    "$TEMPLATE" > "$TMP/header"
size2=$(wc -c < "$TMP/header")
[ "$size2" -eq "$size" ] || {
    echo "erreur interne : taille d'en-tête instable ($size != $size2)" >&2
    exit 1
}

mkdir -p "$(dirname "$OUT")" 2>/dev/null || true
cat "$TMP/header" "$TMP/payload.tar.gz" > "$OUT"
chmod +x "$OUT"

# Vérification : le payload extrait depuis l'offset est une archive valide.
tail -c +"$offset" "$OUT" | tar -tzf - >/dev/null || {
    echo "payload invalide : archive tar.gz illisible depuis l'offset $offset" >&2
    rm -f "$OUT"
    exit 1
}

echo "OK : $OUT ($(wc -c < "$OUT") octets, archive embarquée @ octet $offset)"
