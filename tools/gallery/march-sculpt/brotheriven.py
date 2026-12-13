"""Brother Iven. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from quietvows import build

build(
    "Brother Iven",
    "b94150c7ca70eb1cffb45f61271639e8ee559f748b4f793ff7115f038010a27d",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/exact-word/brother-iven-v1.png",
    "004097c0ef36c82cadf6a56c2f5e77d868e0e87258446839f0a6e2c40f2f5a70",
    (121, 46, 88, 26, 104, 81),
)
