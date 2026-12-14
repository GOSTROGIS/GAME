# Dungeon mouths

The five Sill Yard expeditions get overworld mouths in `data/dungeons.json`.
Design rules:

- A mouth is geography first: estuary causeway, abbey hill, smelter ruin,
  rainforest veil, salt pan. The faction that holds the surface is the
  gatekeeper, and its register thread is the investigation that earns entry.
- Tier bands follow the 22-region ladder: Dunmire is the first true dungeon
  a Tier I player reaches; Smothered Kiln and Mirror-Salt Waste are Tier IV
  endgame, mirroring Saints/Pit and Synod/Exiles poles.
- Interiors stay GAME expedition content. The overworld owns the approach:
  route, gate, toll currency (plural local currencies), and what the
  surrounding faction area looks like when you come back out.
- When a mouth's region bakes, the entrance becomes a placed landmark in
  that region's skeleton (format-4/5 section >=15), not a floating marker.
