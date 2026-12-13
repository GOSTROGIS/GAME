"""Neris Thorn. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from caster import build

build(
    "Neris Thorn",
    "603e803519af11544f1784ed95d8e78af05a7eece2b322277dbb0e627b23b64f",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/bell-wardens/neris-thorn-v1.png",
    "e28b70fe0dd6a7daaa8c6a55228a51eceba88c7ac54678b7c03d583a8f399020",
    (110, 44, 82, 26, 88, 78),
)
