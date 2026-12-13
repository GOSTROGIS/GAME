"""Dain Coal. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from rainandash import build

build(
    "Dain Coal",
    "27311874046ad7c41614e23cf70e47b89f26bd7673458c8b47bd0fb8bc179fc7",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/dain-coal-v1.png",
    "c7c294a3918afabea4b962c66e1fc8d5b9a615032cd4bcd25a228e3546777161",
    (115, 41, 80, 24, 91, 75),
)
