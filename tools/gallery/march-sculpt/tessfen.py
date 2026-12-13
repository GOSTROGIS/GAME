"""Tess Fen. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from marshkeepers import build

build(
    "Tess Fen",
    "9f27224f0e07e9efbe68e327d9a02732b109ad804068b6f048836eaf73307a64",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/reed-sisters/tess-fen-v1.png",
    "727350257204d3cc76edb5263062deee9879780ff6fa084843a02b8d8b5009f0",
    (95, 38, 76, 22, 88, 66),
)
