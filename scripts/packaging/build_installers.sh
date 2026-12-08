#!/bin/sh
# Build des installateurs natifs (dernier jalon du domaine futur `distribution`).
#
# Par défaut : --dry-run (plan affiché, rien n'est construit) — convention du dépôt.
# Réel : ./scripts/packaging/build_installers.sh --apply
#
# Outils détectés : fspack (spec scripts/packaging/fspack/fspack.json),
# makensis (NSIS Windows), dpkg-deb (deb Linux). Sans outil : le dry-run reste
# le mode par défaut et check_installers.py valide la spec seule.
set -eu
cd "$(dirname "$0")/../.."

MODE="${1:-}"
SPEC="scripts/packaging/fspack/fspack.json"
OUT="dist-installers"

echo "== spec fspack : $SPEC =="
python3 scripts/packaging/check_installers.py "$SPEC"

if [ "$MODE" != "--apply" ]; then
    echo ""
    echo "DRY-RUN — aucun installateur construit."
    echo "Outils détectés :"
    command -v fspack >/dev/null 2>&1 && echo "  - fspack : $(command -v fspack)" || echo "  - fspack : absent"
    command -v makensis >/dev/null 2>&1 && echo "  - makensis (NSIS) : $(command -v makensis)" || echo "  - makensis : absent"
    command -v dpkg-deb >/dev/null 2>&1 && echo "  - dpkg-deb : $(command -v dpkg-deb)" || echo "  - dpkg-deb : absent"
    echo ""
    echo "Plan (--apply) :"
    echo "  1. build des wheels : ./scripts/packaging/build_wheels.sh"
    echo "  2. fspack $SPEC --output $OUT   (deb amd64/arm64 + exe NSIS x64)"
    echo "  3. manifest SHA256SUMS dans $OUT + vérification : python3 scripts/packaging/check_installers.py $OUT"
    exit 0
fi

echo "== construction réelle =="
./scripts/packaging/build_wheels.sh
if command -v fspack >/dev/null 2>&1; then
    fspack "$SPEC" --output "$OUT"
else
    echo "fspack absent : repli makensis/dpkg-deb selon l'OS (voir docs/distribution.md)" >&2
    exit 2
fi
cd "$OUT" && sha256sum ./* > SHA256SUMS && cd - >/dev/null
python3 scripts/packaging/check_installers.py "$OUT"
echo "== OK — installateurs dans $OUT/ avec SHA256SUMS =="
