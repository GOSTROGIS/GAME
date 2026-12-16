# Shipping The Hollow March on Steam

Research date: 16 December 2026. Every Steam rule below was read from partner.steamgames.com or the linked repository on or after 4 December 2026. Third-party summaries are marked as such. Nothing in the game code was changed for this report.

## 1. Summary and recommendation

**Wrapper: Electron**, with **steamworks.js** for Steamworks, saves written as **JSON files synced by Steam Auto-Cloud**, all rigs and three.js **shipped inside the depots** and served from a local `app://` scheme, **Windows plus a native Linux depot**, and controller support written against the browser Gamepad API with a keyboard fallback.

Why Electron and not Tauri or NW.js:

- The game is WebGL2 with skinned meshoptimized glTF and an EffectComposer chain. Electron ships one Chromium (ANGLE WebGL) on every OS, so what runs in Chrome today is what players get. Tauri uses WebKitGTK on Linux and Steam Deck, and Tauri's own docs warn that WebGL there "can silently land on a slow path" and recommend a non-WebGL fallback on Linux. A 2026 indie postmortem moved a canvas game from Tauri to Electron for exactly this reason (10 to 20 FPS under WebKitGTK). A 2026 Steam for Linux bug report also shows the Steam overlay stalling every GTK and WebKitGTK app (every Tauri game) after about 27 minutes on Steam Deck.
- steamworks.js is the only maintained, prebuilt JavaScript binding with an Electron overlay helper. Tauri needs a hand-written Rust bridge and has no overlay path except a recent third-party child-window workaround.
- Cost: an Electron build is roughly 100 MB or more before game content. Against 4.5 GB of rigs this does not matter.

What to watch with Electron (all have known mitigations, covered below): the Steam overlay needs Chromium switches, Steam Input has broken the Gamepad API in Electron 27 and later for some users, and a native Linux Electron build needs extra switches to run inside the Steam Linux Runtime.

**Xbox (ID@Xbox) warning.** Electron does not run on Xbox consoles. Microsoft no longer accepts UWP games, the supported app model is Win32 plus the GDK, and as of the most recent public statement found (Construct, December 2023) WebView2 was only available on Xbox inside UWP apps. Microsoft's WebView2 page still lists Xbox as a supported device without saying which app model. A console release of this codebase is therefore not a packaging task, it is a porting decision (an engine port, or a GDK host only if Microsoft confirms a WebView path for Win32 titles). What does carry over: the platform layer recommended in section 9 (storage, input, platform services behind one interface) is exactly what any later Xbox host or port would need, and the GDK's "From Steam" porting guide maps Steam auth, cloud saves and achievements to Xbox services. An Xbox PC (Microsoft Store) release is more plausible than console and should be confirmed with ID@Xbox directly. See open questions.

Minimum calendar from today to a Steam release, if nothing slips: about six to eight weeks for onboarding, the 30-day fee wait, store review and the two-week Coming Soon window, which overlap. The realistic critical path is the game work in section 9, especially controller navigation.

## 2. Onboarding steps and costs (Canadian individual)

| Step | What happens | Time | Source |
|---|---|---|---|
| Sign up | Digital paperwork: NDA and Steam Distribution Agreement. Legal name exactly as on bank and tax records | Same day | steamdirect |
| Steam Direct fee | 100 USD (or local equivalent) per app, any Steam payment method except Steam Wallet. Not refundable, recouped in the payment after the app reaches 1,000 USD Adjusted Gross Revenue. Valve may add GST or similar on the fee | Same day | appfee |
| Bank, tax, identity | Bank account must be in the same name as the legal identity. Tax questionnaire: Canada has a US tax treaty, so the form is W-8BEN style. Identity verification. Third-party tax check | 15 to 30 days per the Steam Direct page | steamdirect |
| Waiting period | For your first few titles, release is blocked until 30 days after paying the fee. Some third-party guides now say 21 days. The official Steam Direct page fetched on 16 December 2026 still says 30, so plan for 30 | 30 days, overlaps the above | steamdirect |
| Store page review | Submit at least 7 business days before you want it live. Valve says review takes 1 to 5 days | 1 to 5 days | review_process, steamdirect |
| Coming Soon | New products must have a public Coming Soon page for at least two weeks before release. Wishlists open here | 14 days minimum | coming_soon |
| Build review | Full game, not the demo. Must have been launched through Steam's Play button for at least five minutes within the last 7 days. Testers check fresh install, launch, quit from an in-game menu, crashes, and that any listed online feature can actually connect | 1 to 5 days | review_process |
| Release | You press Release yourself. A trailer that is still encoding blocks release | Any time after the above | trailer |

Costs: 100 USD per app (base game). A demo and a Playtest are child apps created from the base game's landing page and do not need another fee. Valve's revenue share starts at 30 percent. Optional macOS support needs an Apple Developer membership for notarization, so leave macOS out of launch.

Practical order for Gabriel: sign up and pay the fee now (the 30 days only start when paid), finish tax and bank, build the store page with real capsule art and a trailer, go Coming Soon as soon as the art direction is stable, then submit the build.

## 3. Wrapper choice

| | Electron | Tauri 2 | NW.js |
|---|---|---|---|
| Renderer | Bundled Chromium plus Node, identical on Windows, Linux, Deck | WebView2 (Chromium) on Windows, WKWebView on macOS, WebKitGTK on Linux and Deck | Bundled Chromium plus Node |
| WebGL2 and three.js | ANGLE, consistent, same as Chrome | Fine on Windows. Linux WebGL can silently fall to a slow path, WebKitGTK masks the GPU string so you cannot detect it (Tauri docs) | Same as Electron |
| Size | Over 100 MB runtime | 2 to 20 MB, but Windows depots must ship or bootstrap the WebView2 runtime because Steam never runs your installer | Similar to Electron |
| Steamworks from JS | steamworks.js, prebuilt, TypeScript types | Rust `steamworks` crate, custom commands | greenworks (best-effort maintenance, prebuilt for NW.js only) or steamworks.js |
| Steam overlay | `electronEnableSteamOverlay()` adds `in-process-gpu` and `disable-direct-composition` and forces repaints. Call `init` and this before `app.whenReady()`. Do not call `app.disableHardwareAcceleration()` | No native path. Third-party child-window workaround verified on Windows 11 only | Not documented, same Chromium switches apply |
| Steam Deck | Native Linux build works inside the Steam Linux Runtime with `no-sandbox`, `no-zygote`, `in-process-gpu`, `disable-dev-shm-usage` and `libsteam_api.so` on the library path (steam-electron-build). Windows build also runs under Proton | WebKitGTK performance and the overlay stall bug above | Same Chromium caveats as Electron |

Newer options considered: engine exports (Construct, GameMaker) do not apply to a hand-written three.js game. Wrapper services built on Electron (for example Deskifier, steam-electron-build) exist and are worth reading for their Steam Deck fixes, but Gabriel should own the Electron main process himself so builds are reproducible.

**Electron version.** Pin one current stable Electron and test it on a Steam Deck in Game Mode before committing. See the Steam Input note in section 4.

## 4. Steamworks integration from JavaScript

### Library choice

- **steamworks.js** (ceifa, MIT, Rust over steamworks-rs). npm 0.4.0 from August 2024, repository not archived, last push April 2026, open PRs for leaderboards and an overlay-activated callback. Covers achievements, stats, cloud files, overlay dialogs, rich presence, lobbies, a Steam Input wrapper, auth tickets, Workshop and the Deck on-screen keyboard calls. Gaps: no leaderboards yet, its `networking` module wraps the old `ISteamNetworking` P2P API that Valve calls deprecated, and `isSteamRunningOnSteamDeck` uses a call Valve deprecated in SDK 1.65 in favour of `IsRunningOnSteamHardware`. **Recommended**, pinned, with a fork ready if a fix is needed.
- **greenworks**: maintained on a best-effort basis, v0.22.0 (September 2025) prebuilt for NW.js only. Not recommended for Electron.
- **steamworks-ffi-node** (ArtyProf): newer, includes a native-window overlay approach for Electron on Linux. Worth testing only if the standard overlay fails on Linux.

Architecture: load steamworks.js **in the main process only**, expose a narrow API to the page through a preload `contextBridge` (`window.platform`). Keep `contextIsolation` on. The README's `nodeIntegration: true` shortcut is not needed. Unpack the `.node` binary from the asar and copy `steam_api64.dll` / `libsteam_api.so` from the SDK redistributables next to the executable. Ship `steam_appid.txt` in dev only.

### Achievements and stats

Define them in Steamworks first. `achievement.activate(name)` sets and stores in one call. Natural first set from existing systems: first floor cleared, each region guardian, first gear piece found, stash full, each growth tier. Valve's build review checks that any listed stats are actually shown.

### Steam Cloud

Steam Cloud has two modes. **Auto-Cloud** syncs configured file paths at launch and exit with no code. The **Cloud API** reads and writes named files through Steam. Both need a byte quota and file-count quota set on the Steam Cloud settings page. Auto-Cloud partitions files by OS unless you define one root (Windows) and Root Overrides for other OSes, which is how cross-platform saves work. A `{64BitSteamID}` token in the subdirectory keeps each Steam user separate on shared machines. Dynamic Cloud Sync (Deck suspend) should only be enabled after the game handles the change notification.

Recommendation: **Auto-Cloud over JSON files**, not over Chromium's localStorage. Electron keeps localStorage in a LevelDB folder that also holds unrelated data and can be half-written when Steam snapshots it at exit. Map today's keys to files:

| localStorage key today | File under `<userData>/saves/<steamid64>/` |
|---|---|
| `hollow-march:dungeon:v1` (and `:rejected`) | `dungeon-v1.json`, `dungeon-v1.rejected.json` |
| `hollow-march:yard-growth:v1*` | `yard-growth-v1*.json` |
| `hollow-march:wardrobe:v1:<id>`, `hollow-march:armour:v1:<id>` | `wardrobe-v1.json`, `armour-v1.json` (one object per fighter) |
| `hollow-march:expeditions:v1:<id>` | `expeditions-v1.json` |
| `hollow-march:yard-player:v1`, `hollow-march:yard-whistle:v1` | `settings.json`, excluded from the cloud (machine preferences) |

Auto-Cloud config: Root `WinAppDataRoaming`, subdirectory `<AppName>/saves/{64BitSteamID}`, pattern `*.json`, plus a Linux Root Override pointing at Electron's `userData` (`~/.config/<AppName>`), using whichever Linux root the dropdown offers for the XDG config folder. Set Electron's app name explicitly so the folder never changes. Writes must be atomic (write a temp file, then rename) so a quit mid-write cannot corrupt a save. Shared cloud app ID lets the demo and the full game share saves if wanted.

### Steam Input and controllers

Valve does not let developers turn Steam Input off, and on Deck it is always on. With Steam Input on, a pad appears to the game as an Xbox-style pad, so standard-mapping Gamepad API code is the right base. Known risk: an Electron issue reports `navigator.getGamepads()` returning nothing under Steam Input on Electron 27 and later. The reporter says Steam fixed it in a September 2025 client update, another user says it is still broken. Plan:

1. Write input against the Gamepad API standard mapping (section 9).
2. Ship a default Steam Input configuration (gamepad template) so the default config reaches all content.
3. Test the pinned Electron on Deck in Game Mode and on Windows with Steam Input on. If pads are still invisible, fall back to steamworks.js `input` (action sets read in the main process and forwarded to the page), which also gives correct glyphs.

### Rich presence, overlay, keyboard, DRM

- Rich presence: `localplayer.setRichPresence('steam_display', '#Floor')` with tokens defined in the Steamworks localization file, for example "Dunmire, tier II, floor 3".
- Overlay: as above. Must be verified from a Steam-launched build, never from `npm start`. Shift+Tab is the default.
- On-screen keyboard: `utils.showFloatingGamepadTextInput` when a text field gains focus from a pad. Today the dungeon has no free-text fields (growth uses numeric and range inputs), so only needed if a naming screen is added.
- DRM: Steam DRM is optional. The Steam DRM wrapper only applies to a native executable and adds nothing to a JavaScript game whose files are readable anyway. Call `restartAppIfNecessary(appId)` so a copy launched outside Steam relaunches through Steam, and ship DRM-free otherwise. Valve requires third-party DRM and accounts to be disclosed, so if online play ever needs a non-Steam account, declare it.

## 5. Steam Deck

Verified criteria (Valve's compatibility review, which now covers Steam Deck and Steam Machine together):

- **Controller**: the default controller configuration reaches all content with no in-game setting changed. Every menu, the provisions dialog, the growth panel, pause and quit must work with a pad.
- **Glyphs**: on-screen prompts match the active input. No "WASD", "J strike", "Click" or `<kbd>` hints while a pad is in use. Valve strongly recommends the Steam Input API for glyphs.
- **Text input**: Steamworks on-screen keyboard or controller-only entry, if any text entry exists.
- **Performance**: default settings give 30 fps at 800p on Deck (30 fps at 1080p on Steam Machine).
- **Display**: 1280x800 preferred, 1280x720 accepted. Smallest text at least 9 px tall at 1280x800, 12 px recommended, readable at 30 cm.
- **Seamlessness**: no "unsupported OS or GPU" warnings and no launcher. The current WebGL failure text ("Try a current desktop browser") must change.

What this means here: `#provisions .slot .kind` and the stash slots in `site/fight/dungeon/dungeon.css` use 8 px text, which fails the 9 px floor. Several `.73rem` to `.82rem` labels are borderline at 800p. The quality governor in `site/fight/world/quality.mjs` should pick a Deck default that holds 30 fps with the EffectComposer chain.

Linux depot versus Proton: Valve tests a game's Linux build and can fall back to the Windows build under Proton (third-party summary). Older Electron builds have run better natively than under Proton (touch, input), but native Electron needs the Steam Linux Runtime switches listed in section 3. Ship both depots, test both on a Deck, and keep the one that passes.

## 6. Asset packaging

Ship every rig in a depot, do not stream them.

- **Offline and review**: Valve's review runs the game on a fresh install. Today the yard and dungeon fetch rigs from `media.githubusercontent.com` and three.js from `cdn.jsdelivr.net`. A Steam build must start with no network.
- **How SteamPipe patches**: each file is split into roughly 1 MB chunks, compressed and encrypted. On a new build SteamPipe keeps as many unchanged chunks as it can and ships binary deltas, so only changed chunks download. Pack files with tables of contents or absolute offsets spread through them inflate patches, because one shifted offset dirties a whole 1 MB chunk. Steam compresses everything already, so general pack compression is not recommended.
- **So**: keep one `.glb` per character, as today. Editing one character's rig re-downloads only that file's changed chunks. Keep each file at a **stable path** (for example `rigs/<group>/<character-id>.glb`) and keep the SHA-256 in a manifest, rather than renaming files by hash, so a changed rig is a delta against the same path rather than a delete plus a new file. Meshopt compression is per-asset and fine.
- **Depot layout**: one content depot for game code and the Electron runtime per OS, plus one shared "rigs" depot with no OS filter mounted by every package. The 4.5 GB then downloads once and is shared by Windows and Linux builds. Demo and Playtest apps can mount only the rigs they use if the demo roster is fixed.
- **Cadence**: upload every build to a private beta branch first (SteamPipe supports public and password branches), check the update size Steamworks reports before setting it live, then promote. Rig batches can go out as their own content update without touching code.

Remove from the Steam build: the Cache Storage layer (`hollow-march-rigs-v1`) and the runtime SHA-256 check on every load. Local files are already verified by Steam's own "verify integrity". Keep the hash check behind a dev flag.

## 7. Store and marketing requirements

| Asset | Size | Notes |
|---|---|---|
| Header capsule | 920 x 430 | Also the library header fallback |
| Small capsule | 462 x 174 | Logo must read at small size. 120 x 45 and 184 x 69 auto-generated |
| Main capsule | 1232 x 706 | Front page carousel |
| Vertical capsule | 748 x 896 | No quotes or text beyond the title |
| Library capsule | 600 x 900 | |
| Library header | 920 x 430 | |
| Library hero | 3840 x 1240 | Critical content inside the central 860 x 380 safe area |
| Library logo | 1280 wide and/or 720 tall | Transparent PNG |
| Trailer | Up to 1920 x 1080, 30 or 60 fps, 5,000+ kbps, H.264 and AAC, 16:9 | Required before release. The first visible video becomes the 6-second microtrailer |

Graphical asset rules forbid quotes, review scores and extra text on capsules. Screenshots should be real gameplay (dungeon fights, hub, node map).

Audience building:

- **Coming Soon** as early as the art direction and core loop are stable. Wishlisters are emailed on release.
- **Steam Playtest**: a free child app with signups on the main store page. Good for testing the 4.5 GB install, the overlay and controllers with real players. Up to 50,000 keys before Valve treats it as an open beta.
- **Demo app**: a separate child app with its own small store presence, required for Next Fest. Can share cloud saves with the full game.
- **Next Fest**: one per game. Store page must be public, demo publicly playable by the start, game unreleased until the Fest ends. Submit the demo build for review at least 3 weeks before (5 weeks to be playable during Press Preview). Have a public trailer before registration closes to be eligible for Valve's Fest trailer. Do not run a Playtest during the Fest.

## 8. Multiplayer

Two credible paths for planned co-op:

1. **Steam lobbies plus Steam Datagram Relay P2P** (one player hosts the simulation). Zero server cost, NAT traversal and IP privacy handled by Valve. But steamworks.js only wraps the deprecated `ISteamNetworking` P2P calls, not `ISteamNetworkingSockets` or `ISteamNetworkingMessages`, so this path needs native work. It also ties co-op to Steam only.
2. **Keep Colyseus** (authoritative server you run) and use Steam only for identity and invites. The client gets a ticket with `auth.getAuthTicketForWebApi(identity)`, sends it to the Colyseus room, and the server verifies it with the `ISteamUserAuth/AuthenticateUserTicket` Web API using a publisher key, which returns the SteamID. Steam lobbies (`matchmaking.createLobby`, `openInviteDialog`) can still carry the Colyseus room id so friends join from the Steam friends list. This keeps the same server for web, Steam and any future Xbox build.

**Recommendation: path 2.** It reuses the planned Colyseus server, works cross-platform, and fits the existing seeded simulation in `site/fight/sim/`.

What Steam requires if you run your own servers: if the store page lists online co-op, reviewers must be able to connect during review, so tell them how and when servers are up. A separate non-Steam account must be disclosed in the 3rd Party Accounts field (a Steam ticket login avoids this). Steam Datagram Relay for dedicated servers needs servers on AWS, Azure or Google Cloud and your own ticket-issuing coordinator, which is more than co-op needs at launch.

## 9. Code changes needed, in order

Each item lists the files it touches. Nothing here has been implemented.

1. **Add a desktop shell.** New `apps/desktop/` (Electron main, preload, packaging config). Main registers a privileged `app://` scheme (`standard`, `secure`, `supportFetchAPI`) before `ready` and serves `site/` through `protocol.handle` with a path-escape check, so ES modules, import maps, `fetch` and relative URLs behave as on GitHub Pages. `file://` is not used because non-standard schemes lose relative URL resolution and web storage. Calls `steamworks.init` and `electronEnableSteamOverlay()` before `app.whenReady()`. Applies the Steam Linux Runtime switches on Linux. Touches: new files only, plus `package.json` workspace scripts.

2. **Bundle three.js locally.** Replace the jsdelivr import map with a vendored three 0.160.0 copy (`site/vendor/three/build/three.module.js` and the `examples/jsm/` subset actually imported: GLTFLoader, SkeletonUtils, meshopt_decoder, RoomEnvironment, EffectComposer and passes). Point the import map at it. Touches: `site/fight/dungeon/index.html`, `site/fight/lab/index.html`, and `site/fight/index.html`, which in the source repo has **no import map at all** while `fight.js` imports `three` (the published mirror's copy has one, so either a build step injects it or the source page is broken, worth checking). Also remove the Google Fonts `@import` in `site/site.css` and vendor Cinzel and Inter (both OFL) as local font files.

3. **Serve rigs from local files.** Add one `assetUrl()` resolver used by every rig load. In the Steam build it maps a model to `app://game/rigs/<stable path>`. On the web it keeps the LFS URL. Touches: `site/fight/march-opponents.mjs` (hard-codes `https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH/<revision>/actor-production/...`), `site/fight/fight.js` (`load()` fetches `spec.url` and verifies SHA-256), `site/fight/dungeon/dungeon.js` (`cached()`, `copyOf()`, `rigBytes()`, the Cache Storage layer and `../rigs/manifest.json`, whose 885 catalog entries each carry an LFS `url`), and the build tool `tools/gallery/web-rigs.mjs` that writes the manifest. Add a packaging step that copies the LFS rigs into the depot staging folder at stable paths.

4. **Storage abstraction for Steam Cloud.** New `site/platform/storage.mjs` exposing the same synchronous `getItem/setItem/removeItem/key/length` shape that `save.mjs` already accepts. In the browser it is `localStorage`. In Electron the preload reads all save files once at startup into a map (so reads stay synchronous) and writes through to JSON files with temp-file-plus-rename, keyed per section 4. `save.mjs` and the dungeon's `memoryStorage` fallback already take a storage object, so they need no logic change. Direct `localStorage` users must switch to the shared module: `site/fight/fight.js`, `site/fight/dungeon/dungeon.js`, `site/fight/growth.mjs`, `site/fight/gear.mjs`, `site/fight/armour.mjs`, `site/fight/expeditions.mjs`, `site/fight/whistle.mjs`, `site/fight/journal.js`. Add an export and import of the save as a JSON file on the web build so current players can move their progress (the Electron origin cannot read the GitHub Pages localStorage).

5. **Input abstraction and controller navigation.** New `site/platform/input.mjs` that turns keyboard, Gamepad API (standard mapping, polled each frame, dead zones) and later Steam Input actions into game actions (`move`, `attack`, `dodge`, `guard`, `interact`, `quick1..3`, `pause`, `menu`), and tracks the last-used device for glyphs. Replace the raw `e.code` handling in `site/fight/dungeon/dungeon.js` (`keydown`, `keyup`, `steer()`, `interact()`, `drink()`) and `site/fight/fight.js` (window `keydown/keyup`, touch buttons). Add focus navigation (D-pad moves focus, A activates, B backs out) to `site/fight/dungeon/provisions.mjs` (the pack and stash dialog is click-only today), `site/fight/gear-ui.mjs`, `site/fight/growth.mjs` and the route buttons in `site/fight/index.html`. Replace hard-coded hints (`#help` in `site/fight/dungeon/index.html`, `<kbd>` labels and `.controls` in `site/fight/index.html`, the stage `aria-label`) with glyphs from the active device.

6. **Fullscreen, resolution and quality defaults.** Start fullscreen in the Electron window, with a settings toggle (`BrowserWindow.setFullScreen` over IPC) and a windowed fallback. Add a render-scale option and choose a Deck default through `site/fight/world/quality.mjs` that holds 30 fps at 1280x800. Unify pixel-ratio handling (fight caps at 1.65, the dungeon uses the governor). Raise the 8 px slot text and other sub-9 px labels in `site/fight/dungeon/dungeon.css` and check `site/fight/fight.css`, `site/fight/gear.css`, `site/fight/growth.css` at 1280x800. Touches the `resize()` paths in `dungeon.js` and `fight.js`.

7. **Quit and navigation.** Add a pause menu with Resume, Settings and Quit to Desktop (IPC `app.quit()` after flushing saves) to both the yard and the dungeon. Valve's review tests quitting from an in-game menu. Make outbound links (`../models/`, character profile pages, the journal) either stay inside the app or open through `shell.openExternal`, and block any other navigation. Change the WebGL failure messages in `dungeon.js` and `fight.js` (`boot().catch`) so they do not tell players to use another browser. `location.search` reloads for "Descend again" can stay.

8. **Steam services module.** New `site/platform/steam.mjs` (no-op on the web) for achievements, rich presence, overlay checks, `restartAppIfNecessary`, and later lobbies and auth tickets. Hook points: `finishFight()` and floor completion in `dungeon.js`, `awardVictory` in `site/fight/growth-store.mjs`, `bank()` in `save.mjs`.

9. **Build and upload pipeline.** Scripts that stage `site/`, the vendored libraries and the rigs into SteamPipe content folders, plus `app_build` and depot VDFs for the code depots and the shared rigs depot, uploading to a beta branch. A test that boots the packaged build with the network disabled and fails on any request outside `app://`.

## 10. Open questions for Gabriel

1. **Xbox target**: console (Series X|S) or Xbox PC / Microsoft Store? Console likely means an engine port, which changes how much to invest in the web stack now. Worth asking ID@Xbox early whether a WebView2-based Win32 GDK title is accepted.
2. **Legal entity**: sign up with Steam as an individual (bank account in your own name) or through a business (Craftera Wholesale or Landbraid Consulting, or a new one)? This sets the tax form and whose name is on the store.
3. **Scope of the Steam build**: dungeon mode plus the Sill Yard only, or the overworld and gallery pages too? This decides which `site/` folders and which rigs go in the depot.
4. **All 885 characters at launch**, or a curated roster with later content updates? A smaller first rigs depot shortens downloads and review.
5. **Price and Early Access**: free demo plus paid Early Access, or full release?
6. **Co-op timing**: in the launch build, or a later update? If listed on the store, servers must be up for review.
7. **Linux and Deck**: is a Steam Deck available for testing? Verified status depends on testing on the device.
8. **Save migration**: should web players be able to carry their stash and growth into the Steam version?
9. **Fonts and audio**: confirm licences for everything that will ship in the depot (Cinzel and Inter are OFL, other assets need the same check).
10. **Source page import map**: is `site/fight/index.html` without an import map intentional (injected at build) or a bug?

## 11. Sources

Steamworks (Valve):
- Steam Direct and onboarding: https://partner.steamgames.com/steamdirect
- Steam Direct Fee: https://partner.steamgames.com/doc/gettingstarted/appfee
- Getting Started: https://partner.steamgames.com/doc/gettingstarted
- Review Process: https://partner.steamgames.com/doc/store/review_process
- Coming Soon: https://partner.steamgames.com/doc/store/coming_soon
- Steam Cloud: https://partner.steamgames.com/doc/features/cloud
- Uploading to Steam (SteamPipe): https://partner.steamgames.com/doc/sdk/uploading
- Depots: https://partner.steamgames.com/doc/store/application/depots
- Steam Deck and Steam Machine Compatibility Review: https://partner.steamgames.com/doc/steamdeck/compat
- ISteamUtils (on-screen keyboard): https://partner.steamgames.com/doc/api/ISteamUtils
- ISteamInput: https://partner.steamgames.com/doc/api/ISteamInput
- Store graphical assets: https://partner.steamgames.com/doc/store/assets/standard
- Library assets: https://partner.steamgames.com/doc/store/assets/libraryassets
- Trailers: https://partner.steamgames.com/doc/store/trailer
- Steam Next Fest: https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest
- Steam Playtest: https://partner.steamgames.com/doc/features/playtest
- Steam DRM: https://partner.steamgames.com/doc/features/drm
- Steam Networking: https://partner.steamgames.com/doc/features/multiplayer/networking
- Steam Datagram Relay: https://partner.steamgames.com/doc/features/multiplayer/steamdatagramrelay
- User Authentication and Ownership: https://partner.steamgames.com/doc/features/auth
- Developing for SteamOS and Linux: https://partner.steamgames.com/doc/store/application/platforms/linux
- Steam Linux Runtime: https://github.com/ValveSoftware/steam-runtime

Wrappers and libraries:
- Electron protocol API: https://www.electronjs.org/docs/latest/api/protocol
- steamworks.js: https://github.com/ceifa/steamworks.js (README, index.js overlay helper, client.d.ts, open pull requests)
- steamworks.js overlay issues: https://github.com/ceifa/steamworks.js/issues/102 and https://github.com/ceifa/steamworks.js/issues/195
- Electron gamepad with Steam Input: https://github.com/electron/electron/issues/45989
- Gamepad under Proton on Deck: https://github.com/ValveSoftware/Proton/issues/8154
- Electron in the Steam Linux Runtime: https://github.com/ValveSoftware/steam-runtime/issues/579
- steam-electron-build (Steam Deck switches): https://github.com/alexanderthurn/steam-electron-build
- Tauri Linux graphics: https://tauri.app/develop/debug/linux-graphics
- Steam overlay stall for GTK and WebKitGTK apps: https://github.com/ValveSoftware/steam-for-linux/issues/13812
- Tauri overlay workaround and WebView2 depot gap: https://github.com/sonnymay/whimsy-hollow/issues/4

Xbox:
- GDK and engines: https://docs.xbox.com/build/gdk-and-engines/gdk-and-engines
- Porting overview (From Steam): https://docs.xbox.com/paths/porting/overview
- UWP games no longer accepted: https://learn.microsoft.com/en-us/windows/uwp/xbox-apps/frequently-asked-questions
- WebView2 supported devices: https://learn.microsoft.com/en-us/microsoft-edge/webview2/
- Construct on WebView2 and Xbox app models (December 2023): https://www.construct.net/en/blogs/ashleys-blog-2/construct-xbox-support-1873

Third-party summaries (used for context, checked against Valve where possible):
- Tauri to Electron postmortem (Steam Deck): https://www.reddit.com/r/IndieDev/comments/1uztqcu/swapped_out_tauri_for_electron_to_get_decent/
- Electron vs Tauri vs NW.js for HTML5 games: https://www.deskifier.com/blog/electron-vs-tauri-vs-nwjs-for-html5-games
- Putting a web game on Steam (library status, Deck notes): https://vibestackweekly.com/how-to-put-a-web-game-on-steam/
- Gamepad API and Steam Deck: https://vibestackweekly.com/gamepad-api-controller-support-for-web-games
- Steam Direct timeline: https://flockbay.com/blog/steam-direct-fee
