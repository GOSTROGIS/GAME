# Floors and the run loop: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generated, seeded dungeon floors with locks, keys, rest points, regional spawns, story spines and a Souls-style run loop, playable on a floor page.

**Architecture:** Four pure simulation modules under `site/fight/sim/` (rng, floor, spawns, run), each tested in Node with no browser. The floor page then drives `createParty`/`stepParty` room by room on top of the atmosphere from step 2.

**Tech Stack:** Node 22 `node:test`, three.js 0.160.0 via importmap, the existing party engine in `site/fight/sim/party.mjs`.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md`, section 3.

## Global Constraints

- Deterministic: no `Math.random` in any sim module. All draws come from `createRng` streams.
- No hand-kept rosters. Spawn pools read `fighters` from `site/fight/encounter.mjs` at call time, so rigs Codex adds join their home region without edits.
- Room half-extents come from `room` in `site/fight/sim/party.mjs`: standard 8 × 5.5, large 11 × 7.5, boss 13 × 9.
- Commit and push straight to main. Publish only the route being changed to HOLLOW-MARCH-WEB.
- Commit messages and docs: no semicolons, no em dashes.

## File structure

| File | Responsibility |
|---|---|
| `site/fight/sim/rng.mjs` | sfc32 streams from string seeds, `split(label)` for independent streams |
| `site/fight/sim/floor.mjs` | grid layout, loops, boss leaf, locks and keys, rest points, `solve()` |
| `site/fight/sim/spawns.mjs` | regional pools, regional boss, `populate()`, `storyFloor()` |
| `site/fight/sim/run.mjs` | run state as JSON: move, clear, rest, die, bloodstain |
| `tools/gallery/test-floors.mjs` | rng and floor tests, the 10,000-seed sweep |
| `tools/gallery/test-run.mjs` | spawn and run-loop tests, bloodstain replay sweep |
| `site/fight/dungeon/` | the playable floor page (task 5) |

---

### Task 1: Seeded streams

**Files:** Create `site/fight/sim/rng.mjs`. Test `tools/gallery/test-floors.mjs`.

**Produces:** `createRng(seed) → {key, next(), int(n), chance(p), pick(list), shuffle(list), split(label)}`. `int` throws on a non-positive bound, `pick` throws on an empty list. Numeric and string seeds name the same stream.

- [x] Write failing tests: same seed same stream, split streams independent, `int` uniform within 5% over 40,000 draws, shuffle keeps every item, pinned first three values `[925243,886691,289713]` for seed `pin`.
- [x] Run: `node --test tools/gallery/test-floors.mjs` fails on the missing module.
- [x] Implement cyrb128 seeding plus sfc32 with 12 warm-up draws.
- [x] Tests pass.

### Task 2: Floor generator

**Files:** Create `site/fight/sim/floor.mjs`. Test `tools/gallery/test-floors.mjs`.

**Produces:** `generateFloor({seed,region,tier}) → {seed,region,tier,start:0,boss,width,rooms:[{id,x,y,depth,kind,size,rest,key}],links:[{a,b,lock}]}`. `solve(floor) → {reached:Set,keys:Set}`. `neighbours(floor,id)`. Tables `roomCounts {1:8,2:11,3:14,4:16}`, `lockCounts {1:2,2:3,3:4,4:4}`, `restCounts {1:1,2:2,3:2,4:3}`, four `colours`, four `shapes`.

Rules as built:
- Rooms grow one grid cell at a time from a random start cell inside a square of side `ceil(sqrt(n))+1`. Every growth step adds a tree door.
- The boss is the deepest dead end of the tree. Extra doors (`round(n × 0.15)`) join grid neighbours, never the boss room. If a loop shortens the path to the boss below the floor's maximum depth, the attempt is discarded and the next attempt stream (`floor:seed:region:tier:attempt`) is tried, up to 64.
- Locks never sit on a door of the start room. Keys are placed by walking outward: the reachable set with the keys placed so far decides where the next key may go, so each key is reachable without its own door. No key in the start or boss room.
- Rest points: the start room plus `restCounts[tier]` rooms, one from each depth band, never the boss room or a room beside it.
- About 30% of ordinary rooms are large.

- [x] Write failing tests: counts, grid adjacency, determinism, lock and key pairing, rest counts, and the sweep below.
- [x] Acceptance sweep: all 22 regions × tiers I to IV × seeds 1 to 10,000 (880,000 floors). Each is fully solvable, the boss room is a leaf at maximum depth, no rest point touches it, no key sits in it. Runs in about 55 s.
- [x] Implement and pass.

### Task 3: Spawns and story spines

**Files:** Create `site/fight/sim/spawns.mjs`. Test `tools/gallery/test-run.mjs`.

**Produces:** `regionFighters(region)`, `spawnPool(region)` (everyone in the region except group `bosses`, unless that leaves nobody), `regionalBoss(region)`, `populate(floor,{guardian}) → floor + {guardian, rooms[].foes:[{fighterId,tier}]}`, `storyFloor(routeId,index,seed) → populated floor + {story:{route,name,lore,hazard}}`, `roomFoes {standard:[1,2],large:[2,3]}`.

- Regional boss: the last opponent of the region's first story route in `dungeons` order, otherwise the strongest `bosses` fighter of the region by tier-1 hp × damage, otherwise the strongest fighter of the region. White Meridian has no bosses and falls to the third rule.
- A story floor uses its stage's own region and tier, so The Third Knot's second floor is built in Gloamharbor.
- The second route of Hollow Abbey and Cinderward is reachable through `storyFloor` now. The secret exit that leads to it belongs to the map in step 5.

- [x] Tests: every region has a pool and a playable boss, story guardians, room foe counts, determinism, every story stage keeps opponent, lore and hazard.
- [x] Pass.

### Task 4: Run loop

**Files:** Create `site/fight/sim/run.mjs`. Test `tools/gallery/test-run.mjs`.

**Produces:** `createRun({floor,party,inventory})`, `doors(run)`, `move(run,to)`, `gather(run,item)`, `clearRoom(run)`, `rest(run)`, `die(run,{x,z})`, `touchBloodstain(run,{x,z})`, `touchReach = 1.2`. Phases: `exploring`, `fighting`, `complete`.

- Moving into an uncleared room starts a fight. Clearing it takes its key. Clearing the boss room moves gathered items into the inventory and completes the floor.
- Resting needs a rest point, restores every vital and wakes every cleared room.
- Death drops gathered items as a bloodstain clamped to the room and rounded to 0.01 (with `-0` stored as `0`, because JSON writes `-0` as `0`), returns the party to the last rest point, and erases any older stain.
- Keys stay held after a death. The spec says gathered items form the bloodstain and does not name keys, so keys are kept as Dungeoneering does. Flagged to Gabriel.

- [x] Tests: full play-through of 1,200 floors ends complete with the inventory merged, locks refuse without a key and open with it, rest rules, bloodstain recover and loss, and the replay sweep: tiers I to IV × seeds 1 to 10,000 saved as JSON, rebuilt from the seed, stain in the same room and position.
- [x] Pass. The sweep caught the `-0` bug.

### Task 5: Playable floor page

**Files:** Create `site/fight/dungeon/index.html`, `site/fight/dungeon/dungeon.js`, `site/fight/dungeon/minimap.mjs`. Modify `site/fight/world/atmosphere.mjs` (`apply` takes a `{half, openings}` layout) and `site/fight/world/rooms.mjs` (no boulders in doorways). Test and screenshots: `tools/gallery/dungeon-page.mjs test|shots` (headless, SwiftShader). It serves `packages/` beside `site/` for the catalog rosters and caches catalog rigs with curl.

**Consumes:** `createWorld`/atmosphere from `site/fight/world/` (same calls as `site/fight/lab/lab.js`), `createParty`/`stepParty`/`living` from `sim/party.mjs`, the GLB loader and hash check from `site/fight/fight.js` lines 395 to 431, everything from tasks 1 to 4.

**URL:** `?region=Dunmire&tier=1&seed=1` or `?route=reed-tithe&floor=0&seed=1`, plus `quality=ultra|high|medium|low`. Here `tier` is the floor tier, so the render tier moved to `quality`.

- [x] Page state: `run` from `createRun`, the current room's world from `createParty({party, foes:room.foes, size:room.size})` with the Bell Warden as `control:'player'`.
- [x] Room shell: the region atmosphere from `regions.json`, room walls at the `room[size]` half-extents, one door arch per link on the wall facing the neighbour (east, west, north, south from grid offsets). A locked arch shows its colour and shape and an iron bar. An open arch is a dark mouth.
- [x] Door use: walking into an open door while the room is clear calls `move`, rebuilds the party world at the opposite wall, and runs the 2.4 s `reveal()` camera shot from step 2.
- [x] Fight end: party hook `won` calls `clearRoom`. Hook `lost` calls `die` with the player's position.
- [x] Rest point: a lit brazier in rest rooms. Pressing E beside it calls `rest`.
- [x] Bloodstain: a dark red decal plus a faint glow at the stored room and position. Walking within `touchReach` recovers it.
- [x] Keys: the key mesh in a cleared key room, taken on clear, listed in the HUD by colour and shape.
- [x] Minimap: canvas in the corner, rooms as rounded squares, visited rooms lit, locks drawn in their colour, rest points and the bloodstain marked.
- [x] `window.dungeon` exposes `run`, `goto(roomId)`, `clear()` and `frame()` for screenshots and tests.
- [x] Headless test: page loads, the start room renders, `goto` into a fight and `clear` advance the run, the minimap draws, no console errors.
- [x] Ultra and Low screenshots of a Dunmire room and a Cinderward boss room, sent to Gabriel.

Notes from the build: a door on the near wall is a low threshold, not a full arch, because a full arch hid the fight from the 40° camera. The ui-tokenize hook blocks literal sizes in page CSS, and its catalog names variables that the Sill Yard pages do not define, so the page styles live in `dungeon.css` on the `site.css` palette, as the lab page does.

### Task 6: Publish

- [ ] `node --test` on test-floors, test-run, test-party, test-world, plus `node tools/gallery/test-fight.mjs`.
- [ ] Commit to HOLLOW-MARCH main and push.
- [ ] Copy `site/fight/sim/*.mjs` (rng, floor, spawns, run) and `site/fight/dungeon/` to HOLLOW-MARCH-WEB `fight/`, with web import paths, without touching the live fight page. Push and confirm the Pages deploy.
- [ ] Schedule the next wakeup for step 4 (loot, inventory, stash).
