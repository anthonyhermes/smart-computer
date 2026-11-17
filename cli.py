#!/usr/bin/env python3
"""Point d'entree unique du depot : delegue a hermes_local.cli."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hermes_local.cli import main

if __name__ == "__main__":
    sys.exit(main())
