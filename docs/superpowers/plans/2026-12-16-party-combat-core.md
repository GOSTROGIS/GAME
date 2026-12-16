# Party combat core implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the Sill Yard simulate any number of fighters on two sides while every existing duel plays exactly as before.

**Architecture:** `encounter.mjs` exports its internal rules and splits `step` into reusable pieces (`controlPlayer`, `controlEnemy`, `separate`, `strike`, `reaches`) without changing behaviour. A new pure module, `site/fight/sim/party.mjs`, builds a party world and steps it with threat, attack tokens, area hits, downing and revival, reusing those pieces. Duel and party worlds differ only by optional fields (`bounds`, `hooks`, `localId`, `downed`, `fighterId`) that a duel never sets.

**Tech stack:** Node 22 ES modules, `node:test`, no new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md`, section 1 and the non-negotiable constraints.

**Status:** Executed inline on 2026-12-16 at the owner's instruction ("GO FOR IT"). All boxes below are checked against the commit that introduces this file.

## Global constraints

- Free duels and the seven expeditions play exactly as before. `node tools/gallery/test-fight.mjs`, `node --test tools/gallery/test-expeditions.mjs` and `node --test tools/gallery/test-yard-stats.mjs` pass unchanged.
- `sim/` has no rendering, DOM or storage, and no `Math.random`.
- Commit directly to `main`.

## Baseline note

`test-yard-stats.mjs` test "all 344 original P0 and P1 sculpts have reviewed replacements in the Yard" fails in a checkout without Git LFS objects, because `tools/assets/audit-yard.mjs` cannot find `site/fight/assets/bell-warden.glb`. It passes with `git lfs pull --include site/fight/assets/bell-warden.glb`. It is unrelated to this plan and fails identically before and after.

---

### Task 1: Export the duel rules without changing them

**Files:**
- Modify: `site/fight/encounter.mjs`

**Interfaces:**
- Produces: exported `actor, change, distance, face, arena, walk, turn, markLanding, listen, checkWord, attack, reaches, impact, block, connect, beginArt, release, resolveEffects, pressure, tick, controlPlayer, controlEnemy, separate, strike`. `walk` and `controlEnemy` read `a.bounds ?? arena`. Seals placed by `pressure` read `world.bounds ?? arena`. `connect` skips a target with `downed`, calls `world.hooks.hit(world,a,b,damage)` after damage and `world.hooks.defeat(world,a,b)` in place of ending the duel when hooks exist, credits `world.usage` only when `world.localId` is unset or equals `a.id`, and checks Vesper's protected tell with `b.fighterId` when present.

- [x] **Step 1:** Add `export` to the listed functions. Split `step` into `controlPlayer(p,e,input,dt)`, `controlEnemy(e,p,dt)`, `separate(p,e)` and `strike(world,a,b)` with the same statements in the same order, and split the hit test out of `impact` into `reaches(a,b,offset)`.
- [x] **Step 2:** Run `node tools/gallery/test-fight.mjs` and `node --test tools/gallery/test-expeditions.mjs tools/gallery/test-yard-stats.mjs tools/gallery/test-combat.mjs tools/gallery/test-mastery.mjs`. Expected: the fight test verifies 888 rigs, and the suites report one failure, the LFS baseline above.
- [x] **Step 3:** Prove identical behaviour by stepping the committed `encounter.mjs` and the modified one side by side. 127 matchups (every seventh opponent against a spread of players) for 1,800 frames each with scripted movement, guard, dodge, strike and all three arts. Expected: `JSON.stringify` of both worlds is equal on every frame. Result: identical on all 127 × 1,800 frames.

### Task 2: Party world and step

**Files:**
- Create: `site/fight/sim/party.mjs`

**Interfaces:**
- Consumes: Task 1 exports, `battleStats`, `hasBeastVariants`, `maxRank` from `stats.mjs`, `disciplines` from `disciplines.mjs`.
- Produces: `room` (`standard {x:8,z:5.5}`, `large {x:11,z:7.5}`, `boss {x:13,z:9}` half-extents), `tokensPerTarget = 2`, `reviveRange = 1.2`, `reviveTime = 3`, `reviveShare = .3`, `revivesPerRoom = 2`, `createParty({party, foes, size = 'standard', localId})`, `stepParty(world, inputs, dt)`, `living(world, side)`, `partyTarget(world, actor, input)`, `foeTarget(world, foe)`, `holders(world, target)`.

- [x] **Step 1:** `createParty` builds party members with the controlled-fighter stats and foes with opponent presets, gives every actor `id`, `fighterId`, `side`, `control` and the room `bounds`, and rejects duplicate or empty ids and empty sides.
- [x] **Step 2:** `stepParty` ticks standing actors, drives party members through `controlPlayer` against their target, and drives each foe at its threat target through `controlEnemy`, or circles at 35% speed when it is inside engage range and the target already has two foes winding up. It separates every standing pair, resolves each authored contact against every opponent that `reaches` covers, tags darts and sigils with their owner, resolves effects against the opposite side, runs boss rites per boss against its own target and revives downed members after three seconds beside a standing ally, at 30% health, twice per room.

### Task 3: Tests

**Files:**
- Create: `tools/gallery/test-party.mjs`
- Modify: `package.json` (`test:gallery` runs `tools/gallery/test-party.mjs`)

- [x] **Step 1:** Write the ten tests: bounds and id validation, room walls, the two-token limit with circling, threat order over distance, threat from damage, one sweep hitting two foes, revive timing and health, win and loss, a two-against-three fight reaching a result and identical worlds after 3,600 steps with the same inputs.
- [x] **Step 2:** Run `node --test tools/gallery/test-party.mjs`. Expected: 10 pass.
- [x] **Step 3:** Confirm the tests catch real faults by mutating `party.mjs` one fault at a time (no tokens, no threat lookup, single-target sweeps, instant revive, no threat from hits). Expected: the matching test fails for each. Result: each mutation failed its test.
- [x] **Step 4:** Commit to `main`.

## Deferred to later plans

- Guard taunt for the Bulwark role, soft-lock in the camera's cone and Tab cycling belong with AI companions (spec section 6) and the camera (spec section 2).
- Seeded randomness (`sim/rng.mjs`) arrives with the floor generator (spec section 3), the first system that needs it.
- Resetting revive counts per room arrives with the run loop (spec section 3).
