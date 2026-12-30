"""Le dossier des voix d'une énigme, d'après son numéro : public/enigmas/<énigme>/manim/voix."""
import importlib.util
import sys
from pathlib import Path

ENIGMAS = Path(__file__).resolve().parents[2] / "public" / "enigmas"


def voices(number: str) -> Path:
    found = sorted(ENIGMAS.glob(f"{int(number):04d}-*/manim/voix")) if number.isdigit() else []
    if not found:
        sys.exit(f"Pas de voix pour l'énigme « {number} » : il faut un dossier public/enigmas/<énigme>/manim/voix, avec son textes.py.")
    return found[0]


def texts(folder: Path):
    """Le module textes.py de ce dossier : TEXTS, SPELLING, et OFF s'il y en a un."""
    spec = importlib.util.spec_from_file_location("textes", folder / "textes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
