# Hollow March Overworld — Design Bible

> Living document. Faction profiles and place assignments are reconciled from
> source in `GOSTROGIS/GAME` (faction registers, bestiary, field journal,
> studios) — never invented from summary. Counts and source paths are recorded
> in `data/factions.json`.

## Vision

An open world in the lineage of Dark Souls + RuneScape + WoW where **every**
character and enemy is original and has depth. No generic filler beings
anywhere. The Sill Yard is the actor proving ground; this overworld is where
proven actors live, work, trade, feud, and die.

## World-building rules

1. **Real skeleton, original soul.** Every settlement stands on an actual
   real-world place: its terrain, coast, water, forest, road pattern, and
   built massing are retained as skeleton. Names, inhabitants, factions, and
   culture are original. Provenance (real place, coordinates, why it fits,
   what is retained, licence) is recorded per settlement in `data/world.json`.
2. **Respect for real communities.** Geography, climate, built form, and
   infrastructure may inform a skeleton. Real poverty, real cultures, and
   Indigenous places are never turned into caricature or costume.
3. **Connected by real corridors.** Settlements join through actual forest
   belts, river valleys, coasts, mountain passes, and road/rail corridors
   wherever the real geography offers them. The graph must explain travel,
   trade, conflict, level bands, and skill/economy loops.
4. **Every faction has a home that fits its life.** Economy, architecture,
   ecology, traversal style, and enemies/allies decide the morphology:
   port, burg, slum-edge, industrial district, abbey town, caravan oasis,
   lock-keeper village, and so on.
5. **Free data only.** SlipCurve GIS / Landbraid funnel first; OpenStreetMap
   and public terrain/forest data where the funnel does not cover a place.
   Attribution and licences recorded. No purchases.

## Structure (to be filled region by region)

- **Regions** — each a real geographic province (coast, salt waste, fen,
  kiln country…) holding several faction settlements.
- **Capitals / towns / burgs / strongholds / ports / dungeon mouths** —
  settlement tiers with services, skill trainers, and economy roles.
- **Routes** — roads, river runs, coastal hops, passes; each with traversal
  hazards, patrols, and trade goods.
- **Level bands** — danger radiates along routes, not in rings: a short road
  through a hostile forest can outrank a long safe causeway.
- **Skill/economy loops** — RuneScape-style gathering/processing chains tied
  to faction economies (kiln → ash porters → glass witnesses…), so travel is
  motivated by work, not only by quests.

## Phase 1 deliverable

1. Faction/place matrix covering **every** faction (`data/factions.json`).
2. Machine-readable world graph with provenance (`data/world.json`).
3. Interactive atlas on GitHub Pages (factions, settlements, corridors,
   routes, regions, links back to GAME/Yard/studios/SlipCurve).
4. One proof region from a real place's GIS skeleton, rendered in 3D in the
   browser, settlements connected through real forest/terrain.
5. Production pipeline note with exact gaps (`docs/pipeline.md`).

Then: expand region by region, small verified commits, live Pages verified
each increment.
