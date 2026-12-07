"""Point d'entrée `python -m eaux` : délègue à la CLI du package."""

import sys

from eaux.cli import main

if __name__ == "__main__":
    sys.exit(main())
