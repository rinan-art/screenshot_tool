#!/usr/bin/env python3
"""Entry point for the Screen Capture Tool."""

import sys
from pathlib import Path

# Add src directory to path for imports
src_dir = Path(__file__).parent
sys.path.insert(0, str(src_dir.parent))

from src.app import run_application


def main():
    """Main entry point."""
    return run_application()


if __name__ == "__main__":
    sys.exit(main())
