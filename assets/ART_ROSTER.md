# Art roster and completion ledger

Audited on 2026-12-11 with Git LFS payloads hydrated.

This ledger turns the hand-off into countable deliverables. Canonical IDs, names, regions, factions, ranks, and ordering stay in the game-data modules; this file records art coverage without duplicating those sources. The founding raster collection uses `art-index.json`. Expansion creature illustrations use `bestiary/frontier-art.json`.

## Founding raster collection

| Subject group | Canonical source | Subjects | Concept masters | Transparent cutouts | Status |
|---|---|---:|---:|---:|---|
| Playable origins | `src/data/character.js` (`ORIGINS`) | 8 | 8 / 8 | 8 / 8 | Complete |
| Named NPCs and special-region characters | `src/data/characters.js` (`CHARACTERS`) | 42 | 42 / 42 | 42 / 42 | Concept roster complete |
| Individual bestiary forms | `packages/content/src/bestiary.data.js` (`BESTIARY`) | 178 | 178 / 178 | 11 / 178 | Cutouts in progress |
| **Total** | Canonical modules above | **228** | **228 / 228** | **61 / 228** | **167 creature cutouts remain** |

## Supplementary family coverage

| Deliverable | Canonical source | Complete | Pending | Total |
|---|---|---:|---:|---:|
| Bestiary family concept plates | `packages/content/src/bestiary.data.js` (`ENEMY_FAMILIES`) | 21 | 0 | 21 |

Family plates establish visual grammar for groups; they do not replace the 178 individual bestiary masters or cutouts.

## Illustrated gallery and Blender rigs

| Collection | Actors | Blender views |
|---|---:|---:|
| Playable origins | 8 | 32 |
| Named cast | 42 | 168 |
| Additional cast with distinct profiles | 70 | 280 |
| Founding creatures in 21 families | 178 | 712 |
| Expansion creatures in 29 new families | 58 | 232 |
| **Total** | **356** | **1,424** |

Each profile pairs flat artwork with a pose-tested 3D prototype and offers the front, side, rear and combat-camera views. The 58 expansion creatures have individual concept PNGs, subcategories, encounter notes and links to 29 existing quests. The gallery covers 236 creatures across 50 families.

The [expansion field guide](../packages/content/src/frontier-bestiary.json) owns the new records. The [model catalog](../site/model-catalog/catalog.json) pins each GLB by revision and SHA-256 on the `actor-production` branch. The Sill Yard uses separate animated copies of Bell Warden and Knucklelatch. Both have idle, movement, attack and hit clips. The remaining 354 actors retain their pose-tested rigs. The Last Infirmary adds 13 illustrated narrative profiles to the character log, bringing it to 125 characters. Its source records are in [the narrative chapter](../packages/content/src/last-infirmary.data.js).

## Acceptance rules

- A concept master counts only when its approved PNG, exact prompt or generation direction, hash or lineage, dimensions, rights declaration, and maturity flags are committed.
- A cutout counts only when it has genuine alpha, transparent corners, a non-empty opaque silhouette, source-master lineage, and no baked checkerboard.
- Concept art and prototype cutouts do not imply runtime integration, animation, collision, rigging, LODs, or production readiness.
- Game-data modules are the authority for roster membership. This ledger and `art-index.json` must be updated in the same commit whenever an art batch changes a completion count.

## Next production order

1. Produce the remaining 167 individual bestiary transparent cutouts family by family.
2. Use the reviewed GLBs for animation, performance testing and combat integration.
3. Continue strict provenance and rights review before larger art batches.
