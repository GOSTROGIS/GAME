"""Seln Clause. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from oathbindings import build

build(
    "Seln Clause",
    "1ec02587459e5a044e6c11a9839141bf14c288548dee8eba038dad8f748cb2d7",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/exact-word/seln-clause-v1.png",
    "4bc0f60dfcc85eb71552288dad7e7fe54518faacd6ff3841bdbd39a95fef0069",
    (101, 40, 78, 23, 92, 74),
)
