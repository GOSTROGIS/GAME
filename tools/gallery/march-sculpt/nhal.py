"""Nhal Without Shadow. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from rainandash import build

build(
    "Nhal Without Shadow",
    "c022496040197bf9a53d84c649744218021afa1c5f2887c00fd2bad2108e2de8",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/exact-word/nhal-without-shadow-v1.png",
    "1ffd628343a714bd77a5c0e7d28b94ed521ece0d94e88296e93e91edda1435d5",
    (128, 47, 94, 27, 109, 85),
)
