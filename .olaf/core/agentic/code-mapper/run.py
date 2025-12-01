#!/usr/bin/env python3
"""
Direct runner for code-mapper without installation
Just run: python run.py [args]
"""

import sys
from pathlib import Path

# Add the current directory to the Python path
current_dir = Path(__file__).parent.resolve()
sys.path.insert(0, str(current_dir))

# Import and run main
from main import main

if __name__ == '__main__':
    sys.exit(main())
