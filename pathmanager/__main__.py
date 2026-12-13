"""Entry point for PathManager when run as module."""
from .cli import main

if __name__ == "__main__":
    import sys
    sys.exit(main())
