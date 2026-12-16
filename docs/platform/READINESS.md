# Platform readiness: Steam and Xbox

Audit of the Sill Yard (`site/fight/`), the dungeon (`site/fight/dungeon/`), the shared world and simulation code, and the published mirror (`hollow-march-web/fight/`), measured against two targets:

- **Steam**: a desktop wrapper around the existing web build, Steam Deck Verified.
- **Xbox**: ID@Xbox, controller only, 10-foot UI, certification.

No code was changed. Line numbers refer to `main` at commit `500c0b5` (repo) and `66da288` (mirror).

Platform facts used here come from Valve's Steamworks compatibility review page (partner.steamgames.com/doc/steamdeck/compat), Microsoft Learn's UWP on Xbox resource page, and Construct's public write-up of shipping HTML5 on Xbox. Xbox certification requirements (XRs) are under NDA. Anything below that names an Xbox requirement is a planning assumption to confirm against the XR list once the studio is in ID@Xbox.

## Summary: top 10 blockers, ranked

| # | Blocker | Platform | Why it blocks |
|---|---|---|---|
| 1 | **No supported Xbox runtime for a web game is confirmed.** Microsoft's GDK (Win32) is the supported model for ID@Xbox, and WebView2 on Xbox is only available to UWP apps. Microsoft Learn also says UWP games are no longer accepted in the Xbox Store and points to ID@Xbox. | Xbox | Every other Xbox item depends on this. It must be settled with ID@Xbox before any Xbox engineering. Options: UWP plus WebView2 if ID@Xbox accepts it, or a native port of the renderer and shell (the `sim/` layer is portable as is). |
| 2 | **The game needs the network to run.** three.js comes from cdn.jsdelivr.net through import maps, every catalog rig (885) comes from media.githubusercontent.com, and `site.css` pulls Google Fonts. | Both | Steam Deck must play offline. A console title cannot depend on GitHub LFS or a public CDN. |
| 3 | **No controller support at all.** No Gamepad API use anywhere in `site/fight`. Every menu is a native `<select>`, `<dialog>` or mouse click. | Both | Steam Deck Verified requires the default controller configuration to reach all content. Xbox is controller only. |
| 4 | **Saves are scattered across about 12 `localStorage` key families written from 10 modules.** Only `save.mjs` and `growth-store.mjs` take an injected storage object. | Both | Steam Cloud and Xbox connected storage need one save boundary with explicit flush and conflict handling. |
| 5 | **Two separate HTML pages joined by URL query strings, plus a third generated page (journal).** Next floor reloads the page (`dungeon.js:382`). | Both | A packaged game needs one shell with in-app scene changes. Reloads also drop GPU state and re-fetch rigs. |
| 6 | **Text below Valve's 9 px floor in the dungeon, and below the 12 px recommendation across both pages.** Stash slots use 8 px (`dungeon.css:55`, `:49`). | Steam Deck, Xbox | Hard fail for Deck Verified at 9 px. Far too small for a TV at 3 m. |
| 7 | **Rig memory is unbounded.** The dungeon keeps every parsed rig forever (`dungeon.js:97`, `:137`) and Cache Storage grows without a limit. Median source rig is 9.6 MB, the largest 28.6 MB, 8.8 GB of source in all. | Xbox, Deck | UWP apps on Xbox get 1 GB in the foreground, Creators Program games 5 GB. A long dungeon session will exceed the 1 GB class. |
| 8 | **Keyboard glyphs are hard-coded in the UI** (`index.html:54`, `:72-83`, `dungeon/index.html:18`). | Both | Deck Verified forbids keyboard glyphs when a controller is the active input. |
| 9 | **The provisions dialog can trap the player.** Escape closes the native `<dialog>` without calling `onDone`, so `paused` stays true and the pre-descent pack is never synced (`provisions.mjs:48-50`, `dungeon.js:470-475`). | Both | A soft lock on the controller "back" button is a certification failure. |
| 10 | **No lifecycle or window handling for a packaged app.** No fullscreen, no quit, no suspend save hook, no WebGL context-loss handling, DPR read once, stuck keys on window blur in the dungeon. Audio is two oscillator cues with no volume control. | Both | Xbox suspend and resume and Deck sleep and resume both need these. |

## 1. Network dependencies

| File:line | What | Offline build needs |
|---|---|---|
| `dungeon/index.html:9` | Import map: `three` and `three/addons/` from `cdn.jsdelivr.net/npm/three@0.160.0` | Vendor three 0.160.0 into the package (`apps/client` already resolves it, see `tools/gallery/fight.mjs:48-52`) and bundle the dungeon the same way `fight.js` is bundled |
| `lab/index.html:20` | Same CDN import map for the atmosphere lab | Exclude the lab from the packaged build |
| mirror `fight/index.html:93` | Same CDN import map. The repo's `fight/index.html` has none because `tools/gallery/fight.mjs:50-53` bundles `fight.js` with Vite and aliases `three` to the local package | One build path for every page: Vite bundle with three aliased locally. The mirror's hand-edited unbundled copy should not be the packaging source |
| `dungeon/dungeon.js:4` | `MeshoptDecoder` from `three/addons/libs/meshopt_decoder.module.js` (contains its own WASM as a base64 string) | Ships inside the three bundle. Check the shell's CSP allows `wasm-unsafe-eval` |
| `march-opponents.mjs:307` | Every catalog fighter's `url` is `https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH/<revision>/actor-production/<model>` | Ship rigs as local files. Resolve through `assets.mjs` (below) to a package path, keep the SHA-256 check |
| `rigs/manifest.json` | 885 compressed copies, each with a pinned `media.githubusercontent.com/.../web-rigs/<hash>.glb` url | Same. The manifest becomes the packaging list. Estimated size at the manifest comment's "about half" ratio: roughly 4.4 GB for all 885. Confirm by summing real file sizes before deciding between a full install and DLC-style region packs |
| `fight.js:403-414` | `fetch(spec.url)`, SHA-256 compare, then parse | Route through `assets.rig(id)` |
| `dungeon/dungeon.js:97-136` | `cached()` with Cache Storage `hollow-march-rigs-v1`, `copyOf()`, `rigBytes()`, `fetch('../rigs/manifest.json')`, `fetch('../assets/<id>.glb')` | Route through `assets.rig(id)`. Cache Storage is not needed for packaged files |
| `gear-view.mjs:37` | `GLTFLoader().loadAsync('assets/'+file)` for gear glbs | Already local. Route through `assets.url()` so paths do not depend on the page's URL |
| `fight.js:260` | `TextureLoader().loadAsync('assets/sill-yard.webp')` | Same |
| `fight.js:458-463` | Saint witnesses from `assets/<name>.glb` (copied from `site/infirmary/saints` at publish, `tools/gallery/fight.mjs:45-47`) | Same |
| `site.css:1` | `@import url('https://fonts.googleapis.com/css2?family=Cinzel...&family=Inter...')`. Loaded by the dungeon page (`dungeon/index.html:7`) | Bundle Cinzel and Inter as WOFF2 under `site/fight/fonts/` with `@font-face`. Both are OFL licensed, include the licence files |
| `dungeon.css:7`, `:19`, `:42` | `"IM Fell English"` is named but never loaded, so it always falls back to Georgia | Bundle it (OFL) or drop it |
| `fight.css:1`, `growth.css`, `journal.css` | Georgia and `system-ui` | Georgia is not present on SteamOS or Xbox. Bundle a serif and a UI face so every platform renders the same metrics |
| `marchOpponents` JSON imports, mirror `march-opponents.mjs:2-6`, `stats.mjs:3-4` | `import ... with {type:'json'}` from `../models/` and local copies | Fine in Electron's Chromium. Bundle them in the Vite build so a UWP WebView2 or a native port does not depend on JSON modules |
| `fight.js:533`, `fight.js:659` | Error copy "Check your connection", "Reload" with `location.reload()` | Replace with a packaged-file integrity message and an in-app retry |

## 2. Storage

### Every key in use

| Key family | Written by (file:line) | Read by (file:line) |
|---|---|---|
| `hollow-march:yard-player:v1` (last fighter) | `fight.js:194` | `fight.js:38`, `journal.js:6` |
| `hollow-march:yard-growth:v1` (Warden wallet) and `...:<id>` | `growth.mjs:121` (via `write`), `growth-store.mjs:24` | `growth.mjs:117`, `growth-store.mjs:17`, `:32`, `journal.js:7-9` |
| `hollow-march:yard-growth:v1:practice:<id>` | `growth.mjs` `write(build.practiceKey)` (about line 160) | `growth.mjs` `select()` (about line 135), `growth-store.mjs:15` |
| `hollow-march:wardrobe:v1:<role>:<id>` | `gear.mjs:1598` | `gear.mjs:1594`, `save.mjs:58-66` (grandfather scan) |
| `hollow-march:armour:v1:<role>:<id>` | `armour.mjs:65` | `armour.mjs:58`, `save.mjs:67-69` |
| `hollow-march:expeditions:v1:<player>:<route>` | `expeditions.mjs:126` | `expeditions.mjs:83` |
| `hollow-march:yard-whistle:v1` (sound preference) | `whistle.mjs:107` | `whistle.mjs:18` |
| `hollow-march:dungeon:v1` (stash, pack, belt, keys, owned, kits) | `save.mjs:92` | `save.mjs:80` |
| `hollow-march:dungeon:v1:rejected` | `save.mjs:84` | none |
| `hollow-march` (probe only) | none | `dungeon.js:44` |
| Cache Storage `hollow-march-rigs-v1` | `dungeon.js:116` | `dungeon.js:105-110` |
| `sessionStorage` | not used | not used |

Direct `localStorage` globals: `fight.js:38`, `:57`, `:194`, `growth.mjs:117`, `:121`, `gear.mjs:1594`, `:1598`, `armour.mjs:58`, `:65`, `whistle.mjs:18`, `:107`, `expeditions.mjs:83`, `:126` (fallback when no storage is injected), `journal.js:5`. Injected storage: `save.mjs` (`createStore`, `grandfather`), `growth-store.mjs` (`awardVictory`, `readGrowth`), `expeditions.mjs` (optional). `sim/` has no storage, DOM, clock or `Math.random`.

### Problems for a cloud backend

- `save.mjs:53-73` `grandfather()` enumerates every key with `storage.length` and `storage.key(i)`. A file backend or connected storage container must still offer enumeration, or the migration must run once at first launch and then be retired.
- `fight.js:58` `ownedGear()` calls `dungeonSave.load()` on every wardrobe change, which parses the whole save and may write it (`save.mjs:81`). Load once, keep it in memory.
- Writes happen many times a minute (`dungeon.js:59-63` `persist()` on every pickup and drink). Steam Cloud syncs files at exit and Xbox connected storage writes are asynchronous with quotas. Writes need batching.
- Every write is synchronous and assumes success except `save.mjs`, which returns a boolean. Connected storage writes are asynchronous and can fail on quota or sync conflict.
- The same data appears under two owners: the Warden's owned gear lives in `hollow-march:dungeon:v1` while the outfit lives in `wardrobe` and `armour` keys. A cloud conflict could pair an outfit with gear the player no longer owns. `clampOwned` (`armour.mjs:47-53`) already repairs this on read, which is good, keep it.

### Proposed interface

One synchronous in-memory store, hydrated once at boot from an asynchronous backend, flushed on a timer and on suspend. Callers keep their synchronous code. The `storage`-shaped adapter means `createStore(storage)` and `growth-store.mjs` need no change.

```js
// site/fight/platform/storage.mjs

// A backend moves whole save documents. Keys are the existing
// hollow-march:* names, values are strings. Implementations: localStorage
// (web), files under app.getPath('userData')/saves (Electron, Steam Auto-Cloud),
// connected storage (Xbox), Map (tests).
export const backendShape = {
  name: 'local',                    // 'local' | 'file' | 'xbox' | 'memory'
  async readAll() {},               // Promise<Map<string, string>>
  async writeMany(entries) {},      // Promise<void>, entries: Map<string, string | null>, null removes
  quota: null                       // bytes, or null for none
}

// The store the game uses. It is Storage-shaped so save.mjs, growth-store.mjs
// and expeditions.mjs accept it unchanged.
export async function createSaveStore(backend, {flushMs = 2000} = {}) {}
// returns {
//   length, key(i), getItem(k), setItem(k, v), removeItem(k)   synchronous, in memory
//   readJSON(k), writeJSON(k, value)                            helpers with try and parse
//   flush()                                                    Promise<{ok, error}>, writes dirty keys now
//   onError(fn)                                                quota, conflict or IO failure, for a UI notice
//   dirty                                                      boolean
// }
```

Backends:

- **Steam**: one JSON file per key family in `<userData>/saves/`. Configure Steam Auto-Cloud on that folder, no Steamworks calls needed for saves. Write through a temp file and rename so a crash never leaves half a file.
- **Xbox (if the runtime question is settled)**: one connected storage container `hollow-march`, one blob per key family. Hydrate after user sign-in, flush on suspend.
- **Web**: `localStorage`, current behaviour.

### Call sites that must move to the store

`fight.js:38`, `:57`, `:194`, `growth.mjs:116-123` (its private `read` and `write`), `gear.mjs:1593-1600` (`readGear`, `saveGear`), `armour.mjs:56-66` (`readOutfit`, `saveOutfit`), `whistle.mjs:18`, `:107`, `expeditions.mjs:73` (pass the store in, remove the `globalThis.localStorage` fallback at `:83`, `:126`), `journal.js:5`, `dungeon.js:40-45` (the `memoryStorage` stand-in becomes the `memory` backend), `dungeon.js:105-116` (Cache Storage goes away in packaged builds, see section 6).

## 3. Input

### Every handler

| File:line | Event | Inputs | Proposed action |
|---|---|---|---|
| `fight.js:225` | keydown table `actions` | Space, ShiftLeft, ShiftRight, Q, E, R | `attack`, `dodge`, `melee` (heavy), `ranged`, `magic` |
| `fight.js:226` | keydown table `inputs` (held) | F, WASD, arrows | `guard` (hold), `move` (axis) |
| `fight.js:227-234` | `window` keydown | P toggles pause, ignores keys while a dialog is open or a select has focus | `menu` (pause) |
| `fight.js:235` | `window` keyup, `window` blur stops the fight | | blur maps to `pause` |
| `fight.js:236` | `visibilitychange` stops the fight | | lifecycle |
| `fight.js:237-242` | `pointerdown`, `pointerup`, `pointercancel`, `lostpointercapture`, `click` on touch pad and art buttons | | same actions, touch only |
| `fight.js:70-77` | `click` on `#routes` buttons | | `tabPrev` and `tabNext` (LB and RB) to cycle routes |
| `fight.js:213` | `change` on six `<select>`s (player, player region, player tier, opponent, region, tier) | | focus navigation plus a custom picker |
| `fight.js:224` | `click` on start, reset, pause | | `confirm`, `menu` |
| `growth.mjs:252` | `click` opens the growth sheet | | menu entry |
| `growth.mjs:268`, `:271`, `:277` | `change`, `input` (range sliders, number fields), `click` (+ and − rank buttons, mode buttons) | | left and right on a focused row adjusts the value |
| `gear-ui.mjs:118`, `:124`, `:131-142` | open, `change` on wearer and slot selects, turn buttons, Restore, Equip | | right stick or LT and RT turns the preview, `confirm` equips |
| `whistle.mjs:105` | `click` sound toggle | | settings |
| `dungeon.js:313-319` | `window` keydown. E interact, 1 2 3 drink. No `e.repeat` check, so holding 1 drinks every tincture | | `interact`, `consume1`, `consume2`, `consume3` |
| `dungeon.js:333` | `window` keyup | | |
| `dungeon.js:334-339` | `steer()` polls WASD, arrows, J or Space, K or ShiftLeft, L | | `move`, `attack`, `dodge`, `guard` |
| `dungeon.js:525-528` | `visibilitychange` stops the loop | | lifecycle |
| `provisions.mjs:3-13`, `:38-46` | `click` on each of the 132 slot buttons (12 pack, 120 stash), Done | | grid navigation, `confirm` moves, `back` closes |
| `journal.js:35`, `:54-57` | `click` and `change` on region select, previous, next, unseen, rival | | `tabPrev`, `tabNext`, `confirm` |
| `lab/lab.js:60` | `resize` | | not shipped |

Missing everywhere: no window `blur` handler in the dungeon, so a key held while the window loses focus stays held after (`dungeon.js:312-339`). Fix in the input layer by clearing state on blur.

### Action map

| Action | Keyboard | Gamepad (standard mapping) |
|---|---|---|
| `move` | WASD, arrows | left stick, d-pad (in play) |
| `attack` | Space, J | A (Xbox) |
| `dodge` | Shift, K | B |
| `guard` | F, L (hold) | RB (hold) |
| `melee` (heavy) | Q | X |
| `ranged` | E (fight page) | Y |
| `magic` | R | LT |
| `interact` | E (dungeon) | A when nothing to strike, or a context prompt |
| `consume1` to `consume3` | 1, 2, 3 | d-pad left, up, right while in a fight (d-pad is free there if movement is on the stick) |
| `confirm` | Enter, Space on focus | A |
| `back` | Escape | B |
| `menu` | P, Escape in play | Menu (Start) |
| `tabPrev`, `tabNext` | Q and E in menus, or PageUp and PageDown | LB, RB |
| `view` (map or journal) | M | View (Back) |

Note the key clash today: E is `ranged` in the Yard and `interact` in the dungeon. The action layer resolves this per context, not per key.

### Where the Gamepad layer plugs in

- **Fight page**: `fight.js:243-244` `input()` is the single read point for the simulation. Replace it with `platform.input.frame()` which merges keyboard, pointer and gamepad into `{x, z, guard, attack, dodge, melee, ranged, magic}`. `queued` (`fight.js:23`, `:233`, `:239`) becomes the action layer's edge-triggered `pressed` set, cleared after each sim step as now (`fight.js:545`).
- **Dungeon**: `dungeon.js:334-339` `steer()` becomes `platform.input.frame()`. The keydown handler (`:313-319`) becomes `input.on('interact'|'consume1'|...)`.
- **Polling**: `navigator.getGamepads()` is read once per animation frame, at the top of `frame()` in `fight.js:540` and of `loop()` in `dungeon.js:517`, before the fixed-step loop. Steam Input presents the Deck's controls as an XInput pad to Chromium, so the standard mapping covers Deck, Xbox pads and most PC pads.
- **Glyphs**: `input.activeDevice` (`keyboard`, `gamepad`) drives a `data-input` attribute on `<body>`. Hint text in `index.html:54`, `:72-83` and `dungeon/index.html:18` becomes `<kbd data-action="attack">` elements filled from a glyph table, so keyboard glyphs never show while a pad is in use.

### UI a controller cannot operate today

| Element | File:line | Problem |
|---|---|---|
| Six native `<select>`s in the preparation sheet | `index.html:28-41` | Native popups take keyboard focus but have no gamepad path, and the popup is drawn by the OS outside the canvas on some shells |
| Route buttons | `index.html:15-17`, `fight.js:65-69` | Reachable only by Tab or mouse |
| Start, Restart, Pause | `index.html:67`, `:69`, `:84` | Focus is set on Start (`fight.js:221`) which helps, nothing activates it from a pad |
| Touch pad and art buttons | `index.html:71-81` | Pointer only. They should be hidden when a pad is active |
| Growth sheet (`#yard-growth`): mode toggles, 6 rank rows with − and +, 6 practice sliders, 3 skill sliders, 3 number inputs, reset | `growth.mjs:69-110` | Range and number inputs need left and right handling and the number fields need a text-entry path (Steam `ShowGamepadTextInput` or replace with steppers) |
| Wardrobe dialog (`#yard-gear`): wearer select, armour select, one select per slot, turn buttons, Restore, Equip | `gear-ui.mjs:20-41`, `:71-72` | All native selects. The preview turn needs an analogue binding |
| Provisions panel: 132 slot buttons plus Done | `provisions.mjs:20-26`, `:33-46` | `draw()` rebuilds the whole dialog with `innerHTML` after every move (`:35`, `:48-49`), so focus is lost after each transfer. Escape closes without `onDone` |
| Pack strip, belt, key list | `dungeon.js:217-231`, `dungeon/index.html:12` | Display only, fine, but item names are in `title` only |
| Field journal | generated by `tools/gallery/field-journal.mjs:66-76`, logic `journal.js` | Separate page, select plus buttons plus links |
| Header and footer links, Model archive | `index.html:13`, `:86-91` | Navigate away from the game |
| Error and reload buttons | `fight.js:533-534`, `:659` | `location.reload()` |

### Focus and navigation approach

- **Spatial navigation module** in `platform/input.mjs`: within the topmost open layer (open `<dialog>`, else the page's menu root), d-pad and left stick move focus to the nearest focusable element in that direction using `getBoundingClientRect()` centres, with a cone test so rows and grids behave. Elements can opt into an explicit grid with `data-nav-grid` and `data-nav-cols`, which the provisions panel and stash should use (pack 12 wide, stash 10 wide) so movement is predictable.
- **Visible focus ring**: one shared `:focus-visible` style at least 3 px, high contrast, with an outer glow, applied to every focusable element. Today rings exist only for some elements (`fight.css:1`, `gear.css:26`, `growth.css:40`). Force `:focus-visible` on gamepad navigation by calling `focus({focusVisible: true})`.
- **Replace native selects** with a small `platform/ui/picker.mjs`: a button showing the value that opens an in-page list dialog, or left and right cycling for short lists (region, tier, wearer). This also fixes text size, because native popups ignore CSS on some platforms.
- **Layers**: `back` closes the top dialog through one `closeTop()` that always calls the dialog's own close path. Wire `dialog.addEventListener('cancel', ...)` in `provisions.mjs`, `growth.mjs` and `gear-ui.mjs` so Escape and B take the same route as the Done or Close button.
- **Preserve focus across redraws**: `provisions.mjs` should update slots in place, or record the focused index and restore it after `draw()`.
- **Hold-to-repeat** for steppers (growth ranks) and **LB and RB** to switch pack and stash panes.

## 4. 10-foot UI and Steam Deck legibility (1280x800)

Valve's rule: the smallest character must be at least 9 px tall at 1280x800, and Valve recommends 12 px. Steam Deck runs at a device pixel ratio of 1, so CSS px equal screen px. Root font size is 16 px. For a TV at 3 m the usual target is far larger: plan for 24 px body text at 1080p.

### Text below 12 px

| File:line | Selector | Size | Note |
|---|---|---|---|
| `dungeon.css:49`, `:55` | `#provisions .slot .kind`, stash `.slot` | 8 px | **Below the 9 px floor** |
| `dungeon.css:27` | `#pack .slot`, `#provisions .slot` | 9 px | At the floor, glyph height is below it |
| `dungeon.css:13`, `:21`, `:30`, `:32`, `:38`, `:41` | `#keys span`, `#help`, `#pack .slot b`, `#belt`, `#provisions .kicker`, `h3 small` | 10 px | |
| `dungeon.css:9`, `:44` | `#room`, `.found li` | 11 px | |
| `fight.css:1` | `small` (HP values, phase, defence) | .65rem, 10.4 px | HUD numbers players read mid-fight |
| `fight.css:1` | `.kicker` | .66rem, 10.6 px | |
| `fight.css:59` | `#phase`, `#defense` | .68rem, 10.9 px | |
| `fight.css:64`, `:75`, `:79` | `.arts small` | .62rem, then .55rem and .5rem on narrow or coarse screens (9.9, 8.8, 8 px) | Coarse rule can apply on Deck because it has a touchscreen |
| `fight.css:65` | `.arts kbd` | .74rem, 11.8 px | Also keyboard glyph |
| `fight.css:17`, `:118` | `.title .kicker`, `#land` | .6rem, .57rem | Narrow layout |
| `gear.css:47`, `gear.css:40` | `#armour-description`, stats on narrow | .77rem, 12.3 px | Marginal |

### Small hit targets

`fight.css:81-82` touch pad buttons shrink to 36 px. `fight.css:104` route step dots 1.7em. Hit size matters little for a controller once spatial focus exists, but the touch layout should not be the Deck layout.

### Hover-only affordances

- Art costs and descriptions are only in `title` (`index.html:75-77`).
- Item effects in the provisions panel are only in `title` (`provisions.mjs:10`) and pack strip names likewise (`dungeon.js:223`).
- Floor names on route steps only in `title` and `aria-label` (`fight.js:96`).
- Selected variant names on menus only in `title` (`fight.js:130`).
- Hover borders (`dungeon.css:48`, `fight.css:89`, `journal.css:13`) are the only selection cue in the stash.
- Fix: a details panel bound to the focused element (`focusin`) that shows name, effect and cost. Hover keeps working on desktop.

### Absolute pixel layouts and safe area

- The dungeon HUD is fixed px from each edge: `dungeon.css:5`, `:8`, `:18`, `:21`, `:25` (22 to 24 px insets), `#pack` is a fixed 12 x 54 px grid (`:26`), `#map` is 220 px (`:18`) drawn from a 440 px canvas (`dungeon/index.html:10`).
- The fight page is a scrolling document, width `min(1160px, 94%)` (`fight.css:1`), stage height `clamp(340px, 61vh, 680px)`. At 1280x800 the arena is about 490 px tall under the header, routes and selects, and the controls row sits below the fold.
- No `env(safe-area-inset-*)` and no TV-safe margin anywhere. Microsoft's Xbox and TV design guidance keeps UI inside a title-safe region (it has used 48 px left and right, 27 px top and bottom at 1080p). Confirm against the XRs.
- Fix: a game layout mode for the packaged build. The canvas fills the window, every HUD and menu element is positioned in a `--safe` inset container, sizes use a `--ui-scale` custom property set by the shell from window height (`ui-scale = clamp(1, innerHeight / 800, 2.25)`) and a user text-size option.

## 5. Window and lifecycle

| Area | Today (file:line) | Needed |
|---|---|---|
| Fullscreen | None. The fight page is a scrolling document | Shell opens fullscreen on Deck and Xbox, windowed or borderless toggle on desktop with Alt+Enter and an option entry |
| Resize | Fight: `ResizeObserver` on `#stage` (`fight.js:489`). Dungeon: `window` resize (`dungeon.js:87-90`, `:477`). Gear preview resizes on draw (`gear-view.mjs:126-127`) | Keep. Add a single shell `resize` event that also updates `--ui-scale` |
| devicePixelRatio | Fight reads it once at boot (`fight.js:247`, cap 1.65). Dungeon sets it only when the tier changes (`atmosphere.mjs:70`). Gear preview reads it once (`gear-view.mjs:115`) | Listen to `matchMedia('(resolution: Ndppx)')` changes, re-apply pixel ratio and post sizes. Matters when a desktop window moves between monitors |
| Pause on focus loss | Fight: `window` blur and `visibilitychange` call `stop()` (`fight.js:235-236`). Dungeon: `visibilitychange` cancels the loop (`dungeon.js:525-528`) but nothing pauses the fight or clears keys on blur | One `shell.onSuspend` and `shell.onBlur` used by both scenes: pause, clear input, stop audio |
| Suspend and resume | Saves are written as things happen, nothing is flushed on hide | `onSuspend`: pause, `storage.flush()`, `audio.suspend()`. `onResume`: re-check gamepads and signed-in user (Xbox), resume paused, never auto-unpause |
| Quit | No quit control anywhere. Next floor reloads the page (`dungeon.js:382`) | Desktop: Quit to desktop in the pause menu, which flushes saves then calls `shell.quit()`. Xbox: confirm with the XRs whether an in-game exit is allowed, the console normally owns exiting |
| WebGL context loss | Not handled (no `webglcontextlost` listener in `fight.js`, `dungeon.js`, `gear-view.mjs`) | Listen, pause, show a message, rebuild on restore. Sleep and resume on Deck can trigger this |
| GL contexts | The fight page creates two WebGL contexts, the arena (`fight.js:246`) and the wardrobe preview (`gear-view.mjs:114`), each with its own PMREM environment | One renderer, the preview drawn to a render target or a scissored viewport |
| Audio | Only `whistle.mjs`: oscillator warning cues for two opponents, created on a user gesture (`whistle.mjs:53-65`), preference in storage. No music, no effects, no dungeon audio, no master volume | `platform/audio.mjs` owning one `AudioContext` with master, music, effects and cue buses, suspended on `onSuspend`. Electron: set `autoplayPolicy: 'no-user-gesture-required'`. Accessibility: the cue toggle should become a general "audio cues" option |
| Loading and errors | `boot()` failure says "needs WebGL and both model downloads" (`fight.js:659`). Rig failure falls back to a stand-in in the dungeon (`dungeon.js:145-155`), good | Packaged builds should treat a missing or bad rig as a corrupted install and say so |

## 6. Performance and memory

### Quality governor

`world/quality.mjs` defines `ultra`, `high`, `medium`, `low` with particle counts, shadow map size, shafts, reflections, bloom, SMAA, pixel ratio and post scale. It probes for 4 s from `high`, then steps on a 10 s median with 2 s hysteresis against 18.5 ms and 12 ms (60 fps targets). It drives only the dungeon (`dungeon.js:80`, `:521`). The fight page has fixed settings: PCF soft shadows at 1024, DPR up to 1.65, antialias on (`fight.js:246-247`, `:254`).

- Add a `platform` preset: Deck starts locked at `medium` or `low` with a 33.3 ms target (Valve's bar is 30 fps at 800p), Xbox starts at a fixed tier chosen per console, desktop keeps the governor.
- Let the governor take a target frame time so a 30 fps target does not drop tiers forever.
- Apply the governor's tier to the fight page too.

### Memory

| File:line | What | Risk | Fix |
|---|---|---|---|
| `dungeon.js:97`, `:137-144`, `:201-206` | `rigs` Map holds every parsed rig for the life of the page, and `prefetch()` adds the next rooms' rigs | Grows with every distinct foe. Median source rig 9.6 MB, largest 28.6 MB, and parsed geometry, skins and textures on the GPU are larger than the file | LRU with a byte budget per platform, evicting rigs not used in the current or adjacent rooms, disposing geometry, materials and textures |
| `dungeon.js:105-116` | Cache Storage, no size limit | Unbounded disk use on the web. Not needed in a package | Disable in packaged builds |
| `atmosphere.mjs:34` | Weather is built with `tiers.ultra.particles` (60,000) capacity whatever the tier | Instance buffers sized for ultra on low-end hardware | Allocate for the active tier, rebuild on tier change |
| `post.mjs:45-46`, `:72-73` | Half-float composer targets with 4x MSAA at full resolution | At 4K output each target is hundreds of MB | Cap render resolution per platform and use `postScale` |
| `water.mjs:96` | 1024 square half-float reflection with 4x MSAA at ultra | | Platform tier caps |
| `quality.mjs:176` | 4096 shadow map at ultra | 64 MB depth | Cap at 2048 on consoles |
| `fight.js:246`, `gear-view.mjs:114` | Two WebGL contexts on one page | Two sets of shaders and environment maps | One renderer |
| `legacy-opponents.mjs` (3,802 lines), catalog JSON | Parsed at startup for all 885 opponents | Startup time and heap | Split opponent data per region, load lazily |

Budget context: Microsoft documents 1 GB foreground memory for UWP apps on Xbox and 5 GB for Creators Program games. An app-class WebView2 build would have to fit the whole browser engine, three.js, the rigs on screen and render targets in 1 GB.

### Per-frame allocation and DOM work

| File:line | What |
|---|---|
| `fight.js:243-244` | `input()` builds a `Set`, two arrays and a spread object every sim step |
| `fight.js:649-656` | Twelve `dataset` writes per frame, used only by browser tests. Gate behind a test flag |
| `fight.js:164-181` | `hud()` writes progress values and toggles classes every frame (some are guarded, `stamina`, `focus` and `max` are not) |
| `dungeon.js:454-456` | `points=[]` and `fight.actors.find()` for each view every frame |
| `dungeon.js:467`, `:208-215` | `hud()` every frame during fights: `replaceChildren` on the key list, a full `drawMinimap` redraw of a 440 px canvas, a style write. Redraw only on change |
| `dungeon.js:334-339` | `steer()` returns a new object every sim step |
| `water.mjs:108-126` | `reflect()` allocates about eight `Vector3`, `Matrix4` and `Vector4` objects per frame |
| `shafts.mjs:111` | `getDrawingBufferSize(new T.Vector2())` per frame |

None of these is large alone. Together on Deck they add GC pauses that the governor reads as render cost.

## 7. Web-only assumptions

| File:line | What | Single-app replacement |
|---|---|---|
| `fight.js:27-50` | `location.search` sets player, opponent, region, tier, training, dungeon route | Scene parameters passed by `shell.go('yard', {player, opponent, route})` |
| `fight.js:199-208` | `history.replaceState` writes the selection back to the URL | Store last selection in the save store (as `yard-player` already does) |
| `fight.js:112-117`, `journal.js:4-7`, `:17-22`, `:50-52` | Field journal is a separate page joined by `?player=&place=&dungeon=` | Journal becomes an in-app screen, `shell.go('journal', {...})` |
| `dungeon.js:27-36` | Dungeon built from `?seed=&region=&tier=` or `?route=&floor=`, plus `quality`, `shot`, `provision` | `shell.go('dungeon', {seed, region, tier})`. Keep the query parsing for the web and the test harness only |
| `dungeon.js:382` | Next floor is `location.search = ...seed+1`, a full page reload | `shell.go('dungeon', {...seed+1})` reusing renderer and rig cache |
| `fight.js:659` | Error recovery by `location.reload()` | In-app retry |
| `index.html:13` | Header: home link `../`, Field journal, **Model archive** with an external-link arrow | Remove from the game build. The archive can be an optional in-game gallery later |
| `index.html:86-91`, `fight.js:138-146` | Footer profile links to `../characters/`, `../bestiary/`, `../factions/` (mirror: `../models/?entry=`) | Remove, or an in-game codex screen |
| mirror `fight/index.html:13`, `fight.js:113` | Journal link points to `../overworld/` | Same shell routing |
| `dungeon/` | Not linked from the fight page at all, reachable only by URL | A main menu with Yard, Dungeon, Journal, Options |
| Publishing | `tools/gallery/fight.mjs` bundles only `fight.js`. The dungeon and the mirror's fight page run unbundled with CDN import maps. The mirror's `fight/` files are hand-edited copies with different imports and links (mirror README) | One Vite multi-entry build for the packaged app, with web-only links behind a `platform.web` flag so the mirror and the package come from the same source |

No `window.open`, `target="_blank"` or fullscreen calls exist in `site/fight`.

## Proposed platform layer: `site/fight/platform/`

Rules: `sim/` never imports `platform/`. Scenes (`fight.js`, `dungeon.js`) import only these four modules for anything platform specific. Each module has a `web` implementation that reproduces today's behaviour, so the mirror keeps working.

### `storage.mjs`

```js
export async function createSaveStore(backend, options) {}
// Storage-shaped: length, key(i), getItem(k), setItem(k, v), removeItem(k)
// plus readJSON(k), writeJSON(k, value), flush(), onError(fn), dirty

export function localBackend(storage = globalThis.localStorage) {}
export function memoryBackend(seed = new Map()) {}
export function fileBackend(bridge) {}      // Electron preload: bridge.read(), bridge.write(entries)
export function xboxBackend(bridge) {}      // connected storage, if the runtime allows it
export const keys = {
  player: 'hollow-march:yard-player:v1',
  growth: id => ...,
  practice: id => ...,
  wardrobe: (id, role) => ...,
  armour: (id, role) => ...,
  expedition: (player, route) => ...,
  whistle: 'hollow-march:yard-whistle:v1',
  dungeon: 'hollow-march:dungeon:v1'
}
```

### `input.mjs`

```js
export const actions = ['move', 'attack', 'dodge', 'guard', 'melee', 'ranged', 'magic',
  'interact', 'consume1', 'consume2', 'consume3',
  'confirm', 'back', 'menu', 'tabPrev', 'tabNext', 'view']

export function createInput({target = window, bindings, context = 'menu'}) {}
// returns {
//   poll()                       call once per animation frame, reads getGamepads()
//   frame()                      {x, z, guard, attack, dodge, melee, ranged, magic, interact, consume1..3}
//                                edge actions true once per press, cleared by consume()
//   consume()                    clear edge actions after a sim step
//   held(action), pressed(action)
//   on(action, fn)               returns an unsubscribe function
//   setContext('play' | 'menu')  menu: d-pad drives focus, play: d-pad is consumables
//   activeDevice                 'keyboard' | 'pointer' | 'gamepad'
//   onDeviceChange(fn)           swap glyphs
//   rumble(strength, ms)         gamepad.vibrationActuator where present
//   clear()                      on blur and suspend
//   dispose()
// }

export function createFocusNavigator(root = document) {}
// returns { move('up'|'down'|'left'|'right'), activate(), back(), pushLayer(el), popLayer() }

export function glyph(action, device) {}   // label or image for hints
```

### `assets.mjs`

```js
export function createAssets({base, rigManifest, verify = true, budgetBytes}) {}
// returns {
//   url(path)                    resolves 'assets/x.glb' against the package, not location.href
//   rig(fighterId)               Promise<ArrayBuffer>, compressed copy first, SHA-256 checked
//   gltf(fighterId)              Promise<GLTF> through the shared loader with Meshopt
//   release(fighterId)           drop a parsed rig from the LRU
//   texture(path)
//   prefetch(ids)                one at a time, as dungeon.js does now
//   stats                        {bytes, entries, hits, misses}
// }
// web: fetch plus Cache Storage (today's code). packaged: local files, no Cache Storage.
```

### `shell.mjs`

```js
export function detectPlatform() {}         // 'web' | 'steam' | 'steamdeck' | 'xbox'
export function createShell({platform, storage, input, assets, audio}) {}
// returns {
//   platform, features                      {quit, fullscreen, cloud, achievements, textEntry}
//   go(scene, params)                       'menu' | 'yard' | 'dungeon' | 'journal' | 'options'
//   onSuspend(fn), onResume(fn), onBlur(fn) wraps visibilitychange, blur, Electron and UWP events
//   setFullscreen(bool), quit()             quit flushes storage first
//   uiScale                                 from window height and the text-size option
//   textInput({title, initial, max})        Steam ShowGamepadTextInput, Xbox system keyboard, or prompt on web
//   achievement(id), richPresence(text)     steamworks.js on Steam, no-op on web
//   openExternal(url)                       web only, absent in packaged builds
// }
```

`audio.mjs` (small, optional fifth module): one `AudioContext`, buses, `suspend()`, `resume()`, volumes from the save store. `whistle.mjs` takes its context from it.

### Shell choice for Steam

Use Electron, or another shell that bundles Chromium, rather than Tauri. Tauri uses WebKitGTK on Linux, so a native SteamOS build would run on a different engine with weaker WebGL 2 and Gamepad support than Windows. Electron gives the same Chromium on Windows and Linux. Steamworks through `steamworks.js` (Node addon) in the main process, exposed to the page by a preload bridge. Test the Steam overlay early, Electron needs specific setup for it. Ship a native Linux build so Deck does not depend on Proton, and keep a Windows build.

## Migration plan

Each step ships on its own and leaves the web build working.

1. **Fix the provisions soft lock and repeat drinks.** Handle `cancel` on the provisions dialog by calling the same path as Done. Ignore `e.repeat` for E and 1 to 3 in `dungeon.js:313-319`. Clear `keys` on window blur in the dungeon.
2. **Vendor three.js and fonts.** Add `site/fight/vendor/three/` (or rely on the Vite alias) and `site/fight/fonts/` with Cinzel, Inter, IM Fell English and licences. Switch `dungeon/index.html` to a Vite entry like `fight.js`. The mirror keeps its import map until it adopts the same build.
3. **`platform/assets.mjs` with the web implementation.** Move `cached`, `copyOf`, `rigBytes`, `rig` out of `dungeon.js:97-144` and the fetch in `fight.js:403-414` into it. Behaviour identical. Add the LRU with a generous web budget.
4. **`platform/storage.mjs` with `localBackend` and `memoryBackend`.** Hydrate at boot, pass the store into `createStore`, `growth-store`, `createExpeditions`. Then convert the direct call sites one module at a time (`whistle`, `gear`, `armour`, `growth`, `fight.js`, `journal.js`). Tests in `tools/gallery/test-save.mjs` and `test-growth-store.mjs` switch to `memoryBackend`.
5. **`platform/input.mjs`, keyboard only.** Replace `input()` in `fight.js` and `steer()` in `dungeon.js`. No behaviour change, one place for bindings.
6. **Gamepad in play.** Add polling and the action map. Both scenes playable with a pad.
7. **Glyphs.** Replace hard-coded `<kbd>` hints with `data-action` hints driven by `activeDevice`.
8. **Focus navigator and visible focus ring.** Apply to the banner, routes, pause, growth sheet, wardrobe, provisions (with grid hints and focus kept across redraws) and journal.
9. **Replace native selects** with the picker component in the preparation sheet and the wardrobe.
10. **Focus-bound details panel** replacing `title`-only information.
11. **Text and layout pass.** Raise every size in section 4 to at least 12 px at 1280x800, add `--ui-scale` and `--safe`, add a text-size option. Verify with screenshots at 1280x800 and 1920x1080.
12. **`platform/shell.mjs`, web implementation.** Single-page routing with `go()`: menu, yard, dungeon, journal, options. The URL still mirrors the scene on the web. Next floor no longer reloads. Remove the Model archive and profile links from the game build behind `features`.
13. **Lifecycle.** `onSuspend` and `onResume` wiring, `webglcontextlost` handling, DPR change listener, one renderer for the wardrobe preview.
14. **Performance pass.** Per-frame allocations in section 6, minimap and HUD redraw on change, weather sized to tier, platform tier presets and a 30 fps target option, governor on the fight page.
15. **Electron shell for Steam.** Window, fullscreen, quit, preload bridge, `fileBackend` with atomic writes, Steam Auto-Cloud on the saves folder, `steamworks.js` for overlay, achievements and the on-screen keyboard. Content packaging from `rigs/manifest.json`.
16. **Steam Deck pass.** Native Linux build, default controller configuration, Valve's review checklist, then request the compatibility review.
17. **Xbox decision gate.** Before any Xbox work, ask ID@Xbox whether a UWP plus WebView2 title is accepted, or whether GDK is required. If WebView2 is accepted: UWP host, `xboxBackend`, user sign-in, suspend and constrained mode, memory profiling against the class the title is granted. If GDK is required: plan a native port of the shell and renderer, reusing `sim/` logic and data.

## Notes for the main session

- **Starting kit** is already in: `save.mjs:14` grants three tinctures and a tin lantern once per fighter, announced in the first provisions panel (`dungeon.js:483`). It currently runs only for the Bell Warden (`dungeon.js:47`) because the dungeon only fields the Warden.
- **`site/fight/index.html` in the repo and the mirror differ by design** (import map, journal and profile links). Packaging should come from the repo source through Vite, not from the mirror.
