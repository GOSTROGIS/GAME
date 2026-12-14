#!/usr/bin/env python3
"""Build data/factions.json seed from GAME's faction registers.

Reads the registers as plain text (never runs GAME code):
  gh api -H 'Accept: application/vnd.github.raw' \
    repos/GOSTROGIS/GAME/contents/packages/content/src/faction-registers.json \
    > faction-registers.json
  python3 tools/build_factions.py faction-registers.json

Profiles/place assignments are layered on top in later commits; this seed
preserves exact ids, names, regions, member counts, and thread links so the
atlas and matrix always reconcile against source.
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1])
registers = json.loads(src.read_text())
factions = []
for f in registers:
    factions.append({
        "id": f["id"],
        "name": f.get("name", ""),
        "formerly": f.get("formerly", ""),
        "canonRegion": f.get("region", ""),
        "memberCount": len(f.get("members", [])),
        "thread": f.get("thread", ""),
        "opening": f.get("opening", ""),
        "profile": None,          # reviewed profile, filled region by region
        "settlement": None,       # real-place assignment, filled region by region
        "source": "GOSTROGIS/GAME:packages/content/src/faction-registers.json",
    })
out = {
    "generatedFrom": "GOSTROGIS/GAME packages/content/src/faction-registers.json",
    "factionCount": len(factions),
    "memberCount": sum(f["memberCount"] for f in factions),
    "factions": factions,
}
Path("data/factions.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"{out['factionCount']} factions, {out['memberCount']} members -> data/factions.json")
