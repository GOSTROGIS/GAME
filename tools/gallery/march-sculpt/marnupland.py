"""Marn Upland. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from cairnroad import build

build(
    "Marn Upland",
    "7ed2f192327ab76a7a1e3b54a07dd9581b557fc0d5638ebce9308f25ca64d282",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/unwritten-roads/marn-upland-v1.png",
    "9c29cbcd66d49afdb1cc2edc4383ca8315efa65801cd437110193cc851a0d888",
    (132, 46, 88, 26, 104, 84),
)
