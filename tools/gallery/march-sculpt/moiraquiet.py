"""Moira Quiet. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from oathbindings import build

build(
    "Moira Quiet",
    "0828321e439ae0ec528a38dbc28221eeba694c7721b0b0891bccff92f04f72ec",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/exact-word/moira-quiet-v1.png",
    "5f5c7225048877896aae3ded583ef2ecaf1e59cd9b771448f0dc9baeb72433b0",
    (117, 42, 84, 25, 102, 81),
)
