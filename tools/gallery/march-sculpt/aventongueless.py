"""Aven Tongueless. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from quietvows import build

build(
    "Aven Tongueless",
    "7558aaaaffc7e1ad126cfeb17a22062760877a59f8d339cdc649edce1c474017",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/exact-word/aven-tongueless-v1.png",
    "105e4c01e21301ab526778bdd5b3d2ea21b8acf1e89e0d6fd1509878cd836369",
    (113, 38, 76, 22, 86, 72),
)
