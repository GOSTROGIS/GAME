"""Mera Bolt. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from widowforge import build

build(
    "Mera Bolt",
    "7d95f0e013db481b32a644031e4f94a6f5da9ec978b61023a4e325a3b72cbf78",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/mera-bolt-v1.png",
    "bcbca3cfd373db41f2496ebed9582df6d262fb6342116a717f2b31d850c792be",
    (96, 36, 68, 21, 78, 63),
)
