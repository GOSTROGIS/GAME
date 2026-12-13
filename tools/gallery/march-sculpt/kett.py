"""Kett Sable. Blender 4.3 -- original.glb model.glb."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from caster import build

build(
    "Kett Sable",
    "4dfbc2b08a3c56aec3960a71e946a0fb52eba1af094bb91254eb2a83288656bc",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/ember-ledger/kett-sable-v1.png",
    "173c9c44907898aefb13ec198681236abcdd21b0844619ef83d23e874474b722",
    (102, 36, 74, 22, 85, 66),
)
