# Launch checklist

Audit date: 19 December 2026, against `main` at commit 3da32abf6. Each line says where things stand today and who acts next. It follows the plan in `STEAM.md` section 9 and the blockers in `READINESS.md`, and records what has been built since those reports were written on 16 December.

Status words: **Done** (in the code and checked), **Partly** (started, gap named), **Not started**, **Gabriel** (a decision or an account action only Gabriel can take).

## Game

| Item | Status | Evidence and next step |
|---|---|---|
| Dungeon regions show their own environments | Done | The descent from the Sill Yard now crosses a new region every 3 floors (`site/fight/sim/descent.mjs`, commit 3da32abf6). Fire, snow, salt and lava checked in the browser at six depths |
| Save slots and one save boundary | Done | `site/fight/platform/slots.mjs`, `storage.mjs`, `boot.mjs`. Web uses IndexedDB, a desktop shell can pass a file bridge (`hollowMarchHost.slots`, `hollowMarchHost.saves`) |
| Controller play in the dungeon and the Sill Yard | Partly | `platform/input.mjs` reads the Gamepad API and tracks the active device for glyphs. Menus still need a full controller pass on a Deck |
| WebGL context loss | Done | `guardContext()` in `platform/shell.mjs` |
| Text size option and UI scale | Done | `platform/shell.mjs` (`--ui-scale`, `--text-scale`) |
| Provisions dialog soft lock on Escape | Done | `provisions.mjs` handles `cancel` and calls `onDone` |
| three.js offline | Done | Vendored under `site/fight/vendor/three`, import maps point there |
| Text below 9 px | Done | Pack and stash slot text raised from 8 and 9 px to 10 px in `dungeon.css`. Checked at 1280x800 with no slot overflowing. Valve recommends 12 px, so the rest of the HUD still needs a pass |
| WebGL failure message | Done | Inside a desktop shell the dungeon and the Sill Yard now ask for a driver update and a restart instead of another browser. The web text is unchanged. The lab is not part of the packaged build |
| Character rigs offline | Not started | Rigs still load from `media.githubusercontent.com` (`march-opponents.mjs:307`, `rigs/manifest.json`). The Steam build must serve them from local files |
| Quit from an in-game menu | Partly | `shell.quit()` exists and the title screen calls it. Needs the desktop shell to provide `hollowMarchHost.quit` |
| Audio | Not started | Only oscillator cues. No music, effects or volume controls. Not a Steam rule, but a release-quality gap |

## Steam build

| Item | Status | Evidence and next step |
|---|---|---|
| Desktop shell (Electron) | Not started | `apps/desktop/` does not exist yet. Next: Electron main and preload implementing the `hollowMarchHost` contract the game already reads |
| Steamworks (steamworks.js) | Not started | Needs an App ID. Develop against Valve's test App ID 480 until Gabriel's app exists |
| Steam Auto-Cloud | Not started | Comes free once saves are files in one folder (the bridge above) |
| Depots and SteamPipe scripts | Not started | Needs the App ID and depot IDs from Gabriel's Steamworks account |
| Offline launch test | Not started | A test that boots the packaged build with the network off |
| Steam Deck test | Gabriel | Verified status needs testing on a Deck |

## Repository checks

| Item | Status | Evidence and next step |
|---|---|---|
| Acceptance workflow | Gabriel | Failing since the Tactics commit b8956fe09 at the Git LFS pointer step: 59 `site/tactics` `.glb` files are plain Git objects where the check expects LFS pointers. Choose: move them into LFS, or exempt `site/tactics/` from the check |
| Gallery Pages deploy | Done | Deploys succeed (last success 9f41a3c16). Runs that overlap are cancelled by the next push, which is expected |

## Store and business (Gabriel)

| Item | Status |
|---|---|
| Steamworks account, 100 USD fee, tax and bank | Gabriel. The 30-day release wait starts when the fee is paid |
| Legal entity on the store (individual, Craftera Wholesale, Landbraid Consulting or another) | Gabriel |
| Store page, capsule art, trailer, price | Gabriel |
| Launch roster: all 885 characters, or a curated first set | Gabriel. Decides the depot size (about 4.4 GB for all) |
| Early Access or full release, demo and Next Fest | Gabriel |
