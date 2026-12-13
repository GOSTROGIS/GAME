"""Roan Drel. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from marshkeepers import build

build(
    "Roan Drel",
    "882388bf4f914f5bc9135e62489467aec4877bd2bb831fc08a2e886e08b660a9",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/roan-drel-v1.png",
    "696e8d7bd288e6eef9907618f619551ec87a23532900e958884927dcf1a53e2a",
    (114, 46, 88, 27, 96, 78),
)
