#!/bin/sh
# Build des wheels multi-OS (domaine futur `distribution`, Phase 4).
# - local : uv build --wheel (rapide, vérifié par check_packaging.py)
# - CI/release : cibuildwheel (config [tool.cibuildwheel] de pyproject.toml,
#   build = cp312-* cp313-*, skip musllinux)
# Usage : ./scripts/packaging/build_wheels.sh [--cibuildwheel]
set -eu
cd "$(dirname "$0")/../.."

if [ "${1:-}" = "--cibuildwheel" ]; then
    echo "== cibuildwheel (cp312/cp313, manylinux/macos/windows) =="
    uvx cibuildwheel --output-dir dist
else
    echo "== build wheel local (uv build) =="
    uv build --wheel --out-dir dist
fi

echo "== vérification du contenu =="
python3 scripts/packaging/check_packaging.py dist
echo "== OK — wheels dans dist/ =="
