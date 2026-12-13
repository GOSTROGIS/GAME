"""Nima Reed. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from reedwork import build

build(
    "Nima Reed",
    "a26b14d30992ae537b3598ce471425ced940cb4ba5206444f4ad9c59233a18ce",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/nima-reed-v1.png",
    "e5b9beec7e40e66757c864443bc0943ed30a4177af71940f0df5e3800d642158",
    (91, 34, 66, 21, 79, 60),
)
