"""Iva Pell. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from elderhands import build

build(
    "Iva Pell",
    "85bec4bd761cca61817c31e95a332233f293f5a6a0030b97653e306eda89bab6",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/iva-pell-v1.png",
    "6cb3923be8dc81aa367cda9d0fb3162fc784986c2f813ee5c11e7783986e089e",
    (121, 48, 90, 28, 97, 81),
)
