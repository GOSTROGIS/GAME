"""Orik Senn. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from cinderhands import build

build(
    "Orik Senn",
    "e1e02caddb3c401a69005307aa1365ec6b7f8a6b2e58d07ecf210b51e444deb8",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/orik-senn-v1.png",
    "b1e93012610b5c17aab30103bd94fe404f207a963859988357571cf2aadc313d",
    (109, 40, 72, 24, 86, 72),
)
