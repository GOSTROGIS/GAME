# Actor & Faction Taxonomy — Reconciled Counts

Read as plain text from source (GAME code is never cloned/built/run in this
lane). Counts verified 2026-12-13; full profiles land in `data/factions.json`.

## Faction registers — `GAME:packages/content/src/faction-registers.json`

**33 factions · 54 members each = 1,782** (1,620 register + 162 cast cohort; Common League 0+54 all-cast, Saints 34 staff + 20 principals, Washhouse Kin 34 + 20 mutants; plus 40 companion beasts outside the count).

| Canon region | Factions |
| --- | --- |
| Hearthmere | The Hearthmere Roll (47), Wardens of the Dusk Bell (47), The Common League (0 written members) |
| Hearthmere Underways | The Washhouse Kin (34), The Choir Beneath the Roots (54) |
| Dunmire | Sisters of the Drowned Parish (47), Princes of the Living Dark (43) |
| Cinderward | The Black Kiln Compact (47), The Rivet Hospice (54) |
| Hollow Abbey | The Abbey of the Last Clause (47), The Saints of the Last Bed (34) |
| Graven March / The Graven Road | The Far Mile Survey (47), The Company of Unclaimed Dead (47), The Court of Hide and Horn (54), The Widows of the Ninth Mile (54) |
| Pale Measure | Synod of the First Light (46), The Assize of Weights (54) |
| Smothered Kiln | The Pit of the Ninth Hour (54), The Vigil of Cold Ash (54) |
| Gloamharbor | The Drowned Pilots (54) |
| Veil Coast / Frontier | The Rime Lanterns (54), Mothers of the Ebb (54) |
| Salt Waste / Frontier / Mirror-Salt | Keepers of the White Wells (54), The Blind Caravan (54), The Glass Witnesses (54), The Black Signal (54), The Bitter Guard (54, Salt Watch) |
| Warden Reed / Sluice Chapel / Anchor Field | The Rushlight Post (54), The Lock Brethren (54), The Chain Divers (54) |
| Cairnmarket / Ember Gate / White Meridian | The Penny Mourners (54), Porters of the Ember Gate (54), The Exiles of Noon (54) |

Each register entry carries an opening hook, a secret, and a `thread` link to
another faction — the seed of the world graph's conflict/trade edges.

## Other actor classes (must all become specific original beings in-world)

| Source | Count | Notes |
| --- | --- | --- |
| `GAME:packages/content/src/march-roster.json` | 100 people, 100 enemies, 20 mutants | Spread 10-per-region across 8 canon regions (Hearthmere, Graven March, Dunmire, Cinderward, Hollow Abbey, Salt Waste Frontier, Veil Coast Frontier, Gloamharbor); people/enemies are factionless in source |
| `GAME-factionless-studio` | 100 actor packages | People model production |
| `GAME-enemy-studio` | 100 actor packages | Enemy model production — in-world they are named beings with homes, not "generic enemies" |
| `GAME-afterward-studio` | 20 actor packages | Afterward mutants (Washhouse Kin kin) |
| `GAME:packages/content/src/frontier-bestiary.json` | 29 families, 58 forms | Regional beast families with quest hooks |
| `GAME:packages/content/src/saint-procession.json` | 17 saints, 20 beasts | Saints of the Last Bed principals/attendants |
| `GAME:assets/bestiary/forms/` | 356 files | Bestiary form art/provenance across named families |
| SlipCurve seeds `GAME:packages/content/manifests/slipcurve-seeds/` | 1,087 records (214 accepted) | Site-library seeds with Z-up→Y-up coordinate contract |

## Open reconciliation questions

- Resolved: the Common League's 54 are all cast (23 principals + 1 infirmary + 30 quest support) — the League is people, not a register, which fits its doctrine.
- Resolved: 22 Yard locations are 22 regions, each with 1–3 local factions and a sighting beast at tier I–IV — the level band used in data/world.json. Leaders/offices for all 33 in leadership.mjs; testimony cross-references form the canonical relation graph.
- Which bestiary families are faction-affiliated vs wild ecology per region.
