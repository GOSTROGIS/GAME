# Sill Yard dungeons: design

Date: 2026-12-16. Owner: Gabriel Ostrowidzki. Lane: Claude (world, combat systems, atmosphere). Codex continues to build characters.

## Goal

Turn the Sill Yard from a one-on-one combat study into a dungeon game that plays like Atic Atac, Zelda, Dark Souls and RuneScape/WoW together, structured like RuneScape Dungeoneering. Floors are generated from a seed, rooms are larger and alive with weather, the Sill Yard becomes a walkable hub, and the regions form a node map in the style of Super Mario World (SNES).

## Decisions

| Topic | Decision |
| --- | --- |
| Run structure | Generated floors. A new seeded layout every run. |
| Device target | Gaming PC or laptop at full quality. Automatic scaling to High, Medium and Low on weaker devices, with a manual override. |
| Camera | Perspective three-quarter follow camera. |
| What a fighter brings | A limited inventory. Everything else stays in a stash at the hub. Stats growth and skills persist. |
| Progression | Higher-tier dungeons unlock by clearing nodes, never by a level gate. Any unlocked tier is open at any growth. |
| Rewards | Experience is never reduced for outgrowing a dungeon. Drop quality and rare-drop chance scale with dungeon tier. Drop tables are keyed by fighter so each character can receive its own gear table. |
| Death | Bloodstain. Return to the floor's last rest point. Items gathered this run drop where you fell and are recovered by reaching them. Dying again first loses them. Stash and growth are never at risk. |
| Hub | The Sill Yard becomes a walkable hub with stash, rest, gear, free duels and the gate to the map. |
| Map | A Super Mario World node map. Each of the 22 regions is a node. Clearing a node opens paths to its neighbours. Secret exits open hidden paths. |
| Party | The player plus AI companions from the roster. Other players can fill the same slots. |
| Build location | Inside `site/fight/` in GOSTROGIS/HOLLOW-MARCH. The simulation stays free of rendering and browser APIs so the Hearthmere Colyseus server can run it for online play. |

## Non-negotiable constraints

1. Free duels and the seven existing expeditions play exactly as before, except that from step 4 the player wears only gear they own (section 4, decided by Gabriel 2026-12-16). `node tools/gallery/test-fight.mjs`, `node --test tools/gallery/test-expeditions.mjs` and `node --test tools/gallery/test-yard-stats.mjs` pass unchanged at every step.
2. No hand-maintained rosters. Spawn pools, companions and drop tables derive from `site/model-catalog/catalog.json`, the stats tables in `site/fight/stats.mjs` and the release state reported by `tools/assets/audit-yard.mjs`. A fighter that Codex publishes and that passes the existing audit appears automatically as an enemy in its home region, as a recruitable companion and with the default drop table.
3. All simulation randomness comes from one seeded generator. `Math.random` is forbidden in `sim/`. Identical seed and inputs give identical results.
4. Art direction: no PS1/PS2 look, no jagged edges or blocky 90° geometry, blended edges, withered textures, strong contrast and gamma, no floating bits in the sky, no opaque background haze.
5. Ground warnings always render above weather and fog and are never hidden by atmosphere.
6. Work is committed directly to `main`. The live Pages site is updated as each step lands.

## Structure

```
site/fight/
  sim/            pure logic, no three.js, no DOM, no storage
    rng.mjs       seeded generator (sfc32), split streams per system
    party.mjs     combat for any number of fighters on two sides
    brains.mjs    AI controllers for enemies and companions
    floor.mjs     seeded room graph and room contents
    run.mjs       inventory, keys, rest points, bloodstain
    loot.mjs      drop tables and rolls
  world/          rendering
    camera.mjs    perspective follow camera and room transitions
    rooms.mjs     builds rooms from floor data
    atmosphere/   sky, fog, water, weather, wind, life, post-processing, quality governor
    hub.mjs       walkable Sill Yard
    map.mjs       node map
  data/
    regions.json  22 nodes, paths, tiers, weather presets, home routes
    drops/        default and per-fighter drop tables
  save.mjs        versioned browser storage for stash, unlocks, growth hand-off
```

The existing `encounter.mjs` keeps its exports and behaviour. Its internal helpers (`attack`, `impact`, `connect`, `block`, `release`, `resolveEffects`, `pressure`, `tick`) are exported so `party.mjs` reuses them rather than copying them.

## Build order

Each step has its own implementation plan and ends with something playable on the live site, with screenshots taken on Ultra and Low.

1. Party combat core.
2. Atmosphere and camera, proven on one sample room per region style.
3. Floors and the run loop.
4. Loot, inventory and stash.
5. Hub and node map.
6. AI companions.
7. Online co-op through Hearthmere.

## 1. Party combat

**World shape.** `world.actors` is a list. Each actor has `side` (`party` or `foes`) and `control` (`local`, `ai` or `remote`). The input for each step is a map from actor id to an input record of the shape `step` accepts today (`x`, `z`, `guard`, `attack`, `dodge`, `melee`, `ranged`, `magic`), plus `target` for an explicit target id.

**Targeting.** Each foe keeps a threat table. Damage dealt adds threat equal to the damage, and a guard-type taunt adds a fixed 60 threat. A foe attacks the living party member at the top of its table, falling back to the nearest. The local player soft-locks to the nearest foe within a 70° cone of the camera's facing. Tab cycles targets by distance. Companions attack the player's target unless their role sets otherwise.

**Attack tokens.** At most two foes may be in an attack wind-up against the same actor at once. A foe without a token keeps its engage distance and circles at 35% speed until a token frees.

**Warnings.** Every mark, lane, cone and seal is placed at wind-up against the targeted actor and never moves afterwards, as today.

**Roles** come from existing data. Bulwark: poise in the top quarter of the party, guards and taunts. Harrier: has `ranged` in `disciplines()`, keeps 5 to 7 units away and fires darts. Ritualist: has `magic`, keeps focus above 36 and casts sigils. Striker: everyone else, melee.

**Downed state.** At zero health a party member is downed. An ally standing within 1.2 units for 3 continuous seconds revives them at 30% health. A downed actor revived twice in one room stays down until the next rest point. Friendly fire is off. When every party member is down, the run returns to the last rest point with the bloodstain rule.

**Acceptance.** The three existing test suites pass unchanged. New tests cover token limits, threat order, revive timing, a two-against-three fight to completion and seed determinism (same seed and inputs produce an identical state hash after 3,600 steps).

## 2. Atmosphere and camera

**Camera.** Perspective, 42° field of view, pitched 40° down for gameplay and 32° for room entrances and boss reveals (decided 2026-12-16 after comparing 52° and 32° in the lab), following the party centre of mass with 0.18 s smoothing and framing every living party member plus engaged foes. Room transitions slide the camera through the doorway in 0.45 s while the new room's lighting fades in. Ground warnings are drawn with brightened edges and a slight lift so their footprint reads correctly under foreshortening.

**Rooms.** Standard 16 × 11 units, large 22 × 15, boss 26 × 18. The current arena is 9.2 × 5.6. Telegraph geometry is unchanged because it is measured from actors, not walls.

**Light and air.** HDR sky per region with a sun or moon placed by time of day. Shadows soften with distance. Exponential height fog lies in hollows and thins with height so it never reads as a wall. Volumetric light shafts from lanterns and sun on Ultra. A colour grade per region.

**Water and surfaces.** Reflective water with flow-mapped normals, shoreline foam from depth difference, projected caustics on the floor beneath and a ripple buffer fed by footsteps, rolls and impacts. Rain raises a wetness value that darkens albedo, raises gloss and fills puddle masks. Frost creeps across surfaces. Ice has a clear coat over dark water.

**Weather.** One global wind field with gusts drives particles, fog density, reeds, banners and embers. Rain streaks with splashes. Snow that accumulates on upward-facing surfaces over time. Blizzard gusts in waves. Embers with heat shimmer from a screen-space distortion pass. Salt dust. Ambient life: moths at lamps, glowing wisps that drift away from the player, crows on wreck ribs, bog spores. Ambient creatures are separate from the character catalog. Particles fall or drift and land, and nothing hangs in the sky.

**Weather in play.** Ice reduces ground friction so movement carries 0.25 s of slide. Wind deflects darts by up to 0.6 units over their flight. Rain extinguishes ember hazards it covers. Weather never changes warning timing and never hides warnings.

**Quality governor.** Measures median frame time over the first 4 seconds and chooses a tier, then re-evaluates every 10 seconds with a 2-second hysteresis band. Steps down when the median exceeds 18.5 ms, steps up when it stays below 12 ms. The player can lock a tier in settings, and the choice is saved.

| Feature | Ultra | High | Medium | Low |
| --- | --- | --- | --- | --- |
| Light shafts | Raymarched | Reduced steps | Screen-space fake | Off |
| Water reflection | Full resolution planar | Half resolution | Sky only | Flat tint |
| Weather particles | 60,000 | 25,000 | 8,000 | 2,000 |
| Bloom, grade, temporal anti-aliasing | All | All | Bloom and grade | Grade |
| Shadow map | 4096, two cascades | 2048 | 1024 | 1024, no soft filter |
| Pixel ratio cap | 2.0 | 1.65 | 1.25 | 1.0 |
| Post-processing resolution | Full | Full | Full | 70% |

Low draws its post passes at 70% of the canvas. Measured 2026-12-16 on Intel UHD Graphics 730 at 1912 × 948 in Dunmire, Low ran at 30 fps with full-size post passes and at 60 fps at 70%, with the colour grade intact. Ultra measured 6 fps, High 9 and Medium 20 on that machine, so the governor settles there on Low.

Warnings, hit flashes and the player ring are never reduced.

**Region presets** live in `data/regions.json`: sky, time of day, fog colour and density, wind strength and gust period, weather kinds and intensities, water presence, colour grade and ambient life.

**Acceptance.** One sample room per region style (bog, abbey, kiln, coast, salt, city) renders on Ultra and Low with screenshots. Ultra holds 60 fps on a gaming laptop GPU in a room with four fighters and heavy weather. Low holds 30 fps on a mid-range phone. Warnings remain visible in the densest weather of each preset.

## 3. Floors and the run loop

**Generator.** A floor is a grid graph built from the run seed, region and tier. Room count: tier I 8, tier II 11, tier III 14, tier IV 16. The layout is a spanning tree from the start room plus 15% extra links for loops. The boss room is a leaf at maximum depth. Locked doors use four colours and four shapes, as in Dungeoneering. Each key is placed in a room reachable without that key. Rest points sit in the start room and in one room per five, never adjacent to the boss room.

**Room contents** come from the region's spawn pool: catalog fighters whose home region is the node's region and whose release state is playable. Tier sets the beast tier and training. The boss is the authored guardian when the region hosts a story route, otherwise the strongest regional leader.

**Story routes** become authored spines inside their home regions: The Reed Tithe in Dunmire, The Silent Index and The Wax Chart in Hollow Abbey, The Second Fever in Smothered Kiln, The Third Knot in Veil Coast, The Borrowed Pulse and The Missing Rest in Cinderward. Their four floors keep their opponents, lore, hazards and guardians. Where a region hosts two routes, the second is reached through a secret exit on the map.

**Run loop.** Enter from the map with the carried inventory. Clear rooms, collect keys and loot, rest at rest points. Resting restores health, stamina and focus and respawns foes in rooms already cleared. On death the party returns to the last rest point used, and items gathered this run form a bloodstain at the place of death. Reaching it restores them. Dying before then removes it. Clearing the boss ends the floor, returns gathered items to the inventory and marks the node cleared.

**Acceptance.** Every generated floor for seeds 1 to 10,000 at every tier is fully completable: all keys reachable, boss reachable, no room unreachable. The bloodstain lands in the same room and position after respawn for any seed.

## 4. Loot, inventory and stash

**Inventory.** 12 slots carried into a run. Stackable consumables stack to 5. Keys, key items and tools never take inventory slots:

- **Keyring.** Door keys go on one keyring shared by the whole party. It holds every key of the floor and is emptied when the floor ends. Keys stay on the ring through death, as in Dungeoneering (decided by Gabriel, 2026-12-16).
- **Key slot.** Quest and story items that a route or door needs go in a key slot of their own, outside the 12.
- **Tool belt.** Tools work as in RuneScape 3: once a tool is on the belt it is always to hand and never takes a slot. A higher grade of the same tool replaces the lower one on the belt. The belt is kept between runs and is never lost on death.

**Tools** (decided by Gabriel, 2026-12-16: they open skill doors and also give a small perk). Four kinds in four grades (tin, iron, steel, ashsteel):

| Tool | Opens | Perk on the belt |
| --- | --- | --- |
| Pry bar | Rusted grates | Opens strongboxes: a cleared room rolls once more on its table |
| Cutters | Thornwire snarls | Each foe defeated has a further 10% chance to drop |
| Lantern | Unlit passages | The minimap shows what lies in the rooms next to a seen room (rest points, the boss, keys) and outlines the rooms beyond them |
| Spade | Silted culverts | Clearing a room has a 15% chance to turn up a consumable |

A skill door needs a tool of its kind at or above its grade. Skill doors only ever stand on loop links or on the way to side rooms that hold no key and no boss, so a floor stays completable without any tool. A floor's skill doors never exceed its tier in grade.

**Consumables.** Wound tincture (restores 35% health), smelling salts (restores 50% stamina) and clarity drops (restores 40% focus). Each stacks to 5 and is used from the inventory during a fight.

**Gear ownership** (decided by Gabriel, 2026-12-16: owned everywhere). The player wears only gear they own, in free duels as well as dungeons. The first piece of every slot and the original costume are owned from the start. Every piece a saved wardrobe already has on when this lands counts as owned, so no one loses the look they have. Gear found in a run is owned once the floor is cleared. Opponent wardrobes stay free, because they set the challenge rather than reward the player.

**Stash.** At the hub, 120 slots, saved per browser under a versioned key. Items move between stash and inventory only at the hub.

**Starting kit** (decided by Gabriel, 2026-12-16). The first time a fighter goes into a dungeon it receives three wound tinctures and a tin lantern, once per fighter. The tinctures go to the pack, or the stash when the pack is full.

**Experience.** Each defeated foe grants experience through the existing `mastery.mjs` rules, without any reduction for the player's growth. The floor's boss counts as a boss for first-clear and depth bonuses.

**Drop tables.** Each foe rolls on its own table if one exists, otherwise on the default table for its group. Rarity weights by dungeon tier:

| Rarity | Tier I | Tier II | Tier III | Tier IV |
| --- | --- | --- | --- | --- |
| Common | 70 | 58 | 46 | 34 |
| Uncommon | 25 | 30 | 34 | 36 |
| Rare | 5 | 11 | 17 | 23 |
| Relic | 0 | 1 | 3 | 7 |

A defeated foe drops something with a chance of 40% for beasts, 50% for people and 100% for bosses, and a boss rolls twice. Tools follow the rarity of their grade (tin common, iron uncommon, steel rare, ashsteel relic). Consumables are common. Gear pieces are uncommon for the second choice of a slot and rare for the third. Armour layers are uncommon (silk, leather), rare (mail) and relic (plate). Gear only drops in a form the player's own fighter can wear.

Gear tables are keyed by fighter id so a character's own table replaces the default when Codex delivers its gear. Existing armour layers and travelling gear are the first entries in the default tables.

**Acceptance.** Drop rates over 100,000 seeded rolls match the table within 0.5 percentage points. Stash and inventory survive reload and reject malformed saves.

## 5. Hub and node map

**Hub.** The Sill Yard becomes a walkable courtyard with the stash, a rest point, the existing Gear and Stats · Growth panels, free duels against any opponent and the gate to the map.

**Node map.** The 22 regions from the field journal are nodes: Hearthmere, Hearthmere Underways, Graven March, The Graven Road, Dunmire, Gloamharbor, Cinderward, Hollow Abbey, Veil Coast Frontier, Salt Waste Frontier, Veil Coast, Salt Waste, Mirror-Salt Waste, Warden Reed, Cairnmarket, Salt Watch, Ember Gate, Sluice Chapel, Pale Measure, Anchor Field, Smothered Kiln and White Meridian. Paths follow the overworld routes in `HOLLOW-MARCH-OVERWORLD/data/dungeons.json` where they exist. Node tiers follow the field journal's threat tiers and the overworld tier bands. Hearthmere is open from the start. Clearing a node opens the paths to its neighbours. Unlock state is saved per fighter.

**Canon settled while building the map (December 2026).** A dungeon mouth belongs to the region of the settlement it opens from. The dungeon under the Innermost Village (Forks) was named Veil Coast, after the rain that veils that coast, which collided with the Veil Coast region in the north, home of the Tide Mothers and the Veil Coast bestiary. It is now named the Innermost Village, like Hollow Abbey and Smothered Kiln are named for their own mouths, and it sits in Dunmire beside the Dunmire Ferry mouth. Mirror-Salt Waste runs at tier III-IV, not IV: every other mouth's band starts at its region's tier, and the story floors set there are tier III and IV.

**Acceptance.** A fresh save opens only Hearthmere. Clearing a node opens exactly its neighbours. The map and hub work with keyboard, touch and controller.

## 6. AI companions

Up to three companions join from the player's roster at the hub. Each uses the role brain from section 1. Companions use the player's earned growth rules for their own fighter ids and share the run's loot. A companion slot taken by a remote player uses `control: 'remote'` with no other change.

**Acceptance.** A party of four clears a tier I floor without player input beyond movement, and companions never stand inside a hostile warning after its wind-up begins when a free exit exists.

## 7. Online co-op

The Hearthmere Colyseus server runs `sim/` authoritatively at 60 steps per second. Clients send input records and render interpolated state. Up to four players per run, and empty slots take companions.

**Acceptance.** Two clients complete a floor together with identical end-state hashes on server and clients.

## Verification at every step

- Existing suites pass unchanged.
- New unit tests for the step's simulation.
- Browser check of the live page on desktop and a mobile viewport.
- Screenshots on Ultra and Low sent with each step.
