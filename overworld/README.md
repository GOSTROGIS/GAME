# The Hollow March — Overworld

The overworld design and atlas for **The Hollow March**, Gabriel's original
dark-fantasy open-world action RPG (Dark Souls + RuneScape + WoW lineage).

**Live atlas:** https://gostrogis.github.io/HOLLOW-MARCH-WEB/overworld/

## The rule that shapes everything

Every character and enemy in the entire experience is original and has depth.
There is no generic "man", "woman", "goblin", or equivalent filler anywhere.
The [Sill Yard](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/) is merely the
playtesting area — the actor proving ground where a being earns its place in
the world. This repo is where those beings get a world: regions, settlements,
roads, forests, ports, strongholds, and dungeon mouths, each built on the
skeleton of an actual real-world place.

## How the world is built

1. **Real places as skeleton.** Each faction's home is assigned a real
   town/city/burg/port/industrial district whose geography, climate, built
   form, and infrastructure fit that faction. We keep the terrain, coast,
   water, forest belts, and transport corridors; the inhabitants, names, and
   culture are wholly original. Real communities are never caricatured —
   especially slums and Indigenous places, whose geography may inform a
   skeleton but whose people and poverty are not costume.
2. **SlipCurve GIS extraction.** SlipCurve GIS and the Landbraid funnel
   catalogue supply terrain/building/forest/hydro/road data where they cover a
   place; free/open sources (OpenStreetMap, public DEMs) fill gaps, always
   with attribution and recorded licences. No data purchases.
3. **Digital twin → Blender → web.** Extracted skeletons are refined through
   SlipCurve's digital-twin tooling and Blender, then shipped as lightweight
   web runtime geometry. See [docs/pipeline.md](docs/pipeline.md) for the
   contract and the honest gaps.
4. **A connected graph, not a pile of maps.** Settlements join through actual
   forest belts, rivers, coasts, passes, and roads. The world graph explains
   travel, trade, conflict, level bands, and skill/economy loops — see
   [data/world.json](data/world.json).

## Connected repos

| Repo | Role |
| --- | --- |
| [GOSTROGIS/HOLLOW-MARCH](https://github.com/GOSTROGIS/HOLLOW-MARCH) | Canon: Sill Yard, faction registers, bestiary, Sable Reach atlas, gallery |
| [HOLLOW-MARCH-WEB](https://github.com/GOSTROGIS/HOLLOW-MARCH-WEB) | Published map, Yard, peoples and gallery |
| [HOLLOW-MARCH-UTILITIES](https://github.com/GOSTROGIS/HOLLOW-MARCH-UTILITIES) | Regional networks served from `data/<slug>.json` |
| [GOSTROGIS/HOLLOW-MARCH-PEOPLE](https://github.com/GOSTROGIS/HOLLOW-MARCH-PEOPLE) | People model production/review |
| [GOSTROGIS/HOLLOW-MARCH-ENEMIES](https://github.com/GOSTROGIS/HOLLOW-MARCH-ENEMIES) | Enemy model production/review |
| [GOSTROGIS/HOLLOW-MARCH-MUTANTS](https://github.com/GOSTROGIS/HOLLOW-MARCH-MUTANTS) | Afterward mutant model production/review |
| GOSTROGIS/SLIPCURVE *(private)* | GIS, digital twin, funnel reader — integration contract only from this lane |
| GOSTROGIS/CONSULTING* *(private)* | Landbraid funnel data repos feeding SlipCurve GIS |
| [GOSTROGIS/slipcurve-samples](https://github.com/GOSTROGIS/slipcurve-samples) | Published funnel catalogue (`catalog-map.json.gz`) |

Live surfaces: [Sill Yard](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/) ·
[Faction registers](https://gostrogis.github.io/HOLLOW-MARCH-WEB/factions/) ·
[Model gallery](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/) ·
[HOLLOW-MARCH gallery](https://gostrogis.github.io/HOLLOW-MARCH-WEB/)

## Layout

- `index.html` + `js/` + `css/` — the interactive overworld atlas (GitHub Pages)
- `data/world.json` — machine-readable world graph: factions, settlements,
  routes, regions, provenance, licences
- `data/factions.json` — reviewed faction profiles and real-place assignments
- `docs/design-bible.md` — world design: regions, level bands, economy loops
- `docs/pipeline.md` — SlipCurve GIS → digital twin → Blender → web pipeline
- `tools/` — extraction/pre-bake scripts for proof regions

## Status

Phase 1 landed: faction/place matrix for all 33 factions (54 members each,
1,782 total) on a western North America skeleton, machine-readable world
graph (33 settlements, 40 routes), interactive atlas, and the Howe Sound
head proof region rendered in 3D from a real GIS skeleton
([proof.html](proof.html)). Next: expand region by region — generalized
format-4/5 tile packs, forest instancing in the twin runtime, dungeon
mouths for the five expeditions. Commits land in small verified increments;
the live Pages site is the record.
