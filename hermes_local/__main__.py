"""C154 : permet `python -m hermes_local ...`."""
import sys

from hermes_local.cli import main

if __name__ == "__main__":
    sys.exit(main())
