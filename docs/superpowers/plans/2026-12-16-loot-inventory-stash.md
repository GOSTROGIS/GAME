# Loot, inventory and stash: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Step 4 of the Sill Yard dungeons. Foes drop items from tiered tables, the party carries a 12-slot pack with a keyring, a key slot and a RuneScape 3 tool belt beside it, tools open skill doors and give perks, a 120-slot stash persists per browser, gear is owned before it can be worn, and every floor foe grants experience.

**Architecture:** All rules live in pure modules under `site/fight/sim/` (items, loot, pack) and in `site/fight/save.mjs`, which takes a storage object so node tests run it without a browser. `floor.mjs` gains skill doors drawn from their own random stream, so every existing floor field stays identical for a given seed. The dungeon page renders drops, the pack HUD, skill doors and a provisioning panel that stands in for the hub until step 5. The wardrobe reads ownership from the save.

**Tech Stack:** Plain ES modules, `node --test`, three.js 0.160 on the page, puppeteer-core with SwiftShader for page checks.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md`, section 4 (decisions of 2026-12-16 on tools and gear ownership included).

## Global Constraints

- `node tools/gallery/test-fight.mjs`, `node --test tools/gallery/test-expeditions.mjs` and `node --test tools/gallery/test-yard-stats.mjs` pass unchanged.
- `Math.random` is forbidden in `sim/`. All rolls come from `createRng(seed).split(label)`.
- No hand-kept rosters: drop tables derive from `gear.mjs` fittings, `armour.mjs`, the catalog group and the item registry.
- Commit messages, comments and docs contain no semicolons and no em dashes.
- Colours in page code go through `var(--token)` in CSS (ui-tokenize hook).
- Commit straight to `main`, publish the dungeon route to HOLLOW-MARCH-WEB and check it live.

## Item model

An item id is a string. A pack or stash slot is `{id, n}`. A pack slot also carries `found`, the part of `n` gathered on this floor.

| Kind | Id form | Stack | Where it goes |
| --- | --- | --- | --- |
| consumable | `tincture`, `salts`, `clarity` | 5 | pack slot |
| tool | `tool:<kind>:<grade>`, kind in `pry`, `cutters`, `lantern`, `spade`, grade 1 to 4 | none | belt |
| gear | `gear:<fighterId>:<slot>:<pieceId>` | 1 | pack slot |
| armour | `armour:<layerId>` | 1 | pack slot |
| key item | `key:<id>` | none | key slot |

Door keys are not items. They stay on `run.keys` as today.

## Tasks

### Task 1: Item registry (`site/fight/sim/items.mjs`)

**Produces:** `item(id)` returning `{id, kind, name, stack, rarity, grade?, tool?, wearer?, slot?, piece?, layer?, restore?}` or `null` for an unknown id. `consumables`, `toolKinds` (`[{kind, name, opens, perk}]`), `gradeNames` (`['tin','iron','steel','ashsteel']`), `gearItems(fighterId)` (the non-starter pieces and armour layers that fighter can wear, with rarity).

Rarity rules from the spec: consumables common, tool grade 1 to 4 common, uncommon, rare, relic. Gear piece index 1 uncommon, index 2 rare. Armour silk and hide uncommon, mail rare, plate relic. Starter pieces (index 0) and `original` are never items.

Tests in `tools/gallery/test-loot.mjs`: every id `gearItems` returns resolves through `item`, round-trips its fields, and names a piece that `loadout` accepts. Unknown and malformed ids return `null`.

### Task 2: Pack, belt and key slot (`site/fight/sim/pack.mjs`)

**Produces:** `packSize=12`, `stashSize=120`, `stow(holder, id, {found})` returning `'slot'|'belt'|'key'|'full'|'unknown'`, `take(slots, id)` (removes one, found first) returning the slot it came from or `null`, `countSlots`, `dropFound(slots)` returning the removed `{id,n}` list, `settle(slots)` setting every `found` to 0, `addTool(belt, id)` keeping the higher grade, `toolGrade(belt, kind)`.

`holder` is `{slots, belt, keyItems, limit}`. Stacking fills an existing stack of the same id before opening a slot.

Tests in `tools/gallery/test-pack.mjs`: stack to 5 then open a new slot, the 13th distinct item is `'full'`, tools never take slots and a lower grade never replaces a higher one, key items never take slots, `take` spends found units first, `dropFound` removes exactly the found units and drops empty slots.

### Task 3: Loot tables and rolls (`site/fight/sim/loot.mjs`)

**Produces:** `rarities`, `rarityWeights` (the spec table by tier), `dropChance(group)` (beasts `bestiary` and `mutants` 0.4, `bosses` 1, everyone else 0.5), `tableFor({foeId, wearer, tables})` (the foe's own table from `tables[foeId]` when given, else the default: consumables, all tool grades, `gearItems(wearer)`), `rollRarity(rng, tier, available)`, `roll(rng, {tier, table})`, `dropsFor(rng, {tier, foeId, group, wearer, belt, tables})`.

A rarity with no entries in a table is left out and the remaining weights are renormalised, so a table never yields nothing for want of a relic. Cutters on the belt add 0.1 to the drop chance. Bosses roll twice.

Tests: over 100,000 rolls per tier with every rarity available, each rarity's share is within 0.5 percentage points of the spec. Tier I never yields a relic. Drop chance over 100,000 foes is within 0.5 points per group, and cutters add 10 points. A boss always yields two items. Gear in a default table always belongs to the wearer. A foe table replaces the default. The same seed gives the same drops.

### Task 4: Skill doors in floors (`site/fight/sim/floor.mjs`)

**Produces:** links may carry `obstacle: {kind, grade}`. `solve(floor, {tools})` treats an obstacle as passable only with a matching tool at or above its grade, and `solve(floor)` with no tools ignores obstacles as today.

Candidates are loop links (not in the spanning tree) and the single link into a leaf room that is not the boss, holds no key and has no rest point. The count is `max(1, round(rooms / 6))` when candidates exist. Grades are drawn from 1 to the floor's tier. Everything is drawn from the stream `floor:${seed}:${region}:${tier}:doors` after the layout is final, so rooms, links, locks and keys are unchanged.

Tests added to `test-floors.mjs`: for seeds 1 to 10,000 at every tier, every key and the boss are reachable with no tools, every room is reachable with ashsteel tools, every obstacle grade is at most the tier, and no obstacle sits on a start-room link. All existing pins and sweeps pass unchanged.

### Task 5: Run loop with the pack (`site/fight/sim/run.mjs`)

**Produces:** `createRun({floor, party, pack, belt, keyItems})`. `run.pack` is the slot list, `run.gathered` is removed. `gather(run, id)` stows with `found` and returns the stow result. `use(run, id)` spends one consumable and returns its restore record. `doors` reports `obstacle` and opens it only with the belt. `clearRoom` calls `settle` on the boss room. `die` moves the found units into the bloodstain. `touchBloodstain` stows what fits and leaves the rest on the stain.

Tests in `test-run.mjs` updated for the pack: a full run clears every floor with all keys reachable and settles found items, the bloodstain holds exactly the found units and the 40,000-seed replay lands it in the same place, a bloodstain larger than the free slots returns what fits and keeps the rest, belt and key items survive death.

### Task 6: Save, stash and ownership (`site/fight/save.mjs`)

**Produces:** `saveKey='hollow-march:dungeon:v1'`, `emptySave()`, `parseSave(text)` returning `{ok:true, save}` or `{ok:false, error}`, `createStore(storage)` with `load()`, `write(save)` and `owned()` returning a `Set` of item ids. `move(save, from, to, index)` moves one slot between `stash` and `pack`. `bank(save, run)` puts a finished run's pack, belt and key items back and adds every gear or armour id found to `owned`. `grandfather(storage)` reads the existing player wardrobes and armour saves and returns the item ids they have on.

Save shape: `{version:1, stash:[{id,n}], pack:[{id,n}], belt:{kind:grade}, keyItems:[id], owned:[id]}`. Rejected: not JSON, wrong version, a slot with an unknown id, `n` outside 1 to the stack size, more than 120 stash or 12 pack slots, belt grades outside 1 to 4, owned ids that are not gear or armour. A rejected save is copied to `saveKey+':rejected'` and the store starts from `emptySave()` plus the grandfathered pieces, so nothing valid is overwritten silently.

Tests in `tools/gallery/test-save.mjs` with an in-memory storage: round trip, each rejection, the rejected copy, grandfathering from Warden and second-fighter wardrobe keys, `move` limits, `bank` ownership.

### Task 7: Wardrobe ownership (`gear-ui.mjs`, `armour.mjs`)

`readOutfit(id, role, owned)` clamps every player-role piece that is not owned to the starter piece. The wardrobe shows unowned player pieces as disabled options labelled "found in dungeons". Opponent roles are unchanged. The three fight suites pass unchanged, because they call `battleStats` with explicit gear.

Check: a page test on the Sill Yard with an empty save shows only starter pieces enabled for the Warden, and with a save that owns `gear:bell-warden:head:vigil` that option is enabled.

### Task 8: Experience from floor foes (`growth.mjs`)

**Produces:** `awardVictory(storage, fighterId, opponent, {enemy, usage, region, dungeon, depth})` in a new `site/fight/growth-store.mjs`, which reads and writes the same wallet keys `growth.mjs` uses. `growth.mjs`'s `award` calls it, so free duels and expeditions keep their exact rewards. The dungeon page calls it for every defeated foe with `dungeon` set to `dungeon:<region>:<tier>` and `depth` to the floor's tier.

Check: `test-yard-stats.mjs` passes unchanged, and a new test confirms `awardVictory` gives the same record and marks as `victory` for a sample win.

### Task 9: Page wiring (`site/fight/dungeon/`)

- Drops land at the foe's last position as small glinting props and are picked up by walking within `touchReach`. A full pack leaves the item where it lies with a toast.
- HUD: 12-slot pack strip, the keyring chips, a key slot chip and four belt icons with grade pips. Keys 1, 2 and 3 use a tincture, salts and clarity drops.
- Skill doors draw their obstacle (bars, wire, darkness, a silt mound) and name the tool and grade when the party is near. With the right tool the obstacle clears on approach.
- Minimap: obstacle doors are marked and the lantern reveals rooms next to seen rooms.
- Provisioning panel before the run and a floor summary after it, both moving items between pack and stash, standing in for the hub until step 5.
- Experience toasts per defeated foe.

Check: `tools/gallery/dungeon-page.mjs test` extended to defeat a room, pick up a drop, use a tincture, find a skill door, die with a found item and recover it. Screenshots on Ultra and Low.

### Task 10: Publish

Copy the changed `site/fight` files to HOLLOW-MARCH-WEB keeping its web-only imports, run `publish-rig-manifest.mjs`, push, wait for Pages and check the dungeon and the Sill Yard in Chrome and in Gabriel's Edge.
