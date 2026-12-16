# Hub and Node Map Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build step 5 of the Sill Yard dungeons spec, a node map of the 22 regions that opens as nodes are cleared, saved per fighter, reachable from the Sill Yard and driven by keyboard, touch and controller.

**Architecture:** A build tool turns the overworld's canon data into `site/fight/data/map.json` and a painted relief. Unlock rules live in a pure module, `site/fight/sim/map.mjs`, and their state lives in the existing dungeon save under `map`. The map page reads input through `site/fight/platform/input.mjs`, one layer for keyboard, gamepad and pointer, so a Steam or Xbox shell later swaps the backend, not the pages. The dungeon page reports a cleared node back to the save and returns to the map.

**Tech Stack:** Python 3 with OpenCV and NumPy for the build tool, plain ES modules and Canvas 2D for the map page, `node:test` for the rules, headless Chromium for the page checks.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md`, section 5.

## Global Constraints

- Commit messages and docs contain no semicolons and no em dashes.
- Commit straight to main. Publish only the routes touched to HOLLOW-MARCH-WEB.
- `Math.random` is forbidden in `site/fight/sim/`.
- No hand-kept rosters. Region, settlement and route lists come from the overworld data.
- A fresh save opens only Hearthmere. Clearing a node opens exactly its neighbours.
- The map and hub work with keyboard, touch and controller.

---

### Task 1: Map data from the overworld

**Files:**
- Create: `tools/map/build-map.py`
- Create: `site/fight/data/map.json` (built)
- Create: `site/fight/hub/relief.webp` (built)

**Interfaces:**
- Produces: `map.json` with `{schema:1, size:[W,H], start:'Hearthmere', nodes:[{id, x, y, tier, settlements, routes, mouths?:[{name, mouth, band}]}], paths:[[a,b]]}`. `x` and `y` are fractions of `size`.

- [x] Node position is the mean of the region's settlements, drawn through a logarithmic fisheye centred on Hearthmere (`K = 0.9`), then relaxed so no two nodes sit closer than 104 px.
- [x] Paths are settlement routes that cross regions, plus the approach each mouth in `dungeons.json` names after "from" when it leaves the mouth's region. A mouth belongs to the region of its settlement. An unknown name stops the build.
- [x] The build stops if any region is unreachable from Hearthmere.
- [x] The relief is the overworld heightmap warped through the same fisheye, hillshaded from the north west in the withered palette.
- [x] Run: `python3 tools/map/build-map.py ../gostrogis/hollow-march-overworld`. Expected: `map: 22 nodes, 32 paths, relief 1920 x 1280`.

### Task 2: Unlock rules

**Files:**
- Create: `site/fight/sim/map.mjs`
- Modify: `site/fight/save.mjs` (`emptySave`, `checkSave`, `progressFor`)
- Test: `tools/gallery/test-map.mjs`

**Interfaces:**
- Produces: `neighboursOf(map, id) -> string[]`, `openNodes(map, progress) -> Set<string>`, `clearNode(map, progress, id) -> string[]` (newly opened ids, throws on a locked node), `openRoutes(map, progress, id) -> string[]`, `finishRoute(map, progress, routeId)`.
- Produces: `progressFor(save, fighterId) -> {cleared:string[], routes:string[]}`, created on first use.

- [ ] Tests: a fresh progress opens only the start. Clearing Hearthmere opens exactly its neighbours. Clearing a locked node throws. Clearing twice opens nothing new. A region's first story route opens with the node, the second only after the first is finished (the secret exit). `checkSave` accepts a save without `map` and rejects a malformed one.
- [ ] Implement, run `node --test tools/gallery/test-map.mjs`, add the file to `test:gallery`, commit.

### Task 3: Input layer

**Files:**
- Create: `site/fight/platform/input.mjs`

**Interfaces:**
- Produces: `createInput({target, keys}) -> {poll() -> {move:{x,y}, pressed:Set<action>, device}, dispose()}` with actions `confirm`, `back`, `menu`, `left`, `right`, `up`, `down`. Keyboard, standard-mapping gamepads and pointer taps feed the same actions. `device` names the last device used, so prompts can show the right glyphs.

- [ ] Keyboard: arrows and WASD move, Enter and Space confirm, Escape and Backspace go back, Tab opens the menu.
- [ ] Gamepad: left stick and d-pad move with a 0.35 dead zone and edge-triggered steps, A confirms, B goes back, Start opens the menu.
- [ ] Pointer: the page calls `tap(action)` from its own hit testing.

### Task 4: Map page

**Files:**
- Create: `site/fight/hub/index.html`, `site/fight/hub/map.js`, `site/fight/hub/map-view.mjs`, `site/fight/hub/hub.css`

- [ ] Draws the relief, paths dotted and dim until both ends are open, nodes marked by tier and state (locked, open, cleared), and the walker standing on the selected node.
- [ ] Direction input walks to the open neighbour nearest that direction. Confirm opens the node panel: region, tier, settlements, mouth, "Enter" at the node's tier and the open story routes. Back closes the panel, then leaves for the Sill Yard.
- [ ] Taps select and confirm nodes directly. The panel buttons are real buttons for touch and focus.
- [ ] `?fighter=` picks whose progress is shown, default `bell-warden`.

### Task 5: Dungeon return and the Sill Yard gate

**Files:**
- Modify: `site/fight/dungeon/dungeon.js`, `site/fight/index.html`, `site/fight/fight.js`

- [ ] Finishing a region floor at or above the node's tier clears the node. Finishing a story route's last floor finishes the route. The floor-cleared panel offers "Back to the map".
- [ ] The Sill Yard gets a "March map" gate.

### Task 6: Checks and publish

- [ ] Page test: a fresh save shows only Hearthmere open. Clearing it through the save opens its neighbours on reload. Keyboard steps the walker and opens the panel.
- [ ] Screenshots of the map fresh and after two clears.
- [ ] Publish `fight/hub`, `fight/data/map.json`, `fight/sim/map.mjs`, `fight/platform`, and the touched dungeon and yard files to HOLLOW-MARCH-WEB.

### Later in step 5: walkable courtyard

The courtyard that holds the stash, rest point, Gear, Stats · Growth, free duels and the map gate reuses the dungeon room machinery (region world, follow camera, explorer). It gets its own plan once the map is live, folding in the platform layer the readiness audit proposes.
