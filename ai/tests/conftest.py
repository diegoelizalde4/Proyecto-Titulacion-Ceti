"""Configuracion de pytest: pone el directorio `ai/` en sys.path para que los
tests puedan importar los modulos del pipeline (que se importan por nombre)."""

import sys
from pathlib import Path

AI_DIR = Path(__file__).resolve().parents[1]
if str(AI_DIR) not in sys.path:
    sys.path.insert(0, str(AI_DIR))

SAMPLES_DIR = AI_DIR / "samples"
