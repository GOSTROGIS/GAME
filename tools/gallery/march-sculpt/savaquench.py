"""Sava Quench. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from cinderhands import build

build(
    "Sava Quench",
    "7a566343cfa0a3d5e211b61394ac2dd69f641ef33dfb10c1ec2adda2e94fa036",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/sava-quench-v1.png",
    "b3f9118d3f19648c70dc87d6867bcb2a8c57aa1135c21477158f53edc1706ee6",
    (102, 43, 84, 25, 96, 79),
)
