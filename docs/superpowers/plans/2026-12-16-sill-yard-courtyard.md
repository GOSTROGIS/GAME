# Sill Yard Courtyard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the Sill Yard hub into a room the Warden walks through, with a stash chest, a rest brazier, the Gear and Stats · Growth panels, a duel ring and a gate to the March map.

**Architecture:** The courtyard is one fixed room built with the same machinery as a dungeon room: `room` sizes from `sim/party.mjs`, the region look from `world/presets.mjs` and `world/atmosphere.mjs`, the follow camera from `world/camera.mjs`, the quality governor from `world/quality.mjs` and props in the style of `dungeon/props.mjs`. Stations are points in the room. Walking up to one and pressing interact (E, A on a pad) opens the existing panel for it. No new simulation rules are needed: the stash reuses `sim/pack.mjs` and `save.mjs`, Gear reuses `createWardrobe` from `gear-ui.mjs`, growth reuses `createGrowth` from `growth.mjs`, and the duel ring hands over to the existing yard fight.

**Tech Stack:** three.js 0.160.0 (vendored in `site/fight/vendor/three`), the platform layer in `site/fight/platform/` (`boot.mjs`, `storage.mjs`, `shell.mjs`, `input.mjs`), node:test for unit tests, puppeteer-core with SwiftShader for page tests.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md` (the Sill Yard becomes the hub). Platform rules: `docs/platform/READINESS.md`.

## Global Constraints

- Saves go through `gameStorage()` or the boot `storage` store only. No module touches `localStorage` directly.
- Input goes through `site/fight/platform/input.mjs`: keyboard, mouse, touch and a standard gamepad all reach every station. Hints carry `data-action` so `paintGlyphs` swaps them for pad buttons.
- Text uses the `--read-*` tokens from `design-system/tokens/screen.css`. Nothing under 12 px at 1280 x 800. Panels sit inside `--safe-x` and `--safe-y`.
- Fonts and three.js load only from the repository. No CDN.
- The simulation stays deterministic: no `Math.random` under `site/fight/sim/`.
- Rosters are never hand-kept. Duel opponents come from `fighters` in `encounter.mjs`, so characters Codex adds appear without edits here.
- Art direction: no PS1 or PS2 look, no hard 90 degree edges, blended and weathered surfaces, strong contrast, no floating parts, no opaque haze.
- Commit messages and docs contain no semicolons and no em dashes. Commit straight to main.

---

## File Structure

| File | Responsibility |
|---|---|
| `site/fight/sim/courtyard.mjs` (new) | Pure data and rules: the courtyard's size, each station's id, position, reach and action, and `stationAt(x,z)` returning the station in reach. No three.js, so it is unit tested in node. |
| `site/fight/courtyard/props.mjs` (new) | Meshes for the stash chest, the duel ring, the map gate and the two panel lecterns. The brazier comes from `dungeon/props.mjs`. |
| `site/fight/courtyard/index.html` (new) | The page: canvas, HUD, station prompt, import map pointing at `../vendor/three`, token sheets linked from `../../design-system/tokens/`. |
| `site/fight/courtyard/courtyard.js` (new) | The page script: builds the room, walks the Warden, shows the prompt for the station in reach, opens panels, saves through the boot store. |
| `site/fight/courtyard/courtyard.css` (new) | Layout using screen tokens only. |
| `site/fight/dungeon/stash.mjs` (new, moved out of `provisions.mjs`) | The pack and stash grid as a reusable panel, so the dungeon's provisions screen and the courtyard chest share one implementation. |
| `tools/gallery/test-courtyard.mjs` (new) | Unit tests for `sim/courtyard.mjs`. |
| `tools/gallery/courtyard-page.mjs` (new) | Headless page test and screenshots. |
| `tools/gallery/fight.mjs` | Also copies `courtyard/` into the build. |
| `site/fight/hub/map.js` | Esc and the "Sill Yard" hint return to `../courtyard/` instead of `../`. |
| `site/fight/index.html` | The header gains a "Courtyard" link. The yard page stays the duel screen. |

## Stations

| Station | Prop | Interact opens | Reuses |
|---|---|---|---|
| Stash | Iron-bound chest by the north wall | Pack and stash grid | `sim/pack.mjs` (`packSize` 12, `stashSize` 120), `save.mjs` (`bank`, `move`), the grid from `provisions.mjs` |
| Rest | Brazier | Rest: refills health and stamina, saves | `brazier()` from `dungeon/props.mjs`, `rest` semantics from `sim/run.mjs` |
| Gear | Armour stand | The wardrobe panel | `createWardrobe` from `gear-ui.mjs` |
| Stats · Growth | Lectern with the ledger | The growth panel | `createGrowth` from `growth.mjs`, `readGrowth` from `growth-store.mjs` |
| Duels | Chalk ring in the yard floor | Opponent picker, then the duel | The yard page `../` with `?opponent=` and `?from=courtyard` |
| Map gate | Arch in the south wall | The March map | `../hub/?at=Hearthmere&fighter=` |

---

### Task 0: Title screen

**Files:**
- Create: `site/fight/title/index.html`, `title.js`, `title.css`
- Modify: `site/fight/hub/map.js`, `site/fight/index.html` (the header's first link is the title screen)
- Test: `tools/gallery/title-page.mjs`

**Interfaces:**
- Consumes: `storage` and `shell` from `../platform/boot.mjs` (`shell.go(scene)`, `shell.quit()`, `shell.features`, `shell.setTextScale`), `trackDevice` and `createInput` from `../platform/input.mjs`, the token sheets in `../../design-system/tokens/`.
- Produces: the entry page. Continue and a character choice go to `../courtyard/?fighter=<id>`.

- [ ] **Step 1:** Build the page on the screen tokens: the game title in `--read-display`, a menu of buttons in `--read-button`, inside `--safe-x` and `--safe-y`, with a still of the Sill Yard behind it.
- [ ] **Step 2:** Menu items, as settled in `docs/superpowers/specs/2026-12-16-characters-and-saves-design.md`: Continue (the last save played), New character (the builder: pick a roster body from `fighters`, name it, and a new save slot is made), Load (every save slot with its character's name, body, playtime and last location), Settings (text size), Quit (only when `shell.features.quit` is true, as on the desktop build). The save slots need the save-slot layer from that spec first: one character per save, saves in IndexedDB on the web, and a slot cap per platform worked out from the largest possible save.
- [ ] **Step 3:** The menu answers keyboard, mouse, touch and gamepad. Focus starts on Continue, or on Choose character for a fresh save.
- [ ] **Step 4:** `title-page.mjs` checks a fresh save, a returning save, each menu item, pad focus, and takes screenshots at 1600 x 900, 1280 x 800 and 800 x 600.
- [ ] **Step 5:** Commit: `git commit -m "Add the title screen"`. The courtyard link stays dark until Task 3 lands, so Task 0 ships together with Task 3.

### Task 1: Courtyard data and rules

**Files:**
- Create: `site/fight/sim/courtyard.mjs`
- Test: `tools/gallery/test-courtyard.mjs`

**Interfaces:**
- Produces: `courtyard` (frozen `{size, stations:[{id, x, z, reach, action, label}]}`), `stationAt(x, z)` returning a station or `null`, `stationIds` (frozen list).

- [ ] **Step 1: Write the failing test**

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { courtyard, stationAt, stationIds } from '../../site/fight/sim/courtyard.mjs';
import { room } from '../../site/fight/sim/party.mjs';

test('the courtyard has the six stations', ()=>{
  assert.deepEqual([...stationIds].sort(), ['duel','gate','gear','growth','rest','stash']);
});
test('every station sits inside the room with clear walking space', ()=>{
  const half=room[courtyard.size];
  for(const s of courtyard.stations){
    assert.ok(Math.abs(s.x)<half.x-1&&Math.abs(s.z)<half.z-1, s.id+' is inside the walls');
  }
});
test('reach circles do not overlap, so one press opens one station', ()=>{
  const st=courtyard.stations;
  for(let i=0;i<st.length;i++)for(let j=i+1;j<st.length;j++){
    assert.ok(Math.hypot(st[i].x-st[j].x,st[i].z-st[j].z)>st[i].reach+st[j].reach, st[i].id+' and '+st[j].id);
  }
});
test('stationAt finds the station in reach and nothing at the centre', ()=>{
  for(const s of courtyard.stations)assert.equal(stationAt(s.x,s.z)?.id, s.id);
  assert.equal(stationAt(0,0), null);
});
```

- [ ] **Step 2: Run it and see it fail**

Run: `node --test tools/gallery/test-courtyard.mjs`
Expected: FAIL, cannot find `site/fight/sim/courtyard.mjs`.

- [ ] **Step 3: Write the module**

```js
// The Sill Yard courtyard: one fixed room and the stations in it. Pure data,
// so the rules are tested without a renderer.
import { room } from './party.mjs';

const size='large';
const half=room[size];
const station=(id,fx,fz,action,label)=>Object.freeze({id,x:fx*half.x,z:fz*half.z,reach:1.6,action,label});

export const courtyard=Object.freeze({size,stations:Object.freeze([
  station('stash', -.55,-.7,'stash','Open the stash'),
  station('rest',   .55,-.7,'rest','Rest at the brazier'),
  station('gear',  -.75, .05,'gear','Change gear'),
  station('growth', .75, .05,'growth','Stats · Growth'),
  station('duel',   0,   .2,'duel','Step into the ring'),
  station('gate',   0,   .8,'gate','Walk out to the March'),
])});
export const stationIds=Object.freeze(courtyard.stations.map(s=>s.id));
export function stationAt(x,z){
  return courtyard.stations.find(s=>Math.hypot(x-s.x,z-s.z)<=s.reach)??null;
}
```

Check before committing that `room.large` exists in `sim/party.mjs`. If the large room is too small for six reach circles with walking space, use the largest size that party.mjs defines and adjust the fractions until the test passes.

- [ ] **Step 4: Run it and see it pass**

Run: `node --test tools/gallery/test-courtyard.mjs`
Expected: 4 pass.

- [ ] **Step 5: Add it to `test:gallery` in `package.json` and commit**

```bash
git add site/fight/sim/courtyard.mjs tools/gallery/test-courtyard.mjs package.json
git commit -m "Add the Sill Yard courtyard stations as tested data"
```

### Task 2: One stash panel for the dungeon and the courtyard

**Files:**
- Create: `site/fight/dungeon/stash.mjs`
- Modify: `site/fight/dungeon/provisions.mjs` (use it), `site/fight/dungeon/dungeon.css` (move the grid styles to the panel)

**Interfaces:**
- Consumes: `packSize`, `stashSize`, `stow` from `sim/pack.mjs`, `move` from `save.mjs`.
- Produces: `openStash({save, store, title, note, onDone})`, the same dialog the provisions screen shows, with the Escape handling already fixed in `provisions.mjs` (`oncancel` prevents default, closes, calls `onDone`).

- [ ] **Step 1:** Move the grid building out of `openProvisions` into `openStash` with no behaviour change. `openProvisions` calls `openStash`.
- [ ] **Step 2:** Run `node tools/gallery/dungeon-page.mjs test`. Expected: the existing "provisions checked" line still prints.
- [ ] **Step 3:** Give the grid gamepad focus. Arrow keys and the d-pad move a focus cell across pack and stash, A moves the item, B closes. Keep focus on the same cell across redraws.
- [ ] **Step 4:** Raise the grid's text to `--read-label` and `--read-count`. Slots use `--read-slot`. Nothing under 12 px at 1280 x 800.
- [ ] **Step 5:** Run both page tests, then commit: `git commit -m "Share the stash grid between the dungeon and the courtyard and give it pad focus"`.

### Task 3: The courtyard page, walking and stations

**Files:**
- Create: `site/fight/courtyard/index.html`, `courtyard.js`, `courtyard.css`, `props.mjs`
- Test: `tools/gallery/courtyard-page.mjs`

**Interfaces:**
- Consumes: `courtyard`, `stationAt` (Task 1), `openStash` (Task 2), `storage` and `shell` from `../platform/boot.mjs`, `createPlayPad` and `trackDevice` from `../platform/input.mjs`, `createAtmosphere`, `createFollowCamera`, `createGovernor`, `presetFor('Hearthmere')`, `brazier` from `../dungeon/props.mjs`, the Warden view code from `dungeon.js` (`view`, `pose`, `release`, the rig cache).

- [ ] **Step 1:** Move the rig loading and posing in `dungeon.js` (`cached`, `copyOf`, `rigBytes`, `rig`, `view`, `viewOrStandIn`, `release`, `pose`) into `site/fight/world/rigs.mjs` and import it in both pages. This is also step 3 of READINESS.md (`assets.mjs`): give the cache a byte budget with least-recently-used eviction while moving it. Run `dungeon-page.mjs test` and check the geometry and texture counts are unchanged.
- [ ] **Step 2:** Build the room. Floor, walls and light from the Hearthmere preset at the large room size, with no doors except the gate arch. Place the props at the station points.
- [ ] **Step 3:** Walk the Warden with the same `explore` clamp and speed as the dungeon, keyboard and pad.
- [ ] **Step 4:** Each frame, `stationAt(explorer.x, explorer.z)` drives a prompt at the foot of the screen: `<kbd data-action="interact">E</kbd>` and the station label. Interact opens the station's panel.
- [ ] **Step 5:** Rest saves through `storage.flush()` and shows a toast. The gate goes to `../hub/?at=Hearthmere&fighter=<wearer>`. The duel ring opens an opponent picker built from `fighters`, then goes to `../?opponent=<id>&from=courtyard`.
- [ ] **Step 6:** Write `courtyard-page.mjs`: load the page, walk to each station by setting the explorer position through `window.courtyard`, check the prompt names it, open and close each panel, check the gate URL, and save screenshots at 1600 x 900, 1280 x 800 and 800 x 600.
- [ ] **Step 7:** Commit: `git commit -m "Add the walkable Sill Yard courtyard"`.

### Task 4: Wire the hub around it

**Files:**
- Modify: `site/fight/hub/map.js`, `site/fight/index.html`, `site/fight/fight.js`, `tools/gallery/fight.mjs`

- [ ] **Step 1:** Esc on the map and its "Sill Yard" hint lead to `../courtyard/`.
- [ ] **Step 2:** The yard page reads `from=courtyard` and, after a duel, its done button says "Back to the courtyard" and returns there.
- [ ] **Step 3:** `fight.mjs` copies `courtyard/` and `world/rigs.mjs` into the build.
- [ ] **Step 4:** Run `npm run test:gallery`, `map-page.mjs test`, `dungeon-page.mjs test` and `courtyard-page.mjs test`.
- [ ] **Step 5:** Commit, then publish `fight/courtyard/`, `fight/world/rigs.mjs`, the moved dungeon files and the hub by pushing to main, which publishes the site. Check the live pages and send screenshots.

## Decided by Gabriel (16 December 2026)

- **One stash per character.** Built in `save.mjs` as save version 2: `stashes` holds one stash per character id, `stashOf(save, fighterId)` opens it, and the stash chest in Task 3 calls `openStash` with the walking character's stash. A version 1 save's shared stash goes whole to the first character that opens a stash.
- **Stash quantities run to the safe maximum.** A stash stack holds up to `stashStack` (2,147,483,587), the largest count that a whole pack can top up without passing a C# int (2,147,483,647) in the Unity port. Every item a character can own stacks, so a stash never needs more slots than its character has kinds of item, and the 120 slots stay a grid, not a limit a player reaches. The tests build the largest possible save (every character with fittings holding every item at the cap) and check it against `saveBudget`, one million characters, which is about 40% of the 5 MiB localStorage shared by gostrogis.github.io and far under the 16 MB an Xbox save update allows. When Codex adds characters, that test fails before a save could grow past it.
- **One tool belt per character.** Built as save version 3: `belts` holds one belt per character, `beltOf(save, fighterId)` opens it, and the starting kit's lantern goes on that character's belt. A version 2 save's shared belt goes whole to the first character that opens a belt. The save now refuses any field it does not know, so a write to a renamed field fails loudly.
- **Title screen first, then the courtyard.** The game opens on a title screen, and starting play loads the courtyard. Task 0 below builds the title screen.
- **The party stands in the hub.** Task 3 adds the party: the AI companion follows the Warden through the courtyard, and other players appear there when co-op lands.
- **Unity** is installed on Gabriel's computer (editor 6000.6.8f1 with Unity Hub) and is the route for the console port.

## Characters and saves

Settled on 16 December 2026 and written up in `docs/superpowers/specs/2026-12-16-characters-and-saves-design.md`: the game is not a roguelike or roguelite, the player builds a character from a roster body and develops it over time, one character per save with as many saves as the platform holds safely, and every named character is playable, recruitable, met as a hostile and kept as a duel opponent.
