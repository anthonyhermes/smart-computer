#!/usr/bin/env python3
"""Point d'entree unique du depot : delegue a hermes_local.cli."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Console Windows en cp1252 par défaut : forcer UTF-8 pour éviter les
# UnicodeEncodeError sur les symboles (✓, flèches, accents) en sortie CLI.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from hermes_local.cli import main

if __name__ == "__main__":
    sys.exit(main())
