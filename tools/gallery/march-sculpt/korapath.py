"""Kora Path. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from cairnroad import build

build(
    "Kora Path",
    "183172b94fbdffe4ba770310ade876726092110487b6c12d01873ccec3923ce6",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/unwritten-roads/kora-path-v1.png",
    "f257425ae55b22e0bee9ea83b9b54ff8afd80c6720009d7a866184554fe5b741",
    (108, 38, 76, 22, 92, 72),
)
