"""Ysra Pell. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from reedwork import build

build(
    "Ysra Pell",
    "a868c817e307401add9737ae0ebe83a7884843e9a61573f27126ddfc5dc59f21",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/ysra-pell-v1.png",
    "ba3668ae3e530bf0e8cbaae2ec147d3d6a931cecb16da3a3005f7aa545b26c87",
    (106, 40, 78, 24, 84, 70),
)
