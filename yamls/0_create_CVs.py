"""Compatibility launcher: regenerate YAML and PDFs from current JSON profiles."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generar_cvs import main

if __name__ == '__main__':
    main()
