"""Cal Harrow. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from elderhands import build

build(
    "Cal Harrow",
    "106cafca9d3a2a762f59dfa31e88fa4e846197faab9672be2c8b287a88053c18",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/cal-harrow-v1.png",
    "1d7ce01a6c06d4b81bccdaa0dc4071e09581941d52dd994f9275a5d8e2ddc01d",
    (104, 42, 72, 23, 84, 71),
)
