"""Tarn Widow. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from widowforge import build

build(
    "Tarn Widow",
    "90134d95077b7775b869ea17ca1c262bf41cf1b4c756b9de228b2450ed76153b",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/tarn-widow-v1.png",
    "cb5277981ffa6fdb70d08d6e4e97ec1042a9e8adfe3c5ae6f1cc0c16d5c98b14",
    (122, 42, 90, 26, 93, 81),
)
